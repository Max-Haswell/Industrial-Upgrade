from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class NullGuardRegressionTest(unittest.TestCase):
    def test_crafting_event_checks_output_before_reading_its_item(self):
        source = (ROOT / "src/main/java/com/denfop/events/IUEventHandler.java").read_text(encoding="utf-8")
        self.assertIn(
            "if (event.crafting != null && event.crafting.getItem() == IUItem.lathingprogram)",
            source,
        )


if __name__ == "__main__":
    unittest.main()
