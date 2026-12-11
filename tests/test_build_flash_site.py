import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build_flash_site", ROOT / "scripts/build_flash_site.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class BuildFlashSiteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "release").mkdir()
        (self.root / "flash.html").write_text((ROOT / "flash.html").read_text(), encoding="utf-8")
        self.output = self.root / "site"

    def add_release(self, version, profiles):
        release = self.root / "release" / f"N2K_Gateway_v{version}"
        release.mkdir()
        for profile in profiles:
            (release / f"factory_{profile}_v{version}.bin").write_bytes(
                f"{profile}-{version}".encode()
            )

    def test_root_page_redirects_to_readme(self):
        self.add_release("2.5.3", ["esp32-s3-generic"])
        builder.build_site(self.root, self.output)
        page = (self.output / "index.html").read_text()
        readme = "https://github.com/JaCharer/ESP32_NMEA2000_Multiprotocol_Gateway#readme"
        self.assertIn(f'<meta http-equiv="refresh" content="0; url={readme}">', page)
        self.assertIn(f'<a href="{readme}">', page)
        self.assertIn(
            'manifest="manifests/2.5.3/esp32-s3-generic.json"',
            (self.output / "flash.html").read_text(),
        )

    def test_numeric_latest_and_correct_manifests(self):
        self.add_release("2.9.0", ["esp32dev-generic"])
        self.add_release("2.10.0", ["esp32-s3-generic", "esp32dev-generic"])
        builder.build_site(self.root, self.output)

        page = (self.output / "flash.html").read_text()
        self.assertLess(page.index('value="2.10.0"'), page.index('value="2.9.0"'))
        self.assertIn('data-firmware-version="2.10.0">', page)
        self.assertIn('data-firmware-version="2.9.0" hidden>', page)
        for version, profile, family in (
            ("2.10.0", "esp32-s3-generic", "ESP32-S3"),
            ("2.10.0", "esp32dev-generic", "ESP32"),
            ("2.9.0", "esp32dev-generic", "ESP32"),
        ):
            manifest_dir = self.output / "manifests" / version
            manifest = json.loads((manifest_dir / f"{profile}.json").read_text())
            self.assertEqual(manifest["version"], version)
            self.assertEqual(manifest["builds"][0]["chipFamily"], family)
            part = manifest["builds"][0]["parts"][0]
            self.assertEqual(part["offset"], 0)
            self.assertEqual(
                (manifest_dir / part["path"]).read_bytes(),
                f"{profile}-{version}".encode(),
            )
            self.assertIn(f'manifest="manifests/{version}/{profile}.json"', page)
        latest = json.loads((self.output / "manifests/esp32dev-generic.json").read_text())
        self.assertEqual(latest["version"], "2.10.0")
        self.assertEqual(
            (self.output / "manifests" / latest["builds"][0]["parts"][0]["path"]).read_bytes(),
            b"esp32dev-generic-2.10.0",
        )

    def test_missing_profile_does_not_use_older_firmware(self):
        self.add_release("2.5.2", ["esp32dev-generic"])
        self.add_release("2.5.3", ["esp32-s3-generic"])
        builder.build_site(self.root, self.output)
        self.assertFalse((self.output / "manifests/esp32dev-generic.json").exists())
        self.assertFalse((self.output / "manifests/2.5.3/esp32dev-generic.json").exists())
        self.assertTrue((self.output / "manifests/2.5.2/esp32dev-generic.json").exists())
        page = (self.output / "flash.html").read_text()
        newest = page.split('data-firmware-version="2.5.3">', 1)[1]
        newest = newest.split('data-firmware-version="2.5.2" hidden>', 1)[0]
        self.assertNotIn("esp32dev-generic", newest)

    def test_latest_release_without_supported_firmware_fails(self):
        self.add_release("2.5.2", ["esp32dev-generic"])
        self.add_release("2.5.3", ["unsupported-board"])
        with self.assertRaisesRegex(ValueError, "No supported factory firmware"):
            builder.build_site(self.root, self.output)

    def test_all_profiles_use_matching_firmware_and_more_boards_group(self):
        profiles = {
            "esp32-s3-generic": "ESP32-S3",
            "esp32dev-generic": "ESP32",
            "esp32-s3-generic-nolcd": "ESP32-S3",
            "esp32-s3-rs485-can": "ESP32-S3",
            "esp32-s3-touch-lcd-4-can": "ESP32-S3",
            "esp32dev-wemos-oled": "ESP32",
            "esp32dev-ttgo": "ESP32",
        }
        self.add_release("2.5.3", profiles)
        builder.build_site(self.root, self.output)
        page = (self.output / "flash.html").read_text()
        primary, more = page.split("<details>", 1)
        self.assertIn("<summary>More boards</summary>", more)
        for profile, family in profiles.items():
            manifest_dir = self.output / "manifests/2.5.3"
            manifest = json.loads((manifest_dir / f"{profile}.json").read_text())
            self.assertEqual(manifest["builds"][0]["chipFamily"], family)
            part = manifest["builds"][0]["parts"][0]
            self.assertEqual(part["offset"], 0)
            self.assertEqual(
                (manifest_dir / part["path"]).read_bytes(),
                f"{profile}-2.5.3".encode(),
            )
            group = primary if profile in ("esp32-s3-generic", "esp32dev-generic") else more
            self.assertIn(f'manifest="manifests/2.5.3/{profile}.json"', group)

    def test_more_boards_hidden_without_additional_profiles(self):
        self.add_release("2.5.3", ["esp32-s3-generic"])
        builder.build_site(self.root, self.output)
        self.assertNotIn("<summary>More boards</summary>", (self.output / "flash.html").read_text())

    def test_only_additional_profiles_are_visible(self):
        self.add_release("2.5.3", ["esp32dev-ttgo"])
        builder.build_site(self.root, self.output)
        self.assertIn("<details open>", (self.output / "flash.html").read_text())

    def test_older_release_without_supported_firmware_is_skipped(self):
        self.add_release("2.5.2", ["unsupported-board"])
        self.add_release("2.5.3", ["esp32-s3-generic"])
        builder.build_site(self.root, self.output)
        self.assertNotIn('value="2.5.2"', (self.output / "flash.html").read_text())

    def test_empty_firmware_fails(self):
        self.add_release("2.5.3", ["esp32dev-generic"])
        binary = self.root / "release/N2K_Gateway_v2.5.3/factory_esp32dev-generic_v2.5.3.bin"
        binary.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "Empty firmware"):
            builder.build_site(self.root, self.output)


if __name__ == "__main__":
    unittest.main()
