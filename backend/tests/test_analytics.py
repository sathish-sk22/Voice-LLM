from tests.conftest import register_and_get_headers


def test_analytics_endpoints_match_database(client):
    headers, _ = register_and_get_headers(client, email="an@acme.test")

    lid = client.post(
        "/api/v1/leads",
        headers=headers,
        json={"full_name": "L1", "status": "Qualified", "business_category": "Manufacturing", "location": "Chennai"},
    ).get_json()["lead"]["id"]
    client.post("/api/v1/campaigns", headers=headers, json={"name": "Camp 1"})
    client.post("/api/v1/interactions", headers=headers, json={"lead_id": lid, "interaction_type": "Email"})
    fu = client.post(
        "/api/v1/followups",
        headers=headers,
        json={"lead_id": lid, "followup_date": "2020-01-01T10:00:00"},
    ).get_json()["followup"]["id"]

    leads_an = client.get("/api/v1/analytics/leads", headers=headers).get_json()
    assert leads_an["total_leads"] == 1
    assert leads_an["qualified_leads"] == 1

    camp_an = client.get("/api/v1/analytics/campaigns", headers=headers).get_json()
    assert camp_an["total_campaigns"] == 1

    int_an = client.get("/api/v1/analytics/interactions", headers=headers).get_json()
    assert int_an["total_interactions"] == 1

    fu_an = client.get("/api/v1/analytics/followups", headers=headers).get_json()
    assert fu_an["total_followups"] == 1
    assert fu_an["overdue"] == 1

    client.put(f"/api/v1/followups/{fu}", headers=headers, json={"status": "Completed"})
    assert client.get("/api/v1/analytics/followups", headers=headers).get_json()["completion_rate"] == 100.0
