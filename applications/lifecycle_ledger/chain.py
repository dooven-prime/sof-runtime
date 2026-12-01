"""Registration origin and the complete selected absorption chain.

Paper XLI records the first event that creates the declared source and every
later fusion whose parent contains that source. Paper XLII uses the same two
reads on a proper arc. Unrelated fusions stay in the complete fusion log and
are not copied into this result.
"""

from machine import QueryError, json_ready, replay


def is_proper_arc(n, source):
    """Paper XLII: ``F`` is a contiguous arc of length ``r`` with ``2 <= r < n``."""
    if type(n) is not int or n < 3 or not isinstance(source, frozenset):
        return False
    if any(type(atom) is not int or not 0 <= atom < n for atom in source):
        return False
    length = len(source)
    if not 2 <= length < n:
        return False
    return any({(start + offset) % n for offset in range(length)} == source for start in range(n))


def _origin(event):
    return ("d", (event[1], event[3]), (event[2], event[4]), event[5])


def _absorption(event):
    return ("d", (event[1], event[3]), (event[2], event[4]), event[5], event[6])


def read_chain(events, source):
    """Return ``(origin, chain)`` or ``None`` when ``source`` is never created."""
    created = tuple(sorted(source))
    for index, event in enumerate(events):
        if event[6] != created:
            continue
        chain = tuple(
            _absorption(later)
            for later in events[index + 1:]
            if source <= frozenset(later[3]) or source <= frozenset(later[4])
        )
        return _origin(event), chain
    return None


def selected_chain(n, source, word):
    if not isinstance(source, frozenset) or not source or any(type(atom) is not int for atom in source):
        raise QueryError("source")
    if type(n) is not int or n < 3:
        raise QueryError("n")
    if not is_proper_arc(n, source):
        raise QueryError("proper-arc")
    part, events = replay(n, word)
    found = read_chain(events, source)
    result = {
        "status": "UNREGISTERED" if found is None else "REGISTERED",
        "observation_contract": "selected-absorption-chain",
        "papers": ["Paper XLI", "Paper XLII"],
        "paper_version": "1.0",
        "source": tuple(sorted(source)),
        "origin": None if found is None else found[0],
        "selected_absorption_chain": () if found is None else found[1],
        "placement": placement_rows(part),
        "replay": {
            "word": word,
            "complete_fusion_count": len(events),
            "selected_absorption_count": 0 if found is None else len(found[1]),
        },
        "complete_log_fibre_returned": False,
        "scope": "replayed-word",
    }
    return json_ready(result)


def placement_rows(part):
    return tuple(sorted((site, tuple(sorted(block))) for site, block in part.items()))
