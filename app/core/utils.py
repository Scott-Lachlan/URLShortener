import re
import secrets
import string
from typing import Optional
from urllib.parse import urlparse

from app.core.config import settings

ALIAS_PATTERN = re.compile(r"^[a-zA-Z0-9_-]+$")


def generate_short_id(length: Optional[int] = None) -> str:
    """Generate a cryptographically safe short ID."""
    length = length or settings.SHORT_ID_LENGTH
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def is_valid_url(url: str) -> bool:
    """Validate that a string is a well-formed HTTP/HTTPS URL."""
    try:
        result = urlparse(url)
        return result.scheme in ("http", "https") and bool(result.netloc)
    except Exception:
        return False


def is_valid_alias(alias: str) -> bool:
    """Validate a custom alias: alphanumeric, dashes, underscores only."""
    if not (settings.ALIAS_MIN_LENGTH <= len(alias) <= settings.ALIAS_MAX_LENGTH):
        return False
    return bool(ALIAS_PATTERN.match(alias))
