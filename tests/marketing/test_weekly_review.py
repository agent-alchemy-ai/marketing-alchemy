"""A-6.1 to A-6.4 and A-7.1, on fixture GA4 and Kit responses."""
import datetime as dt

import pytest
import weekly_review as wr

POSTS = {
    "site": "https://agent-alchemy-ai.github.io/marketing-alchemy/",
    "posts": [
        {"id": "P-001", "title": "Specs as a primitive", "campaign": "specs-as-primitive", "planned_date": "2026-12-16",
         "status": "published", "channels": [{"channel": "x"}]},
        {"id": "P-002", "title": "Specs in the SDLC", "campaign": "specs-in-the-sdlc", "planned_date": "2026-12-22",
         "status": "planned", "channels": [{"channel": "x"}, {"channel": "linkedin"}]},
        {"id": "P-000", "title": "Old post", "campaign": "old", "planned_date": "2026-12-01", "status": "published"},
    ],
}


def report(rows):
    return {"rows": [{"dimensionValues": [{"value": c}, {"value": p}], "metricValues": [{"value": str(v)} for v in vals]}
                     for (c, p), vals in rows]}


WEEKS = {
    "2026-12-14": (report([(("specs-as-primitive", "p-001"), (30, 20)), (("(direct)", "(not set)"), (10, 8))]),
                   report([(("specs-as-primitive", "p-001"), (3,))])),
    "2026-12-07": (report([(("(direct)", "(not set)"), (5, 5))]), report([])),
}


class FakeGA4:
    def __init__(self):
        self.calls = []

    def run_report(self, body):
        self.calls.append(body)
        start = body["dateRanges"][0]["startDate"]
        traffic, signups = WEEKS[start]
        return signups if "dimensionFilter" in body else traffic


class FakeKit:
    def __init__(self):
        self.calls = []

    def count_form_subscribers(self, after, before):
        self.calls.append((after, before))
        return {"2026-12-14T07:00:00Z": 4, "2026-12-07T07:00:00Z": 0}[after]


@pytest.fixture
def review():
    ga4, kit = FakeGA4(), FakeKit()
    table, totals = wr.collect("2026-W51", ga4, kit)
    _, prev = wr.collect(wr.previous_week("2026-W51"), ga4, kit)
    text = wr.render("2026-W51", table, totals, prev, POSTS, "2026-12-21 15:00")
    return text, ga4, kit


def test_sections(review):
    text, _, _ = review
    for heading in ["## Totals", "## By campaign and post", "## Posts published this week", "## Next posts planned"]:
        assert heading in text
    assert "Data pulled 2026-12-21 15:00 UTC" in text


def test_counts_match_source(review):
    text, _, _ = review
    assert "| Sessions | 40 | 5 | +700% |" in text
    assert "| New users | 28 | 5 | +460% |" in text
    assert "| Sign-ups (Kit, of record) | 4 | 0 | new |" in text
    assert "| Sign-ups seen by GA4 | 3 | 0 | new |" in text
    assert "| Sessions from a known post or campaign | 75% | 0% | target 80% |" in text
    assert "| specs-as-primitive | p-001 | 30 | 20 | 3 |" in text


def test_week_bounds(review):
    _, ga4, kit = review
    assert wr.week_bounds("2026-W51") == (dt.date(2026, 12, 14), dt.date(2026, 12, 20))
    assert wr.week_bounds(wr.previous_week("2026-W51")) == (dt.date(2026, 12, 7), dt.date(2026, 12, 13))
    assert ga4.calls[0]["dateRanges"] == [{"startDate": "2026-12-14", "endDate": "2026-12-20"}]
    # Denver is UTC-7 in December: Monday 00:00 local is 07:00 UTC.
    assert kit.calls[0] == ("2026-12-14T07:00:00Z", "2026-12-21T07:00:00Z")


def test_posts_sections(review):
    text, _, _ = review
    published = text.split("## Posts published this week")[1].split("##")[0]
    planned = text.split("## Next posts planned")[1]
    assert "P-001" in published and "P-000" not in published
    assert "2026-12-22 P-002: Specs in the SDLC (x, linkedin)" in planned


def test_length(review):
    text, _, _ = review
    assert len(text.splitlines()) <= wr.MAX_LINES


def test_length_with_many_campaigns():
    rows = [((f"c{i}", f"p-{i:03d}"), (i + 1, 1)) for i in range(40)]
    table, totals = wr.summarize(report(rows), report([]))
    totals["kit_signups"] = 0
    text = wr.render("2026-W51", table, totals, dict(totals), POSTS, "x")
    assert len(text.splitlines()) <= wr.MAX_LINES
    assert "30 smaller rows not shown." in text
