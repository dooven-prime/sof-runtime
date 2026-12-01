"""Exact proper-arc placement-fibre membership on the declared finite domain.

Membership is whether the supplied literal placement occurs with the supplied
origin and selected chain. The cardinality is the number of placements
enumerated for that pair. Agreement with ``n * C(n+k-2, k)`` is a finite
check of that fibre, not an all-n proof.
"""

from math import comb

from chain import is_proper_arc, read_chain
from machine import generated, json_ready, placement_key, require_literal_placement


def formula_cardinality(n, source, chain):
    carrier = len(chain[-1][4]) if chain else len(source)
    outside = n - carrier
    return n * comb(n + outside - 2, outside)


def _index(n, state_limit):
    fibres = {}
    for key, events in generated(n, state_limit):
        for event in events:
            source = frozenset(event[6])
            if not is_proper_arc(n, source):
                continue
            found = read_chain(events, source)
            if found is None:
                continue
            fibres.setdefault((source, found[0], found[1]), set()).add(key)
    return fibres


def placement_fibre(n, source, origin, chain, placement, state_limit):
    if not is_proper_arc(n, source):
        raise ValueError("source")
    require_literal_placement(n, placement)
    fibres = _index(n, state_limit)
    needle = (source, origin, chain)
    found = fibres.get(needle, set())
    counted = len(found)
    formula = formula_cardinality(n, source, chain)
    if needle in fibres and counted != formula:
        status = "CHECK_DEFECT"
        member = None
    else:
        status = "MEMBER" if placement_key_of(placement) in found else "NOT_MEMBER"
        member = status == "MEMBER"
    return json_ready({
        "status": status,
        "observation_contract": "proper-arc-placement-fibre",
        "paper": "proper-arc registered summaries",
        "paper_version": "manuscript",
        "source": tuple(sorted(source)),
        "origin": origin,
        "selected_absorption_chain": chain,
        "placement": placement,
        "membership": member,
        "enumerated_cardinality": counted,
        "formula_cardinality": formula,
        "formula": "n * C(n+k-2, k)",
        "formula_agrees": counted == formula if needle in fibres else False,
        "complete_log_fibre_returned": False,
        "scope": "finite-exact" if status != "CHECK_DEFECT" else "finite-check-defect",
    })


def placement_key_of(rows):
    return placement_key({site: frozenset(block) for site, block in rows})


def one_member(n, source, state_limit):
    """Return one enumerated ``(origin, chain, placement)`` for tests and demos."""
    for (found_source, origin, chain), placements in _index(n, state_limit).items():
        if found_source == source and placements:
            placement = min(placements)
            return origin, chain, placement
    raise ValueError("source")
