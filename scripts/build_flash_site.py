#!/usr/bin/env python3
"""Build the static browser installer from the latest release directory."""

import html
import json
import re
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RELEASE_NAME = re.compile(r"N2K_Gateway_v(\d+)\.(\d+)\.(\d+)")
PROFILES = {
    "esp32-s3-generic": ("ESP32-S3 generic", "ESP32-S3"),
    "esp32dev-generic": ("Classic ESP32 generic", "ESP32"),
    "esp32-s3-generic-nolcd": ("ESP32-S3 generic (no LCD)", "ESP32-S3"),
    "esp32-s3-rs485-can": ("ESP32-S3 RS485-CAN", "ESP32-S3"),
    "esp32-s3-touch-lcd-4-can": ("ESP32-S3 Touch LCD 4 CAN", "ESP32-S3"),
    "esp32dev-wemos-oled": ("Wemos/Lolin32 OLED", "ESP32"),
    "esp32dev-ttgo": ("LilyGO TTGO T-Display", "ESP32"),
}
MAIN_PROFILES = {"esp32-s3-generic", "esp32dev-generic"}


def build_site(root: Path, output: Path) -> None:
    releases = []
    for path in (root / "release").iterdir():
        match = RELEASE_NAME.fullmatch(path.name)
        if path.is_dir() and match:
            releases.append((tuple(map(int, match.groups())), path))
    if not releases:
        raise ValueError("No versioned release directories found")

    version_parts, release = max(releases, key=lambda item: item[0])
    version = ".".join(map(str, version_parts))
    available = []
    for profile, (label, chip_family) in PROFILES.items():
        binary = release / f"factory_{profile}_v{version}.bin"
        if not binary.is_file():
            print(f"Not available in v{version}: {profile}")
            continue
        if binary.stat().st_size == 0:
            raise ValueError(f"Empty firmware file: {binary}")
        available.append((profile, label, chip_family, binary))

    if not available:
        raise ValueError(f"No supported factory firmware found in {release}")

    template = (root / "flash.html").read_text(encoding="utf-8")
    placeholders = ("<!-- VERSION -->", "<!-- INSTALL_OPTIONS -->",
                    "<!-- MORE_BOARDS_VISIBILITY -->", "<!-- MORE_BOARD_OPTIONS -->")
    if any(template.count(placeholder) != 1 for placeholder in placeholders):
        raise ValueError("Installer template must contain each placeholder exactly once")

    (output / "manifests").mkdir(parents=True, exist_ok=True)
    (output / "firmware").mkdir(parents=True, exist_ok=True)
    cards = []
    more_cards = []
    for profile, label, chip_family, binary in available:
        shutil.copy2(binary, output / "firmware" / binary.name)
        manifest = {
            "name": f"NMEA 2000 Gateway - {label}",
            "version": version,
            "new_install_prompt_erase": True,
            "builds": [{
                "chipFamily": chip_family,
                "parts": [{"path": f"../firmware/{binary.name}", "offset": 0}],
            }],
        }
        (output / "manifests" / f"{profile}.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
        )
        card = (
            f'<div class="card"><h3>{html.escape(label)}</h3>'
            f'<p>Profile: <code>{html.escape(profile)}</code></p>'
            f'<esp-web-install-button manifest="manifests/{profile}.json">'
            '<span slot="unsupported">This browser does not support Web Serial. '
            'Use Chrome or Edge on a computer.</span>'
            '<span slot="not-allowed">Open this page over HTTPS to install.</span>'
            '</esp-web-install-button></div>'
        )
        (cards if profile in MAIN_PROFILES else more_cards).append(card)

    page = template.replace("<!-- VERSION -->", f"v{html.escape(version)}")
    page = page.replace("<!-- INSTALL_OPTIONS -->", "\n  ".join(cards))
    page = page.replace("<!-- MORE_BOARDS_VISIBILITY -->", "" if more_cards else "hidden")
    page = page.replace("<!-- MORE_BOARD_OPTIONS -->", "\n    ".join(more_cards))
    (output / "flash.html").write_text(page, encoding="utf-8")
    print(f"Built installer for v{version} with {len(available)} profile(s)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/build_flash_site.py OUTPUT_DIRECTORY")
    build_site(ROOT, Path(sys.argv[1]))
