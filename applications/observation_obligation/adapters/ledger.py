"""Lifecycle-ledger obligations. One contract per query kind.

``ledger.py`` stays in both closures because it admits the query and builds
the envelope. Domain statuses such as ``REGISTERED`` stay on the case result.
"""

from pathlib import Path

from adapters.declare import load_entry, nodes, obligation


_CASE = Path(__file__).resolve().parents[2] / "lifecycle_ledger"
_ANSWER = None

_KINDS = {
    "selected-chain": ("machine.py", "chain.py", "ledger.py"),
    "placement-fibre": ("machine.py", "chain.py", "fibre.py", "ledger.py"),
    "endpoint-log-fibre": ("machine.py", "endpoint.py", "ledger.py"),
    "forget-log": ("machine.py", "endpoint.py", "ledger.py"),
    "all-right-surplus": ("machine.py", "surplus.py", "ledger.py"),
}


def _answer():
    global _ANSWER
    if _ANSWER is None:
        _ANSWER = load_entry(
            _CASE, "ledger", "answer",
            ("ledger", "chain", "endpoint", "fibre", "machine", "surplus"),
        )
    return _ANSWER


def observe(query, state_limit=20000):
    result = _answer()(query, state_limit)
    kind = query.get("kind") if isinstance(query, dict) else None
    if kind not in _KINDS:
        return {"domain_result": result, "obligation": None}
    finished = result.get("status") == "COMPLETED"
    generation = _KINDS[kind]
    return {
        "domain_result": result,
        "obligation": obligation(
            contract={
                "id": f"ring-object-lifecycle-ledger.{kind}",
                "version": "v0",
                "normative_fields": ["result"],
            },
            query=query,
            generation=nodes(_CASE, generation, "generation"),
            validation=nodes(_CASE, ("ledger.py",), "validation"),
            record={"result": result["result"]} if finished else {},
            execution={"finished": finished, "state_limit": state_limit},
            evidence_stage="completed" if finished else "unfinished",
            local_evidence_completion=None,
            citation={"case": "ring-object-lifecycle-ledger", "kind": kind},
        ),
    }
