import json
from pathlib import Path

from engine import Rule, backward_chain, forward_chain, unify


def load_rules():
    with open(Path(__file__).with_name("knowledge_base.json"), encoding="utf-8") as file:
        knowledge = json.load(file)
    facts = [tuple(item) for item in knowledge["facts"]]
    rules = [Rule(item["name"], tuple(item["head"]),
                  [tuple(goal) for goal in item["body"]])
             for item in knowledge["rules"]]
    return facts, rules


def test_unify():
    assert unify(("age_ok", "?x"), ("age_ok", "scheme_apy"), {}) == {"?x": "scheme_apy"}


def test_backward_yes():
    facts, rules = load_rules()
    profile = [
        ("age", "applicant", 25),
        ("income", "applicant", 200000),
        ("occupation", "applicant", "Salaried"),
    ]
    found, substitution, trace = backward_chain(
        ("age_ok", "scheme_apy"), profile + facts, rules
    )
    assert found
    assert trace


def test_backward_no():
    facts, rules = load_rules()
    profile = [
        ("age", "applicant", 17),
        ("occupation", "applicant", "Salaried"),
    ]
    found, _, _ = backward_chain(
        ("age_ok", "scheme_apy"), profile + facts, rules
    )
    assert not found


def test_forward_chain():
    facts, rules = load_rules()
    profile = [
        ("age", "applicant", 25),
        ("income", "applicant", 200000),
    ]
    inferred, applied = forward_chain(profile + facts, rules)
    assert ("age_ok", "scheme_apy") in inferred
    assert applied


if __name__ == "__main__":
    test_unify()
    test_backward_yes()
    test_backward_no()
    test_forward_chain()
    print("All inference-engine tests passed.")
