from tests.conftest import register_and_get_headers


def test_followups_crud_and_validation(client):
    headers, _ = register_and_get_headers(client, email="fu@acme.test")
    lead_id = client.post(
        "/api/v1/leads", headers=headers, json={"full_name": "Sneha"}
    ).get_json()["lead"]["id"]

    # Invalid date rejected
    assert client.post(
        "/api/v1/followups",
        headers=headers,
        json={"lead_id": lead_id, "followup_date": "not-a-date"},
    ).status_code == 400

    created = client.post(
        "/api/v1/followups",
        headers=headers,
        json={"lead_id": lead_id, "followup_date": "2026-12-30T10:00:00", "notes": "Call back"},
    )
    assert created.status_code == 201
    fid = created.get_json()["followup"]["id"]

    assert len(client.get("/api/v1/followups?status=Pending", headers=headers).get_json()["followups"]) == 1
    assert client.put(
        f"/api/v1/followups/{fid}", headers=headers, json={"status": "Completed"}
    ).status_code == 200
    assert client.delete(f"/api/v1/followups/{fid}", headers=headers).status_code == 200
