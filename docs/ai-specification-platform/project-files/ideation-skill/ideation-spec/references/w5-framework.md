# The W's without the How

Ideation answers five questions and deliberately refuses a sixth. Every field in the ideation spec belongs to one of the W's. The how (architecture, technology, UI design, data model, vendor, algorithm) is a later phase's job, and naming it now anchors the team on a solution before the problem is proven.

| W | Question it answers | Spec section | Bad answer (smell) | Good answer |
|---|---|---|---|---|
| Why | Why does this matter, to whom, and what happens if we do nothing? | `why` | "Because competitors have it." | Evidence of a problem, a cost of inaction, and outcomes with metrics. |
| Who | Who has the problem, who benefits, who pays, who decides, who could be harmed? | `who` | "Users." | Named actor types with jobs, pains, gains and a value proposition each. |
| What | What must be true in the world when this is done? What is in, what is out? | `what` | "A dashboard with filters." | Capabilities phrased as actor outcomes, inclusions, exclusions, a done state. |
| When | When does the actor hit the problem, why now, and how much time is it worth? | `when` | "ASAP." | Trigger moments, why now, a target window and an appetite. |
| Where | In which contexts, channels, places, systems and jurisdictions does it live? | `where` | "In the cloud." | Workflow steps, channels, regions, business units, systems already in play. |
| ~~How~~ | How will we build it? | deferred to `handoff.next_phase_questions` | Any framework, component, table, endpoint or widget. | "How should we ...?" captured as a question for the next phase. |

## Why

Probe until you can fill all four:

1. What problem does it solve, stated as `<actor> struggles to <job> because <obstacle>, which causes <consequence>`?
2. What evidence shows the problem is real? Separate observed facts (data, tickets, interviews, regulation) from beliefs. A belief is recorded as evidence of `type: assumption` and never counts as `strong`.
3. What happens if we do nothing? Name who loses what, and how fast it gets worse.
4. What outcomes would prove success? An outcome is a change in actor behavior or a business result (fewer, faster, more, cheaper), never an output (shipped, launched, built).

Five-whys is useful when the stated problem is itself a solution ("we need an app").

## Who

List every actor type, not only the user:

- **primary**: has the problem and is the main beneficiary.
- **secondary**: uses or is touched by the result.
- **stakeholder**: has an interest in the outcome (sponsor, support, legal, finance).
- **approver**: decides whether the work proceeds; record them in `spec.approvers` too.
- **negative**: someone who loses, is burdened, or could be harmed (a fraudster you block, a team whose work increases, a person whose data is used).
- **system** / **agent**: a non-human participant, including AI agents that will act on the actor's behalf.

For each primary and secondary actor capture jobs, pains, gains, wants (their own words) and benefits (what they actually receive). Wants are not always benefits: people ask for faster horses. See `actors-and-value.md`.

## What

- Write capabilities as `<actor> can <outcome>`, never `<system> has <component>`.
- Prioritize with MoSCoW (`must`, `should`, `could`, `wont`). Ideation usually has 3 to 7 capabilities; more means the idea is several ideas.
- Exclusions are mandatory. A spec without non-goals has unbounded scope.
- The done state describes what exists in the world afterwards, observable by someone who never read the spec.

## When

- **Trigger moments**: the situations in which the actor hits the problem ("at month-end close", "the first time a new hire logs in").
- **Why now**: what changed (regulation, a deadline, a contract, a competitor move, a platform end-of-life, a strategic bet).
- **Target window** and hard **deadlines**.
- **Appetite**: how much time or money the idea is worth before it stops being worth it. Appetite is a budget set by the business, not an estimate from engineering.

## Where

- Channels and surfaces in actor language (field technicians on a phone, call-center agents during a live call).
- Geography and jurisdictions, which drive regulatory constraints.
- Organizational scope: which teams, business units, customer segments.
- Existing systems in play (feature and modernization work). Naming the system that exists is a where; choosing how to change it is a how.

## Initiative-type emphasis

| Topic | New product | Modernization | Feature |
|---|---|---|---|
| Why | Market problem, willingness to pay | Cost, risk or limits of the current system; end-of-life dates | Gap in the current experience; evidence from usage and support |
| Who | Segments and early adopters | Current users plus operators who keep the old system alive | Existing user segments affected, including those who lose something |
| What | Minimum lovable scope | Behavior that must be preserved vs. intentionally changed or retired | Capability delta relative to today |
| When | Market timing | Contract, licence and support deadlines; cut-over windows the business can tolerate | Release train, seasonality |
| Where | Target markets, channels | Every integration, location and team touching the old system | Exact surfaces and workflows affected |
| Landscape | Competitors and substitutes | Build vs. buy vs. retain; what peers did | Existing features, competitor parity, internal alternatives |

## How-leak examples and rewrites

| Leaks the how | Rewrite as a W |
|---|---|
| Build a React dashboard with drill-down charts | Regional managers can see which stores missed target this week and why, within one minute of opening their day |
| Add a Kafka event bus between billing and CRM | Account managers see a customer's latest billing status at the moment they talk to the customer |
| Migrate the monolith to microservices on AWS | Each product team can release changes to its part of the system without waiting for other teams |
| Use RAG over the policy library | Claims adjusters get the policy clauses that apply to a claim without searching manually |
| Add an export button | Finance analysts can take the month's figures into their own reporting tools |

When the user insists on a specific technology, record it as a `constraint` of `type: technical-boundary` with its `source` (for example, "must run in the existing Azure tenant", source: enterprise architecture standard). That keeps a real boundary without letting it masquerade as the idea.
