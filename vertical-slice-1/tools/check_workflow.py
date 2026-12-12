"""A-8.1: the weekly review workflow runs on schedule and takes credentials only from repository secrets."""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
ALLOWED_CRON = {"0 15 * * 1", "0 14 * * 1"}  # 08:00 America/Denver in MST or MDT


def main(path):
    raw = Path(path).read_text()
    wf = yaml.safe_load(raw)
    on = wf.get(True) or wf.get("on")  # YAML 1.1 reads the key `on` as True
    req = yaml.safe_load((ROOT / "vertical-slice-1/02-requirements/requirements-spec.yaml").read_text())
    allowed_secrets = set(req["settings"]["secrets"])
    problems = []
    crons = {s["cron"] for s in (on or {}).get("schedule") or []}
    if not crons or not crons <= ALLOWED_CRON:
        problems.append(f"schedule {sorted(crons)} is not Monday 08:00 America/Denver")
    used = set(re.findall(r"secrets\.([A-Z0-9_]+)", raw))
    if used - allowed_secrets:
        problems.append(f"unexpected secrets: {sorted(used - allowed_secrets)}")
    for job in (wf.get("jobs") or {}).values():
        for step in job.get("steps") or []:
            if "secrets." in str(step.get("run", "")):
                problems.append(f"step '{step.get('name')}' puts a secret on a command line")
            if re.search(r"echo .*\$(GA4|KIT)_", str(step.get("run", ""))):
                problems.append(f"step '{step.get('name')}' echoes a credential")
    for p in problems:
        print("FAIL", p)
    print("ok" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
