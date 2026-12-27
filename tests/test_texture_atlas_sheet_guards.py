import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TextureAtlasSheetGuardTest(unittest.TestCase):
    def test_invalid_sheet_dimensions_are_rejected_before_array_creation(self):
        source = (ROOT / "src/main/java/com/denfop/api/utils/textures/TextureAtlasSheet.java").read_text()
        self.assertIn("rows <= 0 || columns <= 0", source)
        self.assertIn("long iconCount = (long) rows * columns", source)
        self.assertIn("iconCount > Integer.MAX_VALUE", source)

    def test_image_stream_is_closed_and_undecodable_or_misaligned_images_are_rejected(self):
        source = (ROOT / "src/main/java/com/denfop/api/utils/textures/TextureAtlasSheet.java").read_text()
        self.assertIn("try (java.io.InputStream input = resource.getInputStream())", source)
        self.assertIn("if (image == null", source)
        self.assertIn("image.getWidth() % columns != 0", source)
        self.assertIn("image.getHeight() % rows != 0", source)
        self.assertIn("image.getWidth() / columns", source)
        self.assertIn("image.getHeight() / rows", source)


if __name__ == "__main__":
    unittest.main()
