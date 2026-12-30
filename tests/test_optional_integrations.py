import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class OptionalIntegrationTest(unittest.TestCase):
    def test_buildcraft_oil_and_fuel_are_used_when_available(self):
        blocks_items = (ROOT / "src/main/java/com/denfop/block/base/BlocksItems.java").read_text()
        constants = (ROOT / "src/main/java/com/denfop/Constants.java").read_text()
        self.assertIn('Loader.isModLoaded("BuildCraft|Energy")', blocks_items)
        self.assertIn('FluidRegistry.getFluid("oil")', blocks_items)
        self.assertIn('FluidRegistry.getFluid("fuel")', blocks_items)
        self.assertIn('fluids.put("fluidneft", buildCraftOil)', blocks_items)
        self.assertIn('fluids.put("fluiddizel", buildCraftFuel)', blocks_items)
        self.assertIn('after:BuildCraft|Energy', constants)

    def test_mod_does_not_claim_an_unconfigured_jar_signature(self):
        source = (ROOT / "src/main/java/com/denfop/IUCore.java").read_text(encoding="utf-8")
        self.assertNotIn("certificateFingerprint", source)
        self.assertNotIn("denfop-certificate", source)

    def test_github_release_checks_use_workflow_token(self):
        for filename in ("update_gtnh_de.py", "update_gtnh_ccc.py"):
            source = (ROOT / "scripts" / filename).read_text(encoding="utf-8")
            self.assertIn('os.environ.get("GH_TOKEN")', source)
            self.assertIn('headers["Authorization"]', source)

    def test_galacticraft_dev_jar_replaces_redundant_api_jar(self):
        updater = (ROOT / "scripts/update_gtnh_dependencies.py").read_text(encoding="utf-8")
        self.assertIn('(\"Galacticraft\", \"Galacticraft-\", \"Galacticraft-\")', updater)
        self.assertIn('"Galacticraft-API-"', updater)
        self.assertNotIn('endswith("-api.jar")', updater)

    def test_dependency_updater_keeps_valid_bundled_jar_when_upstream_release_omits_dev_jar(self):
        updater = (ROOT / "scripts/update_gtnh_dependencies.py").read_text(encoding="utf-8")
        self.assertIn('valid_existing = next((path for path in existing if zipfile.is_zipfile(path)), None)', updater)
        self.assertIn("keeping bundled dependency", updater)
        self.assertIn("and no valid local", updater)

    def test_baubles_dependency_tracks_active_gtnh_replacement(self):
        updater = (ROOT / "scripts/update_gtnh_dependencies.py").read_text(encoding="utf-8")
        self.assertIn('(\"Baubles-Expanded\", \"BaublesExpanded-\", \"BaublesExpanded-\")', updater)
        self.assertIn('"Baubles-"', updater)

    def test_emt_solar_integration_uses_current_gtnh_array_api(self):
        source = (ROOT / "src/main/java/com/denfop/integration/emc/EMTIntegration.java").read_text()
        self.assertIn("EMTBlocks.solars", source)
        self.assertNotIn("EMTBlocks.emtSolars", source)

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
        self.assertIn("Draconic-Evolution-{release['tag_name']}-dev.jar", updater)
        self.assertIn('glob("Draconic-Evolution-*-GTNH-dev.jar")', updater)
        self.assertIn("compileJava.dependsOn updateGtnhDraconicEvolution", build)
        update_workflow = (ROOT / ".github/workflows/validate-gtnh.yml").read_text(encoding="utf-8")
        self.assertIn("git push origin", update_workflow)
        self.assertIn("gradle build", update_workflow)
        self.assertIn("Commit the verified current GTNH dependency", update_workflow)
        self.assertIn("python3 scripts/update_gtnh_de.py", workflow)
        self.assertNotIn("BrandonsCore-1.0.0.12-deobf.jar", build)

    def test_draconic_bow_client_display_code_is_side_isolated(self):
        bow = (ROOT / "src/main/java/com/denfop/integration/de/ChaosBow.java").read_text(encoding="utf-8")
        common_method = bow.split("public List<String> getDisplayData(ItemStack stack)", 1)[1].split("@SideOnly(Side.CLIENT)", 1)[0]
        self.assertIn("getEffectiveSide().isClient()", common_method)
        self.assertNotIn("net.minecraft.client.Minecraft", common_method)
        self.assertIn("@SideOnly(Side.CLIENT)\n    private List<String> getClientDisplayData", bow)

    def test_gtnh_codechicken_core_replaces_separate_codechickenlib(self):
        updater = (ROOT / "scripts/update_gtnh_ccc.py").read_text(encoding="utf-8")
        build = (ROOT / "build.gradle").read_text(encoding="utf-8")
        release_workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        validation_workflow = (ROOT / ".github/workflows/validate-gtnh.yml").read_text(encoding="utf-8")
        self.assertIn("GTNewHorizons/CodeChickenCore", updater)
        self.assertIn('endswith("-dev.jar")', updater)
        self.assertIn("CodeChickenCore-{release['tag_name']}-dev.jar", updater)
        self.assertIn("codechicken/lib/gui/GuiDraw.class", updater)
        self.assertIn("updateGtnhCodeChickenCore", build)
        self.assertIn("update_gtnh_ccc.py", release_workflow)
        self.assertIn("update_gtnh_ccc.py", validation_workflow)
        self.assertNotIn("CodeChickenLib-1.7.10-1.1.3.138-universal.jar", build)


if __name__ == "__main__":
    unittest.main()
