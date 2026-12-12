# Actors and value

An idea is only valuable to someone. This reference turns "users" into actors with explicit value, so the gate can judge whether the idea is worth doing for each of them.

## Actor inventory

Run through the actor types in `w5-framework.md` and add anyone missing. Common misses:

- The person who **pays** is not the person who **uses** (B2B, healthcare, education).
- **Operators and support staff** who absorb the cost of every new capability.
- **Negative actors**: people who lose a workflow, a permission, a job task, or privacy.
- **AI agents** acting for a person. They are actors with their own needs (machine-readable inputs, clear permissions) and their own risks.
- **Regulators and auditors** for anything touching money, health, identity or children.

## Value Proposition Canvas per actor

For each primary and secondary actor (adapted from Osterwalder et al., *Value Proposition Design*):

| Actor profile | Value map (solution-agnostic) |
|---|---|
| **Jobs**: functional, social, emotional jobs they are trying to get done | **Capabilities** (`what.capabilities`) that help with those jobs |
| **Pains**: obstacles, risks, frustrations before, during, after the job | **Pain relievers**: which pains each capability removes |
| **Gains**: outcomes and benefits they want or would be delighted by | **Gain creators**: which gains each capability produces |

Fit exists when the most severe pains and most important gains are addressed. Rank pains and gains by severity, not by how easy they are to address.

## Jobs to be done

Phrase jobs as `When <situation>, I want to <motivation>, so I can <expected outcome>` (the job story form popularised by Intercom, building on Christensen's jobs-to-be-done theory). Jobs are stable over time; solutions change. Good jobs never mention the product.

## Wants versus benefits

| Field | Meaning | Example |
|---|---|---|
| `wants` | What the actor asks for, in their words | "An export to Excel" |
| `benefits` | The measurable change they actually receive | "Month-end report takes 30 minutes instead of 4 hours" |

When wants and benefits diverge, keep both: the want is evidence of a pain, the benefit is the target.

## Value proposition statement

Use Geoffrey Moore's positioning form, one per primary actor:

> For **<actor>** who **<need or job>**, the **<initiative>** is a **<category>** that **<key benefit>**. Unlike **<current alternative>**, it **<primary differentiation>**.

If the "unlike" clause is hard to write, the differentiation score at the gate should be low.

## Benefit types to consider

Time saved, money saved or earned, risk reduced, quality improved, compliance achieved, effort or cognitive load reduced, access expanded, confidence or trust increased, status or recognition. Quantify at least one benefit per primary actor, even as an estimate marked as an assumption.

## Value for the business

The organization is an implicit stakeholder. Link actor benefits to `why.desired_outcomes`: revenue, retention, cost to serve, risk exposure, strategic position. An idea that delights users but moves no business outcome is a viability risk; record it.
