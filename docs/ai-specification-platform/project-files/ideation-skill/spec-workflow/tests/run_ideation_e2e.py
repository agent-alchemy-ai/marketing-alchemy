"""End-to-end test (python3 run_ideation_e2e.py <empty-run-dir>). Drive the ideation workflow end to end using the worked example as the source of each step's content."""
import subprocess, sys, yaml, copy
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
ENG = ROOT / "spec-workflow/scripts/specflow.py"
WF = ROOT / "ideation-spec/workflow/ideation.workflow.yaml"
EX = yaml.safe_load((ROOT / "ideation-spec/assets/examples/example-ideation-spec.yaml").read_text())
RUN = Path(sys.argv[1])
import json
sys.path.insert(0, str(ROOT / "ideation-spec/scripts"))

def sh(*a, ok=True):
    p = subprocess.run([sys.executable, str(ENG), *map(str, a)], capture_output=True, text=True)
    print(f"$ specflow {' '.join(map(str,a[:1]))} ... -> {p.returncode}\n" + (p.stdout + p.stderr).rstrip())
    if ok and p.returncode: sys.exit("unexpected failure")
    if not ok and not p.returncode: sys.exit("expected failure did not happen")
    return p

def get(d, path):
    for k in path.split("."): d = d[k]
    return d

def artifact(step, kind, owns, extra=None, by=("Ideation facilitator", "AI assistant", "agent")):
    content = {}
    for p in owns:
        cur = content
        parts = p.split(".")
        for k in parts[:-1]: cur = cur.setdefault(k, {})
        cur[parts[-1]] = copy.deepcopy(get(EX, p))
    if extra: content.update(extra)
    a = {"apiVersion": "specs.platform/v1alpha1", "kind": kind,
         "metadata": {"subject": "IDEA-2026-0001", "step": step, "produced_by": dict(zip(("name","role","kind"), by))},
         "content": content}
    f = RUN.parent / f"{RUN.name}-{step}.yaml"
    f.write_text(yaml.safe_dump(a, sort_keys=False))
    return f

sh("start", WF, "--run", RUN, "--subject-id", "IDEA-2026-0001", "--force")
meta = {k: v for k, v in EX["metadata"].items() if k not in ("id", "status", "version")}
EX["metadata"] = meta
sh("next", RUN)
# SRP violation: capture-idea tries to write spec.why
bad = artifact("capture-idea", "IdeaBrief", ["metadata", "spec.summary", "spec.why"])
sh("complete", RUN, "--artifact", bad, ok=False)
sh("complete", RUN, "--artifact", artifact("capture-idea", "IdeaBrief", ["metadata", "spec.summary"]))
# clarify without a human reviewer must fail
f = artifact("clarify", "ClarificationLog", ["spec.clarifications", "spec.open_questions", "spec.approvers"])
sh("complete", RUN, "--artifact", f, ok=False)
sh("complete", RUN, "--artifact", f, "--reviewer", "Chaco|Platform founder")
# how leak in define-problem must fail
EX2 = copy.deepcopy(EX)
EX["spec"]["why"]["cost_of_inaction"] += " We should implement a Postgres database."
sh("complete", RUN, "--artifact", artifact("define-problem", "ProblemDefinition", ["spec.why", "spec.when"]), ok=False)
EX = EX2
sh("complete", RUN, "--artifact", artifact("define-problem", "ProblemDefinition", ["spec.why", "spec.when"]))
sh("complete", RUN, "--artifact", artifact("define-actors", "ActorValueMap", ["spec.who"]))
sh("complete", RUN, "--artifact", artifact("scan-landscape", "LandscapeAnalysis", ["spec.landscape"]))
# scope is a human gate: an unreviewed scope must fail
f = artifact("define-scope", "ScopeDefinition", ["spec.what", "spec.where", "spec.constraints"])
sh("complete", RUN, "--artifact", f, ok=False)
sh("complete", RUN, "--artifact", f, "--reviewer", "Chaco|Platform founder")
sh("complete", RUN, "--artifact", artifact("assess-risks", "RiskAssessment", ["spec.assumptions", "spec.risks", "spec.sensitive_information"]))
sh("complete", RUN, "--artifact", artifact("define-success", "SuccessCriteria", ["spec.success_criteria"]))
# extract-terms: a word that is neither a term nor a confirmed plain word must fail (full analysis)
EX2 = copy.deepcopy(EX)
EX["plain_words"]["words"].remove("portfolio")
sh("complete", RUN, "--artifact", artifact("extract-terms", "Glossary", ["glossary", "plain_words"]), "--reviewer", "Chaco|Platform founder", ok=False)
# plain words an agent confirmed do not count
EX = copy.deepcopy(EX2); EX["plain_words"]["confirmed_by"]["kind"] = "agent"
sh("complete", RUN, "--artifact", artifact("extract-terms", "Glossary", ["glossary", "plain_words"]), "--reviewer", "Chaco|Platform founder", ok=False)
# a term whose used_by points at an id that does not exist must fail
EX = copy.deepcopy(EX2)
EX["glossary"][0]["used_by"] = ["CAP-99"]
sh("complete", RUN, "--artifact", artifact("extract-terms", "Glossary", ["glossary", "plain_words"]), "--reviewer", "Chaco|Platform founder", ok=False)
EX = EX2
sh("complete", RUN, "--artifact", artifact("extract-terms", "Glossary", ["glossary", "plain_words"]), "--reviewer", "Chaco|Platform founder")
# evaluate: scores from the example plus the computed result
import ideation
subj = yaml.safe_load((RUN / "subject.yaml").read_text()); subj["evaluation"] = EX["evaluation"]
res = ideation.score(subj)
EX["evaluation"]["result"] = {k: res[k] for k in ("weighted_score", "hard_gates", "recommendation", "conditions")}
sh("complete", RUN, "--artifact", artifact("evaluate", "GateEvaluation", ["evaluation"]))
# an agent cannot decide
EX["approval"] = {"decision": "approved", "decided_by": {"name": "Ideation facilitator", "role": "AI", "kind": "agent"}, "date": "2026-10-09", "rationale": "Scores look fine"}
sh("complete", RUN, "--artifact", artifact("decide", "Decision", ["approval"]), "--reviewer", "Chaco|Platform founder", ok=False)
# human says revise
EX["approval"] = {"decision": "revise", "decided_by": {"name": "Chaco", "role": "Platform founder", "kind": "human"}, "date": "2026-10-09",
                  "rationale": "Verify the two competitor rows before approving", "conditions": ["Cite sources for unverified competitors"]}
sh("complete", RUN, "--artifact", artifact("decide", "Decision", ["approval"], by=("Chaco","Platform founder","human")), "--reviewer", "Chaco|Platform founder")
plan = {"refinement": {"decision": "revise", "conditions": [{"condition": "Cite sources for unverified competitors", "action": "Research and cite spec-driven IDEs and AI PRD assistants", "step": "scan-landscape"}],
        "questions": [], "reenter_at": "scan-landscape"}}
a = {"apiVersion": "specs.platform/v1alpha1", "kind": "RefinementPlan", "metadata": {"subject": "IDEA-2026-0001", "step": "refine", "produced_by": {"name": "Ideation facilitator", "kind": "agent"}}, "content": plan}
f = RUN.parent / f"{RUN.name}-refine.yaml"; f.write_text(yaml.safe_dump(a, sort_keys=False))
sh("complete", RUN, "--artifact", f)
sh("next", RUN)
for alt in EX["spec"]["landscape"]["alternatives"]:
    if not alt.get("verified"):
        alt["verified"] = True; alt["source"] = "Cited in iteration 2 (test fixture)"
sh("complete", RUN, "--artifact", artifact("scan-landscape", "LandscapeAnalysis", ["spec.landscape"]))
sh("complete", RUN, "--carry", "--reviewer", "Chaco|Platform founder")   # define-scope: a human re-confirms the boundaries
for _ in range(2):   # assess-risks, define-success
    sh("complete", RUN, "--carry")
sh("complete", RUN, "--carry", "--reviewer", "Chaco|Platform founder")   # extract-terms needs a human to re-confirm
sh("complete", RUN, "--carry", ok=False)   # evaluate may not be carried
subj = yaml.safe_load((RUN / "subject.yaml").read_text()); subj["evaluation"] = EX["evaluation"]
EX["evaluation"]["scores"]["differentiation"] = {"score": 4, "rationale": "All alternatives now cited; clear against each on the top pains", "evidence_refs": ["CAP-3", "CAP-4"]}
res = ideation.score(subj)
EX["evaluation"]["result"] = {k: res[k] for k in ("weighted_score", "hard_gates", "recommendation", "conditions")}
sh("complete", RUN, "--artifact", artifact("evaluate", "GateEvaluation", ["evaluation"]))
EX["approval"] = {"decision": "approved-with-conditions", "decided_by": {"name": "Chaco", "role": "Platform founder", "kind": "human"}, "date": "2026-10-09",
                  "rationale": "Valid and valuable enough to pilot; measure the assumptions", "conditions": ["Validate ASM-1 and ASM-2 on three pilots"]}
sh("complete", RUN, "--artifact", artifact("decide", "Decision", ["approval"], by=("Chaco","Platform founder","human")), "--reviewer", "Chaco|Platform founder")
sh("complete", RUN, "--artifact", artifact("handoff", "Handoff", ["handoff"]))
sh("status", RUN)

# evidence: every verification, pass or fail, is an event
events = [json.loads(line) for line in (RUN / "events.jsonl").read_text().splitlines()]
kinds = [e["event"] for e in events]
assert kinds[0] == "run.started" and kinds[-1] == "run.completed", kinds
assert any(e["event"] == "step.rejected" and e["step"] == "evaluate" for e in events), "carry refusal not evidenced"
assert sum(k == "step.verified" for k in kinds) == len(yaml.safe_load((RUN / "run.yaml").read_text())["history"])
print(f"events: {len(events)} ({kinds.count('step.rejected')} rejected)")

# provenance: each human decision left a Product Decision Record, the second superseding the first
pdrs = sorted((RUN / "decisions").glob("PDR-*.yaml"))
assert [p.stem for p in pdrs] == ["PDR-IDEA-2026-0001-001", "PDR-IDEA-2026-0001-002"], pdrs
p1, p2 = (yaml.safe_load(p.read_text()) for p in pdrs)
assert p1["spec"]["decision"]["outcome"] == "revise" and p1["spec"]["decision"]["decided_by"]["kind"] == "human"
assert p2["metadata"]["lineage"]["supersedes"] == p1["metadata"]["id"]
assert p2["spec"]["recommendation"]["artifact"].endswith("evaluate.yaml"), p2["spec"]["recommendation"]
assert p2["spec"]["conditions"][0]["id"] == "COND-1"
subj = yaml.safe_load((RUN / "subject.yaml").read_text())
assert subj["metadata"]["lineage"]["decisions"] == [p1["metadata"]["id"], p2["metadata"]["id"]], subj["metadata"].get("lineage")
assert [e["decision"] for e in events if e["event"] == "decision.recorded"] == [p1["metadata"]["id"], p2["metadata"]["id"]]
# later stages link what realised the decision, from requirements to deployment
sh("link", pdrs[1], "--stage", "requirements", "--kind", "spec", "--ref", "REQ-2026-0001", "--traces", "CAP-1,SC-1")
sh("link", pdrs[1], "--stage", "deploy", "--kind", "deployment", "--ref", "pilot-1@2026-11-02", "--meets", "COND-9", ok=False)
sh("link", pdrs[1], "--stage", "deploy", "--kind", "deployment", "--ref", "pilot-1@2026-11-02", "--meets", "COND-1", "--by", "Chaco|Platform founder")
out = sh("trace", pdrs[1]).stdout
assert "✓ requirements" in out and "✓ deploy" in out and "open condition" not in out, out
out = sh("decisions", RUN).stdout
assert "001  superseded" in out and "met   COND-1" in out, out
print("decision records: 2, provenance linked to deploy")
