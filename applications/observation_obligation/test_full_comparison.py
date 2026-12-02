"""Step 05: finite incremental/fresh comparisons, outside the query path.

Prior-closure variants are explicit fixture declarations, not historical
source executions. Counters are observations of this local test harness,
not portable execution receipts or evidence of end-to-end speedup.
"""

import copy
import hashlib
import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from adapters import compression, ledger, two_ring
from envelope import _typed_equal, issue, verify_envelope
from treatment import apply, decide, verify_treatment


def fixtures():
    directory = str(Path(__file__).resolve().parents[1] / "event_causal_consumers")
    if directory not in sys.path:
        sys.path.insert(0, directory)
    from q2_examples import controls

    controls = controls()
    return (
        ("q2-pass", "compression", controls["gamma_n2"], "PASS_EXACT"),
        ("q2-read", "compression", controls["forget_ports"], "FAIL_READ"),
        ("q2-guard", "compression", controls["forget_partition"], "FAIL_GUARD"),
        ("q2-successor", "compression", controls["parity_only"], "FAIL_SUCCESSOR"),
        ("selected-chain", "ledger", {
            "kind": "selected-chain", "n": 4, "source": [0, 1], "word": "dppdpdpd",
        }, "REGISTERED"),
        ("placement-fibre", "ledger", {
            "kind": "placement-fibre", "n": 3, "source": [0, 1],
            "origin": ["d", [0, [0]], [1, [1]], 0], "chain": [],
            "placement": [[0, [0, 1]], [2, [2]]],
        }, "MEMBER"),
        ("endpoint-log-fibre", "ledger", {
            "kind": "endpoint-log-fibre", "n": 3, "placement": [[0, [0, 1, 2]]],
        }, "ENUMERATED"),
        ("partition", "two-ring", {
            "kind": "partition", "n": 3, "partition": [[0], [1], [2]],
        }, "PRICED"),
        ("literal-placement", "two-ring", {
            "kind": "literal-placement", "n": 3,
            "placement": [[[], [0], [2]], [[1], [], []]],
        }, "PRICED"),
        ("complete-log", "two-ring", {
            "kind": "complete-log", "n": 3, "phase": 0,
            "log": [["transfer", [1]], ["transfer", [0]], ["transfer", [2]],
                    ["fusion", 1, [1], [0]], ["fusion", 1, [0, 1], [2]]],
            "placement": [[[], [], []], [[0, 1, 2], [], []]],
        }, "LOWER_BOUND"),
        ("unpriced-partition", "two-ring", {
            "kind": "partition", "n": 3, "partition": [[0, 1], [2]],
        }, "NOT_PRICED"),
    )


def run_domain(fixture):
    """Re-enter the domain, not a saved projection or a treatment record."""
    _name, case, query, _expected = fixture
    query = copy.deepcopy(query)
    if case == "compression":
        return compression.observe(query)["obligations"]["q2-decision"]
    if case == "ledger":
        return ledger.observe(query)["obligation"]
    return two_ring.observe(query)["obligation"]


def current(envelope):
    return {key: copy.deepcopy(envelope["inputs"][key])
            for key in ("contract", "query", "generation", "validation")}


def prior_fixture(envelope, layers=(), record=None):
    declared = current(envelope)
    for layer in layers:
        declared[layer].append({
            "id": f"step05-declared-prior-control.{layer}",
            "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "role": f"{layer}-fixture-control",
        })
    return issue(
        **declared,
        record=copy.deepcopy(envelope["inputs"]["projection"] if record is None else record),
        execution={"finished": True}, evidence_stage="completed",
        local_evidence_completion=envelope["slots"]["evidence"]["local_evidence_completion"],
    )


def revalidate_compression(query, prior, declared):
    """Run the existing evidence builder without re-running the Q2 decider."""
    certificate = importlib.import_module("q2.certificate")
    request = importlib.import_module("q2.request").prepare(copy.deepcopy(query))
    record = copy.deepcopy(prior["inputs"]["projection"])
    evidence = certificate.evidence_for({**record, "request_sha256": request.sha256}, request.env)
    return issue(
        **declared, record=record, execution={"finished": True},
        evidence_stage=evidence["stage"], local_evidence_completion=evidence["current_use"],
    )


def counted(calls, name, function):
    def invoke():
        calls[name] += 1
        return function()
    return invoke


def comparison(recorded, fresh):
    """A finite comparison, not a new acceptance rule for ordinary queries."""
    if not verify_treatment(recorded)["ok"] or not verify_envelope(fresh)["ok"]:
        return False
    completion = recorded.get("completion") or {}
    selected = {
        "checked": recorded.get("prior"),
        "validated": recorded.get("validation_evidence"),
        "generated": recorded.get("produced"),
    }.get(completion.get("status"))
    if selected is None or fresh["slots"]["budget"]["finished"] is not True:
        return None
    if any(envelope["slots"]["evidence"]["stage"] != "completed" for envelope in (selected, fresh)):
        return None
    for name in ("semantic_input_id", "generation_id", "validation_id"):
        if fresh["identities"][name] != recorded["current"][name]:
            return False
    return (selected["identities"]["normative_result_id"] == fresh["identities"]["normative_result_id"]
            and _typed_equal(selected["slots"]["projection"], fresh["slots"]["projection"]))


class FullComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = fixtures()

    def check_status(self, fixture, envelope):
        self.assertTrue(verify_envelope(envelope)["ok"])
        projection = envelope["slots"]["projection"]
        if fixture[1] == "compression":
            status = projection["status"]
        elif fixture[1] == "ledger":
            status = projection["result"]["status"]
        else:
            status = projection["result"]["cost"]["status"]
        self.assertEqual(status, fixture[3])

    def test_reuse_matches_fresh_for_all_declared_fixtures(self):
        for fixture in self.fixtures:
            with self.subTest(fixture=fixture[0]):
                prior = run_domain(fixture)
                self.check_status(fixture, prior)
                calls = {"incremental_generation": 0, "incremental_validation": 0, "fresh_generation": 0}
                recorded = apply(
                    decide(prior, current(prior)),
                    generate=counted(calls, "incremental_generation", lambda: run_domain(fixture)),
                    validate=counted(calls, "incremental_validation", lambda: run_domain(fixture)),
                )
                self.assertEqual(calls, {"incremental_generation": 0, "incremental_validation": 0, "fresh_generation": 0})
                fresh = counted(calls, "fresh_generation", lambda: run_domain(fixture))()
                self.assertIs(comparison(recorded, fresh), True)
                self.assertEqual(calls["fresh_generation"], 1)
                self.assertEqual(recorded["external_use_qualification"], "not_granted")

    def test_declared_generation_delta_redoes_and_matches_fresh(self):
        for fixture in self.fixtures:
            with self.subTest(fixture=fixture[0]):
                baseline = run_domain(fixture)
                layers = ("generation",) if fixture[1] == "compression" else ("generation", "validation")
                prior = prior_fixture(baseline, layers)
                calls = {"incremental_generation": 0, "fresh_generation": 0}
                recorded = apply(
                    decide(prior, current(baseline)),
                    generate=counted(calls, "incremental_generation", lambda: run_domain(fixture)),
                )
                self.assertEqual(recorded["action"], "Redo")
                self.assertEqual(calls, {"incremental_generation": 1, "fresh_generation": 0})
                fresh = counted(calls, "fresh_generation", lambda: run_domain(fixture))()
                self.assertIs(comparison(recorded, fresh), True)
                self.assertTrue(recorded["result_id_unchanged"])
                self.assertEqual(calls, {"incremental_generation": 1, "fresh_generation": 1})

    def test_declared_validation_delta_reaudits_without_q2_generation(self):
        for fixture in self.fixtures:
            if fixture[1] != "compression":
                continue
            with self.subTest(fixture=fixture[0]):
                baseline = run_domain(fixture)
                prior = prior_fixture(baseline, ("validation",))
                declared = current(baseline)
                calls = {"incremental_validation": 0, "fresh_generation": 0}
                with patch("q2.engine.decide", side_effect=AssertionError("Q2 generation ran during revalidation")):
                    recorded = apply(
                        decide(prior, declared),
                        validate=counted(calls, "incremental_validation", lambda: revalidate_compression(
                            fixture[2], prior, declared,
                        )),
                    )
                self.assertEqual(recorded["action"], "Revalidate")
                self.assertEqual(recorded["completion"]["status"], "validated")
                self.assertEqual(calls, {"incremental_validation": 1, "fresh_generation": 0})
                fresh = counted(calls, "fresh_generation", lambda: run_domain(fixture))()
                self.assertIs(comparison(recorded, fresh), True)
                self.assertEqual(calls["fresh_generation"], 1)

    def test_self_consistent_wrong_history_is_caught_by_fresh_generation(self):
        fixture = self.fixtures[0]
        baseline = run_domain(fixture)
        wrong = copy.deepcopy(baseline["inputs"]["projection"])
        wrong["q_states"] += 1
        forged = prior_fixture(baseline, record=wrong)
        self.assertTrue(verify_envelope(forged)["ok"])
        recorded = apply(decide(forged, current(baseline)))
        self.assertTrue(verify_treatment(recorded)["ok"])
        self.assertIs(comparison(recorded, run_domain(fixture)), False)
        self.assertIs(comparison(recorded, None), False)

    def test_foreign_fresh_contract_is_not_an_equivalence_check(self):
        first, other = self.fixtures[0], self.fixtures[-1]
        prior = run_domain(first)
        recorded = apply(decide(prior, current(prior)))
        self.assertIs(comparison(recorded, run_domain(other)), False)

    def test_evidence_exceptions_keep_history_without_a_completed_comparison(self):
        fixture = self.fixtures[1]
        baseline = run_domain(fixture)
        prior = prior_fixture(baseline, ("validation",))
        declared = current(baseline)
        from q2.common import InputError, ResourceLimit

        for error in (OSError, InputError, ResourceLimit):
            with self.subTest(error=error.__name__):
                with patch("q2.certificate.audit_lengths", side_effect=error("evidence stopped")):
                    recorded = apply(decide(prior, declared), validate=lambda: revalidate_compression(
                        fixture[2], prior, declared,
                    ))
                    fresh = run_domain(fixture)
                self.assertTrue(verify_treatment(recorded)["ok"])
                self.assertEqual(recorded["completion"]["status"], "unresolved")
                self.assertEqual(recorded["completion"]["failure_stage"], "validation")
                self.assertEqual(recorded["retained_result_id"], fresh["identities"]["normative_result_id"])
                self.assertTrue(_typed_equal(prior["slots"]["projection"], fresh["slots"]["projection"]))
                self.assertEqual(fresh["slots"]["evidence"]["stage"], "unfinished")
                self.assertEqual(fresh["external_use_qualification"], "not_granted")
                self.assertIs(comparison(recorded, fresh), None)

    def test_finished_length_defect_does_not_rewrite_the_fresh_decision(self):
        fixture = self.fixtures[1]
        baseline = run_domain(fixture)
        prior = prior_fixture(baseline, ("validation",))
        declared = current(baseline)
        with patch("q2.certificate.complete_log_code_bound", return_value=1) as audit:
            recorded = apply(decide(prior, declared), validate=lambda: revalidate_compression(
                fixture[2], prior, declared,
            ))
            fresh = run_domain(fixture)
        self.assertEqual(audit.call_count, 2)
        self.assertEqual(recorded["completion"]["status"], "validated")
        self.assertIs(comparison(recorded, fresh), True)
        self.assertEqual(fresh["identities"]["normative_result_id"], baseline["identities"]["normative_result_id"])
        self.assertEqual(recorded["external_use_qualification"], "not_granted")

    def test_generation_limit_is_not_equality_of_two_missing_results(self):
        fixture = self.fixtures[0]
        baseline = run_domain(fixture)
        prior = prior_fixture(baseline, ("generation",))
        limited = copy.deepcopy(fixture[2])
        limited["resources"] = {"max_states": 1}
        stopped_fixture = (fixture[0], fixture[1], limited, fixture[3])
        recorded = apply(decide(prior, current(baseline)), generate=lambda: run_domain(stopped_fixture))
        fresh = run_domain(stopped_fixture)
        self.assertTrue(verify_treatment(recorded)["ok"])
        self.assertEqual(recorded["completion"]["status"], "unresolved")
        self.assertIsNone(recorded["produced_result_id"])
        self.assertFalse(fresh["slots"]["budget"]["finished"])
        self.assertIsNone(fresh["identities"]["normative_result_id"])
        self.assertIs(comparison(recorded, fresh), None)

    def test_new_obligation_does_not_run_either_path_implicitly(self):
        fixture = self.fixtures[4]
        prior = run_domain(fixture)
        changed = current(prior)
        changed["query"]["word"] = "p"
        calls = {"incremental_generation": 0, "fresh_generation": 0}
        recorded = apply(
            decide(prior, changed),
            generate=counted(calls, "incremental_generation", lambda: run_domain(fixture)),
        )
        self.assertEqual(recorded["action"], "NewObligation")
        self.assertEqual(calls, {"incremental_generation": 0, "fresh_generation": 0})
        changed_fixture = (fixture[0], fixture[1], changed["query"], "UNREGISTERED")
        fresh = counted(calls, "fresh_generation", lambda: run_domain(changed_fixture))()
        self.check_status(changed_fixture, fresh)
        self.assertIs(comparison(recorded, fresh), None)


if __name__ == "__main__":
    unittest.main()
