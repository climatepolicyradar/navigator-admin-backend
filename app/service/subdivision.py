import json
from functools import lru_cache
from pathlib import Path

from app.model.subdivision import SubdivisionReadDTO

# A snapshot of the list geographies-api served, so the family form offers the
# same codes and names it did before. Recomputing from pycountry would not:
# newer releases rename some subdivisions.
_SUBDIVISIONS_PATH = Path(__file__).parent.parent / "data" / "subdivisions.json"


@lru_cache(maxsize=1)
def all() -> list[SubdivisionReadDTO]:
    """
    Gets every ISO 3166-2 subdivision.

    :return list[SubdivisionReadDTO]: The subdivisions
    """
    with open(_SUBDIVISIONS_PATH, encoding="utf-8") as f:
        return [SubdivisionReadDTO(**subdivision) for subdivision in json.load(f)]
