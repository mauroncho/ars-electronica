"""Tests for JSON storage, deduplication, idempotency, robots.txt, and failure safety."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from crawler.config import CrawlerConfig
from crawler.fetchers.http import HttpFetcher, RobotsDisallowedError
from crawler.main import run_eflux_source
from crawler.models import RawOpportunity
from crawler.pipeline.processor import process_raw_opportunity
from crawler.storage.json_store import JsonOpportunityStore

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _make_record(
    url: str,
    title: str = "Open Call",
    deadline_raw: str | None = "February 25, 2027",
    now_iso: str = "2026-12-22T18:00:00Z",
):
    raw = RawOpportunity(
        source_id="eflux",
        source_name="e-flux Announcements",
        source_url=url,
        title_raw=title,
        description_raw="Full description text.",
        organization_raw="Test Org",
        deadline_raw=deadline_raw,
        published_at_raw="Tue, 15 Dec 2026 00:00:00 GMT",
        location_raw="Oldenburg, Germany",
        country_raw="Germany",
        language="en",
    )
    return process_raw_opportunity(raw, now_iso=now_iso)


def test_store_deduplicates_updates_on_hash_change_and_preserves_editorial_status(
    tmp_path: Path,
) -> None:
    store = JsonOpportunityStore(tmp_path / "opportunities.json")

    first = _make_record(
        "https://www.e-flux.com/announcements/100/open-call",
        title="Original Title",
        now_iso="2026-12-20T10:00:00Z",
    ).model_copy(update={"editorial_status": "approved"})

    untouched = _make_record(
        "https://www.e-flux.com/announcements/200/older-call",
        title="Older Call Not In Next Run",
        now_iso="2026-12-19T10:00:00Z",
    )
    store.save([first, untouched], now_iso="2026-12-20T10:00:00Z")

    existing = store.load()
    # Second run: same URL with tracking param and updated title + unchanged duplicate in same batch
    updated_incoming = _make_record(
        "https://www.e-flux.com/announcements/100/open-call/?utm_source=test",
        title="Updated Title",
        now_iso="2026-12-22T12:00:00Z",
    )
    new_incoming = _make_record(
        "https://www.e-flux.com/announcements/300/brand-new",
        title="Brand New",
        now_iso="2026-12-22T12:00:00Z",
    )

    merged, stats = store.merge(
        existing,
        [updated_incoming, updated_incoming, new_incoming],
        now_iso="2026-12-22T12:00:00Z",
    )
    store.save(merged, now_iso="2026-12-22T12:00:00Z")

    assert stats.created == 1
    assert stats.updated == 1
    assert stats.unchanged == 0
    assert len(merged) == 3

    reloaded = store.load()
    rec_100 = reloaded["https://www.e-flux.com/announcements/100/open-call"]
    assert rec_100.title_raw == "Updated Title"
    assert rec_100.editorial_status == "approved"  # Preserved!
    assert rec_100.first_seen_at == "2026-12-20T10:00:00Z"  # Preserved!
    assert rec_100.last_seen_at == "2026-12-22T12:00:00Z"
    assert rec_100.updated_at == "2026-12-22T12:00:00Z"

    # Older record that disappeared from listing must NOT be deleted
    assert "https://www.e-flux.com/announcements/200/older-call" in reloaded


def test_http_fetcher_respects_robots_txt() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(
                200,
                text="User-agent: *\nDisallow: /search\n",
                headers={"content-type": "text/plain"},
            )
        return httpx.Response(
            200,
            text="<html><body>OK</body></html>",
            headers={"content-type": "text/html"},
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    fetcher = HttpFetcher(
        user_agent="TestBot/0.1",
        request_delay=0,
        client=client,
    )

    assert "OK" in fetcher.get_text("https://www.e-flux.com/announcements/1/ok")
    with pytest.raises(RobotsDisallowedError):
        fetcher.get_text("https://www.e-flux.com/search?c[]=Education")


def test_end_to_end_idempotency_and_failure_safety(tmp_path: Path) -> None:
    feed_xml = (FIXTURES_DIR / "eflux_feed_sample.xml").read_text(encoding="utf-8")
    html_media = (FIXTURES_DIR / "eflux_detail_media_art.html").read_text(encoding="utf-8")
    html_persp = (FIXTURES_DIR / "eflux_detail_perspektive.html").read_text(encoding="utf-8")
    html_edu = (FIXTURES_DIR / "eflux_detail_call_edu.html").read_text(encoding="utf-8")

    routes = {
        "/robots.txt": (200, "User-agent: *\nDisallow: /search\n", "text/plain"),
        "/feed.xml": (200, feed_xml, "application/rss+xml; charset=utf-8"),
        "/announcements/6785727/foundation-of-lower-saxony-grant-for-media-art": (
            200,
            html_media,
            "text/html; charset=utf-8",
        ),
        "/announcements/6788836/call-for-project-proposals-perspektive-fund-for-visual-arts-2027": (
            200,
            html_persp,
            "text/html; charset=utf-8",
        ),
        "/announcements/6788834/call-for-applications": (
            200,
            html_edu,
            "text/html; charset=utf-8",
        ),
    }

    def ok_handler(request: httpx.Request) -> httpx.Response:
        status, body, ctype = routes.get(
            request.url.path,
            (404, "Not found", "text/plain"),
        )
        return httpx.Response(status, text=body, headers={"content-type": ctype})

    output_path = tmp_path / "opportunities.json"
    config = CrawlerConfig(
        request_delay=0.0,
        max_retries=1,
        eflux_feed_pages=1,
        eflux_max_items=10,
        output_path=output_path,
    )

    # First run creates 3 opportunities
    fetcher1 = HttpFetcher(
        user_agent=config.user_agent,
        request_delay=0.0,
        max_retries=1,
        client=httpx.Client(transport=httpx.MockTransport(ok_handler)),
    )
    summary1 = run_eflux_source(config=config, http_fetcher=fetcher1)
    assert summary1.status == "success_new"
    assert summary1.discovered == 5
    assert summary1.processed == 3
    assert summary1.created == 3
    assert summary1.failed == 0

    first_snapshot = json.loads(output_path.read_text(encoding="utf-8"))
    assert first_snapshot["schema_version"] == "1.0"
    assert first_snapshot["count"] == 3

    # Second run is idempotent: 0 created, 0 updated, 3 unchanged
    fetcher2 = HttpFetcher(
        user_agent=config.user_agent,
        request_delay=0.0,
        max_retries=1,
        client=httpx.Client(transport=httpx.MockTransport(ok_handler)),
    )
    summary2 = run_eflux_source(config=config, http_fetcher=fetcher2)
    assert summary2.status == "success_no_changes"
    assert summary2.created == 0
    assert summary2.updated == 0
    assert summary2.unchanged == 3

    second_snapshot = json.loads(output_path.read_text(encoding="utf-8"))
    assert second_snapshot["count"] == 3

    # Third run: complete source failure must NOT corrupt or overwrite existing dataset
    def failing_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\n", headers={"content-type": "text/plain"})
        return httpx.Response(503, text="Service Unavailable", headers={"content-type": "text/plain"})

    fetcher3 = HttpFetcher(
        user_agent=config.user_agent,
        request_delay=0.0,
        max_retries=1,
        client=httpx.Client(transport=httpx.MockTransport(failing_handler)),
    )
    summary3 = run_eflux_source(config=config, http_fetcher=fetcher3)
    assert summary3.status == "source_failure"
    after_failure = json.loads(output_path.read_text(encoding="utf-8"))
    assert after_failure == second_snapshot

    # Fourth run: single-item failure results in partial_failure without blocking valid items
    def partial_handler(request: httpx.Request) -> httpx.Response:
        if "6788836" in request.url.path:
            return httpx.Response(500, text="Server Error", headers={"content-type": "text/plain"})
        return ok_handler(request)

    fetcher4 = HttpFetcher(
        user_agent=config.user_agent,
        request_delay=0.0,
        max_retries=1,
        client=httpx.Client(transport=httpx.MockTransport(partial_handler)),
    )
    summary4 = run_eflux_source(config=config, http_fetcher=fetcher4)
    assert summary4.status == "partial_failure"
    assert summary4.processed == 2
    assert summary4.failed == 1
    after_partial = json.loads(output_path.read_text(encoding="utf-8"))
    assert after_partial["count"] == 3  # Existing item 6788836 is preserved!
