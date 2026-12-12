#!/usr/bin/env python3
"""Ideation spec toolkit.

Subcommands:
  new       Scaffold a new ideation spec from the template.
  validate  Check a spec against the JSON Schema plus cross-reference and HITL rules.
  lint      Flag "how" leakage (implementation detail) in the W sections.
  score     Compute the ideation gate result from evaluation.scores and hard gates.
  render    Render the origin PRD (Markdown) from a spec.
  check     validate + lint + score in one pass (exit 1 on any error).

Requires Python 3.9+ and PyYAML. jsonschema is used when installed; otherwise a
built-in structural check runs. JSON specs are accepted without PyYAML.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "assets" / "schema" / "ideation-spec.schema.json"
TEMPLATE = ROOT / "assets" / "templates" / "ideation-spec.template.yaml"

# ---------------------------------------------------------------- io


def load(path: str) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    if path.endswith(".json"):
        return json.loads(text)
    try:
        import yaml  # type: ignore
    except ImportError:
        sys.exit("PyYAML is required for YAML specs: python3 -m pip install pyyaml (or pass a .json spec)")
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        sys.exit(f"{path}: not a mapping at the top level")
    return _stringify_dates(data)


def _stringify_dates(node):
    if isinstance(node, dict):
        return {k: _stringify_dates(v) for k, v in node.items()}
    if isinstance(node, list):
        return [_stringify_dates(v) for v in node]
    if isinstance(node, (dt.date, dt.datetime)):
        return node.isoformat()
    return node


def walk_strings(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk_strings(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_strings(v, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, node


# ---------------------------------------------------------------- validate

PLACEHOLDER = re.compile(r"<[A-Z_ ]+>|\bTODO\b|\bTBD\b")


def validate(spec: dict) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    try:
        import jsonschema  # type: ignore

        v = jsonschema.Draft202012Validator(schema)
        for e in sorted(v.iter_errors(spec), key=lambda e: list(e.path)):
            loc = "/".join(str(p) for p in e.path) or "(root)"
            errors.append(f"schema: {loc}: {e.message}")
    except ImportError:
        warnings.append("jsonschema not installed; ran built-in required-field check only")
        errors += _required_check(spec, schema, schema, "")

    # An unquoted comma inside a YAML flow mapping or list silently splits a value
    # ("{claim: fast, cheap}" yields a stray key "cheap"). Catch the usual symptoms.
    for path, node in _iter_dicts(spec, ""):
        for k, v in node.items():
            if v is None and isinstance(k, str) and " " in k:
                errors.append(f"{path or '(root)'}: stray key '{k}' looks like text split by an unquoted comma; quote the value")

    s = spec.get("spec", {}) or {}
    status = (spec.get("metadata") or {}).get("status")

    # Cross references: every *_refs / actors entry must point at a defined id.
    ids = set()
    for _, node in _iter_dicts(s):
        if isinstance(node.get("id"), str):
            if node["id"] in ids:
                errors.append(f"duplicate id {node['id']}")
            ids.add(node["id"])
    for path, node in _iter_dicts(s):
        for key in ("actors", "outcome_refs", "evidence_refs"):
            for ref in node.get(key, []) or []:
                if isinstance(ref, str) and re.fullmatch(r"[A-Z]{1,4}-\d+", ref) and ref not in ids:
                    errors.append(f"{path}.{key}: reference {ref} is not defined")
        ref = node.get("outcome_ref")
        if isinstance(ref, str) and ref and ref not in ids:
            errors.append(f"{path}.outcome_ref: reference {ref} is not defined")

    who = s.get("who", {}) or {}
    actors = who.get("actors", []) or []
    if actors and not any(a.get("type") == "primary" for a in actors):
        errors.append("who.actors: at least one actor must be type 'primary'")
    for a in actors:
        if a.get("type") in ("primary", "secondary") and not a.get("value_proposition"):
            errors.append(f"actor {a.get('id')}: value_proposition is empty")

    used_outcomes = {r for c in (s.get("what", {}) or {}).get("capabilities", []) or [] for r in c.get("outcome_refs", []) or []}
    used_outcomes |= {c.get("outcome_ref") for c in s.get("success_criteria", []) or []}
    for o in (s.get("why", {}) or {}).get("desired_outcomes", []) or []:
        if o.get("id") not in used_outcomes:
            warnings.append(f"outcome {o.get('id')} is not traced by any capability or success criterion")

    for e in (s.get("why", {}) or {}).get("problem_evidence", []) or []:
        if e.get("type") == "assumption" and e.get("strength") == "strong":
            warnings.append(f"evidence {e.get('id')}: an assumption cannot be strong evidence")
    ev = (s.get("why", {}) or {}).get("problem_evidence", []) or []
    if ev and all(e.get("type") == "assumption" for e in ev):
        warnings.append("why.problem_evidence: every item is an assumption; the problem is not yet evidenced")

    for alt in (s.get("landscape", {}) or {}).get("alternatives", []) or []:
        if alt.get("type") in ("direct-competitor", "indirect-competitor") and not alt.get("verified"):
            warnings.append(f"landscape: competitor '{alt.get('name')}' is unverified; cite a source and set verified: true")
    if not any(a.get("type") == "do-nothing" for a in (s.get("landscape", {}) or {}).get("alternatives", []) or []):
        warnings.append("landscape.alternatives: include a 'do-nothing' alternative")

    vt = value_trace(spec)
    errors += vt["scope_without_boundary"]
    for t in vt["orphan_terms"]:
        warnings.append(f"glossary {t}: used by no statement, so it serves no why; link used_by or drop it")

    blocking = [q.get("id") for q in s.get("open_questions", []) or [] if q.get("blocking")]

    # Human-in-the-loop rules.
    if status in ("approved", "approved-with-conditions"):
        appr = spec.get("approval")
        if not appr:
            errors.append(f"status is '{status}' but there is no approval record")
        else:
            who_decided = appr.get("decided_by", {}) or {}
            if who_decided.get("kind", "human") != "human":
                errors.append("approval.decided_by must be a human; agents recommend, humans decide")
            if appr.get("decision") != status:
                errors.append(f"approval.decision '{appr.get('decision')}' does not match status '{status}'")
        if blocking:
            errors.append(f"status is '{status}' with blocking open questions: {', '.join(blocking)}")
        if not spec.get("evaluation"):
            errors.append(f"status is '{status}' but the evaluation gate has not been run")

    # Provenance: the governing decision record travels with the handoff.
    decisions = ((spec.get("metadata", {}) or {}).get("lineage", {}) or {}).get("decisions") or []
    handoff = spec.get("handoff") or {}
    if handoff and decisions and decisions[-1] not in (handoff.get("must_preserve") or []):
        warnings.append(f"handoff.must_preserve: add {decisions[-1]}, the decision record the next phase builds on")

    for path, text in walk_strings(spec):
        if PLACEHOLDER.search(text) and not path.endswith("rough_idea"):
            (errors if status in ("in-review", "approved", "approved-with-conditions") else warnings).append(
                f"{path}: unfilled placeholder '{PLACEHOLDER.search(text).group(0)}'")
    return errors, warnings


def _iter_dicts(node, path="spec"):
    if isinstance(node, dict):
        yield path, node
        for k, v in node.items():
            yield from _iter_dicts(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _iter_dicts(v, f"{path}[{i}]")


def _required_check(node, schema, root, path):
    errs = []
    if "$ref" in schema:
        name = schema["$ref"].split("/")[-1]
        schema = root["$defs"][name]
    if schema.get("type") == "object" and isinstance(node, dict):
        for req in schema.get("required", []):
            if req not in node or node[req] in (None, "", []):
                errs.append(f"schema: {path or '(root)'}: '{req}' is required")
        for k, sub in schema.get("properties", {}).items():
            if k in node:
                errs += _required_check(node[k], sub, root, f"{path}/{k}" if path else k)
    elif schema.get("type") == "array" and isinstance(node, list):
        if len(node) < schema.get("minItems", 0):
            errs.append(f"schema: {path}: needs at least {schema['minItems']} item(s)")
        for i, item in enumerate(node):
            errs += _required_check(item, schema.get("items", {}), root, f"{path}/{i}")
    if "enum" in schema and node not in schema["enum"]:
        errs.append(f"schema: {path}: {node!r} is not one of {schema['enum']}")
    return errs


# ---------------------------------------------------------------- lint (how leakage)

LEXICON = ROOT / "workflow" / "lexicons" / "how-leak.txt"
HOW_TERMS = [ln.strip() for ln in LEXICON.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
HOW_RE = re.compile("|".join(f"(?<![\\w.])(?:{t})(?!\\w)" for t in HOW_TERMS), re.IGNORECASE)
LINT_SECTIONS = ("summary.one_liner", "summary.problem_statement", "why", "who", "what", "when", "where", "success_criteria")


def lint(spec: dict) -> list[str]:
    findings = []
    s = spec.get("spec", {}) or {}
    for path, text in walk_strings(s):
        if not path.startswith(LINT_SECTIONS):
            continue
        if path.startswith("where.existing_systems"):
            continue  # naming the systems in play is a where, not a how
        if re.search(r"\.(decided_by|answered_by|refs)\b", path):
            continue  # who decided and what a reason cites are not statements about the idea
        for m in HOW_RE.finditer(text):
            findings.append(f"{path}: '{m.group(0)}' reads as implementation detail ({_clip(text, m)})")
    return findings


def _clip(text, m, width=40):
    a, b = max(0, m.start() - width), min(len(text), m.end() + width)
    return ("…" if a else "") + text[a:b].replace("\n", " ") + ("…" if b < len(text) else "")


# ---------------------------------------------------------------- score

WEIGHTS = {
    "problem_validity": 0.18,
    "value": 0.18,
    "actor_clarity": 0.10,
    "differentiation": 0.10,
    "viability": 0.12,
    "feasibility_signal": 0.08,
    "risk_posture": 0.08,
    "strategic_fit": 0.08,
    "spec_quality": 0.08,
}
CRITICAL = ("problem_validity", "value")


def _boundary_text(b) -> str:
    return b if isinstance(b, str) else b.get("statement", "")


def value_trace(spec: dict) -> dict:
    """The why is the basis for value: it says what should be done and what should not.
    Over-execution: work (a capability, an inclusion, a word) that serves no outcome. Under-execution: an outcome no
    must/should capability delivers. Boundaries (inclusions, exclusions) need a reason and a human who decided them."""
    s = spec.get("spec", {}) or {}
    what = s.get("what", {}) or {}
    outcomes = [o.get("id") for o in (s.get("why", {}) or {}).get("desired_outcomes", []) or []]
    ids = {node["id"] for _, node in _iter_dicts(s) if isinstance(node.get("id"), str)}
    caps = what.get("capabilities", []) or []
    no_why = [c.get("id") for c in caps if c.get("priority") != "wont"
              and not [r for r in c.get("outcome_refs", []) or [] if r in outcomes]]
    delivered = {r for c in caps if c.get("priority") in ("must", "should") for r in c.get("outcome_refs", []) or []}
    undelivered = [o for o in outcomes if o not in delivered]
    unreasoned = []
    for kind in ("inclusions", "exclusions"):
        for i, b in enumerate(what.get(kind, []) or []):
            label = (b.get("id") if isinstance(b, dict) else None) or f"{kind}[{i}]"
            if isinstance(b, str):
                unreasoned.append(f"{label}: no reason and no decider ('{b[:50]}')")
                continue
            gaps = []
            if not b.get("because"):
                gaps.append("no because")
            refs = b.get("refs") or []
            if not refs:
                gaps.append("no refs to a why")
            gaps += [f"ref {r} is not defined" for r in refs if r not in ids]
            if (b.get("decided_by") or {}).get("kind") != "human":
                gaps.append("not decided by a named human")
            if gaps:
                unreasoned.append(f"{label}: {', '.join(gaps)}")
    # Which outcomes each term serves, through the statements that use it.
    serves_of = {o: {o} for o in outcomes}
    for c in caps:
        serves_of[c.get("id")] = set(c.get("outcome_refs", []) or [])
    for c in s.get("success_criteria", []) or []:
        serves_of[c.get("id")] = {c.get("outcome_ref")} if c.get("outcome_ref") else set()
    for c in s.get("constraints", []) or []:
        serves_of[c.get("id")] = {"(bound)"}
    for b in (what.get("inclusions", []) or []) + (what.get("exclusions", []) or []):
        if isinstance(b, dict) and b.get("id"):
            serves_of[b["id"]] = {r for r in b.get("refs") or [] if r in outcomes} or {"(bound)"}
    term_serves, orphan_terms, unbacked_scope = {}, [], []
    for t in spec.get("glossary") or []:
        got = set()
        for u in t.get("used_by") or []:
            got |= serves_of.get(u, set())
        term_serves[t.get("id")] = sorted(x for x in got if x != "(bound)") or (["(bound)"] if got else [])
        if not got:
            orphan_terms.append(t.get("id"))
        for w, cell in (t.get("w") or {}).items():
            if cell.get("scope") and not [r for r in cell.get("refs") or [] if re.fullmatch(r"(INC|EXC)-\d+", r) and r in ids]:
                unbacked_scope.append(f"{t.get('id')}.{w}: moves scope {cell['scope']} but names no decided INC-*/EXC-* boundary")
    return {"capabilities_without_why": no_why, "outcomes_without_capability": undelivered,
            "boundaries_unreasoned": unreasoned, "term_serves": term_serves, "orphan_terms": orphan_terms,
            "scope_without_boundary": unbacked_scope}


def score(spec: dict, lint_findings: list[str] | None = None) -> dict:
    ev = spec.get("evaluation") or {}
    scores = ev.get("scores") or {}
    missing = [k for k in WEIGHTS if k not in scores]
    if missing:
        return {"error": f"evaluation.scores is missing: {', '.join(missing)}"}
    weighted = sum(WEIGHTS[k] * scores[k]["score"] for k in WEIGHTS) / 5 * 100

    s = spec.get("spec", {}) or {}
    vt = value_trace(spec)
    ev_items = (s.get("why", {}) or {}).get("problem_evidence", []) or []
    sc = s.get("success_criteria", []) or []
    hard = {
        "problem_evidenced": any(e.get("type") != "assumption" for e in ev_items),
        "primary_actor_with_value_prop": any(
            a.get("type") == "primary" and a.get("value_proposition") for a in (s.get("who", {}) or {}).get("actors", []) or []),
        "measurable_success_criteria": bool(sc) and all(c.get("measure") and c.get("threshold") not in (None, "") for c in sc),
        "exclusions_stated": bool((s.get("what", {}) or {}).get("exclusions")),
        "no_blocking_open_questions": not any(q.get("blocking") for q in s.get("open_questions", []) or []),
        "no_blocking_open_terms": not any(c.get("status") == "open" and c.get("blocking")
                                          for t in spec.get("glossary") or [] for c in (t.get("w") or {}).values()),
        "every_capability_serves_a_why": not vt["capabilities_without_why"],
        "every_outcome_has_a_capability": not vt["outcomes_without_capability"],
        "boundaries_reasoned_and_human_decided": not vt["boundaries_unreasoned"] and not vt["scope_without_boundary"],
        "accountable_owner": bool(((spec.get("metadata") or {}).get("owner") or {}).get("name")),
        "no_how_leakage": not (lint_findings if lint_findings is not None else lint(spec)),
        "critical_dimensions_at_least_3": all(scores[k]["score"] >= 3 for k in CRITICAL),
    }
    if any(scores[k]["score"] <= 1 for k in CRITICAL):
        rec = "no-go"
    elif not all(hard.values()):
        rec = "revise"
    elif weighted >= 75:
        rec = "go"
    elif weighted >= 60:
        rec = "go-with-conditions"
    elif weighted >= 40:
        rec = "revise"
    else:
        rec = "no-go"

    floor = 3 if rec == "go-with-conditions" else 2
    conditions = [f"raise {k} (scored {scores[k]['score']}/5)" for k in WEIGHTS if scores[k]["score"] <= floor]
    conditions += [f"satisfy hard gate: {k}" for k, ok in hard.items() if not ok]
    conditions += [f"over-execution: {c} serves no outcome" for c in vt["capabilities_without_why"]]
    conditions += [f"under-execution: no must/should capability delivers {o}" for o in vt["outcomes_without_capability"]]
    conditions += [f"boundary: {b}" for b in vt["boundaries_unreasoned"] + vt["scope_without_boundary"]]
    return {
        "weighted_score": round(weighted, 1),
        "hard_gates": hard,
        "recommendation": rec,
        "conditions": conditions,
        "note": "This is a recommendation. A named human records the decision in approval.",
    }


# ---------------------------------------------------------------- render


def render(spec: dict) -> str:
    m = spec.get("metadata", {})
    s = spec.get("spec", {})
    out: list[str] = []
    w = out.append

    def bullets(items, fmt=lambda x: x):
        for i in items or []:
            w(f"- {fmt(i)}")
        if not items:
            w("- _None recorded._")

    w(f"# Origin PRD: {m.get('title')}")
    w("")
    w(f"| Spec | Version | Status | Type | Owner | Sensitivity |")
    w(f"|---|---|---|---|---|---|")
    owner = m.get("owner", {})
    w(f"| {m.get('id')} | {m.get('version')} | {m.get('status')} | {m.get('initiative_type')} | "
      f"{owner.get('name')} ({owner.get('role')}) | {m.get('sensitivity', 'internal')} |")
    w("")
    w("> Generated from the ideation spec. The spec is the source of truth; edit the spec, then re-render.")
    w("> This document states the who, what, why, when and where. The how belongs to later phases.")
    w("")

    sm = s.get("summary", {})
    w("## 1. Summary")
    w(f"**One-liner.** {sm.get('one_liner')}")
    w("")
    w(f"**Problem.** {sm.get('problem_statement')}")
    w("")
    w("<details><summary>Original rough idea (verbatim)</summary>\n")
    w(str(sm.get("rough_idea", "")).strip())
    w("\n</details>\n")

    why = s.get("why", {})
    w("## 2. Why")
    w("### Evidence")
    w("| ID | Claim | Type | Strength | Source |")
    w("|---|---|---|---|---|")
    for e in why.get("problem_evidence", []):
        w(f"| {e.get('id')} | {e.get('claim')} | {e.get('type')} | {e.get('strength')} | {e.get('source', '')} |")
    w("")
    w(f"**Cost of inaction.** {why.get('cost_of_inaction')}")
    w("")
    if why.get("strategic_alignment"):
        w(f"**Strategic alignment.** {why.get('strategic_alignment')}")
        w("")
    w("### Desired outcomes")
    w("| ID | Outcome | Metric | Baseline | Target | Timeframe |")
    w("|---|---|---|---|---|---|")
    for o in why.get("desired_outcomes", []):
        w(f"| {o.get('id')} | {o.get('outcome')} | {o.get('metric')} | {o.get('baseline', '')} | {o.get('target', '')} | {o.get('timeframe', '')} |")
    w("")

    w("## 3. Who: actors and value")
    for a in s.get("who", {}).get("actors", []):
        w(f"### {a.get('id')} {a.get('name')} ({a.get('type')})")
        if a.get("description"):
            w(a["description"])
            w("")
        w(f"**Value proposition.** {a.get('value_proposition', '_none_')}")
        w("")
        for label, key in (("Jobs to be done", "jobs"), ("Pains", "pains"), ("Gains", "gains"),
                           ("Wants", "wants"), ("Benefits", "benefits")):
            if a.get(key):
                w(f"**{label}**")
                bullets(a.get(key))
                w("")
        if a.get("current_alternative"):
            w(f"**Today they:** {a['current_alternative']}")
            w("")

    what = s.get("what", {})
    w("## 4. What")
    w("### Capabilities (solution-agnostic)")
    w("| ID | Capability | Actors | Outcomes | Priority |")
    w("|---|---|---|---|---|")
    for c in what.get("capabilities", []):
        w(f"| {c.get('id')} | {c.get('statement')} | {', '.join(c.get('actors', []))} | {', '.join(c.get('outcome_refs', []))} | {c.get('priority')} |")
    w("")
    def boundary(b):
        if isinstance(b, str):
            return b + " _(no reason recorded)_"
        refs = f" ({', '.join(b.get('refs') or [])})" if b.get("refs") else ""
        who = (b.get("decided_by") or {}).get("name")
        return (f"**{b.get('id')}** " if b.get("id") else "") + b.get("statement", "") + \
            (f". Because {b['because'][0].lower() + b['because'][1:]}" if b.get("because") else "") + refs + \
            (f". Decided by {who}." if who else "")
    w("### In scope")
    bullets(what.get("inclusions"), boundary)
    w("")
    w("### Out of scope (non-goals)")
    w("What is not done is as important as what is done. Each boundary names the why it protects and who decided it.")
    w("")
    bullets(what.get("exclusions"), boundary)
    w("")
    w(f"**Done state.** {what.get('done_state')}")
    w("")
    if what.get("final_artifacts"):
        w("**Final artifacts**")
        bullets(what.get("final_artifacts"))
        w("")

    when = s.get("when", {})
    w("## 5. When")
    w(f"**Why now.** {when.get('why_now')}")
    w("")
    if when.get("trigger_moments"):
        w("**Moments the problem occurs**")
        bullets(when.get("trigger_moments"))
        w("")
    for label, key in (("Target window", "target_window"), ("Appetite", "appetite")):
        if when.get(key):
            w(f"**{label}.** {when[key]}")
            w("")
    if when.get("deadlines"):
        w("**Deadlines**")
        bullets(when["deadlines"])
        w("")

    where = s.get("where", {})
    w("## 6. Where")
    bullets(where.get("contexts"))
    w("")
    if where.get("existing_systems"):
        w("**Existing systems in play**")
        bullets(where["existing_systems"])
        w("")
    if where.get("jurisdictions"):
        w(f"**Jurisdictions.** {', '.join(where['jurisdictions'])}")
        w("")

    w("## 7. Constraints")
    w("| ID | Type | Constraint | Negotiable | Source |")
    w("|---|---|---|---|---|")
    for c in s.get("constraints", []):
        w(f"| {c.get('id')} | {c.get('type')} | {c.get('statement')} | {'yes' if c.get('negotiable') else 'no'} | {c.get('source', '')} |")
    w("")

    land = s.get("landscape", {})
    w("## 8. Landscape")
    if land.get("existing_features"):
        w("### Existing features")
        w("| Feature | Today | Gap |")
        w("|---|---|---|")
        for f in land["existing_features"]:
            w(f"| {f.get('name')} | {f.get('description', '')} | {f.get('gap')} |")
        w("")
    w("### Alternatives and competitors")
    w("| Alternative | Type | Strengths | Weaknesses | Verified |")
    w("|---|---|---|---|---|")
    for a in land.get("alternatives", []):
        w(f"| {a.get('name')} | {a.get('type')} | {'; '.join(a.get('strengths', []))} | {'; '.join(a.get('weaknesses', []))} | {'yes' if a.get('verified') else 'no'} |")
    w("")
    w(f"**Differentiation.** {land.get('differentiation')}")
    w("")

    w("## 9. Assumptions")
    w("| ID | Assumption | Risk if wrong | How we will validate | Status |")
    w("|---|---|---|---|---|")
    for a in s.get("assumptions", []):
        w(f"| {a.get('id')} | {a.get('statement')} | {a.get('risk_if_wrong')} | {a.get('validation')} | {a.get('status', 'untested')} |")
    w("")
    w("## 10. Risks")
    w("| ID | Category | Risk | Likelihood | Impact | Mitigation |")
    w("|---|---|---|---|---|---|")
    for r in s.get("risks", []):
        w(f"| {r.get('id')} | {r.get('category')} | {r.get('description')} | {r.get('likelihood')} | {r.get('impact')} | {r.get('mitigation', '')} |")
    w("")
    si = s.get("sensitive_information") or {}
    w("## 11. Sensitive information")
    if si.get("present"):
        w(f"Categories: {', '.join(si.get('categories', []))}. Handling: {si.get('handling', '')}")
    else:
        w("None identified.")
    w("")

    w("## 12. Success criteria")
    w("| ID | Criterion | Measure | Threshold | Outcome | Evaluated by |")
    w("|---|---|---|---|---|---|")
    for c in s.get("success_criteria", []):
        w(f"| {c.get('id')} | {c.get('statement')} | {c.get('measure')} | {c.get('threshold')} | {c.get('outcome_ref', '')} | {c.get('evaluator', '')} |")
    w("")

    w("## 13. Open questions")
    w("| ID | Question | Owner | Blocking |")
    w("|---|---|---|---|")
    for q in s.get("open_questions", []):
        w(f"| {q.get('id')} | {q.get('question')} | {q.get('owner', '')} | {'yes' if q.get('blocking') else 'no'} |")
    w("")
    if spec.get("glossary"):
        w("### Glossary")
        w("The words this spec relies on, pinned down by asking the W's of each. Deferred cells are questions for the next phase.")
        w("")
        serves = value_trace(spec)["term_serves"]
        w("| Term | Means | Used by | Serves | Open or deferred |")
        w("|---|---|---|---|---|")
        for t in spec["glossary"]:
            pending = [f"{k}: {c.get('next_phase_question') or c.get('question', '')}" + (" (blocking)" if c.get("blocking") else "")
                       for k, c in (t.get("w") or {}).items() if c.get("status") in ("open", "deferred")]
            w(f"| **{t.get('text')}** ({t.get('part')}) | {t.get('definition', '_not defined_')} | {', '.join(t.get('used_by') or [])} | "
              f"{', '.join(serves.get(t.get('id')) or []) or '_nothing_'} | {'; '.join(pending) or 'none'} |")
        if spec.get("plain_words"):
            pw = spec["plain_words"]
            w("")
            w(f"**Plain words** (ordinary meaning, confirmed by {(pw.get('confirmed_by') or {}).get('name', '_nobody_')}): "
              + ", ".join(sorted(pw.get("words") or [])))
        w("")

    ev = spec.get("evaluation")
    w("## 14. Ideation gate")
    if ev and ev.get("scores"):
        res = score(spec)
        w(f"**Recommendation: {res.get('recommendation')}** (weighted score {res.get('weighted_score')}/100)")
        w("")
        w("| Dimension | Score | Rationale |")
        w("|---|---|---|")
        for k in WEIGHTS:
            d = ev["scores"].get(k, {})
            w(f"| {k.replace('_', ' ')} | {d.get('score')}/5 | {d.get('rationale', '')} |")
        w("")
        w("| Hard gate | Pass |")
        w("|---|---|")
        for k, ok in res.get("hard_gates", {}).items():
            w(f"| {k.replace('_', ' ')} | {'yes' if ok else 'NO'} |")
        w("")
        if res.get("conditions"):
            w("**Conditions to proceed**")
            bullets(res["conditions"])
            w("")
    else:
        w("_Not yet evaluated._")
        w("")

    appr = spec.get("approval")
    w("## 15. Decision (human)")
    if appr:
        d = appr.get("decided_by", {})
        w(f"**{appr.get('decision')}** by {d.get('name')} ({d.get('role')}) on {appr.get('date')}.")
        w("")
        w(appr.get("rationale", ""))
        if appr.get("conditions"):
            w("")
            bullets(appr["conditions"])
    else:
        w("_Awaiting a human decision. AI recommends; a named person decides._")
    w("")
    decisions = ((spec.get("metadata", {}) or {}).get("lineage", {}) or {}).get("decisions") or []
    if decisions:
        w(f"**Decision records.** {', '.join(decisions)} (latest governs; see `decisions/` in the run).")
        w("")

    h = spec.get("handoff")
    if h:
        w("## 16. Handoff")
        w(f"**Next phase.** {h.get('next_phase')}")
        w("")
        if h.get("must_preserve"):
            w(f"**Trace IDs the next phase must preserve.** {', '.join(h['must_preserve'])}")
            w("")
        if h.get("next_phase_questions"):
            w("**Deferred how questions for the next phase**")
            bullets(h["next_phase_questions"])
            w("")
    return "\n".join(out).rstrip() + "\n"


# ---------------------------------------------------------------- new


def new(args) -> None:
    text = TEMPLATE.read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    seq = args.seq or 1
    spec_id = f"IDEA-{dt.date.today().year}-{seq:04d}"
    text = (text.replace("<SPEC_ID>", spec_id).replace("<TODAY>", today)
                .replace("<TITLE>", args.title).replace("<INITIATIVE_TYPE>", args.type))
    if args.idea:
        idea = Path(args.idea).read_text(encoding="utf-8") if Path(args.idea).exists() else args.idea
        indented = "\n".join("      " + line for line in idea.strip().splitlines())
        text = text.replace("      <ROUGH_IDEA>", indented)
    dest = Path(args.out)
    if dest.exists() and not args.force:
        sys.exit(f"{dest} exists; pass --force to overwrite")
    dest.write_text(text, encoding="utf-8")
    print(f"created {dest} ({spec_id})")


# ---------------------------------------------------------------- cli


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    n = sub.add_parser("new")
    n.add_argument("--title", required=True)
    n.add_argument("--type", required=True, choices=["new-product", "modernization", "feature"])
    n.add_argument("--idea", help="rough idea text or a path to a file holding it")
    n.add_argument("--seq", type=int, help="sequence number for the spec id")
    n.add_argument("--out", default="ideation-spec.yaml")
    n.add_argument("--force", action="store_true")

    for name in ("validate", "lint", "score", "check"):
        c = sub.add_parser(name)
        c.add_argument("spec")
        c.add_argument("--json", action="store_true", help="machine-readable output")
        if name in ("score", "check"):
            c.add_argument("--write", action="store_true", help="write evaluation.result back into the spec")

    r = sub.add_parser("render")
    r.add_argument("spec")
    r.add_argument("--out", help="write the PRD here instead of stdout")

    args = p.parse_args()
    if args.cmd == "new":
        new(args)
        return 0

    spec = load(args.spec)
    if args.cmd == "render":
        md = render(spec)
        if args.out:
            Path(args.out).write_text(md, encoding="utf-8")
            print(f"wrote {args.out}")
        else:
            print(md)
        return 0

    report: dict = {}
    rc = 0
    if args.cmd in ("validate", "check"):
        errs, warns = validate(spec)
        report["validate"] = {"errors": errs, "warnings": warns}
        rc |= 1 if errs else 0
    if args.cmd in ("lint", "check"):
        findings = lint(spec)
        report["lint"] = findings
        rc |= 1 if (findings and args.cmd == "lint") else 0
    if args.cmd in ("score", "check"):
        res = score(spec, report.get("lint"))
        report["score"] = res
        if "error" in res:
            rc |= 1 if args.cmd == "score" else 0
        elif args.write:
            _write_result(args.spec, res)

    if args.json:
        print(json.dumps(report, indent=2))
        return rc
    if "validate" in report:
        v = report["validate"]
        print(f"VALIDATE  {len(v['errors'])} error(s), {len(v['warnings'])} warning(s)")
        for e in v["errors"]:
            print(f"  ERROR    {e}")
        for x in v["warnings"]:
            print(f"  warn     {x}")
    if "lint" in report:
        print(f"HOW-LEAK  {len(report['lint'])} finding(s)")
        for f in report["lint"]:
            print(f"  how?     {f}")
    if "score" in report:
        res = report["score"]
        if "error" in res:
            print(f"GATE      not scored: {res['error']}")
        else:
            print(f"GATE      {res['recommendation'].upper()}  weighted {res['weighted_score']}/100")
            for k, ok in res["hard_gates"].items():
                print(f"  {'pass' if ok else 'FAIL'}     {k}")
            for c in res["conditions"]:
                print(f"  cond     {c}")
            print(f"  note     {res['note']}")
    return rc


def _write_result(path: str, res: dict) -> None:
    spec = load(path)
    spec.setdefault("evaluation", {})["result"] = {k: res[k] for k in ("weighted_score", "hard_gates", "recommendation", "conditions")}
    if path.endswith(".json"):
        Path(path).write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    else:
        import yaml  # type: ignore
        Path(path).write_text(yaml.safe_dump(spec, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
    print(f"wrote evaluation.result to {path} (comments in the YAML are not preserved)")


if __name__ == "__main__":
    sys.exit(main())
