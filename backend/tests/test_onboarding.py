from tests.conftest import register_and_get_headers


def test_onboarding_partial_and_complete(client):
    headers, _ = register_and_get_headers(
        client, email="onboard@namelabs.in", business_name="NameLabs Mfg"
    )

    init = client.get("/api/v1/business/onboarding", headers=headers)
    assert init.status_code == 200
    assert init.get_json()["onboarding_completed"] is False
    assert init.get_json()["onboarding_step"] == 1

    # Invalid step rejected
    assert client.put(
        "/api/v1/business/onboarding",
        headers=headers,
        json={"onboarding_step": "two"},
    ).status_code == 400

    # Save step 2
    step2 = client.put(
        "/api/v1/business/onboarding",
        headers=headers,
        json={
            "industry": "Industrial Manufacturing",
            "city": "Chennai",
            "products_services": "Industrial nameplates",
            "onboarding_step": 2,
            "onboarding_completed": False,
        },
    )
    assert step2.status_code == 200
    assert step2.get_json()["onboarding_step"] == 2
    assert step2.get_json()["onboarding_completed"] is False

    # Complete onboarding
    done = client.put(
        "/api/v1/business/onboarding",
        headers=headers,
        json={"primary_contact": "Sathish", "onboarding_step": 3, "onboarding_completed": True},
    )
    assert done.status_code == 200
    assert done.get_json()["onboarding_completed"] is True
