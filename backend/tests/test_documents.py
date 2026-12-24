import io
from tests.conftest import register_and_get_headers


def test_document_upload_validation_download_delete(client):
    headers, _ = register_and_get_headers(client, email="docs@acme.test")

    # Non-PDF rejected
    assert client.post(
        "/api/v1/documents",
        headers=headers,
        data={"file": (io.BytesIO(b"hello"), "notes.txt")},
        content_type="multipart/form-data",
    ).status_code == 400

    # Empty file rejected
    assert client.post(
        "/api/v1/documents",
        headers=headers,
        data={"file": (io.BytesIO(b""), "empty.pdf")},
        content_type="multipart/form-data",
    ).status_code == 400

    # Valid PDF upload
    up = client.post(
        "/api/v1/documents",
        headers=headers,
        data={"file": (io.BytesIO(b"%PDF-1.4 catalogue"), "catalogue.pdf"), "category": "Catalogue"},
        content_type="multipart/form-data",
    )
    assert up.status_code == 201
    doc_id = up.get_json()["document"]["id"]

    assert len(client.get("/api/v1/documents", headers=headers).get_json()["documents"]) == 1
    assert client.get(f"/api/v1/documents/{doc_id}/download", headers=headers).status_code == 200
    assert client.delete(f"/api/v1/documents/{doc_id}", headers=headers).status_code == 200
    assert client.get(f"/api/v1/documents/{doc_id}", headers=headers).status_code == 404
