"""The documented partial-input example must run without schema guessing."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from vcsi.core import ValidationError, assess

ROOT = Path(__file__).resolve().parents[1]


class PartialExampleTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/partial-assessment.json").read_text())

    def test_incomplete_execution_has_no_confirmed_deficiency_or_point(self):
        result = assess(self.data)
        score = result["indices"]["vcsi"]
        self.assertEqual((score["status"], score["lower"], score["upper"], score["point"]),
                         ("INTERVAL", 0.0, 100.0, None))
        self.assertEqual(score["evidence_coverage_percent"], 0.0)
        self.assertEqual(result["findings"], [])
        row = next(r for r in result["indicators"] if r["indicator_id"] == "V3.3")
        self.assertEqual((row["primary_status"], row["grade_lower"], row["grade_upper"]), ("INCOMPLETE", 0, 3))

    def test_full_hold_list_retains_distinct_missing_obligations(self):
        gate = assess(self.data)["gate"]
        self.assertEqual(gate["recommendation"], "HOLD")
        self.assertEqual(sorted(h["rule_id"] for h in gate["holds"]), ["H2", "H4", "H4", "H5"])
        reasons = " ".join(h["reason"] for h in gate["holds"])
        self.assertIn("independent review", reasons)
        self.assertIn("owner authorization", reasons)
        self.assertIn("CHECK-NATIVE-SUITE", reasons)
        self.assertIn("INV-ISOLATION", reasons)

    def test_unassessed_epi_has_no_numerical_total(self):
        indices = assess(self.data)["indices"]
        for key in ["epi", "epi_pre"]:
            self.assertEqual(indices[key]["status"], "NOT_ASSESSED")
            self.assertIsNone(indices[key]["lower"])
            self.assertIsNone(indices[key]["point"])

    def test_documented_example_runs_through_cli(self):
        result = subprocess.run([sys.executable, "-W", "error", "-m", "vcsi", "report", "examples/partial-assessment.json"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), assess(self.data))

    def test_nullable_check_key_is_still_required(self):
        del self.data["gate"]["checks"][0]["required_candidate_sha"]
        with self.assertRaisesRegex(ValidationError, "missing fields"):
            assess(self.data)

    def test_environment_mismatch_retains_h2_and_adds_h3_for_claimed_result(self):
        check = self.data["gate"]["checks"][0]
        check.update(outcome="PASS", environment="different-synthetic-environment")
        gate = assess(self.data)["gate"]
        self.assertTrue({"H2", "H3", "H5"} <= {h["rule_id"] for h in gate["holds"]})

    def test_unknown_upper_bound_needs_no_exclusion_but_narrowing_does(self):
        row = self.data["indicators"][0]
        self.assertNotIn("upper_bound_justification", row)
        self.assertEqual(assess(self.data)["gate"]["recommendation"], "HOLD")
        row["grade_upper"] = 2
        with self.assertRaisesRegex(ValidationError, "narrowing"):
            assess(self.data)

    def test_explicit_hold_uses_rule_id_not_id(self):
        self.data["gate"]["holds"] = [{"rule_id": "H3", "reason": "Synthetic additional evidence conflict", "evidence_refs": []}]
        self.assertIn("H3", [h["rule_id"] for h in assess(self.data)["gate"]["holds"]])
        self.data["gate"]["holds"][0]["id"] = self.data["gate"]["holds"][0].pop("rule_id")
        with self.assertRaisesRegex(ValidationError, "unknown fields"):
            assess(self.data)


if __name__ == "__main__":
    unittest.main()
