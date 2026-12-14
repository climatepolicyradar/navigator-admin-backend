from io import BytesIO

from fastapi import status
from fastapi.testclient import TestClient
from openpyxl import load_workbook

from app.api.api_v1.routers.generate_template import XLSX_MEDIA_TYPE


def test_generate_template_returns_valid_xlsx_file(client: TestClient):
    response = client.get("/api/v1/generate-template")

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"] == XLSX_MEDIA_TYPE
    assert (
        response.headers["Content-Disposition"]
        == 'attachment; filename="template.xlsx"'
    )

    workbook = load_workbook(BytesIO(response.content))
    assert workbook.sheetnames == ["Sheet"]
