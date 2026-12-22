"""Orchestrates validation, normalization, date parsing, and content hashing."""

from __future__ import annotations

from datetime import datetime, timezone

from crawler.models import OpportunityRecord, RawOpportunity
from crawler.pipeline.dates import parse_deadline, parse_published_date
from crawler.pipeline.normalize import (
    compute_content_hash,
    generate_opportunity_id,
    normalize_country,
    normalize_optional_url,
    normalize_text,
    normalize_url,
)


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ)."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def process_raw_opportunity(
    raw: RawOpportunity,
    now_iso: str | None = None,
) -> OpportunityRecord:
    """Transform a validated RawOpportunity into a normalized OpportunityRecord."""
    timestamp = now_iso or utc_now_iso()
    normalized_source_url = normalize_url(raw.source_url)
    record_id = generate_opportunity_id(raw.source_id, normalized_source_url)

    title_raw = normalize_text(raw.title_raw)
    if not title_raw:
        raise ValueError(f"Normalized title is empty for {normalized_source_url}")

    description_raw = normalize_text(raw.description_raw, preserve_paragraphs=True)
    organization_raw = normalize_text(raw.organization_raw)
    deadline_raw = normalize_text(raw.deadline_raw)
    published_at_raw = normalize_text(raw.published_at_raw)
    published_ref = parse_published_date(published_at_raw)
    deadline_at, deadline_type = parse_deadline(deadline_raw, reference_date=published_ref)
    location_raw = normalize_text(raw.location_raw)
    country = normalize_country(raw.country_raw)
    language = normalize_text(raw.language)
    if language:
        language = language.lower()
    external_url = normalize_optional_url(raw.external_url)

    categories_raw: list[str] = []
    seen_cats: set[str] = set()
    for cat in raw.categories_raw:
        cleaned_cat = normalize_text(cat)
        if cleaned_cat and cleaned_cat.lower() not in seen_cats:
            seen_cats.add(cleaned_cat.lower())
            categories_raw.append(cleaned_cat)

    content_hash = compute_content_hash(
        {
            "title_raw": title_raw,
            "description_raw": description_raw,
            "organization_raw": organization_raw,
            "deadline_raw": deadline_raw,
            "deadline_at": deadline_at,
            "deadline_type": deadline_type,
            "published_at_raw": published_at_raw,
            "country": country,
            "location_raw": location_raw,
            "language": language,
            "external_url": external_url,
            "categories_raw": categories_raw,
        }
    )

    return OpportunityRecord(
        id=record_id,
        source_id=raw.source_id,
        source_name=raw.source_name,
        source_url=normalized_source_url,
        title_raw=title_raw,
        description_raw=description_raw,
        organization_raw=organization_raw,
        deadline_raw=deadline_raw,
        deadline_at=deadline_at,
        deadline_type=deadline_type,
        published_at_raw=published_at_raw,
        country=country,
        location_raw=location_raw,
        language=language,
        external_url=external_url,
        categories_raw=categories_raw,
        content_hash=content_hash,
        editorial_status="pending_review",
        first_seen_at=timestamp,
        last_seen_at=timestamp,
        updated_at=timestamp,
    )
