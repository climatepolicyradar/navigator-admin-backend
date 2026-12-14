from fastapi import APIRouter, Response

import app.service.subdivision as subdivision_service
from app.model.subdivision import SubdivisionReadDTO

subdivisions_router = r = APIRouter()


@r.get("/subdivisions", response_model=list[SubdivisionReadDTO])
async def list_subdivisions(response: Response) -> list[SubdivisionReadDTO]:
    response.headers["Cache-Control"] = "private, max-age=86400"
    return subdivision_service.all()
