import unittest
from src.refusal_layer import (
    classify_refusal,
    decide_action,
    format_report,
    summarize,
)

class TestRefusalLayer(unittest.TestCase):
    def test_editable_and_blocked_is_platform(self):
        ev = {"file_editable": True, "execution_blocked": True}
        self.assertEqual(classify_refusal(ev), "platform")

    def test_policy_denied_signal_is_platform(self):
        ev = {"signals": ["Policy_Denied", "other"]}
        self.assertEqual(classify_refusal(ev), "platform")

    def test_unwritable_path_is_file(self):
        ev = {"file_editable": False}
        self.assertEqual(classify_refusal(ev), "file")

    def test_timeout_signal_is_system(self):
        ev = {"signals": ["timeout", "something"]}
        self.assertEqual(classify_refusal(ev), "system")

    def test_empty_evidence_is_unknown(self):
        ev = {}
        self.assertEqual(classify_refusal(ev), "unknown")

    def test_platform_action_stops_editing(self):
        action = decide_action("platform")
        self.assertTrue(action["stop_editing_files"])
        self.assertEqual(action["next_step"], "report")

    def test_file_action_does_not_stop_editing(self):
        action = decide_action("file")
        self.assertFalse(action["stop_editing_files"])
        self.assertEqual(action["next_step"], "retry")

    def test_unknown_action_investigates_not_retries(self):
        action = decide_action("unknown")
        self.assertFalse(action["stop_editing_files"])
        self.assertEqual(action["next_step"], "investigate")

    def test_format_report_contains_all_fields(self):
        data = {
            "layer": "file",
            "evidence": {"key": "value"},
            "can_bypass": True,
            "what_remains": "nothing",
        }
        report = format_report(data)
        self.assertIn("Layer: file", report)
        self.assertIn("Evidence: {'key': 'value'}", report)
        self.assertIn("Can it be bypassed: True", report)
        self.assertIn("What remains: nothing", report)

    def test_summarize_counts_layers(self):
        layers = ["file", "system", "file", "platform", "unknown", "file"]
        counts = summarize(layers)
        self.assertEqual(counts, {"file": 3, "system": 1, "platform": 1, "unknown": 1})

    def test_signals_case_insensitive(self):
        ev = {"signals": ["PoLiCy_DeNiEd", "403"]}  # mixed case
        self.assertEqual(classify_refusal(ev), "platform")

if __name__ == "__main__":
    unittest.main()
