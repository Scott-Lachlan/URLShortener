from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.core.utils import generate_short_id
from app.db.models import Link


def get_link_by_short_id(db: Session, short_id: str) -> Optional[Link]:
    return db.query(Link).filter(Link.short_id == short_id).first()


def get_all_links(db: Session, page: int, per_page: int) -> tuple:
    query = db.query(Link).order_by(Link.created_at.desc())
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return items, total


def create_link(db: Session, original_url: str, custom_alias: Optional[str] = None) -> Link:
    if custom_alias:
        short_id = custom_alias
    else:
        # Retry until we get a unique ID (collision-resistant)
        for _ in range(5):
            short_id = generate_short_id()
            if not get_link_by_short_id(db, short_id):
                break
        else:
            # Extremely unlikely; use longer ID as fallback
            short_id = generate_short_id(length=10)

    link = Link(short_id=short_id, original_url=original_url)
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


def record_access(db: Session, link: Link, ip: str) -> Link:
    link.access_count = (link.access_count or 0) + 1
    link.last_accessed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    link.last_access_ip = ip
    db.commit()
    db.refresh(link)
    return link


def delete_link(db: Session, link: Link) -> None:
    db.delete(link)
    db.commit()
