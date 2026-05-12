import pytest

from app.core.utils import generate_short_id, is_valid_alias, is_valid_url


class TestGenerateShortId:
    def test_default_length(self):
        sid = generate_short_id()
        assert len(sid) == 6

    def test_custom_length(self):
        sid = generate_short_id(length=10)
        assert len(sid) == 10

    def test_uniqueness(self):
        ids = {generate_short_id() for _ in range(200)}
        assert len(ids) == 200

    def test_alphanumeric_only(self):
        for _ in range(50):
            sid = generate_short_id()
            assert sid.isalnum()


class TestIsValidUrl:
    @pytest.mark.parametrize(
        "url",
        [
            "https://example.com",
            "http://example.com/path?q=1",
            "https://sub.domain.org:8080/path",
        ],
    )
    def test_valid_urls(self, url):
        assert is_valid_url(url) is True

    @pytest.mark.parametrize(
        "url",
        [
            "not-a-url",
            "ftp://example.com",
            "//missing-scheme.com",
            "",
            "http://",
        ],
    )
    def test_invalid_urls(self, url):
        assert is_valid_url(url) is False


class TestIsValidAlias:
    @pytest.mark.parametrize(
        "alias",
        ["abc", "my-link", "link_123", "a" * 32],
    )
    def test_valid_aliases(self, alias):
        assert is_valid_alias(alias) is True

    @pytest.mark.parametrize(
        "alias",
        ["ab", "a" * 33, "has space", "has@char", ""],
    )
    def test_invalid_aliases(self, alias):
        assert is_valid_alias(alias) is False
