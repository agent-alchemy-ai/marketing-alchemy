---
name: spec-workflow
description: Runs any specification-driven workflow (software ideation, modernization, onboarding design, operations) step by step, where each step has one responsibility, owns part of a subject spec, passes checks, and gets human review where required. Use when executing or authoring a multi-step workflow defined as WorkflowDefinition/StepDefinition YAML.
license: Proprietary
metadata:
  version: "1.0.0"
  spec-api-version: specs.platform/v1alpha1
---

# Spec workflow engine

The engine script, schemas, example and tests live in the AI Specification Platform project at `/mnt/project-files/ideation-skill/spec-workflow/` (also `spec-workflow.zip`). Paths below are relative to that folder. Without the script, follow the same loop by hand: one step at a time, only its owned sections, its checks, and a real human for required reviews.

A workflow automates the thinking process: instead of asking for a whole answer at once, it guides the work through stages, each with a clear purpose, and keeps humans responsible for decisions. The engine is domain-agnostic. A domain plugs in by providing a **subject schema**, **step definitions** and a **workflow definition**. See `references/abstractions.md` for the model (Spec base envelope, StepDefinition, Phase composite, WorkflowDefinition, WorkflowRun).

## Running a workflow

```bash
E=scripts/specflow.py
python3 $E validate-workflow path/to/x.workflow.yaml      # check the definition first
python3 $E start path/to/x.workflow.yaml --run runs/X-1 --subject-id X-1
python3 $E next runs/X-1                                  # brief for the current step
python3 $E scaffold runs/X-1                              # starting artifact with only the owned paths
#   ... do the step: fill the owned paths, nothing else ...
python3 $E complete runs/X-1 --artifact runs/X-1/artifacts/i1-01-<step>.yaml [--reviewer "Name|role"]
python3 $E status runs/X-1
```

Loop for each step:

1. **`next`**: read the step's responsibility, inputs (earlier artifacts and the subject so far), owned paths, instructions, questions and checks. On a loop iteration, read the refinement context it points to.
2. **Do exactly that step.** Write only the owned paths. If the step's executor is `human` or it asks questions, ask the people and wait for their answers; do not invent them.
3. **`complete`**: the engine validates the envelope, enforces ownership, validates the owned paths against the subject schema, runs the step's checks (and the phase's exit checks when leaving a phase), requires a named human reviewer when `human_review: required`, merges into `subject.yaml`, and routes to the next step.
4. If `complete` fails, fix the artifact and run it again. Never edit `subject.yaml` directly.
5. On a loop, steps that need no change can be re-confirmed with `complete --carry` unless the step sets `allow_carry: false` (evaluation and decisions must be redone).

Rules:
- Humans make decisions. Never pass `--reviewer` with a person's name unless that person actually reviewed the artifact in this conversation.
- One step per turn of work. Report briefly after each human-reviewed step.
- When the run halts at the iteration limit, stop and ask the owner how to proceed.

## Authoring a workflow

1. **Subject schema**: JSON Schema for the aggregate spec (`apiVersion`, `kind`, `metadata` with `id`, `version`, `status`, then the body).
2. **Steps**: one file per responsibility (`kind: StepDefinition`): `responsibility` (one sentence), `executor` (agent, human, either), `inputs` (earlier steps), `output.kind` and `output.owns` (dotted subject paths; no two steps may overlap) or `output.schema` for content outside the subject, `instructions`, optional `questions`, `checks`, `human_review` (none, optional, required), `allow_carry`.
3. **Workflow** (`kind: WorkflowDefinition`): `subject`, `phases` (ordered; each lists step files, optional `subject_status` and `exit_checks`), `routes` for anything other than "next in order", `limits.max_iterations`, `lexicons`, `statements` (subject paths holding the statements the spec relies on).
4. Routes: `{ next: <step|end> }`, or `{ select: <path in artifact content>, cases: { value: <step|end> or {next, status} } }`, or `{ select: <path> }` where the value itself names the step. Use `select`, never `on` (YAML reads a bare `on` as true).
5. Run `validate-workflow` until it reports no errors.

Check types: `required` (paths non-empty), `min_items`, `equals`, `forbid_terms` (a lexicon of regexes over paths, with `except`), `terms_resolved` (every vague-lexicon word in the paths, or in the workflow's `statements`, is covered by a defined `glossary` term; `require` lists W's that must not be open; open blocking term cells fail unless `allow_blocking`; `used_by` ids must exist), `command` (exit 0 passes; placeholders `{subject}`, `{artifact}`, `{run}`, `{workflow_dir}`, `{step_dir}`). Add `severity: warn` to make a check advisory.

Every `complete`, accepted or rejected, appends an event to `runs/<id>/events.jsonl`; that log is the run's evidence.

## Pinning down the words (glossary)

Any spec may carry a top-level `glossary` (`$defs.term` in the envelope): one entry per noun, verb or qualifier the statements rely on (`TERM-<slug>`, `text`, `aliases`, `part`, `role`, `definition`, examples), with one cell per W (`who`, `what`, `when`, `where`, `why`, `how`), each `answered`, `open` (optionally `blocking`), `deferred` (with `next_phase_question`) or `n/a`. The reusable step `library/steps/extract-terms.step.yaml` asks the W's that apply to each term's role; the shared lexicon `library/lexicons/vague-qualifiers.txt` lists words (relevant, daily, steady, practical ...) that may stay only when a glossary term defines them. Report on any spec:

```bash
python3 $E terms runs/X-1/subject.yaml --paths spec.what spec.success_criteria [--require what] [--json]
```

Full analysis (`coverage: full`, `stopwords`, `also_defined` or the workflow's `defined_elsewhere`): every content word in the statements must be a glossary term, a word the spec defines elsewhere, or listed in top-level `plain_words` (confirmed by a named human). `terms --full` reports it.

Method and rationale: `/mnt/project-files/platform/term-analysis.md`. Worked re-run: `ideation-skill/runs/IDEA-2026-0002-r2/`.

## Decisions and provenance (PDR)

A step that makes a product decision declares `decision_record` in its StepDefinition: subject paths for `outcome`, `decided_by`, `date`, `rationale`, `conditions`, and optionally `recommendation`, `recommended_by`, `basis`, `agrees` (recommendation value to the outcome that follows it), `question`, `options` and `stage`. When that step completes, the engine:

1. builds a **ProductDecisionRecord** (`assets/schema/product-decision-record.schema.json`) and refuses the step if the decider is not a human;
2. writes it to `runs/<id>/decisions/PDR-<subject>-<nnn>.yaml`, superseding the previous record from the same step;
3. appends its id to the subject's `metadata.lineage.decisions` (engine-managed) and emits `decision.recorded`.

A PDR is immutable except for `provenance`, an append-only chain from idea to deployment. Later stages add links, and conditions are met by the links that name them:

```bash
python3 $E decisions runs/X-1 [--backfill]     # list PDRs (superseded, open and met conditions); backfill a finished run
python3 $E link runs/X-1/decisions/PDR-X-1-002.yaml --stage requirements --kind spec --ref REQ-0001 --traces CAP-1,SC-1
python3 $E link runs/X-1/decisions/PDR-X-1-002.yaml --stage deploy --kind deployment --ref web@v1.4.0 --meets COND-1 --by "Name|role"
python3 $E trace runs/X-1/decisions/PDR-X-1-002.yaml   # idea → ... → deploy, plus open conditions
```

Stages: idea, discovery, experiment, requirements, design, build, verify, release, deploy, operate. Any spec governed by a decision lists the PDR id in `metadata.lineage.decisions` (base envelope), so a deployed artifact traces back to the decision, the person who made it and the idea.

Engine-managed subject fields: `metadata.id`, `metadata.status`, `metadata.version` (the minor version bumps on each loop).

## Files

| Path | Purpose |
|---|---|
| `scripts/specflow.py` | The engine (PyYAML required; jsonschema used when installed) |
| `library/` | Reusable steps (`extract-terms`) and lexicons (`vague-qualifiers`) any workflow may reference |
| `assets/schema/` | Base schemas: spec envelope (with assertions and glossary), workflow definition, step definition, step artifact, product decision record |
| `references/abstractions.md` | The object model, principles enforced, thinking loop, extension points |
| `examples/customer-onboarding/` | A non-software workflow (8 steps, review loop) and its worked output |
| `tests/` | End-to-end runs of the ideation and onboarding workflows |

Domain workflows built on this engine: `ideation-spec` (origin PRD for products, modernizations and features).
