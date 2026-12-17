"""Tests for the sys-kernel helper of sys_kernel (GRUB entry parsing, boot plan, arguments)."""

import importlib.machinery
import io
import importlib.util
import subprocess
import tempfile
import unittest

import yaml
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
loader = importlib.machinery.SourceFileLoader("sys_kernel", str(ROOT / "roles/sys_kernel/files/sys-kernel"))
spec = importlib.util.spec_from_loader("sys_kernel", loader)
sk = importlib.util.module_from_spec(spec)
loader.exec_module(sk)

UUID = "0b5c3a52-1c4e-4d7e-9a43-0c1f3f0d9e11"


def entry(title, entry_id, kernel, indent="\t"):
    # Shape of util/grub.d/10_linux.in linux_entry() output (grub2 2.12).
    return (
        f"{indent}menuentry '{title}' --class ubuntu --class gnu-linux --class gnu --class os "
        f"$menuentry_id_option '{entry_id}' {{\n"
        f"{indent}\trecordfail\n"
        f"{indent}\tload_video\n"
        f"{indent}\tif [ x$feature_platform_search_hint = xy ]; then\n"
        f"{indent}\t  search --no-floppy --fs-uuid --set=root {UUID}\n"
        f"{indent}\tfi\n"
        f"{indent}\tlinux\t{kernel} root=UUID={UUID} ro plymouth.enable=0\n"
        f"{indent}\tinitrd\t{kernel.replace('vmlinuz', 'initrd.img')}\n"
        f"{indent}}}\n"
    )


def grub_cfg(releases, prefix="/boot", submenu=True):
    out = [
        "function savedefault {\n\tif [ -z \"${boot_once}\" ]; then\n\t  saved_entry=\"${chosen}\"\n\tfi\n}\n",
        "### BEGIN /etc/grub.d/10_linux ###\n",
    ]
    indent = "\t" if submenu else ""
    if submenu:
        out.append(entry("Ubuntu", f"gnulinux-simple-{UUID}", f"{prefix}/vmlinuz-{releases[0]}", indent=""))
        out.append(f"submenu 'Advanced options for Ubuntu' $menuentry_id_option 'gnulinux-advanced-{UUID}' {{\n")
    for release in releases:
        out.append(entry(f"Ubuntu, with Linux {release}", f"gnulinux-{release}-advanced-{UUID}",
                         f"{prefix}/vmlinuz-{release}", indent))
        out.append(entry(f"Ubuntu, with Linux {release} (recovery mode)", f"gnulinux-{release}-recovery-{UUID}",
                         f"{prefix}/vmlinuz-{release}", indent))
    if submenu:
        out.append("}\n")
    out.append("### END /etc/grub.d/10_linux ###\n")
    out.append(f"menuentry 'UEFI Firmware Settings' $menuentry_id_option 'uefi-firmware' {{\n\tfwsetup\n}}\n")
    return "".join(out)


RELEASES = ["7.3.5-custom1", "7.0.0-44-generic", "7.0.0-43-generic", "6.18.64-custom1"]


def path(release, submenu=True):
    leaf = f"gnulinux-{release}-advanced-{UUID}"
    return f"gnulinux-advanced-{UUID}>{leaf}" if submenu else leaf


class ParseTest(unittest.TestCase):
    def test_submenu_with_boot_in_root(self):
        entries = sk.parse_grub_cfg(grub_cfg(RELEASES))
        self.assertEqual(entries, {r: path(r) for r in RELEASES})

    def test_separate_boot_partition(self):
        # raid0 netboot profile: /boot is its own filesystem, paths are /vmlinuz-*.
        entries = sk.parse_grub_cfg(grub_cfg(RELEASES, prefix=""))
        self.assertEqual(entries, {r: path(r) for r in RELEASES})

    def test_submenu_disabled(self):
        entries = sk.parse_grub_cfg(grub_cfg(RELEASES, submenu=False))
        self.assertEqual(entries, {r: path(r, submenu=False) for r in RELEASES})

    def test_newest_distro(self):
        self.assertEqual(sk.newest(["7.0.0-9-generic", "7.0.0-44-generic", "7.0.0-43-generic"]), "7.0.0-44-generic")
        self.assertEqual(sk.newest(["6.12.48+deb13-amd64", "6.12.57+deb13-amd64"]), "6.12.57+deb13-amd64")
        self.assertIsNone(sk.newest([]))


def state(**kw):
    st = {
        "running": "7.0.0-44-generic",
        "entries": {r: path(r) for r in RELEASES},
        "saved_entry": "",
        "next_entry": "",
        "custom": ["6.18.64-custom1", "7.3.5-custom1"],
        "distro": "7.0.0-44-generic",
    }
    st.update(kw)
    return st


class RoleTest(unittest.TestCase):
    def test_cleanup_and_boot_command(self):
        role = ROOT / "roles/sys_kernel"
        tasks = yaml.safe_load((role / "tasks/main.yaml").read_text())
        cleanup = next(t for t in tasks if "_sys_kernel_purge" in t.get("ansible.builtin.set_fact", {}))
        boot = next(
            t for block in tasks for t in block.get("block", []) if t.get("register") == "_sys_kernel_boot"
        )
        cmd = boot["ansible.builtin.command"]["cmd"]
        defaults = yaml.safe_load((role / "defaults/main.yaml").read_text())
        # Exercise the real task and render the command without calling GRUB.
        checks = []
        for running, enabled, distro, missing, expected in [
            ("old", False, False, None, ["prior"]),
            ("old", True, False, None, ["prior"]),
            ("new", True, False, None, ["old"]),
            ("new", True, True, None, ["old", "prior"]),
            ("new", False, False, None, ["old", "prior"]),
            ("new", True, False, "prior", ["prior"]),
            ("prior", True, False, "prior", []),
        ]:
            custom = ["old", "prior", "new", "extra"]
            entries = {name: path(name) for name in custom if name != missing}
            variables = dict(_sys_kernel_distro_mode=distro, _sys_kernel_target="new",
                             _sys_kernel_wanted=["extra"] if distro else ["new", "extra"],
                             _sys_kernel_state=dict(custom=custom, running=running, entries=entries))
            if enabled:
                variables.update(sys_kernel_permanent_enabled=True, sys_kernel_keep_previous_enabled=True)
            checks.append(dict(vars=variables, block=[
                cleanup,
                {"ansible.builtin.set_fact": {"rendered_cmd": cmd}},
                {"ansible.builtin.assert": {"that": [
                    f"_sys_kernel_purge == {expected!r}",
                    f"rendered_cmd.endswith(' --permanent') == {enabled or distro}",
                ]}},
            ]))
        play = dict(hosts="localhost", gather_facts=False, vars=defaults, tasks=checks)
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp, "policy.yaml")
            file.write_text(yaml.safe_dump([play]))
            run = subprocess.run(["ansible-playbook", "-i", "localhost,", str(file)],
                                 text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)


class PlanTest(unittest.TestCase):
    def test_first_trial_pins_running_kernel_first(self):
        msg, cmds = sk.plan_boot(state(), "6.18.64-custom1", permanent=False)
        self.assertTrue(msg.startswith("trial:"))
        self.assertEqual(cmds, [["grub-set-default", path("7.0.0-44-generic")],
                                ["grub-reboot", path("6.18.64-custom1")]])

    def test_trial_keeps_valid_saved_entry(self):
        msg, cmds = sk.plan_boot(state(saved_entry=path("7.0.0-44-generic")), "6.18.64-custom1", permanent=False)
        self.assertEqual(cmds, [["grub-reboot", path("6.18.64-custom1")]])

    def test_stale_saved_entry_is_replaced_before_trial(self):
        msg, cmds = sk.plan_boot(state(saved_entry=path("6.8.0-1-generic")), "7.3.5-custom1", permanent=False)
        self.assertEqual(cmds[0], ["grub-set-default", path("7.0.0-44-generic")])

    def test_trial_already_armed(self):
        st = state(saved_entry=path("7.0.0-44-generic"), next_entry=path("6.18.64-custom1"))
        msg, cmds = sk.plan_boot(st, "6.18.64-custom1", permanent=False)
        self.assertTrue(msg.startswith("unchanged:"))
        self.assertEqual(cmds, [])

    def test_running_release_is_promoted(self):
        st = state(running="6.18.64-custom1", saved_entry=path("7.0.0-44-generic"))
        msg, cmds = sk.plan_boot(st, "6.18.64-custom1", permanent=False)
        self.assertEqual(cmds, [["grub-set-default", path("6.18.64-custom1")]])

    def test_permanent_custom_switch_without_trial(self):
        target = "6.18.64-custom1"
        for pending in ("", path(target)):
            _, cmds = sk.plan_boot(state(next_entry=pending), target, permanent=True)
            self.assertEqual(cmds, [["grub-set-default", path(target)]])

    def test_switch_removes_conflicting_next_entry_after_saving(self):
        target = "6.18.64-custom1"
        st = state(next_entry=path("7.3.5-custom1"))
        _, cmds = sk.plan_boot(st, target, permanent=True)
        self.assertEqual(cmds, [["grub-set-default", path(target)],
                                ["grub-editenv", str(sk.GRUBENV), "unset", "next_entry"]])

    def test_permanent_switch_to_distro(self):
        st = state(running="6.18.64-custom1", saved_entry=path("6.18.64-custom1"))
        msg, cmds = sk.plan_boot(st, "7.0.0-44-generic", permanent=True)
        self.assertEqual(cmds, [["grub-set-default", path("7.0.0-44-generic")]])

    def test_unchanged_default(self):
        msg, cmds = sk.plan_boot(state(saved_entry=path("7.3.5-custom1")), "7.3.5-custom1", permanent=False)
        self.assertTrue(msg.startswith("unchanged:"))
        self.assertEqual(cmds, [])

    def test_default_clears_other_pending_trial(self):
        st = state(saved_entry=path("7.3.5-custom1"), next_entry=path("6.18.64-custom1"))
        msg, cmds = sk.plan_boot(st, "7.3.5-custom1", permanent=False)
        self.assertEqual(cmds, [["grub-editenv", str(sk.GRUBENV), "unset", "next_entry"]])

    def test_missing_entry_fails(self):
        with self.assertRaises(SystemExit):
            sk.plan_boot(state(), "7.4.1-custom1", permanent=False)


# dpkg-query output of an Ubuntu 26.04 host with the generic and HWE
# metapackages, three distro kernels and two custom kernels.
UBUNTU_PACKAGES = [
    ("linux-base", "linux-base"),
    ("linux-firmware", "linux-firmware"),
    ("linux-generic", "linux-meta"),
    ("linux-generic-hwe-26.04", "linux-meta-hwe-26.04"),
    ("linux-image-generic", "linux-meta"),
    ("linux-image-generic-hwe-26.04", "linux-meta-hwe-26.04"),
    ("linux-headers-generic", "linux-meta"),
    ("linux-libc-dev", "linux"),
    ("linux-tools-common", "linux"),
] + [
    (f"{prefix}{abi}{suffix}", source)
    for abi in ("7.0.0-42", "7.0.0-43", "7.0.0-44")
    for prefix, suffix, source in (
        ("linux-image-", "-generic", "linux-signed"),
        ("linux-modules-", "-generic", "linux"),
        ("linux-main-modules-zfs-", "-generic", "linux-main-signed"),
        ("linux-headers-", "", "linux"),
        ("linux-headers-", "-generic", "linux"),
        ("linux-tools-", "", "linux"),
        ("linux-tools-", "-generic", "linux"),
    )
] + [
    ("linux-image-6.18.64-custom1", "linux-custom"),
    ("linux-image-7.3.5-custom1", "linux-custom"),
    ("linux-headers-7.3.5-custom1", "linux-custom"),
]

DEBIAN_PACKAGES = [
    ("linux-base", "linux-base"),
    ("linux-image-amd64", "linux-signed-amd64"),
    ("linux-headers-amd64", "linux"),
    ("linux-image-6.12.48+deb13-amd64", "linux-signed-amd64"),
    ("linux-image-6.12.57+deb13-amd64", "linux-signed-amd64"),
    ("linux-headers-6.12.48+deb13-amd64", "linux"),
    ("linux-headers-6.12.48+deb13-common", "linux"),
    ("linux-kbuild-6.12.48+deb13", "linux"),
    ("linux-headers-6.12.57+deb13-amd64", "linux"),
    ("linux-headers-6.12.57+deb13-common", "linux"),
    ("linux-kbuild-6.12.57+deb13", "linux"),
    ("linux-image-6.18.64-custom1", "linux-custom"),
]

UBUNTU_RELEASES = ["7.3.5-custom1", "7.0.0-44-generic", "7.0.0-43-generic", "7.0.0-42-generic", "6.18.64-custom1"]


def ubuntu_state(**kw):
    st = state(entries={r: path(r) for r in UBUNTU_RELEASES}, running="6.18.64-custom1",
               saved_entry=path("6.18.64-custom1"))
    st.update(kw)
    return st


def abi_packages(abi):
    return sorted(p for p, _ in UBUNTU_PACKAGES if p.endswith((f"-{abi}", f"-{abi}-generic")))


class DistroCleanupTest(unittest.TestCase):
    def test_metapackages(self):
        self.assertEqual(sk.meta_packages(UBUNTU_PACKAGES, "linux-custom"), [
            "linux-generic", "linux-generic-hwe-26.04", "linux-headers-generic",
            "linux-image-generic", "linux-image-generic-hwe-26.04"])
        self.assertEqual(sk.meta_packages(DEBIAN_PACKAGES, "linux-custom"),
                         ["linux-headers-amd64", "linux-image-amd64"])

    def test_release_packages(self):
        self.assertEqual(sk.release_packages("7.0.0-43-generic", UBUNTU_PACKAGES, "linux-custom"),
                         abi_packages("7.0.0-43"))
        self.assertEqual(sk.release_packages("6.12.48+deb13-amd64", DEBIAN_PACKAGES, "linux-custom"), [
            "linux-headers-6.12.48+deb13-amd64", "linux-headers-6.12.48+deb13-common",
            "linux-image-6.12.48+deb13-amd64", "linux-kbuild-6.12.48+deb13"])

    def test_running_custom_keeps_newest_distro(self):
        plan = sk.distro_cleanup(ubuntu_state(), UBUNTU_PACKAGES, "linux-custom", auto=set(), relations=[])
        self.assertEqual(plan["keep"], ["7.0.0-44-generic"])
        self.assertEqual(plan["purge"], sorted(abi_packages("7.0.0-42") + abi_packages("7.0.0-43")))
        self.assertFalse(any("custom" in p for p in plan["purge"] + plan["meta"]))

    def test_running_and_saved_distro_stay(self):
        # First trial of a custom kernel on a host that runs an older distro
        # kernel: the running one is the saved default and the fallback.
        st = ubuntu_state(running="7.0.0-42-generic", saved_entry=path("7.0.0-42-generic"),
                          next_entry=path("7.3.5-custom1"))
        plan = sk.distro_cleanup(st, UBUNTU_PACKAGES, "linux-custom", auto=set(), relations=[])
        self.assertEqual(plan["keep"], ["7.0.0-42-generic", "7.0.0-44-generic"])
        self.assertEqual(plan["purge"], abi_packages("7.0.0-43"))

    def test_pending_distro_entry_stays(self):
        st = ubuntu_state(next_entry=path("7.0.0-43-generic"))
        plan = sk.distro_cleanup(st, UBUNTU_PACKAGES, "linux-custom", auto=set(), relations=[])
        self.assertEqual(plan["keep"], ["7.0.0-43-generic", "7.0.0-44-generic"])

    def test_kept_packages_marked_manual(self):
        auto = {"linux-image-7.0.0-44-generic", "linux-modules-7.0.0-44-generic",
                "linux-image-7.0.0-42-generic", "linux-image-7.3.5-custom1"}
        plan = sk.distro_cleanup(ubuntu_state(), UBUNTU_PACKAGES, "linux-custom", auto=auto, relations=[])
        self.assertEqual(plan["mark_manual"],
                         ["linux-image-7.0.0-44-generic", "linux-modules-7.0.0-44-generic"])

    def test_what_metapackages_pulled_in_is_marked_manual(self):
        # linux-image-generic of Ubuntu 26.04 depends on the microcode
        # packages, linux-generic recommends ubuntu-kernel-accessories.
        relations = sk.parse_relations(
            "linux-image-7.0.0-44-generic, linux-firmware, intel-microcode, amd64-microcode, "
            "linux-image-generic (= 7.0.0-44.44), linux-headers-7.0.0-42 | linux-headers-generic, "
            "ubuntu-kernel-accessories:any")
        auto = {"intel-microcode", "amd64-microcode", "ubuntu-kernel-accessories", "linux-headers-7.0.0-42",
                "linux-image-7.0.0-44-generic"}
        plan = sk.distro_cleanup(ubuntu_state(), UBUNTU_PACKAGES, "linux-custom", auto=auto, relations=relations)
        self.assertEqual(plan["mark_manual"], ["amd64-microcode", "intel-microcode", "linux-image-7.0.0-44-generic",
                                               "ubuntu-kernel-accessories"])

    def test_parse_relations(self):
        self.assertEqual(sk.parse_relations("a (>= 1) | b:any, c, "), ["a", "b", "c"])
        self.assertEqual(sk.parse_relations(", "), [])

    def test_shared_abi_packages_stay_with_kept_flavour(self):
        packages = UBUNTU_PACKAGES + [("linux-image-7.0.0-44-lowlatency", "linux-signed"),
                                      ("linux-modules-7.0.0-44-lowlatency", "linux")]
        st = ubuntu_state(entries={**ubuntu_state()["entries"], "7.0.0-44-lowlatency": path("7.0.0-44-lowlatency")},
                          distro="7.0.0-44-lowlatency", running="7.0.0-44-generic",
                          saved_entry=path("7.0.0-44-generic"))
        plan = sk.distro_cleanup(st, packages, "linux-custom", auto=set(), relations=[])
        self.assertNotIn("linux-headers-7.0.0-44", plan["purge"])
        self.assertNotIn("linux-image-7.0.0-44-generic", plan["purge"])

    def test_debian(self):
        st = state(entries={r: path(r) for r in ["6.18.64-custom1", "6.12.57+deb13-amd64", "6.12.48+deb13-amd64"]},
                   running="6.18.64-custom1", saved_entry=path("6.18.64-custom1"),
                   custom=["6.18.64-custom1"], distro="6.12.57+deb13-amd64")
        plan = sk.distro_cleanup(st, DEBIAN_PACKAGES, "linux-custom", auto=set(), relations=[])
        self.assertEqual(plan["keep"], ["6.12.57+deb13-amd64"])
        self.assertEqual(plan["meta"], ["linux-headers-amd64", "linux-image-amd64"])
        self.assertEqual(plan["purge"], sk.release_packages("6.12.48+deb13-amd64", DEBIAN_PACKAGES, "linux-custom"))

    def test_nothing_to_do(self):
        packages = [p for p in UBUNTU_PACKAGES
                    if p[1] not in ("linux-meta", "linux-meta-hwe-26.04") and "7.0.0-4" not in p[0]
                    or "7.0.0-44" in p[0]]
        plan = sk.distro_cleanup(ubuntu_state(), packages, "linux-custom", auto=set(), relations=[])
        self.assertEqual((plan["meta"], plan["purge"]), ([], []))


class ArgumentTest(unittest.TestCase):
    def setUp(self):
        self.seen = []
        self.orig_state = sk.state
        sk.state = lambda source_name: self.seen.append(source_name) or state(saved_entry=path("7.3.5-custom1"))

    def tearDown(self):
        sk.state = self.orig_state

    def test_default_source_name(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(sk.main(["sys-kernel", "state"]), 0)
        self.assertEqual(self.seen, ["linux-custom"])

    def test_source_name_option(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(sk.main(["sys-kernel", "--source-name", "linux-example", "boot", "7.3.5-custom1"]), 0)
        self.assertEqual(self.seen, ["linux-example"])
        self.assertTrue(out.getvalue().startswith("unchanged:"))

    def test_unknown_arguments(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(sk.main(["sys-kernel", "--source-name"]), 2)
            self.assertEqual(sk.main(["sys-kernel", "boot", "7.3.5-custom1", "--force"]), 2)


if __name__ == "__main__":
    unittest.main()
