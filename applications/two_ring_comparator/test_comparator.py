"""The three cost targets keep their own evidence sources."""

import unittest

from evidence import answer, delayed_log, theorem_62_placement, upper_site_word
from machine import json_ready, replay, seed


def admitted_log_query(n=3, phase=0):
    return {"kind": "complete-log", "n": n, "phase": phase,
            "log": json_ready(delayed_log(n)),
            "placement": json_ready(replay(n, upper_site_word(n, phase)))}


class ComparatorTests(unittest.TestCase):
    def test_partition_only_query_prices_the_seed(self):
        result = answer({"kind": "partition", "n": 3, "partition": [[0], [1], [2]]})
        self.assertEqual(result["status"], "COMPLETED")
        self.assertEqual(result["result"]["cost"]["exact"], 0)
        self.assertEqual(result["result"]["cost"]["source"]["scope"], "theorem-instance")
        self.assertFalse(result["result"]["literal_placement_returned"])
        self.assertFalse(result["result"]["complete_log_returned"])
        self.assertFalse(result["result"]["cost"]["shortest_path_search"])

    def test_literal_endpoint_differs_from_its_partition_cost(self):
        result = answer({"kind": "literal-placement", "n": 3,
                         "placement": json_ready(theorem_62_placement(3))})
        body = result["result"]
        self.assertEqual(body["cost"]["exact"], 6)
        self.assertEqual(body["partition_cost"]["exact"], 0)
        self.assertTrue(body["placement_cost_differs_from_partition_cost"])
        self.assertFalse(body["complete_log_returned"])
        self.assertEqual(body["cost"]["source"]["theorem"], "Theorem 6.2")
        self.assertNotEqual(body["cost"]["source"]["theorem"], body["partition_cost"]["source"]["theorem"])

    def test_delayed_log_cost_is_higher_than_its_literal_witness(self):
        body = answer(admitted_log_query())["result"]
        self.assertEqual(body["partition_cost"]["exact"], 3)
        self.assertIsNone(body["literal_cost"]["exact"])
        self.assertEqual(body["literal_cost"]["upper_bound"], 4)
        self.assertIsNone(body["cost"]["exact"])
        self.assertEqual(body["cost"]["lower_bound"], 18)
        self.assertFalse(body["cost"]["kappa_evaluated"])
        self.assertTrue(body["history_cost_exceeds_literal_cost"])
        self.assertFalse(body["witness_log_is_target_log"])
        self.assertFalse(body["extremal_family_value_used"])
        self.assertGreater(body["cost"]["lower_bound"], body["literal_cost"]["upper_bound"])

    def test_extremal_family_does_not_price_an_arbitrary_observation(self):
        result = answer({"kind": "extremal-family", "n": 3, "observation": {"log": ["other"], "placement": []}})
        body = result["result"]
        self.assertEqual(body["label"], "extremal-family")
        self.assertEqual(body["expression"], "5*C(n,2)+K_n-n+2")
        self.assertFalse(body["K_n_evaluated"])
        self.assertFalse(body["generic_evaluator"])
        self.assertFalse(body["prices_arbitrary_observation"])
        self.assertFalse(body["supplied_observation_priced"])
        self.assertNotEqual(body["source"]["theorem"], "Theorem 4.3 using the Lemma 4.1 permutation")

    def test_unpriced_targets_are_not_assigned_another_layers_value(self):
        other = answer({"kind": "partition", "n": 3, "partition": [[0, 1], [2]]})
        self.assertEqual(other["result"]["cost"]["status"], "NOT_PRICED")
        self.assertNotIn("exact", other["result"]["cost"])
        mismatched = answer({"kind": "complete-log", "n": 3, "phase": 0,
                             "log": [["transfer", [0]], ["transfer", [1]], ["transfer", [2]],
                                     ["fusion", 1, [0], [1]], ["fusion", 1, [0, 1], [2]]],
                             "placement": json_ready(replay(3, upper_site_word(3, 0)))})
        self.assertEqual(mismatched["result"]["cost"]["status"], "NOT_PRICED")
        self.assertFalse(mismatched["result"]["history_cost_exceeds_literal_cost"])

    def test_malformed_placement_is_invalid_before_a_cost(self):
        result = answer({"kind": "literal-placement", "n": 3,
                         "placement": [[[0, 1], [0], []], [[], [], [2]]]})
        self.assertEqual(result["status"], "INVALID_INPUT")
        self.assertEqual(result["result"]["reason"], "placement")
        self.assertFalse(result["result"]["observation_answered"])

    def test_log_atoms_and_layers_must_be_strict_integers(self):
        placement = json_ready(replay(3, upper_site_word(3, 0)))
        tainted = json_ready(delayed_log(3))
        tainted[0][1] = [1.0]
        tainted[3][1] = True
        queries = [
            [["transfer", [True]]],
            [["transfer", [1.0]]],
            [["transfer", [0, "1"]]],
            [["fusion", True, [0], [1]]],
            tainted,
        ]
        for log in queries:
            with self.subTest(log=log):
                result = answer({"kind": "complete-log", "n": 3, "phase": 0,
                                 "log": log, "placement": placement})
                self.assertEqual(result["status"], "INVALID_INPUT")
                self.assertEqual(result["result"]["reason"], "log")
                self.assertNotIn("lower_bound", result["result"])

    def test_noninteger_domain_is_invalid(self):
        result = answer({"kind": "extremal-family", "n": 3.0})
        self.assertEqual(result["status"], "INVALID_INPUT")
        self.assertEqual(result["result"]["reason"], "domain")
        self.assertFalse(result["result"]["observation_answered"])

    def test_empty_log_at_the_seed_is_unpriced(self):
        for n in (3, 4):
            with self.subTest(n=n):
                result = answer({"kind": "complete-log", "n": n, "phase": 0,
                                 "log": [], "placement": json_ready(seed(n))})
                self.assertEqual(result["status"], "COMPLETED")
                self.assertEqual(result["result"]["log"], [])
                self.assertEqual(result["result"]["cost"]["status"], "NOT_PRICED")
                self.assertFalse(result["result"]["history_cost_exceeds_literal_cost"])


if __name__ == "__main__":
    unittest.main()
