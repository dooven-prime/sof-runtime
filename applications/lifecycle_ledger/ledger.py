"""Three ledger queries and the two contrasts that keep their contracts apart.

The queries are a selected absorption chain, a proper-arc placement fibre,
and a literal-endpoint complete-log fibre. Zero all-right surplus is reported
only for the specified complete log and literal endpoint. Forgetting that log
is a separate observation.
"""

from pathlib import Path
import hashlib

from chain import selected_chain
from endpoint import endpoint_fibre, forgotten_terminal
from fibre import one_member, placement_fibre
from machine import QueryError, ResourceLimit, json_ready
from surplus import specified_pair


CASE = "ring-object-lifecycle-ledger"
VERSION = "v0"
MACHINE_FILES = ("machine.py",)
CHAIN_FILES = ("chain.py",)
FIBRE_FILES = ("fibre.py",)
ENDPOINT_FILES = ("endpoint.py",)
SURPLUS_FILES = ("surplus.py",)
LEDGER_FILES = ("ledger.py",)
CITATIONS = (
    {"paper": "Paper XLI", "version": "1.0",
     "contract": "registration origin and complete selected absorption chain"},
    {"paper": "Paper XLII", "version": "1.0",
     "contract": "the same origin and chain reads on a proper arc"},
    {"paper": "proper-arc registered summaries", "version": "manuscript",
     "contract": "placement-fibre membership and finite check of n * C(n+k-2, k)"},
    {"paper": "Paper XLV", "version": "1.0",
     "contract": "Proposition 5.3 literal-endpoint log fibre; Corollary 6.5 only for log (6.1) and its endpoint"},
)


def _hash(names):
    root = Path(__file__).resolve().parent
    digest = hashlib.sha256()
    for name in names:
        digest.update(name.encode("utf-8"))
        digest.update(b"\0")
        digest.update((root / name).read_bytes())
        digest.update(b"\0")
    return {"algorithm": "sha256", "files": list(names), "sha256": digest.hexdigest()}


def source_identities():
    return {
        "machine": _hash(MACHINE_FILES),
        "chain": _hash(CHAIN_FILES),
        "placement_fibre": _hash(FIBRE_FILES),
        "endpoint_fibre": _hash(ENDPOINT_FILES),
        "all_right_surplus": _hash(SURPLUS_FILES),
        "ledger": _hash(LEDGER_FILES),
        "citations": [dict(item) for item in CITATIONS],
    }


def _source(value):
    if not isinstance(value, list) or not value or any(type(atom) is not int for atom in value):
        raise QueryError("source")
    return frozenset(value)


def _rows(value, name):
    if not isinstance(value, list) or not value:
        raise QueryError(name)
    rows = []
    for row in value:
        if not isinstance(row, list) or len(row) != 2 or type(row[0]) is not int or not isinstance(row[1], list):
            raise QueryError(name)
        if any(type(atom) is not int for atom in row[1]):
            raise QueryError(name)
        rows.append((row[0], tuple(row[1])))
    return tuple(rows)


def _block(value, name):
    if not isinstance(value, list) or not value or any(type(atom) is not int or atom < 0 for atom in value):
        raise QueryError(name)
    if len(set(value)) != len(value):
        raise QueryError(name)
    return tuple(value)


def _port_block(value, name):
    if not isinstance(value, list) or len(value) != 2:
        raise QueryError(name)
    port, block = value
    if type(port) is not int or port not in (0, 1):
        raise QueryError(name)
    return port, _block(block, name)


def _origin(value):
    if not isinstance(value, list) or len(value) != 4 or value[0] != "d" or type(value[3]) is not int:
        raise QueryError("origin")
    left, right = _port_block(value[1], "origin"), _port_block(value[2], "origin")
    if left[0] == right[0]:
        raise QueryError("origin")
    return ("d", left, right, value[3])


def _chain(value):
    if not isinstance(value, list):
        raise QueryError("chain")
    records = []
    for record in value:
        if not isinstance(record, list) or len(record) != 5 or record[0] != "d" or type(record[3]) is not int:
            raise QueryError("chain")
        left, right = _port_block(record[1], "chain"), _port_block(record[2], "chain")
        if left[0] == right[0]:
            raise QueryError("chain")
        records.append(("d", left, right, record[3], _block(record[4], "chain")))
    return tuple(records)


def answer(query, state_limit=20000):
    """Answer one declared ledger query.

    A resource stop is ``UNRESOLVED_LIMIT``. It does not become a negative
    membership or an empty fibre.
    """
    try:
        if not isinstance(query, dict) or query.get("kind") not in {
            "selected-chain", "placement-fibre", "endpoint-log-fibre", "forget-log", "all-right-surplus",
        }:
            raise QueryError("kind")
        kind = query["kind"]
        n = query.get("n")
        if kind == "selected-chain":
            result = selected_chain(n, _source(query.get("source")), query.get("word"))
        elif kind == "placement-fibre":
            result = placement_fibre(
                n, _source(query.get("source")), _origin(query.get("origin")),
                _chain(query.get("chain")), _rows(query.get("placement"), "placement"), state_limit,
            )
        elif kind == "endpoint-log-fibre":
            result = endpoint_fibre(n, _rows(query.get("placement"), "placement"), state_limit)
        elif kind == "forget-log":
            result = forgotten_terminal(n, state_limit)
        else:
            result = json_ready(specified_pair(n, state_limit))
        status = "COMPLETED"
    except ResourceLimit:
        status = "UNRESOLVED_LIMIT"
        result = {"status": "UNRESOLVED_LIMIT", "reason": "resource", "observation_answered": False}
    except QueryError as exc:
        status = "INVALID_INPUT"
        result = {"status": "INVALID_INPUT", "reason": exc.reason, "observation_answered": False}
    except (KeyError, TypeError, ValueError):
        status = "INVALID_INPUT"
        result = {"status": "INVALID_INPUT", "reason": "query", "observation_answered": False}
    return {
        "case": CASE,
        "version": VERSION,
        "status": status,
        "model": {
            "machine": "circular-rotation-and-adjacent-collapse",
            "generators": ["p", "d"],
            "initial_state": "singleton-seed",
            "source_identities": source_identities(),
        },
        "query": query if isinstance(query, dict) else None,
        "result": result,
    }
