# Term analysis: W's for every noun and verb

> "Users should receive notifications when relevant activity occurs on their projects."
> Grammatically complete. As a specification, nearly useless.

Source: Chaco's annotated page from *Agentic Specification Systems* (2026-10-13, project thread "nouns and verbs"). Handwritten: underline the nouns and verbs, then "Ask W's?" of each. This note proposes how the platform makes that a reusable, checkable step. Status (2026-10-13): implemented in the skills (glossary and plain words in the envelope, full coverage, value tracing, human-decided boundaries, `extract-terms` library step, `vague-qualifiers` lexicon, `terms_resolved` check, `specflow.py terms`, gate rule `no_blocking_open_terms`; ideation workflow 2.1). Worked re-run: `ideation-skill/runs/IDEA-2026-0002-r2/` and its story page https://claude.ai/artifact/5ZNTPeqWd2W8i5wDq9UzL8. The DomainLanguage kind and promotion are not built yet.

## Why it is worth building

The ideation skill already asks the W's, but of the **idea as a whole**: the IdeationSpec has one `why`, one `who`, one `what`, one `when`, one `where`. That catches a missing section. It does not catch a sentence that has every section and still hides five undefined words, which is the failure on Chaco's page.

Asking the W's **per term** fixes that, and it is mechanical enough for an agent to do and for the engine to check:

| Level | Question | Catches | Today |
|---|---|---|---|
| Spec | Does the spec answer who, what, when, where, why? | A missing section | `w5-framework.md`, schema, clarify step |
| Term | Does every noun, verb and qualifier the spec relies on answer the W's that apply to it? | A vague word inside a complete section | Nothing |

It also gives the platform two things it lacks:

1. **A glossary that travels.** Defined terms become the shared language (DDD's ubiquitous language) that every child spec inherits through lineage, so requirements, design and tests use "notification" to mean the same thing.
2. **A bridge to assertions.** A term defined well enough becomes testable. Nouns become entities and data, verbs become events and actions, qualifiers become rules or metrics. "Relevant activity" defined as a list of event types is one `AS-*` away from a test.

## The method

1. **Extract** the terms from each statement (requirement, capability, problem statement, success criterion).
2. **Classify** each term by part and role. Three parts matter, not two:
   - **Nouns**: actors (*users*), objects (*notifications*), scopes (*projects*).
   - **Verbs**: actions an actor takes or receives (*receive*), events that happen (*occurs*).
   - **Qualifiers**: adjectives, adverbs, possessives and quantifiers (*relevant*, *their*, *all*, *fast*). These are where most vagueness lives. Chaco put a "?" over *relevant* and underlined *their*; both are qualifiers.
3. **Ask only the W's that apply** to the term's role (matrix below), so one sentence yields five to ten sharp questions, not twenty-five generic ones.
4. **Record** each answer with who answered and when, or mark the cell open, deferred or not applicable.
5. **Rewrite** the statement in defined terms. The original stays as provenance.
6. **Gate**: a spec cannot pass its phase exit while a term used by a `must` statement has a blocking open cell.

### Which W's apply to which role

| Role | Who | What | When | Where | Why | How (later phases) |
|---|---|---|---|---|---|---|
| Actor (noun) | Which types exactly? Who is excluded? | What distinguishes them? | When do they become or stop being one? | Which org, region, segment? | Why are they in scope? | |
| Object (noun) | Who creates, owns, sees it? | What is it: form, variants, contents? | Lifecycle: created, expires? | Where does it live or appear? | What is it for? | Channel, format |
| Scope (noun) | Who belongs to it? | What are its boundaries? | When does membership start, end? | | | |
| Action (verb) | Who does it, to whom? | Done to what? What is the result? | What triggers it? How often? | In which channel or place? | What outcome does it serve? | Mechanism |
| Event (verb) | Who or what causes it? | Which kinds count? | When is it detected? | Where does it happen? | Why does anyone care? | |
| Qualifier | Relevant *to whom*? | By what rule or measure? | Over what window? | | Why that threshold? | |

The How column is not asked in ideation. Following `w5-framework.md`, a how answer there is recorded as a next-phase question. In requirements and design the same glossary gets its How cells filled. That is the "right time" part of the platform: **each phase declares which cells must be answered before its gate passes**, and the glossary accumulates answers across phases instead of being rewritten.

## Worked example: the notification requirement

Chaco's annotations, as the step would record them:

| Term | Part / role | Chaco's mark | Key W's | Open questions (ideation) |
|---|---|---|---|---|
| Users | noun / actor | who | Who | Every project member, or only assignees, watchers, owners? Guests and external collaborators? |
| receive | verb / action | underlined twice | Who, When, Where (How later) | Received where: in the product, or outside it too? Immediately, or in a digest? Can the user opt out? |
| notifications | noun / object | underlined | What, When | What does one contain? Does it expire, need acknowledgement, or stay in a history? |
| relevant | qualifier | ? | Who, What | Relevant to whom, by what rule? Every comment, or only mentions, assignments, status changes, deadlines? |
| activity | noun / event | event | What, Who | Which kinds of activity count? Does a user's own activity notify them? |
| occurs | verb / event | when | When | At the moment of the change, or when it is detected? What about bulk changes (100 tasks moved at once)? |
| their projects | qualifier + noun / scope | scope / how | Who, What | "Their" means member, owner or follower? Archived projects included? |

Chaco wrote "how" next to *projects*. In ideation that becomes a next-phase question ("How should project membership be resolved for notification routing?"), not an answer.

After one clarify round (answers illustrative), the step produces:

```yaml
glossary:
  - id: TERM-notification
    text: notification
    part: noun
    role: object
    definition: A message telling one project member that a change needing their attention happened on a project they belong to.
    w:
      what:  { answer: "Names the change, the project, who made it and a way to open it.", answered_by: Chaco, date: 2026-10-13 }
      when:  { answer: "Kept in the member's history for 90 days.", answered_by: Chaco, date: 2026-10-13 }
      where: { status: deferred, next_phase_question: "Which channels deliver notifications (in-app, email, push)?" }
    used_by: [CAP-1]
  - id: TERM-relevant-activity
    text: relevant activity
    part: qualifier+noun
    role: event
    definition: One of four changes on a project, made by someone other than the recipient.
    examples: [the member is assigned a task, the member is @mentioned, a task they own changes status, a task they own passes its due date]
    counter_examples: [a comment on a task they do not own or watch, their own changes]
    w:
      who:  { answer: "Relevant to the assignee, the mentioned person, or the task owner.", answered_by: Chaco, date: 2026-10-13 }
      what: { answer: "The four event kinds above; nothing else in the first release.", answered_by: Chaco, date: 2026-10-13 }
    used_by: [CAP-1]
  - id: TERM-their-projects
    text: their projects
    part: qualifier+noun
    role: scope
    w:
      who: { status: open, blocking: true, question: "Does following a project (without being a member) count?" }
    used_by: [CAP-1]
```

Rewritten capability (ideation level, still no how):

> **CAP-1** A project member learns, without checking the project, that they were assigned a task, @mentioned, or that a task they own changed status or passed its due date, within minutes of it happening. They are not told about their own changes or about tasks they have no part in.

Downstream, the requirements phase fills the deferred cells and turns terms into assertions:

```yaml
assertions:
  - { id: AS-4, type: test, statement: Each of the four relevant-activity kinds produces exactly one notification for the right member, traces: [CAP-1, TERM-relevant-activity] }
  - { id: AS-5, type: test, statement: A member's own change never notifies them, traces: [TERM-relevant-activity] }
  - { id: AS-6, type: metric, statement: 95% of notifications are available within 2 minutes of the change, traces: [CAP-1] }
```

## Ubiquitous language: where the glossary lives

Ideation is where the ubiquitous language **starts**, but it is not where it **lives**. Two layers:

- **Spec glossary** (`glossary` in any spec): the terms one spec relies on, with the W answers gathered for it. Working notes, scoped to that spec and its lineage.
- **Domain language** (a standalone spec kind, `DomainLanguage`, one per bounded context): the approved, versioned vocabulary every spec, agent and artifact in that context uses. It outlives any single idea or run.

Flow: a step proposes terms in the spec glossary; when the spec is approved (the PDR at `decide`, or `handoff`), new or changed terms are promoted to the domain language as a reviewed change, and the PDR records it. Later specs inherit defined terms from the domain language instead of re-asking, and only open what is new or contested. Requirements and design refine terms (filling the How cells); code, tests and assertions use the same names.

Bounded contexts matter because the same word can mean different things: "project" in the project-management context is not "project" in billing. Each `DomainLanguage` declares its context, and a term can map to its counterpart in another context instead of being merged with it.

The platform has a domain language of its own, and it already exists informally: the seven primitives in `primitives.md` (Specification, Agent, Skill, Tool, Context, Artifact, Event) plus Assertion, PDR, Step, Phase and Workflow are its first entries.

## The why decides scope, and every word is accounted for

Added 2026-10-13 after Chaco's note: *"What is not done is as important as what is done."* The why is the basis for value, so it says both what should be done and what should not. Doing work no outcome asks for is over-execution. Leaving an outcome undelivered is under-execution. Scope and boundaries emerge while the spec is written, so a human has to gatekeep them.

Three rules now enforce this (ideation workflow 2.2):

1. **Full term analysis.** Every content word in the key statements, inclusions and exclusions included, must be one of three things: a glossary term, a word the spec already defines elsewhere (`defined_elsewhere`: actor names, contexts, systems), or a **plain word**. A plain word means its ordinary sense here, and a named human confirms the `plain_words` list. Function words come from `library/lexicons/stopwords.txt`. Quantifiers, possessives and modals (all, each, their, can) are deliberately left out of that list, so a person has to look at them. The engine check is `terms_resolved` with `coverage: full`. A meaningful word wrongly confirmed as plain is the remaining way scope slips in, so the plain list is what the reviewer reads.
2. **Value tracing.** The gate's hard gates `every_capability_serves_a_why` and `every_outcome_has_a_capability` catch over- and under-execution. Each term's `serves` is computed through the statements that use it, and a term that serves nothing is flagged.
3. **Boundaries are decided by a human.** Each inclusion and exclusion is a boundary item (`INC-n`, `EXC-n`) with `because`, `refs` to the outcome, constraint or risk it rests on, and `decided_by` (a human). The scope step requires human review. When a term answer moves scope, its cell carries `scope: in|out` and must name the `INC-*`/`EXC-*` it changes. That forces emerging scope through the human gate. Hard gate: `boundaries_reasoned_and_human_decided`.

On the marketing re-run, the full analysis found 112 unaccounted words beyond the 19 vague ones. Most were plain, but four were real gaps: the size of the SC-5 sample, who counts as a client (design partners), how much skill content may be quoted, and what one weekly sitting produces in an empty week. Three term answers moved scope (INC-4, EXC-5, EXC-7). The original approved plan now fails the gate, because none of its nine boundaries says why.

## How it fits the platform

**Primitive.** A glossary is part of a Specification (like assertions), not a new primitive. Terms are durable desired meaning; the extraction is ephemeral execution.

**Schema.** Add `$defs.term` to the base envelope (`spec-envelope.schema.json`) and an optional top-level `glossary` array, so every spec kind can carry one, exactly as `assertions` was added. Ids are `TERM-<slug>`; `used_by` points at `CAP-*`, `REQ-*`, `SC-*`; assertions may list `TERM-*` in `traces`.

**Reusable step.** One library step, `extract-terms`, written once in `spec-workflow` and referenced by any workflow (steps never name their neighbours, so it drops into ideation, requirements, modernization or onboarding unchanged):

```yaml
kind: StepDefinition
metadata: { id: extract-terms, title: Pin down the words }
spec:
  responsibility: Find the nouns, verbs and qualifiers the spec relies on and ask the W's that apply to each.
  executor: agent
  output: { kind: Glossary, owns: [glossary] }
  instructions: |
    Extract terms from every statement the phase relies on. Classify part and role. Ask only the W's in the role matrix
    that the current phase requires, at most 7 questions per round, qualifiers first. Inherit terms already defined in
    parent specs or the domain glossary instead of re-asking. Record answers with answered_by and date; never invent one.
  checks:
    - { name: terms-found, type: min_items, path: glossary, min: 1 }
  human_review: required
```

In ideation it runs after `capture-idea` and feeds `clarify`, so clarify asks term questions ("relevant to whom?") instead of only the generic bank.

**Gate.** One new engine check type, so the rule is the same in every workflow:

```yaml
- { name: terms-resolved, type: terms_resolved, require: [who, what, when], for: must }
```

It fails when a term used by a `must` statement has an open blocking cell among the W's the phase requires. Ideation requires who, what and why; requirements adds when, where and how. A companion **vagueness lexicon** (`relevant`, `appropriate`, `timely`, `user-friendly`, `fast`, `secure`, `all`, `etc.`, `as needed`, `should be able to`), shared like `how-leak.txt`, flags qualifiers. Unlike the how-leak lint it does not forbid the word; it requires the word to have a glossary entry.

**Events.** Each round appends `terms.extracted` and `terms.resolved` events to the run, so it is visible which terms were defined by whom.

## Guardrails

- **Question explosion** is the main risk. Ask only applicable cells, cap at 7 per round, rank qualifiers and blocking terms first, and inherit known terms.
- **Not every noun matters.** Terms used only by `could` or `wont` statements are recorded but never block.
- **Humans answer.** The agent extracts and asks; it may propose defaults, but an unanswered cell stays open or becomes an assumption (`ASM-*`), never a silent definition.
- **No NLP dependency.** A model does the extraction; the engine only checks structure and the lexicon, so results stay deterministic at the gate.

## Implementation steps (if approved)

1. `$defs.term` and `glossary` in `spec-envelope.schema.json`; `glossary` allowed in the IdeationSpec schema.
2. `spec-workflow/library/steps/extract-terms.step.yaml` and `lexicons/vague-qualifiers.txt`.
3. `terms_resolved` check type in `specflow.py`, plus events.
4. Wire into `ideation.workflow.yaml` between `capture-idea` and `clarify`; add the notification sentence as a test fixture.
5. `DomainLanguage` spec kind and promotion on approval; seed one for the platform from `primitives.md`.
6. Re-run IDEA-2026-0002 to see what it would have caught.
