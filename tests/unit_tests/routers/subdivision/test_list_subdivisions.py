from pathlib import Path

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from pydantic import TypeAdapter

import app.service.subdivision as subdivision_service
from app.model.subdivision import SubdivisionReadDTO

FIXTURE_PATH = Path(__file__).parent / "subdivisions.json"


@pytest.fixture
def subdivisions_fixture(monkeypatch):
    monkeypatch.setattr(subdivision_service, "_SUBDIVISIONS_PATH", FIXTURE_PATH)
    subdivision_service.all.cache_clear()
    yield
    subdivision_service.all.cache_clear()


def test_list_subdivisions_when_ok(
    client: TestClient, user_header_token, subdivisions_fixture
):
    response = client.get("/api/v1/subdivisions", headers=user_header_token)

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["Cache-Control"] == "private, max-age=86400"
    subdivisions = TypeAdapter(list[SubdivisionReadDTO]).validate_python(
        response.json()
    )
    assert subdivisions == [
        SubdivisionReadDTO(code="GB-ENG", name="England", country_alpha_3="GBR"),
        SubdivisionReadDTO(code="US-CA", name="California", country_alpha_3="USA"),
    ]


def test_list_subdivisions_when_not_authenticated(client: TestClient):
    response = client.get("/api/v1/subdivisions")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
