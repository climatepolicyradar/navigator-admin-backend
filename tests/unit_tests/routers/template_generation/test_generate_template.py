from io import BytesIO

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from openpyxl import load_workbook

from app.api.api_v1.routers.generate_template import XLSX_MEDIA_TYPE


def test_generate_template_returns_valid_xlsx_file(
    client: TestClient, superuser_header_token
):
    response = client.get("/api/v1/generate-template", headers=superuser_header_token)

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"] == XLSX_MEDIA_TYPE
    assert (
        response.headers["Content-Disposition"]
        == 'attachment; filename="template.xlsx"'
    )

    workbook = load_workbook(BytesIO(response.content))
    assert workbook.sheetnames == ["Sheet"]


def test_generate_template_returns_401_unauthorised_when_not_authenticated(
    client: TestClient,
):
    response = client.get("/api/v1/generate-template")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.parametrize(
    "token_fixture",
    ["user_header_token", "admin_user_header_token", "invalid_user_header_token"],
)
def test_generate_template_returns_403_forbidden_when_not_superuser(
    client: TestClient, token_fixture: str, request: pytest.FixtureRequest
):
    token = request.getfixturevalue(token_fixture)

    response = client.get("/api/v1/generate-template", headers=token)

    assert response.status_code == status.HTTP_403_FORBIDDEN
