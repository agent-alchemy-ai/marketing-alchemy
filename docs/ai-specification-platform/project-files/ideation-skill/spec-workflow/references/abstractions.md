# Abstractions: specs, steps, phases, workflows

The engine is built from a few general building blocks. A workflow for a particular domain, such as ideation or customer onboarding, provides concrete versions of those blocks and adds nothing to the engine. That is why the same platform can run software ideation, modernization planning, onboarding design, or any other process where people and AI think something through in stages.

> A single prompt says "give me an answer". A specification system says "help me think through the work properly before we create the final answer". The workflow automates the thinking process; humans stay responsible for the decisions.

## The model

```
Spec (abstract base: apiVersion, kind, metadata{id, version, status, owner, lineage, sensitivity})
├── Subject spec        the aggregate a workflow builds, e.g. IdeationSpec, OnboardingDesign
├── StepArtifact        what one step produced: content limited to the paths it owns, plus provenance and review
├── StepDefinition      one responsibility: inputs, owned paths, instructions, checks, human review
├── WorkflowDefinition  phases (composites of steps), routes (including loops), limits
├── WorkflowRun         one execution: state, iteration, history
└── ProductDecisionRecord  one human decision: recommendation, outcome, rationale, conditions, evidence,
                       and an append-only provenance chain from idea to deployment
```

Every one of these is itself a spec: versioned, schema-validated, and addressable by id. On the platform (Agent Alchemy) the Specification is the durable primitive that governs six ephemeral ones: Agent (who executes a step), Skill (the know-how a step's instructions point to), Tool (what the agent may operate), Context (what it reads: inputs, the subject so far, references), Artifact (what a step produces) and Event (what happened: `events.jsonl` in each run). Assertions belong to a spec: step `checks` assert on the spec being built, and the envelope's optional `assertions` assert on what later work produces. See `/mnt/project-files/platform/primitives.md` for the model and how this engine maps to the SPECIFY → UNDERSTAND → PLAN → EXECUTE → PRODUCE → VERIFY → EVIDENCE lifecycle.

| Concept | OOP analogue | In this package |
|---|---|---|
| Spec envelope | abstract base class | `assets/schema/spec-envelope.schema.json` |
| Subject kind (IdeationSpec) | concrete subclass, adds a body | the workflow's `subject.schema` |
| StepDefinition | a class with one method and one responsibility | `*.step.yaml` |
| Step output kind (ProblemDefinition, ...) | the method's return type | `output.kind` |
| Owned paths | encapsulation: only this class mutates these fields | `output.owns` |
| Inputs | dependencies, injected by the engine | `inputs` |
| Checks | post-conditions / contract tests | `checks` |
| Phase | composite (Composite pattern) with its own post-conditions | `phases[].exit_checks` |
| WorkflowDefinition | template method plus a state machine | `phases` order plus `routes` |
| Routes on a value | strategy / state transitions | `routes.<step>.select` and `cases` |
| Domain workflow | specialization of the generic engine | `ideation.workflow.yaml`, `onboarding.workflow.yaml` |
| Human review | a guard no agent can satisfy | `human_review: required`, `review.by.kind: human` |
| Assertions | invariants the produced work must satisfy | envelope `assertions` (`$defs.assertion`) |
| Events | an append-only audit log | `events.jsonl` in the run |
| Decision record (PDR) | an immutable value object with an append-only history | `decision_record` on a step; `decisions/PDR-*.yaml` in the run |

## Principles the engine enforces

**Single responsibility.** Each step owns specific paths in the subject and may write nothing else. `validate-workflow` rejects two steps owning overlapping paths; `complete` rejects an artifact that writes outside its owned paths.

**Separation of concerns.** A step never names its neighbours. Ordering and loops belong to the workflow (`phases`, `routes`), so a step can be reused in another workflow unchanged.

**Open for extension, closed for modification.** New domains add a subject schema, step files and a workflow file. The engine and the base schemas do not change. Domain rules plug in through `command` checks (for example `ideation.py validate`) and lexicons (for example the how-leak list).

**Substitutability.** Any executor that produces a valid artifact can run a step: an agent, a different model, or a person. `executor` states who normally does it; the contract is the same.

**Explicit contracts.** Inputs are previous artifacts and the subject so far; output is an artifact of a declared kind whose owned paths must validate against the subject schema at that path, plus every check.

**Human in the loop.** `human_review: required` steps cannot complete without a named human reviewer. Routing decisions that matter (approve, revise, reject) live in human-owned steps.

**Bounded loops.** Routing to an earlier step starts a new iteration, bumps the subject's minor version, and stops at `limits.max_iterations`, at which point a human decides how to proceed.

**Provenance.** Every completed step leaves an immutable artifact (`artifacts/i<iteration>-<nn>-<step>.yaml`) with who produced it, who reviewed it, and which inputs it used. The subject is always the merge of the latest artifacts.

**Decisions are records.** A step that declares `decision_record` leaves a ProductDecisionRecord when it completes: what was asked, what the AI recommended, what the human decided and why, and the conditions attached. Re-deciding supersedes; nothing is overwritten. Later phases link what realised the decision (`specflow.py link`), so provenance runs from the idea to the deployment.

**Evidence.** Every verification, pass or fail, appends an event to `events.jsonl` in the run: `run.started`, `step.verified`, `step.rejected` (with the failed checks), `run.halted`, `run.completed`. Failed attempts are evidence too; history in `run.yaml` keeps only what was accepted.

## The thinking loop

The loop sketched for ideation generalizes to most knowledge work:

```
   ┌──────────────► 1 idea ───────────────┐
   │          (capture, clarify)           ▼
 4 refine                              2 define
 (plan changes,                 (problem, actors, are others
  choose re-entry)               doing it, scope, risks, result)
   ▲                                       │
   └──────────── 3 eval ◄──────────────────┘
          (score, human decides)
```

A workflow ends when a human-owned step routes to `end` (approved, rejected, or "nothing to fix"), or when the iteration limit hands the call back to a human.

## Extending

| You want | Do |
|---|---|
| A new domain | Write a subject schema, one step file per responsibility, and a workflow file. Run `validate-workflow`. |
| A specialized variant (e.g. ideation for modernization) | Copy the workflow file, swap or add steps, set `metadata.extends` to the base workflow id. Steps are shared by path. |
| A stricter rule | Add a check to the step (or a phase `exit_checks` entry). |
| Domain validation logic | Put it in a script and call it from a `command` check with `{subject}` or `{artifact}`. |
| A different executor | Change nothing in the definition; any agent or person can produce the artifact. |
