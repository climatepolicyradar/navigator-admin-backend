from app.api.api_v1.routers.analytics import analytics_router
from app.api.api_v1.routers.app_token import app_token_router
from app.api.api_v1.routers.auth import auth_router
from app.api.api_v1.routers.bulk_import import bulk_import_router
from app.api.api_v1.routers.collection import collections_router
from app.api.api_v1.routers.config import config_router
from app.api.api_v1.routers.corpus import corpora_router
from app.api.api_v1.routers.corpus_type import corpus_types_router
from app.api.api_v1.routers.csv_upload import csv_upload_router
from app.api.api_v1.routers.document import document_router
from app.api.api_v1.routers.event import event_router
from app.api.api_v1.routers.family import families_router
from app.api.api_v1.routers.generate_template import generate_template_router
from app.api.api_v1.routers.organisation import organisations_router
from app.api.api_v1.routers.pdf_upload import pdf_upload_router
from app.api.api_v1.routers.subdivision import subdivisions_router
from app.api.api_v1.routers.user import user_router

__all__ = (
    "analytics_router",
    "app_token_router",
    "auth_router",
    "bulk_import_router",
    "collections_router",
    "config_router",
    "corpora_router",
    "corpus_types_router",
    "csv_upload_router",
    "document_router",
    "event_router",
    "families_router",
    "generate_template_router",
    "organisations_router",
    "pdf_upload_router",
    "subdivisions_router",
    "user_router",
)
