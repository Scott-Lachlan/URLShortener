import math

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.schemas import LinkResponse, ShortenRequest
from app.core.config import settings
from app.core.rate_limit import check_rate_limit
from app.db.crud import create_link, get_link_by_short_id
from app.db.session import get_db

router = APIRouter(tags=["Shorten"])


def _build_link_response(link, base_url: str) -> LinkResponse:
    return LinkResponse(
        short_id=link.short_id,
        original_url=link.original_url,
        short_url=f"{base_url}/{link.short_id}",
        created_at=link.created_at,
        last_accessed_at=link.last_accessed_at,
        access_count=link.access_count,
        last_access_ip=link.last_access_ip,
    )


@router.post(
    "/shorten",
    response_model=LinkResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a short URL",
    dependencies=[Depends(check_rate_limit)],
)
def shorten_url(
    payload: ShortenRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> LinkResponse:
    """Create a new short URL, optionally with a custom alias."""
    if payload.alias:
        existing = get_link_by_short_id(db, payload.alias)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Alias '{payload.alias}' is already in use.",
            )

    link = create_link(db, original_url=payload.url, custom_alias=payload.alias)
    return _build_link_response(link, settings.BASE_URL)
