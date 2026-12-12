# Friction log, Phase 1

| # | When (UTC) | What happened | Cost | Fix proposed |
| --- | --- | --- | --- | --- |
| VS1-F1 | 19:35 | Schema rejected 14 things on the first draft: `decided_by` needs `role`; no `login` or `evidence` field for an authenticated decider; constraint type has no `security`; success-criterion evaluator has no `command`; evidence type has no "the owner said so" value; `risks` and `landscape` are required even in the quick tier | One fix-up pass, about 5 min | Add `login` and `evidence` to `person`; add `command` evaluator and `security` type; make `risks` and `landscape` optional in the quick tier |
| VS1-F2 | 19:35 | `lint` flagged "Claude" and "API" as how-leakage in appetite and a measure | Two rewordings | None; the lint was right about "API" |
| VS1-F3 | 19:36 | The engine's gate needs nine 0-5 scores; the quick tier has none, so a separate `tools/quick_gate.py` runs only the hard gates and adds two: decisions by a human with evidence, and no unconfirmed PROPOSED values | New 60-line tool | Fold a `--quick` mode into `ideation.py score` |
| VS1-F4 | 19:17 | The baseline assumed a site and analytics that do not exist; scope grew from "one command over a log" to "site, GA4, tagged links, lead magnet, review" | Plan estimates no longer hold | Ask "what exists today?" at capture, before sizing a slice |
| VS1-F5 | 20:18 | D6 (email sign-up) contradicts CON-3 (no personal data), which Chaco confirmed one minute earlier in D5. Found by reading, not by a check, the same way CON-1 vs CON-6 was found in run 1 | One more question to Chaco | Panel ask 6: a mechanical check between decisions and constraints. Also: ask about the lead magnet before asking to confirm privacy |
