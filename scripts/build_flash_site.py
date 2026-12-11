#!/usr/bin/env python3
"""Build the static browser installer from the available release directories."""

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

    template = (root / "flash.html").read_text(encoding="utf-8")
    placeholders = ("<!-- VERSION_OPTIONS -->", "<!-- INSTALL_OPTIONS -->")
    if any(template.count(placeholder) != 1 for placeholder in placeholders):
        raise ValueError("Installer template must contain each placeholder exactly once")

    releases.sort(key=lambda item: item[0], reverse=True)
    (output / "manifests").mkdir(parents=True, exist_ok=True)
    (output / "firmware").mkdir(parents=True, exist_ok=True)
    options = []
    groups = []
    for index, (version_parts, release) in enumerate(releases):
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
            if index == 0:
                raise ValueError(f"No supported factory firmware found in {release}")
            print(f"Skipping v{version}: no supported factory firmware")
            continue

        manifest_dir = output / "manifests" / version
        manifest_dir.mkdir(parents=True, exist_ok=True)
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
                    "parts": [{"path": f"../../firmware/{binary.name}", "offset": 0}],
                }],
            }
            (manifest_dir / f"{profile}.json").write_text(
                json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
            )
            if index == 0:
                manifest["builds"][0]["parts"][0]["path"] = f"../firmware/{binary.name}"
                (output / "manifests" / f"{profile}.json").write_text(
                    json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
                )
            card = (
                f'<div class="card"><h3>{html.escape(label)}</h3>'
                f'<p>Profile: <code>{html.escape(profile)}</code></p>'
                f'<esp-web-install-button manifest="manifests/{version}/{profile}.json">'
                '<span slot="unsupported">This browser does not support Web Serial. '
                'Use Chrome or Edge on a computer.</span>'
                '<span slot="not-allowed">Open this page over HTTPS to install.</span>'
                '</esp-web-install-button></div>'
            )
            (cards if profile in MAIN_PROFILES else more_cards).append(card)

        options.append(f'<option value="{version}">v{version}</option>')
        more_boards = ""
        if more_cards:
            open_attribute = " open" if not cards else ""
            more_boards = (
                f'<details{open_attribute}><summary>More boards</summary>\n'
                + "\n".join(more_cards) + "\n</details>"
            )
        hidden_attribute = "" if index == 0 else " hidden"
        groups.append(
            f'<div data-firmware-version="{version}"{hidden_attribute}>\n'
            + "\n".join(cards) + "\n" + more_boards + "\n</div>"
        )
        print(f"Added v{version} with {len(available)} profile(s)")

    page = template.replace("<!-- VERSION_OPTIONS -->", "\n      ".join(options))
    page = page.replace("<!-- INSTALL_OPTIONS -->", "\n  ".join(groups))
    (output / "flash.html").write_text(page, encoding="utf-8")
    readme_url = "https://github.com/JaCharer/ESP32_NMEA2000_Multiprotocol_Gateway#readme"
    (output / "index.html").write_text(
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        f'<meta http-equiv="refresh" content="0; url={readme_url}">'
        '<title>NMEA 2000 Gateway</title></head><body>'
        f'<p>Continue to the <a href="{readme_url}">project README</a>.</p>'
        '</body></html>\n',
        encoding="utf-8",
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/build_flash_site.py OUTPUT_DIRECTORY")
    build_site(ROOT, Path(sys.argv[1]))
