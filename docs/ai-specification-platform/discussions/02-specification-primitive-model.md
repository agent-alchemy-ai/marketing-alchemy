# Thread: Specification primitive model

- Started: 2026-10-10 16:32 UTC, resolved 2026-10-18
- Output: [`../project-files/platform/primitives.md`](../project-files/platform/primitives.md)
- Exported from the Claude project thread on 2026-12-12. Progress-checklist updates are omitted. Chaco's message is reproduced as written; tab-separated tables were converted to Markdown tables and diagrams placed in code blocks.

---

## Chaco — 2026-10-10 16:32

“A specification tells you what the damn thing is supposed to be; everything else is just arguing with the compiler.”

I understand what you’re after. The words you wrote — specific, specify, specimen, spectacular, special — look related because of the spec- beginning, but they actually come through two different Latin roots. That distinction is interesting.

### The two Latin families

**SPECERE / SPICERE — “to look, see, observe”**

Latin specere (more commonly appearing in compounds as -spicere) means “to look at” or “to see.”

This gives English an enormous family of words:

| Word | Original idea | Modern sense |
|---|---|---|
| specimen | something looked at | representative sample |
| spectacle | something to look at | impressive visual display |
| spectacular | worthy of being seen | striking, impressive |
| spectator | one who looks | observer |
| inspect | look into | examine closely |
| respect | look back at | regard, esteem |
| prospect | look forward | possibility/outlook |
| retrospect | look backward | consideration of the past |
| suspect | look at from below / mistrustfully | distrust |
| aspect | appearance/look | feature or perspective |
| perspective | look through | viewpoint |
| circumspect | look around | cautious |
| introspection | looking inward | self-examination |
| inspection | looking into | examination |
| spectacles | things for looking | eyeglasses |

So specimen, spectacle, and spectacular belong here.

There’s a beautiful conceptual thread:

SPEC → SEE → OBSERVE → EXAMINE → UNDERSTAND

That’s why so many scientific and analytical words contain spec- / spect- / spic-.

⸻

**SPECIES — “kind, form, appearance”**

The other branch comes from Latin species, meaning roughly appearance, form, kind, type.

Importantly, species itself ultimately comes from the same deeper “to see/look” root. The idea was essentially the form or appearance by which something is recognized.

From this branch we get:

species → special → specific → specify → specification

The semantic progression is particularly relevant to software engineering:

```
species
↓
a particular kind/form

special
↓
distinguished from the general

specific
↓
precisely identified or particular

specify
↓
identify something precisely

specification
↓
a precise statement defining what something is or must do
```

And then:

- specifier — one who specifies
- specified — explicitly identified
- specifiable — capable of being specified
- specificity — degree of exactness
- specification — formal definition
- specifications / specs — documented requirements

### Why “specification” is such a good engineering word

Its history essentially carries this idea:

Make the thing’s particular form explicit.

That is remarkably close to what we mean in software architecture.

A requirement says:

> The system needs authentication.

A specification attempts to make that requirement’s exact form observable:

> The system shall authenticate users through OIDC using the configured identity provider and reject requests containing expired access tokens.

You moved from general → particular → specific → specified.

Which leads to an interesting connection with your specification-driven development work:

```
SEE / OBSERVE
     │
     ▼
   SPEC-
     │
     ├───────────────┐
     ▼               ▼
  SPECIES          SPECTARE
  form/kind        to observe
     │               │
     ▼               ├─ spectacle
  SPECIAL            ├─ spectator
     │               ├─ spectacular
     ▼               └─ inspection
  SPECIFIC
     │
     ▼
  SPECIFY
     │
     ▼
SPECIFICATION
     │
     ▼
"define the precise
 form of the thing"
```

And there’s one more derivative particularly relevant to what you’ve been building:

spec → specification

“Spec” isn’t ancient at all. It’s simply the modern abbreviation of specification, especially common in engineering and manufacturing.

So when you name a file:

`authentication.specification.md`

there’s roughly 2,000+ years of linguistic evolution hiding behind that filename:

seeing → appearance → form → kind → particular → precise → explicitly define → specification.

That is a surprisingly good etymological description of what specification-driven engineering is trying to accomplish.

“If you want AI to engineer software instead of merely generating it, give the machine something more durable than a prompt.”

Yes. The idea is stronger if Agent Alchemy treats Specification as a first-class primitive alongside the primitives already emerging in agentic systems.

I would define the core model as:

```
Specification  →  defines WHAT must be true
Agent          →  decides WHO performs the work
Skill          →  defines HOW the agent knows to perform it
Tool           →  defines WHAT the agent can operate
Context        →  provides WHAT the agent knows
Artifact       →  represents WHAT the work produces
Event          →  records WHAT happened
```

Of those, I think you were missing Context, Artifact, and Event.

### The Agent Alchemy primitives

| Primitive | Responsibility | Example |
|---|---|---|
| Specification | Intent, constraints, acceptance criteria, invariants | authentication.specification.md |
| Agent | Autonomous actor responsible for satisfying specifications | AngularImplementationAgent |
| Skill | Reusable procedural capability/instructions | angular-component-development |
| Tool | Executable external capability | GitHub, shell, compiler, Playwright |
| Context | Knowledge supplied to reasoning | architecture docs, codebase, dependency graph |
| Artifact | Durable product created/modified | source code, tests, ADR, migration |
| Event | Immutable evidence of execution | agent started, test failed, PR created |

And there is an important relationship between them:

```
                    ┌───────────────┐
                    │ SPECIFICATION │
                    │               │
                    │ Desired State │
                    └───────┬───────┘
                            │ governs
                            ▼
                     ┌─────────────┐
       Context ─────►│    AGENT    │
                     └──────┬──────┘
                            │ uses
                    ┌───────┴────────┐
                    ▼                ▼
                 SKILLS            TOOLS
                    │                │
                    └───────┬────────┘
                            │
                            ▼
                       ARTIFACTS
                            │
                            │ validated against
                            ▼
                    SPECIFICATION
                            │
                            ▼
                         EVENTS
                    execution evidence
```

This creates something substantially different from the typical:

Prompt → Agent → Tool → Output

Agent Alchemy becomes:

```
                 ┌──────────────┐
                 │ Specification│
                 └──────┬───────┘
                        │
                        ▼
Context ───────────► Agent
                      │
                ┌─────┴─────┐
                ▼           ▼
              Skills       Tools
                │           │
                └─────┬─────┘
                      ▼
                   Artifact
                      │
                      ▼
                  Validation
                      │
               ┌──────┴──────┐
               │             │
             PASS           FAIL
               │             │
               ▼             └────► Agent
             Event                  retry
```

### But the specification is different

I would not make all seven primitives peers conceptually.

The specification occupies a higher position.

An Agent can disappear.

A model can change.

A Skill can be replaced.

A Tool can be replaced.

Context can be reconstructed.

An Artifact can be regenerated.

But the Specification remains the declaration of desired state.

That gives you a powerful invariant:

**Execution is ephemeral. Specification is durable.**

Which leads directly to:

```
Specification
    │
    ├── executed by ──────► Agent
    │
    ├── requires ─────────► Skills
    │
    ├── permits ──────────► Tools
    │
    ├── consumes ─────────► Context
    │
    ├── produces ─────────► Artifacts
    │
    ├── validated by ─────► Assertions
    │
    └── evidenced by ─────► Events
```

Notice I slipped Assertions in there.

I think that’s another important concept, although I would make it subordinate to Specification rather than another top-level primitive.

A specification without something objectively testable risks becoming sophisticated prompting.

For example:

```yaml
specification:
  id: AUTH-001
  intent: Authenticate application users
  requirements:
    - Users authenticate using OIDC.
    - Expired tokens must be rejected.
    - Authentication failures must be observable.
  assertions:
    - type: test
      target: auth.integration.spec.ts
    - type: architecture
      rule: domain-must-not-depend-on-infrastructure
    - type: security
      rule: expired-token-returns-401
```

Now the specification isn’t merely telling an agent what to build.

It defines conditions by which reality can be compared against intent.

That distinction is huge.

### The deeper Agent Alchemy model

I’d therefore reduce the entire platform to seven first-class nouns:

```
SPECIFICATION
AGENT
SKILL
TOOL
CONTEXT
ARTIFACT
EVENT
```

With one fundamental lifecycle:

```
SPECIFY
   ↓
UNDERSTAND
   ↓
PLAN
   ↓
EXECUTE
   ↓
PRODUCE
   ↓
VERIFY
   ↓
EVIDENCE
```

Or expressed as the system:

```
Specification
      ↓
    Agent
      ↓
Skill + Tool + Context
      ↓
   Artifact
      ↓
Verification against Specification
      ↓
    Event
```

And that gives Agent Alchemy a very clean architectural proposition:

**Specifications are the durable primitive that governs ephemeral AI execution.**

That is much stronger than simply saying Agent Alchemy does “spec-driven development.” It defines what a Specification primitive actually means inside an agentic computing model.

## Claude — 2026-10-10 16:33

I'm writing up the seven-primitive model as a reference and checking how the existing ideation and workflow skills line up with it.

## Claude — 2026-10-10 16:36

I saved your framing as the Agent Alchemy reference doc, [primitives.md](../project-files/platform/primitives.md). It covers the seven primitives, why Specification sits above the other six, Assertions as part of a spec, the lifecycle, and how the existing skills line up with each stage. Nothing needs your input.

**Does a spec carry testable assertions?** Only partly. Inside a workflow, every step's `checks` are real assertions, and the engine enforces them. The specs it produces don't carry any assertions about the software built later, though. IdeationSpec success criteria name an evaluator type (metric, test, llm-judge or human) but point at nothing concrete. That's the right call for ideation, because naming a test file there would be deciding the how.

Three small changes I made:
- **Assertions:** the base spec format now has an optional `assertions` list in the shape of your AUTH-001 example. Each entry has a type, target or rule, and `traces` back to the `SC-*` or `REQ-*` it proves. A child spec turns ideation's success criteria into assertions.
- **Events:** every attempt to complete a step now writes to a `events.jsonl` log in the run, including rejected attempts with the reason. Before this, failures left no trace.
- **Wording:** the skill docs now list your seven primitives instead of "agents, skills, providers and models".

Both end-to-end tests pass, and the ideation test now also checks the event log. I rebuilt both zips.

Still missing, in the order I'd do them:
1. Nothing runs assertions against real artifacts yet. A `verify` command would be next.
2. There's no RequirementsSpec, the first kind of spec that would carry assertions.
3. Steps can't declare which tools they're allowed to use, which skills to load or which context to read.
4. An Agent is just a name on the output. It isn't defined anywhere.
