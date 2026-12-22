"""RSS/Atom feed fetching utility built on top of HttpFetcher and feedparser."""

from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from dataclasses import dataclass

import feedparser

from crawler.fetchers.http import HttpFetcher, InvalidContentError

logger = logging.getLogger(__name__)

ATOM_NS = "{http://www.w3.org/2005/Atom}"


@dataclass(frozen=True)
class FetchedFeed:
    """Parsed RSS/Atom feed along with pagination metadata."""

    url: str
    parsed: feedparser.FeedParserDict
    next_page_url: str | None = None


def extract_next_feed_link(xml_text: str) -> str | None:
    """Extract an Atom rel='next' link from RSS/Atom XML when pagination is advertised."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return None

    for elem in root.iter(f"{ATOM_NS}link"):
        if elem.attrib.get("rel") == "next":
            href = elem.attrib.get("href", "").strip()
            if href:
                return href
    return None


def parse_feed_xml(xml_text: str, url: str = "") -> FetchedFeed:
    """Parse and validate raw RSS/Atom XML text."""
    parsed = feedparser.parse(xml_text)
    if parsed.bozo and not parsed.entries:
        raise InvalidContentError(
            f"Malformed or empty feed at {url or '<inline>'}: {parsed.bozo_exception}"
        )
    if not parsed.entries:
        logger.info("Feed %s parsed cleanly but returned 0 entries", url or "<inline>")
    next_url = extract_next_feed_link(xml_text)
    return FetchedFeed(url=url, parsed=parsed, next_page_url=next_url)


class RssFetcher:
    """Fetches one or more pages of an RSS/Atom feed."""

    def __init__(self, http_fetcher: HttpFetcher) -> None:
        self._http = http_fetcher

    def fetch_page(self, url: str) -> FetchedFeed:
        xml_text = self._http.get_text(
            url,
            expected_content_types=("xml", "rss", "atom"),
        )
        return parse_feed_xml(xml_text, url=url)

    def fetch_pages(self, entry_url: str, max_pages: int = 1) -> list[FetchedFeed]:
        """Follow Atom rel='next' pagination up to max_pages."""
        feeds: list[FetchedFeed] = []
        visited: set[str] = set()
        current_url: str | None = entry_url

        while current_url and len(feeds) < max_pages and current_url not in visited:
            visited.add(current_url)
            fetched = self.fetch_page(current_url)
            feeds.append(fetched)
            current_url = fetched.next_page_url

        return feeds
