"""Incremental treatment plan. This is not the v0 identity envelope.

The plan is recomputed from a verified prior envelope and a current
declaration of ``C``, ``x``, ``G``, and ``V``. It does not trust a stored
action word. ``Reuse`` and ``Revalidate`` retain the prior result identity.
``Redo`` does not publish a new result until generation has actually
returned. Nothing here discovers dependencies beyond the declared nodes.
"""

import copy

from envelope import _contract, _digest, _nodes as admit_nodes, _typed_equal, _validate, verify_envelope


PROFILE = "observation-obligation-treatment-v0"


def _failed(reason, detail=None, mismatches=()):
    result = {"ok": False, "reason": reason, "mismatches": list(mismatches)}
    if detail is not None:
        result["detail"] = detail
    return result


def _semantic(contract, query):
    return _digest("semantic-input", {"contract": contract, "query": query})


def _generation(nodes):
    return _digest("generation-closure", {"generation": nodes})


def _validation(nodes):
    return _digest("validation-closure", {"validation": nodes})


def _declaration(current):
    if type(current) is not dict:
        raise ValueError("current declaration must be an object")
    contract = _contract(current.get("contract"))
    query = current.get("query")
    if type(query) is not dict:
        raise ValueError("query must be an object")
    _validate(query, "query")
    generation = admit_nodes(current.get("generation"), "generation")
    validation = admit_nodes(current.get("validation"), "validation")
    return {
        "contract": contract,
        "query": copy.deepcopy(query),
        "generation": generation,
        "validation": validation,
        "semantic_input_id": _semantic(contract, query),
        "generation_id": _generation(generation),
        "validation_id": _validation(validation),
    }


def _prior_ids(prior):
    inputs = prior["inputs"]
    contract = _contract(inputs["contract"])
    query = inputs["query"]
    if type(query) is not dict:
        raise ValueError("query must be an object")
    _validate(query, "query")
    generation = admit_nodes(inputs["generation"], "generation")
    validation = admit_nodes(inputs["validation"], "validation")
    return {
        "semantic_input_id": _semantic(contract, query),
        "generation_id": _generation(generation),
        "validation_id": _validation(validation),
        "normative_result_id": prior["identities"]["normative_result_id"],
    }


def _blank_work(checks):
    # Admission checks of the prior envelope, not checks of returned evidence.
    return {
        "domain_generation_ran": False,
        "domain_validation_ran": False,
        "envelope_checks": checks,
        "dependency_discovery": False,
    }


def decide(prior, current, budget_exhausted=False):
    """Return a plan. The plan's action is not a completion record."""
    if budget_exhausted:
        return _plan(None, None, "UNRESOLVED", "budget", None, _blank_work(0))
    checked = verify_envelope(prior) if type(prior) is dict else _failed("malformed", "prior envelope must be an object")
    if not checked["ok"]:
        return _plan(prior if type(prior) is dict else None, None, "UNRESOLVED", "prior-unverified", None, _blank_work(1))
    if prior["slots"]["budget"].get("finished") is not True or prior["identities"].get("normative_result_id") is None:
        return _plan(prior, None, "UNRESOLVED", "prior-unfinished", None, _blank_work(1))
    try:
        declared = _declaration(current)
        previous = _prior_ids(prior)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        plan = _plan(prior, None, "UNRESOLVED", "current-declaration", None, _blank_work(1))
        plan["detail"] = str(exc)
        return plan
    if declared["semantic_input_id"] != previous["semantic_input_id"]:
        action, reason, retained = "NewObligation", "semantic-input", None
    elif declared["generation_id"] != previous["generation_id"]:
        action, reason, retained = "Redo", "generation", None
    elif declared["validation_id"] != previous["validation_id"]:
        action, reason, retained = "Revalidate", "validation", previous["normative_result_id"]
    elif prior["slots"]["evidence"].get("stage") != "completed":
        action, reason, retained = "UNRESOLVED", "prior-evidence-unfinished", previous["normative_result_id"]
    else:
        action, reason, retained = "Reuse", "unchanged", previous["normative_result_id"]
    return _plan(prior, declared, action, reason, retained, _blank_work(1))


def _plan(prior, declared, action, reason, retained, work):
    return {
        "profile": PROFILE,
        "action": action,
        "reason": reason,
        "phase": "planned",
        "retained_result_id": retained,
        "produced_result_id": None,
        "result_id_unchanged": None,
        "prior": copy.deepcopy(prior) if prior is not None else None,
        "current": declared,
        "completion": None,
        "work": work,
        "external_use_qualification": "not_granted",
        "dependency_discovery": False,
    }


def _matches_current(envelope, current):
    if not verify_envelope(envelope)["ok"]:
        return False
    identities = envelope["identities"]
    return (envelope["slots"]["budget"]["finished"] is True
            and identities["normative_result_id"] is not None
            and all(identities[name] == current[name]
                    for name in ("semantic_input_id", "generation_id", "validation_id")))


def apply(plan, generate=None, validate=None):
    """Record work actually run. A planned ``Revalidate`` may still finish unresolved."""
    if type(plan) is not dict or plan.get("profile") != PROFILE:
        return {"profile": PROFILE, "action": "UNRESOLVED", "reason": "malformed", "phase": "recorded",
                "completion": {"status": "unresolved"}, "work": _blank_work(0),
                "external_use_qualification": "not_granted", "dependency_discovery": False}
    fresh = decide(plan.get("prior"), plan.get("current"), budget_exhausted=plan.get("reason") == "budget")
    if plan.get("reason") == "budget":
        fresh = decide(plan.get("prior"), plan.get("current") or {}, budget_exhausted=True)
    recorded = copy.deepcopy(fresh)
    recorded["phase"] = "recorded"
    action = recorded["action"]
    completion = {"status": "not-run", "domain_generation_ran": False, "domain_validation_ran": False}
    try:
        if action == "Reuse":
            completion = {"status": "checked", "domain_generation_ran": False, "domain_validation_ran": False}
        elif action == "Revalidate":
            if validate is None:
                completion = {"status": "not-run", "domain_generation_ran": False, "domain_validation_ran": False}
            else:
                outcome = validate()
                done = (_matches_current(outcome, recorded["current"])
                        and outcome["identities"]["normative_result_id"] == recorded["retained_result_id"]
                        and outcome["slots"]["evidence"]["stage"] == "completed")
                if done:
                    recorded["validation_evidence"] = copy.deepcopy(outcome)
                completion = {
                    "status": "validated" if done else "unresolved",
                    "domain_generation_ran": False,
                    "domain_validation_ran": True,
                }
        elif action == "Redo":
            if generate is None:
                completion = {"status": "not-run", "domain_generation_ran": False, "domain_validation_ran": False}
            else:
                produced = generate()
                checked = verify_envelope(produced)
                if not checked["ok"]:
                    completion = {"status": "unresolved", "domain_generation_ran": True, "domain_validation_ran": False}
                else:
                    same_closure = produced["identities"]["generation_id"] == recorded["current"]["generation_id"]
                    same_closure = same_closure and produced["identities"]["validation_id"] == recorded["current"]["validation_id"]
                    same_question = produced["identities"]["semantic_input_id"] == recorded["current"]["semantic_input_id"]
                    generated = (produced["slots"]["budget"]["finished"] is True
                                 and produced["identities"]["normative_result_id"] is not None)
                    if not same_closure or not same_question or not generated:
                        completion = {"status": "unresolved", "domain_generation_ran": True,
                                      "domain_validation_ran": produced["slots"]["evidence"]["stage"] == "completed"}
                    else:
                        produced_id = produced["identities"]["normative_result_id"]
                        prior_id = recorded["prior"]["identities"]["normative_result_id"]
                        recorded["produced"] = copy.deepcopy(produced)
                        recorded["produced_result_id"] = produced_id
                        recorded["result_id_unchanged"] = produced_id == prior_id
                        completion = {
                            "status": "generated",
                            "domain_generation_ran": True,
                            "domain_validation_ran": produced["slots"]["evidence"]["stage"] == "completed",
                        }
    except Exception as exc:
        stage = "validation" if action == "Revalidate" else "generation" if action == "Redo" else "plan"
        completion = {
            "status": "unresolved",
            "domain_generation_ran": action == "Redo",
            "domain_validation_ran": action == "Revalidate",
            "failure": type(exc).__name__,
            "failure_stage": stage,
        }
    recorded["completion"] = completion
    recorded["work"] = {
        "domain_generation_ran": completion["domain_generation_ran"],
        "domain_validation_ran": completion["domain_validation_ran"],
        "envelope_checks": recorded["work"]["envelope_checks"],
        "dependency_discovery": False,
    }
    return recorded


def verify_treatment(plan):
    """Recompute the plan and check each completion against its current inputs.

    Checked envelopes establish record consistency, not execution attestation
    or external use. Work flags alone cannot establish a completed result.
    """
    try:
        if type(plan) is not dict or plan.get("profile") != PROFILE:
            return _failed("profile")
        if plan.get("external_use_qualification") != "not_granted" or plan.get("dependency_discovery") is not False:
            return _failed("mismatch", mismatches=["boundary"])
        expected = decide(plan.get("prior"), plan.get("current"), budget_exhausted=plan.get("reason") == "budget")
        mismatches = []
        if plan.get("action") != expected["action"]:
            mismatches.append("action")
        if plan.get("reason") != expected["reason"]:
            mismatches.append("reason")
        if plan.get("retained_result_id") != expected["retained_result_id"]:
            mismatches.append("retained-result")
        if not _typed_equal(plan.get("current"), expected["current"]):
            mismatches.append("current-declaration")
        completion = plan.get("completion")
        work = plan.get("work") if type(plan.get("work")) is dict else None
        if work is None:
            return _failed("malformed", "work must be an object")
        if set(work) != set(expected["work"]):
            mismatches.append("work")
        if work.get("dependency_discovery") is not False:
            mismatches.append("dependency-discovery")
        for field in ("domain_generation_ran", "domain_validation_ran"):
            if type(work.get(field)) is not bool:
                mismatches.append("work")
        if (type(work.get("envelope_checks")) is not int
                or work["envelope_checks"] != expected["work"]["envelope_checks"]):
            mismatches.append("work")
        phase = plan.get("phase")
        if phase not in {"planned", "recorded"}:
            mismatches.append("phase")
        if phase == "planned" and completion is not None:
            mismatches.append("phase")
        if phase == "recorded" and type(completion) is not dict:
            mismatches.append("completion")
        if completion is not None:
            if type(completion) is not dict:
                return _failed("malformed", "completion must be an object")
            required = {"status", "domain_generation_ran", "domain_validation_ran"}
            if not required <= set(completion) or not set(completion) <= required | {"failure", "failure_stage"}:
                mismatches.append("completion")
            action = expected["action"]
            for field in ("domain_generation_ran", "domain_validation_ran"):
                if type(completion.get(field)) is not bool:
                    mismatches.append("completion")
                if not _typed_equal(work.get(field), completion.get(field)):
                    mismatches.append("work")
            status = completion.get("status")
            allowed = {
                "Reuse": {"checked"},
                "Revalidate": {"not-run", "validated", "unresolved"},
                "Redo": {"not-run", "generated", "unresolved"},
                "NewObligation": {"not-run"},
                "UNRESOLVED": {"not-run"},
            }
            if type(status) is not str or status not in allowed[action]:
                mismatches.append("completion")
            generated_ran = completion.get("domain_generation_ran") is True
            validated_ran = completion.get("domain_validation_ran") is True
            if status in {"not-run", "checked"} and (generated_ran or validated_ran):
                mismatches.append("completion")
            if status == "validated" and (not validated_ran or generated_ran):
                mismatches.append("completion")
            if status == "generated" and not generated_ran:
                mismatches.append("completion")
            if status == "unresolved":
                if action == "Revalidate" and (generated_ran or not validated_ran):
                    mismatches.append("completion")
                if action == "Redo" and not generated_ran:
                    mismatches.append("completion")

            failure = completion.get("failure")
            failure_stage = completion.get("failure_stage")
            if failure is not None or failure_stage is not None:
                expected_stage = {"Redo": "generation", "Revalidate": "validation"}.get(action)
                if (status != "unresolved" or type(failure) is not str or not failure
                        or expected_stage is None or failure_stage != expected_stage):
                    mismatches.append("failure-stage")
                if action == "Redo" and validated_ran:
                    mismatches.append("completion")

            if status == "generated":
                produced = plan.get("produced")
                matches = _matches_current(produced, expected["current"])
                recomputed = produced["identities"]["normative_result_id"] if matches else None
                if not matches or plan.get("produced_result_id") != recomputed:
                    mismatches.append("produced-result")
                else:
                    unchanged = recomputed == expected["prior"]["identities"]["normative_result_id"]
                    if plan.get("result_id_unchanged") is not unchanged:
                        mismatches.append("produced-result")
                    if validated_ran is not (produced["slots"]["evidence"]["stage"] == "completed"):
                        mismatches.append("completion")
            elif (plan.get("produced_result_id") is not None or plan.get("produced") is not None
                  or plan.get("result_id_unchanged") is not None):
                mismatches.append("produced-result")

            if status == "validated":
                evidence = plan.get("validation_evidence")
                if (not _matches_current(evidence, expected["current"])
                        or evidence["identities"]["normative_result_id"] != expected["retained_result_id"]
                        or evidence["slots"]["evidence"]["stage"] != "completed"):
                    mismatches.append("validation-evidence")
            elif plan.get("validation_evidence") is not None:
                mismatches.append("validation-evidence")
        else:
            if work.get("domain_generation_ran") is True or work.get("domain_validation_ran") is True:
                mismatches.append("unrun-work")
            if (plan.get("produced_result_id") is not None or plan.get("produced") is not None
                    or plan.get("result_id_unchanged") is not None):
                mismatches.append("produced-result")
            if plan.get("validation_evidence") is not None:
                mismatches.append("validation-evidence")
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        return _failed("malformed", str(exc))
    if mismatches:
        return _failed("mismatch", mismatches=mismatches)
    return {"ok": True, "reason": None, "mismatches": []}
