from fastapi import status
from fastapi.testclient import TestClient


def test_list_subdivisions_when_ok(client: TestClient, user_header_token):
    response = client.get("/api/v1/subdivisions", headers=user_header_token)

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["Cache-Control"] == "private, max-age=86400"
    subdivisions = response.json()
    assert len(subdivisions) == 5046
    assert {
        "code": "US-CA",
        "name": "California",
        "country_alpha_3": "USA",
    } in subdivisions


def test_list_subdivisions_when_not_authenticated(client: TestClient):
    response = client.get("/api/v1/subdivisions")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
