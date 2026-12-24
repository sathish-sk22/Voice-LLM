from tests.conftest import register_and_get_headers


def test_lead_crud_search_filter_sort_pagination_bulk(client):
    headers, _ = register_and_get_headers(client, email="leads@acme.test")

    # Missing required full_name
    assert client.post("/api/v1/leads", headers=headers, json={"phone": "123"}).status_code == 400
    # Invalid email
    assert client.post(
        "/api/v1/leads", headers=headers, json={"full_name": "Bad", "email": "bad-email"}
    ).status_code == 400

    r1 = client.post(
        "/api/v1/leads",
        headers=headers,
        json={
            "full_name": "Priya Sharma",
            "business_name": "Sharma Logistics",
            "email": "priya@sharma.in",
            "location": "Bengaluru",
            "business_category": "Logistics",
            "status": "New",
        },
    )
    assert r1.status_code == 201
    id1 = r1.get_json()["lead"]["id"]

    r2 = client.post(
        "/api/v1/leads",
        headers=headers,
        json={
            "full_name": "Arjun Mehta",
            "business_name": "Mehta Tools",
            "email": "arjun@mehta.in",
            "location": "Chennai",
            "business_category": "Manufacturing",
            "status": "Contacted",
        },
    )
    assert r2.status_code == 201
    id2 = r2.get_json()["lead"]["id"]

    # Search, filter, sort, paginate
    assert len(client.get("/api/v1/leads?search=Priya", headers=headers).get_json()["leads"]) == 1
    assert len(client.get("/api/v1/leads?location=Chennai", headers=headers).get_json()["leads"]) == 1
    sorted_asc = client.get("/api/v1/leads?sort_by=full_name&sort_dir=asc", headers=headers).get_json()["leads"]
    assert sorted_asc[0]["full_name"] == "Arjun Mehta"
    paged = client.get("/api/v1/leads?page=1&per_page=1", headers=headers).get_json()
    assert len(paged["leads"]) == 1 and paged["pagination"]["total"] == 2

    # Bulk status update
    bulk = client.patch(
        "/api/v1/leads/bulk-status",
        headers=headers,
        json={"lead_ids": [id1, id2], "status": "Qualified"},
    )
    assert bulk.status_code == 200 and bulk.get_json()["updated_count"] == 2

    # Update & delete
    assert client.put(f"/api/v1/leads/{id1}", headers=headers, json={"notes": "VIP"}).status_code == 200
    assert client.delete(f"/api/v1/leads/{id2}", headers=headers).status_code == 200
    assert client.get(f"/api/v1/leads/{id2}", headers=headers).status_code == 404


def test_csv_import_export_duplicates_and_eligibility(client):
    headers, _ = register_and_get_headers(client, email="csv@acme.test")

    # Empty CSV rejected
    assert client.post("/api/v1/leads/import", headers=headers, json={"csv_text": ""}).status_code == 400

    csv_data = (
        "full_name,business_name,phone,email,location,business_category\n"
        "Kiran Rao,Rao Precision,9876543210,kiran@rao.in,Chennai,Manufacturing\n"
        "Kiran Dup,Rao Precision,9876543210,kiran@rao.in,Chennai,Manufacturing\n"
    )
    imp = client.post("/api/v1/leads/import", headers=headers, json={"csv_text": csv_data})
    assert imp.status_code == 201
    assert imp.get_json()["imported"] == 1
    assert imp.get_json()["duplicates"] == 1

    exp = client.get("/api/v1/leads/export", headers=headers)
    assert exp.status_code == 200 and "Kiran Rao" in exp.get_data(as_text=True)

    lead_id = client.get("/api/v1/leads", headers=headers).get_json()["leads"][0]["id"]
    elig0 = client.get(f"/api/v1/leads/{lead_id}/eligibility", headers=headers)
    assert elig0.status_code == 200 and elig0.get_json()["eligibility"]["eligible"] is False

    elig1 = client.put(
        f"/api/v1/leads/{lead_id}/eligibility",
        headers=headers,
        json={"consent_status": "Granted", "contact_channel": "Phone"},
    )
    assert elig1.status_code == 200 and elig1.get_json()["eligibility"]["eligible"] is True
