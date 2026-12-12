# Specification workflows: engine + ideation

Two Agent Skills (SKILL.md format) that work together:

| Skill | What it is | OOP analogy |
|---|---|---|
| `spec-workflow/` | A domain-agnostic engine for workflows of single-responsibility steps that build a subject spec, with checks, human review, loops and provenance | the base classes and runtime |
| `ideation-spec/` | Ideation for new products, modernizations and features, as a 12-step looped workflow that produces the IdeationSpec and origin PRD | a concrete specialization |

Both implement the Agent Alchemy primitives (Specification governing Agent, Skill, Tool, Context, Artifact and Event); see `../platform/primitives.md` for the model, the lifecycle and the remaining gaps.

The same engine also runs a non-software example: `spec-workflow/examples/customer-onboarding/` (designing a client onboarding process for a small bookkeeping firm).

## The ideation loop

```
idea (capture, clarify) → define (problem, actors, are others doing it?, scope, risks, success)
   ↑                                                           ↓
refine (plan changes, re-enter) ← eval (evaluate, human decides)
                                        ↓ approved
                                     handoff → origin PRD
```

Each step owns specific sections of the spec and may write nothing else; the engine rejects anything outside a step's responsibility, any how leakage, missing human review, and an AI trying to approve its own work.

## Use it

| You want to | Use |
|---|---|
| Run ideation with any model, no tooling | `ideation-spec/assets/prompts/ideation-uber-prompt.md` |
| Run ideation step by step with the engine | `python3 spec-workflow/scripts/specflow.py start ideation-spec/workflow/ideation.workflow.yaml --run runs/IDEA-2026-0001 --subject-id IDEA-2026-0001`, then `next` / `scaffold` / `complete` |
| Build a workflow for another domain | `spec-workflow/references/abstractions.md` and the onboarding example |
| Validate, lint, score, render an IdeationSpec | `python3 ideation-spec/scripts/ideation.py check|render <spec.yaml>` |
| See a full real run, step by step | `ideation-spec/references/worked-example-marketing.md` (files in `ideation-spec/assets/examples/agent-alchemy-marketing/`; run folder `runs/IDEA-2026-0002/`) |
| See finished outputs | `ideation-spec/assets/examples/` and `spec-workflow/examples/customer-onboarding/example-onboarding-design.yaml` |
| Trace a decision from idea to deployment | `python3 spec-workflow/scripts/specflow.py decisions runs/IDEA-2026-0002`, then `trace` or `link` on a `decisions/PDR-*.yaml` (see the spec-workflow SKILL.md, "Decisions and provenance") |
| Re-run the tests | `python3 spec-workflow/tests/run_ideation_e2e.py <tmp-dir>/run` and `run_onboarding_e2e.py` |

Install by copying both folders into your skills directory, or download `spec-workflow.zip` and `ideation-spec.zip`. Requires Python 3.9+ with PyYAML; jsonschema is used when installed.

## Layout

```
spec-workflow/
├── SKILL.md                      how to run and author workflows
├── scripts/specflow.py           validate-workflow | start | next | scaffold | complete | status
├── assets/schema/                Spec envelope, WorkflowDefinition, StepDefinition, step artifact
├── references/abstractions.md    object model and the principles the engine enforces
├── examples/customer-onboarding/ non-software workflow, 8 steps, review loop
└── tests/                        end-to-end runs (ideation with a revise loop; onboarding with a review loop)
ideation-spec/
├── SKILL.md                      principles, workflow, step guidance, gate, output contract
├── workflow/                     ideation.workflow.yaml, 12 step files, how-leak lexicon, refinement plan schema
├── scripts/ideation.py           new | validate | lint | score | render | check
├── references/                   W5, questions, actors & value, landscape, gate, spec-as-primitive, sources, worked example
└── assets/                       uber prompt, evaluator prompt, templates, IdeationSpec schema, worked example
```
