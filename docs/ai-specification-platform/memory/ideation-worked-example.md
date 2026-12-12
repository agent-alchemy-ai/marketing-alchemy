---
name: ideation-worked-example
description: Real end-to-end ideation run IDEA-2026-0002 (Agent Alchemy marketing), its walkthrough artifact, and the F1-F12 friction list it exposed
updated: 2026-10-10
---

2026-10-10: Ran Chaco's note "limited time to create content; initial marketing for Agent Alchemy (blog, YouTube Shorts, X); daily posts" through [[ideation-spec-skill]] with specflow.py. Human in the loop was simulated by Claude, recorded as "Chaco (simulated by Claude)". Two iterations: gate 65.6 then 72.0; human overruled go-with-conditions to revise because CON-1 (5 h/week) and CON-6 (daily on all channels) conflicted; approved-with-conditions, next_phase experiment.

Files: run folder ideation-skill/runs/IDEA-2026-0002/ (walkthrough.html source too); skill copy in ideation-spec/assets/examples/agent-alchemy-marketing/; write-up ideation-spec/references/worked-example-marketing.md (zip rebuilt). Walkthrough artifact: https://claude.ai/artifact/4BJH9dgLbeHdBrKkgX3K8S

Friction found (not yet fixed): F1 phase-exit catches earlier steps' defects, no rewind, start --force deletes events.jsonl; F2 unquoted commas in YAML flow lists silently split items (3 in the final spec); F3 how-leak flags agent names in who; F4 system actors need pains/gains; F5 no initiative_type for non-software; F6 one-liner stale after loop, no clarification supersedes; F7 carry doesn't recheck SC vs OUT metric; F8 simulated human indistinguishable; F9 evaluator independence unenforced; F10 generic gate conditions, no conflicting-constraint check; F11 no structured origin input; F12 small render issues.

**Why:** Chaco wants worked examples inside skills as reference/inspiration.

**How to apply:** Pick fixes from F1-F12 when improving the engine or skill; keep the example run unmodified as evidence unless the run is redone.
