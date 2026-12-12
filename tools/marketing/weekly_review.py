"""Monday marketing review (R-6, R-7).

  python3 tools/marketing/weekly_review.py --week 2026-W51 [--out marketing/reviews/2026-W51.md]
  python3 tools/marketing/weekly_review.py --check-fields

Weeks run Monday to Sunday in America/Denver. The GA4 property must report in America/Denver,
so GA4 dates line up with the week; Kit timestamps are converted from Denver midnight to UTC.
"""
import argparse
import datetime as dt
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

TZ = ZoneInfo("America/Denver")
SIGN_UP_EVENT = "generate_lead"
MAX_LINES = 60
MAX_ROWS = 10
UNKNOWN = {"(not set)", "(direct)", "(organic)", "(referral)", "(none)", ""}
DIMENSIONS = ["sessionCampaignName", "sessionManualAdContent", "eventName"]
METRICS = ["sessions", "newUsers", "eventCount"]


def week_bounds(week):
    """'2026-W51' -> (Monday date, Sunday date)."""
    year, wk = week.split("-W")
    monday = dt.date.fromisocalendar(int(year), int(wk), 1)
    return monday, monday + dt.timedelta(days=6)


def previous_week(week):
    monday, _ = week_bounds(week)
    y, w, _ = (monday - dt.timedelta(days=7)).isocalendar()
    return f"{y}-W{w:02d}"


def utc_bounds(monday, sunday):
    start = dt.datetime.combine(monday, dt.time(0), TZ).astimezone(dt.timezone.utc)
    end = dt.datetime.combine(sunday + dt.timedelta(days=1), dt.time(0), TZ).astimezone(dt.timezone.utc)
    return start.strftime("%Y-%m-%dT%H:%M:%SZ"), end.strftime("%Y-%m-%dT%H:%M:%SZ")


def ga4_requests(monday, sunday):
    dr = [{"startDate": monday.isoformat(), "endDate": sunday.isoformat()}]
    by = [{"name": "sessionCampaignName"}, {"name": "sessionManualAdContent"}]
    return {
        "traffic": {"dateRanges": dr, "dimensions": by, "metrics": [{"name": "sessions"}, {"name": "newUsers"}], "limit": 1000},
        "signups": {"dateRanges": dr, "dimensions": by, "metrics": [{"name": "eventCount"}], "limit": 1000,
                    "dimensionFilter": {"filter": {"fieldName": "eventName", "stringFilter": {"value": SIGN_UP_EVENT}}}},
    }


def rows(report):
    out = []
    for r in report.get("rows") or []:
        dims = [d.get("value", "") for d in r["dimensionValues"]]
        vals = [int(float(m.get("value", 0))) for m in r["metricValues"]]
        out.append((tuple(dims), vals))
    return out


def summarize(traffic, signups):
    """Return {(campaign, content): {'sessions','new_users','signups'}} and totals."""
    table = {}
    for key, (s, n) in rows(traffic):
        table.setdefault(key, {"sessions": 0, "new_users": 0, "signups": 0})
        table[key]["sessions"] += s
        table[key]["new_users"] += n
    for key, (c,) in rows(signups):
        table.setdefault(key, {"sessions": 0, "new_users": 0, "signups": 0})
        table[key]["signups"] += c
    totals = {k: sum(v[k] for v in table.values()) for k in ("sessions", "new_users", "signups")}
    known = sum(v["sessions"] for (camp, _), v in table.items() if camp not in UNKNOWN)
    totals["known_share"] = (known / totals["sessions"]) if totals["sessions"] else None
    return table, totals


def collect(week, ga4, kit):
    monday, sunday = week_bounds(week)
    q = ga4_requests(monday, sunday)
    table, totals = summarize(ga4.run_report(q["traffic"]), ga4.run_report(q["signups"]))
    a, b = utc_bounds(monday, sunday)
    totals["kit_signups"] = kit.count_form_subscribers(a, b)
    return table, totals


def change(now, before):
    if before in (None, 0):
        return "new" if now else "0"
    pct = round((now - before) / before * 100)
    return f"{'+' if pct >= 0 else ''}{pct}%"


def post_lists(posts_doc, monday, sunday):
    posts = posts_doc.get("posts") or []
    def day(p, key):
        v = p.get(key) or p.get("planned_date")
        return dt.date.fromisoformat(v) if v else None
    published = [p for p in posts if p.get("status") == "published" and monday <= day(p, "published_date") <= sunday]
    planned = sorted([p for p in posts if p.get("status") == "planned" and day(p, "planned_date") > sunday],
                     key=lambda p: p["planned_date"])[:3]
    return published, planned


def render(week, table, totals, prev_totals, posts_doc, pulled_at):
    monday, sunday = week_bounds(week)
    pct = lambda x: "n/a" if x is None else f"{round(x * 100)}%"
    L = [f"# Marketing review {week}", "",
         f"Week {monday:%a %b %d} to {sunday:%a %b %d, %Y}, America/Denver. Data pulled {pulled_at} UTC.", "",
         "## Totals", "",
         "| Measure | This week | Week before | Change |", "| --- | --- | --- | --- |",
         f"| Sessions | {totals['sessions']} | {prev_totals['sessions']} | {change(totals['sessions'], prev_totals['sessions'])} |",
         f"| New users | {totals['new_users']} | {prev_totals['new_users']} | {change(totals['new_users'], prev_totals['new_users'])} |",
         f"| Sign-ups (Kit, of record) | {totals['kit_signups']} | {prev_totals['kit_signups']} | {change(totals['kit_signups'], prev_totals['kit_signups'])} |",
         f"| Sign-ups seen by GA4 | {totals['signups']} | {prev_totals['signups']} | {change(totals['signups'], prev_totals['signups'])} |",
         f"| Sessions from a known post or campaign | {pct(totals['known_share'])} | {pct(prev_totals['known_share'])} | target 80% |", "",
         "## By campaign and post", ""]
    ranked = sorted(table.items(), key=lambda kv: (-kv[1]["sessions"], kv[0]))[:MAX_ROWS]
    if ranked:
        L += ["| Campaign | Post | Sessions | New users | Sign-ups |", "| --- | --- | --- | --- | --- |"]
        L += [f"| {c or '(not set)'} | {p or '(not set)'} | {v['sessions']} | {v['new_users']} | {v['signups']} |" for (c, p), v in ranked]
        if len(table) > MAX_ROWS:
            L.append(f"\n{len(table) - MAX_ROWS} smaller rows not shown.")
    else:
        L.append("No sessions this week.")
    published, planned = post_lists(posts_doc, monday, sunday)
    L += ["", "## Posts published this week", ""]
    L += [f"- {p.get('published_date') or p['planned_date']} {p['id']}: {p['title']}" for p in published] or ["- None"]
    L += ["", "## Next posts planned", ""]
    L += [f"- {p['planned_date']} {p['id']}: {p['title']} ({', '.join(c['channel'] for c in p.get('channels') or [])})" for p in planned] or ["- None planned"]
    return "\n".join(L) + "\n"


def check_fields(ga4):
    meta = ga4.metadata()
    have = {d["apiName"] for d in meta.get("dimensions", [])} | {m["apiName"] for m in meta.get("metrics", [])}
    missing = [f for f in DIMENSIONS + METRICS if f not in have]
    for f in missing:
        print("MISSING", f)
    print("ok" if not missing else f"{len(missing)} field(s) missing")
    return 1 if missing else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", help="ISO week, e.g. 2026-W51; default: the week that ended yesterday")
    ap.add_argument("--out")
    ap.add_argument("--posts", default="marketing/posts.yaml")
    ap.add_argument("--check-fields", action="store_true")
    a = ap.parse_args(argv)
    from sources import GA4Client, KitClient
    ga4 = GA4Client()
    if a.check_fields:
        return check_fields(ga4)
    if not a.week:
        y, w, _ = (dt.datetime.now(TZ).date() - dt.timedelta(days=1)).isocalendar()
        a.week = f"{y}-W{w:02d}"
    kit = KitClient()
    table, totals = collect(a.week, ga4, kit)
    _, prev = collect(previous_week(a.week), ga4, kit)
    pulled = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    text = render(a.week, table, totals, prev, yaml.safe_load(Path(a.posts).read_text()), pulled)
    out = Path(a.out or f"marketing/reviews/{a.week}.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(f"wrote {out} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
