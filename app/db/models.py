from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Integer, String, func

from app.db.session import Base


class Link(Base):
    __tablename__ = "links"

    id: int = Column(Integer, primary_key=True, index=True)
    short_id: str = Column(String(32), unique=True, index=True, nullable=False)
    original_url: str = Column(String(2048), nullable=False)
    created_at: datetime = Column(DateTime, server_default=func.now(), nullable=False)
    last_accessed_at: Optional[datetime] = Column(DateTime, nullable=True)
    access_count: int = Column(Integer, default=0, nullable=False)
    last_access_ip: Optional[str] = Column(String(45), nullable=True)
