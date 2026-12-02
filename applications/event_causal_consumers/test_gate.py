"""Evidence envelope for the compression gate. Q2 statuses stay unchanged."""

import copy
import unittest

from unittest.mock import patch

from q2.certificate import (
    Q2_DECISION_FILES, XXXIX_ADAPTER_FILES, XL43_ADAPTER_FILES, XL44_ADAPTER_FILES,
    audit_lengths, complete_log_code_bound, evidence_for, source_identities,
)
from q2.common import InputError, ResourceLimit
from q2.engine import check
from q2.replay import verify_rejection
from q2_examples import controls


NORMATIVE_FIELDS = (
    "implementation_status", "canonical_compiler_admission", "domain_complete",
    "request_sha256", "domain", "types", "command_labels", "status", "q_states",
    "witness", "vacuous", "detail", "evaluation_steps", "xxxix_recovery", "xl43", "xl44",
)


def normative(result):
    return {key: copy.deepcopy(result[key]) for key in NORMATIVE_FIELDS if key in result}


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

    def test_evidence_stage_does_not_rewrite_a_completed_decision(self):
        raw = controls()["forget_ports"]
        baseline = check(raw)
        self.assertEqual(baseline["status"], "FAIL_READ")
        self.assertTrue(baseline["evidence"]["current_use"])
        self.assertEqual(baseline["evidence"]["stage"], "completed")
        held = normative(baseline)

        def alter_serialization(result, env=None):
            evidence = evidence_for(result, env)
            evidence["serialization"] = "altered"
            return evidence

        with patch("q2.engine.evidence_for", side_effect=alter_serialization):
            altered = check(raw)
        self.assertEqual(normative(altered), held)
        self.assertEqual(altered["evidence"]["serialization"], "altered")
        self.assertTrue(altered["evidence"]["current_use"])

        def short_bound(n, m):
            return 1

        with patch("q2.certificate.complete_log_code_bound", side_effect=short_bound):
            reaudited = check(raw)
        self.assertEqual(normative(reaudited), held)
        self.assertEqual(reaudited["evidence"]["certificate"]["length_status"], "CERTIFICATE_LENGTH_DEFECT")
        self.assertEqual(reaudited["evidence"]["stage"], "completed")

        def dirty(result, env=None):
            result["status"] = "INVALID_INPUT"
            result["witness"] = {"tampered": True}
            raise KeyError("partial seal")

        with patch("q2.certificate.audit_lengths", side_effect=InputError("audit rejected")):
            isolated = check(raw)
        self.assertEqual(normative(isolated), held)
        self.assertEqual(isolated["status"], "FAIL_READ")
        self.assertEqual(isolated["evidence"]["reason"], "exception")
        self.assertFalse(isolated["evidence"]["current_use"])

        injections = (
            (InputError("audit rejected"), "exception"),
            (KeyError("partial seal"), "unfinished"),
            (OSError("seal target"), "seal"),
            (ResourceLimit("evidence budget"), "resource"),
        )
        for exc, reason in injections:
            with self.subTest(reason=reason):
                with patch("q2.engine.evidence_for", side_effect=exc):
                    isolated = check(raw)
                self.assertEqual(normative(isolated), held)
                self.assertEqual(isolated["status"], "FAIL_READ")
                evidence = isolated["evidence"]
                self.assertEqual(evidence["stage"], "unfinished")
                self.assertEqual(evidence["reason"], reason)
                self.assertFalse(evidence["current_use"])
                self.assertFalse(evidence["mathematical_decision"])
                self.assertNotIn("certificate", evidence)
                if reason == "resource":
                    self.assertEqual(evidence["limit"], "UNRESOLVED")

        with patch("q2.engine.evidence_for", side_effect=dirty):
            isolated = check(raw)
        self.assertEqual(normative(isolated), held)
        self.assertEqual(isolated["witness"]["clause"]["kind"], "R")
        self.assertNotIn("tampered", isolated["witness"])
        self.assertFalse(isolated["evidence"]["current_use"])

    def test_validation_budget_stop_keeps_the_completed_decision(self):
        raw = controls()["forget_ports"]
        baseline = check(raw)
        held = normative(baseline)

        def exhaust(_budget):
            raise ResourceLimit("validation budget")

        with patch("q2.engine._evidence_budget", side_effect=exhaust):
            stopped = check(raw)
        self.assertEqual(normative(stopped), held)
        self.assertEqual(stopped["status"], "FAIL_READ")
        self.assertEqual(stopped["evidence"]["stage"], "unfinished")
        self.assertEqual(stopped["evidence"]["reason"], "resource")
        self.assertEqual(stopped["evidence"]["limit"], "UNRESOLVED")
        self.assertFalse(stopped["evidence"]["current_use"])

    def test_generation_budget_stop_has_no_completed_decision(self):
        limited = controls()["gamma_n4"]
        limited["resources"] = {"max_states": 1}
        stopped = check(limited)
        self.assertEqual(stopped["status"], "UNRESOLVED_LIMIT")
        self.assertNotIn("q_states", stopped)
        self.assertNotIn("witness", stopped)
        self.assertFalse(stopped["evidence"]["current_use"])
        self.assertFalse(stopped["evidence"]["mathematical_decision"])
        self.assertEqual(stopped["evidence"]["scope_status"], "incomplete")


if __name__ == "__main__":
    unittest.main()
