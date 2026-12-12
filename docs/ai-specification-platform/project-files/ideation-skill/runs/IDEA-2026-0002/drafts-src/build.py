import base64, html, json, yaml, markdown
from pathlib import Path

ROOT = Path("/mnt/project-files/ideation-skill")
RUN = ROOT / "runs/IDEA-2026-0002"
STEPS = ROOT / "ideation-spec/workflow/steps"
SCR = Path(__file__).parent
E = html.escape

history = yaml.safe_load((RUN / "run.yaml").read_text())["history"]
ev2 = [json.loads(l) for l in (RUN / "events.jsonl").read_text().splitlines()]
ev1 = [json.loads(l) for l in (RUN / "events-attempt-1.jsonl").read_text().splitlines()]
subject = (RUN / "subject.yaml").read_text()
prd_md = (RUN / "origin-prd.md").read_text()
spec = yaml.safe_load(subject)
stepdefs = {p.name.split(".")[0]: yaml.safe_load(p.read_text()) for p in STEPS.glob("*.step.yaml")}
note_b64 = base64.b64encode((SCR / "note.jpg").read_bytes()).decode()

PHASE = {"capture-idea": "idea", "clarify": "idea", "define-problem": "define", "define-actors": "define",
         "scan-landscape": "define", "define-scope": "define", "assess-risks": "define", "define-success": "define",
         "evaluate": "eval", "decide": "eval", "refine": "refine", "handoff": "close"}

# What happened at each step, in plain words (keyed by iteration, step).
NOTES = {
 (1, "capture-idea"): ("Copied the note verbatim and classified it.",
   "Classified as <b>trying_to: plan</b>. No initiative type fits a marketing effort, so it was filed as <code>new-product</code>. The one-liner and a draft problem statement follow the skill's actor/job/obstacle/consequence form."),
 (1, "clarify"): ("Seven questions with defaults; the owner answered all seven.",
   "Q3 (5 hours a week, firm) and Q4 (daily on every channel, fixed) are the answers that shaped everything after. Three facts nobody knew yet became non-blocking open questions."),
 (1, "define-problem"): ("Four graded evidence items, four outcomes with targets, a 12-week window.",
   "The owner's belief that developers follow practitioners on X and short video stays honest as <code>assumption · weak</code> (EV-4)."),
 (1, "define-actors"): ("Seven actor types, including a negative actor.",
   "<i>Readers put off by low-effort AI content</i> (ACT-6) later drove a risk (RSK-2) and a success criterion (SC-5)."),
 (1, "scan-landscape"): ("Six alternatives, including doing nothing, each with a source.",
   "Competitor rows cite a public page and are marked verified. The differentiation is stated honestly: these tools complement the plan rather than replace it."),
 (1, "define-scope"): ("Six capabilities, six exclusions, and the two rules that clash.",
   "CON-1 (at most 5 hours a week) and CON-6 (something every day on each channel) are both non-negotiable. Nothing flags it yet."),
 (1, "assess-risks"): ("Four untested assumptions, six risks across six categories.",
   "RSK-1 (the cadence collapses) is rated high likelihood and high impact."),
 (1, "define-success"): ("Five criteria, each tracing to an outcome, evaluated by metric, human or LLM judge.",
   "SC-5 (every sampled post traces to real work and makes no overclaim) is the criterion a later phase turns into an assertion."),
 (1, "evaluate"): ("65.6 / 100, go-with-conditions. All hard gates pass.",
   "Feasibility signal scored 2 because CON-1 and CON-6 are incompatible. The pre-mortem: the cadence broke in week 3."),
 (1, "decide"): ("Revise. The human overruled the gate.",
   "&ldquo;Approving a plan whose two fixed rules contradict means it fails in week two by design. Decide the cadence now, then approve.&rdquo;"),
 (1, "refine"): ("Five condition-to-action rows and two new questions; re-enter at clarify.",
   "Each action names the step that owns the section it changes, so the next loop knows what to redo and what to carry."),
 (2, "clarify"): ("Two refinement questions, both answered with the default.",
   "Q8: X stays daily, two Shorts a week, a blog post every two weeks. Q9: one 90-minute recording on Monday mornings."),
 (2, "define-problem"): ("Carried forward unchanged.", "<code>complete --carry</code> re-confirms the section without rewriting it."),
 (2, "define-actors"): ("Carried forward unchanged.", "No actor changed with the new cadence."),
 (2, "scan-landscape"): ("Carried forward unchanged.", "The alternatives do not depend on cadence."),
 (2, "define-scope"): ("CAP-1, CAP-2 and CON-6 rewritten for the agreed cadence.", "CON-6 is now negotiable and sized to CON-1."),
 (2, "assess-risks"): ("ASM-1, ASM-2 and RSK-1 re-rated.", "A pre-agreed order of cuts (second Short first, then the blog to monthly) keeps X daily and the time limit intact."),
 (2, "define-success"): ("SC-1 now measures weeks at the agreed cadence.", "OUT-1 still counts days. Only the evaluator noticed the mismatch."),
 (2, "evaluate"): ("72.0 / 100, go-with-conditions.", "Carrying the evaluation forward was refused, as designed. Feasibility, risk posture and spec quality each rose to 4."),
 (2, "decide"): ("Approved with conditions.", "Log hours and cadence weekly from day 1; review ASM-1 to ASM-4 at week 4; answer Q-1 before the first post."),
 (2, "handoff"): ("Next phase: experiment. 22 trace IDs preserved, five how questions deferred.", "The checks rendered the origin PRD into the run folder."),
}

DELIBERATE = {("clarify", 1, "attempt1"), ("decide", 2, "final"), ("evaluate", 2, "final")}


def rejections(step, iteration):
    out = []
    for label, evs in (("attempt 1", ev1), ("final run", ev2)):
        for e in evs:
            if e["event"] == "step.rejected" and e.get("step") == step and e.get("iteration") == iteration:
                out.append((label, e["errors"]))
    return out


def clean_err(t):
    t = t.replace("/mnt/attach/project-files/ideation-skill/", "")
    if "command failed" in t:
        lines = [l.strip() for l in t.splitlines() if "ERROR" in l]
        head = t.split(" command failed")[0]
        return head + " " + "; ".join(l.replace("ERROR", "").strip() for l in lines)
    return t


def yaml_block(path):
    return E((RUN / path).read_text())


cards = []
for n, h in enumerate(history, 1):
    sid, it = h["step"], h["iteration"]
    sd = stepdefs[sid]["spec"]
    owns = ", ".join(sd["output"].get("owns", [])) or "RefinementPlan (outside the subject)"
    checks = [c["name"] for c in sd.get("checks", [])]
    title, detail = NOTES[(it, sid)]
    rej = rejections(sid, it)
    rej_html = ""
    for label, errs in rej:
        rej_html += f'<div class="rej"><span class="chip bad">rejected · {label}</span><ul>' + "".join(
            f"<li>{E(clean_err(x))}</li>" for x in errs) + "</ul></div>"
    carried = "carried" in title.lower() and "forward" in title.lower()
    by = (h.get("produced_by") or {}).get("name", "")
    rev = (h.get("reviewed_by") or {}).get("name")
    who = f'<span class="who">{E(by)}{" · reviewed by " + E(rev) if rev else ""}</span>'
    hr = sd.get("human_review", "none")
    badges = f'<span class="chip ph-{PHASE[sid]}">{PHASE[sid]}</span>'
    if hr == "required":
        badges += '<span class="chip human">human required</span>'
    if carried:
        badges += '<span class="chip muted">carried</span>'
    badges += '<span class="chip ok">verified</span>'
    cards.append(f'''
<article class="step{' carried' if carried else ''}" id="s{n}">
  <div class="rail"><span class="num">{n:02d}</span></div>
  <div class="body">
    <header><h3><code class="sid">{sid}</code> <span class="it">iteration {it}</span></h3><div class="badges">{badges}</div></header>
    <p class="resp">{E(sd["responsibility"])}</p>
    <p class="what"><b>{E(title)}</b> {detail}</p>
    <dl class="io">
      <div><dt>Owns</dt><dd><code>{E(owns)}</code></dd></div>
      <div><dt>Checks</dt><dd>{E(", ".join(checks)) if checks else "none (own schema only)"}</dd></div>
      <div><dt>Produced by</dt><dd>{who}</dd></div>
    </dl>
    {rej_html}
    <details><summary>Step artifact <code>{E(h["artifact"])}</code></summary><pre class="code">{yaml_block(h["artifact"])}</pre></details>
  </div>
</article>''')

# Q&A
qa = "".join(f'<tr><td class="q">{E(c["question"])}</td><td>{E(c["answer"])}</td></tr>' for c in spec["spec"]["clarifications"])

# Scores, both iterations
s1 = yaml.safe_load((RUN / "artifacts/i1-09-evaluate.yaml").read_text())["content"]["evaluation"]
s2 = yaml.safe_load((RUN / "artifacts/i2-09-evaluate.yaml").read_text())["content"]["evaluation"]
W = {"problem_validity": 18, "value": 18, "actor_clarity": 10, "differentiation": 10, "viability": 12,
     "feasibility_signal": 8, "risk_posture": 8, "strategic_fit": 8, "spec_quality": 8}
rows = ""
for k, w in W.items():
    a, b = s1["scores"][k]["score"], s2["scores"][k]["score"]
    delta = f'<span class="up">+{b-a}</span>' if b > a else ""
    rows += f'''<tr><th>{k.replace("_", " ")} <span class="w">{w}%</span></th>
<td><div class="bars"><span class="bar i1" style="--v:{a}"></span><span class="bar i2" style="--v:{b}"></span></div></td>
<td class="n">{a}</td><td class="n">{b} {delta}</td><td class="why">{E(s2["scores"][k]["rationale"])}</td></tr>'''

hard = "".join(f'<li><span class="chip ok">pass</span> {k.replace("_", " ")}</li>' for k in s2["result"]["hard_gates"])

# Events
def ev_rows(evs, label):
    out = ""
    for e in evs:
        kind = e["event"]
        cls = {"step.verified": "ok", "step.rejected": "bad", "run.started": "muted", "run.completed": "ok"}.get(kind, "muted")
        det = ""
        if kind == "step.rejected":
            det = E(clean_err(e["errors"][0]))[:180]
        elif kind == "step.verified":
            det = "→ " + E(str(e.get("next")))
        elif kind == "run.completed":
            det = "subject status " + E(str(e.get("subject_status")))
        out += f'<tr class="{cls}"><td class="t">{E(e["at"][11:19])}</td><td><span class="chip {cls}">{kind}</span></td><td><code>{E(str(e.get("step") or ""))}</code></td><td class="n">{e.get("iteration") or ""}</td><td class="det">{det}</td></tr>'
    return out

prd_html = markdown.markdown(prd_md, extensions=["tables", "md_in_html"])

FRICTION = [
 ("F1", "Defects in an earlier step's section surface only at phase exit; the step being completed cannot fix them and there is no rewind. The run had to restart, and <code>start --force</code> deletes the event log.", "Validate owned paths every step; add <code>specflow reopen</code>; rotate events instead of deleting them."),
 ("F2", "An unquoted comma inside a YAML flow list silently splits one item into two. Three items in the final spec are split (&ldquo;Fewer, better posts&rdquo; became two gains) and no check caught it.", "Scaffold in block style; reject or lint flow lists in artifacts."),
 ("F3", "Naming the agent actor (&ldquo;Claude&rdquo;) counts as how leakage, though who does the work is a who.", "Exempt agent and system actors from the lexicon."),
 ("F4", "System actors must have pains and gains.", "Require them for primary and secondary actors only."),
 ("F5", "A marketing initiative fits none of new-product, modernization or feature.", "Add a general initiative type or a separate domain field."),
 ("F6", "After the loop the one-liner still says &ldquo;every day&rdquo;, because capture-idea is never revisited. Q4 is superseded only in Q8's prose.", "Let refine target the one-liner; add <code>supersedes</code> to clarifications."),
 ("F7", "Carry-forward does not re-check consistency: OUT-1 counts days while the rewritten SC-1 counts weeks.", "Cross-check each criterion against its outcome's metric."),
 ("F8", "A simulated human is distinguishable from a real one only by a name suffix.", "Add <code>simulated: true</code> to person records and refuse approvals that carry it outside examples."),
 ("F9", "Evaluator independence is not enforced; the same session wrote and scored the spec.", "Record the evaluator's context and warn when it matches the author."),
 ("F10", "Gate conditions are generic (&ldquo;raise value (scored 3/5)&rdquo;, seven of them), and two contradictory non-negotiable constraints still scored go-with-conditions.", "Derive conditions from rationales; add a check for conflicting fixed constraints."),
 ("F11", "No structured place for the origin input (a photo of a note); artifact inputs must be strings.", "Allow <code>{source, type, ref}</code> inputs and a lineage origin."),
 ("F12", "Small render issues (&ldquo;Today they: Posting occasionally&hellip;&rdquo;), and the decider is recorded as both producer and reviewer.", "Tidy the PRD label; skip the separate reviewer when the producer is the human decider."),
]
fr = "".join(f'<tr><td class="fid">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in FRICTION)

n_rej = sum(e["event"] == "step.rejected" for e in ev1 + ev2)

page = (SCR / "template.html").read_text()
for k, v in {
    "{{NOTE}}": note_b64, "{{CARDS}}": "".join(cards), "{{QA}}": qa, "{{SCORES}}": rows, "{{HARD}}": hard,
    "{{EV2}}": ev_rows(ev2, "final"), "{{EV1}}": ev_rows(ev1, "attempt 1"), "{{PRD}}": prd_html,
    "{{SPEC}}": E(subject), "{{FRICTION}}": fr, "{{NREJ}}": str(n_rej), "{{NEV}}": str(len(ev1) + len(ev2)),
    "{{S1}}": str(s1["result"]["weighted_score"]), "{{S2}}": str(s2["result"]["weighted_score"]),
    "{{NSTEPS}}": str(len(history)),
}.items():
    page = page.replace(k, v)
(SCR / "ideation-walkthrough.html").write_text(page)
print(len(page))
