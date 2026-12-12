# Thread: Noun and verb W5 analysis

- Started: 2026-10-13 02:31 UTC, resolved 2026-11-10
- Outputs: [`../project-files/platform/term-analysis.md`](../project-files/platform/term-analysis.md), re-run [`../project-files/ideation-skill/runs/IDEA-2026-0002-r2/`](../project-files/ideation-skill/runs/IDEA-2026-0002-r2/), story page [`../artifacts/asking-the-ws-of-every-word.html`](../artifacts/asking-the-ws-of-every-word.html)
- Exported from the Claude project thread on 2026-12-12. Progress-checklist updates are omitted.

---

## Chaco — 2026-10-13 02:31

I like the concept. of using an analysis of the nouns and verbs. And then using the who, what, when, where, why for each of these to requirements into better specifications, what do you think? Can it be distilled into something useful for our platform or system here?

*Attachment: one photo (see [`../input-photos/2026-10-13-noun-verb-analysis.jpg`](../input-photos/2026-10-13-noun-verb-analysis.jpg))*

## Claude — 2026-10-13 02:31

I'm checking how a noun and verb pass with W5 questions per term fits the existing clarify step and W5 framework.

## Claude — 2026-10-13 02:33

Yes, I think it's one of the most useful ideas you've brought in, and it fills a real gap. Right now the ideation skill asks the W's of the idea as a whole: one who, one what, one why. That catches a missing section. It doesn't catch a sentence like the notification one, which has every section and still leaves five words undefined. Asking the W's of each term catches exactly that, and an agent can do it mechanically while the engine checks the result.

Here's what I'd build. The full design is in [term-analysis.md](../project-files/platform/term-analysis.md).

- **Track three kinds of words, not two.** Nouns and verbs, plus qualifiers like *relevant*, *their* and *all*. That third kind is where most of the vagueness hides. Your "?" over *relevant* and your underline on *their* both landed on one.
- **Only ask the W's that apply.** A small table matches each kind of word to its questions: an actor gets who, an event gets when, a qualifier gets "to whom, and by what rule?" That keeps it to a handful of sharp questions per sentence.
- **Keep a glossary inside the spec.** Each defined term gets an id like `TERM-relevant-activity` and is carried in the spec the same way assertions are. Child specs inherit the terms, and later assertions can point back to the term they test.
- **Make it one reusable step that works in any phase.** In ideation it runs before clarify and asks no how questions. Later phases fill in the how for the same terms, because each phase declares which W's must be answered before its gate passes.
- **Add a check to the gate.** It blocks while a term behind a must-have still has an unanswered question that could change it. A list of vague words (*relevant*, *timely*, *user-friendly*) works like the how-leak list, except it doesn't ban the word. It just requires the word to be defined in the glossary.

The note runs the full method on the notification sentence. That covers each word's questions, the glossary entries, a rewritten requirement, and the tests a later phase would derive from it. Example answers I filled in are marked as illustrative.

I haven't changed either skill package yet. Should I implement it and re-run the Agent Alchemy marketing example to see what it would have caught?

## Chaco — 2026-10-13 02:54 (in project chat, routed here)

Is this where we start to define the ubiquitous language of the system or platform? Is this part of the ideation or a reusable artifact?

## Claude — 2026-10-13 02:55

Yes, this is where the ubiquitous language starts. It isn't owned by ideation, though. It's a reusable artifact that ideation is the first to add to.

I'd split it into two layers:

- **Spec glossary.** These are the terms one spec relies on, plus the W answers gathered while writing it. They're working notes for that spec and the specs that come from it.
- **Domain language.** This is a separate spec kind, one per area of the system, that holds the approved, versioned vocabulary. It outlives any single idea or run.

When a spec is approved, its new or changed terms move up into the domain language. That change gets reviewed, and the decision record notes it. Later specs inherit the defined terms instead of re-asking, so they only open words that are new or disputed. Requirements and design fill in the how for those terms, and code, tests and assertions use the same names.

Keeping one language per area matters because the same word can mean different things in different places. "Project" in project management isn't "project" in billing, so each area keeps its own meaning and links to the other rather than merging them.

The platform's own language already exists informally. The seven primitives (Specification, Agent, Skill, Tool, Context, Artifact, Event), plus Assertion, decision record, Step, Phase and Workflow, would be its first entries.

I added this as a section in [term-analysis.md](../project-files/platform/term-analysis.md), along with an implementation step to set up the platform's own domain language from the primitives.

## Chaco — 2026-10-13 03:00

Yes, please rerun the agent alchemy marketing example. with a lens of a comparison between what is now caught with the new concept of applying the W’s.

Tell the story and show the evidence of clarity

## Claude — 2026-10-13 03:00

Got it. I'll re-run the marketing example with per-term W's and show what's caught now that wasn't before. Reading the original run first.

## Claude — 2026-10-13 03:20

I re-ran the Agent Alchemy marketing example with the W's asked of every word. The [story page](https://claude.ai/artifact/5ZNTPeqWd2W8i5wDq9UzL8) (archived copy: [`../artifacts/asking-the-ws-of-every-word.html`](../artifacts/asking-the-ws-of-every-word.html)) walks through it with before and after evidence.

The main result: in round 1, the gate stopped the plan on its own. Last time it said go-with-conditions, and only your overrule stopped it. This time the new step put two answers on the word "daily posts" side by side: 5 hours a week, and every channel every day. That's 21 pieces at about 14 minutes each. It also found that "daily" meant every day in one place and each working day in another. Both were flagged as blocking, so the gate said revise. Round 1 replays the original files unchanged, so the new step is the only difference.

The plan you approved last time also had 18 vague words with no definition in its key statements. It's down to 0 now, and the page shows seven more gaps it uncovered. For example, the 5 hours left no room for replies, even though design-partner conversations start there. Nobody had said what counts as a post. And the follower target could be met by the wrong audience.

A few things to know before relying on it:
- **The answers are mine.** As in the original run, I answered for you, and each answer is labelled as simulated. The questions are the finding, and the answers are defaults for you to confirm or change.
- **It still took two rounds,** same as the original. What changed is that the stop came from the check rather than from you.
- **The engine only checks vague words by itself.** Nouns and verbs like "post" are found by the agent following the step's instructions.
- **The summary line still says "every day".** That step doesn't re-run in round 2.

This is now built into both skills (ideation workflow 2.1), and the existing tests pass. The original run is untouched. Setting up the shared domain language isn't built yet.

Files:
- [the re-run folder](../project-files/ideation-skill/runs/IDEA-2026-0002-r2/run.yaml)
- [the updated design note](../project-files/platform/term-analysis.md)

## Chaco — 2026-10-13 03:37

We need to consider that the “Why” provides the basis for value - which is an indicator of what should be done and not done. We do not want to over-execute or under-execute. Scope and boundaries are emerging; they require HITL gatekeeping.

> what is not done, is as important as what is done - Chaco

This is why we need a full analysis of the nouns, verbs, and qualifiers!

> The engine checks qualifiers, not nouns and verbs. It finds vague qualifiers using a word list. Nouns and verbs like "post" or "sign off" were found by the agent using the step's instructions. A missed noun would only show up at review.

## Claude — 2026-10-13 03:38

Agreed. I'll make the engine check every noun, verb and qualifier, trace each term and exclusion back to a why, then re-run the example.

## Claude — 2026-10-13 03:53

Done. The engine now accounts for every noun, verb and qualifier, ties every boundary back to a why, and puts scope decisions behind a human. The [story page](https://claude.ai/artifact/5ZNTPeqWd2W8i5wDq9UzL8) has a new section on this, using the same link.

**What changed**
- **Every word.** Each content word in the key statements, including the inclusions and exclusions, has to be a defined term, a name the spec already defines (an actor or a channel), or a plain word you confirm by name. Words like "all", "each", "their" and "can" are deliberately never skipped automatically.
- **The why decides scope.** The gate now fails a capability that serves no outcome (doing too much) and an outcome nothing delivers (doing too little).
- **A human decides each boundary.** Every inclusion and exclusion needs a reason, the outcome or constraint it rests on, and the person who decided it. The scope step now requires your review. If an answer about a word moves scope, it has the same requirement: it must point to a boundary you decided.

**On the marketing plan**
- The plan approved last time had 112 more words nobody had accounted for, on top of the 19 vague ones. Most turned out to be plain, but four were real gaps:
  - **Sample size.** The weekly quality check never said how many posts.
  - **Clients.** "Client" didn't cover design partners, even though the plan's goal is design-partner conversations.
  - **Quoting limit.** Nothing said how much skill content may be quoted while still showing real runs.
  - **Empty weeks.** The weekly recording had no plan for a week where nothing was finished.
- Three answers about words moved scope, and each became a boundary for you to decide: replies now count in the 5 hours, design partners stay unnamed until they agree in writing, and skill-file quotes are capped at 10 lines.
- That plan now fails the gate on its own, because none of its nine boundaries says why.
- The check found no doing-too-much or doing-too-little in this plan.

The new weak point is the plain-word list. The engine now accounts for every word, but a person decides which words are plain, so that list of 130 is what you'd read carefully. As before, the answers are mine, labelled as simulated, for you to confirm.

Both skill packages are rebuilt, the tests pass, and the [design note](../project-files/platform/term-analysis.md) has a new section on this.
