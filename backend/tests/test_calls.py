from tests.conftest import register_and_get_headers


def test_call_history_crud_and_validation(client):
    headers, _ = register_and_get_headers(client, email="calls@acme.test")
    lead_id = client.post(
        "/api/v1/leads", headers=headers, json={"full_name": "Vikram"}
    ).get_json()["lead"]["id"]

    # Missing lead rejected
    assert client.post(
        "/api/v1/calls", headers=headers, json={"lead_id": 99999, "call_status": "Completed"}
    ).status_code == 404

    created = client.post(
        "/api/v1/calls",
        headers=headers,
        json={
            "lead_id": lead_id,
            "duration_seconds": 120,
            "call_status": "Completed",
            "interest_level": "High",
            "conversation_summary": "Manual call log",
        },
    )
    assert created.status_code == 201
    cid = created.get_json()["call"]["id"]

    assert len(client.get("/api/v1/calls", headers=headers).get_json()["calls"]) == 1
    assert client.get(f"/api/v1/calls/{cid}", headers=headers).status_code == 200
