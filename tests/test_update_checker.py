import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class UpdateCheckerTest(unittest.TestCase):
    def test_checker_uses_latest_github_release_and_requested_triggers(self):
        source = (ROOT / "src/main/java/com/denfop/events/EventUpdate.java").read_text()
        core = (ROOT / "src/main/java/com/denfop/IUCore.java").read_text()
        self.assertIn("https://api.github.com/repos/Max-Haswell/Industrial-Upgrade/releases/latest", source)
        self.assertNotIn("FMLServerStartedEvent", source)
        self.assertIn("FMLServerStartedEvent", core)
        self.assertIn("EventUpdate.onServerStarted();", core)
        self.assertIn("EntityJoinWorldEvent", source)
        self.assertIn("event.player.getEntityWorld().isRemote", source)
        self.assertNotIn("event.player.worldObj", source)
        self.assertIn("release.get(\"tag_name\")", source)
        self.assertIn("release.get(\"html_url\")", source)
        self.assertIn("MinecraftForge.EVENT_BUS.register(updateChecker)", core)
        self.assertIn("FMLCommonHandler.instance().bus().register(updateChecker)", core)

    def test_update_check_is_enabled_by_default_with_an_opt_out(self):
        config = (ROOT / "src/main/java/com/denfop/Config.java").read_text()
        core = (ROOT / "src/main/java/com/denfop/IUCore.java").read_text()
        self.assertIn('"Disable Release Update Check", false).getBoolean(false)', config)
        self.assertIn("if (!Config.disableUpdateCheck)", core)
