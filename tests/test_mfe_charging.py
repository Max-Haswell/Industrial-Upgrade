import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class MfeChargingTest(unittest.TestCase):
    def test_inventory_charging_is_limited_to_machine_output_per_tick(self):
        source = (ROOT / "src/main/java/com/denfop/tiles/base/TileEntityElectricBlock.java").read_text()
        self.assertIn("double availableForCharging = Math.min(this.output, Math.max(0.0D, this.energy));", source)
        self.assertIn("charge(availableForCharging, this.inputslotA.get(0), true)", source)
        self.assertIn("charge(availableForCharging, this.inputslotA.get(0), false)", source)

    def test_rf_container_in_input_slot_is_limited_to_rf_output_per_tick(self):
        source = (ROOT / "src/main/java/com/denfop/tiles/base/TileEntityElectricBlock.java").read_text()
        self.assertIn("int maxRfPerTick = (int) Math.min(Integer.MAX_VALUE, this.output * Config.coefficientrf);", source)
        self.assertIn("int offeredRf = (int) Math.min(this.energy2, maxRfPerTick);", source)
        self.assertIn("item.receiveEnergy(this.inputslotA.get(0), offeredRf, false)", source)
        self.assertNotIn("item.receiveEnergy(this.inputslotA.get(0), (int) this.energy2, false)", source)


if __name__ == "__main__":
    unittest.main()
