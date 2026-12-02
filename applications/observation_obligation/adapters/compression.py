"""Compression-gate obligations. Each contract names its own projection and closures.

``check`` remains the Q2 entry. Rejection replay is a separate call. Domain
statuses are returned unchanged, and ``current_use`` is not an external grant.
"""

import copy
import importlib
import sys
from pathlib import Path

from adapters.declare import nodes, obligation


_CASE = Path(__file__).resolve().parents[2] / "event_causal_consumers"
_Q2 = _CASE / "q2"
_DECISION = ("common.py", "engine.py", "model.py", "request.py", "syntax.py", "values.py")
_DECISION_FIELDS = ("status", "domain_complete", "domain", "q_states", "witness", "vacuous", "detail")
_COMPLETED = {"PASS_EXACT", "FAIL_READ", "FAIL_GUARD", "FAIL_SUCCESSOR", "EMPTY_REGISTERED_DOMAIN"}

_MODULES = None


def _modules():
    global _MODULES
    if _MODULES is None:
        sys.path.insert(0, str(_CASE))
        _MODULES = {
            "check": importlib.import_module("q2.engine").check,
            "verify_rejection": importlib.import_module("q2.replay").verify_rejection,
            "request_digest": importlib.import_module("q2.common").digest,
        }
    return _MODULES


def _contract(name, fields):
    return {"id": f"event-causal-compression-gate.{name}", "version": "v0", "normative_fields": list(fields)}


def _query(raw):
    query = copy.deepcopy(raw) if isinstance(raw, dict) else {"request": raw}
    query.pop("resources", None)
    return query


def _filled(result, fields):
    return {field: copy.deepcopy(result.get(field)) for field in fields}


def observe(raw):
    """Run ``check`` once and issue one envelope per contract whose record is present."""
    result = _modules()["check"](raw)
    evidence = result.get("evidence") if isinstance(result, dict) else None
    stage = evidence.get("stage") if isinstance(evidence, dict) else "unfinished"
    local = evidence.get("current_use") if isinstance(evidence, dict) else None
    query = _query(raw)
    resources = raw.get("resources") if isinstance(raw, dict) else None
    obligations = {
        "q2-decision": _decision(query, result, stage, local, resources),
    }
    if isinstance(result, dict) and "xxxix_recovery" in result:
        obligations["xxxix-recovery"] = _recovery(query, result, stage, local, resources)
    if isinstance(result, dict) and "xl43" in result:
        obligations["xl43-future-quotient"] = _observer(
            "xl43-future-quotient", ("xl43.py",), "xl43", query, result, stage, local, resources,
            {"paper": "Paper XLIII", "version": "1.0"},
        )
    if isinstance(result, dict) and "xl44" in result:
        obligations["xl44-prefix"] = _observer(
            "xl44-prefix", ("xl43.py", "xl44.py"), "xl44", query, result, stage, local, resources,
            {"paper": "Paper XLIV", "version": "1.0"},
        )
    return {"domain_result": result, "obligations": obligations}


def _subject(decision):
    """The claim and witness that rejection replay actually reads."""
    if not isinstance(decision, dict):
        return {"request_sha256": None, "status": None, "witness": None}
    return {
        "request_sha256": decision.get("request_sha256"),
        "status": decision.get("status"),
        "witness": copy.deepcopy(decision.get("witness")),
    }


def observe_rejection(raw, decision):
    """Rejection replay is its own obligation. ``audit_lengths`` is part of its generation."""
    modules = _modules()
    verdict = modules["verify_rejection"](raw, decision)
    finished = verdict.get("status") in {"VALID_REJECTION_WITNESS", "INVALID_REJECTION_WITNESS"}
    files = ("replay.py", "certificate.py", "common.py", "model.py", "request.py", "syntax.py", "values.py")
    return obligation(
        contract=_contract("rejection-verification", ["status", "clause", "certificate"]),
        query={"request": _query(raw), "request_sha256": modules["request_digest"](raw),
               "subject": _subject(decision)},
        generation=nodes(_Q2, files, "generation"),
        validation=nodes(_Q2, ("replay.py",), "validation"),
        record=_filled(verdict, ("status", "clause", "certificate")) if finished else {},
        execution={"finished": finished},
        evidence_stage="completed" if finished else "unfinished",
        local_evidence_completion=None,
        citation={"paper": "Paper XL", "version": "1.0", "role": "rejection-verification"},
    )


def _decision(query, result, stage, local, resources):
    finished = result.get("status") in _COMPLETED
    return obligation(
        contract=_contract("q2-decision", _DECISION_FIELDS),
        query=query,
        generation=nodes(_Q2, _DECISION, "generation"),
        validation=nodes(_Q2, ("certificate.py",), "validation"),
        record=_filled(result, _DECISION_FIELDS) if finished else {},
        execution={"finished": finished, "resources": resources},
        evidence_stage=stage,
        local_evidence_completion=local,
        citation={"paper": "Paper XL", "version": "1.0"},
    )


def _recovery(query, result, stage, local, resources):
    recovery = result["xxxix_recovery"]
    finished = recovery.get("status") in {"RECOVERED", "RECOVERY_DEFECT"}
    record = {"xxxix_recovery": copy.deepcopy(recovery)} if finished else {}
    return obligation(
        contract=_contract("xxxix-recovery", ["xxxix_recovery"]),
        query=query,
        generation=nodes(_Q2, _DECISION + ("xxxix.py",), "generation"),
        validation=nodes(_Q2, ("certificate.py",), "validation"),
        record=record,
        execution={"finished": finished, "resources": resources},
        evidence_stage=stage,
        local_evidence_completion=local,
        citation={"paper": "Paper XXXIX", "version": "1.0"},
    )


def _observer(name, sources, field, query, result, stage, local, resources, citation):
    body = result[field]
    finished = body.get("status") in {"FINITE_EXACT", "CHECK_DEFECT", "NOT_ENUMERATED"}
    return obligation(
        contract=_contract(name, [field]),
        query=query,
        generation=nodes(_Q2, sources + ("engine.py",), "generation"),
        validation=nodes(_Q2, ("certificate.py",), "validation"),
        record={field: copy.deepcopy(body)} if finished else {},
        execution={"finished": finished, "resources": resources},
        evidence_stage=stage,
        local_evidence_completion=local,
        citation=citation,
    )
