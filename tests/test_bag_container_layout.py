import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BagContainerLayoutTest(unittest.TestCase):
    def test_player_inventory_is_inside_bag_gui_bounds(self):
        container = (ROOT / "src/main/java/com/denfop/container/ContainerBags.java").read_text()
        gui = (ROOT / "src/main/java/com/denfop/gui/GUIBags.java").read_text()
        self.assertIn("addPlayerInventorySlots(entityPlayer, 152)", container)
        self.assertNotIn("addPlayerInventorySlots(entityPlayer, 233)", container)
        self.assertIn("this.ySize = 232", gui)


if __name__ == "__main__":
    unittest.main()
