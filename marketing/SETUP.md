# Setup for the weekly marketing review

About 30 to 45 minutes, plus writing the PDF. Steps 1 to 4 need Chaco's own accounts. When done, send Claude the two public IDs from steps 2 and 3 (the GA4 measurement ID and the Kit form ID); never paste a key or password into the thread.

## 1. Turn on GitHub Pages (2 min)

Repository **Settings > Pages > Build and deployment > Source: GitHub Actions**. The site deploys from `site/` on the next push to `main` and is served at https://agent-alchemy-ai.github.io/marketing-alchemy/.

## 2. Google Analytics 4 (10 min)

1. At analytics.google.com, create an account "Agent Alchemy" and a property "Agent Alchemy site".
2. **Reporting time zone: United States, Denver (America/Denver).** The review's weeks depend on it.
3. Add a **Web** data stream for `https://agent-alchemy-ai.github.io/marketing-alchemy/`. Copy the **Measurement ID** (`G-...`); it is public.
4. **Admin > Events > Key events > New key event**: `generate_lead`.
5. Note the numeric **Property ID** (Admin > Property details).

## 3. Kit (10 min, plus the PDF)

1. Sign up for the free plan at kit.com.
2. Create an **inline form** named "Spec-first checklist". In its settings, turn on the **incentive email** and attach the PDF.
3. The **form ID** is the number in the form's URL or embed code; it is public.
4. **Settings > Developer > API keys (v4)**: create a key named "weekly-review".

## 4. Read access for the weekly job (10 min)

1. At console.cloud.google.com, create a project "agent-alchemy-analytics" and enable the **Google Analytics Data API**.
2. **IAM > Service accounts > Create**: "weekly-review". Then **Keys > Add key > JSON**; a file downloads.
3. In GA4 **Admin > Property access management**, add the service account's email with the **Viewer** role.

## 5. Repository secrets (3 min)

Repository **Settings > Secrets and variables > Actions > New repository secret**, four times:

| Secret | Value |
| --- | --- |
| `GA4_SERVICE_ACCOUNT_JSON` | the whole JSON key file from step 4 |
| `GA4_PROPERTY_ID` | the numeric property ID from step 2 |
| `KIT_API_KEY` | the v4 key from step 3 |
| `KIT_FORM_ID` | the form ID from step 3 |

Then delete the downloaded JSON key file from your computer.
