# Build notes, Phase 3

What was built, against `02-requirements/requirements-spec.yaml` (approved D12):

| Path | Requirement |
| --- | --- |
| `site/index.html`, `site/privacy.html`, `site/style.css` | R-1 |
| `site/config.js`, `site/analytics.js` | R-2, R-3 |
| `tools/marketing/links.py` | R-4, R-5 |
| `tools/marketing/weekly_review.py`, `sources.py` | R-6, R-7 |
| `tools/marketing/ga4_check.py`, `kit_check.py` | A-2.3, A-3.1 |
| `.github/workflows/weekly-review.yml` | R-8 |
| `.github/workflows/pages.yml` | deploys R-1 |
| `.github/workflows/verify.yml` | runs `verify.py` on every PR |
| `vertical-slice-1/tools/verify.py`, `no_secrets.py`, `check_workflow.py` | Phase 4, A-8.1, A-9.1 |
| `marketing/SETUP.md` | Chaco's setup steps |

## Findings during the build

| # | Finding | What was done | Needs Chaco? |
| --- | --- | --- | --- |
| B-1 | GA4 realtime reports cannot break users down by campaign, so A-2.3 cannot check the campaign in realtime | `ga4_check.py` reads the standard report for yesterday and today, filtered to the campaign; it can lag a few hours | No: the assertion's intent is unchanged, only its timing |
| B-2 | A-2.1 passes on the placeholder ID `G-PENDINGSETUP`, because the pattern matches | `verify.py` reports setup placeholders separately, and Phase 4 is not done while any remain | No |
| B-3 | GitHub cron is UTC only, so "08:00 Mountain" is 08:00 in winter and 09:00 in summer | `0 15 * * 1`; noted in the workflow | No: Chaco can ask to move it to 14:00 UTC in March |
| B-4 | A GA4 date range uses the property's time zone, so the property must be set to America/Denver | Step 2.2 of SETUP.md | Yes, during setup |
| B-5 | Kit's form endpoint is assumed to accept a cross-site POST from the page, as its own embed script does | Unverified until A-3.1 runs live | No, checked in Phase 4 |

Offline verify: 13 pass, 0 fail, 4 pending (live checks), nothing untraced.
