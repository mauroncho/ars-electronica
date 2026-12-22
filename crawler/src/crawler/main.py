"""CLI entrypoint and orchestration for the Electronic Arts Opportunities Crawler."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from crawler.config import CrawlerConfig
from crawler.fetchers.http import FetchError, HttpFetcher
from crawler.fetchers.rss import RssFetcher
from crawler.models import ListingItem, OpportunityRecord, RunSummary
from crawler.parsers.eflux import ParsingError, parse_eflux_detail, parse_eflux_feed
from crawler.pipeline.processor import process_raw_opportunity, utc_now_iso
from crawler.pipeline.relevance import is_opportunity_candidate
from crawler.sources.registry import SourceRegistry
from crawler.storage.json_store import JsonOpportunityStore, StorageError

logger = logging.getLogger("crawler")


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    )


def run_eflux_source(
    config: CrawlerConfig,
    http_fetcher: HttpFetcher | None = None,
    store: JsonOpportunityStore | None = None,
    dry_run: bool = False,
) -> RunSummary:
    """Execute the full discovery -> detail -> normalize -> persist flow for e-flux."""
    registry = SourceRegistry()
    source = registry.get("eflux")
    output_store = store or JsonOpportunityStore(config.output_path)
    now_iso = utc_now_iso()

    owns_fetcher = http_fetcher is None
    fetcher = http_fetcher or HttpFetcher(
        user_agent=config.user_agent,
        timeout=config.request_timeout,
        request_delay=config.request_delay,
        max_retries=config.max_retries,
    )
    rss_fetcher = RssFetcher(fetcher)

    errors: list[str] = []
    discovered_items: list[ListingItem] = []

    try:
        # Stage 1: Discovery via paginated RSS feed
        entry_url = source.entry_points[0]
        max_pages = config.eflux_feed_pages
        announcement_prefix = str(source.config.get("announcement_path_prefix", "/announcements/"))

        try:
            feeds = rss_fetcher.fetch_pages(entry_url, max_pages=max_pages)
        except FetchError as exc:
            msg = f"HTTP/RSS error fetching e-flux feed {entry_url}: {exc}"
            logger.error(msg)
            return RunSummary(
                source_id=source.id,
                status="source_failure",
                errors=[msg],
            )

        for feed in feeds:
            discovered_items.extend(
                parse_eflux_feed(
                    feed.parsed,
                    source_id=source.id,
                    announcement_path_prefix=announcement_prefix,
                )
            )

        # Deduplicate listing URLs while preserving order
        unique_listings: list[ListingItem] = []
        seen_urls: set[str] = set()
        for item in discovered_items:
            if item.source_url not in seen_urls:
                seen_urls.add(item.source_url)
                unique_listings.append(item)

        candidates = [item for item in unique_listings if is_opportunity_candidate(item)]
        filtered_out = len(unique_listings) - len(candidates)
        if config.eflux_max_items and len(candidates) > config.eflux_max_items:
            candidates = candidates[: config.eflux_max_items]

        logger.info(
            "Discovered %d e-flux announcements (%d candidate opportunities, %d filtered out)",
            len(unique_listings),
            len(candidates),
            filtered_out,
        )

        # Stage 2 & 3: Fetch detail pages, parse, and normalize each candidate independently
        processed_records: list[OpportunityRecord] = []
        failed = 0

        for item in candidates:
            try:
                html = fetcher.get_text(item.source_url, expected_content_types=("html",))
            except FetchError as exc:
                failed += 1
                msg = f"HTTP error for {item.source_url}: {exc}"
                logger.warning(msg)
                errors.append(msg)
                continue

            try:
                raw = parse_eflux_detail(html, item.source_url, listing_item=item)
                record = process_raw_opportunity(raw, now_iso=now_iso)
                processed_records.append(record)
            except (ParsingError, ValueError) as exc:
                failed += 1
                msg = f"Parsing/validation error for {item.source_url}: {exc}"
                logger.warning(msg)
                errors.append(msg)
                continue

        # Never overwrite valid persisted data if every candidate failed
        if candidates and not processed_records:
            return RunSummary(
                source_id=source.id,
                status="source_failure",
                discovered=len(unique_listings),
                filtered_out=filtered_out,
                processed=0,
                failed=failed,
                errors=errors,
            )

        # Stage 4: Merge & atomic JSON persistence
        try:
            existing = output_store.load()
            merged_records, merge_stats = output_store.merge(
                existing, processed_records, now_iso=now_iso
            )
            if not dry_run and (processed_records or not output_store.path.exists()):
                output_store.save(merged_records, now_iso=now_iso)
        except StorageError as exc:
            msg = f"Storage error: {exc}"
            logger.error(msg)
            errors.append(msg)
            return RunSummary(
                source_id=source.id,
                status="source_failure",
                discovered=len(unique_listings),
                filtered_out=filtered_out,
                processed=len(processed_records),
                failed=failed,
                errors=errors,
            )

        if failed > 0:
            status = "partial_failure"
        elif merge_stats.created > 0 or merge_stats.updated > 0:
            status = "success_new"
        else:
            status = "success_no_changes"

        return RunSummary(
            source_id=source.id,
            status=status,
            discovered=len(unique_listings),
            filtered_out=filtered_out,
            processed=len(processed_records),
            created=merge_stats.created,
            updated=merge_stats.updated,
            unchanged=merge_stats.unchanged,
            failed=failed,
            errors=errors,
        )
    finally:
        if owns_fetcher:
            fetcher.close()


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ea-crawler",
        description="Electronic Arts Opportunities Crawler (local MVP)",
    )
    parser.add_argument(
        "--source",
        default="eflux",
        help="Source ID to crawl (default: eflux)",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Maximum RSS feed pages to fetch for e-flux",
    )
    parser.add_argument(
        "--max-items",
        type=int,
        default=None,
        help="Maximum candidate items to process per run",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Path to output JSON dataset (default: data/opportunities.json)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run extraction and normalization without writing to disk",
    )
    parser.add_argument(
        "--log-level",
        default=None,
        help="Logging level (DEBUG, INFO, WARNING, ERROR)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    config = CrawlerConfig.from_env()
    if args.max_pages is not None:
        config.eflux_feed_pages = args.max_pages
    if args.max_items is not None:
        config.eflux_max_items = args.max_items
    if args.output is not None:
        config.output_path = args.output
    if args.log_level is not None:
        config.log_level = args.log_level.upper()

    configure_logging(config.log_level)

    if args.source != "eflux":
        logger.error("Unsupported source '%s'. Currently supported: eflux", args.source)
        return 2

    summary = run_eflux_source(config=config, dry_run=args.dry_run)
    logger.info(
        "Run finished | source=%s status=%s discovered=%d filtered_out=%d "
        "processed=%d created=%d updated=%d unchanged=%d failed=%d",
        summary.source_id,
        summary.status,
        summary.discovered,
        summary.filtered_out,
        summary.processed,
        summary.created,
        summary.updated,
        summary.unchanged,
        summary.failed,
    )
    if summary.status == "source_failure":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
