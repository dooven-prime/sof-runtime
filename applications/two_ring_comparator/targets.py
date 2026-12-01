"""Admission for the three two-ring cost targets.

An unordered partition has no sites and no event log. A literal placement
has two layers and no event log. A complete log keeps ordered fusion and
transfer records together with one literal placement. Each checker rejects
a malformed target before any cost is read.
"""

from machine import QueryError


def require_partition(n, blocks):
    if not isinstance(blocks, (list, tuple)) or not blocks:
        raise QueryError("partition")
    seen = []
    parsed = []
    for block in blocks:
        if not isinstance(block, (list, tuple)) or not block:
            raise QueryError("partition")
        if any(type(atom) is not int or not 0 <= atom < n for atom in block):
            raise QueryError("partition")
        if len(set(block)) != len(block):
            raise QueryError("partition")
        parsed.append(tuple(sorted(block)))
        seen.extend(block)
    if len(seen) != len(set(seen)) or set(seen) != set(range(n)):
        raise QueryError("partition")
    return tuple(sorted(parsed, key=lambda block: (block[0], len(block), block)))


def require_placement(n, layers):
    if not isinstance(layers, (list, tuple)) or len(layers) != 2:
        raise QueryError("placement")
    parsed = []
    for layer in layers:
        if not isinstance(layer, (list, tuple)) or len(layer) != n:
            raise QueryError("placement")
        row = []
        for packet in layer:
            if not isinstance(packet, (list, tuple)):
                raise QueryError("placement")
            if any(type(atom) is not int or not 0 <= atom < n for atom in packet):
                raise QueryError("placement")
            canonical = tuple(packet)
            if canonical != tuple(sorted(canonical)) or len(set(canonical)) != len(canonical):
                raise QueryError("placement")
            row.append(canonical)
        parsed.append(tuple(row))
    atoms = [atom for layer in parsed for packet in layer for atom in packet]
    if sorted(atoms) != list(range(n)):
        raise QueryError("placement")
    return tuple(parsed)


def _packet(n, value):
    """Accept one log packet only as a nonempty tuple of strict integers."""
    if not isinstance(value, (list, tuple)) or not value:
        raise QueryError("log")
    for atom in value:
        if type(atom) is not int or not 0 <= atom < n:
            raise QueryError("log")
    if len(set(value)) != len(value):
        raise QueryError("log")
    return tuple(sorted(value))


def require_log(n, events):
    """Admit an effective-event log, including the empty log.

    Atoms and fusion layers must be strict integers. Booleans, floats, and
    strings are invalid before any comparison with an admitted integer log.
    """
    if not isinstance(events, (list, tuple)):
        raise QueryError("log")
    parsed = []
    for event in events:
        if not isinstance(event, (list, tuple)) or not event:
            raise QueryError("log")
        kind = event[0]
        if kind == "transfer" and len(event) == 2:
            parsed.append(("transfer", _packet(n, event[1])))
        elif kind == "fusion" and len(event) == 4 and type(event[1]) is int and event[1] in (0, 1):
            left, right = _packet(n, event[2]), _packet(n, event[3])
            if set(left) & set(right):
                raise QueryError("log")
            parsed.append(("fusion", event[1], left, right))
        else:
            raise QueryError("log")
    return tuple(parsed)
