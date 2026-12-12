# Research basis

The skill synthesizes established product-discovery and requirements practice. Each source below shaped a specific part of the package. Titles and authors are standard references; check editions before citing them externally.

| Source | What it contributed | Where it shows up |
|---|---|---|
| Rudyard Kipling's "six honest serving-men" / 5W1H questioning | The W's as a completeness frame, with the H deliberately deferred | `w5-framework.md`, spec sections |
| Chaco's annotated reading (prompt box, clarifying-question checklist, HITL note) | Ask before drafting; the 15-question core checklist; humans remain responsible for decisions | `clarifying-questions.md`, workflow step 2, approval rules |
| Chaco's annotated reading, second set (process/workflow page; "guide AI through stages" page) | Ideation as a loop of idea, define, eval, refine; "are others doing it" as part of defining the problem; result/value; each stage with a clear purpose; "automate the thinking process" | Workflow phases and steps, `spec-workflow` engine |
| Marty Cagan, *Inspired* (2nd ed., 2017) and the four big risks: value, usability, feasibility, viability | Risk categories and gate dimensions | `evaluation-gate.md`, `risks.category` |
| Clayton Christensen et al., *Competing Against Luck* (2016); Intercom's job stories | Jobs to be done, job-story phrasing | `actors-and-value.md` |
| Alexander Osterwalder et al., *Value Proposition Design* (2014) | Jobs, pains, gains; fit between actor profile and value map | Actor fields, `actors-and-value.md` |
| Geoffrey Moore, *Crossing the Chasm* | Positioning statement for the value proposition | `value_proposition` template |
| Amazon "Working Backwards" PR/FAQ (Bryar and Carr, *Working Backwards*, 2021) | Start from the customer outcome and done state; write it before building | `done_state`, outcome-first capabilities |
| Teresa Torres, *Continuous Discovery Habits* (2021) | Outcomes over outputs; assumptions tested explicitly | `desired_outcomes`, `assumptions.validation` |
| Ash Maurya, *Running Lean* / Lean Canvas | Problem, segments, unfair advantage, existing alternatives | `landscape`, differentiation |
| Ryan Singer, *Shape Up* (Basecamp, 2019) | Appetite as a business budget, not an estimate | `when.appetite` |
| Gary Klein, "Performing a Project Premortem" (HBR, 2007) | Pre-mortem as part of risk review | Gate procedure |
| Noriaki Kano's model | Basic, performance and delighter needs | `landscape-analysis.md` |
| MoSCoW prioritization (DSDM) | `must/should/could/wont` on capabilities | `what.capabilities.priority` |
| GitHub Spec Kit (spec-driven development, 2025) — [Microsoft blog](https://developer.microsoft.com/blog/spec-driven-development-spec-kit/) | Specs focus on what and why, not how; clarification before planning; specs as executable inputs to agents | Overall stance, `spec-as-primitive.md` |
| Agent Skills specification — [agentskills.io/specification](https://agentskills.io/specification) | Skill layout, frontmatter rules, progressive disclosure | Package structure |

## How this differs from a classic PRD

A classic PRD often mixes problem, requirements and solution design in prose. Here:

- The ideation spec is the structured source of truth; the origin PRD is a rendering of it.
- The how is excluded by rule and checked by a linter.
- Evidence is typed and graded, so a belief cannot pass as a fact.
- The evaluation gate is explicit, scored and reproducible, and the decision is recorded with a human name on it.
- Trace IDs make the spec usable as an evaluation input for every later phase.
