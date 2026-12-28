"""Exercise the role's guard, password expression and sudoers edits without root."""

import re
import secrets
from pathlib import Path

import pytest
import yaml
from ansible.template import Templar, trust_as_template
from passlib.hash import sha512_crypt

ROLE = Path(__file__).resolve().parents[2] / "roles/sys_users"
TASKS = yaml.safe_load((ROLE / "tasks/main.yaml").read_text())
BOOTSTRAP = yaml.safe_load((ROLE / "tasks/bootstrap.yaml").read_text())
DEFAULTS = yaml.safe_load((ROLE / "defaults/main.yaml").read_text())


def allows(**overrides):
    password = secrets.token_urlsafe(32)
    values = dict(ansible_user="ops", sys_users_become_user="ops",
                  sys_users_accounts=[{"username": "ops", "admin": True}, {"username": "sol"}],
                  sys_users_absent=[], sys_users_admin_nopasswd_enabled=False,
                  ansible_become_password=password, sys_users_become_password=password)
    values.update(overrides)
    t = Templar(variables=values)
    return all(t.evaluate_conditional(trust_as_template(expr))
               for task in TASKS[:2] for expr in task["ansible.builtin.assert"]["that"])


@pytest.mark.parametrize("bad", [
    {"ansible_user": "other"},
    {"sys_users_become_user": "root", "ansible_user": "root"},
    {"sys_users_accounts": [{"username": "ops", "admin": False}]},
    {"sys_users_accounts": [{"username": "ops", "admin": "false"}]},
    {"sys_users_accounts": [{"username": "ops", "admin": True}] * 2},
    {"sys_users_absent": ["ops"]},
    {"sys_users_admin_nopasswd_enabled": True},
    {"sys_users_become_password": "different"},
    {"sys_users_become_password": "", "ansible_become_password": ""},
    {"sys_users_become_password": "a\nb", "ansible_become_password": "a\nb"},
])
def test_guard(bad):
    assert allows()
    assert not allows(**bad)


def test_authenticated_access_precedes_cleanup():
    password = secrets.token_urlsafe(32)
    update, = [task for task in TASKS if task.get("ansible.builtin.user", {}).get("name") == "{{ sys_users_become_user }}"]
    cleanup, = [task for task in TASKS if task.get("ansible.builtin.include_tasks") == "bootstrap.yaml"]
    remove, = [task for task in TASKS if task.get("ansible.builtin.file", {}).get("path") == "{{ sys_users_sudoers_file }}"]
    assert TASKS.index(update) < TASKS.index(cleanup) < TASKS.index(remove)
    assert DEFAULTS["sys_users_become_user"] == ""
    assert update["when"] == cleanup["when"] == "sys_users_become_user | length > 0"
    assert update["no_log"] and TASKS[1]["no_log"]

    def render(host):
        t = Templar(variables={"inventory_hostname": host, "ansible_become_password": password,
                               "sys_users_become_password": trust_as_template(DEFAULTS["sys_users_become_password"])})
        return t.template(trust_as_template(update["ansible.builtin.user"]["password"]))

    hashed = render("host-a")
    assert sha512_crypt.verify(password, hashed)
    assert hashed == render("host-a")
    assert hashed != render("host-b")


@pytest.mark.parametrize("admin, other", [("sudo", "wheel"), ("wheel", "sudo"), ("admins.test", "sudo")])
def test_only_managed_grants_are_removed(admin, other):
    t = Templar(variables={"sys_users_become_user": "ops", "sys_users_admin_group": admin})
    task = BOOTSTRAP[1]
    edit = task["ansible.builtin.lineinfile"]
    assert edit["state"] == "absent"
    assert edit["validate"] == "visudo -cf %s"
    assert {item["path"] for item in task["loop"]} == {
        "/etc/sudoers.d/90-cloud-init-users", "/etc/sudoers.d/90-netboot-admin", "/etc/sudoers",
    }
    for entry in task["loop"]:
        item = {"path": entry["path"], "subject": t.template(trust_as_template(entry["subject"]))}
        renderer = Templar(variables={"item": item})
        path = renderer.template(trust_as_template(edit["path"]))
        assert path == entry["path"]
        pattern = re.compile(renderer.template(trust_as_template(edit["regexp"])))
        name = f"%{admin}" if path == "/etc/sudoers" else "ops"
        for run_as in ("(ALL)", "(ALL:ALL)", "(root)", "(root:root)", "( ALL : ALL )", ""):
            assert pattern.search(f" {name} ALL = {run_as} NOPASSWD: ALL # installer")
        assert pattern.search(f"{name} ALL=(ALL) NOPASSWD:ALL")
        for line in [f"{name} ALL=(ALL) ALL", f"{name} ALL=(sol) NOPASSWD: ALL",
                     f"{name} ALL=(root) NOPASSWD: /usr/bin/id", f"# {name} ALL=(ALL) NOPASSWD:ALL",
                     f"{name} ALL=(ALL) NOPASSWD: ALL, !/usr/bin/id", "operator ALL=(ALL) NOPASSWD: ALL",
                     f"%{other} ALL=(ALL) NOPASSWD: ALL", "%adminsXtest ALL=(ALL) NOPASSWD: ALL"]:
            assert not pattern.search(line)


RETIRE = yaml.safe_load((ROLE / "tasks/retire_group.yaml").read_text())


def test_group_cleanup_requires_explicit_opt_in():
    assert DEFAULTS["sys_users_retire_empty_admin_group"] == ""
    include, = [task for task in TASKS if task.get("ansible.builtin.include_tasks") == "retire_group.yaml"]
    assert include["when"] == "sys_users_retire_empty_admin_group | length > 0"
    assert TASKS.index(include) < next(i for i, task in enumerate(TASKS) if "ansible.builtin.user" in task)
    assert RETIRE[2]["when"] == "_sys_users_retired_grant.matched > 0"
    edit = RETIRE[2]["block"][-1]["ansible.builtin.lineinfile"]
    assert edit["regexp"] == RETIRE[1]["ansible.builtin.find"]["contains"]
    assert edit["path"] == "/etc/sudoers"
    assert edit["state"] == "absent"
    assert edit["validate"] == "visudo -cf %s"
    t = Templar(variables={"sys_users_retire_empty_admin_group": "wheel"})
    rule = re.compile(t.template(trust_as_template(edit["regexp"])))
    assert rule.search("%wheel ALL=(ALL) NOPASSWD: ALL")
    assert not rule.search("%sudo ALL=(ALL) NOPASSWD: ALL")
    assert not rule.search("%wheel ALL=(ALL) NOPASSWD: /usr/bin/id")


@pytest.mark.parametrize("admin, groups, login_gid, allowed", [
    ("sudo", {}, "1000", True),
    ("sudo", {"wheel": ["x", "10", ""]}, "1000", True),
    ("sudo", {"wheel": ["x", "10", "ops"]}, "1000", False),
    ("sudo", {"wheel": ["x", "10", ""]}, "10", False),
    ("sudo", {"wheel": ["x", "10", ""], "staff": ["x", "10", ""]}, "1000", False),
    ("wheel", {"wheel": ["x", "10", ""]}, "1000", False),
    ("missing", {}, "1000", False),
])
def test_former_group_membership(admin, groups, login_gid, allowed):
    values = {"sys_users_retire_empty_admin_group": "wheel", "sys_users_become_user": "ops",
              "sys_users_admin_group": admin, "_sys_users_groups": {"sudo": ["x", "27", "ops"], **groups},
              "_sys_users_logins": {"ops": ["x", "1000", login_gid, "", "/home/ops", "/bin/sh"]},
              "_sys_users_old_group": groups.get("wheel"),
              "_sys_users_lookup": {"ansible_facts": {"getent_group": {"wheel": groups.get("wheel")}}}}
    t = Templar(variables=values)
    assert all(t.evaluate_conditional(trust_as_template(expr))
               for task in (RETIRE[0], RETIRE[2]["block"][-2])
               for expr in task["ansible.builtin.assert"]["that"]) == allowed
