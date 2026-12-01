"""Finite XLIII future-event check. It does not change a Q2 decision."""

import unittest
from unittest.mock import patch

from q2.engine import check
from q2.xl43 import distinguish, future_key, graph, observe, registerable, run
from q2_examples import controls


def xl43_request(n=3):
    raw = controls()["gamma_n3"]
    raw["environment"] = {"defect": [0 if q == 1 else q for q in range(n)], "seed": list(range(n))}
    raw["selected"] = [0, 1]
    return raw


class QuotientTests(unittest.TestCase):
    def test_small_domains_match_the_future_event_quotient(self):
        expected = {3: (30, 10), 4: (176, 65)}
        for n, (states, classes) in expected.items():
            with self.subTest(n=n):
                record = observe(n)
                self.assertEqual(record["status"], "FINITE_EXACT")
                self.assertEqual((record["states"], record["classes"]), (states, classes))
                self.assertTrue(record["keys_match_future_congruence"])
                self.assertTrue(record["same_key_successor_and_output"])
                self.assertLessEqual(record["max_word_length"], record["bound"])
                self.assertEqual(record["bound"], 6 * n - 10)
                self.assertEqual(record["all_n"], "theorem")

    def test_distinguishing_word_is_replayed(self):
        states, transitions = graph(3)
        ready = registerable(states, transitions)
        representatives = {}
        for state in states:
            representatives.setdefault(future_key(state, ready), state)
        left, right = list(representatives.values())[:2]
        found = distinguish(3, left, right, ready)
        self.assertIsNotNone(found)
        self.assertTrue(found["replayed"])
        self.assertLessEqual(found["length"], 6 * 3 - 10)
        self.assertNotEqual(run(3, left, found["word"])[1], run(3, right, found["word"])[1])

    def test_adapter_does_not_change_the_q2_decision(self):
        raw = xl43_request()
        decided = check(raw)
        with patch("q2.engine.xl43_observe", return_value={"status": "UNRESOLVED", "paper": "Paper XLIII",
                                                           "paper_version": "1.0"}):
            replaced = check(raw)
        self.assertEqual(decided["status"], replaced["status"])
        self.assertEqual(decided.get("q_states"), replaced.get("q_states"))
        self.assertEqual(decided["xl43"]["status"], "FINITE_EXACT")
        self.assertEqual(decided["evidence"]["model"]["xl43_theorems"], ["6.1", "6.2"])
        ordinary = check(controls()["gamma_n3"])
        self.assertNotIn("xl43", ordinary)
        self.assertEqual(ordinary["evidence"]["model"]["xl43_distinguishing_bound"], "not_applicable")

    def test_observer_budget_does_not_replace_a_completed_decision(self):
        from q2.common import Budget, ResourceLimit
        import time
        budget = Budget(max_seconds=1)
        budget.started = time.monotonic() - 5
        started = time.monotonic()
        with self.assertRaises(ResourceLimit):
            observe(5, budget)
        self.assertLess(time.monotonic() - started, 1)
        raw = xl43_request()

        def exhaust(n, budget=None):
            if budget is not None:
                budget.tick()
                budget.steps = budget.max_steps
                budget.tick()
            raise AssertionError("enumeration continued after the budget was exhausted")

        with patch("q2.xl43.graph", exhaust), patch("q2.xl44.graph", exhaust):
            result = check(raw)
        self.assertEqual(result["status"], "PASS_EXACT")
        self.assertEqual(result["xl43"]["status"], "UNRESOLVED")
        self.assertEqual(result["xl43"]["reason"], "resource")
        self.assertEqual(result["xl44"]["status"], "UNRESOLVED")
        self.assertEqual(result["xl44"]["reason"], "resource")


if __name__ == "__main__":
    unittest.main()
