from tests.conftest import register_and_get_headers


def test_campaign_lifecycle_and_review(client):
    headers, _ = register_and_get_headers(client, email="camp@acme.test")

    lead_id = client.post(
        "/api/v1/leads", headers=headers, json={"full_name": "Ramesh", "phone": "9998887776"}
    ).get_json()["lead"]["id"]

    camp = client.post(
        "/api/v1/campaigns",
        headers=headers,
        json={"name": "Chennai Nameplates", "target_location": "Chennai"},
    )
    assert camp.status_code == 201
    camp_id = camp.get_json()["campaign"]["id"]

    # Associate lead (duplicate association is idempotent)
    assert client.post(
        f"/api/v1/campaigns/{camp_id}/leads", headers=headers, json={"lead_ids": [lead_id]}
    ).status_code == 200
    assert client.post(
        f"/api/v1/campaigns/{camp_id}/leads", headers=headers, json={"lead_ids": [lead_id]}
    ).get_json()["added_count"] == 0

    # Approval blocked when lead consent is still Pending
    blocked = client.post(f"/api/v1/campaigns/{camp_id}/review", headers=headers, json={"approve": True})
    assert blocked.status_code == 400

    # Grant consent -> review & approve succeeds
    client.put(f"/api/v1/leads/{lead_id}/eligibility", headers=headers, json={"consent_status": "Granted"})
    approved = client.post(f"/api/v1/campaigns/{camp_id}/review", headers=headers, json={"approve": True})
    assert approved.status_code == 200
    assert approved.get_json()["campaign"]["status"] == "Active"

    # Pause, complete, remove lead, delete campaign
    assert client.patch(
        f"/api/v1/campaigns/{camp_id}/status", headers=headers, json={"status": "Paused"}
    ).status_code == 200
    assert client.patch(
        f"/api/v1/campaigns/{camp_id}/status", headers=headers, json={"status": "Completed"}
    ).status_code == 200
    assert client.delete(f"/api/v1/campaigns/{camp_id}/leads/{lead_id}", headers=headers).status_code == 200
    assert client.delete(f"/api/v1/campaigns/{camp_id}", headers=headers).status_code == 200
