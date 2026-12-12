# AI Specification Platform: research archive

This folder preserves the work from the "AI Specification Platform" Claude project (2026-10-09 to 2026-12-12): the discussions, the research and design notes, the two skill packages that were built, the worked example runs, and the published HTML pages.

The core idea: **Agent Alchemy treats the Specification as a first-class primitive**, the durable statement of desired state that governs ephemeral AI execution. Ideation, the origin specification of any initiative, is a looped workflow of single-responsibility steps that asks the who, what, why, when and where (never the how), evaluates whether the idea is valid and valuable, and leaves every decision to a named human.

## Start here

1. [Project chat](discussions/00-project-chat.md): the top-level conversation, in order.
2. [Agent Alchemy primitives](project-files/platform/primitives.md): the seven primitives and why Specification governs the rest.
3. [Skill packages overview](project-files/ideation-skill/README.md): the `spec-workflow` engine and the `ideation-spec` skill.
4. [Walkthrough site](artifacts/agent-alchemy-ideation-run.html): a real ideation run, step by step (open the file in a browser).
5. [Asking the W's of every word](artifacts/asking-the-ws-of-every-word.html): the re-run with term analysis, before and after.

## Timeline

| Date (UTC) | Topic | Discussion | Main outputs |
|---|---|---|---|
| 2026-10-09 | Ideation skill and origin PRD kit, then ideation as a multi-step workflow on a generic engine | [01](discussions/01-ideation-spec-skill-and-prd-kit.md) | [`ideation-spec/`](project-files/ideation-skill/ideation-spec/), [`spec-workflow/`](project-files/ideation-skill/spec-workflow/) |
| 2026-10-10 | Specification as a primitive: the seven Agent Alchemy primitives | [02](discussions/02-specification-primitive-model.md) | [`platform/primitives.md`](project-files/platform/primitives.md) |
| 2026-10-10 | Worked example: Agent Alchemy marketing idea run end to end | [03](discussions/03-ideation-walkthrough-example.md) | [`runs/IDEA-2026-0002/`](project-files/ideation-skill/runs/IDEA-2026-0002/), [walkthrough site](artifacts/agent-alchemy-ideation-run.html) |
| 2026-10-10 | Product Decision Record (PDR): provenance from idea to deployment | [04](discussions/04-product-decision-record.md) | [PDR schema](project-files/ideation-skill/spec-workflow/assets/schema/product-decision-record.schema.json) |
| 2026-10-13 | Noun, verb and qualifier analysis with the W's, ubiquitous language, scope tied to the why | [05](discussions/05-noun-and-verb-w5-analysis.md) | [`platform/term-analysis.md`](project-files/platform/term-analysis.md), [`runs/IDEA-2026-0002-r2/`](project-files/ideation-skill/runs/IDEA-2026-0002-r2/), [story page](artifacts/asking-the-ws-of-every-word.html) |

## What's in this folder

| Path | Contents |
|---|---|
| [`discussions/`](discussions/) | The project chat and the five work threads, exported as Markdown. Chaco's messages are verbatim; Claude's progress-checklist updates are left out. |
| [`project-files/`](project-files/) | A copy of the project's shared folder, unchanged. |
| [`project-files/platform/`](project-files/platform/) | Platform design notes: `primitives.md` and `term-analysis.md`. |
| [`project-files/ideation-skill/`](project-files/ideation-skill/) | The `spec-workflow` and `ideation-spec` skill packages (also as `.zip`), and the example runs under `runs/`. |
| [`project-files/.notes/inputs.md`](project-files/.notes/inputs.md) | Descriptions and transcriptions of the photos Chaco supplied. |
| [`artifacts/`](artifacts/) | HTML of the two pages published during the project (see below). |
| [`input-photos/`](input-photos/) | The phone photos Chaco attached (annotated pages from the books used as inspiration), named by date and topic. |
| [`memory/`](memory/) | The condensed notes Claude kept in project memory: decisions, conventions, friction list and open items. |

### Published pages

| File | Published as | Source in project files |
|---|---|---|
| [`agent-alchemy-ideation-run.html`](artifacts/agent-alchemy-ideation-run.html) | "Agent Alchemy Ideation Run", 2026-10-10 | `ideation-skill/runs/IDEA-2026-0002/walkthrough.html` (built by `drafts-src/build.py`) |
| [`asking-the-ws-of-every-word.html`](artifacts/asking-the-ws-of-every-word.html) | "Asking the W's of Every Word", 2026-10-13 | `ideation-skill/runs/IDEA-2026-0002-r2/story/agent-alchemy-terms-rerun.html` |

These are the files that were published; their timestamps match the live versions of the pages.

### Input photos

| File | Attached to |
|---|---|
| `2026-10-09-ideation-1..3.jpg` | The original ideation request (checklists, "W's", HITL notes) |
| `2026-10-09-workflow-steps-1..2.jpg` | The multi-step workflow follow-up (idea, define, eval, refine loop; onboarding stages) |
| `2026-10-10-walkthrough-problem-statement.jpg` | The worked-example request (the Agent Alchemy marketing idea note) |
| `2026-10-13-noun-verb-analysis.jpg` | The noun and verb analysis idea |

## Status when archived

Built and tested: the `spec-workflow` engine (steps, phases, loops, checks, human review, event log, PDRs with `decisions`/`link`/`trace`), the `ideation-spec` workflow (version 2.2, including term extraction, full word coverage and human-decided scope boundaries), the customer-onboarding example, and both end-to-end tests.

Open items:
- A `DomainLanguage` spec kind and the promotion of approved terms into it (the platform's ubiquitous language, seeded from the primitives).
- Friction items from the first run that remain unfixed, notably F6 (the one-liner goes stale after a loop) and F9 (evaluator independence is not enforced). See [`memory/ideation-worked-example.md`](memory/ideation-worked-example.md).
- From the primitives review: a `verify` command that runs assertions against real artifacts, a `RequirementsSpec` as the first spec kind with assertions, steps declaring their tools, skills and context, and a definition for Agents.
- Later phases do not yet add provenance to PDRs automatically (use `specflow.py link`).
- In both example runs, Claude answered for Chaco at the human steps; those answers are labelled "Chaco (simulated by Claude)" and are defaults to confirm, not real decisions.

## Running the tools

Requires Python 3.9+ with PyYAML (jsonschema optional). From `project-files/ideation-skill/`:

```bash
python3 spec-workflow/scripts/specflow.py validate-workflow ideation-spec/workflow/ideation.workflow.yaml
python3 spec-workflow/tests/run_ideation_e2e.py /tmp/ideation-run
python3 spec-workflow/tests/run_onboarding_e2e.py /tmp/onboarding-run
```

Some paths inside the archived files refer to `/mnt/project-files/`, the project's shared folder; that folder corresponds to `project-files/` here.
