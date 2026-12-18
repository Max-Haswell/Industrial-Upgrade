#!/usr/bin/env python3
"""Resolve and install the latest GTNH Draconic Evolution dev release artifact."""
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

REPO = "GTNewHorizons/Draconic-Evolution"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
LIBS = Path(__file__).resolve().parents[1] / "libs"


def request(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Industrial-Upgrade dependency updater",
    }
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read()


def main():
    release = json.loads(request(API))
    asset = next((a for a in release.get("assets", [])
                  if a["name"].endswith("-dev.jar")), None)
    if asset is None:
        raise RuntimeError(f"No *-dev.jar asset found in {release.get('tag_name')} release")

    target = LIBS / f"Draconic-Evolution-{release['tag_name']}-dev.jar"
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".de-gtnh-", suffix=".jar", dir=target.parent)
    os.close(fd)
    temp = Path(temp_name)
    try:
        data = request(asset["browser_download_url"])
        temp.write_bytes(data)
        if not zipfile.is_zipfile(temp):
            raise RuntimeError("Downloaded GTNH DE artifact is not a valid JAR/ZIP")
        with zipfile.ZipFile(temp) as jar:
            entries = set(jar.namelist())
            required = (
                "com/brandon3055/draconicevolution/common/utils/IUpgradableItem.class",
                "com/brandon3055/draconicevolution/common/utils/InfoHelper.class",
                "com/brandon3055/draconicevolution/common/items/tools/baseclasses/ToolBase.class",
            )
            missing = [entry for entry in required if entry not in entries]
            if missing:
                raise RuntimeError("GTNH DE dev artifact is missing compile classes: " + ", ".join(missing))
        for previous in LIBS.glob("Draconic-Evolution-*-GTNH-dev.jar"):
            if previous != target:
                previous.unlink()
        os.replace(temp, target)
        print(f"Installed Draconic Evolution {release['tag_name']} ({asset['name']}) -> {target}")
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, urllib.error.URLError, json.JSONDecodeError, RuntimeError) as exc:
        message = f"GTNH Draconic Evolution update failed: {exc}"
        print(message, file=sys.stderr)
        if os.environ.get("GITHUB_ACTIONS") == "true":
            print(f"::error::{message}", file=sys.stderr)
        raise SystemExit(1)
