"""Paper XLIII future-event quotient for one fixed circular model.

The model is n>=3, identity singleton seed, d(1)=0 with every other site
fixed, ordered ports (0,1), and selected pair F={0,1}. Theorem 6.1 supplies
the quotient key. Theorem 6.2 supplies the 6n-10 distinguishing bound.
A finite check replays every accepted word. It does not prove the all-n
theorem and it does not decide a Q2 consumer.
"""

from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations
from math import comb


LETTERS = ("p", "d")
SELECTED = frozenset((0, 1))
FINITE_DOMAIN = (3, 4, 5)


@dataclass(frozen=True)
class Fusion:
    left: tuple
    right: tuple
    letter: str = "d"
    ports: tuple = (0, 1)
    target: int = 0


@dataclass(frozen=True)
class State:
    sites: tuple
    origin: Fusion | None = None
    chain: tuple = ()


def applies(env, selected):
    n = env.n
    defect = tuple(0 if q == 1 else q for q in range(n))
    return (n >= 3 and env.seed == tuple(range(n)) and env.defect == defect
            and tuple(env.ports) == (0, 1) and selected == SELECTED)


def seed(n):
    if type(n) is not int or n < 3:
        raise ValueError("XLIII finite model requires n>=3")
    return State(tuple(range(n)))


def packets(sites):
    return tuple((site, tuple(atom for atom, current in enumerate(sites) if current == site))
                 for site in sorted(set(sites)))


def step(n, state, letter):
    if letter not in LETTERS or len(state.sites) != n:
        raise ValueError("invalid raw letter or state size")
    if letter == "p":
        moved = State(tuple((site + 1) % n for site in state.sites), state.origin, state.chain)
        return moved, None
    left = tuple(atom for atom, site in enumerate(state.sites) if site == 0)
    right = tuple(atom for atom, site in enumerate(state.sites) if site == 1)
    sites = tuple(0 if site == 1 else site for site in state.sites)
    fusion = Fusion(left, right) if left and right else None
    origin, chain, output = state.origin, state.chain, None
    if fusion is not None:
        fresh = frozenset(left + right)
        if origin is None and fresh == SELECTED:
            origin, output = fusion, ("registration", fusion)
        elif origin is not None and (SELECTED <= frozenset(left) or SELECTED <= frozenset(right)):
            chain = chain + (fusion,)
            output = ("absorption", fusion)
    return State(sites, origin, chain), output


def run(n, state, word):
    outputs = []
    for letter in word:
        state, output = step(n, state, letter)
        outputs.append(output)
    return state, tuple(outputs)


def graph(n, budget=None):
    start = seed(n)
    states = [start]
    index = {start: 0}
    transitions = {}
    queue = deque((start,))
    while queue:
        if budget is not None:
            budget.tick()
        state = queue.popleft()
        for letter in LETTERS:
            if budget is not None:
                budget.tick()
            following, output = step(n, state, letter)
            transitions[state, letter] = (following, output)
            if following not in index:
                index[following] = len(states)
                states.append(following)
                queue.append(following)
    return tuple(states), transitions


def registerable(states, transitions):
    reverse = defaultdict(list)
    sources = []
    for state in states:
        if state.origin is not None:
            continue
        for letter in LETTERS:
            following, output = transitions[state, letter]
            if output is not None and output[0] == "registration":
                sources.append(state)
            elif following.origin is None:
                reverse[following].append(state)
    reached = set(sources)
    queue = deque(sources)
    while queue:
        for previous in reverse[queue.popleft()]:
            if previous not in reached:
                reached.add(previous)
                queue.append(previous)
    return reached


def nonterminal(state):
    return state.origin is not None and len(set(state.sites)) > 1


def future_key(state, ready):
    """Theorem 6.1 key. Placement is P_x; origin and chain are not part of it."""
    if state in ready:
        return ("Pre", packets(state.sites))
    if nonterminal(state):
        return ("Reg", packets(state.sites))
    return ("Sink",)


def _ids(signatures, states):
    names = {}
    return {state: names.setdefault(signatures[state], len(names)) for state in states}


def future_congruence(states, transitions, budget=None):
    blocks = {state: 0 for state in states}
    while True:
        signatures = {}
        for state in states:
            if budget is not None:
                budget.tick()
            edges = tuple((transitions[state, letter][1], blocks[transitions[state, letter][0]])
                          for letter in LETTERS)
            signatures[state] = edges
        refined = _ids(signatures, states)
        if refined == blocks:
            return refined
        blocks = refined


def keys_match_congruence(states, blocks, ready):
    key_to_block, block_to_key = {}, {}
    for state in states:
        key, block = future_key(state, ready), blocks[state]
        if key_to_block.setdefault(key, block) != block:
            return False
        if block_to_key.setdefault(block, key) != key:
            return False
    return True


def same_key_steps(states, transitions, ready):
    seen = {}
    for state in states:
        key = future_key(state, ready)
        for letter in LETTERS:
            following, output = transitions[state, letter]
            signature = (output, future_key(following, ready))
            if seen.setdefault((key, letter), signature) != signature:
                return False
    return True


def gap(n, state):
    return (state.sites[1] - state.sites[0]) % n


def word_w(n, q):
    return "p" * ((-q) % n) + "d" + "pd" * (n - 2)


def word_v(n, state):
    if state.origin is not None or not 1 <= gap(n, state) <= n - 2:
        raise ValueError("V requires a registerable pre-registration state")
    return "p" * ((1 - state.sites[1]) % n) + "dp" * (gap(n, state) - 1) + "d"


def distinguish(n, left, right, ready):
    """Replay a Theorem 6.2 word. A different key is not itself a word."""
    left_key, right_key = future_key(left, ready)[0], future_key(right, ready)[0]
    if left_key == "Pre" or right_key == "Pre":
        if left_key != "Pre" or (right_key == "Pre" and gap(n, right) < gap(n, left)):
            left, right = right, left
        candidates = [word_v(n, left)]
        if run(n, left, candidates[0])[1] == run(n, right, candidates[0])[1]:
            if future_key(right, ready)[0] != "Pre":
                return None
            candidates = [candidates[0] + word_w(n, q) for q in range(n)]
    else:
        candidates = [word_w(n, q) for q in range(n)]
    bound = 6 * n - 10
    for word in candidates:
        if len(word) > bound:
            continue
        if run(n, left, word)[1] != run(n, right, word)[1]:
            return {"word": word, "length": len(word), "bound": bound, "replayed": True}
    return None


def _counts(n):
    registerable_count = n * comb(2 * n - 4, n - 3)
    placements = n * sum((n - 1 - k) * comb(n + k - 2, k) for k in range(1, n - 1))
    return registerable_count, placements, 1 + registerable_count + placements


def observe(n, budget=None):
    if budget is not None:
        budget.tick()
    if n not in FINITE_DOMAIN:
        return {"status": "NOT_ENUMERATED", "paper": "Paper XLIII", "paper_version": "1.0",
                "theorems": ["6.1", "6.2"], "n": n,
                "reason": "finite check enumerates n=3..5; all-n correctness remains the theorem"}
    states, transitions = graph(n, budget)
    ready = registerable(states, transitions)
    keys_agree = keys_match_congruence(states, future_congruence(states, transitions, budget), ready)
    steps_agree = same_key_steps(states, transitions, ready)
    representatives = {}
    for state in states:
        representatives.setdefault(future_key(state, ready), state)
    bound = 6 * n - 10
    separated = 0
    max_length = 0
    for left, right in combinations(representatives.values(), 2):
        if budget is not None:
            budget.tick()
        found = distinguish(n, left, right, ready)
        if found is None:
            separated = None
            break
        separated += 1
        max_length = max(max_length, found["length"])
    expected_ready, expected_placements, expected_classes = _counts(n)
    actual_placements = len({state.sites for state in states if nonterminal(state)})
    counts_agree = (len(ready), actual_placements, len(representatives)) == (
        expected_ready, expected_placements, expected_classes)
    singleton_criterion = all(
        (state in ready) == (any(block == (0,) for _site, block in packets(state.sites)) and
                             any(block == (1,) for _site, block in packets(state.sites)))
        for state in states if state.origin is None)
    complete = keys_agree and steps_agree and counts_agree and singleton_criterion and separated is not None
    return {
        "status": "FINITE_EXACT" if complete else "CHECK_DEFECT",
        "paper": "Paper XLIII",
        "paper_version": "1.0",
        "theorems": ["6.1", "6.2"],
        "model": {"n": n, "seed": "identity", "defect": "d(1)=0", "ports": [0, 1],
                  "selected": [0, 1], "observer": "future-event"},
        "all_n": "theorem",
        "states": len(states),
        "classes": len(representatives),
        "keys_match_future_congruence": keys_agree,
        "same_key_successor_and_output": steps_agree,
        "distinguished_pairs": separated,
        "max_word_length": max_length,
        "bound": bound,
        "bound_applies_to": "this fixed future-event model, not an arbitrary Q2 consumer",
        "counts_match_theorem": counts_agree,
        "registerable_singleton_criterion": singleton_criterion,
    }
