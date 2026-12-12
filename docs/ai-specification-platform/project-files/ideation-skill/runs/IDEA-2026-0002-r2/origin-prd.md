# Origin PRD: Initial marketing for Agent Alchemy on a founder's limited time

| Spec | Version | Status | Type | Owner | Sensitivity |
|---|---|---|---|---|---|
| IDEA-2026-0002 | 0.2.0 | approved-with-conditions | new-product | Chaco (Agent Alchemy founder) | internal |

> Generated from the ideation spec. The spec is the source of truth; edit the spec, then re-render.
> This document states the who, what, why, when and where. The how belongs to later phases.

## 1. Summary
**One-liner.** Start a sustainable stream of Agent Alchemy content on a blog, YouTube Shorts and X that a time-poor founder can keep up every day.

**Problem.** The Agent Alchemy founder struggles to start marketing the platform because there is little time left after building it, which causes the product to stay invisible to the developers and product leaders it is for.

<details><summary>Original rough idea (verbatim)</summary>

Idea: Limited time to create content. Need to start initial marketing initiatives for Agent Alchemy
(blog, YouTube shorts, X); daily posts.

</details>

## 2. Why
### Evidence
| ID | Claim | Type | Strength | Source |
|---|---|---|---|---|
| EV-1 | The founder has limited time to create content while building the platform | observation | strong | Chaco's handwritten note, 2026-10-10; 5 hours a week confirmed in clarify Q3 |
| EV-2 | Small teams publish inconsistently when they lack a simple weekly process for turning questions into content | market-research | moderate | Agentic Specification Systems, page photographed with the note (the book's own marketing example) |
| EV-3 | Agent Alchemy has no public content stream yet, so the people it is for cannot find it | observation | moderate | Clarify Q1 and Q6: the material exists only inside the project; channel status is open question Q-1 |
| EV-4 | Developers who use AI coding agents follow practitioners on X and short video | assumption | weak | To be checked against the first four weeks of channel data |

**Cost of inaction.** The platform keeps maturing in private. When it is ready there is no audience, no design partners and no public record of the thinking behind it, and spec-driven development gets defined by other people's products first.

**Strategic alignment.** Puts the specification-first story in front of the developers and product leaders Agent Alchemy is for, and uses the platform's own workflow to plan it, so the marketing doubles as a demonstration.

### Desired outcomes
| ID | Outcome | Metric | Baseline | Target | Timeframe |
|---|---|---|---|---|---|
| OUT-1 | Agent Alchemy keeps a steady public presence | steady weeks (TERM-steady) divided by weeks elapsed | 0 (no cadence yet) | at least 10 of 12 weeks | first 12 weeks |
| OUT-2 | Marketing stays within the founder's time | founder hours spent on marketing per week | not tracked | 5 hours or less | every week of the first 12 |
| OUT-3 | An audience forms around spec-driven AI work | new followers (TERM-follower) across X, YouTube and blog email since the first post | counts on the day of the first post (Q-1) | 200 | 90 days |
| OUT-4 | Teams ask to try Agent Alchemy | design-partner conversations started from content | 0 | 5 | 90 days |

## 3. Who: actors and value
### ACT-1 Founder-creator (primary)
Chaco, who builds Agent Alchemy and is the only person who can speak for it, with 5 hours a week for marketing.

**Value proposition.** For a founder with five hours a week who must start marketing, the Agent Alchemy content plan is a weekly routine that turns the week's real platform work into posts for three channels. Unlike posting when inspired, it keeps a steady presence without eating build time.

**Jobs to be done**
- When I finish a piece of the platform, I want it to reach the people it is for, so building it in private does not waste the head start

**Pains**
- A blank page every day
- Context switching away from building
- Not knowing which channel is working

**Gains**
- A week of content from one sitting
- Visible progress toward design partners

**Wants**
- Something that fits around building
- Content that shows the real work rather than hype

**Benefits**
- Daily presence within 5 hours a week
- A public record of the platform's thinking

**Today they:** Posting occasionally when there is time, or not posting at all

### ACT-2 Developer or tech lead using AI coding agents (secondary)
Engineers who already brief AI agents and see them build the wrong thing from vague prompts.

**Value proposition.** For developers whose AI agents build the wrong thing, Agent Alchemy content is a daily, practical feed of specification patterns shown on real runs. Unlike generic AI tips, every post comes from a working spec workflow they can inspect.

**Jobs to be done**
- When an agent produces the wrong thing I want a better way to state intent so I stop redoing its work

**Pains**
- Vague prompts
- Rework
- Specs that are either missing or dictate the solution

**Gains**
- A concrete pattern they can try this week
- Examples from real runs

**Wants**
- Short practical posts
- No vendor hype

**Benefits**
- Patterns they can apply immediately
- A way to try the platform early

**Today they:** Generic prompt-engineering threads and vendor blogs

### ACT-3 Product owner or engineering manager (secondary)
People accountable for what gets built, who brief both people and AI agents.

**Value proposition.** For product leaders who start initiatives, Agent Alchemy content shows a repeatable way to turn ideas into evaluated specifications. Unlike PRD templates, it shows the gate and the human decision at work.

**Jobs to be done**
- When a new initiative starts I want it framed well so teams and agents build the right thing

**Pains**
- Ideas start as a chat message
- Nothing to judge AI output against

**Gains**
- A repeatable ideation and specification practice

**Wants**
- Evidence it works on real initiatives

**Benefits**
- A practice they can pilot
- A path to a design-partner conversation

### ACT-4 Approver (approver)
Chaco approves the plan and signs off every post before it goes out.

**Value proposition.** For the approver, each post traces to a real artifact and a recorded sign-off.

**Jobs to be done**
- Decide what is published under the Agent Alchemy name

**Pains**
- Content that overclaims what the platform does

**Gains**
- Every post traceable to real work

### ACT-5 Content drafting agents (agent)
AI agents running Agent Alchemy skills that draft posts, scripts and blog outlines from the week's specs for the founder to edit.

**Value proposition.** For drafting agents, the content plan is a specification they can be held to.

**Jobs to be done**
- Draft content from approved source material within brand rules

**Pains**
- Source material without clear intent or limits

**Gains**
- A content spec with audience
- message and exclusions

### ACT-6 Readers put off by low-effort AI content (negative)
People who unfollow or distrust accounts that post generic or obviously machine-written material.

**Value proposition.** For skeptical readers, every post shows real work and says plainly what is AI-assisted.

**Jobs to be done**
- Filter their feeds for signal

**Pains**
- Daily filler
- Overclaiming

**Gains**
- Fewer
- better posts

### ACT-7 Publishing channels (system)
The blog, YouTube Shorts and X, each with its own format limits, terms and audience behavior.

**Value proposition.** Content shaped to each channel's format rather than one post copied everywhere.

**Jobs to be done**
- Carry the content to readers

**Pains**
- Content that ignores the channel's format limits or terms

**Gains**
- Content that fits the format and earns engagement

## 4. What
### Capabilities (solution-agnostic)
| ID | Capability | Actors | Outcomes | Priority |
|---|---|---|---|---|
| CAP-1 | The founder keeps a steady week: one X post every calendar day, two YouTube Shorts and, every second week, one blog post | ACT-1, ACT-7 | OUT-1 | must |
| CAP-2 | The founder can turn one 90-minute Monday recording of real work into that week's 7 X posts, 2 Shorts and the next blog post | ACT-1, ACT-5 | OUT-1, OUT-2 | must |
| CAP-3 | A developer or tech lead can apply the practical specification pattern each post shows to their next agent brief | ACT-2 | OUT-3 | must |
| CAP-4 | A product owner, engineering manager or tech lead can start a design-partner conversation from any post, on the channel where they read it | ACT-3 | OUT-4 | must |
| CAP-5 | The approver can sign off each post before it is scheduled; a post without sign-off does not go out and its slot counts as missed | ACT-4 | OUT-1 | must |
| CAP-6 | Each Monday the founder can see last week's posts, marketing hours and new followers against the pro-rated targets | ACT-1 | OUT-1, OUT-2, OUT-3, OUT-4 | should |

### In scope
- **INC-1** Blog posts, YouTube Shorts and X posts about Agent Alchemy and specification-first AI work. Because these channels reach the developers and product leaders the plan is for (OUT-3, ASM-3). Decided by Chaco (simulated by Claude).
- **INC-2** Content drawn from the platform's own specs, skills, runs and worked examples. Because real work is what makes the content worth following and keeps it honest (OUT-3, CON-3, ASM-4). Decided by Chaco (simulated by Claude).
- **INC-3** A weekly review of cadence, hours and audience. Because the week-4 decision needs the numbers (OUT-1, OUT-2, OUT-3). Decided by Chaco (simulated by Claude).
- **INC-4** Replying to comments and messages, up to 30 minutes a week. Because design-partner conversations start in replies (Q12, TERM-marketing-hours) (OUT-4, CON-1). Decided by Chaco (simulated by Claude).

### Out of scope (non-goals)
What is not done is as important as what is done. Each boundary names the why it protects and who decided it.

- **EXC-1** Paid advertising. Because the plan tests whether real work earns an audience on its own; paid reach would hide the answer (ASM-4, OUT-3). Decided by Chaco (simulated by Claude).
- **EXC-2** Channels other than the blog, YouTube Shorts and X during the first 12 weeks. Because every extra channel costs time that CON-1 does not have (CON-1, CON-5). Decided by Chaco (simulated by Claude).
- **EXC-3** Agencies or freelancers. Because outsiders cannot speak for an unreleased platform without overclaiming (CON-3). Decided by Chaco (simulated by Claude).
- **EXC-4** Launch events, pricing or sales pages. Because there is nothing to sell yet; the goal is design-partner conversations, not sales (OUT-4). Decided by Chaco (simulated by Claude).
- **EXC-5** Client names or client work, including design partners until they agree in writing to be named. Because naming a client or partner without consent breaks trust (TERM-client) (RSK-4, OUT-4). Decided by Chaco (simulated by Claude).
- **EXC-6** Anything published without the founder's sign-off. Because every post is the founder's word on an unreleased platform (CON-2). Decided by Chaco (simulated by Claude).
- **EXC-7** Quoting more than 10 lines of a skill file. Because licensing is undecided; showing what a run produced is fine, publishing the skill itself is not (TERM-proprietary-content) (CON-4, RSK-3). Decided by Chaco (simulated by Claude).

**Done state.** After 12 weeks there is a public body of Agent Alchemy content at the agreed cadence on all three channels, a log showing cadence and hours each week, and a list of design-partner conversations that started from it.

**Final artifacts**
- Content plan (this spec and its origin PRD)
- Weekly content calendar
- Weekly results log

## 5. When
**Why now.** The platform's primitives, ideation skill and first worked examples were defined this week, so there is a concrete story to tell, and spec-driven development is an active conversation among developers right now.

**Moments the problem occurs**
- A new skill
- example or primitive is finished
- Each calendar day (the X slot)
- A question from a reader or a design partner

**Target window.** 12 weeks starting the week of 2026-10-12

**Appetite.** 5 founder hours a week for 12 weeks, set by Chaco

## 6. Where
- Developers' X timelines
- The YouTube Shorts feed
- The Agent Alchemy blog
- Links shared in developer communities

**Existing systems in play**
- Agent Alchemy blog (status open in Q-1)
- Agent Alchemy YouTube channel (Q-1)
- Agent Alchemy X account (Q-1)
- AI Specification Platform project workspace

**Jurisdictions.** Each channel's terms of service, including any AI-content disclosure rules

## 7. Constraints
| ID | Type | Constraint | Negotiable | Source |
|---|---|---|---|---|
| CON-1 | time | Marketing hours, replies included, are at most 5 a week | no | Clarify Q3 and Q12 |
| CON-2 | organizational | Nothing is published without the founder's sign-off | no | Clarify Q7 and the human-in-the-loop principle |
| CON-3 | brand | Content describes the platform as it is today (early, evolving) and never overclaims | no | Ideation principle evidence over eloquence |
| CON-4 | legal | Proprietary skill content is not published verbatim until licensing is decided | yes | Skill license: Proprietary (ideation-spec SKILL.md); open question Q-2 |
| CON-5 | business | Channels are the blog, YouTube Shorts and X | yes | The original idea |
| CON-6 | business | Cadence: one X post each calendar day, two Shorts each week, one blog post every second week | yes | Clarify Q8 (replaces Q4) and Q10 |

## 8. Landscape
### Existing features
| Feature | Today | Gap |
|---|---|---|
| The platform's own worked examples | IDEA-2026-0001 and the customer-onboarding example already show spec workflows end to end | Written for people inside the project, not shaped for any public channel |

### Alternatives and competitors
| Alternative | Type | Strengths | Weaknesses | Verified |
|---|---|---|---|---|
| Do nothing (build first, market at launch) | do-nothing | All time goes to building | No audience or design partners at launch; The story is told by others first | yes |
| Post when inspired | substitute | No planning overhead | Inconsistent presence, the pattern EV-2 describes; No way to tell what is working | yes |
| Weekly questions-to-content routine from the book | substitute | Simple weekly rhythm; Grounded in real audience questions | Assumes a stream of customer questions that a pre-launch product does not have yet | yes |
| AI clip repurposing services (for example Opus Clip) | indirect-competitor | Turn one long recording into many short vertical clips | Need a long recording to start from; Clips still need founder review for accuracy | yes |
| Social scheduling and drafting services (for example Typefully) | indirect-competitor | Draft and queue X posts and threads ahead of time | Schedule what exists; do not decide what to say | yes |
| Hire a freelancer or agency | build-vs-buy | Frees founder time | Excluded for now (clarify Q5); Outsiders cannot yet speak for an unreleased platform | yes |

**Differentiation.** The plan is itself an Agent Alchemy specification: each week's content is drafted from the platform's real specs and runs, and the planning artifacts are themselves publishable. The tools above help produce or schedule posts; none decides what to say or ties each post to real work, so they are complements, not substitutes.

## 9. Assumptions
| ID | Assumption | Risk if wrong | How we will validate | Status |
|---|---|---|---|---|
| ASM-1 | One 90-minute recording a week yields 7 X posts, 2 Shorts and half a blog post of usable material | high | Count usable pieces from the first two Monday recordings | untested |
| ASM-2 | With drafting agents, the agreed cadence fits in 5 marketing hours a week: 90 minutes recording, 3 hours editing and sign-off, 30 minutes replying | high | Log hours per channel for the first two weeks; if over, drop to one Short a week before touching X | untested |
| ASM-3 | The target developers and product leaders are reachable on X and YouTube Shorts | medium | Compare follows, replies and clicks by channel at week 4 | untested |
| ASM-4 | Showing real spec runs is interesting enough to follow | medium | Engagement on run-based posts versus opinion posts at week 4 | untested |

## 10. Risks
| ID | Category | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| RSK-1 | delivery | The agreed cadence still exceeds 5 hours a week and posting stops | medium | high | Hours logged from day 1; a pre-agreed order of cuts (second Short, then blog to monthly) keeps X daily and CON-1 intact |
| RSK-2 | ethical | Heavily AI-drafted daily posts read as filler and erode trust (ACT-6) | medium | high | Founder edits every post; say plainly when content is AI-assisted; prefer fewer real posts |
| RSK-3 | compliance | Publishing proprietary skill content or breaking a channel's AI-content disclosure rules | low | high | CON-4; check each channel's rules before the first post |
| RSK-4 | privacy | A client name or client detail slips into a post | low | high | Exclusion in scope; sign-off checklist item |
| RSK-5 | value | Content attracts general AI enthusiasts rather than the developers and product leaders who could become design partners | medium | medium | Track who engages and who asks for conversations (OUT-4) |
| RSK-6 | adoption | Shorts get little reach for a new channel with no history | medium | medium | Review at week 4 and drop or reshape the weakest channel |

## 11. Sensitive information
Categories: Unreleased platform roadmap, Proprietary skill content, Client names and work. Handling: Describe the platform's ideas, not its proprietary files verbatim; never name clients; founder sign-off on every post.

## 12. Success criteria
| ID | Criterion | Measure | Threshold | Outcome | Evaluated by |
|---|---|---|---|---|---|
| SC-1 | The agreed cadence holds | steady weeks: Monday-to-Sunday weeks in which 7 X posts, 2 Shorts and, in blog weeks, the blog post appeared, divided by weeks elapsed | at least 10 of 12 weeks | OUT-1 | metric |
| SC-2 | Marketing stays within the time appetite | founder hours on marketing per week, from the weekly log | 5 hours or less in at least 10 of 12 weeks | OUT-2 | metric |
| SC-3 | An audience forms | new followers on X, YouTube subscribers and blog email signups since the first post, with the share from developers, tech leads and product leaders reported each week | at least 200 by day 90 | OUT-3 | metric |
| SC-4 | Teams ask to try Agent Alchemy | design-partner conversations started from content, as defined in TERM-design-partner-conversation | at least 5 by day 90 | OUT-4 | human |
| SC-5 | Posts show real work, not filler | share of a random sample of 5 posts each week, picked by the founder across the three channels, that trace to a named spec, run or example and make no overclaim | all 5 posts, every week | OUT-3 | llm-judge |

## 13. Open questions
| ID | Question | Owner | Blocking |
|---|---|---|---|
| Q-1 | Do a blog, a YouTube channel and an X account for Agent Alchemy already exist, and what are their follower counts today? | Chaco | no |
| Q-2 | How much of the proprietary skill content may be shown publicly before licensing is decided? | Chaco | no |
| Q-3 | Is the Agent Alchemy name cleared for public use on all three channels? | Chaco | no |

### Glossary
The words this spec relies on, pinned down by asking the W's of each. Deferred cells are questions for the next phase.

| Term | Means | Used by | Serves | Open or deferred |
|---|---|---|---|---|
| **daily posts** (qualifier) | Only X is daily: one X post each calendar day, weekends included (weekend posts are scheduled ahead). Shorts and the blog are not daily. | CAP-1, CON-6 | OUT-1 | none |
| **post** (noun) | One piece published under the Agent Alchemy name: on X a standalone post or the first post of a thread (replies do not count); on YouTube a Short of 30 to 60 seconds; on the blog an article of at least 800 words. | CAP-1, CAP-3, CAP-5, CON-6, SC-1, SC-5 | OUT-1, OUT-3 | how: How are posts scheduled, and where is each post tagged with the spec, run or example it came from? |
| **sustainable** (qualifier) | Kept up for the whole 12-week window without breaking the 5-hour limit. | OUT-1, OUT-2 | OUT-1, OUT-2 | none |
| **steady** (qualifier) | A week counts as steady when all of that week's planned posts appeared: 7 X posts, 2 Shorts and, in blog weeks, the blog post. OUT-1 and SC-1 both count steady weeks. | OUT-1, CAP-1 | OUT-1 | none |
| **week** (noun) | A calendar week, Monday to Sunday. Week 1 starts Monday 2026-10-12. | OUT-2, SC-1, SC-2, SC-5, CON-1 | OUT-1, OUT-2, OUT-3 | none |
| **practical specification pattern** (phrase) | One technique a developer can apply to their next agent brief the same day, shown on a real run. | CAP-3 | OUT-3 | none |
| **on track** (qualifier) | A goal is on track when the week's figure meets the threshold pro-rated to the weeks elapsed (200 followers in 90 days is about 15 a week). | CAP-6 | OUT-1, OUT-2, OUT-3, OUT-4 | none |
| **overclaim** (verb) | To present as working something the platform does not do today, or a result nobody has measured. | CON-3, SC-5 | OUT-3 | none |
| **real work** (phrase) | Content that traces to a named spec, run, skill or worked example in the project. | SC-5, CAP-2 | OUT-1, OUT-2, OUT-3 | none |
| **filler** (noun) | A post that traces to no spec, run or example, or repeats generic AI advice. | SC-5 | OUT-3 | none |
| **design-partner conversation** (noun) | A team, through its product owner, engineering manager or tech lead, asks to try Agent Alchemy on their own work, and their first message cites or follows a post. | OUT-4, CAP-4, SC-4 | OUT-4 | how: How do readers ask for a conversation on each channel, and where are conversations logged? |
| **marketing hours** (noun) | Founder time spent recording, editing, signing off and replying to comments and messages. Replies are capped at 30 minutes a week inside the 5 hours. | CON-1, OUT-2, SC-2 | OUT-2 | how: Where are hours logged each day so the Monday review can read them? |
| **followers** (noun) | Someone who newly follows on X, subscribes on YouTube, or signs up for blog email after the first post. Everyone counts toward 200; the share who are developers, tech leads or product leaders is reported each week. | OUT-3, SC-3 | OUT-3 | how: How is the target-audience share estimated from follower profiles? |
| **sign off** (verb) | The founder approves each post in the weekly batch before it is scheduled. A post without sign-off does not go out, and its slot counts as missed. | CAP-5, CON-2 | OUT-1 | how: How does the founder review and approve a batch, and with which checklist? |
| **sample** (noun) | Five posts a week, picked at random by the founder across the three channels. All five must pass SC-5. | SC-5 | OUT-3 | none |
| **client** (noun) | An organization the founder works for outside Agent Alchemy, and any design partner until they agree in writing to be named. | EXC-5 | OUT-4 | none |
| **proprietary skill content** (phrase) | The files inside the Agent Alchemy skills: SKILL.md, step and workflow files, prompts and schemas. Describing the ideas and showing what a run produced is fine; quoting more than 10 lines of a skill file is not. | CON-4, EXC-7 | (bound) | none |
| **recording** (noun) | A 90-minute screen and voice recording, every Monday morning, of the founder walking through the week's real work. In a week where nothing was finished, the founder walks through an in-progress spec or a failed run; the slot is never skipped. | CAP-2 | OUT-1, OUT-2 | how: How is the recording captured and cut into Shorts and X posts? |
| **cadence** (noun) | The posting schedule in CON-6. | CAP-6, CON-6 | OUT-1, OUT-2, OUT-3, OUT-4 | none |
| **spec** (noun) | A versioned specification that states desired state and governs the work done against it. | OUT-3, CAP-3 | OUT-3 | none |
| **run** (noun) | One execution of a spec workflow, with its artifacts and events. | SC-5 | OUT-3 | none |
| **skill** (noun) | A reusable procedural capability an agent loads, such as ideation-spec. | CON-4 | (bound) | none |
| **example** (noun) | A worked example kept inside a skill as evidence of a real run. | SC-5 | OUT-3 | none |

**Plain words** (ordinary meaning, confirmed by Chaco (simulated by Claude)): advertising, against, agencies, agree, agreed, all, answer, any, anything, appeared, appetite, apply, ask, because, body, breaks, brief, building, calendar, can, cannot, causes, comments, consent, costs, counts, decided, decision, defined, describes, divided, drawn, each, early, earns, elapsed, email, events, evolving, extra, fine, following, forms, freelancers, go, goals, goes, hide, holds, honest, including, invisible, itself, keep, launch, leaders, learn, left, licensing, lines, list, little, log, make, messages, minute, missed, monday, monday-to-sunday, most, named, names, needs, new, numbers, outsiders, own, pages, paid, percent, picked, plan, planned, plus, presence, pricing, pro-rated, produced, public, quoting, random, reach, read, replying, reported, review, sales, scheduled, see, sell, showing, signups, slot, something, speak, spent, start, stay, stream, struggles, takes, targets, teams, tests, their, time, time-poor, today, trace, trust, try, turn, undecided, unreleased, went, whether, word, worth, would, writing

## 14. Ideation gate
**Recommendation: go-with-conditions** (weighted score 73.6/100)

| Dimension | Score | Rationale |
|---|---|---|
| problem validity | 3/5 | The time constraint is directly observed (EV-1) and the inconsistency pattern is documented (EV-2), but audience reach is an assumption (EV-4) |
| value | 3/5 | Clear benefit to the founder and two audiences with targets, none measured yet; audience target is the owner's choice, not derived |
| actor clarity | 5/5 | Primary, two secondary, approver, agent, negative and system actors, each with jobs, pains, gains and a value proposition |
| differentiation | 3/5 | Honest that tools are complements; the dogfood angle (content from real runs) is distinctive but untested |
| viability | 3/5 | Cheap, no spend, fits the go-to-market need; business case rests on untested reach |
| feasibility signal | 4/5 | The constraints are now compatible: CON-6 is negotiable and sized to CON-1, with a pre-agreed order of cuts; ASM-1 and ASM-2 remain untested |
| risk posture | 4/5 | Top risk re-rated with a mitigation that respects the constraints; ethical, privacy and compliance risks mitigated by sign-off and CON-4 |
| strategic fit | 5/5 | Directly advances finding design partners, with a strong why-now (primitives and skills just defined) |
| spec quality | 5/5 | No contradictions left; OUT-1 and SC-1 now count the same steady weeks; every vague word in a statement has a defined term; traceable IDs; no how |

| Hard gate | Pass |
|---|---|
| problem evidenced | yes |
| primary actor with value prop | yes |
| measurable success criteria | yes |
| exclusions stated | yes |
| no blocking open questions | yes |
| no blocking open terms | yes |
| every capability serves a why | yes |
| every outcome has a capability | yes |
| boundaries reasoned and human decided | yes |
| accountable owner | yes |
| no how leakage | yes |
| critical dimensions at least 3 | yes |

**Conditions to proceed**
- raise problem_validity (scored 3/5)
- raise value (scored 3/5)
- raise differentiation (scored 3/5)
- raise viability (scored 3/5)

## 15. Decision (human)
**approved-with-conditions** by Chaco (simulated by Claude) (Agent Alchemy founder) on 2026-10-10.

The cadence fits the time I have, every word the plan relies on means one thing, and the order of cuts is agreed in advance. The remaining low scores need evidence we only get by publishing, so run it as a four-week experiment.

- Log hours and cadence every week from day 1 (SC-1, SC-2)
- Week 4 review: test ASM-1 to ASM-4 and decide whether Shorts stay
- Answer Q-1 (channel status and day-1 counts) before the first post

**Decision records.** PDR-IDEA-2026-0002-001, PDR-IDEA-2026-0002-002 (latest governs; see `decisions/` in the run).

## 16. Handoff
**Next phase.** experiment

**Trace IDs the next phase must preserve.** OUT-1, OUT-2, OUT-3, OUT-4, ACT-1, ACT-2, ACT-3, ACT-6, CAP-1, CAP-2, CAP-4, CAP-5, CON-1, CON-2, CON-3, CON-4, CON-6, SC-1, SC-2, SC-3, SC-4, SC-5, PDR-IDEA-2026-0002-002, TERM-daily, TERM-post, TERM-sustainable, TERM-steady, TERM-week, TERM-practical-pattern, TERM-on-track, TERM-overclaim, TERM-real-work, TERM-filler, TERM-design-partner-conversation, TERM-marketing-hours, TERM-follower, TERM-sign-off, TERM-sample, TERM-client, TERM-proprietary-content, TERM-recording, TERM-cadence, TERM-spec, TERM-run, TERM-skill, TERM-example

**Deferred how questions for the next phase**
- How are posts scheduled, and where is each post tagged with the spec, run or example it came from?
- How do readers ask for a conversation on each channel, and where are conversations logged?
- Where are hours logged each day so the Monday review can read them?
- How is the target-audience share estimated from follower profiles?
- How does the founder review and approve a batch, and with which checklist?
- How is the recording captured and cut into Shorts and X posts?
- How is the Monday recording captured and cut into Shorts and X posts, and with which tools?
- How do drafting agents receive the week's specs and the brand rules, and how does the founder edit and sign off?
