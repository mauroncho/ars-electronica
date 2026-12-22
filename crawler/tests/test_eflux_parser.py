"""Tests for e-flux RSS listing parser and HTML detail parser using local fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

from crawler.fetchers.rss import parse_feed_xml
from crawler.models import ListingItem
from crawler.parsers.eflux import ParsingError, parse_eflux_detail, parse_eflux_feed
from crawler.pipeline.relevance import is_opportunity_candidate

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_parse_eflux_feed_extracts_only_announcements() -> None:
    xml_text = (FIXTURES_DIR / "eflux_feed_sample.xml").read_text(encoding="utf-8")
    fetched = parse_feed_xml(xml_text, url="https://www.e-flux.com/feed.xml")

    assert fetched.next_page_url == "https://www.e-flux.com/feed.xml?page=2"

    items = parse_eflux_feed(fetched.parsed)
    # Sample has 5 /announcements/ entries and 1 /criticism/ entry.
    assert len(items) == 5
    assert all("/announcements/" in item.source_url for item in items)

    media_art = next(i for i in items if "6785727" in i.source_url)
    assert media_art.title_raw == "Foundation of Lower Saxony grant for media art"
    assert media_art.organization_raw == "Haus for Media Art Oldenburg"
    assert media_art.published_at_raw == "Tue, 15 Dec 2026 00:00:00 GMT"
    assert media_art.categories_raw == ["e-flux"]
    assert media_art.description_html_raw is not None


def test_relevance_filters_exhibitions_and_winners_while_keeping_open_calls() -> None:
    xml_text = (FIXTURES_DIR / "eflux_feed_sample.xml").read_text(encoding="utf-8")
    items = parse_eflux_feed(parse_feed_xml(xml_text).parsed)

    candidates = [item for item in items if is_opportunity_candidate(item)]
    candidate_ids = [item.source_url.split("/")[4] for item in candidates]

    # Open grant, open fund call, and open call for applications should be kept
    assert "6785727" in candidate_ids
    assert "6788836" in candidate_ids
    assert "6788834" in candidate_ids
    # Pure exhibition press release and winner announcement should be filtered out
    assert "6788840" not in candidate_ids
    assert "6785523" not in candidate_ids


def test_parse_eflux_detail_media_art_event_jsonld() -> None:
    html = (FIXTURES_DIR / "eflux_detail_media_art.html").read_text(encoding="utf-8")
    url = "https://www.e-flux.com/announcements/6785727/foundation-of-lower-saxony-grant-for-media-art"
    listing = ListingItem(
        source_id="eflux",
        source_url=url,
        title_raw="Foundation of Lower Saxony grant for media art",
        organization_raw="Haus for Media Art Oldenburg",
        published_at_raw="Tue, 15 Dec 2026 00:00:00 GMT",
        categories_raw=["e-flux"],
    )

    raw = parse_eflux_detail(html, url, listing_item=listing)

    assert raw.title_raw == "Foundation of Lower Saxony grant for media art"
    assert raw.organization_raw == "Haus for Media Art Oldenburg"
    assert raw.country_raw == "Germany"
    assert raw.location_raw == "Oldenburg, Germany"
    assert raw.language == "en"
    assert raw.deadline_raw is not None
    assert "February 25, 2027" in raw.deadline_raw
    assert raw.published_at_raw == "Tue, 15 Dec 2026 00:00:00 GMT"
    assert raw.external_url == "https://hausmedienkunst.de/ueber-uns/stipendien/"
    assert raw.description_raw is not None
    assert "Media Art Grants of the Stiftung Niedersachsen" in raw.description_raw


def test_parse_eflux_detail_perspektive_msword_spans() -> None:
    html = (FIXTURES_DIR / "eflux_detail_perspektive.html").read_text(encoding="utf-8")
    url = "https://www.e-flux.com/announcements/6788836/call-for-project-proposals-perspektive-fund-for-visual-arts-2027"
    listing = ListingItem(
        source_id="eflux",
        source_url=url,
        title_raw="Call for project proposals: PERSPEKTIVE Fund for Visual Arts 2027",
        organization_raw="Bureau des arts visuels | Institut francais Deutschland",
        published_at_raw="Mon, 14 Dec 2026 00:00:00 GMT",
        categories_raw=["e-flux"],
    )

    raw = parse_eflux_detail(html, url, listing_item=listing)

    assert raw.title_raw == "Call for project proposals: PERSPEKTIVE Fund for Visual Arts 2027"
    assert raw.deadline_raw == "January 18, 2027, 11:59am"
    assert raw.external_url == "https://bav-ifa.de/fr/programmes/fonds-perspektive/arts-visuels"
    # Verify fragmented MS Word spans ("1", "3", "th") are joined cleanly without spaces
    assert raw.description_raw is not None
    assert "13th edition of the PERSPEKTIVE Fund" in raw.description_raw
    assert "January 18, 2027" in raw.description_raw
    # No physical address was provided in this announcement -> must remain None, not fabricated
    assert raw.country_raw is None
    assert raw.location_raw is None


def test_parse_eflux_detail_education_sidebar_and_address_fallback() -> None:
    html = (FIXTURES_DIR / "eflux_detail_call_edu.html").read_text(encoding="utf-8")
    url = "https://www.e-flux.com/announcements/6788834/call-for-applications"

    raw = parse_eflux_detail(html, url)

    assert raw.title_raw == "Call for applications"
    assert raw.organization_raw == "Detroit Independent Study Program"
    assert raw.country_raw == "USA"
    assert raw.location_raw is not None and "Detroit" in raw.location_raw
    assert raw.deadline_raw == "February 15, 2027, at 11:59pm ET"
    assert raw.external_url == "https://ddd.detroitisp.org/"
    assert "Education" in raw.categories_raw
    assert "Call for applications" in raw.categories_raw
    assert raw.published_at_raw == "2026-12-11T00:00:00.000Z"


def test_parse_eflux_detail_missing_optional_fields() -> None:
    minimal_html = """
    <html lang="en">
      <body>
        <h1>Minimal Open Call</h1>
        <div class="article__body"><p>An announcement without explicit deadline or address.</p></div>
      </body>
    </html>
    """
    raw = parse_eflux_detail(minimal_html, "https://www.e-flux.com/announcements/999999/minimal")

    assert raw.title_raw == "Minimal Open Call"
    assert raw.organization_raw is None
    assert raw.deadline_raw is None
    assert raw.location_raw is None
    assert raw.country_raw is None
    assert raw.external_url is None
    assert raw.language == "en"
    assert raw.description_raw == "An announcement without explicit deadline or address."


def test_parse_eflux_detail_raises_on_empty_or_titleless_html() -> None:
    with pytest.raises(ParsingError):
        parse_eflux_detail("", "https://www.e-flux.com/announcements/1/empty")

    with pytest.raises(ParsingError):
        parse_eflux_detail("<html><body><p>No title</p></body></html>", "https://www.e-flux.com/announcements/1/notitle")
