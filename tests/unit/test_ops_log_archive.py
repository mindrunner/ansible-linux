"""Tests for the ops-log-archive script of ops_log_archive.

The end-to-end test runs the script against a stub journalctl and a local HTTP
server that stands in for S3, with the real curl and zstd.
"""

import http.server
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "roles/ops_log_archive/files/ops-log-archive"
loader = importlib.machinery.SourceFileLoader("ops_log_archive", str(SCRIPT))
spec = importlib.util.spec_from_loader("ops_log_archive", loader)
la = importlib.util.module_from_spec(spec)
loader.exec_module(la)

H = 3600
T0 = 1796036400  # 2026-11-30T11:00:00Z


class HoursTest(unittest.TestCase):
    def test_first_run_takes_the_last_complete_hour(self):
        now = T0 + 2 * H + 600
        self.assertEqual(la.hours_to_archive(None, now, 72), [T0 + H])

    def test_an_hour_is_complete_only_after_the_settle_time(self):
        now = T0 + 2 * H + 100
        self.assertEqual(la.hours_to_archive(None, now, 72), [T0])

    def test_catches_up_from_the_state(self):
        now = T0 + 4 * H + 600
        self.assertEqual(la.hours_to_archive(T0 + H, now, 72), [T0 + H, T0 + 2 * H, T0 + 3 * H])

    def test_catch_up_is_bounded(self):
        now = T0 + 10 * H + 600
        self.assertEqual(la.hours_to_archive(T0, now, 2), [T0 + 8 * H, T0 + 9 * H])

    def test_nothing_new(self):
        now = T0 + 2 * H + 600
        self.assertEqual(la.hours_to_archive(T0 + 2 * H, now, 72), [])


class FormatTest(unittest.TestCase):
    def test_keys(self):
        self.assertEqual(la.hour_key("h1", "agave.service", T0), "h1/agave.service/2026/11/30/20261130T11Z.log.zst")

    def test_file_key_has_no_characters_s3_signs_differently(self):
        key = la.file_key("h1", "/tmp/fd-26.11.1_2556_sol_h1_2026_11_26_GMT+00", 7, T0)
        self.assertEqual(key, "h1/files/fd-26.11.1_2556_sol_h1_2026_11_26_GMT_00/2026/11/30/20261130T110000Z-7.log.zst")

    def test_journal_line(self):
        entry = {"__REALTIME_TIMESTAMP": str(T0 * 1000000 + 42), "_HOSTNAME": "h1",
                 "SYSLOG_IDENTIFIER": "sshd", "_PID": "7", "MESSAGE": "hello"}
        self.assertEqual(la.journal_line(entry), "2026-11-30T11:00:00.000042+00:00 h1 sshd[7]: hello\n")

    def test_binary_message(self):
        self.assertEqual(la.message_text([104, 105, 255]), "hi�")

    def test_rest_of_journal_skips_archived_units(self):
        lines = [json.dumps({"__REALTIME_TIMESTAMP": str(T0 * 1000000), "_SYSTEMD_UNIT": u, "MESSAGE": u}) + "\n"
                 for u in ("agave.service", "ssh.service")]
        out = io.BytesIO()
        la.write_rest_of_journal(lines, {"agave.service"}, out)
        self.assertEqual(out.getvalue().decode().count("\n"), 1)
        self.assertIn("ssh.service", out.getvalue().decode())

    def test_last_line_end(self):
        def end(data, start, block):
            return la.last_line_end(io.BytesIO(data), start, len(data), block)
        self.assertEqual(end(b"a\nb\nhalf", 0, 1 << 20), 4)
        # The newline sits two blocks before the end.
        self.assertEqual(end(b"a\nb\nhalf", 0, 2), 4)
        self.assertEqual(end(b"half", 0, 2), 0)
        # Nothing new after the stored offset.
        self.assertEqual(end(b"a\nb\nhalf", 4, 2), 4)

    def test_copy_range_in_blocks(self):
        out = io.BytesIO()
        la.copy_range(io.BytesIO(b"0123456789"), 2, 9, out, block=3)
        self.assertEqual(out.getvalue(), b"2345678")


STUB_JOURNALCTL = """#!/usr/bin/env python3
import json, sys
args = sys.argv[1:]
since = int(next(a for a in args if a.startswith("--since=@"))[9:])
if "--unit" in args:
    if args[args.index("--unit") + 1] == "agave.service":
        print(f"[{since}] INFO  agave line")
else:
    for unit, msg in (("agave.service", "agave line"), ("ssh.service", "ssh line")):
        print(json.dumps({"__REALTIME_TIMESTAMP": str(since * 1000000), "_SYSTEMD_UNIT": unit,
                          "SYSLOG_IDENTIFIER": unit.split(".")[0], "_HOSTNAME": "h1", "MESSAGE": msg}))
"""


class FakeS3(http.server.BaseHTTPRequestHandler):
    objects = {}
    fail = False

    def do_PUT(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if FakeS3.fail or not self.headers.get("Authorization", "").startswith("AWS4-HMAC-SHA256 Credential=KEYID/"):
            self.send_response(403)
        else:
            FakeS3.objects[self.path] = body
            self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


@unittest.skipUnless(shutil.which("curl") and shutil.which("zstd"), "needs curl and zstd")
class EndToEndTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "bin").mkdir()
        stub = self.tmp / "bin/journalctl"
        stub.write_text(STUB_JOURNALCTL)
        stub.chmod(0o755)
        for d in ("state", "work", "textfile"):
            (self.tmp / d).mkdir()
        self.log = self.tmp / "fd+00.log"
        self.log.write_bytes(b"one\ntwo\npart")
        self.server = http.server.HTTPServer(("127.0.0.1", 0), FakeS3)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        FakeS3.objects = {}
        FakeS3.fail = False
        self.cfg = self.tmp / "config.json"
        self.cfg.write_text(json.dumps({
            "endpoint": f"http://127.0.0.1:{self.server.server_port}/bucket", "region": "eu-west-1",
            "prefix": "h1", "units": ["agave.service", "firedancer.service"], "journal_enabled": True,
            "files": [str(self.tmp / "*.log")], "max_catchup_hours": 72, "zstd_level": 3,
            "textfile_dir": str(self.tmp / "textfile"), "state_dir": str(self.tmp / "state"),
            "work_dir": str(self.tmp / "work"),
        }))

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        shutil.rmtree(self.tmp)

    def run_script(self):
        env = dict(os.environ, PATH=f"{self.tmp / 'bin'}:{os.environ['PATH']}",
                   AWS_ACCESS_KEY_ID="KEYID", AWS_SECRET_ACCESS_KEY='se"cret')
        return subprocess.run([sys.executable, str(SCRIPT), str(self.cfg)], env=env, capture_output=True, text=True)

    def unpack(self, key):
        return subprocess.run(["zstd", "-dc"], input=FakeS3.objects[key], capture_output=True, check=True).stdout

    def test_uploads_hour_and_file_lines_and_retries(self):
        FakeS3.fail = True
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("se\"cret", result.stderr)
        metrics = (self.tmp / "textfile/ops_log_archive.prom").read_text()
        self.assertIn("ops_log_archive_last_run_success 0", metrics)

        FakeS3.fail = False
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        keys = sorted(FakeS3.objects)
        unit_key = next(k for k in keys if "/agave.service/" in k)
        journal_key = next(k for k in keys if "/journal/" in k)
        file_key = next(k for k in keys if "/files/fd_00.log/" in k)
        # A unit without lines in that hour gets no object.
        self.assertFalse([k for k in keys if "/firedancer.service/" in k])
        self.assertIn(b"INFO  agave line", self.unpack(unit_key))
        self.assertIn(b"ssh line", self.unpack(journal_key))
        self.assertNotIn(b"agave line", self.unpack(journal_key))
        self.assertEqual(self.unpack(file_key), b"one\ntwo\n")
        metrics = (self.tmp / "textfile/ops_log_archive.prom").read_text()
        self.assertIn("ops_log_archive_last_run_success 1", metrics)
        self.assertIn("ops_log_archive_last_success_timestamp_seconds", metrics)

        # The next run uploads only the new lines of the file and no hour twice.
        FakeS3.objects = {}
        with open(self.log, "ab") as f:
            f.write(b"ial\nthree\n")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual([self.unpack(k) for k in FakeS3.objects], [b"partial\nthree\n"])


if __name__ == "__main__":
    unittest.main()
