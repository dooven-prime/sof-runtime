"""Independent checks for the observation-obligation envelope.

These tests do not cache a result and do not schedule reuse, revalidation,
or redo. A passing check is not an external mathematical authorization.
"""

import copy
import json
import sys
import unittest
from pathlib import Path

from envelope import _digest, issue, verify_envelope, verify_identities


DIGEST = "a" * 64
OTHER = "b" * 64


def contract(name, fields):
    return {"id": name, "version": "v0", "normative_fields": list(fields)}


def nodes(name, digest=DIGEST):
    return [{"id": name, "sha256": digest}]


def base_issue(**overrides):
    arguments = {
        "contract": contract("q2-decision", ["status", "q_states"]),
        "query": {"n": 3, "consumer": "declared"},
        "generation": nodes("q2-decision-generation"),
        "validation": nodes("q2-decision-validation"),
        "record": {"status": "FAIL_READ", "q_states": 2, "xxxix_recovery": {"status": "not_bound"},
                   "current_use": True, "certificate": {"length_status": "CERTIFICATE_LENGTH_DEFECT"}},
        "execution": {"finished": True, "max_steps": 10},
        "evidence_stage": "completed",
        "local_evidence_completion": True,
        "citation": {"archive_location": "moved-link"},
    }
    arguments.update(overrides)
    return issue(**arguments)


class IdentityTests(unittest.TestCase):
    def test_non_semantic_context_does_not_change_identities(self):
        first = base_issue()
        second = base_issue(
            execution={"finished": True, "max_steps": 99, "output_dir_ignored": False},
            citation={"archive_location": "other-shelf", "run_number_note": "not-an-identity"},
            local_evidence_completion=True,
        )
        self.assertTrue(first["admitted"])
        self.assertEqual(first["identities"], second["identities"])
        self.assertNotEqual(first["slots"]["budget"], second["slots"]["budget"])
        self.assertNotEqual(first["slots"]["admission"]["citation"], second["slots"]["admission"]["citation"])
        encoded = str(first)
        for excluded in ("workspace", "output_path", "run_id", "job_id"):
            self.assertNotIn(excluded, encoded)

    def test_excluded_fields_and_paths_are_refused(self):
        refused = base_issue(query={"n": 3, "workspace": "E:/private/run"})
        self.assertFalse(refused["admitted"])
        self.assertIsNone(refused["identities"])
        pathed = base_issue(generation=[{"id": "generator", "sha256": DIGEST, "role": "E:/build/engine.py"}])
        self.assertFalse(pathed["admitted"])
        self.assertEqual(pathed["external_use_qualification"], "not_granted")

    def test_each_identity_moves_only_with_its_input(self):
        original = base_issue()
        changed_query = base_issue(query={"n": 4, "consumer": "declared"})
        changed_closure = base_issue(validation=nodes("q2-decision-validation", OTHER))
        changed_result = base_issue(record={"status": "FAIL_GUARD", "q_states": 2})
        self.assertNotEqual(original["identities"]["semantic_input_id"], changed_query["identities"]["semantic_input_id"])
        self.assertNotEqual(original["identities"]["normative_result_id"], changed_query["identities"]["normative_result_id"])
        self.assertEqual(original["identities"]["execution_closure_id"], changed_query["identities"]["execution_closure_id"])
        self.assertEqual(original["identities"]["semantic_input_id"], changed_closure["identities"]["semantic_input_id"])
        self.assertNotEqual(original["identities"]["execution_closure_id"], changed_closure["identities"]["execution_closure_id"])
        self.assertEqual(original["identities"]["generation_id"], changed_closure["identities"]["generation_id"])
        self.assertNotEqual(original["identities"]["validation_id"], changed_closure["identities"]["validation_id"])
        self.assertEqual(original["identities"]["semantic_input_id"], changed_result["identities"]["semantic_input_id"])
        self.assertEqual(original["identities"]["execution_closure_id"], changed_result["identities"]["execution_closure_id"])
        self.assertNotEqual(original["identities"]["normative_result_id"], changed_result["identities"]["normative_result_id"])

    def test_local_completion_is_not_external_authorization(self):
        issued = base_issue()
        self.assertEqual(issued["slots"]["evidence"]["stage"], "completed")
        self.assertTrue(issued["slots"]["evidence"]["local_evidence_completion"])
        self.assertEqual(issued["external_use_qualification"], "not_granted")
        self.assertEqual(issued["slots"]["projection"], {"status": "FAIL_READ", "q_states": 2})
        self.assertNotIn("certificate", issued["slots"]["projection"])
        self.assertIsNone(issued["treatment"])
        without_flag = base_issue(local_evidence_completion=False)
        self.assertEqual(issued["identities"], without_flag["identities"])

    def test_unfinished_execution_does_not_issue_a_result_identity(self):
        stopped = base_issue(evidence_stage="unfinished", execution={"finished": False, "limit": "UNRESOLVED"})
        self.assertTrue(stopped["admitted"])
        self.assertIsNone(stopped["slots"]["projection"])
        self.assertIsNone(stopped["identities"]["normative_result_id"])
        self.assertIsNotNone(stopped["identities"]["semantic_input_id"])
        self.assertIsNotNone(stopped["identities"]["execution_closure_id"])
        self.assertEqual(stopped["external_use_qualification"], "not_granted")

    def test_checker_recomputes_and_rejects_a_forged_identity(self):
        issued = base_issue()
        self.assertTrue(verify_identities(issued)["ok"])
        forged = copy.deepcopy(issued)
        forged["identities"]["semantic_input_id"] = OTHER
        checked = verify_identities(forged)
        self.assertFalse(checked["ok"])
        self.assertIn("semantic_input_id", checked["mismatches"])
        forged["identities"]["normative_result_id"] = "f" * 64
        self.assertIn("normative_result_id", verify_identities(forged)["mismatches"])

    def test_contract_projection_splits_one_frozen_record(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "event_causal_consumers"))
        from q2.engine import check
        from q2_examples import controls

        frozen = check(controls()["gamma_n2"])
        self.assertEqual(frozen["status"], "PASS_EXACT")
        self.assertIn("xxxix_recovery", frozen)
        q2 = contract("event-causal-compression-gate.q2-decision", ["status", "q_states", "domain"])
        recovery = contract("event-causal-compression-gate.xxxix-recovery", ["xxxix_recovery"])
        common = {
            "query": {"control": "gamma_n2"},
            "generation": nodes("declared-by-the-contract"),
            "validation": nodes("declared-validation"),
            "record": frozen,
            "execution": {"finished": True},
            "evidence_stage": "completed",
            "local_evidence_completion": frozen["evidence"]["current_use"],
        }
        q2_issued = issue(contract=q2, **common)
        recovery_issued = issue(contract=recovery, **common)
        self.assertTrue(q2_issued["slots"]["evidence"]["local_evidence_completion"])
        self.assertEqual(q2_issued["external_use_qualification"], "not_granted")
        self.assertNotEqual(q2_issued["identities"]["semantic_input_id"], recovery_issued["identities"]["semantic_input_id"])
        changed = copy.deepcopy(frozen)
        changed["xxxix_recovery"] = {**changed["xxxix_recovery"], "status": "RECOVERY_DEFECT"}
        q2_again = issue(contract=q2, **{**common, "record": changed})
        recovery_again = issue(contract=recovery, **{**common, "record": changed})
        self.assertEqual(q2_issued["identities"]["normative_result_id"], q2_again["identities"]["normative_result_id"])
        self.assertNotEqual(recovery_issued["identities"]["normative_result_id"], recovery_again["identities"]["normative_result_id"])
        self.assertNotEqual(q2_issued["identities"]["execution_closure_id"], issue(
            contract=q2, **{**common, "validation": nodes("other-validation", OTHER)},
        )["identities"]["execution_closure_id"])


class EnvelopeConsistencyTests(unittest.TestCase):
    def test_honest_unfinished_envelope_passes(self):
        stopped = base_issue(
            evidence_stage="unfinished", local_evidence_completion=False,
            execution={"finished": False, "limit": "UNRESOLVED"},
        )
        self.assertTrue(verify_identities(stopped)["ok"])
        self.assertTrue(verify_envelope(stopped)["ok"])
        self.assertIsNone(stopped["identities"]["normative_result_id"])

    def test_projection_copies_are_not_aliases(self):
        issued = base_issue()
        self.assertIsNot(issued["inputs"]["projection"], issued["slots"]["projection"])
        issued["slots"]["projection"]["status"] = "PASS_EXACT"
        self.assertEqual(issued["inputs"]["projection"]["status"], "FAIL_READ")
        self.assertTrue(verify_identities(issued)["ok"])
        checked = verify_envelope(issued)
        self.assertFalse(checked["ok"])
        self.assertIn("projection", checked["mismatches"])

    def test_external_slot_tampering_fails_the_consumer_check_only(self):
        issued = json.loads(json.dumps(base_issue()))
        self.assertTrue(verify_envelope(issued)["ok"])
        cases = (
            ("projection", lambda record: record["slots"]["projection"].__setitem__("status", "PASS_EXACT")),
            ("admission", lambda record: record["slots"]["admission"].__setitem__("contract_id", "other-contract")),
            ("unfinished-result", lambda record: record["slots"]["budget"].__setitem__("finished", False)),
            ("external-use", lambda record: record.__setitem__("external_use_qualification", "granted")),
            ("external-use", lambda record: record["slots"]["evidence"].__setitem__("external_use_qualification", "granted")),
            ("profile", lambda record: record.__setitem__("profile", "other-profile")),
        )
        for name, tamper in cases:
            with self.subTest(name=name):
                forged = json.loads(json.dumps(base_issue()))
                tamper(forged)
                self.assertTrue(verify_identities(forged)["ok"])
                checked = verify_envelope(forged)
                self.assertFalse(checked["ok"])
                self.assertIn(name, checked["mismatches"] + [checked["reason"]])

    def test_malformed_records_fail_without_raising(self):
        missing_query = base_issue()
        del missing_query["inputs"]["query"]
        identity = verify_identities(missing_query)
        envelope = verify_envelope(missing_query)
        self.assertEqual(identity["reason"], "malformed")
        self.assertFalse(identity["ok"])
        self.assertEqual(envelope["reason"], "malformed")
        self.assertFalse(envelope["ok"])
        absolute = base_issue(contract={"id": "E:/contracts/q2", "version": "v0", "normative_fields": ["status"]})
        decomposed = base_issue(contract={"id": "cafe\u0301", "version": "v0", "normative_fields": ["status"]})
        self.assertFalse(absolute["admitted"])
        self.assertEqual(absolute["reason"], "admission")
        self.assertFalse(decomposed["admitted"])
        self.assertEqual(decomposed["reason"], "admission")

    def test_auxiliary_closure_ids_projection_shape_and_treatment(self):
        issued = base_issue()
        self.assertTrue(verify_envelope(issued)["ok"])
        forged_generation = copy.deepcopy(issued)
        forged_generation["identities"]["generation_id"] = OTHER
        forged_validation = copy.deepcopy(issued)
        forged_validation["identities"]["validation_id"] = OTHER
        for forged, name in ((forged_generation, "generation_id"), (forged_validation, "validation_id")):
            with self.subTest(name=name):
                self.assertTrue(verify_identities(forged)["ok"])
                checked = verify_envelope(forged)
                self.assertFalse(checked["ok"])
                self.assertIn(name, checked["mismatches"])

        emptied = copy.deepcopy(issued)
        emptied["inputs"]["projection"] = None
        emptied["slots"]["projection"] = None
        emptied["identities"]["normative_result_id"] = None
        self.assertTrue(verify_identities(emptied)["ok"])
        self.assertIn("completed-result", verify_envelope(emptied)["mismatches"])

        widened = copy.deepcopy(issued)
        widened["inputs"]["projection"]["undeclared"] = 1
        widened["slots"]["projection"]["undeclared"] = 1
        widened["identities"]["normative_result_id"] = _digest("normative-result", {
            "semantic_input_id": widened["identities"]["semantic_input_id"],
            "result": widened["inputs"]["projection"],
        })
        self.assertTrue(verify_identities(widened)["ok"])
        self.assertIn("projection-fields", verify_envelope(widened)["mismatches"])

        reused = copy.deepcopy(issued)
        reused["treatment"] = {"action": "Reuse"}
        self.assertTrue(verify_identities(reused)["ok"])
        self.assertIn("treatment", verify_envelope(reused)["mismatches"])

    def test_typed_projection_budget_and_malformed_slots(self):
        issued = base_issue(execution={"finished": True, "max_seconds": 1.64})
        self.assertTrue(issued["admitted"])
        self.assertEqual(issued["slots"]["budget"]["max_seconds"], 1.64)
        self.assertTrue(verify_envelope(issued)["ok"])
        self.assertEqual(issued["identities"]["semantic_input_id"], base_issue()["identities"]["semantic_input_id"])

        for replacement in (True, 1.0):
            forged = copy.deepcopy(issued)
            forged["slots"]["projection"]["q_states"] = replacement
            checked = verify_envelope(forged)
            self.assertFalse(checked["ok"])
            self.assertIn("projection", checked["mismatches"])

        kept = base_issue(evidence_stage="unfinished", local_evidence_completion=False)
        self.assertEqual(kept["slots"]["evidence"]["stage"], "unfinished")
        self.assertTrue(kept["slots"]["budget"]["finished"])
        self.assertEqual(kept["slots"]["projection"]["status"], "FAIL_READ")
        self.assertIsNotNone(kept["identities"]["normative_result_id"])
        self.assertEqual(kept["external_use_qualification"], "not_granted")
        self.assertTrue(verify_envelope(kept)["ok"])

        for slot in ("evidence", "admission", "budget"):
            broken = copy.deepcopy(issued)
            broken["slots"][slot] = []
            checked = verify_envelope(broken)
            self.assertFalse(checked["ok"])
            self.assertEqual(checked["reason"], "malformed")

    def test_consumer_check_repeats_admission(self):
        from envelope import issue
        issued = base_issue()
        duplicated = copy.deepcopy(issued)
        fields = duplicated["inputs"]["contract"]["normative_fields"]
        fields = [*fields, fields[0]]
        duplicated["inputs"]["contract"]["normative_fields"] = fields
        duplicated["slots"]["admission"]["normative_fields"] = list(fields)
        duplicated["identities"]["semantic_input_id"] = _digest("semantic-input", {
            "contract": duplicated["inputs"]["contract"], "query": duplicated["inputs"]["query"],
        })
        duplicated["identities"]["normative_result_id"] = _digest("normative-result", {
            "semantic_input_id": duplicated["identities"]["semantic_input_id"],
            "result": duplicated["inputs"]["projection"],
        })
        checked = verify_envelope(json.loads(json.dumps(duplicated)))
        self.assertFalse(checked["ok"])
        self.assertEqual(checked["reason"], "admission")
        unfinished = copy.deepcopy(issued)
        unfinished["slots"]["evidence"]["stage"] = "unfinished"
        unfinished["slots"]["evidence"]["local_evidence_completion"] = True
        self.assertIn("evidence-completion", verify_envelope(unfinished)["mismatches"])
        refused = issue(
            contract=issued["inputs"]["contract"], query=issued["inputs"]["query"],
            generation=issued["inputs"]["generation"], validation=issued["inputs"]["validation"],
            record=issued["inputs"]["projection"], execution={"finished": True},
            evidence_stage=[],
        )
        self.assertFalse(refused["admitted"])
        self.assertEqual(refused["reason"], "admission")


if __name__ == "__main__":
    unittest.main()
