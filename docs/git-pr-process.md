# Git & PR Process — Agent Alchemy + Hermes

## Overview
This document describes the git branching model, commit conventions, and pull request process for the Agent Alchemy + Hermes specification-driven development system.

## Repository Structure

| Remote | URL | Purpose |
|---|---|---|
| `origin` | `https://github.com/margot-agentalchemy/marketing-alchemy.git` | Margot's fork — working branch for this session |
| `upstream` | `https://github.com/agent-alchemy-ai/marketing-alchemy.git` | Maintainer repo — source of truth for new features |

## Branch Model

| Branch | Origin | When to Use |
|---|---|---|
| `main` | Both | Production-ready state; only updated via merged PRs |
| `feature/*` | Local only | New feature development (e.g., `feature/marketing-engine-spec-driven`) |
| `fix/*` | Local only | Bug fixes and specification corrections |

### Branch Naming Convention
- Features: `feature/short-description` (e.g., `feature/marketing-engine-spec-driven`)
- Fixes: `fix/short-description` (e.g., `fix/spec-validation-gate`)

## Daily Workflow

### 1. Start a New Feature
```bash
# Ensure main is up-to-date
git checkout main
git pull upstream main

# Create feature branch
git checkout -b feature/short-description

# Make changes (specs, skills, configs, etc.)
# ... edit files ...
```

### 2. Commit Changes
Follow **conventional commit** syntax. The commit message format is:

```
<type>(<scope>): <subject>
<body>
```

**Types:**
- `feat` — new feature
- `fix` — bug fix
- `docs` — documentation changes
- `style` — formatting, missing semi-colons, etc. (no functional change)
- `refactor` — code refactor, no bug fix / feature change
- `test` — adding missing tests or correcting tests
- `chore` — maintenance, dependency updates, config changes

**Scope** is optional and should describe the area of change (e.g., `marketing-engine`, `hermes-config`, `specs`).

**Subject** must be short (50 chars max), imperative, lowercase, no period at end.

**Body** (optional) — more detail, what changed and why.

**Footer** (optional) — breaking changes (`BREAKING CHANGE: ...`) or issue references (`See: #123`).

**Good commit message:**
```
feat(marketing-engine): add specification-driven development system

- .hermes/ config at repo working level with Margo persona (SOUL.md)
- 5 specification files under .agent-alchemy/specs/products/marketing-engine/
- .agent-alchemy/SKILLS/marketing-engine/SKILL.md — harness-agnostic abstraction
- .hermes-setup/integration-brief.md — integration evaluation doc
- Skills registry updated via generate-registry.sh
```

**Bad commit message:**
```
fixed stuff
```
fixed stuff
```

### 3. Push and Create PR
```bash
git push origin feature/short-description
```

Then create PR via GitHub CLI or web:
```bash
gh pr create --title "feat: short description" \
  --body "## Description

What changed and why.

## Checklist

- [ ] Specification quality checklist passed
- [ ] Validation gates cleared
- [ ] CI gate (`yarn specs:validate`) passed
- [ ] No node_modules changes committed
- [ ] Hermes config (.hermes/) reviewed
- [ ] Skill abstractions documented

## SDLC Evaluation

| Role | Check |
|---|---|
| Product Manager | Specs created before code; acceptance criteria present |
| AI Engineer | Harness abstraction (1 wrapper script per tool) |
| Marketing Strategist | Margo persona alignment; validation gates |
| DevOps | CI gate passed; no node_modules pollution |
| Security | Guardrails compliant; no secrets in spec files |

## Pull Request Template

```markdown
# PR Title

## What
What changed and why.

## Why
How this fulfills the specification-driven development goals.

## SDLC Evaluation
- Product Manager: ✅ Specs before code
- AI Engineer: ✅ Harness abstraction documented
- Marketing Strategist: ✅ Margo persona aligned
- DevOps: ✅ CI gate passed
- Security: ✅ Guardrails compliant

## Checklist
- [ ] `yarn specs:validate` passes
- [ ] No node_modules changes committed
- [ ] .hermes/ config reviewed
- [ ] Skill abstractions reviewed
- [ ] ESCALATION TRIGGERS documented

## Reviewers
@username (product)
@username (ai-engineering)
@username (marketing)
```

## Code Quality Gates

| Gate | Command | Must Pass |
|---|---|---|
| **Spec validation** | `yarn specs:validate` | No frontmatter drift; guardrail compliance |
| **Unit tests** | `yarn test` (if applicable) | All existing tests pass |
| **Lint** | `yarn lint` (if applicable) | No new lint errors |
| **CI** | GitHub Actions | All checks green |

## PR Review Checklist

### For Reviewers

| Area | Question |
|---|---|
| **Specifications** | - Are all 5 spec files present?<br>- Do MUST-NOTS and ESCALATION TRIGGERS make sense?<br>- Are acceptance criteria clear? |
| **Skills** | - Is the harness abstraction (CREATE/REVIEW/IMPROVE) documented?<br>- Does 1 wrapper script per new AI tool suffice?<br>- Is the skill registry updated? |
| **Hermes Config** | - Is .hermes/SOUL.md aligned with Margo persona?<br>- Is config.yaml model/runtime appropriate?<br>- Are skill categories correct? |
| **CI/Validation** | - Does yarn specs:validate pass?<br>- Are there new guardrail violations?<br>- Is the workflow documented? |
| **Git Hygiene** | - Commit messages follow convention?<br>- Branch name descriptive?<br>- No node_modules changes?<br>- All remotes configured? |

### For Creator

Before requesting review:
1. Run `yarn specs:validate` locally — fix any failures
2. Ensure no node_modules or unrelated files in the commit
3. Verify the .hermes/ config is correct for this session
4. Check that the integration-brief.md in .hermes-setup/ is updated
5. Confirm all 5 specification files have proper frontmatter (`meta:`, `id:`, `title:`, `phase:`, `tags:`)

## Release Process

### When to Create a Release
1. PR merged to `main` branch
2. All quality gates passed (`yarn specs:validate`, tests, lint)
3. No critical ESCALATION TRIGGERS outstanding

### Release Tagging
```bash
# On maintainer repo
git checkout main
git pull upstream main
git tag v1.0.0 -m "feat: marketing-engine spec-driven development system"
git push upstream v1.0.0
```

## Troubleshooting

### Common Issues

| Problem | Solution |
|---|---|
| `Push rejected — fetch first` | `git pull upstream main` then `git push origin feature/your-branch` |
| `Rebase conflict` | Resolve conflicts manually: `git add <file>`, then `git rebase --continue` |
| `yarn specs:validate fails` | Check frontmatter completeness in all .specification.md files; verify guardrails.json compliance |
| `Git remote not configured` | `git remote add upstream https://github.com/agent-alchemy-ai/marketing-alchemy.git` |
| `PR template not filled` | Copy the PR template from this doc and fill all sections |

### Git Configuration Checklist
- [ ] `git config user.name` set correctly (Margot or contributor name)
- [ ] `git config user.email` set correctly
- [ ] GH CLI authenticated: `gh auth status` shows active token with `repo` scope
- [ ] Both remotes configured: `git remote -v` shows `origin` + `upstream`
- [ ] `.gitignore` excludes `node_modules`, `.env`, credential files

### If PR is Rejected
1. Review reviewer comments
2. Make required changes in the feature branch
3. `git add`, `git commit --amend` (or new commits)
4. `git push origin feature/your-branch` — PR updates automatically
5. Request review again

## Ethical & Safety Guardrails

### Specification Guardrails
- **MUST-NOTS** in architecture spec: What the system must NOT do
- **ESCALATION TRIGGERS**: Conditions that halt execution for human review
- **guardrails.json**: Machine-readable constraint boundaries
- No specification deviation allowed — validation gates enforce compliance

### Git Safety
- Never commit secrets, API keys, or credential files
- `.gitignore` protects: `.env`, local credentials, node_modules
- Continuous commits and pushes to remote are essential (per ground rules)
- Use GIT to protect and safeguard all workspace resources

### Hermes-Specific
- `.hermes/` config is project-local; do not share credential env vars in commits
- `.hermes-setup/` documents the customization journey — NOT Hermes' config
- SOUL.md is the authoritative persona definition; all responses should align
- Specification-driven development: specs and source code have value and must be guarded