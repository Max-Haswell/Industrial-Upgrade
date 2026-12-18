#!/usr/bin/env python3
"""Install the latest GTNH CodeChickenCore dev artifact (which contains CCL)."""
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

REPO = "GTNewHorizons/CodeChickenCore"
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

    target = LIBS / f"CodeChickenCore-{release['tag_name']}-dev.jar"
    fd, temp_name = tempfile.mkstemp(prefix=".ccc-gtnh-", suffix=".jar", dir=LIBS)
    os.close(fd)
    temp = Path(temp_name)
    try:
        temp.write_bytes(request(asset["browser_download_url"]))
        if not zipfile.is_zipfile(temp):
            raise RuntimeError("Downloaded GTNH CodeChickenCore artifact is not a valid JAR/ZIP")
        with zipfile.ZipFile(temp) as jar:
            entries = set(jar.namelist())
            required = (
                "codechicken/lib/gui/GuiDraw.class",
                "codechicken/lib/packet/PacketCustom.class",
            )
            missing = [entry for entry in required if entry not in entries]
            if missing:
                raise RuntimeError("GTNH CodeChickenCore dev JAR lacks bundled CodeChickenLib classes: "
                                   + ", ".join(missing))
        for previous in LIBS.glob("CodeChickenCore-*-dev.jar"):
            if previous != target:
                previous.unlink()
        os.replace(temp, target)
        print(f"Installed GTNH CodeChickenCore {release['tag_name']} ({asset['name']}) -> {target}")
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, urllib.error.URLError, json.JSONDecodeError, RuntimeError) as exc:
        message = f"GTNH CodeChickenCore update failed: {exc}"
        print(message, file=sys.stderr)
        if os.environ.get("GITHUB_ACTIONS") == "true":
            print(f"::error::{message}", file=sys.stderr)
        raise SystemExit(1)
