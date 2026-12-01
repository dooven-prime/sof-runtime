"""Fixed circular rotation and adjacent collapse.

Sites are ``0 .. n-1``. ``p`` rotates every occupied site one step. ``d`` sends
site 1 to site 0 and, when both kernel ports are occupied, records one
complete effective fusion. This file is the shared transition model for the
lifecycle ledger. It does not answer a chain, fibre, or endpoint query.
"""

from collections import deque


KERNEL = (0, 1)
DECLARED_DOMAIN = (3, 4)


class ResourceLimit(RuntimeError):
    """The declared enumeration stopped before it covered the domain."""


class QueryError(ValueError):
    """The query is outside the declared input shape."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def letters(n):
    if type(n) is not int or n < 3:
        raise QueryError("n")
    rotation = {q: (q + 1) % n for q in range(n)}
    collapse = {q: q for q in range(n)}
    collapse[KERNEL[1]] = KERNEL[0]
    return rotation, collapse


def step(part, images, letter):
    """Return ``(placement, fusion event or None)``."""
    moved = {}
    for site, block in part.items():
        image = images[site]
        moved[image] = moved.get(image, frozenset()) | block
    moved = {site: block for site, block in moved.items() if block}
    left, right = KERNEL
    if letter == "d" and left in part and right in part:
        parent_left = tuple(sorted(part[left]))
        parent_right = tuple(sorted(part[right]))
        fresh = tuple(sorted(part[left] | part[right]))
        return moved, ("d", left, right, parent_left, parent_right, KERNEL[0], fresh)
    return moved, None


def placement_key(part):
    return tuple(sorted((site, tuple(sorted(block))) for site, block in part.items()))


def placement_from_key(key):
    return {site: frozenset(block) for site, block in key}


def require_literal_placement(n, placement):
    """Admit a placement only when its rows are already a literal partition.

    Sites must be unique and lie in ``0 .. n-1``. Packets must be nonempty.
    Atoms must be strict integers, pairwise disjoint, and exactly ``{0, ..., n-1}``.
    This check happens before any row is written into a dictionary.
    """
    if type(n) is not int or n < 3 or not isinstance(placement, (list, tuple)) or not placement:
        raise QueryError("placement")
    seen_sites = set()
    seen_atoms = []
    for row in placement:
        if not isinstance(row, (list, tuple)) or len(row) != 2:
            raise QueryError("placement")
        site, block = row
        if type(site) is not int or not 0 <= site < n or site in seen_sites:
            raise QueryError("placement")
        seen_sites.add(site)
        if not isinstance(block, (list, tuple)) or not block:
            raise QueryError("placement")
        if any(type(atom) is not int or not 0 <= atom < n for atom in block):
            raise QueryError("placement")
        if len(set(block)) != len(block):
            raise QueryError("placement")
        seen_atoms.extend(block)
    if len(seen_atoms) != len(set(seen_atoms)) or set(seen_atoms) != set(range(n)):
        raise QueryError("placement")


def seed(n):
    return {atom: frozenset((atom,)) for atom in range(n)}


def replay(n, word):
    """Replay one chronological word from the singleton seed."""
    if type(word) is not str or len(word) > 64 or any(letter not in "pd" for letter in word):
        raise QueryError("word")
    rotation, collapse = letters(n)
    images = {"p": rotation, "d": collapse}
    part = seed(n)
    events = []
    for letter in word:
        part, event = step(part, images[letter], letter)
        if event is not None:
            events.append(event)
    return part, tuple(events)


def generated(n, state_limit):
    """Enumerate reachable ``(placement, complete fusion log)`` pairs.

    The log retains every effective fusion and drops nonfusion letters.
    ``state_limit`` stops the search before a partial domain can be read
    as an exact fibre.
    """
    if n not in DECLARED_DOMAIN:
        raise QueryError("domain")
    if type(state_limit) is not int or state_limit < 1:
        raise QueryError("state_limit")
    rotation, collapse = letters(n)
    start = (placement_key(seed(n)), ())
    seen = {start}
    order = [start]
    pending = deque([start])
    while pending:
        key, events = pending.popleft()
        part = placement_from_key(key)
        for letter, images in (("p", rotation), ("d", collapse)):
            successor, event = step(part, images, letter)
            state = (placement_key(successor), events + (event,) if event else events)
            if state in seen:
                continue
            if len(seen) >= state_limit:
                raise ResourceLimit("state")
            seen.add(state)
            order.append(state)
            pending.append(state)
    return tuple(order)


def json_ready(value):
    """Return a JSON-compatible copy of tuples and strings."""
    if isinstance(value, tuple):
        return [json_ready(item) for item in value]
    if isinstance(value, list):
        return [json_ready(item) for item in value]
    if isinstance(value, dict):
        return {key: json_ready(item) for key, item in value.items()}
    return value
