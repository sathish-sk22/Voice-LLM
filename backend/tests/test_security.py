from tests.conftest import register_and_get_headers


def test_security_headers_and_sql_injection_safety(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"
    assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"

    headers, _ = register_and_get_headers(client, email="sec@acme.test")
    # Parameterized ORM search handles SQL injection payloads safely
    sqli = client.get("/api/v1/leads?search=' OR 1=1 --", headers=headers)
    assert sqli.status_code == 200
    assert sqli.get_json()["leads"] == []

    # Unauthenticated endpoints return 401
    for path in ["/api/v1/leads", "/api/v1/campaigns", "/api/v1/documents", "/api/v1/analytics/leads"]:
        assert client.get(path).status_code == 401
