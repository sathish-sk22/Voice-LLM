from tests.conftest import register_and_get_headers


def test_business_profile_get_and_update(client):
    headers, reg = register_and_get_headers(
        client, email="biz@acme.test", business_name="Acme Industries"
    )
    assert reg["business"]["name"] == "Acme Industries"

    res = client.get("/api/v1/business/profile", headers=headers)
    assert res.status_code == 200
    assert res.get_json()["business"]["name"] == "Acme Industries"

    upd = client.put(
        "/api/v1/business/profile",
        headers=headers,
        json={
            "name": "Acme Global",
            "website": "https://acme.test",
            "city": "Chennai",
            "country": "India",
            "industry": "Manufacturing",
        },
    )
    assert upd.status_code == 200
    assert upd.get_json()["business"]["name"] == "Acme Global"
    assert upd.get_json()["profile"]["city"] == "Chennai"


def test_business_profile_requires_auth(client):
    assert client.get("/api/v1/business/profile").status_code == 401
    assert client.put("/api/v1/business/profile", json={"name": "Hack"}).status_code == 401
