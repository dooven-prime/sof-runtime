"""Two-ring cost obligations. Each target is a separate contract.

``evidence.py`` generates the cost and is also declared in validation, because
this case has no separate validator. ``NOT_PRICED`` can be a finished result.
It still receives no external use qualification.
"""

from pathlib import Path

from adapters.declare import load_entry, nodes, obligation


_CASE = Path(__file__).resolve().parents[2] / "two_ring_comparator"
_ANSWER = None
_KINDS = ("partition", "literal-placement", "complete-log", "extremal-family")
_FILES = ("machine.py", "targets.py", "evidence.py")


def _answer():
    global _ANSWER
    if _ANSWER is None:
        _ANSWER = load_entry(_CASE, "evidence", "answer", ("evidence", "machine", "targets"))
    return _ANSWER


def observe(query):
    result = _answer()(query)
    kind = query.get("kind") if isinstance(query, dict) else None
    if kind not in _KINDS:
        return {"domain_result": result, "obligation": None}
    finished = result.get("status") == "COMPLETED"
    return {
        "domain_result": result,
        "obligation": obligation(
            contract={
                "id": f"two-ring-cost-comparator.{kind}",
                "version": "v0",
                "normative_fields": ["result"],
            },
            query=query,
            generation=nodes(_CASE, _FILES, "generation"),
            validation=nodes(_CASE, ("evidence.py",), "validation"),
            record={"result": result["result"]} if finished else {},
            execution={"finished": finished},
            evidence_stage="completed" if finished else "unfinished",
            local_evidence_completion=None,
            citation={"case": "two-ring-cost-comparator", "kind": kind},
        ),
    }
