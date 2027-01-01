"""Exercise the published synthetic baseline example and invalid baselines."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from mcp_doctor.cli import main


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
BASELINE = EXAMPLES / "ticket-server-baseline.json"
CURRENT = EXAMPLES / "ticket-server-changed.json"


class BaselineExampleTests(unittest.TestCase):
    def run_cli(self, *args, stdin=""):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), mock.patch("sys.stdin", io.StringIO(stdin)):
            code = main(list(args))
        return code, json.loads(output.getvalue())

    def test_example_reports_each_kind_of_drift_without_manifest_contents(self):
        args = ("check", str(CURRENT), "--baseline", str(BASELINE), "--json")
        code, report = self.run_cli(*args)
        self.assertEqual(code, 0)
        self.assertTrue(report["ok"])
        self.assertFalse(report["baseline"]["match"])
        self.assertEqual(report["findings"][0]["code"], "MCP010")
        self.assertEqual(report["findings"][0]["severity"], "warning")
        baseline = report["baseline"]
        self.assertEqual([item["key"] for item in baseline["added"]], ["tools:list_labels"])
        self.assertEqual([item["key"] for item in baseline["removed"]], ["tools:summarize_ticket"])
        self.assertEqual([item["key"] for item in baseline["changed"]], ["tools:search_tickets"])
        for item in baseline["added"] + baseline["removed"]:
            self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")
        for field in ("baseline_sha256", "current_sha256"):
            self.assertRegex(baseline["changed"][0][field], r"^[0-9a-f]{64}$")
        self.assertNotIn("Search synthetic tickets by text", json.dumps(report))
        self.assertEqual(self.run_cli(*args), (code, report))

        failing_code, failing = self.run_cli(*args, "--fail-on-drift")
        self.assertEqual(failing_code, 1)
        self.assertFalse(failing["ok"])
        self.assertEqual(failing["findings"][0]["severity"], "error")

    def test_reordering_entries_does_not_change_fingerprint(self):
        document = json.loads(BASELINE.read_text(encoding="utf-8"))
        document["tools"].reverse()
        code, report = self.run_cli(
            "check", "-", "--baseline", str(BASELINE), "--json", stdin=json.dumps(document)
        )
        self.assertEqual(code, 0)
        self.assertTrue(report["baseline"]["match"])
        self.assertEqual(report["fingerprint"], report["baseline"]["fingerprint"])

    def test_invalid_baseline_is_an_input_error(self):
        for document, expected in (
            ({"tools": "not an array"}, "MCP005"),
            ({"tools": [{"name": "search", "description": "Find"}]}, "MCP003"),
        ):
            with self.subTest(document=document), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "baseline.json"
                path.write_text(json.dumps(document), encoding="utf-8")
                code, report = self.run_cli("check", str(CURRENT), "--baseline", str(path), "--json")
                self.assertEqual(code, 2)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["baseline"])
                self.assertEqual(report["findings"][0]["code"], "MCP008")
                self.assertIn(expected, report["findings"][0]["message"])


if __name__ == "__main__":
    unittest.main()
