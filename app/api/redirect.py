from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.db.crud import get_link_by_short_id, record_access
from app.db.session import get_db

router = APIRouter(tags=["Redirect"])


@router.get(
    "/{short_id}",
    summary="Redirect to original URL",
    response_class=RedirectResponse,
    status_code=status.HTTP_302_FOUND,
)
def redirect_to_original(
    short_id: str,
    request: Request,
    db: Session = Depends(get_db),
):
    link = get_link_by_short_id(db, short_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short URL '{short_id}' not found.",
        )

    client_ip = request.client.host if request.client else "unknown"
    record_access(db, link, client_ip)
    return RedirectResponse(url=link.original_url, status_code=status.HTTP_302_FOUND)
