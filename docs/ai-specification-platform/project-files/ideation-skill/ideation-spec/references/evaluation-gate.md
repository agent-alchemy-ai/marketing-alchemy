# Ideation gate (ideation-gate/v1)

The idea must be shown to be **valid** (the problem is real and understood) and **valuable** (solving it is worth it for named actors and for the business) before any requirements, design or build work starts. The gate produces a recommendation. A named human makes the decision.

## Dimensions

Score each 0 to 5 with a one-sentence rationale and the evidence IDs it rests on. Scores without rationale are invalid.

| Dimension | Weight | 0-1 | 3 | 5 |
|---|---|---|---|---|
| **problem_validity** | 18% | Problem asserted, no evidence | Some evidence, partly assumption | Multiple independent sources (data plus qualitative) |
| **value** | 18% | No clear benefit to any actor or the business | Benefit stated, partly quantified | Quantified benefit for primary actor and a business outcome |
| **actor_clarity** | 10% | "Users" | Primary actor with jobs and pains | All actor types incl. negative and approver, value prop for each primary/secondary |
| **differentiation** | 10% | Indistinguishable from alternatives, no reason given | Better on some needs, or parity justified | Clearly better than do-nothing and alternatives on the most severe pains |
| **viability** | 12% | Conflicts with business model, law or strategy | Plausible, untested business case | Fits strategy, funding, regulation; stakeholders aligned |
| **feasibility_signal** | 8% | Known to be impossible within constraints | No known blocker, unexplored | Comparable things exist; constraints compatible (no design implied) |
| **risk_posture** | 8% | High-impact risks unmitigated, sensitive data unaddressed | Risks named with partial mitigation | Risks named, mitigated or accepted by an owner |
| **strategic_fit** | 8% | Off-strategy | Neutral | Directly advances a stated goal; good why-now |
| **spec_quality** | 8% | Placeholders, contradictions, how leakage | Mostly complete | Complete, traceable IDs, measurable criteria, exclusions, no how |

Weights live in `scripts/ideation.py` (`WEIGHTS`). A team may tune them; record the change in the gate version.

`feasibility_signal` is not a design review. It asks only whether anything known makes the idea impossible inside its constraints and appetite. The how is still deferred.

## Hard gates

All must pass for `go` or `go-with-conditions`. The script computes them:

| Hard gate | Passes when |
|---|---|
| problem_evidenced | At least one evidence item is not an assumption |
| primary_actor_with_value_prop | A primary actor exists and has a value proposition |
| measurable_success_criteria | Every success criterion has a measure and a threshold |
| exclusions_stated | At least one non-goal |
| no_blocking_open_questions | No open question with `blocking: true` |
| no_blocking_open_terms | No glossary term has an open cell marked `blocking: true` (a word whose answers contradict another statement) |
| every_capability_serves_a_why | Every capability (except wont) names an outcome it serves; otherwise the plan over-executes |
| every_outcome_has_a_capability | Every outcome has a must or should capability; otherwise the plan under-executes |
| boundaries_reasoned_and_human_decided | Every inclusion and exclusion has `because`, `refs` to defined ids and `decided_by` a human; every term answer that moves scope names its INC-*/EXC-* |
| accountable_owner | `metadata.owner.name` is set |
| no_how_leakage | The how-leak linter finds nothing in the W sections |
| critical_dimensions_at_least_3 | problem_validity and value each score 3 or more |

## Recommendation logic

1. problem_validity or value scores 0 or 1: **no-go**.
2. Any hard gate fails: **revise**.
3. Weighted score at least 75: **go**.
4. 60 to 74.9: **go-with-conditions**. Conditions list every dimension scoring 3 or less.
5. 40 to 59.9: **revise**.
6. Below 40: **no-go**.

For every other recommendation, conditions list each dimension scoring 2 or less and each failed hard gate.

`no-go` is a valid, valuable outcome. Killing a weak idea at ideation is the cheapest it will ever be.

## Scoring procedure for an AI evaluator

1. Score from the spec only. Do not reward eloquence; reward evidence and specificity.
2. Cite IDs (`EV-2`, `ACT-1`) in `evidence_refs` for every score of 3 or more.
3. Prefer the lower score when unsure, and say what would raise it.
4. Run a **pre-mortem**: "It is a year later and this failed. What are the three most likely reasons?" Add any reason not already in `risks`.
5. Check for the classic four product risks (value, usability, feasibility, viability, after Cagan) in `risks`; add missing categories.
6. Record yourself in `evaluation.evaluated_by` with `kind: agent`.
7. Run `python3 scripts/ideation.py score <spec> --write` and report the result plainly.

The standalone evaluator prompt is in `assets/prompts/ideation-gate-evaluator.md`.

## Human decision (HITL)

The human approver reads the origin PRD and the gate result, then records `approval`:

- `decision`: approved, approved-with-conditions, revise, or rejected. It may differ from the AI recommendation; the rationale must say why.
- `decided_by` must have `kind: human`. The validator rejects an agent approval.
- `metadata.status` is set to match the decision.

Humans remain responsible for the decision, its quality, and its consequences. The AI's job is to make the decision well-informed and traceable.

## Re-entry

A `revise` decision sends the spec back to clarification with the conditions as the next round of questions. Bump `metadata.version` and keep the same `metadata.id`; history lives in version control.
