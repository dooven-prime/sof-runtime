"""Evidence envelope for the compression gate. Q2 statuses stay unchanged."""

import unittest

from unittest.mock import patch

from q2.certificate import (
    Q2_DECISION_FILES, XXXIX_ADAPTER_FILES, XL43_ADAPTER_FILES, XL44_ADAPTER_FILES,
    audit_lengths, complete_log_code_bound, source_identities,
)
from q2.common import ResourceLimit
from q2.engine import check
from q2.replay import verify_rejection
from q2_examples import controls


class BoundTests(unittest.TestCase):
    def test_published_code_list_examples(self):
        self.assertEqual(complete_log_code_bound(1, 1), 1)
        self.assertEqual(complete_log_code_bound(3, 2), 90)
        self.assertEqual(complete_log_code_bound(4, 3), 48448)

    def test_length_defect_does_not_invent_a_shorter_word(self):
        defect = audit_lengths(3, 2, "R", 90, 0)
        self.assertEqual(defect["length_status"], "CERTIFICATE_LENGTH_DEFECT")
        self.assertEqual(defect["prehistory_limit"], 89)
        self.assertFalse(defect["shortening"])
        self.assertFalse(defect["uses_causal_summary_count"])
        self.assertEqual(defect["correspondence"], "not_established")
        successor = audit_lengths(3, 2, "T", 10, 10, 12, 11)
        self.assertEqual(successor["length_status"], "CERTIFICATE_LENGTH_DEFECT")
        self.assertIn("successor is not the prehistory plus one raw letter", successor["reasons"])


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = controls()
        cls.results = {name: check(value) for name, value in cls.inputs.items()}

    def test_statuses_and_pass_binding(self):
        for name, result in self.results.items():
            evidence = result["evidence"]
            self.assertEqual(evidence["case"], "event-causal-compression-gate")
            self.assertFalse(evidence["canonical_compiler_admission"])
            identities = evidence["identities"]
            self.assertEqual(identities["request_sha256"], result["request_sha256"])
            self.assertEqual(identities["q2_decision"], source_identities()["q2_decision"])
            self.assertEqual(identities["xxxix_adapter"]["files"], list(XXXIX_ADAPTER_FILES))
            self.assertEqual(identities["xl43_adapter"]["files"], list(XL43_ADAPTER_FILES))
            self.assertEqual(identities["xl44_adapter"]["files"], list(XL44_ADAPTER_FILES))
            self.assertEqual(identities["evidence_envelope"]["files"], ["certificate.py"])
            self.assertNotIn("certificate.py", identities["q2_decision"]["files"])
            self.assertTrue(set(Q2_DECISION_FILES).isdisjoint(XXXIX_ADAPTER_FILES + XL43_ADAPTER_FILES))
            self.assertEqual([item["paper"] for item in identities["citations"]],
                             ["Paper XL", "Paper XXXIX", "Paper XLIII", "Paper XLIV"])
            if result["status"] == "PASS_EXACT":
                model = evidence["model"]
                recovery = result["xxxix_recovery"]
                self.assertEqual(model["state_representation"], "q2-causal-summary")
                self.assertEqual(model["xxxix_forest_ufe"], "RECOVERED")
                self.assertEqual(recovery["status"], "RECOVERED")
                self.assertEqual(recovery["fields"], ["origin", "absorptions", "carrier", "continuations"])
                self.assertFalse(recovery["minimality"])
                self.assertEqual(recovery["forest_to_gamma_injective"], "not_claimed")
                self.assertFalse(recovery["defects"])
                self.assertEqual(model["xl43_distinguishing_bound"], "not_applicable")
                self.assertNotIn("certificate", evidence)
            else:
                self.assertEqual(evidence["model"]["xxxix_forest_ufe"], "not_bound")
                self.assertNotIn("xxxix_recovery", result)

    def test_existing_rejections_meet_the_code_list_bound(self):
        for name, result in self.results.items():
            if "witness" not in result:
                continue
            with self.subTest(name=name):
                evidence = result["evidence"]
                self.assertEqual(evidence["failed_field"]["kind"], result["witness"]["clause"]["kind"])
                self.assertEqual(evidence["failed_field"]["label"], result["witness"]["clause"]["label"])
                certificate = evidence["certificate"]
                self.assertEqual(certificate["length_status"], "WITHIN_CODE_LIST_BOUND")
                self.assertEqual(result["status"][:5], "FAIL_")
                replay = verify_rejection(self.inputs[name], result)
                self.assertEqual(replay["status"], "VALID_REJECTION_WITNESS")
                self.assertEqual(replay["certificate"], certificate)

    def test_empty_and_incomplete_runs_are_not_rejections(self):
        raw = controls()["gamma_n2"]
        raw["selected"] = [0]
        empty = check(raw)
        self.assertEqual(empty["status"], "EMPTY_REGISTERED_DOMAIN")
        self.assertEqual(empty["evidence"]["scope_status"], "vacuous-registration")
        self.assertNotIn("certificate", empty["evidence"])
        limited = controls()["gamma_n4"]
        limited["resources"] = {"max_states": 1}
        stopped = check(limited)
        self.assertEqual(stopped["status"], "UNRESOLVED_LIMIT")
        self.assertEqual(stopped["evidence"]["scope_status"], "incomplete")
        self.assertFalse(stopped["evidence"]["mathematical_decision"])

    def test_swapped_ports_remain_the_recovery_order(self):
        raw = controls()["gamma_n2"]
        raw["environment"]["kernel_ports"] = [1, 0]
        result = check(raw)
        self.assertEqual(result["status"], "PASS_EXACT")
        self.assertEqual(result["xxxix_recovery"]["ports"], [1, 0])
        self.assertEqual(result["xxxix_recovery"]["status"], "RECOVERED")

    def test_recovery_resource_stop_keeps_the_q2_pass(self):
        def stop(*_args, **_kwargs):
            raise ResourceLimit("recovery budget")

        with patch("q2.engine.recover", side_effect=stop):
            result = check(controls()["gamma_n2"])
        self.assertEqual(result["status"], "PASS_EXACT")
        self.assertEqual(result["xxxix_recovery"]["status"], "UNRESOLVED")
        self.assertEqual(result["xxxix_recovery"]["reason"], "resource")
        self.assertEqual(result["evidence"]["model"]["xxxix_forest_ufe"], "UNRESOLVED")

    def test_completed_recovery_mismatch_is_not_a_resource_stop(self):
        def mismatch(*_args, **_kwargs):
            return {"status": "RECOVERY_DEFECT", "paper": "Paper XXXIX", "paper_version": "1.0",
                    "defects": ["origin mismatch"]}

        with patch("q2.engine.recover", side_effect=mismatch):
            result = check(controls()["gamma_n2"])
        self.assertEqual(result["status"], "PASS_EXACT")
        self.assertEqual(result["evidence"]["model"]["xxxix_forest_ufe"], "RECOVERY_DEFECT")


if __name__ == "__main__":
    unittest.main()
