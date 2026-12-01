"""Prefix labels sit beside the future-event key. They do not change it."""

import unittest
from unittest.mock import patch

from q2.engine import check
from q2.xl43 import future_key, graph, registerable
from q2.xl44 import observe_depth, prefix_key, prefix_label
from q2_examples import controls
from test_xl43 import xl43_request


class PrefixTests(unittest.TestCase):
    def test_depth_zero_is_future_only(self):
        record = observe_depth(3, 0)
        self.assertEqual(record["status"], "FINITE_EXACT")
        count = record["finite_state_count"]
        self.assertEqual(count["classes"], count["future_classes"])
        self.assertEqual(count["classes"], 10)
        states, _transitions = graph(3)
        ready = registerable(states, _transitions)
        registered = next(state for state in states if state.origin is not None)
        self.assertEqual(prefix_label(registered, 0), ("future-only",))
        self.assertEqual(prefix_key(registered, 0, ready)[0], future_key(registered, ready))

    def test_positive_depth_reports_three_separate_outputs(self):
        record = observe_depth(3, 1)
        self.assertEqual(record["status"], "FINITE_EXACT")
        self.assertGreater(record["finite_state_count"]["classes"], record["finite_state_count"]["future_classes"])
        self.assertIn("first j selected absorptions", record["observation_semantics"]["registration_and_prefix"])
        growth = record["asymptotic_growth"]
        self.assertEqual(growth["status"], "cited-theorem")
        self.assertTrue(growth["not_computed_from_finite_count"])
        self.assertEqual(growth["fixed_positive_depth_base"]["value"], 4)
        self.assertIn("9/2", growth["linear_depth_base"]["statement"])
        self.assertIn("tends to 1", growth["above_critical_density"]["statement"])
        self.assertIn("1/2", growth["critical_window"]["statement"])
        self.assertEqual(record["certificates"]["different_label"], "current L_j report")
        self.assertGreater(record["certificates"]["future_key_pairs_replayed"], 0)
        self.assertGreater(record["certificates"]["label_pairs"], 0)

    def test_prefix_record_does_not_change_q2_or_xl43(self):
        raw = xl43_request()
        result = check(raw)
        with patch("q2.engine.xl44_observe", return_value={"status": "UNRESOLVED", "paper": "Paper XLIV",
                                                           "paper_version": "1.0"}):
            replaced = check(raw)
        self.assertEqual(result["status"], replaced["status"])
        self.assertEqual(result.get("q_states"), replaced.get("q_states"))
        self.assertEqual(result["xl43"]["classes"], replaced["xl43"]["classes"])
        self.assertEqual(result["xl44"]["status"], "FINITE_EXACT")
        ordinary = check(controls()["gamma_n3"])
        self.assertNotIn("xl44", ordinary)


if __name__ == "__main__":
    unittest.main()
