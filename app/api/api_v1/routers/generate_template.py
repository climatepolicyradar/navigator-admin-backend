import logging
import os
from io import BytesIO

from fastapi import APIRouter, status
from fastapi.responses import Response
from openpyxl import Workbook

generate_template_router = r = APIRouter()


_LOGGER = logging.getLogger(__name__)
_LOGGER.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())


XLSX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@r.get("/generate-template", status_code=status.HTTP_200_OK)
def generate_template():
    """
    Generate an xlsx template based on provided dataset name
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
