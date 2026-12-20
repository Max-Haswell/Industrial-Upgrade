from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class NullGuardRegressionTest(unittest.TestCase):
    def test_solar_module_is_dropped_when_inventory_is_full(self):
        for suffix in ("", "2", "3", "4"):
            source = (ROOT / f"src/main/java/com/denfop/block/mechanism/BlockMoreMachine{suffix}.java").read_text(encoding="utf-8")
            self.assertIn("world.spawnEntityInWorld(item);", source)

    def test_tool_bonus_drops_are_spawned_on_the_server_and_generator_division_is_safe(self):
        for filename in ("AdvancedMultiTool.java", "EnergyAxe.java", "EnergyDrill.java", "EnergyPickaxe.java", "EnergyShovel.java"):
            source = (ROOT / "src/main/java/com/denfop/item/energy" / filename).read_text(encoding="utf-8")
            generated_item = source.index("EntityItem item = new EntityItem(world);")
            spawn = source.index("world.spawnEntityInWorld(item);", generated_item)
            teleport = source.index("sendPacket(new S18PacketEntityTeleport(item))", spawn)
            self.assertLess(spawn, teleport)
            self.assertIn("if (divisor > 0)", source)
            self.assertIn("amount = stack1.stackSize;", source)

    def test_tool_macerator_modules_keep_drops_without_a_recipe(self):
        for filename in ("AdvancedMultiTool.java", "EnergyAxe.java", "EnergyDrill.java", "EnergyPickaxe.java", "EnergyShovel.java"):
            source = (ROOT / "src/main/java/com/denfop/item/energy" / filename).read_text(encoding="utf-8")
            self.assertIn("rec != null && rec.items != null && !rec.items.isEmpty()", source)
            self.assertIn("output != null && output.items != null && !output.items.isEmpty()", source)
            self.assertIn("rec.items.get(0).copy()", source)

    def test_molecular_recipe_searches_are_bounded_and_guard_missing_matches(self):
        paths = (
            ROOT / "src/main/java/com/denfop/tiles/base/TileEntityBaseMolecular.java",
            ROOT / "src/main/java/com/denfop/tiles/base/TileEntityBaseDoubleMolecular.java",
            ROOT / "src/main/java/com/denfop/gui/GUIMolecularTransformer.java",
            ROOT / "src/main/java/com/denfop/gui/GUIDoubleMolecularTransformer.java",
        )
        for path in paths:
            source = path.read_text(encoding="utf-8")
            self.assertNotIn("for (int i = 0; ; i++)", source)
            self.assertNotIn("for (int i = 0; !getrecipe; i++)", source)
            self.assertIn("size <= 0", source)

    def test_crafting_event_checks_output_before_reading_its_item(self):
        source = (ROOT / "src/main/java/com/denfop/events/IUEventHandler.java").read_text(encoding="utf-8")
        self.assertIn(
            "if (event.crafting != null && event.crafting.getItem() == IUItem.lathingprogram)",
            source,
        )

    def test_custom_recipe_lookup_validates_inputs_and_skips_unmatched_fluid_recipes(self):
        source = (ROOT / "src/main/java/com/denfop/api/recipe/ListRecipes.java").read_text(encoding="utf-8")
        self.assertGreaterEqual(source.count("list.size() != manager.getSize()"), 1)
        self.assertIn("stacks.length != manager.getSize()", source)
        self.assertIn("stacks.size() != manager.getSize()", source)
        self.assertIn("list.contains(null)", source)
        self.assertIn("baseMachineRecipe.input.getFluid() == null", source)
        self.assertIn("|| !tank.getFluid().isFluidEqual", source)
        self.assertIn("continue;", source[source.index("|| !tank.getFluid().isFluidEqual"):])
        self.assertIn("if (recipes == null || output == null", source)

    def test_tungsten_rolling_recipe_is_added_without_a_preexisting_ic2_recipe(self):
        source = (ROOT / "src/main/java/com/denfop/recipes/MetalFormerRecipe.java").read_text(encoding="utf-8")
        names = (ROOT / "src/main/java/com/denfop/register/RegisterOreDict.java").read_text(encoding="utf-8")
        self.assertIn('list.add("Tungsten");//3', names)
        self.assertIn("Recipes.metalformerRolling.addRecipe(new RecipeInputOreDict(input, 1), null, stack);", source)
        self.assertNotIn("getRecipes().get(new RecipeInputOreDict(input, 1))", source)
        self.assertIn("outputs.get(0).copy()", source)

    def test_platinum_and_cobalt_ores_have_macerator_recipes_even_with_aobd(self):
        source = (ROOT / "src/main/java/com/denfop/recipes/MaceratorRecipe.java").read_text(encoding="utf-8")
        self.assertIn('addmacerator("orePlatinum", "crushedPlatinum", 2);', source)
        self.assertIn('addmacerator("oreCobalt", "crushedCobalt", 2);', source)
        self.assertIn("Recipes.macerator.addRecipe(new RecipeInputOreDict(input, 1), null, stack);", source)
        self.assertIn("outputs.get(0).copy()", source)
        self.assertNotIn("getRecipes().get(new RecipeInputOreDict(input, 1))", source)
        self.assertIn('Loader.isModLoaded("EnderIO")', source)
        self.assertIn('Loader.isModLoaded("ThermalExpansion")', source)
        enderio = (ROOT / "src/main/java/com/denfop/recipes/EnderIOSagMillIntegration.java").read_text(encoding="utf-8")
        thermal = (ROOT / "src/main/java/com/denfop/recipes/ThermalExpansionPulverizerIntegration.java").read_text(encoding="utf-8")
        self.assertIn("CrusherRecipeManager.getInstance().addRecipe", enderio)
        self.assertIn("ThermalExpansionHelper.addPulverizerRecipe", thermal)

    def test_oil_refiners_normalize_external_crude_oil_fluids_before_filling(self):
        helper = (ROOT / "src/main/java/com/denfop/utils/OilFluidCompat.java").read_text(encoding="utf-8")
        self.assertIn('normalizedName.equals("oil")', helper)
        self.assertIn('normalizedName.contains("crude")', helper)
        self.assertIn('normalizedName.contains("neft")', helper)
        for filename in ("TileEntityOilRefiner.java", "TileEntityAdvOilRefiner.java"):
            source = (ROOT / "src/main/java/com/denfop/tiles/base" / filename).read_text(encoding="utf-8")
            self.assertIn("OilFluidCompat.normalizeRefineryInput(resource)", source)
            self.assertIn("this.getFluidTank().fill(refineryInput, doFill)", source)
            self.assertIn("return OilFluidCompat.isRefineryInput(fluid);", source)

    def test_optional_thaumcraft_ore_entries_are_checked_before_indexing(self):
        source = (ROOT / "src/main/java/com/denfop/IUCore.java").read_text(encoding="utf-8")
        helper = source[source.index("private static void addOreDictionaryFirstIfPresent"):source.index("@SubscribeEvent", source.index("private static void addOreDictionaryFirstIfPresent"))]
        self.assertIn("entries != null && !entries.isEmpty()", helper)
        self.assertIn("target.add(entries.get(0))", helper)
        self.assertNotIn('OreDictionary.getOres("oreCinnabar").get(0)', source)
        self.assertNotIn('OreDictionary.getOres("clusterCinnabar").get(0)', source)

    def test_recipe_managers_reject_null_outputs_before_accessing_output_items(self):
        for filename in ("BasicMachineRecipeManager.java", "GeneratorRecipeItemManager.java"):
            source = (ROOT / "src/main/java/com/denfop/recipemanager" / filename).read_text(encoding="utf-8")
            guard = source.index("if (output == null || output.items == null)")
            item_access = source.index("output.items.listIterator()", guard)
            self.assertLess(guard, item_access)
            self.assertIn("return false;", source[guard:item_access])

    def test_multimachine_and_farmer_recipe_size_searches_are_bounded(self):
        paths = (
            ROOT / "src/main/java/com/denfop/tiles/base/TileEntityMultiMachine.java",
            *(ROOT / f"src/main/java/com/denfop/tiles/mechanism/TileEntity{name}.java"
              for name in ("Fermer", "DoubleFermer", "TripleFermer", "QuadFermer")),
        )
        for path in paths:
            source = path.read_text(encoding="utf-8")
            self.assertNotIn("for (int j = 0; ; j++)", source)
            self.assertIn("j <= inputStack.stackSize", source)
            self.assertIn("if (!foundProcessSize)", source)
