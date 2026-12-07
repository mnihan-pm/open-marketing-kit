"""Build tracking URLs without making network requests."""
import ipaddress
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

PARAMETERS = {
    "source": "Where traffic comes from, such as google, linkedin or newsletter.",
    "medium": "Marketing channel, such as cpc, paid_social or email.",
    "campaign": "A consistent campaign name, such as winter_launch.",
    "term": "Optional paid keyword or audience identifier.",
    "content": "Optional creative or placement variant, such as video_a.",
}

def validate_url(url: str) -> str:
    url = url.strip()
    if not url or re.search(r"[\s\x00-\x1f\x7f]", url) or "\\" in url:
        raise ValueError("Enter a URL without spaces or control characters; encode spaces as %20.")
    try:
        parsed = urlsplit(url)
        host = parsed.hostname
        port = parsed.port
        if parsed.scheme not in ("http", "https") or not host:
            raise ValueError("Use a full http:// or https:// website URL.")
        if parsed.username is not None or parsed.password is not None:
            raise ValueError("URLs containing login credentials are not supported.")
        try:
            ipaddress.ip_address(host)
        except ValueError:
            labels = host.encode("idna").decode("ascii").split(".")
            if len(labels) < 2 or any(not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", x) for x in labels):
                raise ValueError("Enter a valid website hostname, such as example.com.")
        if port is not None and port == 0:
            raise ValueError("Enter a valid port.")
    except (ValueError, UnicodeError) as exc:
        raise ValueError(str(exc)) from exc
    return url


def build_utm_url(url: str, source: str, medium: str, campaign: str,
                  term: str = "", content: str = "") -> str:
    url = validate_url(url)
    values = dict(source=source, medium=medium, campaign=campaign, term=term, content=content)
    if any(not values[k].strip() for k in ("source", "medium", "campaign")):
        raise ValueError("Source, medium and campaign are required.")
    parts = urlsplit(url)
    managed = {"utm_" + k for k in PARAMETERS}
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if k.lower() not in managed]
    query.extend(("utm_" + k, v.strip()) for k, v in values.items() if v.strip())
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))
