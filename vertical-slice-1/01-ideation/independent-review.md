# Independent review, IDEA-2026-0003 v0.3.0

- Reviewer: a fresh Claude session on a different model (Sonnet), given only `00-baseline/baseline.md` and `01-ideation/ideation-spec.yaml`. It did not see the author's reasoning or the thread.
- Run: 2026-12-12 about 20:21 UTC, 10 seconds, no score.

VERDICT: revise

REASONS:
- Scope shrink is owner-decided (EXC-1, EXC-2, EXC-3), so excluding social APIs, purchases, projections, top performers, AI reviews and a campaign manager is legitimate. The baseline's "activity" (posts published) and "next release" (a Monday view of upcoming posts) appear in neither inclusions nor exclusions. That is an unrecorded drop, not a decision.
- Appetite vs size: "about one working day" plus under 1 hour of Chaco's time covers a site, GA4 setup, Kit integration, a sign-up event, tagged-link generation (CAP-4), a repo secret for GA4 Data API, and a generated weekly report. Setting up the accounts probably exceeds the one-hour limit on Chaco's time.
- OUT-1 target (80% of sessions with a known post) is not covered by any SC. SC-3 is author-judged with no criteria.
- No capability covers hosting or delivering the PDF.
- CAP-4 is "should" but EXC-3 relies on it as the attribution mechanism, so ASM-1 depends on it.

MUST FIX BEFORE REQUIREMENTS:
- Record "posts published / next release" as excluded or included.
- Add a third-party-checkable SC for OUT-1; give SC-3 concrete content.
- Reconcile appetite with Chaco's time per setup task, or cut scope.
- Decide whether CAP-4 is must or should.

QUESTIONS FOR THE OWNER:
- Is "next release of a post/campaign" deliberately out of this slice?
- Is 1 hour of your time enough for creating the GA4 property, the Kit account, and the repo secret?
- Who besides you, if anyone, can confirm the Monday review is correct?

## Retro note

The reviewer found an unrecorded scope drop (activity and next release) that the author, the script gate and the owner all missed. This is the first evidence in the project that an independent check catches something a same-session check did not.

---

# Independent review, round 2, IDEA-2026-0003 v0.4.0

- Same setup: fresh Sonnet session, only the baseline and the spec. About 9 seconds.

VERDICT: revise

MUST FIX BEFORE REQUIREMENTS:
- CAP-5, INC-5, SC-3: say where the published and planned posts data comes from and who keeps it, or it cannot be tested and edges toward EXC-3.
- CAP-1, CAP-2, SC-2: say how a sign-up is counted in both GA4 and Kit, and which count is the record.
- SC-3: "every count equal" conflicts with RSK-2 (GA4 lag); define the pull time the comparison uses.

QUESTIONS FOR THE OWNER:
- Should month over month and "new users" (baseline answers 3 and 1) be deferred explicitly?
- Is hand-kept post and plan data acceptable for CAP-5?
- Should SC-5 stay a gate for this slice, given RSK-1?

Other notes: per-post platform activity (impressions, engagement) is excluded only through EXC-1 and the spec never says so.

## Retro note

Round 2 found real gaps again, but smaller ones, and two of its must-fixes lean toward "how". Quick tier caps review at two rounds: after these answers the spec goes to Chaco's decision without a third review.
