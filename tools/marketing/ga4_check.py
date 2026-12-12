"""A-2.3: a visit from a tagged test link shows up in GA4 with its campaign.

  python3 tools/marketing/ga4_check.py --realtime --campaign vs1-test

GA4 realtime reports do not break users down by campaign, so the check reads the standard report for
today and yesterday, filtered to the campaign. Standard reports can lag by several hours: run it again
later if it fails right after the test visit.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--realtime", action="store_true", help="kept for the assertion's command line")
    ap.add_argument("--campaign", required=True)
    a = ap.parse_args(argv)
    from sources import GA4Client
    body = {"dateRanges": [{"startDate": "yesterday", "endDate": "today"}],
            "dimensions": [{"name": "sessionCampaignName"}], "metrics": [{"name": "sessions"}],
            "dimensionFilter": {"filter": {"fieldName": "sessionCampaignName", "stringFilter": {"value": a.campaign}}}}
    rep = GA4Client().run_report(body)
    sessions = sum(int(r["metricValues"][0]["value"]) for r in rep.get("rows") or [])
    print(f"sessions with campaign {a.campaign} since yesterday: {sessions}")
    return 0 if sessions >= 1 else 1


if __name__ == "__main__":
    sys.exit(main())
