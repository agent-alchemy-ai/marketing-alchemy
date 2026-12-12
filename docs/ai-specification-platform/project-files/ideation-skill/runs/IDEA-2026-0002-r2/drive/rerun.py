"""Re-run IDEA-2026-0002 (Agent Alchemy marketing) on ideation workflow 2.1, which adds extract-terms
(ask the W's of every noun, verb and qualifier) at the end of define.

Iteration 1 replays the original run's artifacts unchanged up to define-success, so any difference comes from
the term step. Term answers marked "Chaco (simulated by Claude)" follow the original run's convention: they are
Claude's best guess at Chaco's answers, for Chaco to confirm or correct.

python3 rerun.py   (writes the run next to this folder: ../run.yaml, ../subject.yaml, ../artifacts, ../events.jsonl)
"""
import copy, subprocess, sys, yaml
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
SKILLS = RUN.parent.parent
ENG = SKILLS / "spec-workflow/scripts/specflow.py"
WF = SKILLS / "ideation-spec/workflow/ideation.workflow.yaml"
ORIG = RUN.parent / "IDEA-2026-0002/artifacts"
SID = "IDEA-2026-0002"
CHACO = "Chaco (simulated by Claude)|Agent Alchemy founder"
sys.path.insert(0, str(SKILLS / "ideation-spec/scripts"))
import ideation  # noqa: E402

LOG = []

def sh(*a, ok=True):
    p = subprocess.run([sys.executable, str(ENG), *map(str, a)], capture_output=True, text=True)
    out = (p.stdout + p.stderr).rstrip()
    LOG.append(f"$ specflow {' '.join(str(x) if not str(x).startswith('/') else Path(x).name for x in a)}  -> exit {p.returncode}\n{out}\n")
    print(LOG[-1])
    if ok and p.returncode:
        sys.exit("unexpected failure")
    if not ok and not p.returncode:
        sys.exit("expected failure did not happen")
    return p

def orig(name):
    return yaml.safe_load((ORIG / name).read_text())

def write(step, kind, content, by=("Ideation facilitator", "AI assistant", "agent"), iteration=1):
    a = {"apiVersion": "specs.platform/v1alpha1", "kind": kind,
         "metadata": {"subject": SID, "workflow": "ideation", "step": step, "iteration": iteration,
                      "produced_by": dict(zip(("name", "role", "kind"), by))},
         "content": content}
    f = HERE / "candidates" / f"i{iteration}-{step}.yaml"
    f.parent.mkdir(exist_ok=True)
    f.write_text(yaml.safe_dump(a, sort_keys=False, allow_unicode=True, width=110))
    return f

def replay(name, reviewer=False):
    a = orig(name)
    a.pop("review", None)
    f = HERE / "candidates" / name
    f.parent.mkdir(exist_ok=True)
    f.write_text(yaml.safe_dump(a, sort_keys=False, allow_unicode=True, width=110))
    return sh("complete", RUN, "--artifact", f, *(["--reviewer", CHACO] if reviewer else []))

def subject():
    return yaml.safe_load((RUN / "subject.yaml").read_text())

def evaluate(scores_from, iteration, tweak=None):
    ev = copy.deepcopy(orig(scores_from)["content"]["evaluation"])
    if tweak:
        tweak(ev)
    s = subject(); s["evaluation"] = ev
    res = ideation.score(s)
    ev["result"] = {k: res[k] for k in ("weighted_score", "hard_gates", "recommendation", "conditions")}
    sh("complete", RUN, "--artifact", write("evaluate", "GateEvaluation", {"evaluation": ev}, iteration=iteration))
    return res

PHASE = sys.argv[1] if len(sys.argv) > 1 else "all"

# ---------------------------------------------------------------- iteration 1: the original artifacts, replayed
import shutil
for p in ("run.yaml", "subject.yaml", "events.jsonl", "origin-prd.md", "transcript.log"):
    (RUN / p).unlink(missing_ok=True)
for d in (RUN / "artifacts", RUN / "decisions", HERE / "candidates"):
    shutil.rmtree(d, ignore_errors=True)
sh("start", WF, "--run", RUN, "--subject-id", SID, "--force")
replay("i1-01-capture-idea.yaml")
replay("i1-02-clarify.yaml", reviewer=True)
for n in ("i1-03-define-problem.yaml", "i1-04-define-actors.yaml", "i1-05-scan-landscape.yaml",
          "i1-06-define-scope.yaml", "i1-07-assess-risks.yaml", "i1-08-define-success.yaml"):
    replay(n, reviewer=n.startswith("i1-06"))   # scope is a human gate since workflow 2.2
if PHASE == "a":
    sys.exit(0)

# ---------------------------------------------------------------- iteration 1: the new step
g1 = yaml.safe_load((HERE / "glossary-i1.yaml").read_text())
sh("complete", RUN, "--artifact", write("extract-terms", "Glossary", g1), "--reviewer", CHACO)
res1 = evaluate("i1-09-evaluate.yaml", 1)
print("iteration 1 gate:", res1["recommendation"], res1["weighted_score"])

decide1 = {"approval": {
    "decision": "revise",
    "decided_by": {"name": "Chaco (simulated by Claude)", "role": "Agent Alchemy founder", "kind": "human"},
    "date": "2026-10-10",
    "rationale": "The gate says revise and I agree. Daily posts on three channels inside 5 hours means about 14 minutes "
                 "a piece, 'daily' means two different things in the spec, and none of the boundaries says why it is "
                 "there. Pin the words down and give every boundary its why, then approve.",
    "conditions": [
        "Resolve TERM-daily: CON-1 (5 hours) cannot hold 21 pieces a week; choose what stays daily",
        "Say whether daily means calendar days or working days (CON-6 against the daily-slot trigger)",
        "Answer the open term questions: post, design-partner conversation, marketing hours, followers, sign-off",
        "Rewrite the capabilities, constraints and success criteria in the defined terms",
        "Give every inclusion and exclusion its why, and let me decide each one at the scope review",
        "Pin down sample, client, proprietary skill content and one sitting"]}}
sh("complete", RUN, "--artifact", write("decide", "Decision", decide1, by=("Chaco (simulated by Claude)", "Agent Alchemy founder", "human")),
   "--reviewer", CHACO)

ROUND2 = [
    ("Q8 (refinement, TERM-daily). With 5 hours a week, which channels stay daily, and does daily mean every calendar day "
     "or each working day? [default: X every calendar day, scheduled ahead for weekends; 2 Shorts a week; 1 blog post every 2 weeks]",
     "Default. X every calendar day, weekend posts scheduled on Friday; two Shorts a week; one blog post every two weeks. "
     "This replaces the Q4 answer."),
    ("Q9 (refinement). Is one recording sitting a week realistic for you? [default: yes, 90 minutes on Monday]",
     "Yes, 90 minutes on Monday mornings: record one walkthrough of the week's platform work, which the Shorts, X posts "
     "and the next blog post are cut from."),
    ("Q10 (TERM-post). What counts as one post on each channel, and on which day does it count? [default: X: a standalone "
     "post or the first post of a thread, replies do not count; a Short of 30 to 60 seconds; a blog article of 800+ words; "
     "it counts on the day it appears]", "Default."),
    ("Q11 (TERM-design-partner-conversation). What counts as a design-partner conversation started from content? "
     "[default: a team, through its product owner, engineering manager or tech lead, asks to try Agent Alchemy on its own "
     "work, and the first message cites or follows a post]", "Default. Individuals asking for the files do not count."),
    ("Q12 (TERM-marketing-hours). Do replies to comments and messages count toward the 5 hours? [default: yes, capped at "
     "30 minutes a week]", "Yes, capped at 30 minutes. Editing and sign-off get 3 hours instead of 3.5."),
    ("Q13 (TERM-follower). Who counts toward the 200, and what is a blog subscriber? [default: every new follower counts; "
     "report the share who are developers, tech leads or product leaders; a blog subscriber is an email signup; count from "
     "the day of the first post]", "Default."),
    ("Q14 (TERM-sign-off). When do you sign off, and what happens on a day you cannot? [default: on the weekly batch before "
     "scheduling; no sign-off means no post, and the slot counts as missed]", "Default. I would rather miss a slot than "
     "publish something I have not read."),
]
plan = {"refinement": {
    "decision": "revise",
    "conditions": [
        {"condition": "Resolve TERM-daily", "action": "Ask which channels stay daily and which days count (Q8, Q9)", "step": "clarify"},
        {"condition": "Answer the open term questions", "action": "Ask the five open term questions (Q10-Q14)", "step": "clarify"},
        {"condition": "Resolve TERM-daily", "action": "Fix the daily-slot trigger to calendar days; count OUT-1 in steady weeks", "step": "define-problem"},
        {"condition": "Rewrite in defined terms", "action": "Rewrite CAP-1 to CAP-6, CON-1 and CON-6 in the defined terms", "step": "define-scope"},
        {"condition": "Boundaries with a why", "action": "Write inclusions and exclusions as INC/EXC items with because and refs; the founder decides them at the scope review, including who counts as a client and how much skill content may be quoted", "step": "define-scope"},
        {"condition": "Pin down the remaining terms", "action": "Define sample and recording at the term review", "step": "extract-terms"},
        {"condition": "Rewrite in defined terms", "action": "Size ASM-1 and ASM-2 to the new cadence, with replies inside the hours; re-rate RSK-1", "step": "assess-risks"},
        {"condition": "Rewrite in defined terms", "action": "Rewrite SC-1, SC-3 and SC-4 in the defined terms", "step": "define-success"},
        {"condition": "Answer the open term questions", "action": "Record the answers in the glossary; defer the hows", "step": "extract-terms"}],
    "questions": [q for q, _ in ROUND2],
    "reenter_at": "clarify"}}
a = {"apiVersion": "specs.platform/v1alpha1", "kind": "RefinementPlan",
     "metadata": {"subject": SID, "workflow": "ideation", "step": "refine", "iteration": 1,
                  "produced_by": {"name": "Ideation facilitator", "role": "AI assistant", "kind": "agent"}}, "content": plan}
f = HERE / "candidates" / "i1-refine.yaml"; f.write_text(yaml.safe_dump(a, sort_keys=False, allow_unicode=True, width=110))
sh("complete", RUN, "--artifact", f)
if PHASE == "b":
    sys.exit(0)

# ---------------------------------------------------------------- iteration 2: clarify, rewrite in defined terms
c = copy.deepcopy(orig("i1-02-clarify.yaml")["content"])
for q, ans in ROUND2:
    c["spec"]["clarifications"].append({"question": q, "answer": ans, "answered_by": "Chaco (simulated by Claude)", "date": "2026-10-10"})
sh("complete", RUN, "--artifact", write("clarify", "ClarificationLog", c, iteration=2), "--reviewer", CHACO)

p = copy.deepcopy(orig("i2-03-define-problem.yaml")["content"])
o1 = p["spec"]["why"]["desired_outcomes"][0]
o1.update({"metric": "steady weeks (TERM-steady) divided by weeks elapsed", "target": "at least 10 of 12 weeks"})
o3 = p["spec"]["why"]["desired_outcomes"][2]
o3.update({"metric": "new followers (TERM-follower) across X, YouTube and blog email since the first post",
           "baseline": "counts on the day of the first post (Q-1)"})
tm = p["spec"]["when"]["trigger_moments"]
tm[tm.index("Each working day (the daily slot)")] = "Each calendar day (the X slot)"
sh("complete", RUN, "--artifact", write("define-problem", "ProblemDefinition", p, iteration=2))
sh("complete", RUN, "--carry")   # define-actors: unchanged
sh("complete", RUN, "--carry")   # scan-landscape: unchanged

s = copy.deepcopy(orig("i2-06-define-scope.yaml")["content"])
caps = {c["id"]: c for c in s["spec"]["what"]["capabilities"]}
caps["CAP-1"]["statement"] = ("The founder keeps a steady week: one X post every calendar day, two YouTube Shorts and, "
                              "every second week, one blog post")
caps["CAP-2"]["statement"] = ("The founder can turn one 90-minute Monday recording of real work into that week's 7 X posts, "
                              "2 Shorts and the next blog post")
caps["CAP-3"]["statement"] = "A developer or tech lead can apply the practical specification pattern each post shows to their next agent brief"
caps["CAP-4"]["statement"] = ("A product owner, engineering manager or tech lead can start a design-partner conversation "
                              "from any post, on the channel where they read it")
caps["CAP-5"]["statement"] = ("The approver can sign off each post before it is scheduled; a post without sign-off does not "
                              "go out and its slot counts as missed")
caps["CAP-6"]["statement"] = ("Each Monday the founder can see last week's posts, marketing hours and new followers against "
                              "the pro-rated targets")
CHACO_P = {"name": "Chaco (simulated by Claude)", "role": "Agent Alchemy founder", "kind": "human"}
def b(i, statement, because, refs):
    return {"id": i, "statement": statement, "because": because, "refs": refs, "decided_by": CHACO_P, "date": "2026-10-10"}
s["spec"]["what"]["inclusions"] = [
    b("INC-1", "Blog posts, YouTube Shorts and X posts about Agent Alchemy and specification-first AI work",
      "These channels reach the developers and product leaders the plan is for", ["OUT-3", "ASM-3"]),
    b("INC-2", "Content drawn from the platform's own specs, skills, runs and worked examples",
      "Real work is what makes the content worth following and keeps it honest", ["OUT-3", "CON-3", "ASM-4"]),
    b("INC-3", "A weekly review of cadence, hours and audience", "The week-4 decision needs the numbers", ["OUT-1", "OUT-2", "OUT-3"]),
    b("INC-4", "Replying to comments and messages, up to 30 minutes a week",
      "Design-partner conversations start in replies (Q12, TERM-marketing-hours)", ["OUT-4", "CON-1"])]
s["spec"]["what"]["exclusions"] = [
    b("EXC-1", "Paid advertising", "The plan tests whether real work earns an audience on its own; paid reach would hide the answer", ["ASM-4", "OUT-3"]),
    b("EXC-2", "Channels other than the blog, YouTube Shorts and X during the first 12 weeks", "Every extra channel costs time that CON-1 does not have", ["CON-1", "CON-5"]),
    b("EXC-3", "Agencies or freelancers", "Outsiders cannot speak for an unreleased platform without overclaiming", ["CON-3"]),
    b("EXC-4", "Launch events, pricing or sales pages", "There is nothing to sell yet; the goal is design-partner conversations, not sales", ["OUT-4"]),
    b("EXC-5", "Client names or client work, including design partners until they agree in writing to be named",
      "Naming a client or partner without consent breaks trust (TERM-client)", ["RSK-4", "OUT-4"]),
    b("EXC-6", "Anything published without the founder's sign-off", "Every post is the founder's word on an unreleased platform", ["CON-2"]),
    b("EXC-7", "Quoting more than 10 lines of a skill file", "Licensing is undecided; showing what a run produced is fine, publishing the skill itself is not (TERM-proprietary-content)", ["CON-4", "RSK-3"])]
cons = {c["id"]: c for c in s["spec"]["constraints"]}
cons["CON-1"]["statement"] = "Marketing hours, replies included, are at most 5 a week"
cons["CON-1"]["source"] = "Clarify Q3 and Q12"
cons["CON-6"]["statement"] = "Cadence: one X post each calendar day, two Shorts each week, one blog post every second week"
cons["CON-6"]["source"] = "Clarify Q8 (replaces Q4) and Q10"
sh("complete", RUN, "--artifact", write("define-scope", "ScopeDefinition", s, iteration=2), "--reviewer", CHACO)

r = copy.deepcopy(orig("i2-07-assess-risks.yaml")["content"])
asm = {x["id"]: x for x in r["spec"]["assumptions"]}
asm["ASM-2"]["statement"] = ("With drafting agents, the agreed cadence fits in 5 marketing hours a week: 90 minutes recording, "
                             "3 hours editing and sign-off, 30 minutes replying")
sh("complete", RUN, "--artifact", write("assess-risks", "RiskAssessment", r, iteration=2))

d = copy.deepcopy(orig("i2-08-define-success.yaml")["content"])
sc = {x["id"]: x for x in d["spec"]["success_criteria"]}
sc["SC-1"]["measure"] = ("steady weeks: Monday-to-Sunday weeks in which 7 X posts, 2 Shorts and, in blog weeks, the blog "
                         "post appeared, divided by weeks elapsed")
sc["SC-3"]["measure"] = ("new followers on X, YouTube subscribers and blog email signups since the first post, with the "
                         "share from developers, tech leads and product leaders reported each week")
sc["SC-4"]["measure"] = "design-partner conversations started from content, as defined in TERM-design-partner-conversation"
sc["SC-5"]["measure"] = ("share of a random sample of 5 posts each week, picked by the founder across the three channels, that "
                         "trace to a named spec, run or example and make no overclaim")
sc["SC-5"]["threshold"] = "all 5 posts, every week"
sh("complete", RUN, "--artifact", write("define-success", "SuccessCriteria", d, iteration=2))

if PHASE == "c":
    sys.exit(0)
g2 = yaml.safe_load((HERE / "glossary-i2.yaml").read_text())
sh("complete", RUN, "--artifact", write("extract-terms", "Glossary", g2, iteration=2), "--reviewer", CHACO)

def tweak(ev):
    ev["scores"]["spec_quality"] = {
        "score": 5,
        "rationale": "No contradictions left; OUT-1 and SC-1 now count the same steady weeks; every vague word in a "
                     "statement has a defined term; traceable IDs; no how",
        "evidence_refs": ["OUT-1", "SC-1", "TERM-steady", "TERM-daily"]}
res2 = evaluate("i2-09-evaluate.yaml", 2, tweak)
print("iteration 2 gate:", res2["recommendation"], res2["weighted_score"])

dec2 = copy.deepcopy(orig("i2-10-decide.yaml")["content"])
dec2["approval"]["rationale"] = ("The cadence fits the time I have, every word the plan relies on means one thing, and the "
                                 "order of cuts is agreed in advance. The remaining low scores need evidence we only get by "
                                 "publishing, so run it as a four-week experiment.")
sh("complete", RUN, "--artifact", write("decide", "Decision", dec2, by=("Chaco (simulated by Claude)", "Agent Alchemy founder", "human"), iteration=2),
   "--reviewer", CHACO)

h = copy.deepcopy(orig("i2-12-handoff.yaml")["content"])
h["handoff"]["must_preserve"] += [sorted(p.stem for p in (RUN / "decisions").glob("PDR-*.yaml"))[-1]] + [t["id"] for t in g2["glossary"]]
deferred = [c["next_phase_question"] for t in g2["glossary"] for c in (t.get("w") or {}).values() if c.get("status") == "deferred"]
h["handoff"]["next_phase_questions"] = deferred + [q for q in h["handoff"]["next_phase_questions"]
                                                   if not any(k in q for k in ("tagged", "logged", "design-partner conversation"))]
sh("complete", RUN, "--artifact", write("handoff", "Handoff", h, iteration=2))
sh("status", RUN)
(RUN / "transcript.log").write_text("\n".join(LOG))
