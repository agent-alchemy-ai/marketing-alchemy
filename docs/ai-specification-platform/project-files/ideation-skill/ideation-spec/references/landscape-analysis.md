# Landscape: existing features, alternatives and competitors

An idea is evaluated against what people can already do. The landscape section answers "compared to what?" and feeds the differentiation and viability scores at the gate.

## What to cover, by initiative type

| Initiative | Must cover |
|---|---|
| Feature | Existing features in our own product that partly solve it (and the gap), competitor parity, workarounds users built themselves |
| Modernization | The current system's behavior inventory, build vs. buy vs. retain vs. retire, what comparable organizations did |
| New product | Direct competitors, indirect competitors, substitutes (including spreadsheets, email, agencies, people), and doing nothing |

Always include **do nothing** as an alternative. It is the baseline every idea has to beat, and its weaknesses are the cost of inaction.

## Alternative types

- **direct-competitor**: solves the same job for the same actor in the same way category.
- **indirect-competitor**: solves the same job with a different category of offering.
- **substitute**: the non-product way (manual process, spreadsheet, outsourcing, hiring).
- **internal**: something the organization already has that could be extended.
- **build-vs-buy**: a vendor or open-source option that could be adopted instead of building.
- **do-nothing**: accept the status quo.

## Research procedure

1. Start from the primary actor's job, not from product names: search for how people do the job today.
2. Gather 3 to 7 alternatives. More becomes noise at ideation.
3. For each, record strengths and weaknesses **from the primary actor's point of view**, with a source (URL, report, interview, review site). Set `verified: true` only when a source supports the claim.
4. Never fabricate competitor facts. If you cannot verify a claim, mark it `verified: false` and say so; the validator will warn.
5. Write the differentiation in one or two sentences tied to the most severe pains or the most important gains of the primary actor.
6. If no differentiation survives, say so. "Parity" can still be a valid reason (table stakes, churn prevention), but name it as such.

## Comparison matrix

Use `assets/templates/competitor-matrix.template.md`. Rows are the actor's needs (jobs, top pains, top gains), not feature checkboxes, so the comparison stays solution-agnostic.

| Actor need | Us (proposed) | Do nothing | Alt A | Alt B |
|---|---|---|---|---|
| Top pain 1 | relieves | does not | partly | relieves |

Scale: `relieves` / `partly` / `does not` / `unknown`.

## Useful lenses

- **Kano**: is each capability basic (expected), performance (more is better), or a delighter? Basic gaps hurt more than delighters help.
- **Switching cost**: what does the actor give up to move from their current alternative? High switching cost needs a large benefit.
- **Positioning**: where would this sit relative to alternatives on the two attributes the primary actor cares about most?
