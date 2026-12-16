import json
import os
from io import BytesIO
from unittest.mock import patch

import pytest
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import status
from fastapi.testclient import TestClient
from openpyxl import load_workbook

from app.api.api_v1.routers.generate_template import XLSX_MEDIA_TYPE


@patch.dict(os.environ, {"WIKIBASE_EXPORT_BUCKET": "test_bucket"})
def test_datasets_returns_a_list_of_available_datasets(
    client: TestClient, superuser_header_token, basic_s3_client
):
    test_datasets = ["dataset1", "dataset2"]

    basic_s3_client.put_object(
        Bucket="test_bucket",
        Key="pipelines/wikibase-export/snapshots/latest/datasets.json",
        Body=json.dumps(test_datasets),
    )

    response = client.get(
        "/api/v1/generate-template/datasets", headers=superuser_header_token
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == test_datasets


@patch.dict(os.environ, {"WIKIBASE_EXPORT_BUCKET": ""})
def test_datasets_returns_500_INTERNAL_SERVER_ERROR_when_environment_variable_not_set(
    client: TestClient, superuser_header_token
):
    response = client.get(
        "/api/v1/generate-template/datasets", headers=superuser_header_token
    )

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert (
        response.json()["detail"]
        == "Missing required config to retrieve Wikibase datasets"
    )


@patch.dict(os.environ, {"WIKIBASE_EXPORT_BUCKET": "test_bucket"})
@patch("app.api.api_v1.routers.generate_template.boto3.client")
@pytest.mark.parametrize(
    "error",
    [ClientError({"Error": {}}, "GetObject"), BotoCoreError()],
)
def test_datasets_returns_500_INTERNAL_SERVER_ERROR_on_client_error(
    mock_boto_client, error, client: TestClient, superuser_header_token
):
    mock_boto_client.return_value.get_object.side_effect = error

    response = client.get(
        "/api/v1/generate-template/datasets", headers=superuser_header_token
    )

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.json()["detail"] == "Failed to fetch datasets from S3"


@patch.dict(os.environ, {"WIKIBASE_EXPORT_BUCKET": "test_bucket"})
def test_datasets_returns_500_INTERNAL_SERVER_ERROR_on_validation_error(
    client: TestClient, superuser_header_token, basic_s3_client
):
    basic_s3_client.put_object(
        Bucket="test_bucket",
        Key="pipelines/wikibase-export/snapshots/latest/datasets.json",
        Body=json.dumps({}),
    )

    response = client.get(
        "/api/v1/generate-template/datasets", headers=superuser_header_token
    )

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.json()["detail"] == "Datasets file has an unexpected format"


def test_generate_template_returns_valid_xlsx_file(
    client: TestClient, superuser_header_token
):
    response = client.get(
        "/api/v1/generate-template/datasets/test", headers=superuser_header_token
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"] == XLSX_MEDIA_TYPE
    assert (
        response.headers["Content-Disposition"]
        == 'attachment; filename="template.xlsx"'
    )

    workbook = load_workbook(BytesIO(response.content))
    assert workbook.sheetnames == ["Sheet"]


@pytest.mark.parametrize(
    "endpoint",
    ["/api/v1/generate-template/datasets/test", "/api/v1/generate-template/datasets"],
)
def test_endpoint_returns_401_unauthorised_when_not_authenticated(
    client: TestClient, endpoint: str
):
    response = client.get(endpoint)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.parametrize(
    ("endpoint", "token_fixture"),
    [
        ("/api/v1/generate-template/datasets/test", "user_header_token"),
        ("/api/v1/generate-template/datasets/test", "admin_user_header_token"),
        ("/api/v1/generate-template/datasets/test", "invalid_user_header_token"),
        ("/api/v1/generate-template/datasets", "user_header_token"),
        ("/api/v1/generate-template/datasets", "admin_user_header_token"),
        ("/api/v1/generate-template/datasets", "invalid_user_header_token"),
    ],
)
def test_generate_template_returns_403_forbidden_when_not_superuser(
    client: TestClient,
    endpoint: str,
    token_fixture: str,
    request: pytest.FixtureRequest,
):
    token = request.getfixturevalue(token_fixture)

    response = client.get(endpoint, headers=token)

    assert response.status_code == status.HTTP_403_FORBIDDEN
