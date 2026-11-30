import copy
import unittest

from helpers import CANDIDATE, REF, clean, epi_clean, exclude, set_grade, unassess
from vcsi.core import EPI_IDS, VCSI_IDS, ValidationError, assess, template


class ScoringTests(unittest.TestCase):
    def test_clean_is_zero_with_full_coverage_but_no_release_permission(self):
        result = assess(clean())
        self.assertEqual((result["indices"]["vcsi"]["point"], result["indices"]["vcsi"]["evidence_coverage_percent"]), (0.0, 100.0))
        self.assertEqual(result["gate"]["recommendation"], "READY_FOR_OWNER_REVIEW")
        self.assertNotIn("GO", result["gate"].values())

    def test_all_maximum_deficiencies_score_100_without_inventing_a_blocker(self):
        data = clean()
        for iid in VCSI_IDS:
            set_grade(data, iid, 3)
        result = assess(data)
        self.assertEqual(result["indices"]["vcsi"]["point"], 100.0)
        self.assertEqual(result["gate"]["recommendation"], "READY_FOR_OWNER_REVIEW")

    def test_one_unknown_is_an_interval_with_reduced_coverage(self):
        data = clean()
        unassess(data, "V1.4")
        result = assess(data)["indices"]["vcsi"]
        self.assertEqual((result["lower"], result["upper"], result["point"]), (0.0, 6.3, None))
        self.assertEqual(result["evidence_coverage_percent"], 93.8)
        self.assertEqual(result["open_indicators"], ["V1.4"])

    def test_frozen_manual_example_rounds_only_after_exact_calculation(self):
        # Rubric section 5: exact 6.25–12.50, exact EC 93.75%; displayed to one decimal.
        data = clean()
        set_grade(data, "V1.2", 1)
        set_grade(data, "V1.3", 2)
        set_grade(data, "V1.4", 0, partial=True)
        result = assess(data)["indices"]["vcsi"]
        self.assertEqual((result["lower"], result["upper"], result["evidence_coverage_percent"]), (6.3, 12.5, 93.8))
        self.assertIsNone(result["point"])

    def test_confirmed_lower_bound_survives_missing_scope(self):
        data = clean()
        set_grade(data, "V3.3", 2, partial=True)
        result = assess(data)
        self.assertEqual((result["indices"]["vcsi"]["lower"], result["indices"]["vcsi"]["upper"]), (4.2, 6.3))
        row = next(r for r in result["indicators"] if r["indicator_id"] == "V3.3")
        self.assertEqual(row["primary_status"], "FAIL")

    def test_na_redistributes_within_dimension(self):
        data = clean()
        exclude(data, "V1.1")
        set_grade(data, "V1.2", 3)
        result = assess(data)["indices"]["vcsi"]
        self.assertEqual((result["point"], result["evidence_coverage_percent"], result["applicable_indicators"]), (8.3, 100.0, 15))

    def test_inactive_dimension_redistributes_across_remaining_dimensions(self):
        data = clean()
        for iid in VCSI_IDS[:4]:
            exclude(data, iid)
        for iid in VCSI_IDS[4:8]:
            set_grade(data, iid, 3)
        result = assess(data)["indices"]["vcsi"]
        self.assertEqual(result["point"], 33.3)
        self.assertEqual(len(result["dimensions"]), 3)

    def test_all_na_has_no_numeric_aggregate(self):
        data = clean()
        for iid in VCSI_IDS:
            exclude(data, iid)
        result = assess(data)["indices"]["vcsi"]
        self.assertEqual(result["status"], "NOT_APPLICABLE")
        self.assertIsNone(result["lower"])
        self.assertIsNone(result["point"])

    def test_unassessed_template_is_not_measured_0_to_100(self):
        result = assess(template(CANDIDATE))
        self.assertEqual(result["indices"]["vcsi"]["status"], "NOT_ASSESSED")
        self.assertIsNone(result["indices"]["vcsi"]["lower"])
        self.assertIsNone(result["indices"]["vcsi"]["upper"])
        self.assertEqual(result["indices"]["vcsi"]["evidence_coverage_percent"], 0.0)
        self.assertEqual(result["gate"]["recommendation"], "HOLD")

    def test_partial_equal_bounds_still_do_not_create_a_point(self):
        data = clean()
        row = set_grade(data, "V2.2", 0, partial=True, upper=0)
        row["upper_bound_justification"] = "Synthetic demonstrated bound; separate scoped evidence remains unresolved."
        result = assess(data)["indices"]["vcsi"]
        self.assertEqual((result["lower"], result["upper"], result["status"]), (0.0, 0.0, "INTERVAL"))
        self.assertIsNone(result["point"])

    def test_calibration_packet_has_no_aggregate_or_coverage_for_any_view(self):
        data = clean()
        epi_clean(data)
        data["scope_kind"] = "calibration_packet"
        result = assess(data)
        for item in result["indices"].values():
            self.assertEqual(item["status"], "PACKET_ONLY")
            self.assertIsNone(item["lower"])
            self.assertIsNone(item["evidence_coverage_percent"])

    def test_e5_cannot_leak_into_epi_pre_or_vcsi(self):
        data = clean()
        epi_clean(data)
        for iid in EPI_IDS[-4:]:
            set_grade(data, iid, 3)
        indices = assess(data)["indices"]
        self.assertEqual(indices["epi"]["point"], 20.0)
        self.assertEqual(indices["epi_pre"]["point"], 0.0)
        self.assertEqual(indices["vcsi"]["point"], 0.0)

    def test_more_document_references_do_not_change_scores(self):
        data = clean()
        before = assess(data)["indices"]
        data["indicators"][0]["evidence_refs"] += ["synthetic:duplicate-document-2", "synthetic:duplicate-document-3"]
        self.assertEqual(before, assess(data)["indices"])

    def test_assessment_does_not_mutate_its_input(self):
        data = clean()
        before = copy.deepcopy(data)
        assess(data)
        self.assertEqual(data, before)

    def test_missing_execution_is_a_not_run_status_not_a_deficiency(self):
        data = clean()
        row = set_grade(data, "V3.3", 0, partial=True)
        row["unresolved_reason_codes"] = ["EXECUTION_NOT_RUN"]
        result = assess(data)
        row = next(r for r in result["indicators"] if r["indicator_id"] == "V3.3")
        self.assertEqual((row["primary_status"], row["grade_lower"], row["grade_upper"]), ("NOT_RUN", 0, 3))


class ValidationTests(unittest.TestCase):
    def invalid(self, mutate, message):
        data = clean()
        mutate(data)
        with self.assertRaisesRegex(ValidationError, message):
            assess(data)

    def test_boolean_grade_is_rejected(self):
        self.invalid(lambda d: d["indicators"][0].update(grade_lower=False), "integer")

    def test_float_grade_is_rejected(self):
        self.invalid(lambda d: d["indicators"][0].update(grade_upper=0.0), "integer")

    def test_reversed_bounds_are_rejected(self):
        self.invalid(lambda d: d["indicators"][0].update(grade_lower=2, grade_upper=1), "exceeds")

    def test_duplicate_indicator_is_rejected(self):
        self.invalid(lambda d: d["indicators"].append(dict(d["indicators"][0])), "Duplicate indicator")

    def test_unknown_indicator_is_rejected(self):
        self.invalid(lambda d: d["indicators"][0].update(indicator_id="V9.9"), "Unknown indicator")

    def test_unknown_field_catches_schema_typos(self):
        self.invalid(lambda d: d.update(indicaters=[]), "unknown fields")

    def test_na_without_reason_is_rejected(self):
        data = clean()
        row = exclude(data, "V1.1")
        del row["applicability_reason"]
        with self.assertRaisesRegex(ValidationError, "applicability reason"):
            assess(data)

    def test_narrowed_partial_bounds_require_justification(self):
        data = clean()
        set_grade(data, "V3.3", 0, partial=True, upper=2)
        with self.assertRaisesRegex(ValidationError, "narrowing"):
            assess(data)

    def test_unsupported_nonzero_lower_bound_is_rejected(self):
        self.invalid(lambda d: d["indicators"][0].update(grade_lower=2, grade_upper=2), "highest linked")

    def test_clean_grade_requires_completed_scoped_check(self):
        self.invalid(lambda d: d["indicators"][0].update(check_ids=[]), "completed")

    def test_failed_check_cannot_be_used_to_support_clean_grade(self):
        self.invalid(lambda d: d["gate"]["checks"][0].update(outcome="FAIL"), "grade 0")

    def test_malformed_unicode_is_rejected(self):
        self.invalid(lambda d: d.update(scope_id="bad\ud800"), "Unicode")

    def test_same_episode_is_not_penalized_twice_without_independent_obligation(self):
        data = clean()
        set_grade(data, "V4.1", 2)
        set_grade(data, "V2.1", 2)
        for f in data["findings"]:
            f["episode_id"] = "same-mechanism"
        with self.assertRaisesRegex(ValidationError, "correct-first"):
            assess(data)
        for f in data["findings"]:
            f.update(independent_obligation_justification="Synthetic distinct obligation remains unmet",
                     correct_first_justification="Synthetic separate test stays missing after repairing access")
        self.assertEqual(assess(data)["indices"]["vcsi"]["point"], 8.3)

    def test_restore_commit_does_not_establish_original_pre_chronology(self):
        data = clean()
        row = set_grade(data, "E3.2", 0)
        row["chronology_basis_kind"] = "restoration"
        with self.assertRaisesRegex(ValidationError, "restore events"):
            assess(data)

    def test_git_dates_alone_do_not_establish_pre_chronology(self):
        data = clean()
        row = set_grade(data, "E3.2", 0)
        row["chronology_basis_kind"] = "git_timestamps"
        with self.assertRaisesRegex(ValidationError, "Git dates"):
            assess(data)

    def test_pre_recommendation_is_not_a_completed_pre_decision(self):
        data = clean()
        row = set_grade(data, "E2.2", 0)
        row["observation_state"] = "RECOMMENDED"
        with self.assertRaisesRegex(ValidationError, "recommendation alone"):
            assess(data)
        row.update(assessment_state="ASSESSED_PARTIAL", grade_upper=3,
                   unresolved_reason_codes=["DECISION_NOT_OBSERVED"])
        result = assess(data)
        retained = next(r for r in result["indicators"] if r["indicator_id"] == "E2.2")
        self.assertEqual((retained["chronology"], retained["observation_state"], retained["grade_upper"]), ("PRE", "RECOMMENDED", 3))


if __name__ == "__main__":
    unittest.main()
