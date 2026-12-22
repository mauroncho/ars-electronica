"""Tests for URL normalization, date parsing, and record processing pipeline."""

from __future__ import annotations

import pytest

from crawler.models import RawOpportunity
from crawler.pipeline.dates import parse_deadline
from crawler.pipeline.normalize import normalize_country, normalize_url
from crawler.pipeline.processor import process_raw_opportunity


@pytest.mark.parametrize(
    ("raw_url", "expected"),
    [
        (
            "HTTPS://WWW.E-FLUX.COM/announcements/6785727/grant/?utm_source=newsletter&utm_medium=email#apply",
            "https://www.e-flux.com/announcements/6785727/grant",
        ),
        (
            "https://www.e-flux.com:443/announcements/123/test/?fbclid=abc&page=2&gclid=xyz",
            "https://www.e-flux.com/announcements/123/test?page=2",
        ),
        (
            "https://example.org/",
            "https://example.org/",
        ),
    ],
)
def test_normalize_url(raw_url: str, expected: str) -> None:
    assert normalize_url(raw_url) == expected


def test_normalize_url_rejects_invalid_scheme() -> None:
    with pytest.raises(ValueError):
        normalize_url("mailto:test@example.org")


@pytest.mark.parametrize(
    ("raw_deadline", "expected_iso", "expected_type"),
    [
        ("February 25, 2027, 11:59pm (CET)", "2027-02-25", "fixed"),
        ("18 January 2027", "2027-01-18", "fixed"),
        ("2027-03-15", "2027-03-15", "fixed"),
        ("25.02.2027", "2027-02-25", "fixed"),
        ("December 19, 2026–February 27, 2027, 11:59pm", "2027-02-27", "fixed"),
        ("Round 1: March 1, 2027; Round 2: September 15, 2027", "2027-03-01", "multiple"),
        ("Rolling applications accepted year-round", None, "rolling"),
        ("Ongoing / open until filled", None, "rolling"),
        ("Spring 2027", None, "unknown"),
        ("February 31, 2027", None, "unknown"),
        (None, None, "unknown"),
        ("", None, "unknown"),
    ],
)
def test_parse_deadline(
    raw_deadline: str | None,
    expected_iso: str | None,
    expected_type: str,
) -> None:
    deadline_at, deadline_type = parse_deadline(raw_deadline)
    assert deadline_at == expected_iso
    assert deadline_type == expected_type


def test_parse_deadline_yearless_with_reference_date() -> None:
    import datetime as dt

    # Published Dec 18, 2026 -> "January 31" resolves to 2027-01-31
    assert parse_deadline("January 31", reference_date=dt.date(2026, 12, 18)) == (
        "2027-01-31",
        "fixed",
    )
    # Without reference date, yearless dates remain unknown rather than guessed
    assert parse_deadline("January 31") == (None, "unknown")


def test_normalize_country_aliases() -> None:
    assert normalize_country("USA") == "United States"
    assert normalize_country("NY") == "United States"
    assert normalize_country("U.K.") == "United Kingdom"
    assert normalize_country("England") == "United Kingdom"
    assert normalize_country("The Netherlands") == "Netherlands"
    assert normalize_country("Germany") == "Germany"
    assert normalize_country(None) is None


def test_process_raw_opportunity_preserves_raw_and_handles_missing_fields() -> None:
    raw = RawOpportunity(
        source_id="eflux",
        source_name="e-flux Announcements",
        source_url="https://www.e-flux.com/announcements/6785727/grant/?utm_source=rss",
        title_raw="  Foundation of Lower Saxony grant for media art  ",
        description_raw="Line one.\r\n\r\nLine two.",
        organization_raw=None,
        deadline_raw=None,
        published_at_raw="Tue, 15 Dec 2026 00:00:00 GMT",
        location_raw=None,
        country_raw=None,
        language="EN",
        external_url=None,
        categories_raw=["e-flux", "E-FLUX", "Media Art"],
    )

    record = process_raw_opportunity(raw, now_iso="2026-12-22T18:00:00Z")

    assert record.source_url == "https://www.e-flux.com/announcements/6785727/grant"
    assert record.id.startswith("eflux-")
    assert record.title_raw == "Foundation of Lower Saxony grant for media art"
    assert record.description_raw == "Line one.\n\nLine two."
    assert record.deadline_raw is None
    assert record.deadline_at is None
    assert record.deadline_type == "unknown"
    assert record.published_at_raw == "Tue, 15 Dec 2026 00:00:00 GMT"
    assert record.country is None
    assert record.location_raw is None
    assert record.language == "en"
    assert record.categories_raw == ["e-flux", "Media Art"]
    assert record.editorial_status == "pending_review"
    assert record.first_seen_at == "2026-12-22T18:00:00Z"
    assert len(record.content_hash) == 64
