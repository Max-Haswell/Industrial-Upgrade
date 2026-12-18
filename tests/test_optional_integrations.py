import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class OptionalIntegrationTest(unittest.TestCase):
    def test_draconic_integration_checks_gtnh_api_before_registration(self):
        config = (ROOT / "src/main/java/com/denfop/Config.java").read_text(encoding="utf-8")
        common_proxy = (ROOT / "src/main/java/com/denfop/proxy/CommonProxy.java").read_text(encoding="utf-8")
        self.assertIn("com.brandon3055.draconicevolution.common.utils.IUpgradableItem", config)
        self.assertIn("isDraconicIntegrationAvailable()", config)
        self.assertIn("Config.DraconicLoaded = Config.isDraconicIntegrationAvailable();", common_proxy)
        self.assertNotIn('Config.DraconicLoaded = Loader.isModLoaded("DraconicEvolution")', common_proxy)

    def test_latest_gtnh_artifact_is_resolved_before_compile_and_release(self):
        updater = (ROOT / "scripts/update_gtnh_de.py").read_text(encoding="utf-8")
        build = (ROOT / "build.gradle").read_text(encoding="utf-8")
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn("https://api.github.com/repos/{REPO}/releases/latest", updater)
        self.assertIn('endswith("-dev.jar")', updater)
        self.assertIn("Draconic-Evolution-GTNH-{release['tag_name']}-dev.jar", updater)
        self.assertIn('glob("Draconic-Evolution-GTNH-*-dev.jar")', updater)
        self.assertIn("compileJava.dependsOn updateGtnhDraconicEvolution", build)
        update_workflow = (ROOT / ".github/workflows/validate-gtnh.yml").read_text(encoding="utf-8")
        self.assertIn("git push origin", update_workflow)
        self.assertIn("gradle build", update_workflow)
        self.assertIn("Commit the verified current GTNH dependency", update_workflow)
        self.assertIn("python3 scripts/update_gtnh_de.py", workflow)
        self.assertNotIn("BrandonsCore-1.0.0.12-deobf.jar", build)


if __name__ == "__main__":
    unittest.main()
