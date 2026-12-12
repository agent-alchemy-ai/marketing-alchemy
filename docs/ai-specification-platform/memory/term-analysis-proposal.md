---
name: term-analysis-proposal
description: Proposal (2026-10-13) to ask W's per noun/verb/qualifier, glossary TERM-* in the envelope, extract-terms step, terms_resolved gate
updated: 2026-10-13
---

Chaco liked the book idea (Agentic Specification Systems p.13): underline nouns and verbs in a requirement, ask the W's of each. Design note: /mnt/project-files/platform/term-analysis.md. Status 2026-10-13: implemented (ideation workflow 2.1; extract-terms is in spec-workflow/library, placed last in define; gate hard gate no_blocking_open_terms; `specflow.py terms`). Re-run of the marketing example: ideation-skill/runs/IDEA-2026-0002-r2/ (driver in drive/rerun.py; original run untouched); story artifact https://claude.ai/artifact/5ZNTPeqWd2W8i5wDq9UzL8. Result: round-1 gate says revise by itself (original needed a human overrule); 18 undefined vague words → 0; 7 more gaps found in the approved plan. Answers simulated as 'Chaco (simulated by Claude)'. Not built: DomainLanguage kind/promotion.

Key choices: qualifiers (relevant, their, all) are a third term class and the biggest vagueness source; a role matrix limits which W's apply; How cells deferred in ideation, required later (phase declares required W's); glossary lives in the spec envelope like assertions ([[agent-alchemy-primitives]]); reusable library step `extract-terms` runs before `clarify` in [[ideation-spec-skill]]; engine check `terms_resolved`; vague-qualifiers lexicon requires a glossary entry rather than forbidding the word.

Ubiquitous language (Chaco asked 2026-10-13): two layers. A spec `glossary` holds working terms; a standalone `DomainLanguage` spec kind (one per bounded context) holds the approved vocabulary. Terms are promoted on approval (PDR/handoff). The platform's own language is seeded from the primitives.

Chaco 2026-10-13: "What is not done is as important as what is done"; the why is the basis for value (no over- or under-execution); scope and boundaries emerge and need HITL gatekeeping. Implemented in ideation 2.2: full coverage (every content word is a term, defined_elsewhere, or a human-confirmed plain_words entry; stopwords lexicon), hard gates every_capability_serves_a_why / every_outcome_has_a_capability / boundaries_reasoned_and_human_decided (INC-n/EXC-n with because, refs, decided_by human), define-scope human_review required, term cells with scope: in|out must name an INC/EXC. Marketing re-run: 131 unaccounted words → 0 (23 terms, 130 plain), boundaries 0/9 → 11/11.

**Why:** spec-level W5 catches missing sections, not vague words inside complete ones.
**How to apply:** remaining step is DomainLanguage + promotion; F6 (stale one-liner after loops) still open.
