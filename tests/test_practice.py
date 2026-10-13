"""Tests for the practice tooling: AI grading (with a fake client) and progress tracking."""
import json
from types import SimpleNamespace

import pytest

from practice.grader import AXES, AxisScore, Grade, build_prompt, grade_session, record
from practice.progress import load_scores, summarise


def make_grade(scores=(3, 2, 3, 4)):
    return Grade(
        axes=[AxisScore(axis=a, score=s, evidence=f"evidence {a}", improve=f"improve {a}") for a, s in zip(AXES, scores)],
        headline="Solid fix, thin verification.",
    )


class FakeMessages:
    def __init__(self, grade, stop_reason="end_turn"):
        self.grade, self.stop_reason, self.calls = grade, stop_reason, []

    def parse(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(parsed_output=self.grade, stop_reason=self.stop_reason, stop_details=None)


def fake_client(grade=None, stop_reason="end_turn"):
    messages = FakeMessages(grade or make_grade(), stop_reason)
    return SimpleNamespace(beta=SimpleNamespace(messages=messages)), messages


SESSION = dict(scenario="01-phantom-availability", spec="SPEC TEXT", rubric="RUBRIC TEXT",
               diff="+ fixed line", notes="I scoped first", answer_key="ROOT CAUSE", minutes=41)


def test_prompt_contains_every_input_in_tagged_sections():
    system, user = build_prompt(**SESSION)
    for tag, text in [("spec", "SPEC TEXT"), ("rubric", "RUBRIC TEXT"), ("diff", "+ fixed line"),
                      ("self_assessment", "I scoped first"), ("answer_key", "ROOT CAUSE")]:
        assert f"<{tag}>\n{text}\n</{tag}>" in user
    assert "41 minutes" in user
    assert "honest" in system.lower()


def test_prompt_without_answer_key_says_so():
    _, user = build_prompt(**{**SESSION, "answer_key": None})
    assert "<answer_key>" not in user
    assert "no answer key" in user.lower()


def test_prompt_flags_empty_diff():
    _, user = build_prompt(**{**SESSION, "diff": ""})
    assert "(no code changes)" in user


def test_grade_session_calls_model_with_schema_and_fallbacks():
    client, messages = fake_client()
    grade = grade_session(client, **SESSION)
    assert grade.headline.startswith("Solid")
    call = messages.calls[0]
    assert call["model"] == "claude-opus-5-5"
    assert call["output_format"] is Grade
    assert call["fallbacks"] == "default"


def test_grade_session_raises_on_refusal():
    client, _ = fake_client(stop_reason="refusal")
    with pytest.raises(RuntimeError, match="declined"):
        grade_session(client, **SESSION)


def test_grade_rejects_out_of_range_scores():
    with pytest.raises(ValueError):
        AxisScore(axis="Verification", score=5, evidence="", improve="")


def test_grade_pass_needs_three_on_every_axis():
    assert make_grade((3, 3, 3, 4)).passed
    assert not make_grade((3, 2, 4, 4)).passed


def test_record_appends_json_lines(tmp_path):
    path = tmp_path / "scores.jsonl"
    record(path, "01-phantom-availability", make_grade(), minutes=41, when="2026-12-05T10:00")
    record(path, "02-partial-refunds", make_grade((4, 4, 4, 4)), minutes=30, when="2026-12-06T10:00")
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert [r["scenario"] for r in rows] == ["01-phantom-availability", "02-partial-refunds"]
    assert rows[1]["scores"]["Verification"] == 4


def test_summarise_averages_per_axis_and_counts_passes(tmp_path):
    path = tmp_path / "scores.jsonl"
    record(path, "01", make_grade((2, 2, 2, 2)), minutes=50, when="2026-12-01T10:00")
    record(path, "02", make_grade((4, 4, 4, 4)), minutes=30, when="2026-12-02T10:00")
    summary = summarise(load_scores(path))
    assert summary["sessions"] == 2
    assert summary["passed"] == 1
    assert summary["average"]["Problem solving"] == pytest.approx(3.0)
    assert summary["trend"]["Communication"] == pytest.approx(2.0)  # last minus first


def test_load_scores_missing_file_is_empty(tmp_path):
    assert load_scores(tmp_path / "nope.jsonl") == []
