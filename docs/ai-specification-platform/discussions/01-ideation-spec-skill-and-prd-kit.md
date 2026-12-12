# Thread: Ideation spec skill and PRD kit

- Started: 2026-10-09 21:58 UTC, resolved 2026-10-18
- Outputs: `ideation-spec` skill package and `spec-workflow` engine (see [`../project-files/ideation-skill/`](../project-files/ideation-skill/))
- Exported from the Claude project thread on 2026-12-12. Progress-checklist updates are omitted. The two skill proposals posted in this thread are preserved as the `SKILL.md` files in the project files (those are the later, updated versions).

---

## Chaco — 2026-10-09 21:58

Ideation

This is typically the beginning of a software project or a new feature. It is most likely the most important driver. And probably is the one specification or prompt that most developers or product owners spend the least amount of time on

Therefore, I think we should drive a specific prompt or new skill that includes the W’s. We’re talking about the who, what, why, when, and where, without the how.

We also include other items listed in the images, such as constraints, actors, what is the value proposition for these actors? What do they want? What are the benefits.

I also think an ideation might include a comparison of existing features or a product comparison or a competitor analysis.

The idea must be evaluated and be valuable and valid before moving forward.
M cell, I would like you to do the comprehensive research to create the Uber prompt and skill information, scripts, reference materials, templates, etc,, that would provide enough information to create the origin PRD or product requirements document that is the initial ideation input

If you do not understand, we are looking for not just a specification driven development process, we are looking for a platform that relies on specifications as a primitive. Specifications are just as important as agents, skills, providers and models.

*Attachments: three photos (see [`../input-photos/`](../input-photos/) `2026-10-09-ideation-*.jpg`)*

## Claude — 2026-10-09 21:58

Researching ideation and PRD practices first, then I'll build the skill, templates and evaluation gate.

## Claude — 2026-10-09 22:09

*(Skill proposal card: `ideation-spec` — "Turns a rough idea for a new product, modernization or feature into an evaluated, human-approved ideation spec and origin PRD (who/what/why/when/where, never how). Use at the start of any initiative.")*

## Claude — 2026-10-09 22:10

The ideation skill package is done, and there's a save card for the skill (`ideation-spec`) above. One thing I need from you: tell me whether the gate weights and thresholds suit you. I set problem validity and value at 18% each, and 75+ = go. You can change them in one place.

**What's in it**
- **SKILL.md**: the workflow. It asks clarifying questions before drafting, covers your full 15-question checklist (the W's plus where/when/why from your notes), compares against competitors and "do nothing", scores the gate, gets a human decision, then renders the PRD and hands off.
- **Spec contract** (`IdeationSpec`): a YAML spec with a JSON Schema, stable trace IDs (actors, outcomes, capabilities, constraints, success criteria) and lineage to later specs. Each success criterion says how it gets checked: metric, test, LLM judge or human. That's the part that makes specs a primitive and not just a document.
- **The how stays out**: a linter flags things like frameworks, databases, APIs and UI widgets in the W sections. A real tech limit is recorded as a constraint instead.
- **Evaluation gate**: 9 scored dimensions plus 8 hard gates, giving go / go-with-conditions / revise / no-go. There's also a separate evaluator prompt, so the author doesn't grade its own spec.
- **Human in the loop**: the AI only recommends. The validator rejects any approval not made by a named human.
- **Uber prompt**: the whole process as one paste-in prompt for any model.
- **Templates, references and research sources**: Cagan's four risks, jobs to be done, the value proposition canvas, Working Backwards, Shape Up appetite and Spec Kit.

**Tested:** I ran the script on a worked example, which is this platform's own ideation step written with the skill. It scored **go-with-conditions, 74.4/100**. A deliberately bad copy was caught: tech terms in the W sections, an AI approving its own spec, and a blocking question still open at approval.

Two of the example's competitor rows (spec-driven IDEs and AI PRD writers) are marked unverified because I didn't cite sources for them.

Start with README.md, the uber prompt and the example origin PRD.

## Chaco — 2026-10-09 22:12 (in project chat, routed here)

In my opinion, the ideation phase is a workflow that could have multiple steps. Each phase, workflow, step has a single responsibility and a separation of concerns. Just using common sense and principles here. We can also borrow from object-oriented programming and do some abstractions. The same process, system, platform can be used not only for software development but for any workflow or thing or system that needs to be automated.

*Attachments: two photos (see [`../input-photos/`](../input-photos/) `2026-10-09-workflow-steps-*.jpg`)*

## Coordinator note — 2026-10-09 22:12

Follow-up from Chaco (attached, with two more annotated photos). Restructure ideation as a multi-step workflow: each step has one responsibility and its own input/output spec. Their sketched loop is idea, define, eval, refine, then back to idea, with "are others doing it" (competitor check) as part of defining the problem, and the note "automate the thinking process". Use OOP-style abstractions (for example a generic Step/Phase/Workflow/Spec base that ideation specializes) so the same engine works for non-software workflows too. Update the package, and the skill proposal, to match.

## Chaco — 2026-10-09 22:14 (in project chat, routed here)

Continue

## Claude — 2026-10-09 22:25

*(Skill proposal card: `spec-workflow` — "Runs or authors a specification-driven workflow of single-responsibility steps that build a subject spec with checks, human review and loops. Works for any domain, not just software.")*

## Claude — 2026-10-09 22:25

Ideation is now a workflow of single-responsibility steps. It runs on a separate, general-purpose workflow engine, so the same machinery can drive non-software processes too. I need one answer from you:

**Did you save the earlier ideation-spec card?** The updated ideation-spec is in the files, but the card can't be re-sent automatically. If you saved it, I'll propose the update. The new **spec-workflow** engine skill has its own card above.

**How it's split up**
- **spec-workflow** is the general engine. It builds on a few base abstractions: a Spec envelope, a Step with one job that owns specific sections of the spec, a Phase (a group of steps with its own exit checks), a Workflow (phases, loops and limits) and a Run.
  - The engine enforces the rules. A step that writes outside its sections is rejected, and so is a required review with no named human.
  - Loops are capped at three, and the spec's version goes up on each one.
- **ideation-spec** is your loop as 12 steps, each in its own file:
  - **Idea:** capture, clarify (you answer)
  - **Define:** problem, actors, "are others doing it?", scope, risks, success
  - **Eval:** evaluate, then decide (you decide)
  - **Refine:** plan the changes and loop back to the right step
  - **Handoff:** renders the origin PRD
- **Non-software example:** the customer onboarding workflow from your second page, as 8 steps with a review loop.

**Tested end to end on both workflows:**
- **Ideation:** a revise decision looped back to "are others doing it?" and then ended approved-with-conditions.
- **Onboarding:** the review step caught a missing payroll handover step and looped back to fix it.
- **Correctly rejected:** writing outside a step's sections, the how sneaking in, a missing human reviewer, an AI approving its own spec, and carrying an old evaluation into a new loop.

Start with README.md and abstractions.md.
