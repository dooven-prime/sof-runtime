"""Lifecycle ledger queries stay on their own observation contracts."""

import unittest

from ledger import answer
import fibre
from chain import selected_chain
from endpoint import endpoint_fibre
from machine import QueryError, json_ready
from surplus import all_right_log, all_right_word, minimum_length


class LedgerTests(unittest.TestCase):
    def test_same_endpoint_can_have_distinct_selected_chains(self):
        first = answer({"kind": "selected-chain", "n": 4, "source": [0, 1], "word": "dpdpd"})
        second = answer({"kind": "selected-chain", "n": 4, "source": [0, 1], "word": "dppdpdpd"})
        self.assertEqual(first["status"], "COMPLETED")
        self.assertEqual(first["result"]["status"], "REGISTERED")
        self.assertEqual(second["result"]["status"], "REGISTERED")
        self.assertEqual(first["result"]["placement"], second["result"]["placement"])
        self.assertNotEqual(first["result"]["selected_absorption_chain"], second["result"]["selected_absorption_chain"])
        self.assertGreater(second["result"]["replay"]["complete_fusion_count"],
                           second["result"]["replay"]["selected_absorption_count"])
        self.assertNotIn("candidate_histories", first["result"])
        self.assertFalse(first["result"]["complete_log_fibre_returned"])

    def test_unregistered_word_is_not_a_fibre(self):
        result = answer({"kind": "selected-chain", "n": 3, "source": [0, 1], "word": "p"})
        self.assertEqual(result["result"]["status"], "UNREGISTERED")
        self.assertEqual(result["result"]["selected_absorption_chain"], [])

    def test_placement_membership_is_exact_and_separate(self):
        origin, chain, placement = fibre.one_member(3, frozenset((0, 1)), 20000)
        query = {
            "kind": "placement-fibre", "n": 3, "source": [0, 1],
            "origin": json_ready(origin),
            "chain": json_ready(chain),
            "placement": json_ready(placement),
        }
        accepted = answer(query)
        rejected = answer({**query, "placement": [[0, [0]], [1, [1]], [2, [2]]]})
        self.assertEqual(accepted["result"]["status"], "MEMBER")
        self.assertTrue(accepted["result"]["formula_agrees"])
        self.assertEqual(accepted["result"]["enumerated_cardinality"], accepted["result"]["formula_cardinality"])
        self.assertEqual(rejected["result"]["status"], "NOT_MEMBER")
        self.assertFalse(rejected["result"]["membership"])
        self.assertNotIn("candidate_histories", accepted["result"])
        identities = accepted["model"]["source_identities"]
        self.assertNotEqual(identities["chain"]["sha256"], identities["placement_fibre"]["sha256"])
        self.assertEqual({item["paper"] for item in identities["citations"]},
                         {"Paper XLI", "Paper XLII", "proper-arc registered summaries", "Paper XLV"})
        self.assertEqual(identities["ledger"]["files"], ["ledger.py"])

    def test_invalid_placement_and_records_are_not_members(self):
        origin, chain, placement = fibre.one_member(3, frozenset((0, 1)), 20000)
        rows = json_ready(placement)
        duplicated = [*rows, [rows[0][0], [999]]]
        query = {
            "kind": "placement-fibre", "n": 3, "source": [0, 1],
            "origin": json_ready(origin), "chain": json_ready(chain), "placement": duplicated,
        }
        rejected = answer(query)
        self.assertEqual(rejected["status"], "INVALID_INPUT")
        self.assertEqual(rejected["result"]["reason"], "placement")
        self.assertNotEqual(rejected["result"].get("status"), "MEMBER")
        broken_origin = answer({**query, "placement": rows, "origin": ["d", [], [], 0]})
        self.assertEqual(broken_origin["status"], "INVALID_INPUT")
        self.assertEqual(broken_origin["result"]["reason"], "origin")
        boolean_port = answer({**query, "placement": rows, "origin": ["d", [True, [0, 1]], [1, [2]], 0]})
        self.assertEqual(boolean_port["status"], "INVALID_INPUT")
        self.assertEqual(boolean_port["result"]["reason"], "origin")
        wrong_action = answer({**query, "placement": rows, "chain": [["p", [0, [0]], [1, [1]], 0, [0, 1]]]})
        self.assertEqual(wrong_action["status"], "INVALID_INPUT")
        self.assertEqual(wrong_action["result"]["reason"], "chain")

    def test_endpoint_fibre_keeps_distinct_complete_logs(self):
        forgotten = answer({"kind": "forget-log", "n": 3})
        self.assertEqual(forgotten["result"]["status"], "INFORMATION_LOST")
        self.assertTrue(forgotten["result"]["logs_distinct"])
        self.assertEqual(set(forgotten["result"]["forgotten_object"]), {"placement"})
        endpoint = answer({
            "kind": "endpoint-log-fibre", "n": 3,
            "placement": forgotten["result"]["terminal_placement"],
        })
        self.assertEqual(endpoint["result"]["status"], "ENUMERATED")
        self.assertGreater(endpoint["result"]["cardinality"], 1)
        self.assertEqual(endpoint["result"]["cardinality"], endpoint["result"]["theorem_cardinality"])
        self.assertEqual(len(endpoint["result"]["candidate_histories"]), endpoint["result"]["cardinality"])
        self.assertFalse(endpoint["result"]["selected_absorption_chain_returned"])
        self.assertFalse(forgotten["result"]["performance_claim"])

    def test_zero_surplus_is_only_the_specified_pair(self):
        result = answer({"kind": "all-right-surplus", "n": 3})["result"]
        self.assertEqual(result["status"], "UNIQUE_LITERAL_WORD")
        self.assertEqual(result["surplus"], 0)
        self.assertEqual(result["shortest_word_count"], 1)
        self.assertEqual(result["length"], 8)
        self.assertEqual(result["word"], "dppdpdpp")
        self.assertFalse(result["endpoint_only"]["uniqueness_claimed"])
        self.assertNotEqual(result["endpoint_only"]["observation_contract"], result["observation_contract"])

    def test_resource_stop_does_not_answer_membership(self):
        origin, chain, placement = fibre.one_member(3, frozenset((0, 1)), 20000)
        result = answer({
            "kind": "placement-fibre", "n": 3, "source": [0, 1],
            "origin": json_ready(origin),
            "chain": json_ready(chain),
            "placement": json_ready(placement),
        }, state_limit=1)
        self.assertEqual(result["status"], "UNRESOLVED_LIMIT")
        self.assertFalse(result["result"]["observation_answered"])
        self.assertNotIn("membership", result["result"])

    def test_malformed_query_is_invalid(self):
        result = answer({"kind": "selected-chain", "n": 3, "source": [0, 1], "word": "x"})
        self.assertEqual(result["status"], "INVALID_INPUT")
        self.assertEqual(answer({"kind": "endpoint-log-fibre", "n": 5, "placement": [[0, [0, 1, 2]]]})["result"]["reason"], "query")

    def test_selected_chain_rejects_a_source_outside_the_proper_arc(self):
        for source in (frozenset({0, 1, 2, 3}), frozenset({0, 2})):
            with self.subTest(source=sorted(source)):
                with self.assertRaises(QueryError) as caught:
                    selected_chain(4, source, "dpdpd")
                self.assertEqual(caught.exception.reason, "proper-arc")
                result = answer({"kind": "selected-chain", "n": 4, "source": sorted(source), "word": "dpdpd"})
                self.assertEqual(result["status"], "INVALID_INPUT")
                self.assertEqual(result["result"]["reason"], "proper-arc")
                self.assertNotIn(result["result"].get("status"), {"REGISTERED", "UNREGISTERED"})

    def test_endpoint_rejects_a_placement_before_lookup(self):
        invalid = (
            [[0, [0, 1]], [0, [2]]],
            [[0, []], [1, [0, 1, 2]]],
            [[0, [0, 1]], [1, [1, 2]]],
            [[0, [0, 1]]],
            [[3, [0, 1, 2]]],
        )
        for placement in invalid:
            with self.subTest(placement=placement):
                with self.assertRaises(QueryError) as caught:
                    endpoint_fibre(3, placement, 1)
                self.assertEqual(caught.exception.reason, "placement")
                result = answer({"kind": "endpoint-log-fibre", "n": 3, "placement": placement})
                self.assertEqual(result["status"], "INVALID_INPUT")
                self.assertEqual(result["result"]["reason"], "placement")
                self.assertNotIn(result["result"].get("status"), {"CHECK_DEFECT", "NOT_MEMBER", "ENUMERATED"})
        absent = answer({"kind": "endpoint-log-fibre", "n": 4, "placement": [[0, [0, 2]], [1, [1]], [2, [3]]]})
        self.assertEqual(absent["result"]["status"], "NOT_MEMBER")

    def test_declared_domain_endpoint_cardinalities_and_both_all_right_words(self):
        from endpoint import _fibres, expected_cardinality
        for n in (3, 4):
            for placement, logs in _fibres(n, 20000).items():
                self.assertEqual(len(logs), expected_cardinality(n, len(placement)))
            result = answer({"kind": "all-right-surplus", "n": n})["result"]
            self.assertEqual(result["status"], "UNIQUE_LITERAL_WORD")
            self.assertEqual(result["complete_log"], json_ready(all_right_log(n)))
            self.assertEqual(result["endpoint_site"], n - 1)
            self.assertEqual(result["word"], all_right_word(n))
            self.assertEqual(result["length"], minimum_length(n))
            self.assertEqual(result["shortest_word_count"], 1)
            self.assertEqual(result["surplus"], 0)
            self.assertFalse(result["endpoint_only"]["uniqueness_claimed"])


if __name__ == "__main__":
    unittest.main()
