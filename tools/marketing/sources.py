"""Live data sources for the weekly review: GA4 Data API and Kit API v4.

Credentials come only from environment variables, which GitHub Actions fills from repository secrets:
GA4_SERVICE_ACCOUNT_JSON, GA4_PROPERTY_ID, KIT_API_KEY, KIT_FORM_ID.
"""
import json
import os
import urllib.parse
import urllib.request

GA4 = "https://analyticsdata.googleapis.com/v1beta"
KIT = "https://api.kit.com/v4"


def _http(method, url, headers=None, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


class GA4Client:
    def __init__(self, property_id=None, sa_json=None):
        self.property_id = property_id or os.environ["GA4_PROPERTY_ID"]
        info = json.loads(sa_json or os.environ["GA4_SERVICE_ACCOUNT_JSON"])
        from google.oauth2 import service_account  # imported here so tests need no Google libraries
        from google.auth.transport.requests import Request
        creds = service_account.Credentials.from_service_account_info(
            info, scopes=["https://www.googleapis.com/auth/analytics.readonly"])
        creds.refresh(Request())
        self._auth = {"Authorization": f"Bearer {creds.token}"}

    def run_report(self, body):
        return _http("POST", f"{GA4}/properties/{self.property_id}:runReport", self._auth, body)

    def run_realtime(self, body):
        return _http("POST", f"{GA4}/properties/{self.property_id}:runRealtimeReport", self._auth, body)

    def metadata(self):
        return _http("GET", f"{GA4}/properties/{self.property_id}/metadata", self._auth)


class KitClient:
    def __init__(self, api_key=None, form_id=None):
        self._auth = {"X-Kit-Api-Key": api_key or os.environ["KIT_API_KEY"], "Accept": "application/json"}
        self.form_id = form_id or os.environ["KIT_FORM_ID"]

    def count_form_subscribers(self, added_after, added_before):
        """Count subscribers added to the form in [added_after, added_before), ISO 8601 UTC strings."""
        total, cursor = 0, None
        while True:
            q = {"added_after": added_after, "added_before": added_before, "per_page": 1000, "status": "all"}
            if cursor:
                q["after"] = cursor
            page = _http("GET", f"{KIT}/forms/{self.form_id}/subscribers?{urllib.parse.urlencode(q)}", self._auth)
            total += len(page.get("subscribers") or [])
            pag = page.get("pagination") or {}
            if not pag.get("has_next_page"):
                return total
            cursor = pag.get("end_cursor")
