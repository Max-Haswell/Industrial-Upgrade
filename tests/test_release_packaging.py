import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGER = ROOT / "scripts/package_release.py"


class ReleasePackagingTest(unittest.TestCase):
    def test_release_notes_localize_untranslated_english_subjects(self):
        generator = (Path(__file__).resolve().parents[1] / "scripts/release_notes.py").read_text(encoding="utf-8")
        self.assertIn("Remove nonexistent mod signing fingerprint", generator)
        self.assertNotIn("Изменение: {subject}", generator)
        self.assertNotIn("Внесено обновление Industrial Upgrade.", generator)
        self.assertIn("Missing Russian release-note translation", generator)
        self.assertIn("Replace player world field accessors", generator)
        self.assertIn("Remove automatic release update checker", generator)
        self.assertIn("Limit stored-item charging to machine output", generator)
        self.assertIn("Guard optional ore-dictionary recipe outputs", generator)
        self.assertIn("Guard comb macerator ore outputs", generator)
        self.assertIn("Guard optional ore dictionary lookups in recipe registration", generator)
        self.assertIn("Fix double charging and stuck RF transfers", generator)
        self.assertIn("Fix analyzer metrics and skip invalid spawner entities", generator)
        self.assertIn("Harden texture atlas sheet input and decoding", generator)
        self.assertIn("Fix bag container inventory positioning", generator)
        self.assertIn("Limit RF charging in electric storage input slots", generator)
        self.assertIn("Initialize metadata zero icon for base machine block", generator)
        self.assertIn("Authenticate latest dependency release checks", generator)

    def test_eventhelper_bridge_is_optional_and_checks_server_block_breaks(self):
        root = Path(__file__).resolve().parents[1]
        bridge = (root / "src/main/java/com/denfop/integration/eventhelper/EventHelperCompat.java").read_text(encoding="utf-8")
        proxy = (root / "src/main/java/com/denfop/proxy/CommonProxy.java").read_text(encoding="utf-8")
        self.assertIn("Loader.isModLoaded(EVENT_HELPER_MOD_ID)", bridge)
        self.assertIn('"com.gamerforea.eventhelper.util.EventUtils"', bridge)
        self.assertIn('getMethod("cantBreak", EntityPlayer.class, World.class', bridge)
        self.assertIn("event.setCanceled(true)", bridge)
        self.assertIn("MinecraftForge.EVENT_BUS.register(new EventHelperCompat());", proxy)
        self.assertNotIn("com.gamerforea.eventhelper", proxy)

    def test_client_stays_independent_and_server_requires_eventhelper(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            source = work / "IndustrialUpgrade-7.jar"
            original_metadata = [{"modid": "industrialupgrade", "version": "7", "dependencies": []}]
            with zipfile.ZipFile(source, "w", zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("mcmod.info", json.dumps(original_metadata))
                archive.writestr("assets/industrialupgrade/example.txt", "payload")

            subprocess.run([sys.executable, str(PACKAGER), str(source), "7"], cwd=work, check=True)
            client = work / "release-artifacts/Industrial.Upgrade-v7-client.jar"
            server = work / "release-artifacts/Industrial.Upgrade-v7-server.jar"
            self.assertTrue(client.is_file())
            self.assertTrue(server.is_file())

            for jar in (client, server):
                with zipfile.ZipFile(jar) as archive:
                    self.assertIsNone(archive.testzip())
                    self.assertEqual(archive.read("assets/industrialupgrade/example.txt"), b"payload")

            with zipfile.ZipFile(client) as archive:
                metadata = json.loads(archive.read("mcmod.info"))
                self.assertEqual(metadata[0]["dependencies"], [])
            with zipfile.ZipFile(server) as archive:
                metadata = json.loads(archive.read("mcmod.info"))
                self.assertEqual(metadata[0]["dependencies"], ["required-after:EventHelper"])


if __name__ == "__main__":
    unittest.main()
