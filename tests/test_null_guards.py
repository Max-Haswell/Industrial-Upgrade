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
