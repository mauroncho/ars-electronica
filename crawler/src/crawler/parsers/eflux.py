"""Listing (RSS) and detail (HTML) parsers for e-flux Announcements."""

from __future__ import annotations

import json
import logging
import re
from typing import Any
from urllib.parse import urljoin, urlparse

import feedparser
from bs4 import BeautifulSoup, Tag

from crawler.models import ListingItem, RawOpportunity

logger = logging.getLogger(__name__)

EFLUX_BASE_URL = "https://www.e-flux.com"
EFLUX_SOURCE_ID = "eflux"
EFLUX_SOURCE_NAME = "e-flux Announcements"

SOCIAL_DOMAINS = (
    "instagram.com",
    "facebook.com",
    "twitter.com",
    "x.com",
    "tiktok.com",
    "linkedin.com",
    "youtube.com",
    "vimeo.com",
    "e-flux.com",
)

# Priority order: explicit deadline lines beat broader application period ranges.
EXPLICIT_DEADLINE_RE = re.compile(
    r"(?:application|proposal|submission|entry|registration)\s+deadline(?:\s*[:\-–]\s*|\s+is\s+)([^\n]{3,160})",
    re.IGNORECASE,
)
GENERIC_DEADLINE_RE = re.compile(
    r"(?:^|\b)(?:deadline(?:\s+for\s+(?:applications|submissions|proposals))?)(?:\s*[:\-–]\s*|\s+is\s+)([^\n]{3,160})",
    re.IGNORECASE,
)
CLOSES_RE = re.compile(
    r"(?:applications?\s+(?:close|are\s+due)|submissions?\s+(?:close|are\s+due)|open\s+until|apply\s+by)\s*(?:on|at|:)?\s*([^\n.;]{4,120})",
    re.IGNORECASE,
)
PERIOD_RE = re.compile(
    r"(?:application|submission)\s+period\s*[:\-–]\s*([^\n]{3,160})",
    re.IGNORECASE,
)


class ParsingError(Exception):
    """Raised when source content cannot be parsed into expected fields."""


def _dedupe_preserve_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for raw in values:
        cleaned = " ".join(raw.split()).strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


def _clean_html_block_to_text(html_or_tag: str | Tag | None) -> str | None:
    """Convert rich HTML into clean multi-paragraph text without splitting inline Word spans."""
    if html_or_tag is None:
        return None
    soup = (
        html_or_tag
        if isinstance(html_or_tag, Tag)
        else BeautifulSoup(html_or_tag, "html.parser")
    )

    paragraphs: list[str] = []
    block_tags = soup.find_all(["p", "li", "h2", "h3", "h4", "blockquote"])
    if block_tags:
        for block in block_tags:
            # Skip nested blocks that are already captured via parent <p>/<li>
            if block.find_parent(["p", "li", "blockquote"]) is not None:
                continue
            # Convert <br> inside a block to newlines without breaking adjacent inline spans
            clone = BeautifulSoup(str(block), "html.parser")
            for br in clone.find_all("br"):
                br.replace_with("\n")
            raw_text = clone.get_text(separator="")
            lines = [
                re.sub(r"[ \t\u00a0]+", " ", line).strip()
                for line in raw_text.splitlines()
            ]
            cleaned = "\n".join(line for line in lines if line)
            if cleaned:
                paragraphs.append(cleaned)
    else:
        clone = BeautifulSoup(str(soup), "html.parser")
        for br in clone.find_all("br"):
            br.replace_with("\n")
        raw_text = clone.get_text(separator="")
        lines = [
            re.sub(r"[ \t\u00a0]+", " ", line).strip()
            for line in raw_text.splitlines()
        ]
        cleaned = "\n".join(line for line in lines if line)
        if cleaned:
            paragraphs.append(cleaned)

    if not paragraphs:
        return None
    return "\n\n".join(paragraphs)


def parse_eflux_feed(
    parsed_feed: feedparser.FeedParserDict,
    source_id: str = EFLUX_SOURCE_ID,
    announcement_path_prefix: str = "/announcements/",
) -> list[ListingItem]:
    """Extract announcement candidates from a parsed e-flux RSS feed."""
    items: list[ListingItem] = []

    for entry in parsed_feed.entries:
        link = (entry.get("link") or "").strip()
        if not link:
            continue
        parsed_url = urlparse(link)
        if not parsed_url.path.startswith(announcement_path_prefix):
            continue

        title = " ".join((entry.get("title") or "").split()).strip()
        if not title:
            continue

        author = " ".join((entry.get("author") or "").split()).strip() or None
        published = (entry.get("published") or "").strip() or None
        description_html = entry.get("summary") or entry.get("description") or None
        categories = _dedupe_preserve_order(
            [
                str(tag.get("term", ""))
                for tag in entry.get("tags", [])
                if isinstance(tag, dict) and tag.get("term")
            ]
        )

        items.append(
            ListingItem(
                source_id=source_id,
                source_url=link,
                title_raw=title,
                organization_raw=author,
                published_at_raw=published,
                description_html_raw=description_html,
                categories_raw=categories,
            )
        )

    return items


def _extract_json_ld_objects(soup: BeautifulSoup) -> list[dict[str, Any]]:
    objects: list[dict[str, Any]] = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        raw = script.string or script.get_text()
        if not raw or not raw.strip():
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            logger.debug("Skipping invalid JSON-LD block")
            continue

        nodes = data if isinstance(data, list) else [data]
        for node in nodes:
            if not isinstance(node, dict):
                continue
            graph = node.get("@graph")
            if isinstance(graph, list):
                objects.extend(item for item in graph if isinstance(item, dict))
            else:
                objects.append(node)
    return objects


def _extract_deadline_from_text(text: str | None) -> str | None:
    """Find the most specific raw deadline snippet in announcement metadata or body text."""
    if not text:
        return None

    for pattern in (EXPLICIT_DEADLINE_RE, GENERIC_DEADLINE_RE):
        match = pattern.search(text)
        if match:
            candidate = _trim_deadline_snippet(match.group(1))
            if candidate:
                return candidate

    match = CLOSES_RE.search(text)
    if match:
        candidate = _trim_deadline_snippet(match.group(1))
        if candidate:
            return candidate

    match = PERIOD_RE.search(text)
    if match:
        candidate = _trim_deadline_snippet(match.group(1))
        if candidate:
            return candidate

    return None


def _trim_deadline_snippet(snippet: str) -> str | None:
    cleaned = " ".join(snippet.replace("\u00a0", " ").split()).strip(" .;/")
    # Cut trailing secondary clauses like "/ Application guidelines: here" or ". Apply here"
    if " / " in cleaned:
        cleaned = cleaned.split(" / ", 1)[0].strip()
    cleaned = re.split(r"\.\s+(?=[A-Z])", cleaned, maxsplit=1)[0].strip(" .;/")
    if len(cleaned) < 3:
        return None
    return cleaned


def _extract_top_address_and_org(
    article_top: Tag | None,
) -> tuple[str | None, str | None, str | None, str | None]:
    """Extract (org, location_raw, country_raw, external_url) from .article__top second column."""
    if article_top is None:
        return None, None, None, None

    columns = article_top.find_all("div", class_="article__top-column", recursive=False)
    if len(columns) < 2:
        return None, None, None, None

    meta_col = columns[1]
    external_url: str | None = None
    links_box = meta_col.find("div", class_="article__top-item__links")
    if links_box is not None:
        for anchor in links_box.find_all("a", href=True):
            href = str(anchor["href"]).strip()
            if not href or href.startswith("mailto:") or href.startswith("#"):
                continue
            full_href = urljoin(EFLUX_BASE_URL, href)
            host = urlparse(full_href).netloc.lower()
            if any(social in host for social in SOCIAL_DOMAINS):
                continue
            external_url = full_href
            break

    # Address block sits inside the first inline div of the second column
    org_name: str | None = None
    location_raw: str | None = None
    country_raw: str | None = None

    addr_container = meta_col.find("div", attrs={"style": re.compile(r"display\s*:\s*inline", re.I)})
    if addr_container is not None:
        bold = addr_container.find("b")
        if bold is not None:
            org_name = " ".join(bold.get_text(" ", strip=True).split()) or None

        clone = BeautifulSoup(str(addr_container), "html.parser")
        for b_tag in clone.find_all("b"):
            b_tag.decompose()
        for br in clone.find_all("br"):
            br.replace_with("\n")
        addr_lines = [
            " ".join(line.split()).strip()
            for line in clone.get_text(separator="").splitlines()
            if line.strip()
        ]
        if addr_lines:
            location_raw = ", ".join(addr_lines)
            # On e-flux, the final address line is normally the country (e.g. "Germany", "USA")
            if len(addr_lines) >= 2 and not any(ch.isdigit() for ch in addr_lines[-1]):
                country_raw = addr_lines[-1]

    return org_name, location_raw, country_raw, external_url


def parse_eflux_detail(
    html: str,
    source_url: str,
    listing_item: ListingItem | None = None,
) -> RawOpportunity:
    """Parse an individual e-flux announcement HTML page into a RawOpportunity."""
    if not html or not html.strip():
        raise ParsingError(f"Empty HTML document for {source_url}")

    soup = BeautifulSoup(html, "html.parser")
    json_ld_nodes = _extract_json_ld_objects(soup)

    event_ld = next((n for n in json_ld_nodes if n.get("@type") == "Event"), None)
    article_ld = next((n for n in json_ld_nodes if n.get("@type") == "NewsArticle"), None)

    # Language
    html_tag = soup.find("html")
    language: str | None = None
    if isinstance(html_tag, Tag) and html_tag.get("lang"):
        language = str(html_tag["lang"]).strip().lower() or None

    # Title
    h1 = soup.find("h1")
    h1_text = " ".join(h1.get_text(" ", strip=True).split()) if h1 else None
    ld_title = (
        (event_ld.get("name") if event_ld else None)
        or (article_ld.get("headline") if article_ld else None)
    )
    title_raw = (
        h1_text
        or (" ".join(str(ld_title).split()) if ld_title else None)
        or (listing_item.title_raw if listing_item else None)
    )
    if not title_raw:
        raise ParsingError(f"Could not extract title from {source_url}")

    # Article top block & body
    article_top = soup.find("div", class_="article__top")
    article_body = soup.find("div", class_="article__body")

    top_org, top_location, top_country, top_external_url = _extract_top_address_and_org(article_top)

    # Organization
    ld_org: str | None = None
    ld_org_url: str | None = None
    if event_ld and isinstance(event_ld.get("organizer"), dict):
        ld_org = event_ld["organizer"].get("name")
        ld_org_url = event_ld["organizer"].get("url")

    organization_raw = (
        (listing_item.organization_raw if listing_item and listing_item.organization_raw else None)
        or top_org
        or (" ".join(str(ld_org).split()) if ld_org else None)
    )

    # Location & country: prefer structured JSON-LD PostalAddress when available
    location_raw: str | None = None
    country_raw: str | None = None
    if event_ld and isinstance(event_ld.get("location"), dict):
        address = event_ld["location"].get("address")
        if isinstance(address, dict):
            locality = str(address.get("addressLocality") or "").strip()
            region = str(address.get("addressRegion") or "").strip()
            country = str(address.get("addressCountry") or "").strip()
            parts = [p for p in (locality, region, country) if p]
            if parts:
                location_raw = ", ".join(parts)
            if country:
                country_raw = country

    if not location_raw:
        location_raw = top_location
    if not country_raw:
        country_raw = top_country

    # External URL (organization / application link)
    external_url = top_external_url or (str(ld_org_url).strip() if ld_org_url else None)

    # Description body
    description_raw = _clean_html_block_to_text(article_body)
    if not description_raw and listing_item and listing_item.description_html_raw:
        description_raw = _clean_html_block_to_text(listing_item.description_html_raw)

    # Deadline: check explicit deadline lines in body first (more precise than Application period
    # ranges in .article__top), while preferring explicit "Proposal/Application deadline:" in .article__top.
    top_col_text: str | None = None
    if article_top is not None:
        first_col = article_top.find("div", class_="article__top-column")
        if first_col is not None:
            top_col_text = _clean_html_block_to_text(first_col)

    top_explicit = None
    if top_col_text:
        for pat in (EXPLICIT_DEADLINE_RE, GENERIC_DEADLINE_RE):
            m = pat.search(top_col_text)
            if m:
                top_explicit = _trim_deadline_snippet(m.group(1))
                break

    body_deadline = _extract_deadline_from_text(description_raw)
    top_fallback = _extract_deadline_from_text(top_col_text)
    deadline_raw = top_explicit or body_deadline or top_fallback

    # Publication date (never confuse with deadline or discovery date)
    published_at_raw = (
        (listing_item.published_at_raw if listing_item and listing_item.published_at_raw else None)
        or (str(article_ld.get("datePublished")).strip() if article_ld and article_ld.get("datePublished") else None)
    )
    if not published_at_raw:
        header_trigger = soup.find("div", class_="header-fade-trigger")
        if header_trigger is not None:
            first_text = header_trigger.find(string=True, recursive=True)
            if first_text and first_text.strip():
                published_at_raw = " ".join(first_text.split())

    # Categories from RSS + JSON-LD keywords + sidebar links
    categories: list[str] = []
    if listing_item:
        categories.extend(listing_item.categories_raw)
    if article_ld and isinstance(article_ld.get("keywords"), list):
        categories.extend(str(k) for k in article_ld["keywords"] if k)
    sidebar = soup.find("div", class_="sidebar__top-scroll")
    if sidebar is not None:
        for anchor in sidebar.find_all("a"):
            cat_text = anchor.get_text(" ", strip=True)
            if cat_text:
                categories.append(cat_text)

    categories_raw = _dedupe_preserve_order(categories)

    return RawOpportunity(
        source_id=listing_item.source_id if listing_item else EFLUX_SOURCE_ID,
        source_name=EFLUX_SOURCE_NAME,
        source_url=source_url,
        title_raw=title_raw,
        description_raw=description_raw,
        organization_raw=organization_raw,
        deadline_raw=deadline_raw,
        published_at_raw=published_at_raw,
        location_raw=location_raw,
        country_raw=country_raw,
        language=language,
        external_url=external_url,
        categories_raw=categories_raw,
    )
