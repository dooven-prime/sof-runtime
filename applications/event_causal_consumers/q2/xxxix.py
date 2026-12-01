"""Paper XXXIX forest and placed forward-UFE recovery on the Q2 domain.

The algorithms follow the singleton-seed, single-defect circular realizations.
Parent order uses this runtime's declared kernel ports, and UFE identifiers are
the atom indices of the injective seed. Recovery checks origin, absorptions,
carrier placement, and Carry/Absorb continuations against the generated log.
It does not decide R/G/T and does not claim minimality or decoder injectivity.
"""

from dataclasses import dataclass

from .model import AbsRecord, Event, Summary, decode as decode_log, step as step_log


@dataclass(frozen=True)
class Tree:
    atom: int | None = None
    children: tuple = ()
    target: int | None = None
    label: str | None = None

    @property
    def leaves(self):
        if self.atom is not None:
            return frozenset({self.atom})
        return frozenset().union(*(child.leaves for _, child in self.children))


@dataclass(frozen=True)
class Forest:
    roots: tuple
    marker: frozenset | None = None


@dataclass(frozen=True)
class PlacedUFE:
    unions: tuple
    placement: tuple


def _ports(env):
    return tuple(env.ports)


def _image(env, letter, position):
    return env.action(letter, position)


def forest_initial(env):
    return Forest(tuple(sorted((q, Tree(atom)) for atom, q in enumerate(env.seed))))


def forest_project(state):
    return tuple(sorted((q, tree.leaves) for q, tree in state.roots))


def forest_step(env, state, letter):
    grouped = {}
    for q, tree in state.roots:
        grouped.setdefault(_image(env, letter, q), []).append((q, tree))
    roots, marker = [], state.marker
    ports = _ports(env)
    for destination, incoming in sorted(grouped.items()):
        if len(incoming) == 1:
            tree = incoming[0][1]
        else:
            by_port = {q: tree for q, tree in incoming}
            if letter != "d" or set(by_port) != set(ports) or len(incoming) != 2:
                raise ValueError("forest collision is not the declared binary kernel")
            tree = Tree(children=tuple((q, by_port[q]) for q in ports), target=destination, label=letter)
            marker = tree.leaves
        roots.append((destination, tree))
    return Forest(tuple(roots), marker)


def _nodes(tree):
    yield tree
    for _, child in tree.children:
        yield from _nodes(child)


def forest_wellformed(env, state):
    leaves, internal, count = set(), {}, 0
    ports = _ports(env)
    for q, root in state.roots:
        if not 0 <= q < env.n:
            return "root outside carrier"
        for node in _nodes(root):
            count += 1
            if node.atom is not None:
                if node.children or node.target is not None or node.label is not None or node.atom in leaves:
                    return "malformed leaf"
                leaves.add(node.atom)
            else:
                if tuple(port for port, _ in node.children) != ports or node.target != env.collision or node.label != "d":
                    return "event metadata drift"
                left, right = (child.leaves for _, child in node.children)
                if not left or not right or not left.isdisjoint(right) or node.leaves in internal:
                    return "invalid binary node"
                internal[node.leaves] = node
    atoms = set(range(len(env.seed)))
    if leaves != atoms or len({q for q, _ in state.roots}) != len(state.roots):
        return "atom or placement drift"
    if len(internal) != len(atoms) - len(state.roots) or count != 2 * len(atoms) - len(state.roots):
        return "node bound failed"
    if state.marker is not None and state.marker not in internal:
        return "dangling marker"
    return None


def forest_decode(state, selected):
    def path(tree):
        if not tree.children:
            return None
        if tree.leaves == selected:
            return tree, ()
        for side, (q, child) in enumerate(tree.children):
            found = path(child)
            if found is not None:
                origin, prior = found
                s, other = tree.children[1 - side]
                record = AbsRecord(q, child.leaves, s, other.leaves, tree.target, tree.leaves, tree.label)
                return origin, prior + (record,)
        return None

    for _, root in state.roots:
        found = path(root)
        if found is not None:
            origin, records = found
            snapshot = Event(tuple((q, tree.leaves) for q, tree in origin.children), origin.target, origin.label)
            return Summary(forest_project(state), selected, snapshot, records)
    return None


def _carrier(summary):
    matches = [(q, block) for q, block in summary.partition if summary.selected <= block]
    if len(matches) != 1:
        return None
    return matches[0]


def summary_command(env, summary, kind, letter):
    if summary is None or kind not in ("Carry", "Absorb"):
        return None
    q, carrier = _carrier(summary)
    image = _image(env, letter, q)
    group = [(s, block) for s, block in summary.partition if _image(env, letter, s) == image]
    if (kind == "Carry") != (len(group) == 1):
        return None
    records = summary.absorptions
    if kind == "Absorb":
        if letter != "d" or len(group) != 2:
            return None
        s, partner = next((s, block) for s, block in group if s != q)
        records += (AbsRecord(q, carrier, s, partner, image, carrier | partner),)
    placed = {}
    for s, block in summary.partition:
        placed.setdefault(_image(env, letter, s), set()).update(block)
    partition = tuple((s, frozenset(block)) for s, block in sorted(placed.items()))
    return Summary(partition, summary.selected, summary.origin, records)


def forest_command(env, state, selected, kind, letter):
    if forest_decode(state, selected) is None or kind not in ("Carry", "Absorb"):
        return None
    roots = dict(state.roots)
    q = next(q for q, tree in state.roots if selected <= tree.leaves)
    image = _image(env, letter, q)
    collides = any(s != q and _image(env, letter, s) == image for s in roots)
    if (kind == "Absorb") != collides:
        return None
    return forest_step(env, state, letter)


def _order_placement(placement):
    return tuple(sorted(placement, key=lambda item: tuple(sorted(item[0]))))


def ufe_initial(env):
    return PlacedUFE((), _order_placement((frozenset({atom}), q) for atom, q in enumerate(env.seed)))


def ufe_project(state):
    return tuple(sorted((q, block) for block, q in state.placement))


def ufe_events(env, state):
    classes = [frozenset({atom}) for atom in range(len(env.seed))]
    events = []
    ports = _ports(env)
    for left_id, right_id in state.unions:
        if not 0 <= left_id < len(env.seed) or not 0 <= right_id < len(env.seed):
            raise ValueError("invalid UFE index")
        left = next(block for block in classes if left_id in block)
        right = next(block for block in classes if right_id in block)
        if left == right:
            raise ValueError("ineffective union")
        events.append(Event(tuple(zip(ports, (left, right))), env.collision))
        classes.remove(left)
        classes.remove(right)
        classes.append(left | right)
    if set(classes) != {block for block, _ in state.placement}:
        raise ValueError("UFE class/placement mismatch")
    return tuple(events)


def ufe_step(env, state, letter):
    placement = dict(state.placement)
    inverse = {q: block for block, q in placement.items()}
    unions = state.unions
    ports = _ports(env)
    if letter == "d" and all(q in inverse for q in ports):
        left, right = (inverse[q] for q in ports)

        def pick(block):
            return min(atom for atom in block)

        unions += ((pick(left), pick(right)),)
        del placement[left]
        del placement[right]
        placement[left | right] = ports[0]
    moved = _order_placement((block, _image(env, letter, q)) for block, q in placement.items())
    if len({q for _, q in moved}) != len(moved):
        raise ValueError("noninjective UFE placement")
    return PlacedUFE(unions, moved)


def ufe_decode(env, state, selected):
    events = ufe_events(env, state)
    origin_index = next((i for i, event in enumerate(events) if event.fresh == selected), None)
    if origin_index is None:
        return None
    records = []
    for event in events[origin_index + 1:]:
        containing = [(side, parent) for side, parent in enumerate(event.parents) if selected <= parent[1]]
        if containing:
            side, (q, carrier) = containing[0]
            s, partner = event.parents[1 - side]
            records.append(AbsRecord(q, carrier, s, partner, env.collision, carrier | partner))
    return Summary(ufe_project(state), selected, events[origin_index], tuple(records))


def ufe_command(env, state, selected, kind, letter):
    summary = ufe_decode(env, state, selected)
    if summary is None or kind not in ("Carry", "Absorb"):
        return None
    q, _ = _carrier(summary)
    image = _image(env, letter, q)
    count = sum(_image(env, letter, s) == image for _, s in state.placement)
    if (kind == "Carry") != (count == 1):
        return None
    return ufe_step(env, state, letter)


def ufe_to_forest(env, state):
    trees = {frozenset({atom}): Tree(atom) for atom in range(len(env.seed))}
    marker = None
    for event in ufe_events(env, state):
        children = tuple((q, trees.pop(block)) for q, block in event.parents)
        trees[event.fresh] = Tree(children=children, target=event.target, label=event.label)
        marker = event.fresh
    return Forest(tuple(sorted((q, trees[block]) for block, q in state.placement)), marker)


def _note(defects, message):
    if len(defects) < 3:
        defects.append(message)


def _same(expected, actual):
    if (expected is None) != (actual is None):
        return "registration"
    if expected is None:
        return None
    if expected.origin != actual.origin:
        return "origin"
    if expected.absorptions != actual.absorptions:
        return "absorptions"
    if expected.partition != actual.partition or _carrier(expected) != _carrier(actual):
        return "carrier"
    return None


def recover(env, selected, domain, budget):
    """Replay forest and UFE along the generated log. Defects do not change Q2."""
    defects = []
    forests = [forest_initial(env)]
    ufes = [ufe_initial(env)]
    for index in range(1, len(domain.logs)):
        budget.tick()
        previous, letter = domain.predecessors[index]
        forests.append(forest_step(env, forests[previous], letter))
        ufes.append(ufe_step(env, ufes[previous], letter))
    index_of = {state: i for i, state in enumerate(domain.logs)}
    registered = 0
    for index, log in enumerate(domain.logs):
        budget.tick()
        problem = forest_wellformed(env, forests[index])
        if problem is not None:
            _note(defects, problem)
        expected = decode_log(log, selected)
        if expected is not None:
            registered += 1
        for name, actual in (("forest", forest_decode(forests[index], selected)),
                             ("ufe", ufe_decode(env, ufes[index], selected))):
            field = _same(expected, actual)
            if field is not None:
                _note(defects, f"{name} {field} mismatch at log {index}")
        if forests[index] != ufe_to_forest(env, ufes[index]):
            _note(defects, f"ufe-to-forest mismatch at log {index}")
        for letter in ("p", "d"):
            successor = index_of[step_log(env, log, letter)]
            if forest_step(env, forests[index], letter) != forests[successor]:
                _note(defects, f"forest successor mismatch at log {index}")
            if ufe_step(env, ufes[index], letter) != ufes[successor]:
                _note(defects, f"ufe successor mismatch at log {index}")
            if expected is None:
                continue
            for kind in ("Carry", "Absorb"):
                command = summary_command(env, expected, kind, letter)
                raw = decode_log(step_log(env, log, letter), selected) if command is not None else None
                if command != raw:
                    _note(defects, f"log continuation mismatch at log {index}")
                forest_next = forest_command(env, forests[index], selected, kind, letter)
                ufe_next = ufe_command(env, ufes[index], selected, kind, letter)
                if command is None:
                    if forest_next is not None or ufe_next is not None:
                        _note(defects, f"continuation enabled only in a representation at log {index}")
                elif (_same(command, forest_decode(forest_next, selected)) is not None or
                      _same(command, ufe_decode(env, ufe_next, selected)) is not None):
                    _note(defects, f"{kind} continuation mismatch at log {index}")
    return {
        "status": "RECOVERED" if not defects else "RECOVERY_DEFECT",
        "paper": "Paper XXXIX",
        "paper_version": "1.0",
        "machine": "singleton-seed single-defect circular",
        "enumeration": "atom-index-identity",
        "ports": list(env.ports),
        "log_states": len(domain.logs),
        "registered_log_states": registered,
        "distinct_causal_states": len(domain.summaries),
        "fields": ["origin", "absorptions", "carrier", "continuations"],
        "minimality": False,
        "forest_to_gamma_injective": "not_claimed",
        "defects": defects,
    }
