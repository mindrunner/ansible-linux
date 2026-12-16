"""app_caddy and app_dl run the same Caddy release unless the inventory says otherwise."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def default(role, name):
    return yaml.safe_load((ROOT / "roles" / role / "defaults/main.yaml").read_text())[name]


class CaddyVersion(unittest.TestCase):
    def test_one_release_for_both_roles(self):
        self.assertEqual(default("app_caddy", "app_caddy_version"), default("app_dl", "app_dl_caddy_version"))

    def test_both_read_the_shared_variable(self):
        self.assertIn("host_caddy_version", default("app_caddy", "app_caddy_version"))


if __name__ == "__main__":
    unittest.main()
