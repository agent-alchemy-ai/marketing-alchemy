---
name: agent-alchemy-primitives
description: Platform is named Agent Alchemy; seven primitives with Specification governing, Assertions subordinate; reference doc at platform/primitives.md
updated: 2026-10-10
---

The platform is called Agent Alchemy. Chaco's model (2026-10-10): seven first-class nouns, Specification, Agent, Skill, Tool, Context, Artifact, Event. Specification is not a peer: it is durable desired state governing ephemeral execution. Assertions are subordinate to Specification (not a top-level primitive). Lifecycle: SPECIFY → UNDERSTAND → PLAN → EXECUTE → PRODUCE → VERIFY → EVIDENCE.

**Why:** "A specification without something objectively testable risks becoming sophisticated prompting."

**How to apply:** Reference doc is /mnt/project-files/platform/primitives.md (model, mapping to [[ideation-spec-skill]] and spec-workflow, gap list). Envelope schema has optional `assertions` ($defs.assertion, ids AS-*, `traces` to SC-*/REQ-*). specflow.py writes events.jsonl per run (run.started, step.verified, step.rejected, run.halted, run.completed). Ideation keeps SC-* with evaluator type only (no test targets: that's the how); child specs turn SC-* into assertions. Don't use the old phrase "agents, skills, providers and models".
