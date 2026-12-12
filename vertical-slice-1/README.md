# Vertical slice 1

The first real spec run in this repo: one small feature goes from idea to assertions passing against real output. Chaco makes every decision; no answer is simulated. Every step is timed.

- Plan: https://claude.ai/artifact/85oBjpd8xA4Zd1wobn6f2x
- Milestone: https://github.com/agent-alchemy-ai/marketing-alchemy/milestone/1
- Engine and prior work: `docs/ai-specification-platform/`

## Layout

| Folder | Phase | Holds | GitHub issue |
| --- | --- | --- | --- |
| `00-baseline/` | 0. Baseline | The slice choice and Chaco's 15-minute answer, written before any process | #3 |
| `01-ideation/` | 1. Ideation, quick tier | `ideation-spec.yaml`, step artifacts, the PDR | |
| `02-requirements/` | 2. Requirements and assertions | `requirements-spec.yaml` with `test` and `command` assertions | |
| `03-build/` | 3. Build | Notes on the build; code lives where the slice puts it | |
| `04-verify/` | 4. Verify on real output | `verify` results and the real week's output | |
| `05-retro/` | 5. Retro | The generated timing report and the comparison with the baseline | |

`events.jsonl` logs every step with `started_at`, `ended_at`, `actor` and `lines_out`.

## Rules

- `decided_by` carries a GitHub login and a link to the project-thread message that made the decision (GitHub calls from Claude run under the same login, so a GitHub approval alone cannot prove who decided). A simulated answer is refused.
- Every YAML string is quoted.
- Spec budget: 300 lines across ideation and requirements.
