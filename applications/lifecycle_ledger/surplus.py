"""Zero all-right surplus selects one literal word for one specified pair.

Paper XLV, Corollary 6.5 applies to complete log (6.1) together with the
full packet at site ``n-1``. The same endpoint reached by another complete
log is a different target. Forgetting the log removes that uniqueness claim.
"""

from collections import deque

from machine import ResourceLimit, letters, placement_from_key, placement_key, seed, step


def all_right_log(n):
    return tuple(
        ("d", 0, 1, tuple(range(index)), (index,), 0, tuple(range(index + 1)))
        for index in range(1, n)
    )


def all_right_word(n):
    stages = "".join("p" * (n - stage) + "d" + "pd" * stage for stage in range(1, n - 1))
    return "d" + stages + "p" * (n - 1)


def minimum_length(n):
    return 3 * n * (n - 1) // 2 - 1


def _search(n, expected_log, state_limit):
    rotation, collapse = letters(n)
    images = {"p": rotation, "d": collapse}
    start_key = placement_key(seed(n))
    target_key = placement_key({n - 1: frozenset(range(n))})
    start = (start_key, 0)
    goal_index = 0 if expected_log is None else len(expected_log)
    goal = (target_key, goal_index)
    pending = deque([start])
    distance = {start: 0}
    ways = {start: 1}
    parent = {}
    while pending:
        if len(distance) > state_limit:
            raise ResourceLimit("state")
        state = pending.popleft()
        if state == goal:
            word = []
            cursor = goal
            while cursor != start:
                cursor, letter = parent[cursor]
                word.append(letter)
            return "".join(reversed(word)), distance[goal], ways[goal]
        key, index = state
        part = placement_from_key(key)
        for letter in ("p", "d"):
            successor, event = step(part, images[letter], letter)
            next_index = index
            if expected_log is not None and event is not None:
                if index == len(expected_log) or event != expected_log[index]:
                    continue
                next_index += 1
            nxt = (placement_key(successor), next_index)
            nxt_distance = distance[state] + 1
            if nxt not in distance:
                if len(distance) >= state_limit:
                    raise ResourceLimit("state")
                distance[nxt] = nxt_distance
                ways[nxt] = ways[state]
                parent[nxt] = (state, letter)
                pending.append(nxt)
            elif distance[nxt] == nxt_distance:
                ways[nxt] += ways[state]
    raise RuntimeError("target")


def specified_pair(n, state_limit):
    if type(n) is not int or n not in (3, 4):
        raise ValueError("domain")
    log = all_right_log(n)
    word, length, count = _search(n, log, state_limit)
    endpoint_word, endpoint_length, endpoint_count = _search(n, None, state_limit)
    minimum = minimum_length(n)
    unique = word == all_right_word(n) and length == minimum and count == 1
    return {
        "status": "UNIQUE_LITERAL_WORD" if unique else "CHECK_DEFECT",
        "observation_contract": "specified-complete-log-and-literal-endpoint",
        "paper": "Paper XLV",
        "paper_version": "1.0",
        "theorem": "Corollary 6.5",
        "complete_log": log,
        "endpoint_site": n - 1,
        "word": word,
        "length": length,
        "shortest_word_count": count,
        "surplus": length - minimum,
        "uniqueness_applies_to": "this complete log and this literal endpoint",
        "endpoint_only": {
            "observation_contract": "literal-endpoint-only",
            "word": endpoint_word,
            "length": endpoint_length,
            "shortest_word_count": endpoint_count,
            "uniqueness_claimed": False,
        },
        "scope": "finite-exhaustive-shortest-path" if unique else "finite-check-defect",
    }
