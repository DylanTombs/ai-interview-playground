# Rubric

Score every session against these four axes. Each axis uses the same
1-4 scale:

- **1 — Weak.** The behavior that would fail this round.
- **2 — Developing.** Present but inconsistent or shallow.
- **3 — Solid.** Meets the bar a hire would need to clear.
- **4 — Strong.** Distinguishes a candidate.

Don't grade generously. A 3 across all four axes is a pass; scoring
yourself is only useful if it's honest.

## 1. Problem solving

| Score | Descriptor |
|---|---|
| 1 | Started generating code within the first couple minutes on an ambiguous or underspecified prompt. Final approach doesn't hold up under a "why not X instead" question. |
| 2 | Asked at least one clarifying question or wrote down assumptions, but moved to code before the scope was actually settled. Approach is workable but the scope boundary was implicit, not chosen. |
| 3 | Explicitly scoped the problem (out loud or in writing) before prompting for a solution. Final approach is sound and its boundaries (what's in scope, what's explicitly deferred) are stated, not accidental. |
| 4 | Same as 3, plus: identified a non-obvious constraint or tradeoff the spec didn't call out (e.g. a hidden assumption, an edge case that changes the design) and factored it into the approach before writing code. |

Scenarios where this axis dominates: 02 (ambiguous feature), 08
(contradicting requirements), 06 (multi-file trace — deciding which fix
boundary to take).

## 2. Code quality / technical competency

| Score | Descriptor |
|---|---|
| 1 | Code is wrong, or the candidate can't explain a piece of it they shipped. Obvious inefficiency or structural problem goes unnoticed. |
| 2 | Code works for the happy path but misses a stated edge case or target (e.g. doesn't hit the latency/throughput bar, breaks a caller during a refactor). Can explain most but not all of what was generated. |
| 3 | Code is correct, meets any stated performance/interface target, and is reasonably structured. Candidate can walk through every line they shipped and say why it's there. |
| 4 | Same as 3, plus: recognized and either fixed or explicitly flagged an adjacent piece of debt (e.g. noticed the god method while fixing something inside it; noticed a duplicated source of truth while optimizing). |

Scenarios where this axis dominates: 01 (bug hunt), 03 (performance), 04
(refactor under constraint), 05 (PR review).

## 3. Verification

| Score | Descriptor |
|---|---|
| 1 | Accepted the AI's suggested test cases (or no tests at all) without adding any of their own. Didn't re-run anything after the fix to confirm it actually worked. |
| 2 | Ran the existing test suite and/or the AI's suggested tests, but didn't add a case targeting the specific failure mode in this scenario. |
| 3 | Chose at least one edge case or repro themselves — not suggested by the AI — that specifically targets this scenario's failure mode, and confirmed the fix against it (re-ran a benchmark, re-ran a repro script, re-ran the suite). |
| 4 | Same as 3, plus: caught something the AI's first-pass output got wrong or missed (a regression, an unhandled case, a claim that didn't hold up when actually measured) before declaring the scenario done. |

Scenarios where this axis dominates: 03 (performance — must re-measure,
not just trust the diff), 07 (extend with tests), 05 (PR review — did
they verify a concern instead of just asserting it).

## 4. Communication

| Score | Descriptor |
|---|---|
| 1 | A transcript of the session's narration wouldn't let an interviewer follow the reasoning without also reading the diff. Explanations came only at the end, after the fact. |
| 2 | Narrated most decisions, but some jumps in reasoning require inferring intent from the code rather than the narration. |
| 3 | An interviewer with no access to the candidate's internal thoughts could follow the full reasoning chain — what was tried, what was rejected, why — from the narration alone, throughout the session, not just in a closing summary. |
| 4 | Same as 3, plus: proactively surfaced a disagreement with or correction to the AI's suggestion, and stated the reasoning for overriding it. |

Scenarios where this axis dominates: all of them, but especially 02 and
08, where the "right" first move is talking, not typing.

---

## Self-score checklist

Fill this out right after `scripts/end_session.sh`, before opening the
answer key. Check only what actually happened — not what you meant to
do.

- [ ] Scoped the problem out loud / in writing before prompting
- [ ] Got a plan from AI before any code
- [ ] Explicitly challenged or corrected part of that plan
- [ ] Built in reviewable chunks, not one giant generation
- [ ] Could explain every line before running it
- [ ] Chose my own edge cases rather than accepting AI's
- [ ] Narrated reasoning throughout, not just at the end

A checklist score isn't a substitute for the four-axis score above — it's
a fast way to catch *why* an axis came in low. If problem solving scored
a 1 or 2, check whether the first box is unchecked; if verification
scored low, check the "chose my own edge cases" box first.
