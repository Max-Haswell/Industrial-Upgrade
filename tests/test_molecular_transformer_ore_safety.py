import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class MolecularTransformerOreSafetyTest(unittest.TestCase):
    def test_optional_ore_dictionary_outputs_do_not_crash_initialization(self):
        source = (ROOT / "src/main/java/com/denfop/tiles/base/TileEntityMolecularTransformer.java").read_text()
        self.assertNotIn('OreDictionary.getOres("ingotIridium").get(0)', source)
        self.assertIn("private static void addOreDictOutputRecipe", source)
        self.assertIn("if (!outputs.isEmpty())", source)
        self.assertIn("outputs.get(0).copy()", source)
        self.assertNotIn('OreDictionary.getOres("ingotTungsten").get(0)', source)
        self.assertIn("iridiumIngots.get(0).copy()", source)
        self.assertIn("Ic2Items.iridiumShard.copy()", source)


if __name__ == "__main__":
    unittest.main()
