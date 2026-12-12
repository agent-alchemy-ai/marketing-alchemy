#!/usr/bin/env python3
"""specflow: a domain-agnostic engine for specification-driven workflows.

Model (see references/abstractions.md):
  Spec        a versioned, schema-validated document (apiVersion, kind, metadata, ...).
  Subject     the aggregate Spec a workflow builds, section by section.
  Step        one responsibility: reads inputs, writes only the subject paths it owns,
              passes its checks, and gets human review when its definition requires it.
  Phase       a composite of steps with its own exit checks and subject status.
  Workflow    phases plus routes (including loops back) and limits.
  Run         one execution of a workflow on one subject: history, artifacts, state.
  Event       an append-only record of what happened in a run (events.jsonl): started,
              verified, rejected (with the failed checks), decision recorded, halted, completed.
  Decision    a ProductDecisionRecord (PDR) written when a step that declares decision_record
              completes: who decided what, against which recommendation, on what conditions.
              Its provenance chain is append-only, so later stages link what realised it,
              from idea to deployment.

Commands:
  validate-workflow WF            check a workflow definition and its step definitions
  start WF --run DIR --subject-id ID
  next RUN [--json]               brief for the current step (what to think about next)
  scaffold RUN [--out FILE]       write a starting artifact for the current step
  complete RUN (--artifact FILE | --carry) [--by NAME|ROLE|KIND] [--reviewer NAME|ROLE]
  status RUN
  decisions RUN [--backfill]      list the run's PDRs; --backfill writes any missing from history
  link PDR --stage S --ref R      append a provenance link (what realised the decision) to a PDR
       [--kind K] [--traces IDS] [--meets COND-1,...] [--by NAME|ROLE|KIND] [--note TEXT]
  trace PDR                       show a PDR's path from idea to deployment and its open conditions
  terms SPEC [--paths P ...] [--require who,what] [--lexicon FILE] [--allow-blocking] [--full] [--json]
                                  pin-down report: vague words no glossary term defines, open blocking
                                  term cells, required W's still open (default lexicon: library vague-qualifiers);
                                  --full: every content word must be a glossary term or a human-confirmed plain word

Requires Python 3.9+ and PyYAML. Uses jsonschema when installed.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

API_VERSION = "specs.platform/v1alpha1"
ENGINE_PATHS = ("metadata.id", "metadata.status", "metadata.version", "metadata.lineage.decisions")  # managed by the engine
LIBRARY = Path(__file__).resolve().parent.parent / "library"  # reusable steps and lexicons any workflow may reference
SCHEMA_DIR = Path(__file__).resolve().parent.parent / "assets" / "schema"
ENGINE_SCHEMAS = {k: json.loads((SCHEMA_DIR / f"{k}-definition.schema.json").read_text(encoding="utf-8"))
                  for k in ("workflow", "step")}

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    sys.exit("specflow needs PyYAML: python3 -m pip install pyyaml")


# ------------------------------------------------------------------ helpers


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def load(path: Path) -> dict:
    try:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise SystemExit(f"{path}: invalid YAML (quote values containing ', : ?' inside {{ }} or [ ]): {e}")
    return _plain(data)


class _NoAliasDumper(yaml.SafeDumper):
    def ignore_aliases(self, data):  # specs are read by people: repeat values instead of &anchors
        return True


def dump(path: Path, data: dict) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(yaml.dump(data, Dumper=_NoAliasDumper, sort_keys=False, allow_unicode=True, width=110),
                          encoding="utf-8")


def _plain(node):
    if isinstance(node, dict):
        return {k: _plain(v) for k, v in node.items()}
    if isinstance(node, list):
        return [_plain(v) for v in node]
    if isinstance(node, (dt.date, dt.datetime)):
        return node.isoformat()
    return node


def emit(run_dir: Path, event: str, **data) -> None:
    """Append one immutable event to the run's evidence log (events.jsonl)."""
    rec = {"at": now(), "event": event, **{k: v for k, v in data.items() if v is not None}}
    with open(Path(run_dir) / "events.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, default=str) + "\n")


def get_path(doc, path: str, default=None):
    cur = doc
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def set_path(doc: dict, path: str, value) -> None:
    parts = path.split(".")
    cur = doc
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value


def del_path(doc: dict, path: str) -> None:
    parts = path.split(".")
    cur = get_path(doc, ".".join(parts[:-1])) if len(parts) > 1 else doc
    if isinstance(cur, dict):
        cur.pop(parts[-1], None)


def overlaps(a: str, b: str) -> bool:
    return a == b or a.startswith(b + ".") or b.startswith(a + ".")


def leaf_paths(doc, prefix=""):
    """Paths of the deepest dict keys (lists and scalars are leaves)."""
    if isinstance(doc, dict) and doc:
        for k, v in doc.items():
            yield from leaf_paths(v, f"{prefix}.{k}" if prefix else k)
    else:
        yield prefix


def deep_merge(base: dict, patch: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def bump_minor(version: str) -> str:
    try:
        major, minor, _ = (int(x) for x in version.split("."))
        return f"{major}.{minor + 1}.0"
    except ValueError:
        return version


def parse_person(text: str | None, default_kind="human") -> dict | None:
    if not text:
        return None
    parts = [p.strip() for p in text.split("|")]
    return {"name": parts[0], "role": parts[1] if len(parts) > 1 else "", "kind": parts[2] if len(parts) > 2 else default_kind}


# ------------------------------------------------------------------ schema


def subschema(root: dict, path: str) -> dict | None:
    node = root
    for part in path.split("."):
        node = _resolve(root, node)
        props = node.get("properties", {})
        if part not in props:
            return None
        node = props[part]
    node = dict(_resolve(root, node))
    node["$defs"] = root.get("$defs", {})
    return node


def _resolve(root, node):
    while isinstance(node, dict) and "$ref" in node and node["$ref"].startswith("#/$defs/"):
        node = root["$defs"][node["$ref"].split("/")[-1]]
    return node


def schema_errors(instance, schema: dict, where: str) -> list[str]:
    try:
        import jsonschema  # type: ignore

        v = jsonschema.Draft202012Validator(schema)
        return [f"{where}{'/' + '/'.join(map(str, e.path)) if e.path else ''}: {e.message}"
                for e in sorted(v.iter_errors(instance), key=lambda e: list(e.path))]
    except ImportError:
        return _basic_check(instance, schema, schema, where)


def _basic_check(node, schema, root, where):
    errs = []
    schema = _resolve(root, schema)
    if "enum" in schema and node not in schema["enum"]:
        errs.append(f"{where}: {node!r} is not one of {schema['enum']}")
    if schema.get("type") == "object" and isinstance(node, dict):
        for req in schema.get("required", []):
            if req not in node:
                errs.append(f"{where}: '{req}' is a required property")
        for k, sub in schema.get("properties", {}).items():
            if k in node:
                errs += _basic_check(node[k], sub, root, f"{where}/{k}")
    if schema.get("type") == "array" and isinstance(node, list):
        if len(node) < schema.get("minItems", 0):
            errs.append(f"{where}: should have at least {schema['minItems']} item(s)")
        for i, item in enumerate(node):
            errs += _basic_check(item, schema.get("items", {}), root, f"{where}/{i}")
    return errs


# ------------------------------------------------------------------ definitions


class StepDef:
    def __init__(self, path: Path):
        self.path = path
        self.doc = load(path)
        m, s = self.doc.get("metadata", {}), self.doc.get("spec", {})
        self.id = m.get("id")
        self.title = m.get("title", self.id)
        self.responsibility = s.get("responsibility", "")
        self.executor = s.get("executor", "agent")
        self.inputs = s.get("inputs", []) or []
        out = s.get("output", {}) or {}
        self.output_kind = out.get("kind")
        self.owns = out.get("owns", []) or []
        self.output_schema = out.get("schema")
        self.instructions = s.get("instructions", "")
        self.questions = s.get("questions", []) or []
        self.checks = s.get("checks", []) or []
        self.human_review = s.get("human_review", "none")
        self.references = s.get("references", []) or []
        self.allow_carry = s.get("allow_carry", True)
        self.decision = s.get("decision_record")


class Workflow:
    def __init__(self, path: Path):
        self.path = Path(path).resolve()
        self.dir = self.path.parent
        self.doc = load(self.path)
        m, s = self.doc.get("metadata", {}), self.doc.get("spec", {})
        self.id = m.get("id")
        self.title = m.get("title", self.id)
        subj = s.get("subject", {})
        self.subject_kind = subj.get("kind")
        self.subject_api = subj.get("apiVersion", API_VERSION)
        self.subject_schema_path = self.dir / subj["schema"] if subj.get("schema") else None
        self.subject_template = self.dir / subj["template"] if subj.get("template") else None
        self.subject_schema = json.loads(self.subject_schema_path.read_text()) if self.subject_schema_path else {}
        self.lexicons = {k: self.dir / v for k, v in (s.get("lexicons") or {}).items()}
        self.statements = s.get("statements", []) or []  # subject paths holding the statements the spec relies on
        self.defined_elsewhere = s.get("defined_elsewhere", []) or []  # paths whose words count as defined (actor names ...)
        self.phases = s.get("phases", [])
        self.routes = s.get("routes", {}) or {}
        self.limits = s.get("limits", {}) or {}
        self.steps: dict[str, StepDef] = {}
        self.order: list[str] = []
        self.phase_of: dict[str, dict] = {}
        self.load_errors: list[str] = []
        for ph in self.phases:
            for ref in ph.get("steps", []):
                p = self.dir / ref
                if not p.exists():
                    self.load_errors.append(f"phase {ph.get('id')}: step file {ref} not found")
                    continue
                st = StepDef(p)
                self.steps[st.id] = st
                self.order.append(st.id)
                self.phase_of[st.id] = ph

    def index(self, step_id: str) -> int:
        return self.order.index(step_id)

    def is_last_in_phase(self, step_id: str) -> bool:
        ph = self.phase_of[step_id]
        ids = [s for s in self.order if self.phase_of[s] is ph]
        return ids[-1] == step_id


def validate_workflow(wf: Workflow) -> tuple[list[str], list[str]]:
    errors, warnings = list(wf.load_errors), []
    errors += schema_errors(wf.doc, ENGINE_SCHEMAS["workflow"], "workflow")
    if wf.doc.get("kind") != "WorkflowDefinition":
        errors.append("workflow kind must be WorkflowDefinition")
    if not wf.subject_schema:
        errors.append("spec.subject.schema is required")
    seen_ids = set()
    owners: list[tuple[str, str]] = []
    for sid in wf.order:
        st = wf.steps[sid]
        if st.doc.get("kind") != "StepDefinition":
            errors.append(f"{sid}: kind must be StepDefinition")
        if sid in seen_ids:
            errors.append(f"{sid}: step used twice; a step belongs to exactly one phase")
        seen_ids.add(sid)
        if not st.responsibility:
            errors.append(f"{sid}: responsibility is required (one sentence, one job)")
        elif st.responsibility.strip().rstrip(".").count(". ") > 0:
            warnings.append(f"{sid}: responsibility should be one sentence")
        errors += [f"{sid}: {e}" for e in schema_errors(st.doc, ENGINE_SCHEMAS["step"], "step")]
        if not st.output_kind:
            errors.append(f"{sid}: output.kind is required")
        if not st.owns and not st.output_schema:
            errors.append(f"{sid}: a step must own subject paths or declare an output schema")
        for p in st.owns:
            if p in ENGINE_PATHS:
                errors.append(f"{sid}: {p} is managed by the engine and cannot be owned")
            elif wf.subject_schema and subschema(wf.subject_schema, p) is None:
                errors.append(f"{sid}: owned path {p} does not exist in the subject schema")
            for other_sid, op in owners:
                if overlaps(p, op):
                    errors.append(f"{sid}: owns {p}, which overlaps {op} owned by {other_sid} (single responsibility)")
            owners.append((sid, p))
        if st.output_schema and not (st.path.parent / st.output_schema).exists():
            errors.append(f"{sid}: output schema {st.output_schema} not found")
        for inp in st.inputs:
            src = inp.get("step")
            if src not in wf.steps:
                errors.append(f"{sid}: input step {src} is not in the workflow")
            elif wf.index(src) >= wf.index(sid):
                warnings.append(f"{sid}: input {src} comes later; it will only exist on a loop iteration")
        for c in st.checks:
            if c.get("type") in ("forbid_terms", "terms_resolved") and c.get("lexicon") and c.get("lexicon") not in wf.lexicons:
                errors.append(f"{sid}: lexicon {c.get('lexicon')} is not declared")
            if c.get("type") == "terms_resolved" and c.get("stopwords") and c.get("stopwords") not in wf.lexicons:
                errors.append(f"{sid}: lexicon {c.get('stopwords')} is not declared")
            if c.get("type") == "terms_resolved" and not (c.get("paths") or wf.statements):
                errors.append(f"{sid}: terms_resolved names no paths and the workflow declares no statements")
            if c.get("type") not in ("required", "min_items", "forbid_terms", "terms_resolved", "command", "equals"):
                errors.append(f"{sid}: unknown check type {c.get('type')}")
        if st.human_review not in ("none", "optional", "required"):
            errors.append(f"{sid}: human_review must be none, optional or required")
        if st.decision:
            for key in ("outcome", "decided_by", "date", "rationale", "conditions", "recommendation", "recommended_by", "basis"):
                p = st.decision.get(key)
                if p and wf.subject_schema and subschema(wf.subject_schema, p) is None:
                    errors.append(f"{sid}: decision_record.{key} path {p} does not exist in the subject schema")
            if st.executor != "human" or st.human_review != "required":
                warnings.append(f"{sid}: records decisions, so it should be executor: human with human_review: required")
    for sid, route in wf.routes.items():
        if sid not in wf.steps:
            errors.append(f"routes: {sid} is not a step")
            continue
        bad_keys = [k for k in route if k not in ("next", "status", "select", "cases")]
        if bad_keys:
            errors.append(f"routes.{sid}: unknown keys {bad_keys} (note: YAML reads a bare 'on' as true; use 'select')")
        targets = []
        for case in (route.get("cases") or {}).values():
            targets.append(case if isinstance(case, str) else case.get("next"))
        if "next" in route:
            targets.append(route["next"])
        for t in targets:
            if t not in wf.steps and t != "end":
                errors.append(f"routes.{sid}: target {t} is not a step or 'end'")
    for lx, p in wf.lexicons.items():
        if not p.exists():
            errors.append(f"lexicon {lx}: {p} not found")
    return errors, warnings


# ------------------------------------------------------------------ checks


def lexicon_regex(path: Path):
    terms = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    return re.compile("|".join(f"(?<![\\w.])(?:{t})(?!\\w)" for t in terms), re.IGNORECASE)


def lexicon_words(path: Path) -> list[str]:
    return [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]


def walk_strings(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk_strings(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_strings(v, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, node


def _ids(node, out=None):
    out = set() if out is None else out
    if isinstance(node, dict):
        if isinstance(node.get("id"), str):
            out.add(node["id"])
        for v in node.values():
            _ids(v, out)
    elif isinstance(node, list):
        for v in node:
            _ids(v, out)
    return out


ID_RE = re.compile(r"\b(?:[A-Z]{1,4}|TERM)-[A-Za-z0-9-]*\d[A-Za-z0-9-]*\b|\bTERM-[a-z0-9-]+\b")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’-]*[A-Za-z]|[A-Za-z]")
STATEMENT_SKIP_KEYS = {"id", "actors", "outcome_refs", "outcome_ref", "priority", "evaluator", "type", "negotiable",
                       "source", "refs", "decided_by", "date", "status", "risk_if_wrong", "likelihood", "impact"}


def stem(word: str) -> str:
    """A deliberately crude, deterministic normaliser so 'posts', 'posted' and 'post' match one glossary entry."""
    w = word.lower().replace("’", "'")
    w = re.sub(r"'s?$", "", w).strip("'-")
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 5 and w.endswith("ing"):
        w = w[:-3]
    elif len(w) > 4 and w.endswith("ed") and not w.endswith("eed"):
        w = w[:-2]
    elif len(w) > 3 and w.endswith("es") and w[-3] in "sxz":
        w = w[:-2]
    elif len(w) > 2 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    return w.rstrip("e") if len(w) > 4 else w


def word_tokens(text: str):
    for m in WORD_RE.finditer(ID_RE.sub(" ", text)):
        yield m.group(0)


def statement_strings(node, path=""):
    """Like walk_strings, but skips keys that hold ids, enums and bookkeeping rather than statements."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k in STATEMENT_SKIP_KEYS:
                continue
            yield from statement_strings(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from statement_strings(v, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, node


def expand_path(doc, path: str):
    """Values at a dotted path where a segment ending in [] fans out over a list: spec.who.actors[].name."""
    nodes = [doc]
    for seg in path.split("."):
        nxt = []
        fan = seg.endswith("[]")
        key = seg[:-2] if fan else seg
        for n in nodes:
            v = n.get(key) if isinstance(n, dict) else None
            if v is None:
                continue
            nxt.extend(v if fan and isinstance(v, list) else [v])
        nodes = nxt
    return nodes


def coverage_findings(subject: dict, paths, glossary_path="glossary", plain_path="plain_words", stopwords=(), skip=(),
                      also_defined=()):
    """Full analysis: every content word in the statements is a glossary term, a word already defined elsewhere in the
    spec (also_defined, e.g. actor names), or a plain word a named human confirmed means its ordinary sense here."""
    out = []
    glossary = get_path(subject, glossary_path) or []
    covered = set()
    for t in glossary:
        for form in [t.get("text", "")] + list(t.get("aliases") or []):
            covered.update(stem(w) for w in word_tokens(form))
    for ap in also_defined:
        for v in expand_path(subject, ap):
            for _, text in walk_strings(v):
                covered.update(stem(w) for w in word_tokens(text))
    plain = get_path(subject, plain_path) or {}
    plain_set = {stem(w) for w in plain.get("words") or []}
    if plain_set and (plain.get("confirmed_by") or {}).get("kind") != "human":
        out.append(("error", f"{plain_path}: plain words must be confirmed by a named human (confirmed_by.kind: human)"))
    stop = {stem(w) for w in stopwords}
    missing: dict[str, list[str]] = {}
    for p in paths:
        for sp, text in statement_strings(get_path(subject, p), p):
            if skip and sp.startswith(skip):
                continue
            for w in word_tokens(text):
                k = stem(w)
                if not k or k in stop or k in covered or k in plain_set or (len(k) == 1 and k != "x"):
                    continue
                missing.setdefault(k, (w.lower(), []))[1].append(sp)
    for k, (w, where) in sorted(missing.items()):
        more = f" (+{len(where) - 1} more)" if len(where) > 1 else ""
        out.append(("error", f"'{w}' is neither a glossary term nor a confirmed plain word: {where[0]}{more}"))
    return out


def terms_findings(subject: dict, rx, paths, glossary_path="glossary", require=(), allow_blocking=False, skip=()):
    """Pin-down check for the words a spec relies on. Returns [(level, message)].

    error: a vague word (lexicon match) in a gating statement that no defined glossary term covers;
    error: a term covering a match leaves a required W open; error: an open blocking cell (unless allow_blocking);
    error: a term's used_by points at an id that does not exist."""
    out = []
    glossary = get_path(subject, glossary_path) or []
    covers = []  # (surface forms, term)
    for t in glossary:
        forms = [t.get("text", "")] + list(t.get("aliases") or [])
        covers.append(([f.lower() for f in forms if f], t))
    known = _ids(subject)
    for t in glossary:
        for ref in t.get("used_by") or []:
            if ref not in known:
                out.append(("error", f"{t.get('id')}: used_by {ref} does not exist in the spec"))
        for w, cell in (t.get("w") or {}).items():
            if cell.get("status") == "open" and cell.get("blocking"):
                lvl = "warn" if allow_blocking else "error"
                out.append((lvl, f"{t.get('id')} ({t.get('text')}): {w} is open and blocking: {cell.get('question', '')}"))
    if rx is None:
        return out
    for p in paths:
        for sp, text in walk_strings(get_path(subject, p), p):
            if skip and sp.startswith(skip):
                continue
            for m in rx.finditer(text):
                word = m.group(0).lower()
                hits = [t for forms, t in covers if any(re.search(rf"(?<!\w){re.escape(word)}(?!\w)", f) for f in forms)]
                defined = [t for t in hits if t.get("definition") and t.get("status") != "contested"]
                if not defined:
                    why = "has a glossary entry with no definition (or contested)" if hits else "is not defined in the glossary"
                    out.append(("error", f"{sp}: '{m.group(0)}' {why}"))
                    continue
                for t in defined:
                    for w in require:
                        cell = (t.get("w") or {}).get(w) or {}
                        if allow_blocking and cell.get("blocking"):
                            continue  # already reported above; the gate decides
                        if cell.get("status", "open") == "open":
                            out.append(("error", f"{sp}: '{m.group(0)}' relies on {t['id']}, whose {w} is still open"))
    return out


def run_checks(checks, wf: Workflow, subject: dict, ctx: dict) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    for c in checks:
        sev = errors if c.get("severity", "error") == "error" else warnings
        t = c.get("type")
        label = c.get("name", t)
        if t == "required":
            for p in c.get("paths", []):
                if get_path(subject, p) in (None, "", [], {}):
                    sev.append(f"[{label}] {p} is empty")
        elif t == "min_items":
            v = get_path(subject, c["path"]) or []
            if len(v) < c.get("min", 1):
                sev.append(f"[{label}] {c['path']} needs at least {c.get('min', 1)} item(s), has {len(v)}")
        elif t == "equals":
            v = get_path(subject, c["path"])
            if v != c.get("value"):
                sev.append(f"[{label}] {c['path']} must be {c.get('value')!r}, is {v!r}")
        elif t == "forbid_terms":
            rx = lexicon_regex(wf.lexicons[c["lexicon"]])
            skip = tuple(c.get("except", []))
            for p in c.get("paths", []):
                for sp, text in statement_strings(get_path(subject, p), p):  # people and ids are not statements
                    if skip and sp.startswith(skip):
                        continue
                    for m in rx.finditer(text):
                        sev.append(f"[{label}] {sp}: '{m.group(0)}' is not allowed here ({c.get('reason', c['lexicon'])})")
        elif t == "terms_resolved":
            rx = lexicon_regex(wf.lexicons[c["lexicon"]]) if c.get("lexicon") else None
            paths = c.get("paths") or wf.statements
            found = []
            if rx is not None or c.get("coverage") != "full":  # a coverage-only check leaves term rules to its sibling
                found = terms_findings(subject, rx, paths, c.get("glossary", "glossary"),
                                       c.get("require", []), c.get("allow_blocking", False), tuple(c.get("except", [])))
            if c.get("coverage") == "full":
                stop = lexicon_words(wf.lexicons[c["stopwords"]]) if c.get("stopwords") else []
                found += coverage_findings(subject, paths, c.get("glossary", "glossary"), c.get("plain", "plain_words"),
                                           stop, tuple(c.get("except", [])), c.get("also_defined") or wf.defined_elsewhere)
            for level, msg in found:
                (sev if level == "error" else warnings).append(f"[{label}] {msg}")
        elif t == "command":
            cmd = c["run"].format(**ctx)
            proc = subprocess.run(shlex.split(cmd), capture_output=True, text=True, cwd=ctx["workflow_dir"])
            if proc.returncode != 0:
                tail = (proc.stdout + proc.stderr).strip().splitlines()[-12:]
                sev.append(f"[{label}] command failed ({proc.returncode}): {cmd}\n      " + "\n      ".join(tail))
    return errors, warnings


# ------------------------------------------------------------------ runs


class Run:
    def __init__(self, run_dir: Path):
        self.dir = Path(run_dir).resolve()
        self.state = load(self.dir / "run.yaml")
        self.wf = Workflow(Path(self.state["workflow"]))
        self.subject_path = self.dir / "subject.yaml"
        self.subject = load(self.subject_path)

    def save(self):
        dump(self.dir / "run.yaml", self.state)
        dump(self.subject_path, self.subject)

    @property
    def current(self) -> str | None:
        return self.state.get("current")

    def artifact_path(self, step_id: str) -> Path:
        n = self.wf.index(step_id) + 1
        return self.dir / "artifacts" / f"i{self.state['iteration']}-{n:02d}-{step_id}.yaml"

    def latest_artifact(self, step_id: str) -> str | None:
        for h in reversed(self.state["history"]):
            if h["step"] == step_id:
                return h["artifact"]
        return None


def cmd_start(args):
    wf = Workflow(Path(args.workflow))
    errs, _ = validate_workflow(wf)
    if errs:
        print("workflow is invalid; run validate-workflow"); return 1
    run_dir = Path(args.run)
    if (run_dir / "run.yaml").exists() and not args.force:
        print(f"{run_dir} already holds a run; pass --force to restart"); return 1
    first = wf.order[0]
    subject = {"apiVersion": wf.subject_api, "kind": wf.subject_kind,
               "metadata": {"id": args.subject_id, "version": "0.1.0",
                            "status": wf.phase_of[first].get("subject_status", "draft")}}
    state = {"apiVersion": API_VERSION, "kind": "WorkflowRun",
             "workflow": str(wf.path), "workflow_id": wf.id, "subject_id": args.subject_id,
             "started": now(), "status": "running", "current": first, "iteration": 1, "history": []}
    dump(run_dir / "run.yaml", state)
    dump(run_dir / "subject.yaml", subject)
    if args.force:
        (run_dir / "events.jsonl").unlink(missing_ok=True)
    emit(run_dir, "run.started", workflow=wf.id, subject=args.subject_id, step=first)
    print(f"started {wf.id} run for {args.subject_id} in {run_dir}; first step: {first}")
    return 0


def brief(run: Run) -> dict:
    sid = run.current
    st = run.wf.steps[sid]
    ph = run.wf.phase_of[sid]
    inputs = []
    for inp in st.inputs:
        inputs.append({"step": inp["step"], "artifact": run.latest_artifact(inp["step"]),
                       "required": inp.get("required", True), "use": inp.get("use", "")})
    refine = None
    for h in reversed(run.state["history"]):
        if h.get("route_reason") == "loop":
            refine = h["artifact"]
            break
    return {
        "workflow": run.wf.id, "subject": str(run.subject_path), "iteration": run.state["iteration"],
        "phase": ph.get("id"), "phase_purpose": ph.get("purpose", ""),
        "step": sid, "title": st.title, "responsibility": st.responsibility, "executor": st.executor,
        "inputs": inputs, "loop_context": refine,
        "output": {"kind": st.output_kind, "owns": st.owns, "schema": st.output_schema,
                   "write_to": str(run.artifact_path(sid))},
        "instructions": st.instructions.strip(), "questions": st.questions,
        "checks": [c.get("name", c.get("type")) for c in st.checks],
        "human_review": st.human_review,
        "references": st.references,
        "then": "scaffold, fill only the owned paths, then: specflow.py complete RUN --artifact FILE",
    }


def cmd_next(args):
    run = Run(Path(args.run))
    if run.state["status"] != "running":
        print(f"run is {run.state['status']}; nothing to do"); return 0
    b = brief(run)
    if args.json:
        print(json.dumps(b, indent=2)); return 0
    print(f"{b['workflow']} · iteration {b['iteration']} · phase {b['phase']} · step {b['step']} ({b['executor']})")
    print(f"\nResponsibility: {b['responsibility']}")
    print("\nInputs:")
    print(f"  subject so far: {b['subject']}")
    for i in b["inputs"]:
        print(f"  {i['step']}: {i['artifact'] or '(not produced yet)'}{' – ' + i['use'] if i['use'] else ''}")
    if b["loop_context"]:
        print(f"  refinement plan from the last loop: {b['loop_context']}")
    print(f"\nOutput: {b['output']['kind']} owning {', '.join(b['output']['owns']) or '(own schema)'}")
    print(f"  write to {b['output']['write_to']}")
    print(f"\nInstructions:\n{b['instructions']}")
    if b["questions"]:
        print("\nQuestions to ask:")
        for q in b["questions"]:
            print(f"  - {q}")
    print(f"\nChecks: {', '.join(b['checks']) or 'none'}  ·  human review: {b['human_review']}")
    if b["references"]:
        print(f"References: {', '.join(b['references'])}")
    return 0


def cmd_scaffold(args):
    run = Run(Path(args.run))
    sid = run.current
    st = run.wf.steps[sid]
    content: dict = {}
    template = load(run.wf.subject_template) if run.wf.subject_template and run.wf.subject_template.exists() else {}
    for p in st.owns:
        val = get_path(run.subject, p)
        if val is None:
            val = get_path(template, p, {})
        set_path(content, p, copy.deepcopy(val))
    art = {"apiVersion": API_VERSION, "kind": st.output_kind,
           "metadata": {"subject": run.state["subject_id"], "workflow": run.wf.id, "step": sid,
                        "iteration": run.state["iteration"], "created": now(),
                        "produced_by": {"name": "<NAME>", "role": "<ROLE>", "kind": st.executor if st.executor != "either" else "agent"}},
           "inputs": [a for a in (run.latest_artifact(i["step"]) for i in st.inputs) if a],
           "content": content}
    if st.human_review != "none":
        art["review"] = {"by": {"name": "<REVIEWER>", "role": "<ROLE>", "kind": "human"}, "decision": "accepted", "date": "<DATE>", "notes": ""}
    out = Path(args.out) if args.out else run.artifact_path(sid)
    dump(out, art)
    print(f"scaffolded {out}")
    return 0


def cmd_complete(args):
    run = Run(Path(args.run))
    if run.state["status"] != "running":
        print(f"run is {run.state['status']}"); return 1
    wf, sid = run.wf, run.current
    st = wf.steps[sid]
    errors: list[str] = []
    warnings: list[str] = []

    if args.carry and not st.allow_carry:
        emit(run.dir, "step.rejected", step=sid, iteration=run.state["iteration"],
             errors=["carry forward refused (allow_carry: false)"])
        print(f"step {sid} cannot be carried forward (allow_carry: false); it must be redone each iteration")
        return 1
    if args.carry:
        content = {}
        for p in st.owns:
            set_path(content, p, copy.deepcopy(get_path(run.subject, p)))
        art = {"apiVersion": API_VERSION, "kind": st.output_kind,
               "metadata": {"subject": run.state["subject_id"], "workflow": wf.id, "step": sid,
                            "iteration": run.state["iteration"], "created": now(),
                            "produced_by": parse_person(args.by, "agent") or {"name": "specflow", "role": "carry forward", "kind": "agent"},
                            "carried_forward": True},
               "content": content}
    else:
        art = load(Path(args.artifact))
    if args.by:
        art.setdefault("metadata", {})["produced_by"] = parse_person(args.by, "agent")
    if args.reviewer:
        art["review"] = {"by": parse_person(args.reviewer), "decision": "accepted", "date": now()}

    # 1. envelope
    errors += schema_errors(art, json.loads((SCHEMA_DIR / "step-artifact.schema.json").read_text(encoding="utf-8")), "artifact")
    if art.get("apiVersion") != API_VERSION:
        errors.append(f"artifact apiVersion must be {API_VERSION}")
    if art.get("kind") != st.output_kind:
        errors.append(f"artifact kind {art.get('kind')!r} does not match step output kind {st.output_kind!r}")
    if (art.get("metadata") or {}).get("step") not in (None, sid):
        errors.append(f"artifact is for step {art['metadata'].get('step')}, current step is {sid}")
    content = art.get("content") or {}

    # 2. single responsibility: write only owned paths
    if st.owns:
        for lp in leaf_paths(content):
            if lp and not any(lp == o or lp.startswith(o + ".") or o.startswith(lp + ".") for o in st.owns):
                errors.append(f"step {sid} wrote {lp}, outside its responsibility ({', '.join(st.owns)})")
        for o in st.owns:
            if get_path(content, o) is None and not args.carry:
                warnings.append(f"owned path {o} is absent from the artifact; the subject keeps its previous value")

    # 3. own output schema (for content that is not part of the subject)
    if st.output_schema:
        sch = json.loads((st.path.parent / st.output_schema).read_text())
        errors += schema_errors(content, sch, "content")

    # 4. route (needed before checks so status-dependent checks see the right status)
    target, status_override, reason = next_step(wf, sid, content, run.state["iteration"])

    # 5. candidate subject
    candidate = deep_merge(run.subject, {k: v for k, v in content.items()} if st.owns else {})
    for p in ENGINE_PATHS:
        if get_path(run.subject, p) is None:
            del_path(candidate, p)
        else:
            set_path(candidate, p, copy.deepcopy(get_path(run.subject, p)))
    if status_override:
        set_path(candidate, "metadata.status", status_override)
    if wf.subject_schema:
        for p in st.owns:
            if get_path(candidate, p) is not None:
                sch = subschema(wf.subject_schema, p)
                errors += schema_errors(get_path(candidate, p), sch, p.replace(".", "/"))

    # 6. human review
    rev = art.get("review") or {}
    if st.human_review == "required":
        by = rev.get("by") or {}
        if not by.get("name") or str(by.get("name")).startswith("<") or by.get("kind") != "human":
            errors.append(f"step {sid} requires review by a named human (review.by.kind: human, or --reviewer)")
        elif rev.get("decision") not in ("accepted", "accepted-with-changes"):
            errors.append(f"review decision is {rev.get('decision')!r}; the step is not accepted")

    # 7. checks: step checks, then phase exit checks when leaving the phase
    tmp_subject = run.dir / ".candidate-subject.yaml"
    dump(tmp_subject, candidate)
    tmp_art = run.dir / ".candidate-artifact.yaml"
    dump(tmp_art, art)
    ctx = {"subject": str(tmp_subject), "artifact": str(tmp_art), "run": str(run.dir),
           "workflow_dir": str(wf.dir), "step_dir": str(st.path.parent)}
    e, w = run_checks(st.checks, wf, candidate, ctx)
    errors += e
    warnings += w
    leaving_phase = wf.is_last_in_phase(sid) or (target != "end" and target is not None and wf.phase_of.get(target) is not wf.phase_of[sid]) or target == "end"
    if leaving_phase:
        e, w = run_checks(wf.phase_of[sid].get("exit_checks", []), wf, candidate, ctx)
        errors += [f"phase {wf.phase_of[sid]['id']} exit: {x}" for x in e]
        warnings += [f"phase {wf.phase_of[sid]['id']} exit: {x}" for x in w]
    tmp_subject.unlink(missing_ok=True)
    tmp_art.unlink(missing_ok=True)

    # 8. decision record: a step that decides leaves a PDR (validated now, written on commit)
    pdr = None
    if st.decision and not errors:
        contents = history_contents(run) + [(str(run.artifact_path(sid).relative_to(run.dir)), sid, content)]
        pdr, e = build_pdr(run, st, contents, iteration=run.state["iteration"],
                           subject_version=get_path(candidate, "metadata.version"),
                           subject_status=get_path(candidate, "metadata.status"), at=now())
        errors += e

    for x in warnings:
        print(f"  warn   {x}")
    if errors:
        for x in errors:
            print(f"  ERROR  {x}")
        emit(run.dir, "step.rejected", step=sid, iteration=run.state["iteration"],
             produced_by=(art.get("metadata") or {}).get("produced_by"), errors=errors, warnings=warnings or None)
        print(f"step {sid} NOT completed; fix the artifact and run complete again")
        return 1

    # 9. commit
    dest = run.artifact_path(sid)
    dump(dest, art)
    run.subject = candidate
    if pdr:
        record_pdr(run, pdr)
    entry = {"step": sid, "phase": wf.phase_of[sid]["id"], "iteration": run.state["iteration"],
             "artifact": str(dest.relative_to(run.dir)), "completed": now(),
             "produced_by": (art.get("metadata") or {}).get("produced_by"),
             "reviewed_by": (rev.get("by") if rev else None), "next": target}
    if reason:
        entry["route_reason"] = reason
    run.state["history"].append(entry)
    emit(run.dir, "step.verified", step=sid, iteration=run.state["iteration"], artifact=entry["artifact"],
         produced_by=entry["produced_by"], reviewed_by=entry["reviewed_by"], warnings=warnings or None, next=target)
    if pdr:
        emit(run.dir, "decision.recorded", decision=pdr["metadata"]["id"], step=sid, iteration=run.state["iteration"],
             outcome=pdr["spec"]["decision"]["outcome"], decided_by=pdr["spec"]["decision"]["decided_by"],
             supersedes=pdr["metadata"]["lineage"].get("supersedes"), path=f"decisions/{pdr['metadata']['id']}.yaml")

    if target == "end" or target is None:
        run.state.update(status="completed", current=None, finished=now())
        emit(run.dir, "run.completed", subject_status=get_path(run.subject, "metadata.status"))
        print(f"step {sid} completed; workflow completed")
    else:
        if reason == "loop":
            run.state["iteration"] += 1
            run.subject["metadata"]["version"] = bump_minor(run.subject["metadata"].get("version", "0.1.0"))
            if run.state["iteration"] > wf.limits.get("max_iterations", 5):
                run.state.update(status="halted", current=None,
                                 halt_reason=f"iteration limit {wf.limits.get('max_iterations', 5)} reached; a human decides how to proceed")
                run.save()
                emit(run.dir, "run.halted", reason=run.state["halt_reason"])
                print(f"step {sid} completed; run HALTED at the iteration limit")
                return 0
        run.state["current"] = target
        if not status_override:
            st_status = wf.phase_of[target].get("subject_status")
            if st_status:
                run.subject["metadata"]["status"] = st_status
        print(f"step {sid} completed; next: {target}{' (iteration ' + str(run.state['iteration']) + ')' if reason == 'loop' else ''}")
    run.save()
    return 0


# ------------------------------------------------------------------ decisions (PDR)

PDR_SCHEMA = SCHEMA_DIR / "product-decision-record.schema.json"
TRACE_ID = re.compile(r"\b[A-Z]{1,4}-[0-9]+\b(?!-)")


def history_contents(run: Run) -> list[tuple[str, str, dict]]:
    """(artifact, step, content) for each accepted step so far, oldest first."""
    out = []
    for h in run.state["history"]:
        f = run.dir / h["artifact"]
        out.append((h["artifact"], h["step"], (load(f).get("content") or {}) if f.exists() else {}))
    return out


def _resolve_at(contents, path: str | None):
    """The value at a subject path as it stood after the last of `contents`, and the artifact that set it."""
    if not path:
        return None, None
    for art, _, content in reversed(contents):
        v = get_path(content, path)
        if v is not None:
            return copy.deepcopy(v), art
    return None, None


TRACE_RANGE = re.compile(r"\b([A-Z]{1,4})-([0-9]+) to \1-([0-9]+)\b")


def _trace_ids(*texts) -> list[str]:
    """Trace ids named in free text, with ranges such as 'ASM-1 to ASM-4' expanded."""
    seen: list[str] = []
    for t in texts:
        t = t if isinstance(t, str) else json.dumps(t, default=str)
        t = TRACE_RANGE.sub(lambda m: ", ".join(f"{m[1]}-{i}" for i in range(int(m[2]), int(m[3]) + 1)), t)
        for m in TRACE_ID.findall(t):
            if m not in seen:
                seen.append(m)
    return seen


def _pdrs(run_dir: Path) -> list[dict]:
    d = Path(run_dir) / "decisions"
    return [load(f) for f in sorted(d.glob("PDR-*.yaml"))] if d.exists() else []


def build_pdr(run: Run, st: StepDef, contents, iteration: int, subject_version, subject_status, at: str,
              backfilled: bool = False) -> tuple[dict, list[str]]:
    """Assemble a ProductDecisionRecord from the subject paths the step's decision_record names."""
    dr, subj_id = st.decision, run.state["subject_id"]
    val = lambda key: _resolve_at(contents, dr.get(key))[0]
    deciding_artifact = contents[-1][0]
    outcome, decided_by, rationale = val("outcome"), val("decided_by"), val("rationale")
    rec, rec_art = _resolve_at(contents, dr.get("recommendation"))
    conds = val("conditions") or []
    conditions = []
    for i, c in enumerate(conds, 1):
        text = c if isinstance(c, str) else (c.get("statement") or c.get("condition") or json.dumps(c))
        conditions.append({"id": f"COND-{i}", "statement": text, **({"traces": _trace_ids(text)} if _trace_ids(text) else {})})
    follows = None
    if rec is not None:
        follows = (dr.get("agrees") or {}).get(rec, rec) == outcome
    existing = _pdrs(run.dir)
    prior = [p for p in existing if get_path(p, "spec.origin.step") == st.id]
    pid = f"PDR-{subj_id}-{len(existing) + 1:03d}"
    title = _resolve_at(contents, "metadata.title")[0] or get_path(run.subject, "metadata.title") or subj_id
    traces = _trace_ids(rationale or "", *[c["statement"] for c in conditions])
    evidence = [{"kind": "artifact", "ref": deciding_artifact, "note": "the decision as the human recorded it"}]
    if rec_art:
        evidence.append({"kind": "artifact", "ref": rec_art, "note": "the recommendation the human weighed"})
    evidence.append({"kind": "event", "ref": f"events.jsonl#step.verified/{st.id}/i{iteration}"})
    pdr = {
        "apiVersion": API_VERSION, "kind": "ProductDecisionRecord",
        "metadata": {"id": pid, "title": f"{outcome}: {title}", "version": "1.0.0", "status": "accepted", "created": at,
                     **({"backfilled": True} if backfilled else {}),
                     "lineage": {"parent_spec": subj_id, "supersedes": prior[-1]["metadata"]["id"] if prior else None}},
        "spec": {
            "question": (dr.get("question") or "What did {subject} decide?").format(subject=subj_id),
            "origin": {"subject": {"kind": run.wf.subject_kind, "id": subj_id, "version": subject_version, "status": subject_status},
                       "workflow": run.wf.id, "phase": run.wf.phase_of[st.id]["id"], "step": st.id, "iteration": iteration,
                       "run": run.dir.name, "artifact": deciding_artifact},
            **({"options": dr["options"]} if dr.get("options") else {}),
            **({"recommendation": {"value": rec, "by": val("recommended_by") or [], "basis": val("basis") or {},
                                   "artifact": rec_art}} if rec is not None else {}),
            "decision": {"outcome": outcome, "decided_by": decided_by, "date": str(val("date") or at),
                         "rationale": rationale, "follows_recommendation": follows},
            "conditions": conditions,
            "traces": traces,
            "evidence": evidence,
        },
        "provenance": [{"stage": dr.get("stage", "idea"), "kind": "decision", "ref": f"{subj_id}@{subject_version}",
                        "traces": traces, "by": decided_by, "at": at,
                        "note": f"Decided in {run.wf.id}/{st.id}, iteration {iteration}"}],
    }
    errors = []
    if not isinstance(decided_by, dict) or decided_by.get("kind") != "human":
        errors.append(f"[decision-record] {dr.get('decided_by')} must name a human; agents recommend, humans decide")
    errors += [f"[decision-record] {e}" for e in schema_errors(pdr, json.loads(PDR_SCHEMA.read_text(encoding="utf-8")), pid)]
    return pdr, errors


def record_pdr(run: Run, pdr: dict) -> Path:
    pid = pdr["metadata"]["id"]
    dest = run.dir / "decisions" / f"{pid}.yaml"
    dump(dest, pdr)
    lst = get_path(run.subject, "metadata.lineage.decisions") or []
    if pid not in lst:
        set_path(run.subject, "metadata.lineage.decisions", lst + [pid])
    return dest


def pdr_state(pdr: dict, all_pdrs: list[dict]) -> dict:
    pid = pdr["metadata"]["id"]
    superseded_by = [p["metadata"]["id"] for p in all_pdrs if get_path(p, "metadata.lineage.supersedes") == pid]
    met = {c for link in pdr.get("provenance", []) for c in link.get("meets", [])}
    conds = get_path(pdr, "spec.conditions") or []
    return {"status": "superseded" if superseded_by else pdr["metadata"].get("status"), "superseded_by": superseded_by,
            "open": [c for c in conds if c["id"] not in met], "met": [c for c in conds if c["id"] in met]}


def cmd_decisions(args):
    run = Run(Path(args.run))
    if args.backfill:
        have = {(get_path(p, "spec.origin.step"), get_path(p, "spec.origin.iteration")) for p in _pdrs(run.dir)}
        hist = history_contents(run)
        cur_iter = run.state["iteration"]
        major, minor, _ = (int(x) for x in str(get_path(run.subject, "metadata.version", "0.1.0")).split("."))
        for i, h in enumerate(run.state["history"]):
            st = run.wf.steps.get(h["step"])
            if not st or not st.decision or (st.id, h["iteration"]) in have:
                continue
            ver = f"{major}.{minor - (cur_iter - h['iteration'])}.0"
            case = (run.wf.routes.get(st.id, {}).get("cases") or {}).get(_resolve_at(hist[: i + 1], st.decision["outcome"])[0])
            status = case.get("status") if isinstance(case, dict) else None
            pdr, errs = build_pdr(run, st, hist[: i + 1], iteration=h["iteration"], subject_version=ver,
                                  subject_status=status, at=h["completed"], backfilled=True)
            if errs:
                print("\n".join(f"  ERROR  {e}" for e in errs)); return 1
            pdr["metadata"]["created"] = now()
            record_pdr(run, pdr)
            emit(run.dir, "decision.recorded", decision=pdr["metadata"]["id"], step=st.id, iteration=h["iteration"],
                 outcome=pdr["spec"]["decision"]["outcome"], decided_by=pdr["spec"]["decision"]["decided_by"],
                 supersedes=pdr["metadata"]["lineage"].get("supersedes"), path=f"decisions/{pdr['metadata']['id']}.yaml",
                 backfilled=True, decided_at=h["completed"])
            print(f"backfilled {pdr['metadata']['id']} from {h['artifact']}")
        run.save()
    all_pdrs = _pdrs(run.dir)
    if not all_pdrs:
        print("no decisions recorded"); return 0
    for p in all_pdrs:
        s, d = pdr_state(p, all_pdrs), p["spec"]["decision"]
        rec = get_path(p, "spec.recommendation.value")
        over = "" if d.get("follows_recommendation") in (True, None) else f" (overruled recommendation {rec})"
        print(f"{p['metadata']['id']}  {s['status']:<10} {d['outcome']} by {d['decided_by'].get('name')} on {d.get('date')}{over}")
        if s["superseded_by"]:
            print(f"    superseded by {', '.join(s['superseded_by'])}")
        for c in ([] if s["superseded_by"] else s["open"]):
            print(f"    open  {c['id']}  {c['statement']}")
        for c in s["met"]:
            print(f"    met   {c['id']}  {c['statement']}")
    return 0


def cmd_link(args):
    path = Path(args.pdr)
    pdr = load(path)
    split = lambda s: [x.strip() for x in s.split(",") if x.strip()] if s else []
    link = {"stage": args.stage, "kind": args.kind, "ref": args.ref, "traces": split(args.traces), "meets": split(args.meets),
            "by": parse_person(args.by, "human"), "at": now(), "note": args.note}
    link = {k: v for k, v in link.items() if v not in (None, [], "")}
    known = {c["id"] for c in get_path(pdr, "spec.conditions") or []}
    unknown = [c for c in link.get("meets", []) if c not in known]
    if unknown:
        print(f"  ERROR  {', '.join(unknown)} not conditions of {pdr['metadata']['id']} ({', '.join(sorted(known)) or 'none'})"); return 1
    pdr.setdefault("provenance", []).append(link)
    errs = schema_errors(pdr, json.loads(PDR_SCHEMA.read_text(encoding="utf-8")), pdr["metadata"]["id"])
    if errs:
        print("\n".join(f"  ERROR  {e}" for e in errs)); return 1
    dump(path, pdr)
    run_dir = path.resolve().parent.parent
    if (run_dir / "run.yaml").exists():
        emit(run_dir, "decision.linked", decision=pdr["metadata"]["id"], **{k: v for k, v in link.items() if k != "at"})
    print(f"linked {pdr['metadata']['id']} → {args.stage}: {args.ref}")
    return 0


STAGES = ["idea", "discovery", "experiment", "requirements", "design", "build", "verify", "release", "deploy", "operate"]


def cmd_trace(args):
    path = Path(args.pdr)
    pdr = load(path)
    siblings = [load(f) for f in sorted(path.parent.glob("PDR-*.yaml"))]
    s, d = pdr_state(pdr, siblings), pdr["spec"]["decision"]
    o = pdr["spec"]["origin"]
    print(f"{pdr['metadata']['id']} · {s['status']} · {pdr['spec']['question']}")
    print(f"  {d['outcome']} by {d['decided_by'].get('name')} ({d['decided_by'].get('role', '')}) on {d.get('date')}")
    rec = pdr["spec"].get("recommendation")
    if rec:
        print(f"  recommended {rec.get('value')} by {', '.join(p.get('name', '?') for p in rec.get('by') or []) or '?'}"
              f"{'' if d.get('follows_recommendation') else '; the human overruled it'}")
    if get_path(pdr, "metadata.lineage.supersedes"):
        print(f"  supersedes {pdr['metadata']['lineage']['supersedes']}")
    print(f"  origin: {o['subject']['kind']} {o['subject']['id']} v{o['subject'].get('version')} · {o['workflow']}/{o['step']} i{o['iteration']}")
    by_stage: dict[str, list] = {}
    for link in pdr.get("provenance", []):
        by_stage.setdefault(link["stage"], []).append(link)
    print("  idea → deployment:")
    reached = max((STAGES.index(k) for k in by_stage), default=0)
    for stg in STAGES:
        links = by_stage.get(stg, [])
        if not links and STAGES.index(stg) > reached and stg not in ("release", "deploy", "operate"):
            continue
        if not links:
            print(f"    ○ {stg:<12} (not yet)"); continue
        for link in links:
            meets = f" · meets {', '.join(link['meets'])}" if link.get("meets") else ""
            print(f"    ✓ {stg:<12} {link.get('kind', '')} {link['ref']}{meets}")
    for c in s["open"]:
        print(f"  open condition {c['id']}: {c['statement']}")
    return 0


def next_step(wf: Workflow, sid: str, content: dict, iteration: int):
    """Return (target step or 'end', subject status override, reason)."""
    route = wf.routes.get(sid)
    if route:
        if "select" in route:
            value = get_path(content, route["select"])
            cases = route.get("cases")
            if cases:
                case = cases.get(value)
                if case is None:
                    raise SystemExit(f"route for {sid}: value {value!r} at {route['select']} matches no case {list(cases)}")
                target = case if isinstance(case, str) else case.get("next")
                status = None if isinstance(case, str) else case.get("status")
            else:
                target, status = value, None
                if target not in wf.steps and target != "end":
                    raise SystemExit(f"route for {sid}: {route['select']} must name a step or 'end', got {target!r}")
        else:
            target, status = route.get("next"), route.get("status")
    else:
        i = wf.index(sid)
        target, status = (wf.order[i + 1] if i + 1 < len(wf.order) else "end"), None
    reason = "loop" if target in wf.steps and wf.index(target) <= wf.index(sid) else None
    return target, status, reason


def cmd_status(args):
    run = Run(Path(args.run))
    s = run.state
    print(f"{s['workflow_id']} run for {s['subject_id']}: {s['status']}"
          f"{' at ' + s['current'] if s.get('current') else ''} · iteration {s['iteration']}"
          f" · subject {run.subject['metadata'].get('status')} v{run.subject['metadata'].get('version')}")
    if s.get("halt_reason"):
        print(f"  halted: {s['halt_reason']}")
    for h in s["history"]:
        by = (h.get("produced_by") or {}).get("name", "?")
        rv = f" · reviewed by {h['reviewed_by']['name']}" if h.get("reviewed_by") else ""
        print(f"  i{h['iteration']} {h['phase']:<8} {h['step']:<22} by {by}{rv} → {h['next']}{' (loop)' if h.get('route_reason') == 'loop' else ''}")
    return 0


def cmd_validate_workflow(args):
    wf = Workflow(Path(args.workflow))
    errors, warnings = validate_workflow(wf)
    print(f"{wf.id}: {len(wf.order)} steps in {len(wf.phases)} phases · {len(errors)} error(s), {len(warnings)} warning(s)")
    for ph in wf.phases:
        print(f"  phase {ph['id']}" + (f" ({ph.get('subject_status')})" if ph.get("subject_status") else ""))
        for sid in [s for s in wf.order if wf.phase_of[s] is ph]:
            st = wf.steps[sid]
            owns = ", ".join(st.owns) or f"own schema {st.output_schema}"
            print(f"    {sid:<22} {st.executor:<6} review:{st.human_review:<8} owns {owns}")
    for e in errors:
        print(f"  ERROR  {e}")
    for w in warnings:
        print(f"  warn   {w}")
    return 1 if errors else 0


def cmd_terms(args):
    subject = load(Path(args.spec))
    rx = lexicon_regex(Path(args.lexicon)) if args.lexicon else None
    req = [w for w in args.require.split(",") if w]
    found = terms_findings(subject, rx, args.paths, "glossary", req, args.allow_blocking)
    if args.full:
        found += coverage_findings(subject, args.paths, "glossary", "plain_words", lexicon_words(Path(args.stopwords)),
                                   also_defined=args.also_defined)
    glossary = subject.get("glossary") or []
    if args.json:
        print(json.dumps({"terms": len(glossary), "findings": [{"level": l, "message": m} for l, m in found]}, indent=2))
    else:
        errs = [m for l, m in found if l == "error"]
        print(f"TERMS     {len(glossary)} in glossary, {len(errs)} error(s), {len(found) - len(errs)} warning(s)")
        for l, m in found:
            print(f"  {'ERROR' if l == 'error' else 'warn '}    {m}")
    return 1 if any(l == "error" for l, _ in found) else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate-workflow"); v.add_argument("workflow")
    s = sub.add_parser("start"); s.add_argument("workflow"); s.add_argument("--run", required=True)
    s.add_argument("--subject-id", required=True); s.add_argument("--force", action="store_true")
    n = sub.add_parser("next"); n.add_argument("run"); n.add_argument("--json", action="store_true")
    sc = sub.add_parser("scaffold"); sc.add_argument("run"); sc.add_argument("--out")
    c = sub.add_parser("complete"); c.add_argument("run")
    g = c.add_mutually_exclusive_group(required=True)
    g.add_argument("--artifact"); g.add_argument("--carry", action="store_true", help="re-confirm the current subject values for this step")
    c.add_argument("--by", help="producer as 'Name|role|kind' (kind: human or agent)")
    c.add_argument("--reviewer", help="human reviewer as 'Name|role'")
    st = sub.add_parser("status"); st.add_argument("run")
    d = sub.add_parser("decisions"); d.add_argument("run"); d.add_argument("--backfill", action="store_true")
    lk = sub.add_parser("link"); lk.add_argument("pdr"); lk.add_argument("--stage", required=True, choices=STAGES)
    lk.add_argument("--ref", required=True); lk.add_argument("--kind", default="artifact")
    lk.add_argument("--traces"); lk.add_argument("--meets"); lk.add_argument("--by"); lk.add_argument("--note")
    tr = sub.add_parser("trace"); tr.add_argument("pdr")
    te = sub.add_parser("terms", help="report vague words and unresolved glossary terms in a spec")
    te.add_argument("spec"); te.add_argument("--lexicon", default=str(LIBRARY / "lexicons" / "vague-qualifiers.txt"))
    te.add_argument("--paths", nargs="+", default=["spec"]); te.add_argument("--require", default="")
    te.add_argument("--allow-blocking", action="store_true"); te.add_argument("--json", action="store_true")
    te.add_argument("--full", action="store_true", help="also require every content word to be a term or a confirmed plain word")
    te.add_argument("--stopwords", default=str(LIBRARY / "lexicons" / "stopwords.txt"))
    te.add_argument("--also-defined", nargs="*", default=[], help="paths whose words count as defined, e.g. spec.who.actors[].name")
    args = p.parse_args()
    return {"validate-workflow": cmd_validate_workflow, "start": cmd_start, "next": cmd_next,
            "scaffold": cmd_scaffold, "complete": cmd_complete, "status": cmd_status,
            "decisions": cmd_decisions, "link": cmd_link, "trace": cmd_trace, "terms": cmd_terms}[args.cmd](args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(1)
