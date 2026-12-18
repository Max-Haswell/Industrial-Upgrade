import struct
import unittest
from pathlib import Path


TEXTURES = Path(__file__).resolve().parents[1] / "src/main/resources/assets/industrialupgrade/textures/blocks"


class WebMapTextureTest(unittest.TestCase):
    def test_mineral_ore_textures_exist_as_valid_pngs(self):
        for name in ("caravky_ore.png", "electrium_ore.png", "invar_ore.png"):
            texture = TEXTURES / name
            self.assertTrue(texture.is_file(), f"Web-map texture missing: {name}")
            with texture.open("rb") as stream:
                self.assertEqual(stream.read(8), b"\x89PNG\r\n\x1a\n")

    def test_split_atlas_cells_are_materialized_as_resources(self):
        atlas_count = 0
        for atlas in TEXTURES.glob("*.png"):
            if "." in atlas.stem and atlas.stem.rsplit(".", 1)[-1].isdigit():
                continue
            with atlas.open("rb") as stream:
                header = stream.read(24)
            if header[:8] != b"\x89PNG\r\n\x1a\n":
                continue
            width, height = struct.unpack(">II", header[16:24])
            if height != 32 or width not in (192, 384):
                continue
            atlas_count += 1
            for index in range(width // height):
                self.assertTrue(
                    atlas.with_name(f"{atlas.stem}.{index}.png").is_file(),
                    f"Web-map resource missing for atlas cell {atlas.stem}.{index}",
                )
        self.assertGreater(atlas_count, 0)


if __name__ == "__main__":
    unittest.main()
