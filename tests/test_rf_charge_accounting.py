import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RfChargeAccountingTest(unittest.TestCase):
    def test_electric_block_transfer_stops_without_progress_and_debits_once(self):
        source = (ROOT / "src/main/java/com/denfop/tiles/base/TileEntityElectricBlock.java").read_text()
        self.assertIn("private static double transferRfToItem", source)
        self.assertIn("if (accepted <= 0)", source)
        self.assertIn("tile.energy2 -= transferred", source)
        self.assertNotIn("while (item.getEnergyStored(charged)", source)
        self.assertNotIn("energy_temp -= (sent * 2)", source)
        self.assertEqual(source.count("transferRfToItem(tile, item, charged)"), 2)
        self.assertIn("transferRfToItem(this, item, itemstack)", source)

    def test_solar_panel_rf_charge_debits_only_accepted_energy_once(self):
        source = (ROOT / "src/main/java/com/denfop/invslot/InvSlotPanel.java").read_text()
        self.assertIn("int accepted = item.receiveEnergy(this.get(jj), offered, false)", source)
        self.assertIn("tile.storage2 -= Math.min((double) Math.max(accepted, 0), tile.storage2)", source)
        self.assertNotIn("energy_temp -= (sent * 2)", source)


if __name__ == "__main__":
    unittest.main()
