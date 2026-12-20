"""Run the role's boot entry edits twice against local files without bootctl."""

import subprocess
from pathlib import Path

import yaml

ROLE = Path(__file__).resolve().parents[2] / "roles/sys_bootloader"


def test_systemd_boot_options(tmp_path):
    cases = [
        ("title Linux\noptions root=UUID=a loglevel=7 ignore_loglevel ro\n",
         ["loglevel=4", "audit=0"], "title Linux\noptions root=UUID=a ro loglevel=4 audit=0\n"),
        ("options\troot=UUID=a ignore_loglevel\nlinux /kernel\noptions loglevel=7 driver.loglevel=5\n",
         ["loglevel=4"], "linux /kernel\noptions root=UUID=a driver.loglevel=5 loglevel=4\n"),
        ("options loglevel=7 ignore_loglevel\n", ["ro"], "options loglevel=7 ignore_loglevel ro\n"),
        ('options root=UUID=a label="a  b loglevel=7 x x" initrd=A initrd=a\noptions ro ignore_loglevel\n',
         ["loglevel=4", "ro"], 'options root=UUID=a label="a  b loglevel=7 x x" initrd=A initrd=a ro loglevel=4\n'),
        ("options loglevel=7\noptions ignore_loglevel\n", ["ro"], "options loglevel=7 ignore_loglevel ro\n"),
        ("options loglevel=4\n", ["loglevel=6", "ignore_loglevel"], "options loglevel=6 ignore_loglevel\n"),
    ]
    tasks = yaml.safe_load((ROLE / "tasks/systemd_boot.yaml").read_text())
    edits = tasks[next(i for i, t in enumerate(tasks) if "ansible.builtin.slurp" in t):]
    play = {"hosts": "localhost", "connection": "local", "gather_facts": False, "tasks": [],
            "handlers": [{"name": "Update systemd-boot", "ansible.builtin.debug": {"msg": "Skipped bootctl"}}]}
    for i, (before, params, _) in enumerate(cases):
        entry = tmp_path / f"{i}.conf"
        entry.write_text(before)
        play["tasks"].append({"block": edits, "vars": {
            "_sys_bootloader_entry_paths": [str(entry)], "sys_bootloader_parameters": params,
        }})
    playbook = tmp_path / "edit.yaml"
    playbook.write_text(yaml.safe_dump([play]))
    for run in range(2):
        result = subprocess.run(["ansible-playbook", "-i", "localhost,", str(playbook)],
                                text=True, capture_output=True)
        assert result.returncode == 0, result.stdout + result.stderr
        for i, (_, _, after) in enumerate(cases):
            assert (tmp_path / f"{i}.conf").read_text() == after
        if run:
            assert "changed=0" in result.stdout
