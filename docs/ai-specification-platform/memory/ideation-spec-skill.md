---
name: ideation-spec-skill
description: Ideation is a 12-step looped workflow (ideation-spec skill) on the generic spec-workflow engine, under /mnt/project-files/ideation-skill/
updated: 2026-10-09
---

Built 2026-10-09 in /mnt/project-files/ideation-skill/ (zips alongside):
- `spec-workflow/`: domain-agnostic engine `scripts/specflow.py` (validate-workflow, start, next, scaffold, complete, status). Base schemas: spec envelope, WorkflowDefinition, StepDefinition, step artifact. Example non-software workflow: customer-onboarding.
- `ideation-spec/`: workflow/ideation.workflow.yaml + 12 step files (capture-idea, clarify, define-problem, define-actors, scan-landscape, define-scope, assess-risks, define-success, evaluate, decide, refine, handoff); subject `IdeationSpec` (specs.platform/v1alpha1); scripts/ideation.py for domain checks and PRD rendering.

Conventions to reuse in later phases: each step owns subject paths exclusively (SRP enforced by engine); routes use `select` (never `on`, YAML reads it as true); human-required steps need `review.by.kind: human`; loops bump subject minor version, max 3 iterations; trace IDs EV/OUT/ACT/CAP/CON/ASM/RSK/SC/Q; handoff.must_preserve + next_phase_questions.

**Why:** Chaco wants specs as a platform primitive (on par with agents, skills, providers, models), workflows of single-responsibility steps with OOP-style abstractions, usable beyond software ("automate the thinking process"), humans responsible for decisions.

**How to apply:** New phases (requirements, design, eval) should be new WorkflowDefinitions on the same engine whose subject sets lineage.parent_spec to the ideation spec id. See [[spec-as-primitive]].
