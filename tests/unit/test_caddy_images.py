"""The Caddy images of app_caddy and app_dl take a digest, and the defaults stay as they were."""

import re
import unittest
from pathlib import Path

import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

ROOT = Path(__file__).resolve().parents[2]
IMAGE = "caddy:2.11.9@sha256:" + "a" * 64
BUILDER = "caddy:2.11.9-builder@sha256:" + "b" * 64


def trusted(value):
    return trust_as_template(value) if isinstance(value, str) else value


def render(role, template, **variables):
    defaults = yaml.safe_load((ROOT / "roles" / role / "defaults/main.yaml").read_text())
    merged = {key: trusted(value) for key, value in {**defaults, **variables}.items()}
    text = (ROOT / "roles" / role / "templates" / template).read_text()
    return Templar(DataLoader(), variables=merged).template(trust_as_template(text))


def stages(role, **variables):
    return re.findall(r"^FROM (\S+)", render(role, "Dockerfile.j2", **variables), re.MULTILINE)


def built_tag(**variables):
    text = render("app_caddy", "docker-compose.yml.j2", app_caddy_tls_mode="hetzner_dns", **variables)
    return yaml.safe_load(text)["services"]["caddy"]["image"]


class CaddyImages(unittest.TestCase):
    def test_defaults(self):
        for role in ("app_caddy", "app_dl"):
            self.assertEqual(stages(role, host_caddy_version="2.11.9"), ["caddy:2.11.9-builder", "caddy:2.11.9"])

    def test_digests_reach_both_stages(self):
        for role, prefix in (("app_caddy", "app_caddy"), ("app_dl", "app_dl_caddy")):
            pins = {f"{prefix}_image": IMAGE, f"{prefix}_builder_image": BUILDER}
            self.assertEqual(stages(role, **pins), [BUILDER, IMAGE])

    def test_builder_default_drops_the_digest(self):
        self.assertEqual(stages("app_caddy", app_caddy_image=IMAGE)[0], "caddy:2.11.9-builder")
        self.assertEqual(stages("app_dl", app_dl_caddy_image=IMAGE)[0], "caddy:2.11.9-builder")

    def test_built_tag_without_a_digest_is_the_old_one(self):
        tag = built_tag(host_caddy_version="2.11.9", app_caddy_hetzner_plugin_version="v2.0.0")
        self.assertEqual(tag, "caddy-hetzner_dns:caddy-2.11.9-v2.0.0")

    def test_a_long_registry_path_still_gives_a_valid_tag(self):
        image = "registry.example.com/" + "a" * 90 + "/" + IMAGE
        self.assertRegex(built_tag(app_caddy_image=image), r"^caddy-hetzner_dns:[A-Za-z0-9_.-]{115}-[0-9a-f]{12}$")

    def test_every_digest_changes_the_built_tag(self):
        tags = {
            built_tag(),
            built_tag(app_caddy_image=IMAGE),
            built_tag(app_caddy_builder_image=BUILDER),
            built_tag(app_caddy_image=IMAGE, app_caddy_builder_image=BUILDER),
            built_tag(app_caddy_image=IMAGE, app_caddy_builder_image=BUILDER.replace("b" * 64, "c" * 64)),
        }
        self.assertEqual(len(tags), 5)
        for tag in tags:
            self.assertRegex(tag, r"^caddy-hetzner_dns:[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}$")


if __name__ == "__main__":
    unittest.main()
