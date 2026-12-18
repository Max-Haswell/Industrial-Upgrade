#!/usr/bin/env python3
"""Fast repository checks that do not require Minecraft or a Java runtime."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANG_DIR = ROOT / "src/main/resources/assets/industrialupgrade/lang"


def properties(path):
    result = {}
    for number, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        result[key.strip()] = (value.strip(), number)
    return result


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    english = properties(LANG_DIR / "en_US.lang")
    russian = properties(LANG_DIR / "ru_RU.lang")
    missing = sorted(set(english) - set(russian))
    if missing:
        fail("ru_RU.lang is missing keys: " + ", ".join(missing[:30]))
    blank = [key for key, (value, _) in russian.items()
             if key in english and english[key][0] and not value]
    if blank:
        fail("ru_RU.lang has blank translations for: " + ", ".join(blank[:30]))

    build_text = (ROOT / "build.gradle").read_text(encoding="utf-8")
    build_match = re.search(r'(?m)^version\s*=\s*"([0-9]+)"', build_text)
    constants_text = (ROOT / "src/main/java/com/denfop/Constants.java").read_text(encoding="utf-8")
    constants_match = re.search(r'MOD_VERSION\s*=\s*"v?([0-9]+)"', constants_text)
    version_match = re.search(r"(?m)^Version:([0-9]+)\s*$", (ROOT / "version.txt").read_text())
    versions = [m.group(1) if m else None for m in (build_match, constants_match, version_match)]
    if not all(versions) or len(set(versions)) != 1:
        fail(f"version mismatch: build.gradle={versions[0]}, Constants.java={versions[1]}, version.txt={versions[2]}")

    try:
        metadata = json.loads((ROOT / "src/main/resources/mcmod.info").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"mcmod.info is not valid JSON: {exc}")
    if not isinstance(metadata, list) or not any(item.get("modid") == "industrialupgrade" for item in metadata):
        fail("mcmod.info must be a list containing the industrialupgrade mod entry")
    mod_info = next(item for item in metadata if item.get("modid") == "industrialupgrade")
    if mod_info.get("version") != "v${version}":
        fail("mcmod.info version must expand to v<version>")
    if mod_info.get("url") != "https://github.com/Max-Haswell/Industrial-Upgrade/releases":
        fail("mcmod.info must link to the Industrial Upgrade GitHub releases")
    logo_path = ROOT / "src/main/resources" / mod_info.get("logoFile", "")
    if not logo_path.is_file():
        fail(f"mcmod.info logoFile does not exist: {mod_info.get('logoFile')}")

    print(f"OK: {len(english)} English keys; all are present in Russian; version v{versions[0]} is synchronized; mcmod.info and logo validate.")


if __name__ == "__main__":
    main()
