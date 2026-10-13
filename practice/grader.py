"""Grade a practice session against RUBRIC.md with Claude.

Usage (normally called by scripts/end_session.sh):
    python -m practice.grader --scenario 01-phantom-availability --branch practice/01-... \
        --minutes 41 --notes-file notes.txt

Needs credentials: `ant auth login` (or set ANTHROPIC_API_KEY).
Scores are appended to sessions/scores.jsonl (git-ignored).
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
SCORES = ROOT / "sessions" / "scores.jsonl"
MODEL = "claude-opus-5-5"
FALLBACK_BETA = "server-side-fallback-2026-07-01"
MAX_TOKENS = 16000
MAX_DIFF_CHARS = 200_000
PASS_SCORE = 3
AXES = ("Problem solving", "Code quality", "Verification", "Communication")

SYSTEM = """You are a senior engineer who runs AI-assisted coding interviews. You grade one practice \
session against the rubric you are given. Be honest and specific: a 3 is a hire bar, not a default, and \
generous grading makes the practice useless. Base every score on evidence in the diff and the candidate's \
self-assessment; when the evidence for an axis is thin, say so and score conservatively. For each axis, \
quote or point to the concrete evidence, and give one change that would have raised the score."""


class AxisScore(BaseModel):
    axis: Literal[AXES]
    score: int = Field(ge=1, le=4)
    evidence: str
    improve: str


class Grade(BaseModel):
    axes: list[AxisScore]
    headline: str = Field(description="One sentence verdict on the session")

    @property
    def passed(self):
        return all(a.score >= PASS_SCORE for a in self.axes)

    def scores(self):
        return {a.axis: a.score for a in self.axes}


def section(tag, text):
    return f"<{tag}>\n{text}\n</{tag}>"


def build_prompt(scenario, spec, rubric, diff, notes, answer_key, minutes):
    """(system, user) prompt for one session. Pure, so it's testable."""
    parts = [
        f"Scenario {scenario}, finished in {minutes} minutes.",
        section("spec", spec),
        section("rubric", rubric),
        section("diff", diff.strip() or "(no code changes)"),
        section("self_assessment", notes.strip() or "(none given)"),
    ]
    if answer_key:
        parts.append(section("answer_key", answer_key))
    else:
        parts.append("There is no answer key for this scenario; judge the solution on its merits.")
    parts.append("Score all four rubric axes.")
    return SYSTEM, "\n\n".join(parts)


def grade_session(client, **session):
    system, user = build_prompt(**session)
    response = client.beta.messages.parse(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        betas=[FALLBACK_BETA],
        fallbacks="default",
        output_config={"effort": "high"},
        system=system,
        messages=[{"role": "user", "content": user}],
        output_format=Grade,
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("The model declined to grade this session.")
    if response.parsed_output is None:
        raise RuntimeError(f"No grade returned (stop reason: {response.stop_reason}).")
    return response.parsed_output


def record(path, scenario, grade, minutes, when=None):
    """Append one session's scores as a JSON line."""
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {"when": when or datetime.now().isoformat(timespec="minutes"), "scenario": scenario,
           "minutes": minutes, "scores": grade.scores(), "passed": grade.passed, "headline": grade.headline}
    with path.open("a") as f:
        f.write(json.dumps(row) + "\n")


def git_diff(scenario, branch):
    base = f"scenario/{scenario}"
    result = subprocess.run(["git", "diff", f"{base}...{branch}"], cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"Could not diff {base}...{branch}: {result.stderr.strip()}")
    if len(result.stdout) > MAX_DIFF_CHARS:
        sys.exit(f"The diff is {len(result.stdout):,} characters; too large to grade in one go.")
    return result.stdout


def read_optional(path):
    return path.read_text() if path.exists() else None


def print_grade(grade):
    print(f"\n{grade.headline}\n")
    for a in grade.axes:
        print(f"  {a.axis:<16} {'#' * a.score}{'.' * (4 - a.score)}  {a.score}/4")
        print(f"      evidence: {a.evidence}")
        print(f"      next time: {a.improve}")
    print(f"\n{'PASS' if grade.passed else 'NOT YET'}: a pass needs {PASS_SCORE}+ on every axis.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scenario", required=True)
    p.add_argument("--branch", required=True, help="the practice branch to grade")
    p.add_argument("--minutes", type=int, default=0)
    p.add_argument("--notes-file", type=Path)
    args = p.parse_args()
    folder = ROOT / "scenarios" / args.scenario
    if not folder.is_dir():
        sys.exit(f"No scenario folder {folder}.")
    import anthropic  # only needed when actually grading

    session = dict(
        scenario=args.scenario, spec=(folder / "spec.md").read_text(), rubric=(ROOT / "RUBRIC.md").read_text(),
        diff=git_diff(args.scenario, args.branch), notes=args.notes_file.read_text() if args.notes_file else "",
        answer_key=read_optional(folder / "answer_key.md"), minutes=args.minutes,
    )
    try:
        grade = grade_session(anthropic.Anthropic(), **session)
    except anthropic.AuthenticationError:
        sys.exit("Not signed in: run `ant auth login` (or set ANTHROPIC_API_KEY).")
    except anthropic.RateLimitError:
        sys.exit("Rate limited after retries; try again in a minute.")
    except anthropic.APIConnectionError:
        sys.exit("Couldn't reach the API; check your connection.")
    except anthropic.APIStatusError as err:
        sys.exit(f"API error {err.status_code}: {err.message}")
    except RuntimeError as err:
        sys.exit(str(err))
    print_grade(grade)
    record(SCORES, args.scenario, grade, args.minutes)
    print(f"Saved to {SCORES.relative_to(ROOT)}. See trends with: python -m practice.progress")


if __name__ == "__main__":
    main()
