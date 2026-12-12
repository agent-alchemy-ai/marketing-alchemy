# The ideation spec as a platform primitive

On this platform (Agent Alchemy) there are seven first-class primitives: Specification, Agent, Skill, Tool, Context, Artifact and Event. Agents do work, skills carry know-how, tools are what agents operate, context is what they know, artifacts are what they produce and events record what happened. **Specifications carry intent**: what must be true, for whom, and how anyone (human or AI) will know it is true. Execution is ephemeral; the specification is durable and governs it. The ideation spec is the first and root specification in a lineage. The platform model is in `/mnt/project-files/platform/primitives.md`.

## Properties every spec has

| Property | Ideation spec field | Why it matters |
|---|---|---|
| Identity | `metadata.id`, `apiVersion`, `kind` | Addressable and resolvable by any agent or tool |
| Version | `metadata.version` | Changes are deliberate and diffable |
| Status lifecycle | `metadata.status` | Downstream phases only consume approved specs |
| Ownership | `metadata.owner`, `approval.decided_by` | A human is accountable |
| Lineage | `metadata.lineage` | Child specs (requirements, design, test) point back to their parent |
| Inputs | `summary.rough_idea`, `clarifications` | Provenance: what the spec was made from and who said what |
| Outputs | `handoff.outputs` | The artifacts it produces for the next phase |
| Contract | the JSON Schema | Machine-validatable; any producer and consumer agree on shape |
| Evaluation hooks | `success_criteria[].evaluator`, `evaluation` | The same spec judges AI outputs later |
| Sensitivity | `metadata.sensitivity`, `sensitive_information` | Routing and model/provider selection can respect data rules |

## Position in the workflow

```
rough idea ──► [ideation] ──► IdeationSpec (approved) + origin PRD
                    │                 │
               HITL gate              ├──► [discovery / experiment]  validates ASM-* assumptions
                                      ├──► [requirements]           RequirementsSpec traces CAP-*, CON-*, SC-*
                                      ├──► [architecture]           answers handoff.next_phase_questions (the how)
                                      └──► [evaluation]             SC-* become evals for agent outputs
```

Each phase consumes an approved upstream spec and emits its own spec, with `lineage.parent_spec` pointing back. Trace IDs (`OUT-`, `ACT-`, `CAP-`, `CON-`, `SC-`) listed in `handoff.must_preserve` must appear in the child spec, so a later reviewer or evaluator can walk from any line of code or test back to the actor and outcome that justified it.

## Inside ideation: steps as specs too

Ideation itself is a workflow (`workflow/ideation.workflow.yaml`) run by the generic `spec-workflow` engine. Each step is a `StepDefinition` spec with one responsibility, and each step's output is a spec of its own kind (IdeaBrief, ClarificationLog, ProblemDefinition, ActorValueMap, LandscapeAnalysis, ScopeDefinition, RiskAssessment, SuccessCriteria, GateEvaluation, Decision, RefinementPlan, Handoff) that owns specific sections of the IdeationSpec. The IdeationSpec is the merge of the latest step outputs, so every section has exactly one author and a provenance trail. The same engine runs non-software workflows; see `spec-workflow/examples/customer-onboarding/`.

## Output contract for the next phase

A downstream phase may assume, for an approved ideation spec:

1. It validates against `ideation-spec.schema.json` and `scripts/ideation.py check` reports no errors.
2. There is at least one primary actor with a value proposition, and every capability names its actors.
3. Every success criterion is measurable and names how it will be evaluated.
4. Exclusions are explicit; the next phase must not quietly re-introduce them.
5. Constraints marked `negotiable: false` are binding.
6. The how is open. `handoff.next_phase_questions` lists what ideation deliberately left for design.
7. Untested assumptions are listed with risk and a validation method; high-risk ones should be validated before heavy investment.

## Specs as evaluators

Success criteria are written so an evaluator can check them:

- `evaluator: metric` – a product or business metric after release.
- `evaluator: test` – an automated check in a later phase.
- `evaluator: llm-judge` – an AI judge scoring an output against the criterion text (for example, "the generated PRD names every actor in ACT-*").
- `evaluator: human` – a named reviewer's judgement.

Ideation stops at the criterion and its evaluator type, because naming a test file or rule is the how. A child spec (requirements, design) turns each `SC-*` into one or more `assertions` (the envelope's `$defs.assertion`) with a concrete `target` or `rule` and `traces: [SC-n]`, so every assertion proves a line of the original intent.

The ideation gate itself is an example: an AI evaluator scores the spec against the rubric in `evaluation-gate.md`, and a human decides.
