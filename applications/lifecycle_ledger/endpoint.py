"""Complete effective-fusion logs over one literal endpoint.

Paper XLV, Proposition 5.3: at rank one each literal endpoint has ``t!``
complete logs; at rank ``s >= 2`` it has ``(t-s)!``. Here ``t = n`` because
the start is the singleton seed. The returned histories are those logs.
A selected absorption chain is a different contract and is not substituted
for a missing log.
"""

from math import factorial

from machine import DECLARED_DOMAIN, generated, json_ready, placement_key, require_literal_placement


def _fibres(n, state_limit):
    fibres = {}
    for key, events in generated(n, state_limit):
        fibres.setdefault(key, set()).add(events)
    return fibres


def expected_cardinality(n, rank):
    return factorial(n) if rank == 1 else factorial(n - rank)


def endpoint_fibre(n, placement, state_limit):
    if n not in DECLARED_DOMAIN:
        raise ValueError("domain")
    require_literal_placement(n, placement)
    key = placement_key({site: frozenset(block) for site, block in placement})
    logs = _fibres(n, state_limit).get(key)
    if not logs:
        return json_ready({
            "status": "NOT_MEMBER",
            "observation_contract": "literal-endpoint-complete-log-fibre",
            "paper": "Paper XLV",
            "paper_version": "1.0",
            "theorem": "Proposition 5.3",
            "placement": placement,
            "cardinality": 0,
            "candidate_histories": [],
            "selected_absorption_chain_returned": False,
            "scope": "finite-exact",
        })
    counted = len(logs)
    formula = expected_cardinality(n, len(placement))
    histories = tuple(sorted(logs))
    status = "ENUMERATED" if counted == formula else "CHECK_DEFECT"
    return json_ready({
        "status": status,
        "observation_contract": "literal-endpoint-complete-log-fibre",
        "paper": "Paper XLV",
        "paper_version": "1.0",
        "theorem": "Proposition 5.3",
        "placement": placement,
        "rank": len(placement),
        "cardinality": counted,
        "theorem_cardinality": formula,
        "candidate_histories": histories,
        "selected_absorption_chain_returned": False,
        "scope": "finite-exact" if status == "ENUMERATED" else "finite-check-defect",
    })


def forgotten_terminal(n, state_limit):
    """One terminal placement attained by two complete logs, then the placement alone."""
    fibres = _fibres(n, state_limit)
    placement = min(key for key, logs in fibres.items() if len(logs) > 1)
    logs = tuple(sorted(fibres[placement])[:2])
    return json_ready({
        "status": "INFORMATION_LOST",
        "observation_contract": "forget-complete-log",
        "paper": "Paper XLV",
        "paper_version": "1.0",
        "terminal_placement": placement,
        "complete_logs": logs,
        "forgotten_object": {"placement": placement},
        "logs_distinct": logs[0] != logs[1],
        "performance_claim": False,
        "scope": "finite-exact",
    })
