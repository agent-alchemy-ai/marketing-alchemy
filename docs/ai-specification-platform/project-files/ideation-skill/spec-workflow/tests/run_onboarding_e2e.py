"""End-to-end test. Usage: python3 run_*_e2e.py <empty-run-dir>. Artifacts are written next to the run dir."""
import subprocess, sys, yaml, copy
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; ENG = ROOT/"scripts/specflow.py"
D = ROOT/"examples/customer-onboarding"; WF = D/"onboarding.workflow.yaml"
EX = yaml.safe_load((D/"example-onboarding-design.yaml").read_text()); RUN = Path(sys.argv[1])
def sh(*a, ok=True):
    p = subprocess.run([sys.executable, str(ENG), *map(str, a)], capture_output=True, text=True)
    print(f"$ {a[0]} -> {p.returncode}: " + (p.stdout + p.stderr).strip())
    if ok != (p.returncode == 0): sys.exit("unexpected")
def art(step, kind, path, value, rev=False):
    content = {}; cur = content; parts = path.split(".")
    for k in parts[:-1]: cur = cur.setdefault(k, {})
    cur[parts[-1]] = value
    f = RUN.parent/f"onb-{step}.yaml"
    f.write_text(yaml.safe_dump({"apiVersion": "specs.platform/v1alpha1", "kind": kind, "metadata": {"subject": "ONB-2026-0001", "step": step, "produced_by": {"name": "Ops assistant", "kind": "agent"}}, "content": content}))
    return [ "--artifact", f ] + (["--reviewer", "Practice manager|Operations"] if rev else [])
sh("start", WF, "--run", RUN, "--subject-id", "ONB-2026-0001", "--force")
sh("complete", RUN, *art("clarify-purpose", "OnboardingPurpose", "spec.purpose", EX["spec"]["purpose"], True))
sh("complete", RUN, *art("define-customer", "CustomerDefinition", "spec.customer", EX["spec"]["customer"]))
sh("complete", RUN, *art("identify-information", "InformationNeeds", "spec.information", EX["spec"]["information"]))
sh("complete", RUN, *art("list-steps", "StepList", "spec.steps", EX["spec"]["steps"][:-1]))
sh("complete", RUN, *art("split-automation", "AutomationPlan", "spec.automation", EX["spec"]["automation"], True))
sh("complete", RUN, *art("create-checklist", "CustomerChecklist", "spec.customer_checklist", EX["spec"]["customer_checklist"]))
sh("complete", RUN, *art("create-staff-workflows", "StaffWorkflows", "spec.staff_workflows", EX["spec"]["staff_workflows"]))
sh("complete", RUN, *art("review", "ProcessReview", "review", {"findings": [{"kind": "missing-step", "note": "No payroll handover for companies with staff"}], "next": "list-steps"}, True))
steps = EX["spec"]["steps"]  # the example already includes S8, the step review found missing
sh("complete", RUN, *art("list-steps", "StepList", "spec.steps", steps))
for _ in range(3): sh("complete", RUN, "--carry", "--reviewer", "Practice manager|Operations")
sh("complete", RUN, *art("review", "ProcessReview", "review", EX["review"], True))
sh("status", RUN)
