"""Three adapters declare separate contracts. They do not schedule reuse."""

import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from adapters import compression, ledger, two_ring
from envelope import verify_envelope


def controls():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "event_causal_consumers"))
    from q2_examples import controls as load
    return load()


def _ids(envelope, layer):
    return [node["id"] for node in envelope["inputs"][layer]]


class AdapterTests(unittest.TestCase):
    def test_q2_projection_excludes_other_contracts_and_resources(self):
        raw = controls()["forget_ports"]
        observed = compression.observe(raw)
        decision = observed["obligations"]["q2-decision"]
        self.assertEqual(observed["domain_result"]["status"], "FAIL_READ")
        self.assertEqual(decision["slots"]["projection"]["status"], "FAIL_READ")
        self.assertNotIn("xxxix_recovery", decision["slots"]["projection"])
        self.assertNotIn("certificate", decision["slots"]["projection"])
        self.assertNotIn("certificate.py", _ids(decision, "generation"))
        self.assertNotIn("replay.py", _ids(decision, "generation"))
        self.assertEqual(_ids(decision, "validation"), ["certificate.py"])
        self.assertEqual(decision["external_use_qualification"], "not_granted")
        self.assertIsNone(decision["treatment"])
        self.assertTrue(verify_envelope(decision)["ok"])
        self.assertNotIn("xxxix-recovery", observed["obligations"])

        altered = copy.deepcopy(raw)
        altered["resources"] = {"max_states": 100000}
        other = compression.observe(altered)
        self.assertEqual(
            decision["identities"]["semantic_input_id"],
            other["obligations"]["q2-decision"]["identities"]["semantic_input_id"],
        )
        self.assertNotEqual(decision["slots"]["budget"], other["obligations"]["q2-decision"]["slots"]["budget"])

        rejection = compression.observe_rejection(raw, observed["domain_result"])
        self.assertEqual(rejection["slots"]["projection"]["status"], "VALID_REJECTION_WITNESS")
        self.assertIn("certificate.py", _ids(rejection, "generation"))
        self.assertNotEqual(decision["identities"]["execution_closure_id"], rejection["identities"]["execution_closure_id"])
        self.assertTrue(verify_envelope(rejection)["ok"])
        tampered = copy.deepcopy(observed["domain_result"])
        tampered["witness"]["left"]["word"] += "p"
        rejected = compression.observe_rejection(raw, tampered)
        self.assertEqual(rejected["slots"]["projection"]["status"], "INVALID_REJECTION_WITNESS")
        self.assertNotEqual(rejection["identities"]["semantic_input_id"], rejected["identities"]["semantic_input_id"])
        self.assertEqual(rejection["identities"]["execution_closure_id"], rejected["identities"]["execution_closure_id"])

        def seal_fails(result, env=None):
            raise OSError("seal")

        compression._modules()
        with patch("q2.engine.evidence_for", side_effect=seal_fails):
            isolated = compression.observe(raw)
        kept = isolated["obligations"]["q2-decision"]
        self.assertEqual(isolated["domain_result"]["status"], "FAIL_READ")
        self.assertEqual(kept["slots"]["projection"]["status"], "FAIL_READ")
        self.assertTrue(kept["slots"]["budget"]["finished"])
        self.assertEqual(kept["slots"]["evidence"]["stage"], "unfinished")
        self.assertFalse(kept["slots"]["evidence"]["local_evidence_completion"])
        self.assertEqual(kept["external_use_qualification"], "not_granted")
        self.assertEqual(kept["identities"]["normative_result_id"], decision["identities"]["normative_result_id"])
        self.assertTrue(verify_envelope(kept)["ok"])

    def test_rejection_identity_preserves_the_full_replay_request_binding(self):
        raw = controls()["forget_ports"]
        decision = compression.observe(raw)["domain_result"]
        prior = compression.observe_rejection(raw, decision)
        self.assertEqual(prior["inputs"]["query"]["request_sha256"], decision["request_sha256"])
        for resources in ({"max_states": 100000}, {"max_seconds": 60.5}):
            with self.subTest(resources=resources):
                changed = copy.deepcopy(raw)
                changed["resources"] = resources
                before = copy.deepcopy(changed)
                stale = compression.observe_rejection(changed, decision)
                rebound = compression.observe(changed)["domain_result"]
                fresh = compression.observe_rejection(changed, rebound)
                self.assertEqual(stale["slots"]["projection"]["status"], "INVALID_REJECTION_WITNESS")
                self.assertEqual(fresh["slots"]["projection"]["status"], "VALID_REJECTION_WITNESS")
                self.assertEqual(fresh["inputs"]["query"]["request_sha256"], rebound["request_sha256"])
                self.assertEqual(changed, before)
                for other in (stale, fresh):
                    self.assertTrue(verify_envelope(other)["ok"])
                    self.assertEqual(prior["inputs"]["query"]["request"], other["inputs"]["query"]["request"])
                    self.assertNotEqual(prior["identities"]["semantic_input_id"],
                                        other["identities"]["semantic_input_id"])
                    self.assertEqual(prior["identities"]["execution_closure_id"],
                                     other["identities"]["execution_closure_id"])

    def test_pass_splits_q2_and_xxxix(self):
        observed = compression.observe(controls()["gamma_n2"])
        self.assertEqual(observed["domain_result"]["status"], "PASS_EXACT")
        q2 = observed["obligations"]["q2-decision"]
        recovery = observed["obligations"]["xxxix-recovery"]
        self.assertEqual(q2["slots"]["projection"]["status"], "PASS_EXACT")
        self.assertEqual(recovery["slots"]["projection"]["xxxix_recovery"]["status"], "RECOVERED")
        self.assertNotEqual(q2["identities"]["normative_result_id"], recovery["identities"]["normative_result_id"])
        self.assertNotEqual(q2["identities"]["execution_closure_id"], recovery["identities"]["execution_closure_id"])
        self.assertIn("xxxix.py", _ids(recovery, "generation"))
        self.assertNotIn("xxxix.py", _ids(q2, "generation"))
        self.assertTrue(q2["slots"]["evidence"]["local_evidence_completion"])
        self.assertEqual(q2["external_use_qualification"], "not_granted")
        self.assertTrue(verify_envelope(q2)["ok"])
        self.assertTrue(verify_envelope(recovery)["ok"])

    def test_ledger_kinds_keep_their_closures_and_statuses(self):
        chain = ledger.observe({"kind": "selected-chain", "n": 3, "source": [0, 1], "word": "p"})
        other_limit = ledger.observe(
            {"kind": "selected-chain", "n": 3, "source": [0, 1], "word": "p"}, state_limit=50,
        )
        self.assertEqual(chain["domain_result"]["result"]["status"], "UNREGISTERED")
        self.assertEqual(chain["obligation"]["slots"]["projection"]["result"]["status"], "UNREGISTERED")
        self.assertNotIn("source_identities", chain["obligation"]["slots"]["projection"]["result"])
        self.assertEqual(
            chain["obligation"]["identities"]["semantic_input_id"],
            other_limit["obligation"]["identities"]["semantic_input_id"],
        )
        self.assertNotEqual(chain["obligation"]["slots"]["budget"]["state_limit"], 50)
        self.assertEqual(other_limit["obligation"]["slots"]["budget"]["state_limit"], 50)
        self.assertIn("chain.py", _ids(chain["obligation"], "generation"))
        self.assertNotIn("fibre.py", _ids(chain["obligation"], "generation"))
        self.assertEqual(_ids(chain["obligation"], "validation"), ["ledger.py"])
        self.assertTrue(verify_envelope(chain["obligation"])["ok"])

        missing = ledger.observe({"kind": "not-a-query", "n": 3})
        self.assertEqual(missing["domain_result"]["status"], "INVALID_INPUT")
        self.assertIsNone(missing["obligation"])

    def test_two_ring_not_priced_is_a_finished_unauthorised_result(self):
        priced = two_ring.observe({"kind": "partition", "n": 3, "partition": [[0], [1], [2]]})
        unpriced = two_ring.observe({"kind": "partition", "n": 3, "partition": [[0, 1], [2]]})
        self.assertEqual(priced["domain_result"]["result"]["cost"]["exact"], 0)
        self.assertEqual(unpriced["domain_result"]["result"]["cost"]["status"], "NOT_PRICED")
        self.assertEqual(unpriced["obligation"]["slots"]["projection"]["result"]["cost"]["status"], "NOT_PRICED")
        self.assertIsNotNone(unpriced["obligation"]["identities"]["normative_result_id"])
        self.assertNotEqual(
            priced["obligation"]["identities"]["normative_result_id"],
            unpriced["obligation"]["identities"]["normative_result_id"],
        )
        self.assertNotEqual(
            priced["obligation"]["identities"]["semantic_input_id"],
            ledger.observe({"kind": "selected-chain", "n": 3, "source": [0, 1], "word": "p"})[
                "obligation"]["identities"]["semantic_input_id"],
        )
        self.assertEqual(unpriced["obligation"]["external_use_qualification"], "not_granted")
        self.assertIsNone(unpriced["obligation"]["treatment"])
        self.assertIn("evidence.py", _ids(unpriced["obligation"], "generation"))
        self.assertEqual(_ids(unpriced["obligation"], "validation"), ["evidence.py"])
        self.assertTrue(verify_envelope(priced["obligation"])["ok"])
        self.assertTrue(verify_envelope(unpriced["obligation"])["ok"])
        refused = two_ring.observe({"kind": "not-a-target", "n": 3})
        self.assertEqual(refused["domain_result"]["status"], "INVALID_INPUT")
        self.assertIsNone(refused["obligation"])


if __name__ == "__main__":
    unittest.main()
