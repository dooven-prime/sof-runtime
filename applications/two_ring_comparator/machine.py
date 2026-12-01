"""Guarded two-ring machine used to replay published words.

``p`` on a layer moves the packet at site ``q`` to site ``q+1``. ``d`` sends
site 1 to site 0 and fuses the two packets when both are occupied. ``v``
moves the whole lower packet at site 0 onto an empty upper site 0. This
module does not search for a short word.
"""


class QueryError(ValueError):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def seed(n):
    if type(n) is not int or n < 3:
        raise QueryError("n")
    lower = tuple((atom,) for atom in range(n))
    upper = tuple(() for _ in range(n))
    return (lower, upper)


def _occupied(layers):
    atoms = [atom for layer in layers for packet in layer for atom in packet]
    if sorted(atoms) != list(range(len(layers[0]))) or len(atoms) != len(set(atoms)):
        raise QueryError("placement")
    if any(packet and packet != tuple(sorted(packet)) for layer in layers for packet in layer):
        raise QueryError("placement")


def step(state, action):
    kind, layer = action
    lower, upper = [list(state[0]), list(state[1])]
    layers = (lower, upper)
    if kind == "p":
        if layer not in (0, 1):
            raise QueryError("word")
        old = layers[layer]
        layers[layer][:] = [old[-1], *old[:-1]]
    elif kind == "d":
        if layer not in (0, 1):
            raise QueryError("word")
        old = layers[layer]
        left, right = old[0], old[1]
        if left and right:
            old[0], old[1] = tuple(sorted((*left, *right))), ()
        elif right:
            old[0], old[1] = right, ()
    elif kind == "v" and layer is None:
        if not lower[0] or upper[0]:
            raise QueryError("word")
        upper[0], lower[0] = lower[0], ()
    else:
        raise QueryError("word")
    result = (tuple(lower), tuple(upper))
    _occupied(result)
    return result


def replay(n, word):
    state = seed(n)
    for action in word:
        state = step(state, action)
    return state


def partition_of(state):
    blocks = [packet for layer in state for packet in layer if packet]
    return tuple(sorted(blocks, key=lambda block: (block[0], len(block), block)))


def json_ready(value):
    if isinstance(value, tuple):
        return [json_ready(item) for item in value]
    if isinstance(value, list):
        return [json_ready(item) for item in value]
    if isinstance(value, dict):
        return {key: json_ready(item) for key, item in value.items()}
    return value
