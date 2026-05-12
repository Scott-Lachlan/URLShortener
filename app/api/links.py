import math

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.schemas import LinkResponse, PaginatedLinksResponse
from app.core.config import settings
from app.core.security import require_auth
from app.db.crud import delete_link, get_all_links, get_link_by_short_id
from app.db.session import get_db

router = APIRouter(tags=["Links"], prefix="/links")


def _to_response(link) -> LinkResponse:
    return LinkResponse(
        short_id=link.short_id,
        original_url=link.original_url,
        short_url=f"{settings.BASE_URL}/{link.short_id}",
        created_at=link.created_at,
        last_accessed_at=link.last_accessed_at,
        access_count=link.access_count,
        last_access_ip=link.last_access_ip,
    )


@router.get(
    "",
    response_model=PaginatedLinksResponse,
    summary="List all short URLs (admin)",
    dependencies=[Depends(require_auth)],
)
def list_links(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
) -> PaginatedLinksResponse:
    items, total = get_all_links(db, page=page, per_page=per_page)
    return PaginatedLinksResponse(
        items=[_to_response(link) for link in items],
        total=total,
        page=page,
        per_page=per_page,
        pages=max(1, math.ceil(total / per_page)),
    )


@router.get(
    "/{short_id}",
    response_model=LinkResponse,
    summary="Get metadata for a short URL",
)
def get_link_metadata(
    short_id: str,
    db: Session = Depends(get_db),
) -> LinkResponse:
    link = get_link_by_short_id(db, short_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short URL '{short_id}' not found.",
        )
    return _to_response(link)


@router.delete(
    "/{short_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a short URL (admin)",
    dependencies=[Depends(require_auth)],
)
def remove_link(
    short_id: str,
    db: Session = Depends(get_db),
) -> None:
    link = get_link_by_short_id(db, short_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short URL '{short_id}' not found.",
        )
    delete_link(db, link)
