#!/usr/bin/env python3
"""Resolve and install the latest GTNH 1.7.10 dev jars before every build."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

LIBS = Path(__file__).resolve().parents[1] / "libs"
# (repository, asset-name prefix, stable local filename prefix)
DEPENDENCIES = [
    ("Avaritia", "Avaritia-", "Avaritia-"),
    ("Botania", "Botania-", "Botania "),
    ("EnderIO", "EnderIO-", "EnderIO-"),
    ("ForestryMC", "Forestry-", "forestry_"),
    ("ThaumicTinkerer", "ThaumicTinkerer-", "ThaumicTinkerer-"),
    ("waila", "Waila-", "Waila_"),
    ("Baubles-Expanded", "BaublesExpanded-", "BaublesExpanded-"),
    ("Electro-Magic-Tools", "EMT-", "ElectroMagicTools-"),
    ("EnderCore", "endercore-", "EnderCore-"),
    ("Mantle", "Mantle-", "Mantle-"),
    ("ModTweaker", "ModTweaker2-", "ModTweaker2-"),
    ("NEI-Integration", "NEIIntegration-", "NEIIntegration-"),
    ("NotEnoughItems", "NotEnoughItems-", "NotEnoughItems-"),
    ("TinkersConstruct", "TConstruct-", "TConstruct-"),
    ("Applied-Energistics-2-NH", "appliedenergistics2-", "appliedenergistics2-"),
    ("WAWLA", "Wawla-", "wawla"),
    ("Galacticraft", "Galacticraft-", "Galacticraft-"),
]
REMOVE = (
    "Baubles-", "GalacticraftCore-", "Galacticraft-Planets-", "MicdoodleCore-",
)


def latest_release(repository):
    full_repo = repository if "/" in repository else f"GTNewHorizons/{repository}"
    output = subprocess.check_output(
        ["gh", "api", f"repos/{full_repo}/releases/latest"], text=True
    )
    return full_repo, json.loads(output)


def download_asset(repository, tag, asset_name, destination):
    with tempfile.TemporaryDirectory(prefix="iu-gtnh-asset-") as temp_dir:
        subprocess.run(
            ["gh", "release", "download", tag, "--repo", repository,
             "--pattern", asset_name, "--dir", temp_dir],
            check=True,
        )
        downloaded = Path(temp_dir) / asset_name
        if not downloaded.is_file():
            raise RuntimeError(f"GitHub CLI did not download {asset_name} from {repository}@{tag}")
        shutil.copyfile(downloaded, destination)


def main():
    LIBS.mkdir(parents=True, exist_ok=True)
    for repository, asset_prefix, local_prefix in DEPENDENCIES:
        full_repo, release = latest_release(repository)
        assets = release.get("assets", [])
        asset = next((item for item in assets if item["name"].startswith(asset_prefix)
                      and item["name"].endswith("-dev.jar")
                      and "preshadow" not in item["name"].lower()), None)
        if asset is None:
            raise RuntimeError(f"No latest dev JAR matching {asset_prefix}*.jar in {full_repo} ({release.get('tag_name')})")
        fd, temp_name = tempfile.mkstemp(prefix=".gtnh-dependency-", suffix=".jar", dir=LIBS)
        os.close(fd)
        temp = Path(temp_name)
        try:
            download_asset(full_repo, release["tag_name"], asset["name"], temp)
            if not zipfile.is_zipfile(temp):
                raise RuntimeError(f"Downloaded artifact is not a valid JAR: {full_repo}/{asset['name']}")
            target = LIBS / (local_prefix + asset["name"][len(asset_prefix):])
            for old in LIBS.glob(local_prefix + "*.jar"):
                old.unlink()
            os.replace(temp, target)
            print(f"{full_repo}: {release['tag_name']} -> {target.name}")
        finally:
            temp.unlink(missing_ok=True)

    # Galacticraft's merged GTNH dev artifact replaces these split legacy jars.
    for prefix in REMOVE:
        for old in LIBS.glob(prefix + "*.jar"):
            old.unlink()
            print(f"Removed superseded dependency artifact: {old.name}")

    # Keep the standalone API jar aligned with the Galacticraft release, if supplied.
    full_repo, repo = latest_release("Galacticraft")
    api = next((item for item in repo.get("assets", [])
                if item["name"].startswith("Galacticraft-") and item["name"].endswith("-api.jar")), None)
    if api:
        fd, temp_name = tempfile.mkstemp(prefix=".gtnh-gc-api-", suffix=".jar", dir=LIBS)
        os.close(fd)
        temp = Path(temp_name)
        try:
            download_asset(full_repo, repo["tag_name"], api["name"], temp)
            if not zipfile.is_zipfile(temp):
                raise RuntimeError("Downloaded Galacticraft API is not a valid JAR")
            for old in LIBS.glob("Galacticraft-API-*.jar"):
                old.unlink()
            target = LIBS / ("Galacticraft-API-" + api["name"].removeprefix("Galacticraft-").removesuffix("-api.jar") + "-api.jar")
            os.replace(temp, target)
            print(f"GTNewHorizons/Galacticraft API: {repo['tag_name']} -> {target.name}")
        finally:
            temp.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError, RuntimeError) as exc:
        message = f"GTNH dependency update failed: {exc}"
        print(message, file=sys.stderr)
        if os.environ.get("GITHUB_ACTIONS") == "true":
            print(f"::error::{message}", file=sys.stderr)
        raise SystemExit(1)
