#!/usr/bin/env python3
"""Create distinct client/server release jars from the ForgeGradle output."""
import copy
import json
import sys
import zipfile
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit("usage: package_release.py <build/libs/mod.jar> <version>")

source = Path(sys.argv[1])
version = sys.argv[2]
out = Path("release-artifacts")
out.mkdir(exist_ok=True)
client = out / f"Industrial.Upgrade-v{version}-client.jar"
server = out / f"Industrial.Upgrade-v{version}-server.jar"

with zipfile.ZipFile(source, "r") as original:
    if "mcmod.info" not in original.namelist():
        raise SystemExit(f"{source} does not contain mcmod.info")
    metadata = json.loads(original.read("mcmod.info").decode("utf-8"))
    if not isinstance(metadata, list) or not metadata:
        raise SystemExit("Unexpected mcmod.info format")
    client_metadata = json.dumps(metadata, ensure_ascii=False, indent=2).encode("utf-8")
    server_data = json.loads(json.dumps(metadata))
    industrial = next((entry for entry in server_data if entry.get("modid") == "industrialupgrade"), None)
    if industrial is None:
        raise SystemExit("industrialupgrade entry missing from mcmod.info")
    industrial["dependencies"] = ["required-after:EventHelper"]
    server_metadata = json.dumps(server_data, ensure_ascii=False, indent=2).encode("utf-8")

    for destination, replacement in ((client, client_metadata), (server, server_metadata)):
        with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as packaged:
            for item in original.infolist():
                if item.filename == "mcmod.info":
                    packaged.writestr(copy.copy(item), replacement)
                else:
                    packaged.writestr(copy.copy(item), original.read(item.filename))

print(f"Created {client} and {server}")
