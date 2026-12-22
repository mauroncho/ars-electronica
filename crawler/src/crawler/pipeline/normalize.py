"""URL normalization, deterministic IDs, text cleanup, and SHA-256 content hashing."""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TRACKING_QUERY_KEYS = {
    "fbclid",
    "gclid",
    "igshid",
    "mc_cid",
    "mc_eid",
    "ref",
    "source",
}

COUNTRY_ALIASES = {
    "usa": "United States",
    "u.s.a.": "United States",
    "u.s.": "United States",
    "us": "United States",
    "ny": "United States",
    "uk": "United Kingdom",
    "u.k.": "United Kingdom",
    "england": "United Kingdom",
    "scotland": "United Kingdom",
    "wales": "United Kingdom",
    "the netherlands": "Netherlands",
}


def normalize_url(url: str) -> str:
    """Canonicalize an HTTP(S) URL and strip common tracking parameters and fragments."""
    cleaned = url.strip()
    parts = urlsplit(cleaned)
    scheme = parts.scheme.lower()
    if scheme not in ("http", "https") or not parts.netloc:
        raise ValueError(f"Invalid HTTP(S) URL: {url!r}")

    hostname = (parts.hostname or "").lower()
    port = parts.port
    if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
        port = None
    netloc = f"{hostname}:{port}" if port else hostname

    path = re.sub(r"/{2,}", "/", parts.path)
    if path.endswith("/") and len(path) > 1:
        path = path.rstrip("/")
    if not path:
        path = "/"

    filtered_query = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=False)
        if not k.lower().startswith("utm_") and k.lower() not in TRACKING_QUERY_KEYS
    ]
    filtered_query.sort()
    query = urlencode(filtered_query, doseq=True)

    return urlunsplit((scheme, netloc, path, query, ""))


def normalize_optional_url(url: str | None) -> str | None:
    """Normalize an optional external URL, returning None if missing or malformed."""
    if not url or not url.strip():
        return None
    try:
        return normalize_url(url)
    except ValueError:
        return None


def normalize_text(text: str | None, *, preserve_paragraphs: bool = False) -> str | None:
    """Clean whitespace without altering original language or fabricating content."""
    if text is None:
        return None
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    if preserve_paragraphs:
        paragraphs: list[str] = []
        for block in re.split(r"\n{2,}", normalized):
            lines = [re.sub(r"[ \t]+", " ", line).strip() for line in block.splitlines()]
            cleaned_block = "\n".join(line for line in lines if line)
            if cleaned_block:
                paragraphs.append(cleaned_block)
        result = "\n\n".join(paragraphs)
    else:
        result = re.sub(r"\s+", " ", normalized).strip()
    return result or None


def normalize_country(country_raw: str | None) -> str | None:
    """Clean country names and resolve standard abbreviations like USA/UK."""
    cleaned = normalize_text(country_raw)
    if not cleaned:
        return None
    return COUNTRY_ALIASES.get(cleaned.lower(), cleaned)


def generate_opportunity_id(source_id: str, normalized_source_url: str) -> str:
    """Create a stable, URL-safe deterministic identifier from source_id and normalized URL."""
    digest = hashlib.sha256(normalized_source_url.encode("utf-8")).hexdigest()[:12]
    return f"{source_id}-{digest}"


def compute_content_hash(content_fields: dict[str, Any]) -> str:
    """Compute a deterministic SHA-256 content hash over normalized opportunity fields."""
    canonical = json.dumps(
        content_fields,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
