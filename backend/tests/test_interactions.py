from tests.conftest import register_and_get_headers


def test_interactions_crud_and_validation(client):
    headers, _ = register_and_get_headers(client, email="inter@acme.test")
    lead_id = client.post(
        "/api/v1/leads", headers=headers, json={"full_name": "Neha"}
    ).get_json()["lead"]["id"]

    # Invalid interaction type
    assert client.post(
        "/api/v1/interactions",
        headers=headers,
        json={"lead_id": lead_id, "interaction_type": "Telepathy"},
    ).status_code == 400

    # Create & retrieve
    created = client.post(
        "/api/v1/interactions",
        headers=headers,
        json={
            "lead_id": lead_id,
            "interaction_type": "Meeting",
            "notes": "Demo walkthrough",
            "outcome": "Interested",
            "next_action": "Send quote",
        },
    )
    assert created.status_code == 201
    iid = created.get_json()["interaction"]["id"]

    assert len(client.get("/api/v1/interactions?interaction_type=Meeting", headers=headers).get_json()["interactions"]) == 1
    assert client.get(f"/api/v1/interactions/{iid}", headers=headers).status_code == 200
    assert client.put(
        f"/api/v1/interactions/{iid}", headers=headers, json={"outcome": "Closed Won"}
    ).status_code == 200
