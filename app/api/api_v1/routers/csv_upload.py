import logging
import os
from typing import Annotated

from botocore.exceptions import ClientError
from fastapi import APIRouter, Form, HTTPException, UploadFile, status

from app.clients.aws.s3bucket import upload_csv_to_s3
from app.model.general import Json
from app.service.csv_upload import (
    CSVValidationError,
    normalise_data_provider,
    validate_csv,
)
from app.telemetry_exceptions import ExceptionHandlingTelemetryRoute

csv_upload_router = r = APIRouter(route_class=ExceptionHandlingTelemetryRoute)


_LOGGER = logging.getLogger(__name__)
_LOGGER.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())


@r.post("/csv-upload", response_model=Json, status_code=status.HTTP_201_CREATED)
def upload_csv(file: UploadFile, data_provider: Annotated[str, Form()]) -> Json:
    """
    Upload a CSV file to S3.

    :param UploadFile file: The CSV file to upload.
    :param str data_provider: The name of the data provider.
    :return Json: The S3 key the file was written to.
    """

    file_name = file.filename

    if not file_name or not file_name.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Uploaded file must have a filename",
        )

    try:
        normalised_data_provider = normalise_data_provider(data_provider)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )

    try:
        validate_csv(file.file)
    except CSVValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )

    try:
        key = upload_csv_to_s3(file.file, file_name, normalised_data_provider)
        _LOGGER.info(f"✅ CSV uploaded to {key}")
        return {"message": "CSV uploaded successfully", "key": key}
    except ClientError as e:
        _LOGGER.exception(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload file to S3",
        )
