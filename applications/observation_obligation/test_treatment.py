"""The treatment plan is recomputed. A stored action word is not accepted."""

import copy
import unittest

from adapters import compression, ledger
from envelope import issue, verify_envelope
from treatment import apply, decide, verify_treatment


def controls():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "event_causal_consumers"))
    from q2_examples import controls as load
    return load()


def _current(envelope, generation=None, validation=None, query=None):
    inputs = envelope["inputs"]
    return {
        "contract": copy.deepcopy(inputs["contract"]),
        "query": copy.deepcopy(inputs["query"] if query is None else query),
        "generation": copy.deepcopy(inputs["generation"] if generation is None else generation),
        "validation": copy.deepcopy(inputs["validation"] if validation is None else validation),
    }


def _replace(nodes, name, digest):
    changed = copy.deepcopy(nodes)
    for node in changed:
        if node["id"] == name:
            node["sha256"] = digest
    return changed


class TreatmentTests(unittest.TestCase):
    def test_reuse_checks_the_record_without_running_the_domain(self):
        envelope = compression.observe(controls()["forget_ports"])["obligations"]["q2-decision"]
        plan = decide(envelope, _current(envelope))
        self.assertEqual(plan["action"], "Reuse")
        self.assertIsNone(plan["completion"])
        self.assertEqual(plan["retained_result_id"], envelope["identities"]["normative_result_id"])
        self.assertFalse(plan["work"]["domain_generation_ran"])
        self.assertFalse(plan["dependency_discovery"])

        def forbidden():
            raise AssertionError("domain work ran during reuse")

        recorded = apply(plan, generate=forbidden, validate=forbidden)
        self.assertEqual(recorded["completion"]["status"], "checked")
        self.assertFalse(recorded["work"]["domain_generation_ran"])
        self.assertFalse(recorded["work"]["domain_validation_ran"])
        self.assertEqual(recorded["external_use_qualification"], "not_granted")
        self.assertIsNone(envelope["treatment"])
        self.assertTrue(verify_treatment(recorded)["ok"])
        self.assertFalse(verify_envelope(recorded)["ok"])

    def test_rejection_resource_binding_change_is_a_new_obligation(self):
        raw = controls()["forget_ports"]
        decision = compression.observe(raw)["domain_result"]
        prior = compression.observe_rejection(raw, decision)
        self.assertEqual(decide(prior, _current(prior))["action"], "Reuse")
        changed = copy.deepcopy(raw)
        changed["resources"] = {"max_states": 100000}
        fresh = compression.observe_rejection(changed, decision)
        self.assertEqual(fresh["slots"]["projection"]["status"], "INVALID_REJECTION_WITNESS")
        plan = decide(prior, _current(fresh))
        self.assertEqual(plan["action"], "NewObligation")
        self.assertIsNone(plan["retained_result_id"])
        self.assertTrue(verify_treatment(plan)["ok"])
        forged = copy.deepcopy(plan)
        forged["action"] = "Reuse"
        forged["retained_result_id"] = prior["identities"]["normative_result_id"]
        self.assertFalse(verify_treatment(forged)["ok"])

    def test_validation_change_is_revalidate_and_keeps_the_result_identity(self):
        envelope = compression.observe(controls()["forget_ports"])["obligations"]["q2-decision"]
        current = _current(envelope, validation=_replace(envelope["inputs"]["validation"], "certificate.py", "c" * 64))
        plan = decide(envelope, current)
        self.assertEqual(plan["action"], "Revalidate")
        self.assertEqual(plan["retained_result_id"], envelope["identities"]["normative_result_id"])
        self.assertIsNone(plan["produced_result_id"])
        calls = {"generate": 0, "validate": 0}

        def generate():
            calls["generate"] += 1

        def validate():
            calls["validate"] += 1
            return _verified_revalidation(envelope)

        recorded = apply(plan, generate=generate, validate=validate)
        self.assertEqual(calls, {"generate": 0, "validate": 1})
        self.assertEqual(recorded["completion"]["status"], "validated")
        self.assertFalse(recorded["work"]["domain_generation_ran"])
        self.assertTrue(recorded["work"]["domain_validation_ran"])
        self.assertEqual(recorded["retained_result_id"], envelope["identities"]["normative_result_id"])
        self.assertEqual(recorded["external_use_qualification"], "not_granted")
        self.assertTrue(verify_treatment(recorded)["ok"])
        unfinished = apply(plan, validate=lambda: {"completed": False})
        self.assertEqual(unfinished["action"], "Revalidate")
        self.assertEqual(unfinished["completion"]["status"], "unresolved")
        self.assertEqual(unfinished["retained_result_id"], envelope["identities"]["normative_result_id"])

    def test_generation_change_does_not_publish_a_result_before_redo(self):
        envelope = compression.observe(controls()["forget_ports"])["obligations"]["q2-decision"]
        changed = _replace(envelope["inputs"]["generation"], "engine.py", "d" * 64)
        plan = decide(envelope, _current(envelope, generation=changed))
        self.assertEqual(plan["action"], "Redo")
        self.assertIsNone(plan["retained_result_id"])
        self.assertIsNone(plan["produced_result_id"])
        waiting = apply(plan)
        self.assertEqual(waiting["completion"]["status"], "not-run")
        self.assertIsNone(waiting["produced_result_id"])
        self.assertFalse(waiting["work"]["domain_generation_ran"])

        from envelope import _digest

        def generate_verified():
            produced = copy.deepcopy(envelope)
            produced["inputs"]["generation"] = copy.deepcopy(changed)
            produced["identities"]["generation_id"] = _digest(
                "generation-closure", {"generation": produced["inputs"]["generation"]})
            produced["identities"]["execution_closure_id"] = _digest("execution-closure", {
                "generation": produced["inputs"]["generation"],
                "validation": produced["inputs"]["validation"],
            })
            return produced

        recorded = apply(plan, generate=generate_verified)
        self.assertEqual(recorded["completion"]["status"], "generated")
        self.assertTrue(recorded["work"]["domain_generation_ran"])
        self.assertTrue(recorded["result_id_unchanged"])
        self.assertNotEqual(recorded["current"]["generation_id"], envelope["identities"]["generation_id"])
        self.assertTrue(verify_treatment(recorded)["ok"])

    def test_new_semantic_input_does_not_reuse_the_prior_result(self):
        envelope = compression.observe(controls()["forget_ports"])["obligations"]["q2-decision"]
        query = copy.deepcopy(envelope["inputs"]["query"])
        query["selected"] = [1, 0]
        plan = decide(envelope, _current(envelope, query=query))
        self.assertEqual(plan["action"], "NewObligation")
        self.assertIsNone(plan["retained_result_id"])
        self.assertNotEqual(plan["current"]["semantic_input_id"], envelope["identities"]["semantic_input_id"])
        forged = copy.deepcopy(plan)
        forged["action"] = "Reuse"
        forged["retained_result_id"] = envelope["identities"]["normative_result_id"]
        checked = verify_treatment(forged)
        self.assertFalse(checked["ok"])
        self.assertIn("action", checked["mismatches"])

    def test_unverified_prior_or_budget_stop_is_unresolved(self):
        envelope = compression.observe(controls()["forget_ports"])["obligations"]["q2-decision"]
        broken = copy.deepcopy(envelope)
        broken["slots"]["projection"]["status"] = "PASS_EXACT"
        self.assertEqual(decide(broken, _current(envelope))["action"], "UNRESOLVED")
        self.assertEqual(decide(envelope, _current(envelope), budget_exhausted=True)["action"], "UNRESOLVED")
        self.assertTrue(verify_treatment(decide(envelope, _current(envelope), budget_exhausted=True))["ok"])

    def test_ledger_file_change_is_redo_because_it_is_also_generation(self):
        envelope = ledger.observe({"kind": "selected-chain", "n": 3, "source": [0, 1], "word": "p"})["obligation"]
        self.assertEqual(decide(envelope, _current(envelope))["action"], "Reuse")
        changed_both = _replace(envelope["inputs"]["generation"], "ledger.py", "a" * 64)
        changed_validation = _replace(envelope["inputs"]["validation"], "ledger.py", "a" * 64)
        plan = decide(envelope, _current(envelope, generation=changed_both, validation=changed_validation))
        self.assertEqual(plan["action"], "Redo")
        self.assertEqual(envelope["slots"]["projection"]["result"]["status"], "UNREGISTERED")

    def test_illegal_current_declaration_is_not_a_reusable_plan(self):
        envelope = compression.observe(controls()["forget_ports"])["obligations"]["q2-decision"]
        current = _current(envelope)
        duplicate_node = copy.deepcopy(current)
        duplicate_node["generation"] = [*duplicate_node["generation"], duplicate_node["generation"][0]]
        missing_digest = copy.deepcopy(current)
        del missing_digest["generation"][0]["sha256"]
        duplicate_fields = copy.deepcopy(current)
        duplicate_fields["contract"]["normative_fields"] = [*duplicate_fields["contract"]["normative_fields"], "status"]
        for declared in (duplicate_node, missing_digest, duplicate_fields, {**current, "query": True}):
            plan = decide(envelope, declared)
            self.assertEqual(plan["action"], "UNRESOLVED")
            self.assertEqual(plan["reason"], "current-declaration")
            forged = copy.deepcopy(plan)
            forged["action"] = "Redo"
            self.assertFalse(verify_treatment(forged)["ok"])

    def test_unfinished_evidence_is_not_reuse(self):
        envelope = compression.observe(controls()["forget_ports"])["obligations"]["q2-decision"]
        envelope["slots"]["evidence"]["stage"] = "unfinished"
        envelope["slots"]["evidence"]["local_evidence_completion"] = False
        self.assertTrue(verify_envelope(envelope)["ok"])
        plan = decide(envelope, _current(envelope))
        self.assertEqual(plan["action"], "UNRESOLVED")
        self.assertEqual(plan["reason"], "prior-evidence-unfinished")
        self.assertEqual(plan["retained_result_id"], envelope["identities"]["normative_result_id"])
        self.assertTrue(verify_treatment(plan)["ok"])

    def test_completion_status_is_not_evidence(self):
        envelope = compression.observe(controls()["forget_ports"])["obligations"]["q2-decision"]
        current = _current(envelope, validation=_replace(envelope["inputs"]["validation"], "certificate.py", "c" * 64))
        recorded = apply(decide(envelope, current), validate=lambda: _verified_revalidation(envelope))
        forged = copy.deepcopy(recorded)
        forged["completion"] = {"status": "validated", "domain_generation_ran": False, "domain_validation_ran": False}
        forged["work"]["domain_validation_ran"] = False
        self.assertFalse(verify_treatment(forged)["ok"])
        reused = apply(decide(envelope, _current(envelope)))
        reused["produced_result_id"] = "f" * 64
        self.assertIn("produced-result", verify_treatment(reused)["mismatches"])
        redone = apply(decide(envelope, _current(envelope, generation=_replace(
            envelope["inputs"]["generation"], "engine.py", "d" * 64,
        ))), generate=lambda: _verified_redo(envelope))
        redone["produced_result_id"] = "e" * 64
        self.assertIn("produced-result", verify_treatment(redone)["mismatches"])

        def fail(kind):
            raise kind("stopped")

        for error in (OSError, TimeoutError):
            stopped = apply(decide(envelope, current), validate=lambda error=error: fail(error))
            self.assertEqual(stopped["completion"]["status"], "unresolved")
            self.assertEqual(stopped["completion"]["failure"], error.__name__)
            self.assertEqual(stopped["completion"]["failure_stage"], "validation")
            self.assertNotEqual(stopped["completion"]["status"], "validated")


class CompletionIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior = compression.observe(controls()["forget_ports"])["obligations"]["q2-decision"]

    def plan(self, action):
        current = _current(self.prior)
        if action == "Redo":
            current["generation"] = _replace(current["generation"], "engine.py", "d" * 64)
        elif action == "Revalidate":
            current["validation"] = _replace(current["validation"], "certificate.py", "c" * 64)
        elif action == "NewObligation":
            current["query"]["selected"] = [1, 0]
        elif action == "UNRESOLVED":
            return decide(self.prior, current, budget_exhausted=True)
        return decide(self.prior, current)

    def test_completion_status_must_match_the_recomputed_action(self):
        allowed = {
            "Reuse": {"checked"},
            "Revalidate": {"not-run", "validated", "unresolved"},
            "Redo": {"not-run", "generated", "unresolved"},
            "NewObligation": {"not-run"},
            "UNRESOLVED": {"not-run"},
        }
        for action, statuses in allowed.items():
            for status in ("checked", "validated", "generated", "not-run", "unresolved", "unknown", None):
                if status in statuses:
                    continue
                with self.subTest(action=action, status=status):
                    forged = apply(self.plan(action))
                    forged["completion"]["status"] = status
                    self.assertFalse(verify_treatment(forged)["ok"])
        for action in allowed:
            with self.subTest(honest_action=action):
                self.assertTrue(verify_treatment(self.plan(action))["ok"])
                self.assertTrue(verify_treatment(apply(self.plan(action)))["ok"])

    def test_work_flags_and_check_count_are_strict(self):
        recorded = apply(self.plan("Reuse"))
        for field in ("domain_generation_ran", "domain_validation_ran"):
            for value in (None, 0, 1, 0.0, "false"):
                with self.subTest(field=field, value=value):
                    forged = copy.deepcopy(recorded)
                    forged["work"][field] = value
                    forged["completion"][field] = value
                    self.assertFalse(verify_treatment(forged)["ok"])
            missing = copy.deepcopy(recorded)
            del missing["work"][field]
            del missing["completion"][field]
            self.assertFalse(verify_treatment(missing)["ok"])
        for value in (None, False, True, 1.0, -1, 0, 2):
            with self.subTest(envelope_checks=value):
                forged = copy.deepcopy(recorded)
                forged["work"]["envelope_checks"] = value
                self.assertFalse(verify_treatment(forged)["ok"])

    def test_generated_record_requires_generation_and_consistent_validation_work(self):
        recorded = apply(self.plan("Redo"), generate=lambda: _verified_redo(self.prior))
        for field, value in (("domain_generation_ran", False), ("domain_validation_ran", False)):
            forged = copy.deepcopy(recorded)
            forged["work"][field] = value
            forged["completion"][field] = value
            self.assertFalse(verify_treatment(forged)["ok"])

    def test_redo_evidence_must_bind_current_question_and_both_closures(self):
        plan = self.plan("Redo")
        recorded = apply(plan, generate=lambda: _verified_redo(self.prior))
        variants = (
            _reissued(_verified_redo(self.prior), query={"different": "question"}),
            copy.deepcopy(self.prior),
            _reissued(_verified_redo(self.prior), validation=self.prior["inputs"]["validation"] + [
                {"id": "other-validator", "sha256": "e" * 64},
            ]),
            _reissued(_verified_redo(self.prior), finished=False, evidence_stage="unfinished"),
        )
        for produced in variants:
            with self.subTest(ids=produced["identities"]):
                self.assertTrue(verify_envelope(produced)["ok"])
                forged = copy.deepcopy(recorded)
                forged["produced"] = produced
                forged["produced_result_id"] = produced["identities"]["normative_result_id"]
                forged["result_id_unchanged"] = (
                    forged["produced_result_id"] == self.prior["identities"]["normative_result_id"]
                )
                forged["work"]["domain_validation_ran"] = produced["slots"]["evidence"]["stage"] == "completed"
                forged["completion"]["domain_validation_ran"] = forged["work"]["domain_validation_ran"]
                self.assertFalse(verify_treatment(forged)["ok"])
                rejected = apply(plan, generate=lambda produced=produced: produced)
                self.assertEqual(rejected["completion"]["status"], "unresolved")
                self.assertIsNone(rejected["produced_result_id"])
                self.assertTrue(verify_treatment(rejected)["ok"])

    def test_generated_history_survives_unfinished_evidence_and_may_change_result(self):
        original = _verified_redo(self.prior)
        unfinished = _reissued(original, evidence_stage="unfinished")
        recorded = apply(self.plan("Redo"), generate=lambda: unfinished)
        self.assertEqual(recorded["completion"]["status"], "generated")
        self.assertIsNotNone(recorded["produced_result_id"])
        self.assertFalse(recorded["work"]["domain_validation_ran"])
        self.assertEqual(recorded["external_use_qualification"], "not_granted")
        self.assertTrue(verify_treatment(recorded)["ok"])
        changed_record = copy.deepcopy(original["inputs"]["projection"])
        changed_record["q_states"] += 1
        changed = _reissued(original, record=changed_record)
        redone = apply(self.plan("Redo"), generate=lambda: changed)
        self.assertEqual(redone["completion"]["status"], "generated")
        self.assertFalse(redone["result_id_unchanged"])
        self.assertTrue(verify_treatment(redone)["ok"])

    def test_revalidation_needs_current_evidence_and_the_retained_result(self):
        plan = self.plan("Revalidate")
        current_evidence = _verified_revalidation(self.prior)
        recorded = apply(plan, validate=lambda: current_evidence)
        self.assertTrue(verify_treatment(recorded)["ok"])
        self.assertIsNot(recorded["validation_evidence"], current_evidence)
        variants = (
            None,
            {"completed": True},
            copy.deepcopy(self.prior),
            _reissued(current_evidence, query={"different": "question"}),
            _reissued(current_evidence, generation=_replace(
                current_evidence["inputs"]["generation"], "engine.py", "d" * 64,
            )),
            _reissued(current_evidence, evidence_stage="unfinished"),
            _reissued(current_evidence, record={
                **current_evidence["inputs"]["projection"], "q_states": 999,
            }),
        )
        for evidence in variants:
            with self.subTest(evidence=evidence):
                forged = copy.deepcopy(recorded)
                forged["validation_evidence"] = evidence
                self.assertFalse(verify_treatment(forged)["ok"])
                unresolved = apply(plan, validate=lambda evidence=evidence: evidence)
                self.assertEqual(unresolved["completion"]["status"], "unresolved")
                self.assertEqual(unresolved["retained_result_id"], plan["retained_result_id"])
                self.assertTrue(verify_treatment(unresolved)["ok"])

    def test_planned_and_unrun_records_cannot_claim_new_evidence(self):
        for phase in ("planned", "recorded"):
            for field, value in (
                ("produced_result_id", "f" * 64),
                ("produced", _verified_redo(self.prior)),
                ("result_id_unchanged", True),
                ("result_id_unchanged", False),
                ("validation_evidence", _verified_revalidation(self.prior)),
            ):
                with self.subTest(phase=phase, field=field, value=value):
                    forged = self.plan("Redo")
                    if phase == "recorded":
                        forged = apply(forged)
                    forged[field] = value
                    self.assertFalse(verify_treatment(forged)["ok"])

    def test_current_derived_ids_and_failure_stage_are_recomputed(self):
        forged = apply(self.plan("Reuse"))
        forged["current"]["generation_id"] = "f" * 64
        self.assertFalse(verify_treatment(forged)["ok"])
        for action, field in (("Redo", "generate"), ("Revalidate", "validate")):
            def fail():
                raise OSError("stopped")
            stopped = apply(self.plan(action), **{field: fail})
            self.assertTrue(verify_treatment(stopped)["ok"])
            stopped["completion"]["failure_stage"] = "plan"
            self.assertFalse(verify_treatment(stopped)["ok"])
        generated = apply(self.plan("Redo"), generate=lambda: _verified_redo(self.prior))
        generated["completion"].update(failure="OSError", failure_stage="generation")
        self.assertFalse(verify_treatment(generated)["ok"])

    def test_invalid_declaration_records_do_not_retain_an_error_as_a_result(self):
        current = _current(self.prior)
        current["generation"][0].pop("sha256")
        plan = decide(self.prior, current)
        self.assertEqual(plan["reason"], "current-declaration")
        self.assertIsNone(plan["retained_result_id"])
        self.assertTrue(verify_treatment(plan)["ok"])
        self.assertTrue(verify_treatment(apply(plan))["ok"])

    def test_malformed_completion_shapes_fail_without_raising(self):
        recorded = apply(self.plan("Reuse"))
        for field in ("completion", "work"):
            for value in (None, [], True, 0, "record"):
                with self.subTest(field=field, value=value):
                    forged = copy.deepcopy(recorded)
                    forged[field] = value
                    self.assertFalse(verify_treatment(forged)["ok"])
            forged = copy.deepcopy(recorded)
            forged[field]["undeclared"] = True
            self.assertFalse(verify_treatment(forged)["ok"])


def _reissued(envelope, *, generation=None, validation=None, query=None,
              record=None, finished=True, evidence_stage="completed"):
    inputs = envelope["inputs"]
    return issue(
        contract=copy.deepcopy(inputs["contract"]),
        query=copy.deepcopy(inputs["query"] if query is None else query),
        generation=copy.deepcopy(inputs["generation"] if generation is None else generation),
        validation=copy.deepcopy(inputs["validation"] if validation is None else validation),
        record=copy.deepcopy(inputs["projection"] if record is None else record),
        execution={"finished": finished},
        evidence_stage=evidence_stage,
        local_evidence_completion=evidence_stage == "completed",
    )


def _verified_revalidation(envelope):
    validation = _replace(envelope["inputs"]["validation"], "certificate.py", "c" * 64)
    return _reissued(envelope, validation=validation)


def _verified_redo(envelope):
    from envelope import _digest
    changed = _replace(envelope["inputs"]["generation"], "engine.py", "d" * 64)
    produced = copy.deepcopy(envelope)
    produced["inputs"]["generation"] = changed
    produced["identities"]["generation_id"] = _digest("generation-closure", {"generation": changed})
    produced["identities"]["execution_closure_id"] = _digest("execution-closure", {
        "generation": changed, "validation": produced["inputs"]["validation"],
    })
    return produced


if __name__ == "__main__":
    unittest.main()
