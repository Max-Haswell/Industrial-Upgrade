import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ACCUMULATING_TILES = (
    "src/main/java/com/denfop/tiles/base/TileEntityAdvOilRefiner.java",
    "src/main/java/com/denfop/tiles/base/TileEntityCombinerMatter.java",
    "src/main/java/com/denfop/tiles/base/TileEntityElectrolyzer.java",
    "src/main/java/com/denfop/tiles/base/TileEntityLavaGenerator.java",
    "src/main/java/com/denfop/tiles/base/TileEntityMultiMatter.java",
    "src/main/java/com/denfop/tiles/base/TileEntityOilRefiner.java",
    "src/main/java/com/denfop/tiles/mechanism/TileEntityHeliumGenerator.java",
    "src/main/java/com/denfop/tiles/neutroniumgenerator/TileneutronGenerator.java",
)


class DirtyFlagAccumulationTest(unittest.TestCase):
    def test_inventory_dirty_flags_are_not_overwritten_after_initial_value(self):
        for relative_path in ACCUMULATING_TILES:
            with self.subTest(tile=relative_path):
                source = (ROOT / relative_path).read_text(encoding="utf-8")
                assignments = re.findall(r"\bneedsInvUpdate\s*(=|\|=)", source)
                self.assertTrue(assignments, f"No inventory dirty flag in {relative_path}")
                # The only ordinary assignment must initialize the local flag.
                self.assertEqual(assignments.count("="), 1, relative_path)
                self.assertEqual(assignments[0], "=", relative_path)


if __name__ == "__main__":
    unittest.main()
