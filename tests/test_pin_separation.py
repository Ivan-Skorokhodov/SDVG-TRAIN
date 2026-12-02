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

    def test_fixture_diff_config_is_pinned(self):
        script = (ROOT / "scripts/prepare-sdvg-refs").read_text()
        self.assertIn('"core.abbrev=8"', script)
        self.assertIn('"diff.algorithm=myers"', script)
        self.assertIn('"diff.noprefix=false"', script)

    def test_readiness_matches_final_evidence(self):
        matrix = json.loads((ROOT / "READINESS_MATRIX.json").read_text())
        infra = matrix["infrastructure"]
        self.assertEqual(infra["harness_tests"], "PASS_34")
        self.assertEqual(infra["oracle"], "BUILT_AND_EXECUTED_EXACT_SOURCE_CANDIDATE_PATH_V9")
        self.assertEqual(infra["candidate_build_isolation"],
                         "PASS_BWRAP_SOURCE_AUDIT_CONTROLLER_TSCONFIG_FSMONITOR_OFF")
        self.assertEqual(infra["observer_outside_candidate"], "PASS_NARROW_APP_MOUNT_NO_SUPERVISOR_WRAPPER")
        self.assertEqual(infra["jest_report_verifier"], "EXECUTION_COMPLETENESS_GATE_V9")
        self.assertEqual(infra["execution_failure_controls"], "PASS_13_FAIL_CLOSED_GATE")
        self.assertEqual(infra["symlink_escape_controls"], "PASS_8_NO_HOST_DEREFERENCE")
        self.assertFalse(matrix["ready_for_ab"])
        self.assertFalse(matrix["main_ab_authorized"])
        self.assertTrue(matrix["readiness"]["PROCESS_SEPARATION_IMPLEMENTED"])
        self.assertFalse(matrix["readiness"]["HOST_IDENTITY_ISOLATION_VERIFIED"])
        self.assertTrue(matrix["readiness"]["COMBINED_FORGERY_REJECTED"])
        self.assertTrue(matrix["readiness"]["ARBITRARY_CANDIDATE_PATH_IMPLEMENTED"])
        self.assertTrue(matrix["readiness"]["EXACT_SOURCE_TREE_VERIFIED"])
        self.assertTrue(matrix["readiness"]["CORE_0.8.0_CONTRACT_IMPLEMENTED"])
        self.assertTrue(matrix["readiness"]["BUILD_ESCAPE_REJECTED"])
        self.assertTrue(matrix["readiness"]["DB_ISOLATION_VERIFIED"])
        self.assertTrue(matrix["readiness"]["EVIDENCE_INTEGRITY_VERIFIED"])
        self.assertTrue(matrix["readiness"]["TRUSTED_REVISION_CALIBRATION_READY"])
        self.assertFalse(matrix["readiness"]["UNTRUSTED_MODEL_EXECUTION_READY"])


if __name__ == "__main__":
    unittest.main()
