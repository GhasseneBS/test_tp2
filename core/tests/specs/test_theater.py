import pytest

from core.tests.fixtures import user_company, user_bob


@pytest.mark.django_db
def test_create_theater(user_company):
    # Given
    payload = {
        "name": "UGC Bercy",
        "address": "12 rue de Bercy, Paris",
        "provider": "ugc",
    }

    # When
    response = user_company.client.post(
        "/core/theater/create/", payload, content_type="application/json"
    )

    # Then
    assert response.status_code == 201
    created = response.json()
    assert created["name"] == "UGC Bercy"
    assert created["address"] == "12 rue de Bercy, Paris"
    assert created["provider"] == "ugc"
    assert created["owner_id"] == user_company.id

    response = user_company.client.get(
        f"/core/theater/get/?id={created['id']}"
    )
    assert response.status_code == 200
    assert response.json()["name"] == "UGC Bercy"


@pytest.mark.django_db
def test_create_theater__non_company_forbidden(user_bob):
    # Given
    payload = {
        "name": "MK2 Gambetta",
        "address": "4 place Gambetta, Paris",
    }

    # When
    response = user_bob.client.post(
        "/core/theater/create/", payload, content_type="application/json"
    )

    # Then
    assert response.status_code == 403
