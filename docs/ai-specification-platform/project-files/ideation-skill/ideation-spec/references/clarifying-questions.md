# Clarifying-question bank

Ideation starts with questions, not a draft. Ask the few questions whose answers would change the spec most, then draft. Humans answer; the AI does not invent answers. Unanswered items become `assumptions` or `open_questions`, never silent guesses.

## Rules for asking

1. **Do not draft first.** The first response to a rough idea is a short restatement plus questions.
2. **Rounds of at most 7 questions**, ordered by how much the answer changes the spec. Two or three rounds is normal; stop when the remaining unknowns can be safely recorded as assumptions.
3. **Offer a default with each question** ("If you don't know, I'll assume X"), so a busy person can answer "yes" and move on.
4. **Prefer closed or multiple-choice questions** once the space is understood; keep open questions for problem and actor discovery.
5. **Never ask how.** "Which database?" is not an ideation question. If the user volunteers a how, ask what need it serves.
6. **Record every answer** in `spec.clarifications` with who answered and when. That is the audit trail for why the spec says what it says.
7. **Mark blockers.** A question whose answer could flip go/no-go is `blocking: true` and must be answered before approval.

## Core checklist (always covered)

Adapted from the action checklist practitioners use before involving AI in planning.

| # | Question | Fills |
|---|---|---|
| 1 | What are we trying to build, plan, improve, or decide? | `summary.trying_to`, `summary.one_liner` |
| 2 | Who is the work for? | `who.actors` |
| 3 | What problem does it solve? | `summary.problem_statement`, `why.problem_evidence` |
| 4 | Why does it matter, and why now? | `why.cost_of_inaction`, `when.why_now` |
| 5 | What should exist when the work is complete? | `what.done_state`, `success_criteria` |
| 6 | What must be included? | `what.inclusions`, `what.capabilities` |
| 7 | What must be excluded? | `what.exclusions` |
| 8 | When does the problem happen, and when do we need this? | `when` |
| 9 | Where does it happen (channels, places, systems, jurisdictions)? | `where` |
| 10 | What constraints are fixed? | `constraints` |
| 11 | What assumptions are we making? | `assumptions` |
| 12 | What risks should be reviewed? | `risks` |
| 13 | What information is sensitive or should be protected? | `sensitive_information`, `metadata.sensitivity` |
| 14 | What final artifact should AI help produce? | `what.final_artifacts`, `handoff.outputs` |
| 15 | Who needs to approve the result? | `spec.approvers`, `approval` |

## Deeper probes by W

**Why**
- How do you know this is a problem? What did you see or measure?
- How often does it happen, and to how many people?
- What does it cost today (time, money, risk, churn, reputation)?
- If we solved it perfectly, what number would move?
- What have people already tried, and why did it not stick?

**Who**
- Who feels the pain most? Who notices first?
- Who pays, who uses, and who decides? Are they the same people?
- Who would be worse off if this shipped?
- Is any actor an AI agent or automated system acting for a person?
- What do they say they want, in their words? What do they actually need?

**What**
- Describe a day after this exists. What is different?
- What is the smallest version that would still be valuable?
- What is tempting to include but should wait?
- What must keep working exactly as it does today? (modernization)

**When**
- What moment triggers the need?
- What deadline is real and what happens if we miss it?
- How much time or money is this worth before we would stop?

**Where**
- Which channels, devices, locations or workflow steps?
- Which countries or regulated contexts?
- Which existing systems or teams are touched?

**Landscape**
- What do people use today instead, including spreadsheets and doing nothing?
- Which competitors or internal tools do this? What do users like or hate about them?
- Do we build, buy, partner, or extend something we have?

## Initiative-type add-ons

**New product**: Who is the earliest adopter? What would they pay or give up? What is the riskiest belief about the market?

**Modernization**: What breaks, costs, or blocks today? What end-of-life or contract dates apply? Which behaviors must be preserved, which retired, which intentionally changed? Who operates the old system and what do they know that is not written down?

**Feature**: Which existing users and flows does it touch? What does usage or support data say? What do competitors offer here? Who loses something (time, a familiar flow, a permission)?

## Question format

```
Here is how I understand the idea: <two-sentence restatement>.

Before I draft, I need a few answers. Defaults are in brackets; reply "defaults" to accept them all.

1. Who feels this problem most? [Regional store managers]
2. What tells you it is a problem today? [No data yet; I'll record it as an assumption to validate]
3. ...
```
