# AI interview playground

[![tests](https://github.com/DylanTombs/ai-interview-playground/actions/workflows/tests.yml/badge.svg)](https://github.com/DylanTombs/ai-interview-playground/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.13-3776ab)
![FastAPI](https://img.shields.io/badge/FastAPI-service-009688)
![Claude](https://img.shields.io/badge/graded%20by-Claude%20Opus%205.5-d97757)

A practice gym for **AI-assisted coding interviews**: the round where you're handed an unfamiliar codebase, a
vague or bug-ridden ticket and an AI assistant, and you're scored on how you think, not just whether it compiles.

It has three parts:

1. **A realistic codebase** to work in: an order-fulfilment service (FastAPI, repositories, services, partial
   tests, and the kind of design debt real code has).
2. **Eleven timed scenarios**, each a ticket as you'd get it: bug hunts, ambiguous features, a performance
   problem, a PR to review, contradictory requirements, an incident.
3. **Session tooling and an AI grader**: one command starts a timed session on a clean branch. When you finish,
   Claude scores your diff and self-assessment against a four-axis rubric, with evidence for each score, and
   your progress is tracked over time.

## A session, end to end

```mermaid
flowchart LR
    A[scripts/new_session.sh 10] -->|fresh branch from<br/>scenario/10-...| B[Work the ticket<br/>with an AI assistant]
    B --> C[scripts/end_session.sh]
    C -->|time taken +<br/>self-assessment| D[(sessions/log.md)]
    C -->|diff + spec + rubric<br/>+ answer key| E[Claude grader]
    E -->|1-4 per axis,<br/>evidence, next step| F[(sessions/scores.jsonl)]
    F --> G[python -m practice.progress]
```

Example grader output (made-up session, shown to give the format):

```text
Found the root cause fast and fixed it at both layers, but the narration came after the fact.

  Problem solving  ###.  3/4
      evidence: Wrote down the repro before touching code; named the partner's client as the source.
      next time: Say what you'll do about the bad rows already in the system before you fix the code.
  Code quality     ####  4/4
      evidence: Field(gt=0) at the API and a typed error in reserve_stock, so other callers are covered.
      next time: -
  Verification     ###.  3/4
      evidence: Added a regression test that availability is unchanged after the rejected request.
      next time: Check the AI's suggested boundary (quantity=0) yourself rather than accepting its test list.
  Communication    ##..  2/4
      evidence: The self-assessment explains the fix, but the reasoning while working isn't recorded.
      next time: Narrate the hypothesis before each step, not in a summary at the end.

NOT YET: a pass needs 3+ on every axis.
```

## Scenarios

| # | Ticket | What it practises |
|---|---|---|
| 01 | Stock doesn't come back after a reservation expires | Bug hunt |
| 02 | Partial refunds | Ambiguous feature request |
| 03 | Allocation is slow | Performance, with a benchmark to beat |
| 04 | Paginated inventory listing | Refactor under an interface constraint |
| 05 | Review a colleague's cancel-endpoint PR | Code review |
| 06 | Orders sometimes never get a shipment confirmation | Multi-file trace |
| 07 | Backfill AllocationService tests | Extend with tests |
| 08 | Shorten reservation holds | Contradicting requirements |
| 09 | Duplicate orders from checkout retries | Idempotency and API design under ambiguity |
| 10 | Available stock higher than what's on the shelf | Incident and input validation |
| 11 | Orders stuck in "pending" | Multi-file trace with a red herring |

Each scenario has a `spec.md` (the ticket) and a starting branch `scenario/<id>`. Answer keys stay private.
The grader works with or without them.

## The rubric

Every session is scored 1-4 on four axes ([RUBRIC.md](RUBRIC.md)). A pass is a 3 on all four.

| Axis | A 3 looks like |
|---|---|
| Problem solving | Scoped the problem before prompting; the boundaries of the approach are chosen, not accidental |
| Code quality | Correct, meets the stated target, and every line can be explained |
| Verification | Chose a test case that targets this failure mode, rather than taking the AI's list |
| Communication | Someone could follow the reasoning from the narration alone |

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-practice.txt
ant auth login                       # or set ANTHROPIC_API_KEY, needed for grading only

scripts/new_session.sh 11            # start scenario 11 (any unique prefix works)
# ...work the ticket...
scripts/end_session.sh               # stop the clock, self-assess, optionally grade
python -m practice.progress --chart  # see how you're trending
```

Run the service on its own:

```bash
docker build -t fulfillment . && docker run -p 8000:8000 fulfillment
# or: uvicorn fulfillment.api.app:app --reload
```

[ONBOARDING.md](ONBOARDING.md) is the doc a candidate gets handed with the codebase.
[PRACTICE.md](PRACTICE.md) covers the branch model and tooling in detail.

## Tests

```bash
pytest
```

The service tests cover the models, inventory repository and inventory service. Allocation is left untested
on purpose, because backfilling those tests is scenario 07. The practice tooling is tested with a fake Claude
client, so CI never calls the API.
