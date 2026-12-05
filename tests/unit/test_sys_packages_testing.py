"""Tests for the pacman-testing helper of sys_packages (when to install from extra-testing)."""

import importlib.machinery
import importlib.util
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
loader = importlib.machinery.SourceFileLoader("pacman_testing", str(ROOT / "roles/sys_packages/files/pacman-testing"))
spec = importlib.util.spec_from_loader("pacman_testing", loader)
pt = importlib.util.module_from_spec(spec)
loader.exec_module(pt)


def cmp(a, b):
    """Stand-in for vercmp on the plain dotted versions the tests use."""
    def key(v):
        ver, rel = v.split("-")
        return [int(x) for x in ver.split(".")] + [int(rel)]
    return (key(a) > key(b)) - (key(a) < key(b))


class Decide(unittest.TestCase):
    def install(self, testing, stable, installed):
        return pt.decide("bitwarden", testing, stable, installed, cmp)["install"]

    def test_testing_ahead_of_installed_and_stable(self):
        self.assertTrue(self.install("2026.11.0-1", "2026.3.1-2", "2026.3.1-2"))

    def test_not_installed_yet(self):
        self.assertTrue(self.install("2026.11.0-1", "2026.3.1-2", None))

    def test_only_in_testing(self):
        self.assertTrue(self.install("1.0-1", None, None))

    def test_already_installed_from_testing(self):
        self.assertFalse(self.install("2026.11.0-1", "2026.3.1-2", "2026.11.0-1"))

    def test_newer_testing_build(self):
        self.assertTrue(self.install("2026.11.0-2", "2026.3.1-2", "2026.11.0-1"))

    def test_stable_caught_up(self):
        self.assertFalse(self.install("2026.11.0-1", "2026.11.0-1", "2026.11.0-1"))

    def test_stable_newer(self):
        self.assertFalse(self.install("2026.11.0-1", "2026.12.0-1", "2026.11.0-1"))

    def test_installed_newer_than_testing(self):
        self.assertFalse(self.install("2026.11.0-1", "2026.3.1-2", "2026.12.0-1"))

    def test_gone_from_testing(self):
        self.assertFalse(self.install(None, "2026.11.0-1", "2026.11.0-1"))


def completed(rc, stdout="", stderr=""):
    return mock.Mock(returncode=rc, stdout=stdout, stderr=stderr)


class SyncVersion(unittest.TestCase):
    def test_version(self):
        with mock.patch.object(pt, "run", return_value=completed(0, "2026.11.0-1\n")):
            self.assertEqual(pt.sync_version("extra-testing/bitwarden"), "2026.11.0-1")

    def test_target_not_found(self):
        with mock.patch.object(pt, "run", return_value=completed(1, stderr="error: target not found: foo\n")):
            self.assertIsNone(pt.sync_version("extra-testing/foo"))

    def test_database_not_found(self):
        # Check mode before the first run: pacman.conf has no [extra-testing] yet.
        with mock.patch.object(pt, "run", return_value=completed(1, stderr="error: database not found: extra-testing\n")):
            self.assertIsNone(pt.sync_version("extra-testing/foo"))

    def test_other_error(self):
        with mock.patch.object(pt, "run", return_value=completed(1, stderr="error: failed to init transaction\n")):
            with self.assertRaises(RuntimeError):
                pt.sync_version("extra-testing/foo")


if __name__ == "__main__":
    unittest.main()
