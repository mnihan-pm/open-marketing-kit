from urllib.parse import parse_qs, urlsplit
import pytest
from omk.utm import build_utm_url


def test_encoding_and_preservation():
    result = build_utm_url("https://example.com/a?x=1&x=2&utm_source=old#pricing", "paid social", "cpc", "winter & summer", content="é/動画")
    parts = urlsplit(result)
    query = parse_qs(parts.query)
    assert query["x"] == ["1", "2"]
    assert query["utm_source"] == ["paid social"]
    assert query["utm_campaign"] == ["winter & summer"]
    assert query["utm_content"] == ["é/動画"]
    assert parts.fragment == "pricing"
    assert " " not in result


def test_replace_utms_and_clear_optional():
    result = build_utm_url("https://example.com?UTM_Source=old&utm_term=stale&q=", "google", "cpc", "launch")
    assert "old" not in result and "stale" not in result
    assert parse_qs(urlsplit(result).query, keep_blank_values=True)["q"] == [""]


@pytest.mark.parametrize("url", ["example.com", "javascript:alert(1)", "https://", "https://bad host.com", "https://user:pass@example.com", "https://example.com:99999", "https://-bad.com", "https://example.com\nattack", "https://example.com\\bad"])
def test_invalid_urls(url):
    with pytest.raises(ValueError):
        build_utm_url(url, "a", "b", "c")


def test_required_parameters():
    with pytest.raises(ValueError):
        build_utm_url("https://example.com", " ", "b", "c")
