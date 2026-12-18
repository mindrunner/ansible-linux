"""Check the package toolchain and the rendered build-kernel on both paths."""

import os
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

import jinja2
import yaml

ROLE = Path(__file__).resolve().parents[2] / "roles" / "ops_kernel_build"


class KernelBuild(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)

    def test_interrupted_bootstrap_retries_from_a_clean_directory(self):
        # Substitute only the downloader. Exercise real staging and publication.
        downloader = self.directory / "debootstrap"
        downloader.write_text("""#!/bin/bash
set -eu
[[ $3 == --force-check-sig && $4 == --include=gcc,make && $5 == trixie ]]
mkdir -m 700 "$6"
touch "$6/tool"
chmod 6755 "$6/tool"
exit "$RESULT"
""")
        downloader.chmod(0o755)
        dest = self.directory / "debian"
        cmd = ["bash", ROLE / "files/bootstrap-toolchain", dest, "gcc,make"]
        env = dict(os.environ, PATH=f"{self.directory}:{os.environ['PATH']}")
        self.assertNotEqual(subprocess.run(cmd, env=dict(env, RESULT="1")).returncode, 0)
        self.assertEqual(list(self.directory.glob("debian*")), [])
        subprocess.run(cmd, env=dict(env, RESULT="0"), check=True)
        self.assertEqual((dest / "tool").stat().st_mode & 0o7777, 0o755)
        self.assertEqual(dest.stat().st_mode & 0o777, 0o755)

    def test_native_and_isolated_build_commands(self):
        env = jinja2.Environment(undefined=jinja2.StrictUndefined)
        env.filters["quote"] = shlex.quote
        template = env.from_string((ROLE / "templates/build-kernel.j2").read_text())
        context = yaml.safe_load((ROLE / "defaults/main.yaml").read_text())
        for family in ("Archlinux", "Debian"):
            with self.subTest(family=family):
                script = template.render(
                    context, ansible_facts={"os_family": family},
                    _ops_kernel_build_toolchain="/var/lib/test-toolchain",
                )
                subprocess.run(["bash", "-n"], input=script, text=True, check=True)
                # Obtain the actual command prefix without running make or fetching a kernel.
                setup = script[script.index("build_env=()"):script.index('"${build_env[@]}" make olddefconfig')]
                command = setup + 'printf "%s\\n" "${build_env[@]}" make'
                args = subprocess.check_output(
                    ["bash", "-c", command], text=True,
                    env=dict(os.environ, WORK="/path with space", VERSION="6.18.1"),
                ).splitlines()
                if family == "Debian":
                    self.assertEqual(args, ["make"])
                else:
                    self.assertEqual(args[0], "bwrap")
                    self.assertIn("--unshare-all", args)
                    self.assertNotIn("--share-net", args)
                    self.assertIn("--clearenv", args)
                    start = args.index("--ro-bind")
                    self.assertEqual(args[start + 1:start + 3], ["/var/lib/test-toolchain", "/"])
                    self.assertEqual(args[args.index("--bind"):], [
                        "--bind", "/path with space", "/mnt", "--chdir", "/mnt/linux-6.18.1", "make",
                    ])
