"""Public-tree confidentiality guard for evaluator-private material.

This is a regression guard, not proof that Git history is clean. Deleting a
file from the current tree does not remove historical exposure; history
rewriting is not performed without explicit owner authorization.
"""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FORBIDDEN_MARKERS = (
    "PRIVATE_EVALUATION_PLAN",
    "replaceAccountHolder",
    "account-holder-not-found",
    "bug_closure_blobs",
)

# The published plan is disclosed research material, not a secret. It must not
# be re-added to future public deliverables.
FORBIDDEN_PATHS = (
    "CONTROL_TASK_17865/PRIVATE_EVALUATION_PLAN_RU.md",
)


class PublicConfidentialityTests(unittest.TestCase):
    def test_private_plan_absent_from_tree(self):
        for rel in FORBIDDEN_PATHS:
            self.assertFalse((ROOT / rel).exists(), f"private material present: {rel}")

    def test_no_private_markers_in_tracked_text(self):
        files = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z"],
            capture_output=True,
            check=True,
        ).stdout.split(b"\0")
        hits = []
        self_referential = {
            "tests/test_public_confidentiality.py",
            "scripts/check-repin",
        }
        for raw in files:
            if not raw:
                continue
            rel = raw.decode()
            if rel in self_referential:
                continue
            path = ROOT / rel
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            for marker in FORBIDDEN_MARKERS:
                if marker in text:
                    hits.append(f"{path.relative_to(ROOT)}: {marker}")
        self.assertEqual(hits, [], "private markers in public tracked files")

    def test_control_status_does_not_claim_runtime(self):
        import json
        status = json.loads((ROOT / "control-17865.json").read_text())
        self.assertEqual(status["stage"], "CALIBRATION_CONTROL")
        self.assertFalse(status["status"]["ready_for_ab"])
        self.assertFalse(status["status"]["main_ab_authorized"])
        self.assertNotEqual(status["status"]["baseline_repro"], "PASS")


if __name__ == "__main__":
    unittest.main()
