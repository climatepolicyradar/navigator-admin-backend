import logging
import os
from io import BytesIO

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import Response
from openpyxl import Workbook
from pydantic import TypeAdapter, ValidationError

from app.telemetry_exceptions import ExceptionHandlingTelemetryRoute

generate_template_router = r = APIRouter(route_class=ExceptionHandlingTelemetryRoute)


_LOGGER = logging.getLogger(__name__)
_LOGGER.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())


XLSX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@r.get("/generate-template/datasets", response_model=list[str])
def get_datasets() -> list[str]:
    """
    Returns a list of datasets available from Wikibase.

    :return list[str]: A list of names of existing datasets.
    """
    s3_client = boto3.client("s3")
    bucket_name = os.environ.get("WIKIBASE_EXPORT_BUCKET")

    if not bucket_name:
        _LOGGER.error("WIKIBASE_EXPORT_BUCKET environment variable not set")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Missing required config to retrieve Wikibase datasets",
        )

    s3_prefix = "pipelines/wikibase-export/snapshots/latest/datasets.json"
    _DATASETS_ADAPTER = TypeAdapter(list[str])

    try:
        datasets_response = s3_client.get_object(Bucket=bucket_name, Key=s3_prefix)
        datasets = _DATASETS_ADAPTER.validate_json(datasets_response["Body"].read())
    except (ClientError, BotoCoreError) as e:
        _LOGGER.exception("Failed to fetch Wikibase datasets from S3")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch datasets from S3",
        ) from e
    except ValidationError as e:
        _LOGGER.exception("Wikibase datasets file has an unexpected format")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Datasets file has an unexpected format",
        ) from e

    return datasets


@r.get(
    "/generate-template/datasets/{dataset}",
    response_class=Response,
    responses={200: {"content": {XLSX_MEDIA_TYPE: {}}}},
)
def generate_template(dataset: str) -> Response:
    """
    Generate an xlsx template based on provided dataset name.

    :param str dataset: Name of the dataset to generate the template for.
    :return Response: A .xlsx template file for bulk import of data.
    """
    workbook = Workbook()
    buffer = BytesIO()
    workbook.save(buffer)

    return Response(
        content=buffer.getvalue(),
        media_type=XLSX_MEDIA_TYPE,
        # this header tells the browser to download the file rather than preview it
        headers={"Content-Disposition": 'attachment; filename="template.xlsx"'},
    )
