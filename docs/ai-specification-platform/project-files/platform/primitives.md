# Agent Alchemy primitives

> "If you want AI to engineer software instead of merely generating it, give the machine something more durable than a prompt."

Agent Alchemy is built from seven first-class nouns. Six of them describe execution, which is ephemeral. One of them, the Specification, describes desired state, which is durable and governs the other six.

**Specifications are the durable primitive that governs ephemeral AI execution.**

Source: Chaco's framing in the project thread "Specification primitive" (2026-10-10). This file is the platform-level reference; the skills under `ideation-skill/` point here.

## Why the word fits

*Specification* comes from Latin *species* (appearance, form, kind), itself from *specere*, "to look, see". The chain runs: seeing, appearance, form, kind, particular, precise, explicitly defined. *species* gives *special* (distinguished from the general), *specific* (precisely identified), *specify* (identify precisely) and *specification* (a precise statement of what something is or must do). The sibling family from *specere* (inspect, spectator, perspective, introspection) is about observing.

Both halves matter here. A specification makes the particular form of a thing explicit, and it makes that form observable, so reality can be inspected against it.

A requirement says: *the system needs authentication.* A specification makes its form observable: *the system shall authenticate users through OIDC using the configured identity provider and reject requests containing expired access tokens.*

## The seven primitives

| Primitive | Answers | Responsibility | Example |
|---|---|---|---|
| **Specification** | what must be true | Intent, constraints, acceptance criteria, invariants | `authentication.specification.md`, an IdeationSpec |
| **Agent** | who performs the work | Autonomous actor responsible for satisfying specifications | AngularImplementationAgent |
| **Skill** | how the agent knows to do it | Reusable procedural capability and instructions | `angular-component-development`, `ideation-spec` |
| **Tool** | what the agent can operate | Executable external capability | GitHub, shell, compiler, Playwright |
| **Context** | what the agent knows | Knowledge supplied to reasoning | Architecture docs, codebase, dependency graph, parent specs |
| **Artifact** | what the work produces | Durable product created or modified | Source code, tests, ADR, migration, a step artifact |
| **Event** | what happened | Immutable evidence of execution | Agent started, test failed, PR created, step verified |

### The Specification is not a peer

An Agent can disappear. A model can change. A Skill or Tool can be replaced. Context can be reconstructed. An Artifact can be regenerated. The Specification remains the declaration of desired state.

**Execution is ephemeral. Specification is durable.**

```
Specification
    ├── executed by ──────► Agent
    ├── requires ─────────► Skills
    ├── permits ──────────► Tools
    ├── consumes ─────────► Context
    ├── produces ─────────► Artifacts
    ├── validated by ─────► Assertions
    └── evidenced by ─────► Events
```

### Assertions: subordinate to the Specification

An Assertion is not a top-level primitive. It belongs to a Specification and states an objectively testable condition by which an Artifact is compared against intent. A specification without assertions risks becoming sophisticated prompting.

```yaml
apiVersion: specs.platform/v1alpha1
kind: RequirementsSpec
metadata: { id: AUTH-001, version: 1.0.0, status: approved, lineage: { parent_spec: IDEA-2026-0007 } }
spec:
  intent: Authenticate application users
  requirements:
    - { id: REQ-1, statement: Users authenticate using OIDC. }
    - { id: REQ-2, statement: Expired tokens must be rejected. }
    - { id: REQ-3, statement: Authentication failures must be observable. }
assertions:
  - { id: AS-1, type: test, statement: OIDC login succeeds end to end, target: auth.integration.spec.ts, traces: [REQ-1] }
  - { id: AS-2, type: architecture, statement: Domain code does not import infrastructure, rule: domain-must-not-depend-on-infrastructure, traces: [REQ-1] }
  - { id: AS-3, type: security, statement: Expired tokens are refused, rule: expired-token-returns-401, traces: [REQ-2] }
```

The shape is defined once, in the base envelope (`ideation-skill/spec-workflow/assets/schema/spec-envelope.schema.json`, `$defs.assertion`), so every spec kind can carry assertions: `id` (`AS-*`), `statement`, `type` (test, schema, architecture, security, metric, llm-judge, human, command), `target`, `rule`, `traces` (the parent ids it proves) and `severity`.

### Decisions: Product Decision Records (PDR)

A decision is not a primitive either. A **ProductDecisionRecord** is a Specification kind that records one human decision about another spec: the question, what the AI recommended, what the named human decided and why, the conditions attached (`COND-*`, each tracing to `CON-*`, `SC-*`, `ASM-*` ...) and the evidence artifacts. It is the hinge of provenance: the idea's spec lists it in `metadata.lineage.decisions`, every child spec (requirements, design, release) copies that id, and the PDR's append-only `provenance` chain records what realised it at each stage, so a deployment answers "which decision, by whom, from which idea, on what conditions".

```
IdeationSpec ──decided by──► PDR-IDEA-…-002 ◄──lineage.decisions── RequirementsSpec ◄── … ◄── Deployment
                               └── provenance: idea → requirements → design → build → release → deploy (meets COND-1)
```

Schema: `ideation-skill/spec-workflow/assets/schema/product-decision-record.schema.json`. Any step can produce one by declaring `decision_record`; ideation's `decide` step does. The engine refuses a record whose decider is not a human, so "AI recommends, humans decide" is enforced, and `follows_recommendation` makes overrules visible.

## The lifecycle

```
SPECIFY → UNDERSTAND → PLAN → EXECUTE → PRODUCE → VERIFY → EVIDENCE
```

As a system:

```
                 ┌──────────────┐
                 │ Specification│
                 └──────┬───────┘
                        ▼
Context ───────────► Agent
                  ┌─────┴─────┐
                  ▼           ▼
                Skills      Tools
                  └─────┬─────┘
                        ▼
                    Artifact
                        ▼
          Verification against Specification
                 ┌──────┴──────┐
               PASS           FAIL ──► Agent (retry)
                 ▼
               Event
```

Compare the usual `Prompt → Agent → Tool → Output`, which has no durable statement of intent and nothing to verify against.

## How the current skills map

The two skills in `ideation-skill/` already implement this lifecycle at the scale of one workflow step.

| Lifecycle stage | Primitive | In `spec-workflow` / `ideation-spec` |
|---|---|---|
| SPECIFY | Specification | `StepDefinition` (responsibility, owned paths, checks); the subject spec (IdeationSpec) for the whole run |
| UNDERSTAND | Context | `specflow.py next`: step inputs (earlier artifacts), the subject so far, refinement context; step `references` |
| PLAN | Agent, Skill | `executor` (agent, human, either); the step's `instructions`; the skill's SKILL.md and references |
| EXECUTE | Agent, Tool | The agent or person doing the step; tools are implicit today |
| PRODUCE | Artifact | The step artifact (`artifacts/i<n>-<nn>-<step>.yaml`) and the merged `subject.yaml` |
| VERIFY | Assertions | `specflow.py complete`: ownership, schema, step `checks`, phase `exit_checks`, required human review |
| EVIDENCE | Event | `events.jsonl` in the run (`run.started`, `step.verified`, `step.rejected` with the failed checks, `run.halted`, `run.completed`), plus `run.yaml` history |

Across phases, the IdeationSpec is the root of a lineage: its success criteria (`SC-*`) say what result counts, and child specs turn them into assertions that bind artifacts. Ideation itself stays free of the how, so it carries criteria with an `evaluator` type, not test targets.

## Gaps and next steps

What the skills do not yet model, in priority order:

1. **Assertions are not executed against artifacts outside a run.** Step `checks` are assertions on the spec being built; the new envelope `assertions` field describes assertions on the software being built, but nothing runs them yet. Next: a `verify` command that resolves each `AS-*` by type (command and test first) and emits an Event per result.
2. **No spec kind between ideation and code.** A RequirementsSpec (the AUTH-001 shape above) is the first kind that would carry assertions, each tracing to `SC-*`, `CAP-*` or `CON-*` from its parent IdeationSpec.
3. **Tools are not declared.** A step cannot say which tools it permits. Proposed: optional `tools` (allow list) on StepDefinition, surfaced in `next`.
4. **Skills and Context are informal.** `references` mixes both. Proposed: `skills` (named skills to load) and `context` (documents, repositories, parent specs) on StepDefinition, surfaced in `next`.
5. **Decision provenance is linked by hand after ideation.** `specflow.py link` appends stages to a PDR, but no later phase emits links automatically yet; a requirements workflow should link back on its own handoff, and a release or deploy pipeline should call `link --stage deploy`.
6. **Events are local to a run.** `events.jsonl` is append-only per run; there is no shared event stream across runs, agents or phases yet.
7. **Agent identity is a name, not a spec.** `produced_by` records a name, role and kind. An Agent definition (its skills, permitted tools, model) would let verification ask "was the right agent allowed to do this?".
