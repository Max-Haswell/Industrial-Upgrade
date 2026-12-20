import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class UpdateCheckerTest(unittest.TestCase):
    def test_automatic_release_update_checker_is_removed(self):
        core = (ROOT / "src/main/java/com/denfop/IUCore.java").read_text()
        config = (ROOT / "src/main/java/com/denfop/Config.java").read_text()
        self.assertFalse((ROOT / "src/main/java/com/denfop/events/EventUpdate.java").exists())
        self.assertNotIn("EventUpdate", core)
        self.assertNotIn("disableUpdateCheck", config)
        self.assertNotIn("Disable Release Update Check", config)

    def test_player_tick_handlers_use_mapped_world_accessors(self):
        event = (ROOT / "src/main/java/com/denfop/events/EventDarkQuantumSuitEffect.java").read_text()
        streak = (ROOT / "src/main/java/com/denfop/utils/StreakLocation.java").read_text()
        self.assertIn("player.getEntityWorld()", event)
        self.assertIn("player.getEntityWorld()", streak)
        self.assertNotIn("player.worldObj", event + streak)
