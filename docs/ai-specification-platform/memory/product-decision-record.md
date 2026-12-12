---
name: product-decision-record
description: PDR (ProductDecisionRecord) design in spec-workflow engine; decide step emits one; provenance chain idea to deployment
updated: 2026-10-10
---

Added 2026-10-10 at Chaco's request ("PDR ... provenance from Idea-to-Deployment").

- Schema: `ideation-skill/spec-workflow/assets/schema/product-decision-record.schema.json`, kind `ProductDecisionRecord`, ids `PDR-<subject id>-<nnn>`, conditions `COND-n` (local to the PDR).
- Generic: any StepDefinition can declare `decision_record` (subject paths for outcome, decided_by, rationale, conditions, recommendation, agrees map, stage). On complete, specflow writes `<run>/decisions/PDR-*.yaml`, supersedes the prior PDR from the same step, appends id to engine-managed `metadata.lineage.decisions`, emits `decision.recorded`. Refuses non-human decider.
- PDR immutable except append-only `provenance` (stages idea, discovery, experiment, requirements, design, build, verify, release, deploy, operate). Conditions are met when a link lists them in `meets`; status superseded is computed, never rewritten.
- Commands: `specflow.py decisions RUN [--backfill]`, `link PDR --stage --ref [--meets]`, `trace PDR`.
- Ideation `decide` step declares it; handoff should put the PDR id in must_preserve (ideation.py warns). Worked run IDEA-2026-0002 was backfilled (PDR-001 revise overruling go-with-conditions, PDR-002 approved-with-conditions).

**How to apply:** later phases (requirements, release/deploy) should copy the PDR id into their own `metadata.lineage.decisions` and call `link`; nothing does that automatically yet. See [[ideation-spec-skill]], [[agent-alchemy-primitives]].
