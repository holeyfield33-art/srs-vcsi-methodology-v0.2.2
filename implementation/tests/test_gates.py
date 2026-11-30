import copy
import unittest

from helpers import CANDIDATE, OTHER, REF, blocker, check, clean
from vcsi.core import ValidationError, assess


class GateTests(unittest.TestCase):
    def evaluate(self, mutate):
        data = clean()
        mutate(data["gate"])
        return assess(data)

    def test_confirmed_blocker_overrides_low_score(self):
        result = self.evaluate(lambda g: g["blockers"].append(blocker()))
        self.assertEqual(result["indices"]["vcsi"]["point"], 0.0)
        self.assertEqual(result["gate"]["recommendation"], "BLOCKED")

    def test_suspected_critical_finding_is_hold(self):
        result = self.evaluate(lambda g: g["blockers"].append(blocker("SUSPECTED")))
        self.assertEqual(result["gate"]["recommendation"], "HOLD")
        self.assertIn("H1", [h["rule_id"] for h in result["gate"]["holds"]])

    def test_not_run_mandatory_check_does_not_create_a_code_deficiency(self):
        result = self.evaluate(lambda g: g["checks"].append(check("DYNAMIC", "NOT_RUN")))
        self.assertEqual(result["gate"]["recommendation"], "HOLD")
        self.assertEqual(result["gate"]["unmet_mandatory_checks"], ["DYNAMIC"])
        self.assertEqual(result["indices"]["vcsi"]["point"], 0.0)

    def test_failed_mandatory_check_is_hold_without_an_independent_b_trigger(self):
        result = self.evaluate(lambda g: g["checks"].append(check("MANDATORY", "FAIL")))
        self.assertEqual(result["gate"]["recommendation"], "HOLD")
        self.assertEqual(result["gate"]["confirmed_blockers"], [])

    def test_optional_noncritical_failure_does_not_automatically_hold(self):
        result = self.evaluate(lambda g: g["checks"].append(check("OPTIONAL", "FAIL", mandatory=False)))
        self.assertEqual(result["gate"]["recommendation"], "READY_FOR_OWNER_REVIEW")

    def test_passing_result_from_other_candidate_is_not_transferred(self):
        def mutate(gate):
            c = check("STALE")
            c["candidate_sha"] = OTHER
            gate["checks"].append(c)
        result = self.evaluate(mutate)
        self.assertEqual(result["gate"]["recommendation"], "HOLD")
        self.assertEqual({h["rule_id"] for h in result["gate"]["holds"]}, {"H2", "H3"})

    def test_missing_required_oracle_holds_even_if_pass_was_claimed(self):
        def mutate(g):
            c = check("NO-ORACLE")
            c["oracle"] = None
            g["checks"].append(c)
        result = self.evaluate(mutate)
        self.assertEqual(result["gate"]["recommendation"], "HOLD")

    def test_missing_scope_identity_is_h3(self):
        result = self.evaluate(lambda g: g["identity"]["scope"].update(established=False))
        self.assertEqual([h["rule_id"] for h in result["gate"]["holds"]], ["H3"])

    def test_missing_review_and_owner_authorization_are_h4(self):
        for key in ["independent_review", "owner_authorization"]:
            with self.subTest(key=key):
                result = self.evaluate(lambda g: g[key].update(complete=False))
                self.assertEqual([h["rule_id"] for h in result["gate"]["holds"]], ["H4"])

    def test_missing_critical_invariant_evidence_is_h5(self):
        result = self.evaluate(lambda g: g["critical_invariants"].append({"id": "CRITICAL", "critical_impact_condition": "Synthetic forbidden loss", "check_ids": []}))
        self.assertEqual([h["rule_id"] for h in result["gate"]["holds"]], ["H5"])

    def test_b3_requires_predeclared_critical_impact_condition(self):
        data = clean()
        data["gate"]["blockers"] = [blocker(rule="B3")]
        with self.assertRaisesRegex(ValidationError, "registered critical"):
            assess(data)
        data["gate"]["critical_invariants"] = [{"id": "SYNTHETIC-INVARIANT", "critical_impact_condition": "Synthetic irrecoverable loss", "check_ids": ["SCOPED"]}]
        self.assertEqual(assess(data)["gate"]["recommendation"], "BLOCKED")

    def test_blocked_takes_precedence_over_hold(self):
        def mutate(g):
            g["blockers"].append(blocker())
            g["checks"].append(check("REQUIRED", "UNKNOWN"))
        result = self.evaluate(mutate)
        self.assertEqual(result["gate"]["recommendation"], "BLOCKED")
        self.assertTrue(result["gate"]["holds"])

    def test_open_discovery_holds_without_rewriting_frozen_scores(self):
        data = clean()
        before = assess(data)["indices"]
        data["gate"]["discoveries"] = [{"id": "NEW", "status": "OPEN", "reason": "Synthetic newly found risk",
                                          "evidence_refs": [REF], "closure_refs": []}]
        result = assess(data)
        self.assertEqual(result["indices"], before)
        self.assertEqual(result["gate"]["recommendation"], "HOLD")

    def test_discovery_cannot_be_closed_without_evidence(self):
        data = clean()
        data["gate"]["discoveries"] = [{"id": "NEW", "status": "CLOSED", "reason": "Synthetic rejection",
                                          "evidence_refs": [REF], "closure_refs": []}]
        with self.assertRaisesRegex(ValidationError, "closure requires evidence"):
            assess(data)

    def test_finding_from_other_candidate_is_not_relabelled_as_current_confirmed(self):
        b = blocker()
        b["candidate_sha"] = OTHER
        result = self.evaluate(lambda g: g["blockers"].append(b))
        self.assertEqual(result["gate"]["recommendation"], "HOLD")
        self.assertEqual(result["gate"]["confirmed_blockers"], [])

    def test_same_reviewer_cannot_self_confirm_a_blocker(self):
        data = clean()
        b = blocker()
        b["independent_reviewer_id"] = data["reviewer_id"]
        data["gate"]["blockers"] = [b]
        with self.assertRaisesRegex(ValidationError, "different reviewer"):
            assess(data)

    def test_identity_claim_requires_evidence(self):
        data = clean()
        data["gate"]["identity"]["candidate"]["evidence_refs"] = []
        with self.assertRaisesRegex(ValidationError, "established identity requires"):
            assess(data)


if __name__ == "__main__":
    unittest.main()
