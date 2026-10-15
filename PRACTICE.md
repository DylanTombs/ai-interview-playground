# Practice playground — how this repo works

This repo simulates an AI-assisted coding interview round: an existing
codebase, an ambiguous or bug-laden task, and a time box. `ONBOARDING.md` is
the in-universe artifact — the onboarding doc you'd
actually be handed — and deliberately says nothing about the design debt
or scenario mechanics below. Everything in this file is meta.

## One-time setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-practice.txt
```

## Running a session

```bash
scripts/new_session.sh <scenario_id>
```

`<scenario_id>` can be a full directory name (`01-phantom-availability`)
or any unambiguous prefix (`01`, `phantom`). This:

1. Refuses to run if you have uncommitted changes or a session already
   in progress (`.session_state`).
2. Checks out the scenario's starting branch (`scenario/<id>`) and creates
   a fresh, disposable practice branch on top of it
   (`practice/<id>-<timestamp>`).
3. Copies that scenario's prompt to `SCENARIO.md` at the repo root
   (untracked — see `.gitignore`) and opens it in `$EDITOR` if set.
4. Starts the timer (`.session_state`, untracked).

Work the scenario for its suggested time box, narrating your reasoning as
you go (see `RUBRIC.md`) — treat the AI assistant as you would in the real
round: get a plan before code, review its output in chunks, choose your
own test cases.

**Do not open `scenarios/<id>/answer_key.md` until you're done.**

When you're finished (or time's up):

```bash
scripts/end_session.sh
```

This stops the timer, prompts for a pasted self-assessment, and appends a
structured entry to `sessions/log.md`. Then open the answer key and score
yourself against `RUBRIC.md`.

## Scenario bank

Eleven independent scenarios live under `scenarios/`, one per practice
category:

| ID | Category |
|---|---|
| `01-phantom-availability` | Bug hunt |
| `02-partial-refunds` | Ambiguous feature request |
| `03-allocation-latency` | Performance problem |
| `04-paginated-inventory` | Refactor under constraint |
| `05-cancel-endpoint-review` | Code review of a colleague's PR |
| `06-split-warehouse-shipment` | Multi-file trace |
| `07-allocation-service-tests` | Extend with tests |
| `08-reservation-ttl-conflict` | Contradicting requirements |
| `09-idempotent-order-retries` | API design under ambiguity |
| `10-stock-appears-from-nowhere` | Incident / input validation |
| `11-order-stuck-pending` | Multi-file trace with a red herring |

Each has `spec.md` (the prompt, exactly as you'd receive it) and
`answer_key.md` (root cause, strong solution, and the trap/key decision
point — off limits until you're done). Answer keys are git-ignored so
they never land in the public repo: keep your own copies locally, or
grade without them (the grader judges on the rubric alone). `03` also ships a benchmark
script; `05` ships the PR diff under review.

## Repo/branch model

- `main` holds the base codebase plus all scenario docs/tooling.
- `base-v1` tags the original base-codebase commit, before any scenario
  content existed.
- `scenario/<id>` branches hold each scenario's starting code state.
  Seven of the eight are identical to the base code (the bug/gap is
  either already present or the task doesn't require a code change to set
  up); `05-cancel-endpoint-review` has one extra commit adding the flawed
  cancel endpoint under review.
- `practice/<id>-<timestamp>` branches are created per session by
  `new_session.sh` and are yours to commit freely on — diff one against
  its `scenario/<id>` parent to see exactly what you changed.

## AI grading

`end_session.sh` offers to grade the session with Claude. It sends the
scenario spec, `RUBRIC.md`, your diff against `scenario/<id>`, your
self-assessment and (if present locally) the answer key, and gets back a
1-4 score per rubric axis with the evidence for it and one thing to do
differently. Scores append to `sessions/scores.jsonl` (git-ignored).

Needs credentials once: `ant auth login` (or set `ANTHROPIC_API_KEY`).
Run it by hand with `python -m practice.grader --help`.

## Tracking progress

`python -m practice.progress` prints your average and first-to-last
trend per axis; add `--chart` for `sessions/progress.png`.


`sessions/log.md` accumulates every session. Skim it periodically for
trends: are you scoping faster over time? still over-trusting first-pass
AI output? narrating throughout or only at the end?
