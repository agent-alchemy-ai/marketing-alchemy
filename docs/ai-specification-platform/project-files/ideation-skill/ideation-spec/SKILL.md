---
name: ideation-spec
description: Turns a rough idea for a new product, modernization or feature into an evaluated, human-approved ideation spec and origin PRD through a looped workflow of single-responsibility steps (idea, define, eval, refine). Covers who, what, why, when and where (never how), actors and value, constraints, "are others doing it" landscape analysis and a go/no-go gate. Use at the very start of any initiative, or when asked for ideation, an origin PRD, a product brief or idea validation.
license: Proprietary
metadata:
  version: "2.0.0"
  spec-kind: IdeationSpec
  spec-api-version: specs.platform/v1alpha1
  phase: ideation
---

# Ideation spec

Ideation is the origin specification of every initiative. It is the input everything later depends on and the spec teams spend the least time on. This skill makes it fast, structured and evaluated, and produces two artifacts:

1. **`ideation-spec.yaml`**: the machine-readable source of truth (`kind: IdeationSpec`), the contract the next phase consumes and the reference later outputs are evaluated against.
2. **`origin-prd.md`**: the human-readable origin PRD, rendered from the spec.

On this platform (Agent Alchemy) the Specification is the durable primitive that governs the ephemeral ones: agents, skills, tools, context, artifacts and events (see `references/spec-as-primitive.md`). Treat the spec as an interface: stable IDs, a schema, a status lifecycle, an accountable human, lineage to child specs, and success criteria that later phases evaluate against.

## Principles (always)

1. **Who, what, why, when, where. Never how.** No architecture, technology, vendors, models, data structures, UI widgets or algorithms in the W sections. A real technical boundary becomes a `technical-boundary` constraint with a source. How questions go to `handoff.next_phase_questions`.
2. **Ask before drafting.** First response: restate the idea and ask the most important clarifying questions. Do not draft the spec until answers or accepted defaults exist.
3. **Evidence over eloquence.** Type every evidence item. Beliefs are `type: assumption` and never `strong`.
4. **Never invent** data, quotes, competitors or market figures. Unknowns become assumptions or open questions. Unsourced competitor claims are `verified: false`.
5. **Outcomes, not outputs.** Outcomes change an actor's behavior or a business result and carry a metric.
6. **No "users".** Name actor types (primary, secondary, stakeholder, approver, negative, system, agent) with jobs, pains, gains, wants, benefits and a value proposition.
7. **Scope has edges.** Exclusions are mandatory.
8. **Humans remain responsible (HITL).** The AI recommends at the gate; a named human decides and is recorded with `kind: human`. Never set an approved status yourself.
9. **Protect sensitive information.** Ask what is sensitive; record categories, not secrets or personal data.

## Workflow: idea → define → eval → refine → idea

Ideation is a workflow of single-responsibility steps, not one big prompt. Each step owns specific sections of the IdeationSpec (the subject), writes nothing else, passes its own checks, and hands off through the spec. The loop repeats until a named human approves or rejects, with at most three iterations.

| Phase | Step | Responsibility (one job) | Owns | Human |
|---|---|---|---|---|
| 1 Idea | capture-idea | Record the idea verbatim and classify the initiative | `metadata`, `spec.summary` | |
| | clarify | Ask the questions whose answers most change the idea; record answers | `spec.clarifications`, `open_questions`, `approvers` | answers, required |
| 2 Define | define-problem | Why it matters (graded evidence, outcomes) and when it occurs | `spec.why`, `spec.when` | |
| | define-actors | Every actor type and the value each one gets | `spec.who` | |
| | scan-landscape | Are others doing it? Existing features, competitors, substitutes, do nothing | `spec.landscape` | |
| | define-scope | What (capabilities, in/out boundaries with their why), where, and the rules that bind it | `spec.what`, `spec.where`, `spec.constraints` | boundaries, required |
| | assess-risks | Assumptions, risks, sensitive information | `spec.assumptions`, `spec.risks`, `spec.sensitive_information` | |
| | define-success | The result that counts as success, measurable and evaluable later | `spec.success_criteria` | |
| | extract-terms | Account for every noun, verb and qualifier; ask the W's of each term | `glossary`, `plain_words` | answers and plain words, required |
| 3 Eval | evaluate | Score validity and value; recommend | `evaluation` | |
| | decide | Approver decides and records why | `approval` | decides, required |
| 4 Refine | refine | Turn conditions into changes; choose where the next loop re-enters | RefinementPlan | optional |
| Close | handoff | Package for the next phase; render the origin PRD | `handoff` | |

Routing: `decide` → approved or approved-with-conditions → `handoff`; revise → `refine` → back to the step named in `reenter_at` (new iteration, version bump); rejected → end. The define phase cannot be left until the assembled spec validates and has no how leakage.

The step definitions in `workflow/steps/*.step.yaml` hold each step's full instructions, questions and checks; `workflow/ideation.workflow.yaml` wires them together.

### Running it

**With the engine** (the `spec-workflow` skill's `scripts/specflow.py`):

```bash
E=<spec-workflow>/scripts/specflow.py
python3 $E start workflow/ideation.workflow.yaml --run runs/IDEA-2026-0007 --subject-id IDEA-2026-0007
python3 $E next runs/IDEA-2026-0007        # what this step must do, read and write
python3 $E scaffold runs/IDEA-2026-0007    # artifact with only the owned sections
python3 $E complete runs/IDEA-2026-0007 --artifact <file> [--reviewer "Name|role"]
```

Repeat `next` → do the step → `complete` until the run completes. The final `runs/<id>/subject.yaml` is the ideation spec and `runs/<id>/origin-prd.md` the origin PRD.

A complete real run (one revise loop, every rejection, the event log and the friction it exposed) is written up in `references/worked-example-marketing.md`, with its files in `assets/examples/agent-alchemy-marketing/`.

**Without the engine**, follow the same steps in order in conversation, keeping to each step's owned sections, and stop for the human at `clarify` and `decide`.

### Step guidance

**capture-idea.** Copy the rough idea verbatim into `summary.rough_idea`. Restate it as `one_liner`; draft `problem_statement` as "<actor> struggles to <job> because <obstacle>, which causes <consequence>". Classify `trying_to` (build, plan, improve, decide) and `initiative_type` (new-product, modernization, feature). Do not analyze yet.

**clarify (stop and wait).** At most 7 questions per round, highest impact first, each with a default in brackets so the human can reply "defaults". Never ask how. Cover:

| # | Question | Fills |
|---|---|---|
| 1 | What are we trying to build, plan, improve, or decide? | summary |
| 2 | Who is the work for? Who pays, uses, approves, operates, or could be harmed? | who |
| 3 | What problem does it solve, and how do we know it is real? | why |
| 4 | Why does it matter, and why now? What if we do nothing? | why, when |
| 5 | What should exist when the work is complete? | what.done_state, success_criteria |
| 6 | What must be included? What must be excluded? | what |
| 7 | When does the problem occur, when is this needed, and what is it worth (appetite)? | when |
| 8 | Where: channels, places, systems, jurisdictions, teams? | where |
| 9 | What constraints are fixed? | constraints |
| 10 | What assumptions are we making? | assumptions |
| 11 | What risks should be reviewed? | risks |
| 12 | What information is sensitive or should be protected? | sensitive_information |
| 13 | What final artifact should AI help produce? | what.final_artifacts |
| 14 | Who needs to approve the result? | approvers |
| 15 | What do people use today instead, including doing nothing? | landscape |

Add type-specific probes. **Modernization:** what must be preserved, retired or intentionally changed; end-of-life and contract dates; who operates the old system. **Feature:** existing flows and users touched; usage and support data; who loses something. **New product:** earliest adopter; what they would give up to switch. Record answers in `spec.clarifications` (question, answer, answered_by, date); a question that could flip go/no-go is an open question with `blocking: true`. Details: `references/clarifying-questions.md`.

**define-problem.** Typed, graded evidence (beliefs are `assumption`, never `strong`); cost of inaction; strategic alignment; outcomes with metric, baseline, target, timeframe (outcomes, not outputs); why now, trigger moments, target window, deadlines, appetite. Details: `references/w5-framework.md`.

**define-actors.** Primary, secondary, stakeholder, approver, negative, system and agent actors. Per primary/secondary: jobs, pains, gains, wants, benefits, current alternative, and "For <actor> who <need>, the <initiative> is a <category> that <benefit>. Unlike <alternative>, it <differentiation>." Details: `references/actors-and-value.md`.

**scan-landscape: are others doing it?** 3 to 7 alternatives including existing features, internal tools, substitutes, competitors, build-vs-buy and **do nothing**; judged from the primary actor's view with sources; `verified: true` only with a source; never invent competitor facts. One-to-two sentence differentiation, or honest parity. Details: `references/landscape-analysis.md`.

**define-scope.** Capabilities as "<actor> can <outcome>" with actors, outcome_refs and MoSCoW priority (3 to 7); inclusions; mandatory exclusions; observable done state; final artifacts; where; typed constraints with source and negotiability. A technology may appear only as a `technical-boundary` constraint.

**assess-risks.** Assumptions with risk-if-wrong and a validation method; risks across value, usability, feasibility, viability, ethical, security, privacy, compliance, delivery and adoption with likelihood, impact and mitigation; a pre-mortem; sensitive-information categories and handling.

**define-success.** At least one criterion per outcome with statement, measure, threshold, outcome_ref and evaluator (metric, test, llm-judge, human). Later phases and AI outputs are judged against these.

**extract-terms.** (Library step from `spec-workflow`.) Underline the nouns, verbs and qualifiers in the one-liner, problem, outcomes, capabilities, done state, constraints and success criteria; ask only the W's that apply to each term's role; put answers side by side and mark a cell `blocking` when it contradicts another statement (21 posts a week inside 5 hours). Every vague word (relevant, daily, steady, practical ...) needs a defined term; how cells are deferred as next-phase questions. An open blocking term fails the gate's `no_blocking_open_terms` hard gate. Every other content word is a term, a word defined elsewhere (actor names, contexts) or a plain word the reviewer confirms in `plain_words`; an answer that moves scope sets `scope: in|out` and names the INC-*/EXC-* it changes. See `/mnt/project-files/platform/term-analysis.md` and the re-run in `runs/IDEA-2026-0002-r2/`.

**evaluate.** Independent evaluator (fresh context or different model; `assets/prompts/ideation-gate-evaluator.md`). Score 0 to 5 with rationale citing IDs, preferring the lower score when unsure:

| Dimension | Weight |
|---|---|
| problem_validity | 18% |
| value | 18% |
| actor_clarity | 10% |
| differentiation | 10% |
| viability | 12% |
| feasibility_signal (any known blocker within constraints; no design) | 8% |
| risk_posture | 8% |
| strategic_fit | 8% |
| spec_quality | 8% |

Weighted = sum(weight x score) / 5 x 100. Hard gates, all required for go or go-with-conditions: problem evidenced by a non-assumption source; primary actor with value proposition; measurable success criteria; exclusions stated; no blocking open questions; no blocking open terms; every capability serves an outcome and every outcome has a must/should capability (no over- or under-execution); every inclusion and exclusion has a because, refs and a human decider; accountable owner; no how leakage; problem_validity and value each at least 3. Recommendation: problem_validity or value at 1 or below: **no-go**; a hard gate fails: **revise**; 75 or more: **go**; 60 to 74.9: **go-with-conditions**; 40 to 59.9: **revise**; below 40: **no-go**. Run `scripts/ideation.py score` and copy its result into `evaluation.result`. Details: `references/evaluation-gate.md`.

**decide (stop and wait).** Show the one-liner, recommendation and score, failed hard gates and conditions, top three risks, riskiest untested assumptions and blocking questions. The named approver chooses approved, approved-with-conditions, revise or rejected with a rationale, and may overrule the recommendation. `decided_by.kind: human`. The engine then writes a **Product Decision Record** (`decisions/PDR-<idea id>-<nnn>.yaml`): the question, the recommendation and whether the approver followed it, the rationale, each condition as `COND-n` with the trace IDs it names, and the evidence artifacts. A later decision on the same idea supersedes the earlier one. The PDR id is appended to `metadata.lineage.decisions`.

**refine.** For each condition: the action and the step that owns the affected section. New questions for the humans. `reenter_at` = the earliest step that must change. Steps after it that need no change are carried forward; evaluate and decide are always redone.

**handoff.** `next_phase` (requirements; discovery or experiment while high-risk assumptions are untested), outputs, `must_preserve` trace IDs, and `next_phase_questions` (the deferred how). Put the governing PDR id in `must_preserve`. Render the origin PRD with `scripts/ideation.py render`.

**After ideation (provenance to deployment).** Each later phase records the PDR id in its own `metadata.lineage.decisions` and links back to the PDR with `specflow.py link <pdr> --stage <requirements|design|build|verify|release|deploy|operate> --ref <spec id, PR, release, deployment> [--meets COND-n]`. `specflow.py trace <pdr>` shows the path from idea to deployment and which conditions are still open.

## Output contract (IdeationSpec v1alpha1)

```yaml
apiVersion: specs.platform/v1alpha1
kind: IdeationSpec
metadata:
  id: IDEA-YYYY-NNNN
  title: ""
  version: 0.1.0
  status: draft             # draft|clarifying|in-review|approved|approved-with-conditions|revise|rejected|superseded
  initiative_type: feature  # new-product|modernization|feature
  created: YYYY-MM-DD
  owner: { name: "", role: "", kind: human }
  sensitivity: internal     # public|internal|confidential|restricted
  lineage: { parent_spec: null, supersedes: null, related: [] }
spec:
  summary: { rough_idea: "", trying_to: build, one_liner: "", problem_statement: "" }
  why:
    problem_evidence: [{ id: EV-1, claim: "", type: data|interview|support-ticket|survey|observation|market-research|competitor|regulation|expert-opinion|assumption, strength: strong|moderate|weak, source: "" }]
    cost_of_inaction: ""
    strategic_alignment: ""
    desired_outcomes: [{ id: OUT-1, outcome: "", metric: "", baseline: "", target: "", timeframe: "" }]
  who:
    actors: [{ id: ACT-1, name: "", type: primary|secondary|stakeholder|approver|negative|system|agent, description: "",
               jobs: [], pains: [], gains: [], wants: [], value_proposition: "", benefits: [], current_alternative: "" }]
  what:
    capabilities: [{ id: CAP-1, statement: "<actor> can <outcome>", actors: [ACT-1], outcome_refs: [OUT-1], priority: must|should|could|wont }]
    inclusions: []
    exclusions: []
    done_state: ""
    final_artifacts: []
  when: { why_now: "", trigger_moments: [], target_window: "", deadlines: [], appetite: "" }
  where: { contexts: [], existing_systems: [], jurisdictions: [], organizational_scope: "" }
  constraints: [{ id: CON-1, type: business|legal|regulatory|budget|time|organizational|brand|data|technical-boundary|ethical, statement: "", source: "", negotiable: false }]
  assumptions: [{ id: ASM-1, statement: "", risk_if_wrong: low|medium|high, validation: "", status: untested|validated|invalidated }]
  risks: [{ id: RSK-1, category: value|usability|feasibility|viability|ethical|security|privacy|compliance|delivery|adoption, description: "", likelihood: low|medium|high, impact: low|medium|high, mitigation: "" }]
  sensitive_information: { present: false, categories: [], handling: "" }
  landscape:
    existing_features: [{ name: "", description: "", gap: "" }]
    alternatives: [{ name: Do nothing, type: direct-competitor|indirect-competitor|substitute|internal|build-vs-buy|do-nothing, strengths: [], weaknesses: [], source: "", verified: true }]
    differentiation: ""
  success_criteria: [{ id: SC-1, statement: "", measure: "", threshold: "", outcome_ref: OUT-1, evaluator: human|metric|llm-judge|test }]
  approvers: [{ name: "", role: "", kind: human }]
  open_questions: [{ id: Q-1, question: "", owner: "", blocking: false }]
  clarifications: [{ question: "", answer: "", answered_by: "", date: "" }]
evaluation:   # AI recommends
  gate: ideation-gate/v1
  evaluated_by: [{ name: "", role: ideation evaluator, kind: agent }]
  scores: { problem_validity: { score: 0, rationale: "", evidence_refs: [] }, value: {}, actor_clarity: {}, differentiation: {},
            viability: {}, feasibility_signal: {}, risk_posture: {}, strategic_fit: {}, spec_quality: {} }
  result: { weighted_score: 0, hard_gates: {}, recommendation: go|go-with-conditions|revise|no-go, conditions: [] }
approval:     # human decides
  decision: approved|approved-with-conditions|revise|rejected
  decided_by: { name: "", role: "", kind: human }
  date: ""
  rationale: ""
  conditions: []
handoff:
  next_phase: requirements  # discovery|requirements|architecture|experiment|none
  outputs: [ideation-spec.yaml, origin-prd.md]
  must_preserve: []         # OUT-*, ACT-*, CAP-*, CON-*, SC-* and the governing PDR-* the child spec must trace to
  next_phase_questions: []  # the how, deferred on purpose
```

The full JSON Schema is `assets/schema/ideation-spec.schema.json`. A downstream phase may rely on an approved spec being schema-valid, having a primary actor with a value proposition, measurable success criteria, explicit exclusions, binding non-negotiable constraints, and an open how. See `references/spec-as-primitive.md`.

## How-leak rewrites

| Leaks the how | As a W |
|---|---|
| Build a React dashboard with drill-down charts | Regional managers can see which stores missed target this week and why, within a minute |
| Migrate the monolith to microservices | Each product team can release its changes without waiting on other teams |
| Use RAG over the policy library | Claims adjusters get the policy clauses that apply to a claim without searching |
| Add an export button | Finance analysts can take the month's figures into their own reporting tools |

## Toolkit (when the package files are present)

| Path | Purpose |
|---|---|
| `workflow/ideation.workflow.yaml` | The workflow: phases, routes, loop limit |
| `workflow/steps/*.step.yaml` | One file per step: responsibility, inputs, owned sections, instructions, checks, human review |
| `workflow/lexicons/how-leak.txt` | Terms that signal the how; used by the step checks and the linter |
| `scripts/ideation.py` | Domain checks and rendering: `new`, `validate`, `lint`, `score`, `render`, `check` |
| `assets/prompts/ideation-uber-prompt.md` | The whole workflow as one standalone prompt for any model |
| `assets/prompts/ideation-gate-evaluator.md` | Independent evaluator prompt for the evaluate step |
| `assets/templates/`, `assets/schema/`, `assets/examples/` | Spec template, PRD template, landscape matrix, JSON Schema, worked example |
| `references/` | W5 framework, question bank, actors and value, landscape, gate rubric, spec-as-primitive, research sources |
| `spec-workflow` skill | The generic engine (`specflow.py`) this workflow runs on |

## Edge cases

- **The human wants to skip questions**: accept defaults, record each as an assumption, and keep blocking questions open; the gate will reflect it.
- **The idea is several ideas**: more than seven capabilities or several unrelated primary actors means split into separate specs linked by `lineage.related`.
- **The idea is a solution in disguise** ("we need an app"): ask five whys until a problem and actor appear; record the original in `rough_idea`.
- **Small feature**: keep every step but allow one line per section; the gate still runs.
- **Iteration limit reached**: the run halts after three loops; ask the owner whether to approve as is, reject, or reshape the idea into a new spec.
- **No-go**: a valid result. Deliver the spec and PRD with the reasoning; it is the cheapest point to stop.
