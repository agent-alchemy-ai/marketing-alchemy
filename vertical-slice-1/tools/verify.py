"""Run every assertion in the RequirementsSpec and record the results (Phase 4).

  python3 vertical-slice-1/tools/verify.py          # offline assertions; live ones are listed as pending
  python3 vertical-slice-1/tools/verify.py --live   # also run assertions marked `when` (needs deployed site and secrets)
  python3 vertical-slice-1/tools/verify.py --ci     # offline, results printed only (no files written)

Also checks traceability: every must capability and every non-human success criterion of the IdeationSpec
is traced by at least one requirement.
"""
import argparse
import datetime as dt
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
VS = ROOT / "vertical-slice-1"
REQ = VS / "02-requirements/requirements-spec.yaml"
IDEA = VS / "01-ideation/ideation-spec.yaml"


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_assertion(a, env):
    cmd = a["run"]
    if a["type"] == "test":
        cmd = f"{sys.executable} -m pytest -q -p no:cacheprovider {cmd.split('pytest', 1)[1].strip()}"
    start = dt.datetime.now(dt.timezone.utc)
    p = subprocess.run(cmd if "$" in cmd else shlex.split(cmd), shell="$" in cmd, cwd=ROOT, env=env,
                       capture_output=True, text=True, timeout=600)
    out = (p.stdout + p.stderr).strip()
    expect = str(a.get("expect", "exit 0"))
    # A bare number is an exact expected output (e.g. an HTTP status); anything else needs exit code 0.
    ok = p.returncode == 0 and (out.strip() == expect if expect.isdigit() else True)
    return {"id": a["id"], "type": a["type"], "status": "pass" if ok else "fail",
            "seconds": round((dt.datetime.now(dt.timezone.utc) - start).total_seconds(), 2),
            "tail": out.splitlines()[-3:]}


def trace_check(req, idea):
    traced = {t for r in req["requirements"] for t in r.get("traces", [])}
    traced |= {t for r in req["requirements"] for a in r["assertions"] for t in a.get("traces", [])}
    spec = idea["spec"]
    caps = [c["id"] for c in spec["what"]["capabilities"] if c.get("priority") == "must"]
    scs = [s["id"] for s in spec["success_criteria"] if s.get("evaluator") != "human"]
    missing = [x for x in caps + scs if x not in traced]
    return missing


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--ci", action="store_true")
    a = ap.parse_args(argv)
    req = yaml.safe_load(REQ.read_text())
    idea = yaml.safe_load(IDEA.read_text())
    env = {**os.environ, "SITE_URL": req["settings"]["site_url"], "PYTHONDONTWRITEBYTECODE": "1"}
    results = []
    for r in req["requirements"]:
        for asr in r["assertions"]:
            if asr.get("when") and not a.live:
                results.append({"id": asr["id"], "type": asr["type"], "status": "pending", "when": asr["when"]})
                continue
            results.append({**run_assertion(asr, env), "requirement": r["id"]})
    missing = trace_check(req, idea)
    placeholders = [k for k, v in (("ga4MeasurementId", "G-PENDINGSETUP"), ("kitFormId", "PENDING"))
                    if v in (ROOT / "site/config.js").read_text()]
    summary = {k: sum(1 for x in results if x["status"] == k) for k in ("pass", "fail", "pending")}
    report = {"at": now(), "live": a.live, "summary": summary, "untraced": missing,
              "setup_placeholders": placeholders, "results": results}
    for x in results:
        print(f"{x['status'].upper():8} {x['id']:6} {x['type']:8} {x.get('when', '') or ' '.join(x.get('tail', [])[-1:])}")
    print(f"\n{summary['pass']} pass, {summary['fail']} fail, {summary['pending']} pending (live)"
          f"; untraced: {missing or 'none'}; setup placeholders: {placeholders or 'none'}")
    if not a.ci:
        out = VS / "04-verify" / f"results-{report['at'].replace(':', '')}.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(report, indent=2) + "\n")
        with (VS / "events.jsonl").open("a") as f:
            f.write(json.dumps({"event": "verify.run", "at": report["at"], "live": a.live, **summary,
                                "untraced": missing, "results_file": str(out.relative_to(ROOT))}) + "\n")
    return 1 if summary["fail"] or missing else 0


if __name__ == "__main__":
    sys.exit(main())
