#!/usr/bin/env python3
"""Materialize texture-atlas cells as PNG resources for tools that do not run Forge loaders."""
from pathlib import Path
from PIL import Image

BLOCK_TEXTURES = Path(__file__).resolve().parents[1] / "src/main/resources/assets/industrialupgrade/textures/blocks"


def main():
    count = 0
    for source in sorted(BLOCK_TEXTURES.glob("*.png")):
        if source.stem.endswith(tuple(f".{n}" for n in range(12))):
            continue
        with Image.open(source) as atlas:
            width, height = atlas.size
            # TextureAtlasSheet uses 6- or 12-column, one-row 32px atlas strips.
            if height != 32 or width not in (192, 384):
                continue
            columns = width // height
            for index in range(columns):
                output = source.with_name(f"{source.stem}.{index}.png")
                if not output.exists():
                    atlas.crop((index * height, 0, (index + 1) * height, height)).save(output, "PNG")
                    count += 1
    print(f"Materialized {count} atlas cell textures")


if __name__ == "__main__":
    main()
