"""Quick-tier ideation gate: the script-computed hard gates only, no weighted score.

Usage: python3 -I vertical-slice-1/tools/quick_gate.py <ideation-spec.yaml>
Exit 0 when every hard gate passes, 1 otherwise. Values still marked PROPOSED fail the
'no_unconfirmed_proposals' gate, so nothing Claude drafted can pass as Chaco's decision.
"""
import importlib.util, json, pathlib, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
ENGINE = ROOT / "docs/ai-specification-platform/project-files/ideation-skill/ideation-spec/scripts/ideation.py"
spec_ = importlib.util.spec_from_file_location("ideation", ENGINE)
ideation = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(ideation)


def hard_gates(doc: dict) -> dict:
    s = doc.get("spec", {}) or {}
    vt = ideation.value_trace(doc)
    ev = (s.get("why") or {}).get("problem_evidence") or []
    sc = s.get("success_criteria") or []
    raw = pathlib.Path(sys.argv[1]).read_text()
    return {
        "problem_evidenced": any(e.get("type") != "assumption" for e in ev),
        "primary_actor_with_value_prop": any(a.get("type") == "primary" and a.get("value_proposition")
                                             for a in (s.get("who") or {}).get("actors") or []),
        "measurable_success_criteria": bool(sc) and all(c.get("measure") and c.get("threshold") for c in sc),
        "exclusions_stated": bool((s.get("what") or {}).get("exclusions")),
        "no_blocking_open_questions": not any(q.get("blocking") for q in s.get("open_questions") or []),
        "every_capability_serves_a_why": not vt["capabilities_without_why"],
        "every_outcome_has_a_capability": not vt["outcomes_without_capability"],
        "boundaries_reasoned_and_human_decided": not vt["boundaries_unreasoned"] and not vt["scope_without_boundary"],
        "accountable_owner": bool(((doc.get("metadata") or {}).get("owner") or {}).get("name")),
        "no_how_leakage": not ideation.lint(doc),
        "decisions_by_humans_with_evidence": all(
            (b.get("decided_by") or {}).get("kind") == "human" and (b.get("decided_by") or {}).get("evidence")
            for b in ((s.get("what") or {}).get("inclusions") or []) + ((s.get("what") or {}).get("exclusions") or [])
            if isinstance(b, dict)),
        "no_unconfirmed_proposals": "PROPOSED" not in raw,
    }


if __name__ == "__main__":
    doc = yaml.safe_load(pathlib.Path(sys.argv[1]).read_text())
    gates = hard_gates(doc)
    print(json.dumps({"hard_gates": gates, "pass": all(gates.values()),
                      "failed": [k for k, v in gates.items() if not v]}, indent=2))
    sys.exit(0 if all(gates.values()) else 1)
