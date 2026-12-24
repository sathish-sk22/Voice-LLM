from tests.conftest import register_and_get_headers


def test_dashboard_metrics_match_database(client):
    headers, _ = register_and_get_headers(client, email="dash@acme.test")

    l1 = client.post("/api/v1/leads", headers=headers, json={"full_name": "L1", "status": "Interested"}).get_json()["lead"]["id"]
    client.post("/api/v1/leads", headers=headers, json={"full_name": "L2", "status": "Qualified"})
    client.post("/api/v1/campaigns", headers=headers, json={"name": "C1"})
    client.post("/api/v1/followups", headers=headers, json={"lead_id": l1, "followup_date": "2026-12-31T10:00:00"})

    ov = client.get("/api/v1/dashboard/overview", headers=headers)
    assert ov.status_code == 200
    kpis = ov.get_json()["kpis"]
    assert kpis["total_leads"] == 2
    assert kpis["interested_leads"] == 1
    assert kpis["qualified_leads"] == 1
    assert kpis["total_campaigns"] == 1
    assert kpis["pending_followups"] == 1

    assert client.get("/api/v1/dashboard/lead-statistics", headers=headers).status_code == 200
    assert client.get("/api/v1/dashboard/campaign-statistics", headers=headers).status_code == 200
