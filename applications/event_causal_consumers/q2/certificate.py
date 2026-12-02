"""Length audit for the R/G/T complete-log code-list bound.

The bound is B(n,m) = n^m * sum_{j=0}^{m-1} 3^(m*j). It is the conditional
cover size from the R/G/T bounded-history certificate. This module compares
witness lengths with that formula. It does not shorten a history, replace an
R/G/T status, or establish that the Python log state matches the Lean model.
"""

from pathlib import Path
import copy
import hashlib

from .common import require


CASE = "event-causal-compression-gate"
VERSION = "v0"
INTERFACE = "rgt-complete-log-code-list-v1"
DECISIONS = {"PASS_EXACT", "FAIL_READ", "FAIL_GUARD", "FAIL_SUCCESSOR", "EMPTY_REGISTERED_DOMAIN"}
REJECTIONS = {"FAIL_READ": "R", "FAIL_GUARD": "G", "FAIL_SUCCESSOR": "T"}


def complete_log_code_bound(n, m):
    require(type(n) is int and type(m) is int and n >= 1 and 1 <= m <= n,
            "invalid code-list parameters")
    placements = n ** m
    total = 0
    event_codes = 1
    width = 3 ** m
    for _ in range(m):
        total += event_codes
        event_codes *= width
    return placements * total


Q2_DECISION_FILES = ("common.py", "engine.py", "model.py", "replay.py", "request.py", "syntax.py", "values.py")
XXXIX_ADAPTER_FILES = ("xxxix.py",)
XL43_ADAPTER_FILES = ("xl43.py",)
XL44_ADAPTER_FILES = ("xl44.py",)
ENVELOPE_FILES = ("certificate.py",)
CITATIONS = (
    {"paper": "Paper XL", "version": "1.0",
     "contract": "declared-consumer R/G/T sufficiency; the code-list length bound is conditional"},
    {"paper": "Paper XXXIX", "version": "1.0",
     "contract": "forest and placed forward UFE recover origin, absorptions, carrier, and continuations"},
    {"paper": "Paper XLIII", "version": "1.0",
     "contract": "Theorem 6.1 future-event quotient and Theorem 6.2 words of length at most 6n-10 on the fixed model"},
    {"paper": "Paper XLIV", "version": "1.0",
     "contract": "prefix equivalence is future equivalence plus L_j; growth statements are separate cited theorems"},
)


def hash_sources(names):
    root = Path(__file__).resolve().parent
    digest = hashlib.sha256()
    for name in names:
        digest.update(name.encode("utf-8"))
        digest.update(b"\0")
        digest.update((root / name).read_bytes())
        digest.update(b"\0")
    return {"algorithm": "sha256", "files": list(names), "sha256": digest.hexdigest()}


def source_identities():
    """Separate byte identities. A citation is not a proof digest."""
    return {
        "q2_decision": hash_sources(Q2_DECISION_FILES),
        "xxxix_adapter": hash_sources(XXXIX_ADAPTER_FILES),
        "xl43_adapter": hash_sources(XL43_ADAPTER_FILES),
        "xl44_adapter": hash_sources(XL44_ADAPTER_FILES),
        "evidence_envelope": hash_sources(ENVELOPE_FILES),
        "citations": [dict(item) for item in CITATIONS],
    }


def audit_lengths(n, m, kind, left, right, left_after=None, right_after=None):
    require(kind in {"R", "G", "T"}, "unknown certificate clause")
    lengths = {"left": left, "right": right}
    if kind == "T":
        require(type(left_after) is int and type(right_after) is int, "missing successor lengths")
        lengths["left_after"] = left_after
        lengths["right_after"] = right_after
    for value in lengths.values():
        require(type(value) is int and value >= 0, "invalid witness length")
    bound = complete_log_code_bound(n, m)
    prehistory_limit = bound - 1
    reasons = []
    if left > prehistory_limit or right > prehistory_limit:
        reasons.append("prehistory exceeds B(n,m)-1")
    if kind == "T":
        if left_after > bound or right_after > bound:
            reasons.append("successor exceeds B(n,m)")
        if left_after != left + 1 or right_after != right + 1:
            reasons.append("successor is not the prehistory plus one raw letter")
    return {
        "interface": INTERFACE,
        "n": n,
        "m": m,
        "formula": "n^m * sum_{j=0}^{m-1} 3^(m*j)",
        "code_list_bound": bound,
        "prehistory_limit": prehistory_limit,
        "successor_limit": bound,
        "lengths": lengths,
        "length_status": "CERTIFICATE_LENGTH_DEFECT" if reasons else "WITHIN_CODE_LIST_BOUND",
        "reasons": reasons,
        "correspondence": "not_established",
        "shortening": False,
        "uses_causal_summary_count": False,
    }


def _model(env):
    return {
        "machine": "single-defect-circular",
        "generators": ["p", "d"],
        "sites": env.n,
        "atoms": len(env.seed),
        "paper": "Paper XL",
        "paper_version": "1.0",
        "observation_contract": "ECC_SYN_V1 declared reports, guards, and q",
        "state_representation": "q2-causal-summary",
        "reads": ["CurrentPartition", "SelectedBlock", "OriginSnapshot", "AbsorptionSequence"],
        "xxxix_forest_ufe": "not_bound",
        "xl43_distinguishing_bound": "not_applicable",
    }


def _bind_recovery(model, recovery):
    if recovery is None:
        return model
    model = {**model, "xxxix_forest_ufe": recovery["status"], "xxxix_paper": recovery["paper"],
             "xxxix_paper_version": recovery["paper_version"]}
    return model


def unfinished_evidence(reason, exc):
    """An evidence stage that did not finish. This is not an evidence defect."""
    record = {
        "case": CASE,
        "version": VERSION,
        "stage": "unfinished",
        "reason": reason,
        "detail": str(exc) or type(exc).__name__,
        "current_use": False,
        "mathematical_decision": False,
        "scope_status": "incomplete",
        "canonical_compiler_admission": False,
        "note": "evidence stage did not finish; the normative decision is unchanged",
    }
    if reason == "resource":
        record["limit"] = "UNRESOLVED"
    return record


def evidence_for(result, env=None):
    """Build the evidence record from a copy. The caller's object is not written."""
    result = copy.deepcopy(result)
    status = result.get("status")
    evidence = {
        "case": CASE,
        "version": VERSION,
        "mathematical_decision": status in DECISIONS,
        "scope_status": "finite-exact-q2" if status in DECISIONS else "incomplete",
        "canonical_compiler_admission": False,
    }
    if status == "EMPTY_REGISTERED_DOMAIN":
        evidence["scope_status"] = "vacuous-registration"
        evidence["note"] = "no registered state; R/G/T is not instantiated"
    elif status == "PASS_EXACT" and env is not None:
        recovery = result.get("xxxix_recovery")
        evidence["model"] = _bind_recovery(_model(env), recovery)
        if recovery is not None:
            evidence["xxxix_recovery"] = recovery
        if recovery is None:
            evidence["note"] = "pass binds the declared consumer to the Q2 causal summary; forest/UFE recovery is not bound"
        elif recovery["status"] == "RECOVERED":
            evidence["note"] = ("pass binds the Q2 causal summary and the Paper XXXIX forest/UFE image "
                                "on origin, absorptions, carrier, and Carry/Absorb continuations; "
                                "minimality is not claimed")
        elif recovery["status"] == "RECOVERY_DEFECT":
            evidence["note"] = "Q2 pass stands; the completed forest/UFE check found an inconsistency"
        else:
            evidence["note"] = "Q2 pass stands; forest/UFE recovery did not finish"
    elif status in REJECTIONS and env is not None and "witness" in result:
        evidence["model"] = _model(env)
        witness = result["witness"]
        kind = witness["clause"]["kind"]
        left_after = right_after = None
        if kind == "T":
            left_after = len(witness["left"]["after"]["word"])
            right_after = len(witness["right"]["after"]["word"])
        evidence["failed_field"] = {"kind": kind, "label": witness["clause"]["label"]}
        evidence["certificate"] = audit_lengths(
            env.n, len(env.seed), kind, len(witness["left"]["word"]), len(witness["right"]["word"]),
            left_after, right_after)
        evidence["note"] = "length status is certificate evidence; it does not replace the R/G/T status"
    elif status in {"INVALID_INPUT", "UNRESOLVED_LIMIT"}:
        evidence["note"] = "incomplete run; not a mathematical rejection"
    if result.get("xl43") is not None and evidence.get("model") is not None:
        evidence["model"] = {**evidence["model"], "xl43_distinguishing_bound": result["xl43"]["status"],
                             "xl43_paper": "Paper XLIII", "xl43_paper_version": "1.0",
                             "xl43_theorems": ["6.1", "6.2"]}
        evidence["xl43"] = result["xl43"]
    if result.get("xl44") is not None and evidence.get("model") is not None:
        evidence["model"] = {**evidence["model"], "xl44_prefix": result["xl44"]["status"],
                             "xl44_paper": "Paper XLIV", "xl44_paper_version": "1.0"}
        evidence["xl44"] = result["xl44"]
    identities = source_identities()
    identities["request_sha256"] = result.get("request_sha256")
    evidence["identities"] = identities
    evidence["stage"] = "completed"
    # Local completion of this gate's evidence stage. A finished length defect
    # can still leave this true. It is not an external mathematical authorization.
    evidence["current_use"] = status in DECISIONS
    return evidence


def seal(result, env=None):
    """Return a delivered copy. The caller's result object is not modified."""
    delivered = copy.deepcopy(result)
    delivered["evidence"] = evidence_for(result, env)
    return delivered
