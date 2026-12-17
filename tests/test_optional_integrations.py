import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class OptionalIntegrationTest(unittest.TestCase):
    def test_draconic_integration_checks_legacy_api_before_registration(self):
        config = (ROOT / "src/main/java/com/denfop/Config.java").read_text(encoding="utf-8")
        common_proxy = (ROOT / "src/main/java/com/denfop/proxy/CommonProxy.java").read_text(encoding="utf-8")
        self.assertIn("com.brandon3055.draconicevolution.common.utills.IUpgradableItem", config)
        self.assertIn("isDraconicIntegrationAvailable()", config)
        self.assertIn("Config.DraconicLoaded = Config.isDraconicIntegrationAvailable();", common_proxy)
        self.assertNotIn('Config.DraconicLoaded = Loader.isModLoaded("DraconicEvolution")', common_proxy)


if __name__ == "__main__":
    unittest.main()
