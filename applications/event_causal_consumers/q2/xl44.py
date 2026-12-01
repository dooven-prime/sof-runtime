"""Paper XLIV prefix observer on the existing future-event states.

x is equivalent to y at depth j exactly when their future-event keys agree
and their prefix labels L_j agree. Depth 0 is future-only: its label does
not store the registration origin. No second physical machine is executed.
"""

from itertools import combinations

from .xl43 import (
    FINITE_DOMAIN, distinguish, future_key, graph, registerable, run,
)


def prefix_label(state, j):
    if type(j) is not int or j < 0:
        raise ValueError("prefix depth must be a nonnegative integer")
    if j == 0:
        return ("future-only",)
    if state.origin is None:
        return ("bot",)
    retained = state.chain[:j]
    flag = "short" if len(state.chain) < j else "saturated"
    return (flag, state.origin, retained)


def prefix_key(state, j, ready):
    return (future_key(state, ready), prefix_label(state, j))


def _semantics():
    return {
        "future_events": "each raw letter emits null, one registration, or one selected absorption",
        "registration_and_prefix": ("for j>=1, an unregistered label is bot; a registered label keeps "
                                    "the origin and the first j selected absorptions, marked short when "
                                    "the chain is shorter than j and saturated otherwise"),
        "depth_zero": "future-only; the label does not retain the registration origin",
    }


def _growth():
    return {
        "status": "cited-theorem",
        "paper": "Paper XLIV",
        "paper_version": "1.0",
        "fixed_positive_depth_base": {"value": 4, "source": "Theorem 4.2"},
        "linear_depth_base": {"source": "(1.1)",
                              "statement": "rises with theta for 0<theta<1/3 and equals 9/2 for 1/3<=theta<1"},
        "above_critical_density": {"source": "Corollary 6.4",
                                   "statement": "for fixed theta>1/3 the prefix count over the complete-summary count tends to 1"},
        "critical_window": {"source": "Theorem 6.5",
                            "statement": "around n/3 the ratio tends to Phi(3u/2); at floor(n/3) the limit is 1/2"},
        "not_observer_identity": "equal growth base or a ratio tending to 1 does not make the prefix observer the complete summary",
        "not_computed_from_finite_count": True,
    }


def _same_steps(states, transitions, ready, j):
    seen = {}
    for state in states:
        key = prefix_key(state, j, ready)
        for letter in ("p", "d"):
            following, output = transitions[state, letter]
            signature = (output, prefix_key(following, j, ready))
            if seen.setdefault((key, letter), signature) != signature:
                return False
    return True


def observe_depth(n, j, budget=None):
    if budget is not None:
        budget.tick()
    if n not in FINITE_DOMAIN:
        return {"status": "NOT_ENUMERATED", "paper": "Paper XLIV", "paper_version": "1.0", "n": n, "j": j,
                "reason": "finite check enumerates n=3..5; growth statements remain cited theorems"}
    states, transitions = graph(n, budget)
    ready = registerable(states, transitions)
    representatives = {}
    future_states = {}
    for state in states:
        key = prefix_key(state, j, ready)
        representatives.setdefault(key, state)
        future_states.setdefault(key[0], state)
    certificates = _certificates_from_states(n, representatives, future_states, ready, budget)
    steps_agree = _same_steps(states, transitions, ready, j)
    future_classes = len({future_key(state, ready) for state in states})
    depth_zero_collapses = j != 0 or len(representatives) == future_classes
    complete = steps_agree and certificates is not None and depth_zero_collapses
    return {
        "status": "FINITE_EXACT" if complete else "CHECK_DEFECT",
        "paper": "Paper XLIV",
        "paper_version": "1.0",
        "equation": "equiv_j iff future equivalence and equal L_j",
        "j": j,
        "observation_semantics": _semantics(),
        "finite_state_count": {"n": n, "j": j, "classes": len(representatives),
                               "domain": "generated reachable states", "future_classes": future_classes},
        "asymptotic_growth": _growth(),
        "same_key_successor_and_output": steps_agree,
        "certificates": certificates,
        "changes_q2": False,
        "changes_xxxix": False,
        "changes_xl43_key": False,
    }


def _certificates_from_states(n, representatives, future_states, ready, budget=None):
    by_future = {}
    for key in representatives:
        by_future.setdefault(key[0], []).append(key[1])
    label_pairs = 0
    for labels in by_future.values():
        if len(labels) != len(set(labels)):
            return None
        label_pairs += len(labels) * (len(labels) - 1) // 2
    replayed = 0
    bound = 6 * n - 10
    for left_future, right_future in combinations(future_states, 2):
        if budget is not None:
            budget.tick()
        left, right = future_states[left_future], future_states[right_future]
        found = distinguish(n, left, right, ready)
        if found is None or not found["replayed"] or found["length"] > bound:
            return None
        if run(n, left, found["word"])[1] == run(n, right, found["word"])[1]:
            return None
        replayed += 1
    return {"different_label": "current L_j report", "label_pairs": label_pairs,
            "different_future_key": "replayed Paper XLIII word", "future_key_pairs_replayed": replayed,
            "bound": bound, "bound_applies_to": "future-event keys on the fixed XLIII model, not to prefix labels"}


def observe(n, depths=(0, 1), budget=None):
    records = [observe_depth(n, j, budget) for j in depths]
    status = "FINITE_EXACT" if records and all(item["status"] == "FINITE_EXACT" for item in records) else records[0]["status"] if records else "CHECK_DEFECT"
    return {"status": status, "paper": "Paper XLIV", "paper_version": "1.0", "depths": records,
            "changes_q2": False, "changes_xxxix": False, "changes_xl43_key": False}
