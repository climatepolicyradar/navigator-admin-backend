from pydantic import BaseModel


class SubdivisionReadDTO(BaseModel):
    """An ISO 3166-2 subdivision and the ISO alpha-3 code of its country."""

    code: str
    name: str
    country_alpha_3: str
