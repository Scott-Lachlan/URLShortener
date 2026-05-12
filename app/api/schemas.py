from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator


class ShortenRequest(BaseModel):
    url: str
    alias: Optional[str] = None

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        from app.core.utils import is_valid_url

        if not is_valid_url(v):
            raise ValueError("Must be a valid HTTP or HTTPS URL.")
        return v

    @field_validator("alias")
    @classmethod
    def validate_alias(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        from app.core.utils import is_valid_alias

        if not is_valid_alias(v):
            raise ValueError(
                "Alias must be 3–32 characters and contain only letters, digits, hyphens, or underscores."
            )
        return v


class LinkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    short_id: str
    original_url: str
    short_url: str
    created_at: datetime
    last_accessed_at: Optional[datetime]
    access_count: int
    last_access_ip: Optional[str]


class PaginatedLinksResponse(BaseModel):
    items: list[LinkResponse]
    total: int
    page: int
    per_page: int
    pages: int


class ErrorResponse(BaseModel):
    detail: str
