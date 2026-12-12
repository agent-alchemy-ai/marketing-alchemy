# Origin PRD: Ideation specs as the origin of every initiative

| Spec | Version | Status | Type | Owner | Sensitivity |
|---|---|---|---|---|---|
| IDEA-2026-0001 | 0.2.0 | in-review | new-product | Chaco (Platform founder) | internal |

> Generated from the ideation spec. The spec is the source of truth; edit the spec, then re-render.
> This document states the who, what, why, when and where. The how belongs to later phases.

## 1. Summary
**One-liner.** Every initiative on the platform starts from an evaluated, human-approved ideation spec that later phases build on and are judged against.

**Problem.** Product owners and developers starting an initiative skip or rush ideation because it has no structure or payoff, which causes later phases and AI assistants to work from vague intent, build the wrong thing, and leave nothing to judge outputs against.

<details><summary>Original rough idea (verbatim)</summary>

Ideation is typically the beginning of a software project or a new feature. It is the most important
driver and the one specification most developers or product owners spend the least time on. Drive a
specific prompt or skill that covers the who, what, why, when and where without the how, plus
constraints, actors and their value proposition, a comparison with existing features or competitors,
and an evaluation proving the idea is valuable and valid before moving forward.

</details>

## 2. Why
### Evidence
| ID | Claim | Type | Strength | Source |
|---|---|---|---|---|
| EV-1 | Ideation is the specification teams spend the least time on, despite driving everything after it | expert-opinion | moderate | Chaco's experience leading software projects |
| EV-2 | Practitioner guidance for AI-assisted planning recommends asking clarifying questions before drafting and keeping humans responsible for decisions | market-research | moderate | Annotated AI planning handbook pages shared in the project thread |
| EV-3 | Spec-driven tooling that emerged in 2025 treats the what and why as the input to AI coding agents | competitor | moderate | https://developer.microsoft.com/blog/spec-driven-development-spec-kit/ |
| EV-4 | Initiatives that start without an approved ideation spec need more rework in later phases | assumption | weak | To be measured on the first platform pilots |

**Cost of inaction.** Each initiative keeps starting from a chat message or a ticket title. AI assistants fill the gaps with plausible guesses, rework appears in requirements and build, and there is no agreed definition of success to evaluate AI outputs against.

**Strategic alignment.** Makes specifications a the durable platform primitive that governs agents, skills, tools, context, artifacts and events; ideation is the root of every spec lineage.

### Desired outcomes
| ID | Outcome | Metric | Baseline | Target | Timeframe |
|---|---|---|---|---|---|
| OUT-1 | Initiatives enter requirements with an approved, evaluated origin spec | share of initiatives with an approved ideation spec before requirements | 0% | 90% | first two quarters after launch |
| OUT-2 | Weak ideas are stopped or reshaped before investment | share of ideation gates ending in revise or no-go | unknown | 20 to 40 percent | first two quarters |
| OUT-3 | Later phases can be judged against ideation intent | share of downstream specs that trace to ideation IDs | 0% | 95% | first two quarters |

## 3. Who: actors and value
### ACT-1 Product owner (primary)
Person accountable for a product, modernization or feature, often time-poor and pressed to start building.

**Value proposition.** For product owners who must turn rough ideas into direction, the ideation spec is a guided, evaluated origin document that makes a go or no-go decision defensible in one sitting, unlike blank PRD templates or ad hoc chat prompts.

**Jobs to be done**
- When a new idea lands, I want to turn it into something the team and AI can act on, so the right thing gets built

**Pains**
- Blank-page start
- Stakeholders disagree late about scope
- AI assistants invent requirements

**Gains**
- A shareable origin PRD in one sitting
- Confidence the idea is worth it before committing people

**Wants**
- A prompt that asks the right questions
- A PRD template that is not a chore

**Benefits**
- Origin PRD drafted in under two hours of human time
- Fewer late scope disputes

**Today they:** Slide decks, tickets, a blank PRD template, or a chat with an assistant

### ACT-2 Developer or tech lead (secondary)
Consumes the ideation output to plan delivery and to brief AI coding agents.

**Value proposition.** For developers who receive new work, the ideation spec states the intent, boundaries and success measures without prescribing the solution, unlike tickets that mix requirements and design.

**Jobs to be done**
- Understand what to build and why before deciding how

**Pains**
- Requirements that already dictate a solution
- Unclear success criteria

**Gains**
- Clear exclusions
- Explicit deferred how questions

**Wants**
- Less ambiguity at kickoff

**Benefits**
- Design starts from explicit intent and open how questions

### ACT-3 Approver or sponsor (approver)
Funds or authorizes the initiative and owns the go or no-go decision.

**Value proposition.** For sponsors deciding where to invest, the gate gives a comparable, evidence-graded recommendation with a recorded human decision.

**Jobs to be done**
- Decide which ideas get investment

**Pains**
- Decisions made on enthusiasm rather than evidence

**Gains**
- A scored, comparable gate result across ideas

### ACT-4 Downstream platform agents (agent)
Requirements, design, build and evaluation agents that consume the approved spec.

**Value proposition.** For platform agents, the ideation spec is a validated, machine-readable contract with stable trace IDs.

**Jobs to be done**
- Read intent in a predictable structure
- Trace outputs to the outcomes and actors they serve

**Pains**
- Free-form prose that must be re-interpreted every phase

**Gains**
- Stable IDs and a validated structure

### ACT-5 Teams who prefer to start building (negative)
People who experience a mandatory ideation step as overhead.

**Value proposition.** For teams eager to build, a proportionate ideation step that is quick for small ideas and catches bad ones before they waste effort.

**Jobs to be done**
- Start delivering quickly

**Pains**
- Process that feels like paperwork

**Gains**
- A short path for small changes

## 4. What
### Capabilities (solution-agnostic)
| ID | Capability | Actors | Outcomes | Priority |
|---|---|---|---|---|
| CAP-1 | A product owner can turn a rough idea into a clarified ideation spec through guided questions with suggested defaults | ACT-1 | OUT-1 | must |
| CAP-2 | A product owner can compare the idea against existing features, alternatives and doing nothing from the actor's point of view | ACT-1, ACT-3 | OUT-2 | must |
| CAP-3 | An approver can see a scored, evidence-graded gate recommendation and record a decision with rationale | ACT-3 | OUT-2 | must |
| CAP-4 | Downstream agents and people can rely on stable trace IDs and a validated structure from the approved spec | ACT-2, ACT-4 | OUT-3 | must |
| CAP-5 | A team can take a lighter path for small features while keeping the same structure | ACT-5, ACT-1 | OUT-1 | should |

### In scope
- New products, modernizations and features
- Clarifying questions, landscape comparison, evaluation gate, human decision, origin PRD

### Out of scope (non-goals)
- Requirements detail, acceptance tests and design decisions, which belong to later phases
- Choosing technologies, vendors or models
- Portfolio prioritization across many ideas

**Done state.** Any initiative on the platform has an approved ideation spec and a rendered origin PRD, and the next phase's spec points back to it by ID.

**Final artifacts**
- ideation spec
- origin PRD
- landscape matrix

## 5. When
**Why now.** AI assistants now generate requirements and code quickly, so vague intent turns into wrong output faster than before; the platform is defining its spec primitives now.

**Moments the problem occurs**
- A new product idea
- A modernization is proposed because of cost or end-of-life
- A feature request arrives from customers or sales

**Target window.** Before the platform's first pilot initiatives

**Appetite.** A few weeks of founder time for the first version

## 6. Where
- Start of every platform workflow
- Product owners working alone or in a workshop
- Review meetings with approvers

**Existing systems in play**
- AI Specification Platform project workspace

## 7. Constraints
| ID | Type | Constraint | Negotiable | Source |
|---|---|---|---|---|
| CON-1 | business | The ideation step must not require the how; design choices are deferred | no | Platform principle set by Chaco |
| CON-2 | organizational | A human makes and records the gate decision | no | Human-in-the-loop principle |
| CON-3 | technical-boundary | The spec must be machine-readable and validatable so other platform primitives can consume it | no | Specs-as-primitive principle |

## 8. Landscape
### Alternatives and competitors
| Alternative | Type | Strengths | Weaknesses | Verified |
|---|---|---|---|---|
| Do nothing (ad hoc chat prompts and tickets) | do-nothing | No overhead | Vague intent; Nothing to evaluate against | yes |
| Blank PRD templates | substitute | Familiar | No guidance; No gate; Mixes what and how | yes |
| GitHub Spec Kit | indirect-competitor | Open source; Clarify-before-plan flow; Focus on what and why | Begins at the feature specification; no explicit value or competitor evaluation gate observed | yes |
| Spec-driven AI IDEs | indirect-competitor | Requirements generated inside the coding tool | Start from requirements rather than idea validation | no |
| AI PRD writing assistants | indirect-competitor | Fast prose drafts | Prose not a validated contract; gate and traceability unclear | no |

**Differentiation.** The only option observed so far that treats ideation as a validated, evaluated, human-approved specification whose IDs later phases and evaluators trace to, rather than a prose document or a coding-tool input.

## 9. Assumptions
| ID | Assumption | Risk if wrong | How we will validate | Status |
|---|---|---|---|---|
| ASM-1 | Product owners will spend one to two focused hours on ideation if it produces a usable PRD | high | Time three pilot initiatives end to end | untested |
| ASM-2 | A scored gate changes decisions rather than rubber-stamping them | high | Track the share of revise and no-go outcomes and approver overrides on pilots | untested |
| ASM-3 | Downstream phases will actually use the trace IDs | medium | Check traceability on the first requirements specs | untested |

## 10. Risks
| ID | Category | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| RSK-1 | adoption | The step feels like paperwork and teams bypass it | medium | high | Defaults on every question and a light path for small features (CAP-5) |
| RSK-2 | value | Gate scores become a ritual that every idea passes | medium | medium | Independent evaluator, hard gates, monitor pass rate (OUT-2) |
| RSK-3 | ethical | AI-fabricated evidence or competitor claims mislead approvers | medium | high | Typed evidence, verified flags, validator warnings, human review |
| RSK-4 | usability | Too many questions overwhelm the product owner | medium | medium | Rounds of at most seven questions ordered by impact |
| RSK-5 | viability | Teams already invested in other spec-driven toolkits see no reason to switch | medium | medium | Keep the format open and exportable as Markdown |

## 11. Sensitive information
Categories: Unreleased product strategy, Customer names in evidence. Handling: Default sensitivity internal; describe customers by segment, not name, unless the spec is confidential.

## 12. Success criteria
| ID | Criterion | Measure | Threshold | Outcome | Evaluated by |
|---|---|---|---|---|---|
| SC-1 | Pilot initiatives reach an approved ideation spec | approved specs divided by pilot initiatives | at least 90 percent | OUT-1 | metric |
| SC-2 | The gate sometimes says no | share of revise or no-go outcomes on pilots | between 20 and 40 percent | OUT-2 | metric |
| SC-3 | Requirements specs trace to ideation IDs | share of requirement items citing a CAP or SC identifier | at least 95 percent | OUT-3 | llm-judge |
| SC-4 | Product owners find the step worth it | post-pilot rating from product owners | average 4 of 5 or higher | OUT-1 | human |

## 13. Open questions
| ID | Question | Owner | Blocking |
|---|---|---|---|
| Q-1 | Which three initiatives will pilot the ideation step? | Chaco | no |
| Q-2 | Should small features use a reduced field set, and where is the threshold? | Chaco | no |

## 14. Ideation gate
**Recommendation: go-with-conditions** (weighted score 74.4/100)

| Dimension | Score | Rationale |
|---|---|---|
| problem validity | 3/5 | Expert observation and practitioner guidance support the problem but there is no measured data yet |
| value | 3/5 | Benefits are clear and outcomes have targets but none is measured |
| actor clarity | 5/5 | Primary, secondary, approver, agent and negative actors each have jobs, pains, gains and a value proposition |
| differentiation | 3/5 | Clear against do-nothing and templates; two competitor rows are unverified |
| viability | 4/5 | Directly serves the platform strategy with a small appetite |
| feasibility signal | 4/5 | Nothing known blocks it within constraints; comparable spec-driven tools exist |
| risk posture | 4/5 | Adoption, value, usability, viability and ethical risks named with mitigations |
| strategic fit | 5/5 | Ideation is the root of the spec-as-primitive strategy with a strong why-now |
| spec quality | 4/5 | Complete and traceable; competitor sources still to be cited |

| Hard gate | Pass |
|---|---|
| problem evidenced | yes |
| primary actor with value prop | yes |
| measurable success criteria | yes |
| exclusions stated | yes |
| no blocking open questions | yes |
| accountable owner | yes |
| no how leakage | yes |
| critical dimensions at least 3 | yes |

**Conditions to proceed**
- raise problem_validity (scored 3/5)
- raise value (scored 3/5)
- raise differentiation (scored 3/5)

## 15. Decision (human)
_Awaiting a human decision. AI recommends; a named person decides._

## 16. Handoff
**Next phase.** experiment

**Trace IDs the next phase must preserve.** OUT-1, OUT-2, OUT-3, ACT-1, ACT-3, ACT-4, CAP-1, CAP-2, CAP-3, CAP-4, CON-1, CON-2, CON-3, SC-1, SC-2, SC-3, SC-4

**Deferred how questions for the next phase**
- How should the platform store, version and resolve specs by ID?
- How should the clarify loop run across chat, documents and workshops?
- Which evaluator setup gives independent gate scoring?
