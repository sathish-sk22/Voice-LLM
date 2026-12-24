import io
from tests.conftest import register_and_get_headers


def test_multi_tenant_isolation_across_all_modules(client):
    headers_a, _ = register_and_get_headers(client, email="abc@ind.test", business_name="ABC Industries")
    headers_b, _ = register_and_get_headers(client, email="xyz@ent.test", business_name="XYZ Enterprises")

    # Tenant A creates resources
    lead_id = client.post("/api/v1/leads", headers=headers_a, json={"full_name": "A Lead"}).get_json()["lead"]["id"]
    camp_id = client.post("/api/v1/campaigns", headers=headers_a, json={"name": "A Camp"}).get_json()["campaign"]["id"]
    doc_id = client.post(
        "/api/v1/documents",
        headers=headers_a,
        data={"file": (io.BytesIO(b"%PDF-1.4 secret"), "secret.pdf")},
        content_type="multipart/form-data",
    ).get_json()["document"]["id"]
    inter_id = client.post(
        "/api/v1/interactions", headers=headers_a, json={"lead_id": lead_id, "interaction_type": "Phone"}
    ).get_json()["interaction"]["id"]
    fu_id = client.post(
        "/api/v1/followups", headers=headers_a, json={"lead_id": lead_id, "followup_date": "2026-12-31T10:00:00"}
    ).get_json()["followup"]["id"]

    # Tenant B cannot read, update, download, or delete Tenant A's records
    assert client.get("/api/v1/leads", headers=headers_b).get_json()["leads"] == []
    assert client.get(f"/api/v1/leads/{lead_id}", headers=headers_b).status_code == 404
    assert client.put(f"/api/v1/leads/{lead_id}", headers=headers_b, json={"status": "Qualified"}).status_code == 404
    assert client.get(f"/api/v1/campaigns/{camp_id}", headers=headers_b).status_code == 404
    assert client.get(f"/api/v1/documents/{doc_id}/download", headers=headers_b).status_code == 404
    assert client.delete(f"/api/v1/documents/{doc_id}", headers=headers_b).status_code == 404
    assert client.get(f"/api/v1/interactions/{inter_id}", headers=headers_b).status_code == 404
    assert client.put(f"/api/v1/followups/{fu_id}", headers=headers_b, json={"status": "Completed"}).status_code == 404
    assert client.get("/api/v1/analytics/leads", headers=headers_b).get_json()["total_leads"] == 0
