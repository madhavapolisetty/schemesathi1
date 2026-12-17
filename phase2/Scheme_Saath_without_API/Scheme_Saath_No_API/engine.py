from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Rule:
    name: str
    head: tuple
    body: list


def is_variable(value) -> bool:
    return isinstance(value, str) and value.startswith("?")


def apply_substitution(term, substitution):
    if is_variable(term):
        seen = set()
        value = substitution.get(term, term)
        while is_variable(value) and value not in seen:
            seen.add(value)
            if value not in substitution:
                break
            value = substitution[value]
        return value
    if isinstance(term, (tuple, list)):
        converted = [apply_substitution(item, substitution) for item in term]
        return tuple(converted) if isinstance(term, tuple) else converted
    return term


def unify(left, right, substitution=None):
    substitution = dict(substitution or {})
    left = apply_substitution(left, substitution)
    right = apply_substitution(right, substitution)

    if left == right:
        return substitution
    if is_variable(left):
        substitution[left] = right
        return substitution
    if is_variable(right):
        substitution[right] = left
        return substitution
    if isinstance(left, (tuple, list)) and isinstance(right, (tuple, list)):
        if len(left) != len(right):
            return None
        for left_item, right_item in zip(left, right):
            substitution = unify(left_item, right_item, substitution)
            if substitution is None:
                return None
        return substitution
    return None


def _predicate(predicate, facts):
    name = predicate[0]
    if name in ("ge", "gte"):
        if len(predicate) != 3:
            return False
        try:
            return predicate[1] >= predicate[2]
        except TypeError:
            return False
    if name in ("le", "lte"):
        if len(predicate) != 3:
            return False
        try:
            return predicate[1] <= predicate[2]
        except TypeError:
            return False
    if name == "eq":
        return len(predicate) == 3 and predicate[1] == predicate[2]
    if name == "neq":
        return len(predicate) == 3 and predicate[1] != predicate[2]
    if name == "between":
        return len(predicate) == 4 and predicate[1] <= predicate[2] <= predicate[3]
    return any(name == fact[0] for fact in facts if isinstance(fact, (tuple, list)))


def evaluate_predicate(predicate, facts):
    if not isinstance(predicate, (tuple, list)):
        return False
    predicate = tuple(apply_substitution(item, {}) for item in predicate)
    return _predicate(predicate, facts)


def backward_chain(query, facts, rules, substitution=None, trace=None, depth=0):
    substitution = dict(substitution or {})
    trace = trace if trace is not None else []
    query = tuple(apply_substitution(item, substitution) for item in query)

    for fact in facts:
        fact = tuple(fact)
        match = unify(query, fact, substitution)
        if match is not None:
            return True, match, trace + [{"kind": "fact", "clause": fact, "substitution": match.copy()}]

    if query and query[0] in ("ge", "gte", "le", "lte", "eq", "neq", "between"):
        resolved = tuple(apply_substitution(item, substitution) for item in query)
        if evaluate_predicate(resolved, facts):
            return True, substitution, trace + [{"kind": "predicate", "clause": resolved, "substitution": substitution.copy()}]
        return False, substitution, trace + [{"kind": "failure", "clause": resolved, "substitution": substitution.copy()}]

    for rule in rules:
        match = unify(query, rule.head, substitution)
        if match is None:
            continue
        branch_trace = [{"kind": "rule", "rule": rule.name, "clause": rule.head, "substitution": match.copy()}]
        all_match = match
        success = True
        for body_goal in rule.body:
            resolved_goal = tuple(apply_substitution(item, all_match) for item in body_goal)
            ok, all_match, goal_trace = backward_chain(resolved_goal, facts, rules, all_match,
                                                       trace=[], depth=depth + 1)
            branch_trace.extend(goal_trace)
            if not ok:
                success = False
                break
        if success:
            return True, all_match, trace + branch_trace
    return False, substitution, trace + [{"kind": "failure", "clause": query, "substitution": substitution.copy()}]


def forward_chain(facts, rules):
    inferred = {tuple(fact) for fact in facts}
    applied = []
    changed = True
    while changed:
        changed = False
        for rule in rules:
            substitutions = [{}]
            for body_goal in rule.body:
                next_substitutions = []
                for substitution in substitutions:
                    resolved_goal = tuple(apply_substitution(item, substitution) for item in body_goal)
                    if resolved_goal[0] in ("ge", "gte", "le", "lte", "eq", "neq", "between"):
                        resolved = tuple(apply_substitution(item, substitution) for item in resolved_goal)
                        if evaluate_predicate(resolved, tuple(inferred)):
                            next_substitutions.append(substitution)
                        continue
                    for fact in inferred:
                        match = unify(resolved_goal, fact, substitution)
                        if match is not None:
                            next_substitutions.append(match)
                substitutions = next_substitutions
            for substitution in substitutions:
                head = tuple(apply_substitution(item, substitution) for item in rule.head)
                if head not in inferred:
                    inferred.add(head)
                    applied.append((rule.name, head, substitution.copy()))
                    changed = True
    return sorted(inferred, key=lambda item: str(item)), applied


def format_substitution(substitution):
    if not substitution:
        return "{}"
    return "{" + ", ".join(f"{key}/{value}" for key, value in sorted(substitution.items())) + "}"
