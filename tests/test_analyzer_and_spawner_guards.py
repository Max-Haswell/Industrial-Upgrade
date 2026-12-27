import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AnalyzerAndSpawnerGuardsTest(unittest.TestCase):
    def test_analyzer_percentage_is_not_integer_truncated_and_empty_stats_show_zero(self):
        source = (ROOT / "src/main/java/com/denfop/gui/GUIAnalyzer.java").read_text()
        self.assertIn("breakblock > 0", source)
        self.assertIn("(double) ((TileEntityAnalyzer) this.container.base).sum * 100.0D", source)
        self.assertIn("sum > 0.0D ? (number / sum) * 100.0D : 0.0D", source)
        self.assertNotIn(".sum / ((TileEntityAnalyzer) this.container.base).breakblock", source)

    def test_spawner_ignores_invalid_or_nonliving_entity_ids(self):
        source = (ROOT / "src/main/java/com/denfop/tiles/base/TileEntityAutoSpawner.java").read_text()
        self.assertIn("if (!(entity instanceof EntityLivingBase))", source)
        self.assertLess(source.index("if (!(entity instanceof EntityLivingBase))"), source.index("((EntityLivingBase) entity).onDeath"))


if __name__ == "__main__":
    unittest.main()
