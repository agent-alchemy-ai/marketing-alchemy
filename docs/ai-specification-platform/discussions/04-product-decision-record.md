# Thread: Product Decision Record

- Started: 2026-10-10 21:25 UTC, resolved 2026-10-10
- Outputs: [`product-decision-record.schema.json`](../project-files/ideation-skill/spec-workflow/assets/schema/product-decision-record.schema.json), PDRs in [`../project-files/ideation-skill/runs/IDEA-2026-0002/decisions/`](../project-files/ideation-skill/runs/IDEA-2026-0002/decisions/)
- Exported from the Claude project thread on 2026-12-12. Progress-checklist updates are omitted.

---

## Chaco — 2026-10-10 21:25

PDR, consider a Product Decision Record. Part of the current YML schema. Provenance from Idea-to-Deployment

## Claude — 2026-10-10 21:25

Looking at how decisions are recorded today so the PDR can slot into the schema with end-to-end provenance.

## Claude — 2026-10-10 21:34

The Product Decision Record (PDR) is now part of the YAML schema. Every human decision produces one, and it carries provenance from the idea through to deployment. Nothing is needed from you unless you want the shape changed.

**What a PDR holds** ([schema](../project-files/ideation-skill/spec-workflow/assets/schema/product-decision-record.schema.json)):
- The question being decided.
- What the AI recommended, and whether the human followed it or overruled it.
- Who decided and why.
- The conditions, numbered COND-1, COND-2 and so on. Each one links to the IDs it mentions (CON-*, SC-*, ASM-* and so on).
- The evidence artifacts.

**How it carries provenance:**
- The record itself never changes. A decision made later on the same idea replaces it, and the new record points back to the one it replaced.
- One part grows over time: a provenance list that later stages add to (requirements, design, build, release, deploy, operate). A condition counts as met when one of those entries says it was.
- The idea's spec lists its PDR IDs. Each later spec copies them, so you can trace a deployment back to the decision, the person who made it and the idea.

**Where it lives:** I put it in the shared engine rather than in ideation alone, so any step in any phase can produce a record. Ideation's decide step now does. The engine refuses a record whose decider isn't a human. There are three new commands: `decisions` lists records, `link` adds a later stage, and `trace` shows the path from idea to deploy with any open conditions.

**The marketing example now has its two records:**
- [PDR-001](../project-files/ideation-skill/runs/IDEA-2026-0002/decisions/PDR-IDEA-2026-0002-001.yaml): revise. You overruled the evaluation's go-with-conditions. PDR-002 has since replaced it.
- [PDR-002](../project-files/ideation-skill/runs/IDEA-2026-0002/decisions/PDR-IDEA-2026-0002-002.yaml): approved with conditions, with three conditions still open.

Both records are flagged as filled in after the run. The original handoff predates PDRs, so validation warns that the handoff doesn't list PDR-002.

Both end-to-end tests pass. The ideation test now drives a record through to a deploy entry that meets a condition. Both skill zips are rebuilt. One gap is left: no later phase adds its own provenance entries automatically yet, so for now you add them with `link`.
