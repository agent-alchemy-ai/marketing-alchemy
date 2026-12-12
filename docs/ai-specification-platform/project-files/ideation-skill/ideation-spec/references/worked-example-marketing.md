# Worked example: a real run, end to end

One rough idea taken through the whole ideation workflow with `specflow.py` and `ideation.py`, including the rejections, one revise loop and the final decision. Use it as a model for pacing, question style and what each step's artifact looks like. It is not a template to copy; every idea is different.

Run files: `assets/examples/agent-alchemy-marketing/` (final `ideation-spec.yaml`, `origin-prd.md`, `run.yaml`, `events.jsonl`, `events-attempt-1.jsonl`, every step artifact under `artifacts/` and the two decision records under `decisions/`).

> **The human in this run was simulated.** Claude answered the clarify and decide steps standing in for Chaco, recorded as `Chaco (simulated by Claude)`. In a real run, never answer for the human and never pass `--reviewer` with a name of someone who did not review.

## The idea (verbatim, from a handwritten note)

> Idea: Limited time to create content. Need to start initial marketing initiatives for Agent Alchemy (blog, YouTube shorts, X); daily posts.

Ten words of intent and one hard constraint ("limited time") that turns out to conflict with the one rule it states ("daily posts"). The workflow's job was to surface that conflict before anything was built.

## The run at a glance

| | Iteration 1 | Iteration 2 |
|---|---|---|
| Clarify | 7 questions, owner answers | 2 refinement questions, owner answers |
| Define | 6 steps authored | 3 carried forward, 3 rewritten (scope, risks, success) |
| Gate | 65.6, go-with-conditions | 72.0, go-with-conditions |
| Decision | **revise** (human overruled the gate) | **approved-with-conditions** |
| Spec version | 0.1.0 | 0.2.0 |

Result: `IDEA-2026-0002` approved with conditions, next phase `experiment` (a four-week pilot), because the high-risk assumptions can only be tested by publishing.

## Step by step

### 1. capture-idea (IdeaBrief)
Copied the note verbatim. Classified `trying_to: plan` and, for lack of a better fit, `initiative_type: new-product` (see friction F5). One-liner and a draft problem statement in the "<actor> struggles to <job> because <obstacle>, which causes <consequence>" form. No questions, no analysis.

*Rejected once*: the artifact's `inputs` held an object (`{source: photo}`); the envelope only accepts strings.

### 2. clarify (ClarificationLog, human review required)
Seven questions, highest impact first, each with a bracketed default so the owner can answer "default":

| # | Question | Default offered | Answer |
|---|---|---|---|
| Q1 | What result do you want from the first 90 days? | an audience that knows it exists, plus a few teams willing to try it | about 200 new followers and 5 design-partner conversations |
| Q2 | Who is the content for? | developers and tech leads using AI coding agents, and the product owners who brief them | default |
| Q3 | How much time per week can you actually give? | 5 hours | 5 hours, firm |
| Q4 | Is "daily posts" a fixed rule or a wish for consistent presence? | fixed, as written | fixed: daily on all three channels |
| Q5 | What must this exclude for now? | paid ads, other channels, agencies, events, pricing | default, plus no client names |
| Q6 | What can the content draw on that already exists? | the platform's own specs, skills and examples | default |
| Q7 | Who approves the plan and each post? | Chaco for both | Chaco for both |

Unanswered facts became non-blocking open questions (Q-1 channel status and day-1 counts, Q-2 how much proprietary content may be shown, Q-3 name clearance).

Pattern worth copying: **Q3 and Q4 are the questions that decided the run.** Ask for the real budget of time or money, and ask whether a stated rule is fixed or a wish. The completion attempt without `--reviewer` was refused, as it should be.

### 3. define-problem (why, when)
Four evidence items, typed and graded: the owner's own observation (EV-1, strong), the book's description of inconsistent publishing (EV-2, market-research, moderate), the absence of any public stream (EV-3), and one belief kept honest as `assumption, weak` (EV-4, developers follow practitioners on X and short video). Four outcomes with metric, baseline, target, timeframe: steady presence, hours within appetite, audience, design-partner conversations. Appetite: 5 founder hours a week for 12 weeks.

### 4. define-actors (who)
Seven actors: founder-creator (primary), developers and product leaders (secondary), approver, content drafting agents (agent), **readers put off by low-effort AI content (negative)**, publishing channels (system). The negative actor later drove a risk (RSK-2) and a success criterion (SC-5).

*Rejected once*: naming the drafting agent ("such as Claude") tripped the how-leak lexicon, and the system actor lacked the required `pains` and `gains` (F3, F4).

### 5. scan-landscape (are others doing it?)
Six alternatives, including **do nothing (build first, market at launch)**, posting when inspired, the book's weekly questions-to-content routine, clip repurposing services and scheduling services (each competitor with a cited URL and `verified: true`), and hiring help (excluded by Q5). Differentiation stated honestly: the tools are complements, not substitutes; the distinctive angle is that every post comes from real platform work, so the marketing is also the demo.

### 6. define-scope (what, where, constraints)
Six capabilities in "<actor> can <outcome>" form, six exclusions, an observable done state. Constraints captured the conflict exactly as the owner stated it: **CON-1** at most 5 hours a week (non-negotiable) and **CON-6** something every day on each channel (non-negotiable).

### 7. assess-risks
Four untested assumptions (two high risk: one sitting yields 21 pieces a week; 21 pieces fit in 5 hours) and six risks across delivery, ethical, compliance, privacy, value and adoption. RSK-1 (cadence collapses) was rated high/high.

### 8. define-success
Five criteria, each tracing to an outcome, with evaluator types metric, human and llm-judge. SC-5 ("every sampled post traces to a named spec, run or example and makes no overclaim") is the criterion a later phase turns into an assertion.

*Rejected once*: the define phase's exit check found a YAML flow-mapping value split by an unquoted comma in **define-problem**'s OUT-3. The step being completed (define-success) could not fix another step's section and the engine has no rewind, so the run was restarted (`start --force`) with the corrected artifacts (F1). The first attempt's events are kept in `events-attempt-1.jsonl`.

### 9. evaluate (iteration 1): 65.6, go-with-conditions
Scores: problem validity 3, value 3, actor clarity 5, differentiation 3, viability 3, **feasibility signal 2** (CON-1 and CON-6 are both non-negotiable and very likely incompatible), risk posture 3 (the top risk's mitigation, "cut cadence", contradicts CON-6), strategic fit 5, spec quality 3. All hard gates passed. Pre-mortem: cadence broke in week 3; daily AI filler drove readers away; followers were enthusiasts, not design partners.

### 10. decide (iteration 1): revise, overruling the gate
> The gate says go-with-conditions, but I am overruling to revise. Approving a plan whose two fixed rules contradict (CON-1 and CON-6) means it fails in week two by design. Decide the cadence now, then approve.

This is the moment the workflow exists for: the human used the evaluation to make a stricter call than the score.

### 11. refine: re-enter at clarify
Five condition-to-action rows, each naming the owning step (clarify, define-scope, assess-risks twice, define-success), two new questions with defaults, `reenter_at: clarify`.

### Iteration 2
- **clarify**: Q8 "With 5 hours a week, what must stay daily, and what can be weekly? [X daily; 2 Shorts a week; 1 blog post every 2 weeks]" answered *default*; Q9 "Is one recording sitting a week realistic? [90 minutes on Monday]" answered *yes*.
- **carried forward**: define-problem, define-actors, scan-landscape (`complete --carry`).
- **rewritten**: CAP-1, CAP-2 and CON-6 (now negotiable) for the new cadence; ASM-1, ASM-2 and RSK-1 re-rated with a pre-agreed order of cuts (second Short first, then blog to monthly, X stays daily); SC-1 measures weeks at the agreed cadence.
- **evaluate**: carrying it forward was refused (`allow_carry: false`); re-scored to 72.0, go-with-conditions (feasibility 4, risk posture 4, spec quality 4).
- **decide**: a submission without `--reviewer` was refused, and a deliberate attempt with `decided_by.kind: agent` was rejected by both the HITL validator and the `human-decided` check. The human then approved with conditions: log hours and cadence weekly from day 1; week-4 review of ASM-1 to ASM-4 and whether Shorts stay; answer Q-1 before the first post.
- **handoff**: `next_phase: experiment`, 22 trace IDs to preserve, five deferred how questions (recording and clipping tools, how drafting agents get specs and brand rules, where numbers are logged, how posts are tagged to their source, what the blog runs on).

## Evidence

`events.jsonl` (final attempt): 26 events from the run, 3 rejected (the refused carry of evaluate, a decision submitted without a human reviewer, and a deliberate decision recorded as `kind: agent`). `events-attempt-1.jsonl`: 12 events, 4 rejected (envelope, missing reviewer, actor schema and how-leak, phase exit). Every rejection names the failing check.

Decision records (backfilled on 2026-10-10 with `specflow.py decisions RUN --backfill`, after PDRs were added; the two `decision.recorded` events at the end of `events.jsonl` carry `backfilled: true` and the original `decided_at`):

- `PDR-IDEA-2026-0002-001`: **revise**, overruling the gate's go-with-conditions (`follows_recommendation: false`), with COND-1 to COND-3 tracing CON-1, CON-6, RSK-1 and ASM-1. Superseded by 002.
- `PDR-IDEA-2026-0002-002`: **approved-with-conditions**, following the recommendation, with COND-1 (SC-1, SC-2), COND-2 (ASM-1 to ASM-4) and COND-3 (Q-1) open. Its provenance holds only the idea link until the experiment phase links back. The handoff artifact predates PDRs, so `ideation.py validate` warns that `must_preserve` lacks the PDR id.

## What to copy from this run

1. Ask for the real budget (time, money) and whether each stated rule is fixed. Conflicts between two non-negotiable constraints are the most valuable thing ideation can find.
2. Keep the owner's beliefs as `assumption` evidence and as `ASM-*` with a concrete validation and date.
3. Always name a negative actor; it pays off in risks and success criteria.
4. Let the human overrule the gate in either direction, with the reason written down.
5. When the remaining doubts can only be answered by doing, hand off to `experiment`, not `requirements`.
6. Write YAML in block style for any value with a comma (see F2).

## Friction this run exposed

| # | Friction | Where | Suggested fix |
|---|---|---|---|
| F1 | A defect in an earlier step's section is only caught at the phase exit; the step being completed cannot fix it and there is no rewind, so the run had to restart, and `start --force` deletes `events.jsonl` | specflow `complete`, `start --force` | Run `ideation.py validate` on owned paths in every step; add `specflow reopen RUN STEP`; never delete events on restart (rotate them) |
| F2 | An unquoted comma inside a YAML flow list silently splits one item into two; three items were corrupted ("Fewer, better posts" became two gains) and no check caught it | `validate` only detects flow-mapping splits | Scaffold and examples in block style; warn on list items that start lowercase after a split, or reject flow style in artifacts |
| F3 | Naming the agent actor ("Claude") counts as how leakage, though who performs the work is a who | how-leak lexicon over `spec.who` | Exempt agent and system actor names and descriptions, or allow named agents in `who` |
| F4 | System actors must have `pains` and `gains` | IdeationSpec schema | Require pains and gains only for primary and secondary actors |
| F5 | A marketing initiative fits none of `new-product`, `modernization`, `feature` | `metadata.initiative_type` | Add a general type (for example `initiative` or `campaign`) or a separate `domain` field |
| F6 | After a loop the summary goes stale: the one-liner still says "every day" because capture-idea is never revisited, and Q4 is only superseded by prose in Q8 | capture-idea ownership, clarifications | Let refine target `spec.summary.one_liner`; add `supersedes` to clarifications |
| F7 | Carry-forward does not re-check consistency: OUT-1 still counts days while the rewritten SC-1 counts weeks; only the evaluator noticed | `complete --carry` | Cross-check that each SC measure matches its outcome metric, or flag carried steps whose referenced IDs changed |
| F8 | A simulated human is indistinguishable from a real one except by a name suffix | `decided_by`, `--reviewer` | Add `simulated: true` (or `stand_in_for`) to person records; refuse approval statuses on simulated decisions outside examples |
| F9 | Evaluator independence is not enforced; author and evaluator were the same session | evaluate step | Record evaluator context or model; warn when `evaluated_by` matches the define steps' `produced_by` |
| F10 | Gate conditions are generic ("raise value (scored 3/5)", seven of them in iteration 1), and the gate said go-with-conditions despite two contradictory non-negotiable constraints | `ideation.py score` | Derive conditions from the rationales; add a hard gate or lint for conflicting non-negotiable constraints |
| F11 | No structured place for the origin input (a photo of a note); artifact `inputs` must be strings | step-artifact schema | Allow `{source, type, ref}` objects in `inputs` and `metadata.lineage.origin` |
| F12 | Small render issues: "Today they: Posting occasionally…"; the decider appears as both producer and reviewer of the decision | `ideation.py render`, decide step | Render "Current alternative:"; skip the separate reviewer when the producer is the human decider |
