import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from helpers import CANDIDATE, blocker, clean
from vcsi.core import assess
from vcsi.report import as_markdown

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def run_cli(self, *args, payload=None):
        return subprocess.run([sys.executable, "-W", "error", "-m", "vcsi", *args], cwd=ROOT,
                              input=payload, capture_output=True, text=True)

    def test_report_json_through_stdin(self):
        result = self.run_cli("report", "-", payload=json.dumps(clean()))
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["indices"]["vcsi"]["point"], 0.0)

    def test_template_is_unassessed_and_held(self):
        result = self.run_cli("template", "--candidate-sha", CANDIDATE, "--scope-kind", "calibration_packet")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = assess(json.loads(result.stdout))
        self.assertEqual(report["gate"]["recommendation"], "HOLD")
        self.assertEqual(report["indices"]["vcsi"]["status"], "PACKET_ONLY")

    def test_markdown_has_all_indicator_records_and_gate(self):
        result = self.run_cli("report", "-", "--format", "markdown", payload=json.dumps(clean()))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Recommendation: READY_FOR_OWNER_REVIEW", result.stdout)
        self.assertIn("| V1.1 |", result.stdout)
        self.assertIn("| E5.4 |", result.stdout)

    def test_blocked_report_exit_zero_means_report_created_not_release_permission(self):
        data = clean()
        data["gate"]["blockers"] = [blocker()]
        result = self.run_cli("report", "-", payload=json.dumps(data))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["gate"]["recommendation"], "BLOCKED")

    def assert_bad(self, payload, message):
        result = self.run_cli("report", "-", payload=payload)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn(message, result.stderr)

    def test_duplicate_json_keys_are_rejected(self):
        self.assert_bad('{"schema_version": 1, "schema_version": 1}', "Duplicate JSON field")

    def test_nested_duplicate_keys_are_rejected(self):
        self.assert_bad('{"gate": {"checks": [], "checks": []}}', "Duplicate JSON field")

    def test_nonfinite_json_number_is_rejected(self):
        self.assert_bad('{"schema_version": NaN}', "Non-finite")

    def test_malformed_json_is_rejected(self):
        self.assert_bad('{"unfinished":', "error:")

    def test_wrong_root_type_is_rejected(self):
        self.assert_bad('[]', "expected an object")

    def test_bad_enum_type_has_no_python_traceback(self):
        data = clean()
        data["gate"]["checks"][0]["method"] = []
        self.assert_bad(json.dumps(data), "method must be")

    def test_excessive_input_is_rejected_before_parsing(self):
        self.assert_bad(" " * (4 * 1024 * 1024 + 1), "4 MiB")

    def test_large_json_integer_has_a_clean_error(self):
        self.assert_bad('{"schema_version": ' + '1' * 5000 + '}', "error:")

    def test_output_is_created_and_existing_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "report.json"
            result = self.run_cli("report", "-", "--output", str(output), payload=json.dumps(clean()))
            self.assertEqual(result.returncode, 0, result.stderr)
            original = output.read_bytes()
            again = self.run_cli("report", "-", "--output", str(output), payload=json.dumps(clean()))
            self.assertEqual(again.returncode, 2)
            self.assertEqual(output.read_bytes(), original)

    def test_invalid_input_never_creates_a_report(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "report.json"
            result = self.run_cli("report", "-", "--output", str(output), payload='{}')
            self.assertEqual(result.returncode, 2)
            self.assertFalse(output.exists())

    def test_output_cannot_overwrite_the_input(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "assessment.json"
            path.write_text(json.dumps(clean()))
            original = path.read_bytes()
            result = self.run_cli("report", str(path), "--output", str(path))
            self.assertEqual(result.returncode, 2)
            self.assertEqual(path.read_bytes(), original)

    def test_markdown_does_not_embed_active_html_from_assessment_fields(self):
        data = clean()
        data["scope_id"] = '<script>alert(1)</script>| extra\n# fake heading'
        result = as_markdown(assess(data))
        self.assertNotIn("<script>", result)
        self.assertNotIn("\n# fake heading", result)
        self.assertIn("&lt;script&gt;", result)


if __name__ == "__main__":
    unittest.main()
