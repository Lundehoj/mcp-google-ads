"""Ad-hoc verification of the Keyword Planner endpoints against the live API.

Reuses google_ads_server's credential/header logic and replicates the exact
payload the new tools build, so a green run confirms the integration works.
"""
import json
import requests

from google_ads_server import (
    get_credentials,
    get_headers,
    format_customer_id,
    API_VERSION,
)

CUSTOMER_ID = "2839411343"  # Grunk Event Firmajulefrokost (Danish, seasonal seeds)


def _post(path: str, payload: dict):
    creds = get_credentials()
    headers = get_headers(creds)
    cid = format_customer_id(CUSTOMER_ID)
    url = f"https://googleads.googleapis.com/{API_VERSION}/customers/{cid}:{path}"
    resp = requests.post(url, headers=headers, json=payload)
    print(f"\n=== {path} -> HTTP {resp.status_code} ===")
    if resp.status_code != 200:
        print(resp.text)
        return None
    return resp.json()


def test_ideas():
    payload = {
        "language": "languageConstants/1009",
        "geoTargetConstants": ["geoTargetConstants/2208"],
        "keywordPlanNetwork": "GOOGLE_SEARCH",
        "pageSize": 10,
        "keywordSeed": {"keywords": ["firmajulefrokost", "julefrokost firma"]},
    }
    data = _post("generateKeywordIdeas", payload)
    if not data:
        return
    results = data.get("results", [])
    print(f"got {len(results)} ideas; first 5:")
    for r in results[:5]:
        m = r.get("keywordIdeaMetrics", {}) or {}
        print(f"  {r.get('text'):<40} avg={m.get('avgMonthlySearches')} "
              f"comp={m.get('competition')} "
              f"bid={m.get('lowTopOfPageBidMicros')}-{m.get('highTopOfPageBidMicros')}")


def test_historical():
    payload = {
        "keywords": ["firmajulefrokost", "julefrokost odense"],
        "language": "languageConstants/1009",
        "geoTargetConstants": ["geoTargetConstants/2208"],
        "keywordPlanNetwork": "GOOGLE_SEARCH",
    }
    data = _post("generateKeywordHistoricalMetrics", payload)
    if not data:
        return
    results = data.get("results", [])
    print(f"got {len(results)} results:")
    for r in results:
        m = r.get("keywordMetrics", {}) or {}
        print(f"  {r.get('text'):<40} avg={m.get('avgMonthlySearches')} "
              f"comp={m.get('competition')}")


if __name__ == "__main__":
    test_ideas()
    test_historical()
