"""Historical SDVG pin must stay separate from the experimental target."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PinSeparationTests(unittest.TestCase):
    def test_historical_and_target_are_distinct(self):
        cases = json.loads((ROOT / "sdvg/cases.json").read_text())
        qual = json.loads((ROOT / "qualification-17865.json").read_text())
        pin = cases["sdvg_pin"]
        self.assertEqual(
            cases["sdvg_commit"], pin["historical_scenario_commit"]
        )
        self.assertEqual(
            qual["sdvg_target_commit"], pin["experimental_target_commit"]
        )
        self.assertNotEqual(
            pin["historical_scenario_commit"], pin["experimental_target_commit"]
        )
        self.assertEqual(pin["historical_scenario_role"],
                         "HISTORICAL_SCENARIO_PIN_FOR_CURRENCY_CONTROLS")

    def test_medusa_historical_pin_is_preserved(self):
        pins = json.loads((ROOT / "SOURCE_PINS.json").read_text())
        hist = json.loads(
            (ROOT / "historical/SOURCE_PIN_542caefc.json").read_text()
        )
        self.assertEqual(hist["commit"], pins["historical"]["commit"])
        self.assertEqual(hist["tree"], pins["historical"]["tree"])
        self.assertEqual(hist["status"],
                         "HISTORICAL_QUALIFICATION_BASE_NOT_CURRENT_CONTROL_PIN")


if __name__ == "__main__":
    unittest.main()
