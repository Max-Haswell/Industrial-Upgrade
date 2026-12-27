import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class OptionalOreRecipeOutputTest(unittest.TestCase):
    def test_molecular_transformer_skips_absent_ore_outputs_and_copies_shared_stacks(self):
        source = (ROOT / "src/main/java/com/denfop/tiles/base/TileEntityMolecularTransformer.java").read_text()
        self.assertIn("private static void addOreDictOutputRecipe", source)
        self.assertIn("if (!outputs.isEmpty())", source)
        self.assertIn("outputs.get(0).copy()", source)
        self.assertIn("iridiumIngots.get(0).copy()", source)
        self.assertIn("Ic2Items.iridiumShard.copy()", source)
        self.assertNotIn('OreDictionary.getOres("ingotIridium").get(0)', source)

    def test_compressor_skips_absent_outputs_and_copies_registered_stack(self):
        source = (ROOT / "src/main/java/com/denfop/recipes/CompressorRecipe.java").read_text()
        self.assertIn("if (outputs.isEmpty())", source)
        self.assertIn("outputs.get(0).copy()", source)
        self.assertNotIn("OreDictionary.getOres(output).get(0)", source)

    def test_comb_macerator_checks_output_and_copies_ore_dictionary_stack(self):
        source = (ROOT / "src/main/java/com/denfop/tiles/mechanism/TileEntityCombMacerator.java").read_text()
        self.assertIn("!OreDictionary.getOres(name).isEmpty()", source)
        self.assertIn("if (outputs.isEmpty())", source)
        self.assertIn("outputs.get(outputIndex).copy()", source)
        self.assertIn('"crushedSilver".equals(output) && outputs.size() > 1', source)
        self.assertNotIn("stack = OreDictionary.getOres(output).get(0)", source)

    def test_quarry_module_tooltips_ignore_missing_ore_dictionary_keys(self):
        source = (ROOT / "src/main/java/com/denfop/item/modules/QuarryModule.java").read_text()
        self.assertEqual(source.count("if (!ores.isEmpty())"), 2)
        self.assertNotIn("OreDictionary.getOres(ore).get(0)", source)

    def test_alloy_smelter_skips_optional_electrum_and_invar_outputs(self):
        source = (ROOT / "src/main/java/com/denfop/tiles/mechanism/TileEntityAlloySmelter.java").read_text()
        self.assertIn("private static void addOreOutputAlloyRecipe", source)
        self.assertIn("if (!outputs.isEmpty())", source)
        self.assertIn('"ingotElectrum"', source)
        self.assertIn('"ingotInvar"', source)
        self.assertNotIn('OreDictionary.getOres("ingotElectrum").get(0)', source)
        self.assertNotIn('OreDictionary.getOres("ingotInvar").get(0)', source)


if __name__ == "__main__":
    unittest.main()
