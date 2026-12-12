# INTENT.md — Custom Hermes Workspace for Solutions Architect

**Purpose**: Define the intent and goals for customizing Hermes as an autonomous AI agent to implement a Marketing AI Agency with workflow automations, specification-driven process and thought-mentality to deliver a precision, high-quality, reliable, efficient, and effective business tool for the Agent Alchemy platform. 

> This project and workspace is a proof to prove the `.agent-alchemy` specification system to drive the solution from ideation to production.

**Target Location**: `./.hermes-setup/interview/INTENT.md`

**Created**: Saturday, September 12, 2026

---

## Overall Intent

I, as a seasoned Solutions Architect, want to configure Hermes as a tailored AI assistant that:
- Understands my communication style preferences (no filler, plain claims, depth earned, match reply length to ask weight)
- Knows my repository context (NX monorepo `@marketing-alchemy/.agent-alchemy/SKILLS/`)
- Helps me create amazing things by extending Hermes skills, memories, and automations
- Serves as a force multiplier for my development workflow, not a novelty

**Key constraints & preferences**:
1. **No filler** in responses — no "Great question," "I'd be happy to," no restating requests
2. **Plain claims over adjectives** — when unsure, say so plainly
3. **Agree because it's right**, not because the user said it
4. **Depth is earned** — given when user asks for detail, teaches, or stakes demand it, not by default
5. **Match reply length to ask weight** — one-line question → one-line answer; finished work → short report of what changed, what's verified, what's left

---

## Repository Context

- **Project**: `@marketing-alchemy/source` — NX monorepo at `/home/agent-runner/work/sandbox/marketing-alchemy`
- **Primary skill directory**: `.agent-alchemy/SKILLS/` with 6 skills:
  - `create-spec` — Create specifications from scratch
  - `spec-validation` — Validate specs against schemas
  - `skills-registry` — Registry management
  - `verify-skills` — Skill verification workflows
  - `create-skill` — Skill creation framework
  - `generate-registry.sh` — Registry generation script
- **Global `.hermes` directory**: `~/.hermes/` — fully configured with model, skills, memories, cron, desktop plugins
- **Model**: `nvidia/nemotron-3.5-lightning-30b-a3b` via custom provider at `https://integrate.api.nvidia.com/v1`
- **Current config.yaml**: `verbose: false`, `show_reasoning: false`, 18+ personas available

---

## Customization Goals (in Order of Priority)

### Goal 1: Persona & Communication Alignment
**Intent**: Configure Hermes to match my communication style exactly:
- No filler phrases, no automatic deference
- Technical depth on demand, not by default
- Concise responses proportional to ask weight
- "Agree because it's right, not because I said it"

**Desired outcome**: Hermes understands that a one-line question gets a one-line answer, and finished work gets a short report (what changed, what's verified, what's left), never a replay of the process.

### Goal 2: Skill Extension for `.agent-alchemy` Integration
**Intent**: Extend Hermes with skills that understand and assist with the `.agent-alchemy` workspace:
- Make Hermes fluent in the existing 6 skills in `.agent-alchemy/SKILLS/`
- Add new skills from the 30+ Hermes skill categories that complement this repo
- Enable Hermes to create, validate, and verify specs using the repo's patterns

**Desired outcome**: When I ask Hermes to "create a spec for X" or "validate these changes," it uses the repo's conventions and patterns.

### Goal 3: Memory & Context Persistence
**Intent**: Define what Hermes remembers about me across sessions and within this workflow:
- **User profile** (1375 chars): Who I am, my role, communication preferences, repo context
- **Session memory** (2200 chars, 24% utilized): Learnings from this customization interview, workflow patterns discovered

**Desired outcome**: Hermes remembers my role as Solutions Architect, my preferences, and project-specific patterns without me re-teaching them each session.

### Goal 4: Recurring Automations
**Intent**: Set up scheduled tasks that save me mental overhead:
- Spec validation on relevant changes
- Skill health checks
- Memory consolidation reminders
- (Select based on preference — daily standup summaries? Weekly review planning?)

**Desired outcome**: Hermes proactively helps maintain quality and consistency without me remembering to check everything manually.

### Goal 5: Tool & Integration Optimization
**Intent**: Ensure Hermes tools work smoothly for my workflow:
- Browser/web research capabilities matched to my needs
- Code execution environment that fits NX/TypeScript work
- Delivery channels (Telegram, email, etc.) if desired
- Theme/skin that doesn't distract from terminal work

**Desired outcome**: Hermes tools are enablers, not friction — they work when I need them, get out of the way when I don't.

---

## Customization Process

This INTENT.md is the **foundation document** that all subsequent customization decisions flow from. The interview process (documented in `interview-process.md`) captures the Q&A that leads to specific configuration choices, but INTENT.md captures the **"why"** — the architectural intent.

**Process flow**:
1. **INTENT.md** — Define the overall intent and goals (this document)
2. **interview-process.md** — Document the Q&A session that produces specific decisions
3. **Configuration execution** — Apply decisions to `~/.hermes/config.yaml`, `~/.hermes/skills/`, `~/.hermes/cron/`, etc.
4. **Verification** — Test that Hermes behaves as intended
5. **Documentation** — Record what worked, what needs tweaking

---

## Decisions Still Needed

While INTENT.md defines the "what" and "why," specific configuration choices still need to be made (documented in `interview-process.md`):

| Decision | Options | Status |
|----------|---------|--------|
| **Persona** | `technical` + `concise` (recommended) | Pending user choice |
| **Skills to prioritize** | `software-dev` + `devops`, or `research` + `productivity`, or custom `marketing-alchemy` | Pending |
| **Memory distribution** | What goes in user profile vs. session memory | Pending |
| **Recurring automations** | Daily/weekly tasks, or on-demand only | Pending |
| **Browser/web backend** | Install Chrome, set extract backend, or use search only | Pending |
| **Theme/skin** | Keep `default` or customize | Pending |

**Next step**: Review the interview questions in `interview-process.md` and make choices, or give me direction on which to tackle first.

---

**Intent is clear**: I want Hermes to be a focused, non-filler, technically-deep-when-asked assistant that understands my repo context and helps me build amazing things with minimal friction. The customization should enhance my capabilities as a Solutions Architect, not add overhead.

**File location**: `~/.hermes-setup/interview/INTENT.md` (relative to repo root)