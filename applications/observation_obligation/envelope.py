"""Observation-obligation envelope.

This module issues four slots and three identities. It does not execute a
domain machine, cache a result, or choose reuse, revalidation, or redo.

``H`` is a typed canonical SHA-256. It is not a test of mathematical
semantic equivalence. For one observation contract ``C``:

    I_semantic = H(C, x)
    I_closure  = H(G, V)
    I_result   = H(I_semantic, y)

``y`` is only the normative projection named by ``C``. A local evidence flag
such as ``current_use`` is stored as ``local_evidence_completion`` and is
never copied into ``external_use_qualification``.

``verify_identities`` recomputes the three digests from ``inputs`` only.
``verify_envelope`` is the consumer check: those digests must match, and the
external projection must be the same ``y``. A passing envelope check is
internal recomputability. It does not prove source authenticity, closure
completeness, or external use.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import unicodedata
from typing import Any


PROFILE = "observation-obligation-identity-v0"
EXTERNAL_USE = "not_granted"

_EXCLUDED_KEYS = frozenset({
    "job_id", "workspace", "workspace_id", "transport",
    "output_path", "output_dir", "run_id", "run_number",
    "timestamp", "sealed_at", "source_path", "absolute_path", "path",
})
_MIN_INTEGER = -(2**63)
_MAX_INTEGER = 2**63 - 1


def _reject(reason, detail):
    return {
        "profile": PROFILE,
        "admitted": False,
        "reason": reason,
        "detail": detail,
        "identities": None,
        "external_use_qualification": EXTERNAL_USE,
    }


def _canonical_bytes(payload: Any) -> bytes:
    _validate(payload)
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")


def _validate(value: Any, path: str = "<root>") -> None:
    if value is None or isinstance(value, bool):
        return
    if isinstance(value, int):
        if not _MIN_INTEGER <= value <= _MAX_INTEGER:
            raise ValueError(f"{path}: integer is outside the signed 64-bit range")
        return
    if isinstance(value, float):
        raise ValueError(f"{path}: floating-point values are not canonical")
    if isinstance(value, str):
        if unicodedata.normalize("NFC", value) != value:
            raise ValueError(f"{path}: string is not Unicode NFC")
        if _is_absolute_path(value):
            raise ValueError(f"{path}: absolute path is not part of an obligation identity")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _validate(item, f"{path}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"{path}: object key is not a string")
            if key in _EXCLUDED_KEYS:
                raise ValueError(f"{path}: {key} is excluded from obligation identity")
            _validate(item, f"{path}.{key}")
        return
    raise ValueError(f"{path}: unsupported value type {type(value).__name__}")


def _is_absolute_path(value: str) -> bool:
    if value.startswith("/") or value.startswith("\\\\"):
        return True
    return len(value) >= 3 and value[1] == ":" and value[2] in "\\/"


def _digest(kind: str, payload: dict[str, Any]) -> str:
    body = _canonical_bytes({"profile": PROFILE, "kind": kind, "payload": payload})
    return hashlib.sha256(body).hexdigest()


def _contract(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("contract must be an object")
    required = ("id", "version", "normative_fields")
    if tuple(value) != required and set(value) != set(required):
        extra = sorted(set(value) - set(required))
        missing = sorted(set(required) - set(value))
        raise ValueError(f"contract fields must be id, version, normative_fields; missing={missing} extra={extra}")
    if not isinstance(value["id"], str) or not value["id"]:
        raise ValueError("contract id must be a non-empty string")
    if not isinstance(value["version"], str) or not value["version"]:
        raise ValueError("contract version must be a non-empty string")
    fields = value["normative_fields"]
    if not isinstance(fields, list) or not fields or any(type(item) is not str or not item for item in fields):
        raise ValueError("normative_fields must be a non-empty list of strings")
    if len(fields) != len(set(fields)):
        raise ValueError("normative_fields must be unique")
    return {"id": value["id"], "version": value["version"], "normative_fields": list(fields)}


def _nodes(value: Any, label: str) -> list[dict[str, str]]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{label} closure must be a non-empty node list")
    nodes = []
    seen = set()
    for item in value:
        if not isinstance(item, dict):
            raise ValueError(f"{label} node must be an object")
        allowed = {"id", "sha256", "role"}
        if not set(item) <= allowed or "id" not in item or "sha256" not in item:
            raise ValueError(f"{label} node accepts id, sha256, and optional role")
        node_id, digest = item["id"], item["sha256"]
        if not isinstance(node_id, str) or not node_id or node_id in seen:
            raise ValueError(f"{label} node id must be a unique non-empty string")
        if type(digest) is not str or len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
            raise ValueError(f"{label} node sha256 must be 64 lowercase hex characters")
        role = item.get("role", label)
        if not isinstance(role, str) or not role:
            raise ValueError(f"{label} role must be a non-empty string")
        seen.add(node_id)
        nodes.append({"id": node_id, "sha256": digest, "role": role})
    return sorted(nodes, key=lambda node: node["id"])


def _budget_value(value: Any, path: str) -> None:
    """Validate an execution record. Finite numbers may be fractional.

    This record is not an identity input, so it does not use the identity
    canonicalizer that rejects every float.
    """
    if value is None or type(value) is bool:
        return
    if type(value) is int:
        if not _MIN_INTEGER <= value <= _MAX_INTEGER:
            raise ValueError(f"{path}: integer is outside the signed 64-bit range")
        return
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError(f"{path}: execution number must be finite")
        return
    if type(value) is str:
        if unicodedata.normalize("NFC", value) != value:
            raise ValueError(f"{path}: string is not Unicode NFC")
        return
    if type(value) is list:
        for index, item in enumerate(value):
            _budget_value(item, f"{path}[{index}]")
        return
    if type(value) is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise ValueError(f"{path}: object key is not a string")
            _budget_value(item, f"{path}.{key}")
        return
    raise ValueError(f"{path}: unsupported execution value type {type(value).__name__}")


def _execution(value: Any) -> dict[str, Any]:
    if type(value) is not dict or type(value.get("finished")) is not bool:
        raise ValueError("execution record must say whether generation finished")
    _budget_value(value, "execution")
    return copy.deepcopy(value)


def _typed_equal(left: Any, right: Any) -> bool:
    """Equality that keeps bool, int, and float apart."""
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        if left.keys() != right.keys():
            return False
        return all(_typed_equal(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(_typed_equal(item, other) for item, other in zip(left, right))
    if type(left) is float:
        return math.isfinite(left) and math.isfinite(right) and left == right
    return left == right


def _project(record: Any, fields: list[str]) -> dict[str, Any]:
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    missing = [field for field in fields if field not in record]
    if missing:
        raise ValueError(f"normative projection is missing {missing}")
    return copy.deepcopy({field: record[field] for field in fields})


def issue(*, contract, query, generation, validation, record, execution,
          evidence_stage, local_evidence_completion=None, citation=None):
    """Issue one envelope. ``citation`` and ``execution`` are not identity inputs."""
    try:
        admitted_contract = _contract(contract)
        if not isinstance(query, dict):
            raise ValueError("query must be an object")
        _validate(query, "query")
        generation_nodes = _nodes(generation, "generation")
        validation_nodes = _nodes(validation, "validation")
        execution_record = _execution(execution)
        if type(evidence_stage) is not str or evidence_stage not in {"completed", "unfinished"}:
            raise ValueError("evidence_stage must be completed or unfinished")
        if local_evidence_completion is not None and type(local_evidence_completion) is not bool:
            raise ValueError("local_evidence_completion must be a boolean when supplied")
        if citation is not None:
            _validate(citation, "citation")
            citation = copy.deepcopy(citation)
        result_issued = execution_record["finished"] is True
        projection = _project(record, admitted_contract["normative_fields"]) if result_issued else None
        query = copy.deepcopy(query)
        _validate({
            "contract": admitted_contract,
            "query": query,
            "generation": generation_nodes,
            "validation": validation_nodes,
            "projection": projection,
        })
        semantic_id = _digest("semantic-input", {"contract": admitted_contract, "query": query})
        closure_id = _digest("execution-closure", {
            "generation": generation_nodes, "validation": validation_nodes,
        })
        result_id = None
        if result_issued:
            result_id = _digest("normative-result", {
                "semantic_input_id": semantic_id, "result": projection,
            })
        generation_id = _digest("generation-closure", {"generation": generation_nodes})
        validation_id = _digest("validation-closure", {"validation": validation_nodes})
    except (TypeError, ValueError) as exc:
        return _reject("admission", str(exc))

    return {
        "profile": PROFILE,
        "admitted": True,
        "reason": None,
        "inputs": {
            "contract": copy.deepcopy(admitted_contract),
            "query": copy.deepcopy(query),
            "generation": copy.deepcopy(generation_nodes),
            "validation": copy.deepcopy(validation_nodes),
            "projection": copy.deepcopy(projection),
        },
        "slots": {
            "admission": {
                "contract_id": admitted_contract["id"],
                "contract_version": admitted_contract["version"],
                "normative_fields": list(admitted_contract["normative_fields"]),
                "citation": copy.deepcopy(citation),
            },
            "budget": copy.deepcopy(execution_record),
            "evidence": {
                "stage": evidence_stage,
                "local_evidence_completion": local_evidence_completion,
                "external_use_qualification": EXTERNAL_USE,
            },
            "projection": copy.deepcopy(projection),
        },
        "identities": {
            "semantic_input_id": semantic_id,
            "execution_closure_id": closure_id,
            "generation_id": generation_id,
            "validation_id": validation_id,
            "normative_result_id": result_id,
        },
        "external_use_qualification": EXTERNAL_USE,
        "treatment": None,
    }


def _failed(reason, detail=None, mismatches=()):
    result = {"ok": False, "reason": reason, "mismatches": list(mismatches)}
    if detail is not None:
        result["detail"] = detail
    return result


def verify_identities(envelope):
    """Recompute the three identities from ``inputs`` only.

    A true result says the stored identity fields match those inputs. It does
    not read ``slots``, so it does not say that the external projection is
    the verified ``y``. A malformed record is a failed check, not an exception.
    """
    try:
        if not isinstance(envelope, dict) or envelope.get("admitted") is not True:
            return _failed("not-admitted")
        inputs = envelope.get("inputs")
        stored = envelope.get("identities")
        if not isinstance(inputs, dict) or not isinstance(stored, dict):
            return _failed("malformed", "inputs and identities must be objects")
        semantic_id = _digest("semantic-input", {"contract": inputs["contract"], "query": inputs["query"]})
        closure_id = _digest("execution-closure", {
            "generation": inputs["generation"], "validation": inputs["validation"],
        })
        projection = inputs["projection"]
        result_id = None
        if projection is not None:
            result_id = _digest("normative-result", {"semantic_input_id": semantic_id, "result": projection})
        mismatches = []
        if stored.get("semantic_input_id") != semantic_id:
            mismatches.append("semantic_input_id")
        if stored.get("execution_closure_id") != closure_id:
            mismatches.append("execution_closure_id")
        if stored.get("normative_result_id") != result_id:
            mismatches.append("normative_result_id")
    except (KeyError, TypeError, ValueError) as exc:
        return _failed("malformed", str(exc))
    if mismatches:
        return _failed("mismatch", mismatches=mismatches)
    return {"ok": True, "reason": None, "mismatches": []}


def _envelope_shape(envelope: dict[str, Any]):
    inputs = envelope.get("inputs")
    slots = envelope.get("slots")
    identities = envelope.get("identities")
    if type(inputs) is not dict or type(slots) is not dict or type(identities) is not dict:
        return _failed("malformed", "inputs, slots, and identities must be objects")
    if type(inputs.get("contract")) is not dict:
        return _failed("malformed", "contract must be an object")
    for name in ("admission", "budget", "evidence"):
        if type(slots.get(name)) is not dict:
            return _failed("malformed", f"slots.{name} must be an object")
    if type(slots["budget"].get("finished")) is not bool:
        return _failed("malformed", "generation finished must be a boolean")
    if slots["evidence"].get("stage") not in {"completed", "unfinished"}:
        return _failed("malformed", "evidence stage must be completed or unfinished")
    return None


def verify_envelope(envelope):
    """Check the record a consumer reads.

    Recompute the three identities and the generation and validation digests
    from ``inputs``. The stored contract, query, and closure nodes must pass
    the same admission rules as ``issue``. The external projection must be
    typed-equal to that ``y`` and contain exactly the contract's normative
    fields. Unfinished evidence cannot claim local completion. Generation completion
    carries the projection and result identity. Evidence completion does not.
    This profile rejects a non-empty ``treatment``. Passing is internal
    recomputability of the declared record, not closure completeness or use.
    """
    try:
        if type(envelope) is not dict:
            return _failed("malformed", "envelope must be an object")
        if envelope.get("profile") != PROFILE:
            return _failed("profile", mismatches=["profile"])
        shape = _envelope_shape(envelope)
        if shape is not None:
            return shape
        identity = verify_identities(envelope)
        if not identity["ok"]:
            return identity
        inputs = envelope["inputs"]
        slots = envelope["slots"]
        admission = slots["admission"]
        evidence = slots["evidence"]
        budget = slots["budget"]
        contract = inputs["contract"]
        mismatches = []
        if not _typed_equal(slots.get("projection"), inputs.get("projection")):
            mismatches.append("projection")
        if admission.get("contract_id") != contract.get("id") or admission.get("contract_version") != contract.get("version") or not _typed_equal(admission.get("normative_fields"), contract.get("normative_fields")):
            mismatches.append("admission")
        generated = budget.get("finished") is True
        stored = envelope["identities"]
        has_result = stored.get("normative_result_id") is not None or inputs.get("projection") is not None or slots.get("projection") is not None
        if not generated and has_result:
            mismatches.append("unfinished-result")
        if generated and (inputs.get("projection") is None or slots.get("projection") is None or stored.get("normative_result_id") is None):
            mismatches.append("completed-result")
        if evidence.get("stage") not in {"completed", "unfinished"}:
            mismatches.append("evidence-stage")
        local_completion = evidence.get("local_evidence_completion")
        if local_completion is not None and type(local_completion) is not bool:
            mismatches.append("evidence-completion")
        if evidence.get("stage") != "completed" and local_completion is True:
            mismatches.append("evidence-completion")
        try:
            _contract(contract)
            if type(inputs.get("query")) is not dict:
                raise ValueError("query must be an object")
            _validate(inputs["query"], "query")
            _nodes(inputs["generation"], "generation")
            _nodes(inputs["validation"], "validation")
        except (TypeError, ValueError) as exc:
            return _failed("admission", str(exc))
        if envelope.get("external_use_qualification") != EXTERNAL_USE or evidence.get("external_use_qualification") != EXTERNAL_USE:
            mismatches.append("external-use")
        generation_id = _digest("generation-closure", {"generation": inputs["generation"]})
        validation_id = _digest("validation-closure", {"validation": inputs["validation"]})
        if stored.get("generation_id") != generation_id:
            mismatches.append("generation_id")
        if stored.get("validation_id") != validation_id:
            mismatches.append("validation_id")
        declared = contract.get("normative_fields")
        if not isinstance(declared, list):
            mismatches.append("projection-fields")
        else:
            for projection in (inputs.get("projection"), slots.get("projection")):
                if projection is None:
                    continue
                if not isinstance(projection, dict) or set(projection) != set(declared):
                    mismatches.append("projection-fields")
                    break
        if envelope.get("treatment") is not None:
            mismatches.append("treatment")
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        return _failed("malformed", str(exc))
    if mismatches:
        return _failed("mismatch", mismatches=mismatches)
    return {"ok": True, "reason": None, "mismatches": []}
