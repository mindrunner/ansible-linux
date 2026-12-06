"""Tests for the extra tailscaled instances of sys_tailscale.

The template unit and the tasks name the same paths in two places. These
tests keep them in step and check the settings file of an instance.
"""

import re
import unittest
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROLE = Path(__file__).resolve().parents[2] / "roles/sys_tailscale"


def env():
    return Environment(loader=FileSystemLoader(ROLE / "templates"), undefined=StrictUndefined, keep_trailing_newline=True)


def unit_lines(key):
    text = (ROLE / "templates/tailscaled@.service.j2").read_text()
    return [line.split("=", 1)[1] for line in text.splitlines() if line.startswith(key + "=")]


def tasks(name):
    return yaml.safe_load((ROLE / "tasks" / name).read_text())


class UnitTest(unittest.TestCase):
    def test_unit_has_no_template_variables(self):
        # systemd's ${TUN} must reach the unit as it is.
        self.assertEqual(env().get_template("tailscaled@.service.j2").render(), (ROLE / "templates/tailscaled@.service.j2").read_text())

    def test_start_and_cleanup_use_the_same_state_socket_and_interface(self):
        (start,) = unit_lines("ExecStart")
        (stop,) = unit_lines("ExecStopPost")
        for flag in ("--state=", "--socket=", "--tun="):
            self.assertEqual(re.search(flag + r"(\S+)", start).group(1), re.search(flag + r"(\S+)", stop).group(1), flag)
        self.assertIn("--cleanup", stop)
        self.assertIn("--port=${PORT}", start)
        self.assertIn("--tun=${TUN}", start)

    def test_unit_socket_is_the_socket_the_tasks_use(self):
        (start,) = unit_lines("ExecStart")
        unit_socket = re.search(r"--socket=(\S+)", start).group(1).replace("%i", "{{ _sys_tailscale_instance.name }}")
        include = next(t for t in tasks("instances.yaml") if "ansible.builtin.include_tasks" in t)
        self.assertEqual(include["vars"]["_sys_tailscale_instance_socket"], unit_socket)

    def test_runtime_and_state_directories_match_the_paths(self):
        (start,) = unit_lines("ExecStart")
        (runtime,) = unit_lines("RuntimeDirectory")
        (state,) = unit_lines("StateDirectory")
        self.assertIn(f"--socket=/run/{runtime}/", start)
        self.assertIn(f"--state=/var/lib/{state}/", start)

    def test_settings_file_reads_the_unit(self):
        (environment_file,) = unit_lines("EnvironmentFile")
        task = next(t for block in tasks("instance.yaml") for t in block.get("block", []) if t.get("name", "").startswith("Write the settings"))
        self.assertEqual(task["ansible.builtin.template"]["dest"], environment_file.replace("%i", "{{ _sys_tailscale_instance.name }}"))


class SettingsTest(unittest.TestCase):
    def test_settings_file(self):
        text = env().get_template("tailscale-instance.env.j2").render(
            _sys_tailscale_instance={"name": "example", "port": 41642},
            _sys_tailscale_instance_tun="tsexample",
        )
        self.assertEqual(
            [line for line in text.splitlines() if not line.startswith("#")],
            ["TUN=tsexample", "PORT=41642", "FLAGS="],
        )


if __name__ == "__main__":
    unittest.main()
