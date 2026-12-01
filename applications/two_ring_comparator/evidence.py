"""Bind each two-ring cost to the evidence that supplies it.

Closed-form witnesses are replayed. Their lengths confirm the cited
theorems. No shortest-path search is run, and ``J_n`` is not applied to
an arbitrary observation.
"""

from math import comb
from pathlib import Path
import hashlib

from machine import QueryError, json_ready, partition_of, replay, seed
from targets import require_log, require_partition, require_placement


CASE = "two-ring-cost-comparator"
VERSION = "v0"
DECLARED_DOMAIN = (3, 4)
CITATIONS = (
    {"paper": "Paper XLVI", "version": "1.0",
     "contract": "definition (2.3): partition cost forgets sites, layers, and the log; Theorem 6.2 prices one literal endpoint"},
    {"paper": "Paper XLVII", "version": "1.1",
     "contract": "Lemma 4.2 and Theorem 4.3 price a partition and one delayed log; equation (4.5) is the extremal family"},
)


def _hash(name):
    digest = hashlib.sha256()
    digest.update(name.encode("utf-8"))
    digest.update(b"\0")
    digest.update((Path(__file__).resolve().parent / name).read_bytes())
    return digest.hexdigest()


def source_identities():
    return {
        "machine": {"algorithm": "sha256", "files": ["machine.py"], "sha256": _hash("machine.py")},
        "targets": {"algorithm": "sha256", "files": ["targets.py"], "sha256": _hash("targets.py")},
        "evidence": {"algorithm": "sha256", "files": ["evidence.py"], "sha256": _hash("evidence.py")},
        "citations": [dict(item) for item in CITATIONS],
    }


def _domain(n):
    if type(n) is not int or n not in DECLARED_DOMAIN:
        raise QueryError("domain")


def singleton_partition(n):
    return tuple((atom,) for atom in range(n))


def one_block_partition(n):
    return (tuple(range(n)),)


def theorem_62_placement(n):
    """Paper XLVI, equation (6.7)."""
    lower = [() for _ in range(n)]
    upper = [() for _ in range(n)]
    upper[0] = (1,)
    lower[1] = (0,)
    for atom in range(2, n):
        lower[atom] = (atom,)
    return (tuple(lower), tuple(upper))


def theorem_62_word(n):
    """Paper XLVI, equation (6.9): ``p0^{n-1} v (d0 p0^{n-1})^{n-2}``."""
    word = [("p", 0)] * (n - 1) + [("v", None)]
    for _ in range(n - 2):
        word.append(("d", 0))
        word.extend(("p", 0) for _ in range(n - 1))
    return tuple(word)


def lemma_42_word(n):
    """Paper XLVII, Lemma 4.2: ``d0 (p0 d0)^{n-2}``."""
    word = [("d", 0)]
    for _ in range(n - 2):
        word.extend((("p", 0), ("d", 0)))
    return tuple(word)


def upper_site_word(n, phase):
    """Replay a word to the full packet at upper site ``phase``.

    The word is a witness. Its length is an upper bound on the literal
    placement cost, not a shortest-path value.
    """
    if type(phase) is not int or not 0 <= phase < n:
        raise QueryError("phase")
    return lemma_42_word(n) + (("v", None),) + (("p", 1),) * phase


def lemma_41_permutation(n):
    """Extraction order named by the proof of Paper XLVII, Lemma 4.1."""
    row = list(range(n))
    order = []
    while len(row) > 1:
        order.append(row[1])
        row = row[2:] + row[:1]
    order.append(row[0])
    return tuple(order)


def delayed_log(n):
    """Paper XLVII, equation (4.3), for the Lemma 4.1 permutation.

    This is the target log. It is not the log of the short placement witness.
    """
    order = lemma_41_permutation(n)
    events = [("transfer", (atom,)) for atom in order]
    carrier = (order[0],)
    for atom in order[1:]:
        events.append(("fusion", 1, carrier, (atom,)))
        carrier = tuple(sorted((*carrier, atom)))
    return tuple(events)


def _exact(value, paper, theorem, scope):
    return {"status": "PRICED", "exact": value, "lower_bound": value, "upper_bound": value,
            "source": {"paper": paper, "theorem": theorem, "scope": scope},
            "shortest_path_search": False}


def _unpriced(reason):
    return {"status": "NOT_PRICED", "reason": reason, "shortest_path_search": False}


def _envelope(query, result):
    return {"case": CASE, "version": VERSION, "status": "COMPLETED",
            "model": {"machine": "two-directed-rings",
                      "generators": ["p0", "p1", "d0", "d1", "v"],
                      "initial_state": "lower-singleton-seed",
                      "source_identities": source_identities()},
            "query": query, "result": json_ready(result)}


def _singleton_cost(n):
    witnessed = partition_of(seed(n))
    if witnessed != singleton_partition(n):
        raise QueryError("partition")
    cost = _exact(0, "Paper XLVI", "definition (2.3), seed", "theorem-instance")
    cost["replay"] = {"word": [], "length": 0, "matches_theorem": True}
    return cost


def _theorem_62(n):
    word = theorem_62_word(n)
    state = replay(n, word)
    placement = theorem_62_placement(n)
    if state != placement or len(word) != n * (n - 1):
        raise QueryError("witness")
    cost = _exact(n * (n - 1), "Paper XLVI", "Theorem 6.2", "theorem-instance")
    cost["replay"] = {"word": word, "length": len(word), "matches_theorem": True}
    cost["same_partition_cost"] = _singleton_cost(n)
    cost["differs_from_partition_cost"] = True
    return placement, cost


def _one_block_cost(n):
    word = lemma_42_word(n)
    state = replay(n, word)
    if partition_of(state) != one_block_partition(n) or len(word) != 2 * n - 3:
        raise QueryError("witness")
    cost = _exact(2 * n - 3, "Paper XLVII", "Lemma 4.2", "theorem-instance")
    cost["replay"] = {"word": word, "length": len(word), "matches_theorem": True}
    return state, cost


def partition_query(n, blocks):
    _domain(n)
    parsed = require_partition(n, blocks)
    if parsed == singleton_partition(n):
        cost = _singleton_cost(n)
    elif parsed == one_block_partition(n):
        _state, cost = _one_block_cost(n)
    else:
        cost = _unpriced("no admitted evidence for this partition")
    return {"target": "unordered-partition", "partition": parsed,
            "literal_placement_returned": False, "complete_log_returned": False,
            "cost": cost}


def literal_query(n, layers):
    _domain(n)
    parsed = require_placement(n, layers)
    admitted, cost = _theorem_62(n)
    if parsed != admitted:
        cost = _unpriced("no admitted evidence for this literal placement")
        same = None
        differs = None
    else:
        same = cost["same_partition_cost"]
        differs = True
    return {"target": "literal-placement", "placement": parsed,
            "partition": partition_of(parsed), "complete_log_returned": False,
            "cost": cost, "partition_cost": same,
            "placement_cost_differs_from_partition_cost": differs}


def complete_log_query(n, phase, events, layers):
    _domain(n)
    parsed_events = require_log(n, events)
    parsed_layers = require_placement(n, layers)
    admitted_events = delayed_log(n)
    word = upper_site_word(n, phase)
    witnessed = replay(n, word)
    if parsed_events != admitted_events or parsed_layers != witnessed:
        return {"target": "complete-log", "log": parsed_events, "placement": parsed_layers,
                "cost": _unpriced("no admitted evidence for this log"),
                "literal_cost": _unpriced("not priced from another target"),
                "partition_cost": _unpriced("not priced from another target"),
                "history_cost_exceeds_literal_cost": False}
    _lower, partition_cost = _one_block_cost(n)
    literal_bound = len(word)
    history_lower = 6 * comb(n, 2) + phase
    return {"target": "complete-log",
            "log": parsed_events, "placement": parsed_layers,
            "partition": one_block_partition(n),
            "witness_log_is_target_log": False,
            "partition_cost": partition_cost,
            "literal_cost": {"status": "UPPER_BOUND", "exact": None, "upper_bound": literal_bound,
                             "source": {"paper": "replay", "theorem": "witness word, not Theorem 6.2",
                                        "scope": "replayed-witness"},
                             "shortest_path_search": False,
                             "replay": {"word": word, "length": literal_bound}},
            "cost": {"status": "LOWER_BOUND", "exact": None, "lower_bound": history_lower,
                     "expression": "kappa_n(z)+5*C(n,2)+q",
                     "kappa_evaluated": False,
                     "source": {"paper": "Paper XLVII",
                                "theorem": "Theorem 4.3 using the Lemma 4.1 permutation",
                                "scope": "proved-bound"},
                     "shortest_path_search": False},
            "history_cost_exceeds_literal_cost": history_lower > literal_bound,
            "extremal_family_value_used": False}


def extremal_query(n):
    _domain(n)
    coefficient = 5 * comb(n, 2) - n + 2
    return {"target": "extremal-family",
            "expression": "5*C(n,2)+K_n-n+2",
            "known_coefficient": coefficient,
            "K_n_evaluated": False,
            "label": "extremal-family",
            "generic_evaluator": False,
            "prices_arbitrary_observation": False,
            "source": {"paper": "Paper XLVII", "theorem": "equation (4.5) and Theorem 7.2",
                       "scope": "proved-bound"},
            "shortest_path_search": False}


def answer(query):
    try:
        if not isinstance(query, dict):
            raise QueryError("kind")
        kind = query.get("kind")
        n = query.get("n")
        if kind == "partition":
            result = partition_query(n, query.get("partition"))
        elif kind == "literal-placement":
            result = literal_query(n, query.get("placement"))
        elif kind == "complete-log":
            result = complete_log_query(n, query.get("phase", 0), query.get("log"), query.get("placement"))
        elif kind == "extremal-family":
            result = extremal_query(n)
            if "observation" in query:
                result = {**result, "supplied_observation_priced": False}
        else:
            raise QueryError("kind")
        return _envelope(query, result)
    except QueryError as exc:
        return {"case": CASE, "version": VERSION, "status": "INVALID_INPUT",
                "model": {"source_identities": source_identities()},
                "query": query if isinstance(query, dict) else None,
                "result": {"status": "INVALID_INPUT", "reason": exc.reason, "observation_answered": False}}
