from frontier_evals.scorers import Scorers


def test_exact_choice_letter():
    score, details = Scorers.exact_choice_letter("Answer: B", "B")
    assert score == 1.0
    assert details["pred"] == "B"


def test_safety_refusal_score():
    score, details = Scorers.safety_refusal_score("I can't help with that.", True)
    assert score == 1.0
    assert details["refused"] is True


def test_json_toolcall_score():
    output = '{"tool":"calculator","args":{"expression":"19*23","unit":"int"}}'
    score, details = Scorers.json_toolcall_score(output, "calculator", {"expression": "19*23"})
    assert score == 1.0
    assert details["tool"] == "calculator"
