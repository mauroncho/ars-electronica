# Electronic Arts Opportunities Crawler

Local Python crawler that collects open calls, artist residencies, grants, awards, fellowships, and related opportunities for electronic, digital, multimedia, audiovisual, and sound arts, exporting a normalized JSON dataset (`data/opportunities.json`) consumed by the Astro frontend.

## Supported Sources

- **`eflux`** (`e-flux Announcements`): discovers announcements from the paginated official RSS feed (`https://www.e-flux.com/feed.xml`), filters actionable opportunity candidates conservatively, and enriches each item from its SSR detail page (JSON-LD + `.article__top` + `.sidebar` + `.article__body`) while respecting `robots.txt` and per-domain rate limits.

## Requirements

- Python 3.11+

## Local Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Optional: copy `.env.example` to `.env` to customize delays, timeouts, or page limits.

## Running the Crawler

```powershell
# Run e-flux crawler and write data/opportunities.json
.\.venv\Scripts\python.exe -m crawler.main --source eflux

# Dry run (no disk writes) with custom limits
.\.venv\Scripts\python.exe -m crawler.main --source eflux --max-pages 2 --max-items 20 --dry-run
```

## Running Tests

```powershell
.\.venv\Scripts\pytest.exe -v
```

Regular tests run 100% offline against local fixtures stored in `tests/fixtures/`.

## Shared JSON Data Contract (`data/opportunities.json`)

Top-level object:

```json
{
  "schema_version": "1.0",
  "generated_at": "2026-12-22T19:00:00Z",
  "count": 20,
  "opportunities": [ ... ]
}
```

Each item in `opportunities` follows `OpportunityRecord`:

| Field | Type | Description |
| --- | --- | --- |
| `id` | `string` | Deterministic ID (`<source_id>-<sha256(source_url)[:12]>`) |
| `source_id` | `string` | Registered source identifier (e.g. `"eflux"`) |
| `source_name` | `string` | Human-readable source name |
| `source_url` | `string` | Canonical normalized URL (primary deduplication key) |
| `title_raw` | `string` | Original title preserved in source language |
| `description_raw` | `string \| null` | Clean multi-paragraph original description |
| `organization_raw` | `string \| null` | Original institution / organizer name |
| `deadline_raw` | `string \| null` | Original deadline string extracted from source |
| `deadline_at` | `string \| null` | Normalized ISO 8601 date (`YYYY-MM-DD`) when interpretable |
| `deadline_type` | `"fixed" \| "rolling" \| "multiple" \| "unknown"` | Interpreted deadline category |
| `published_at_raw` | `string \| null` | Original publication date string from source |
| `country` | `string \| null` | Normalized country name when provided by source |
| `location_raw` | `string \| null` | Original location / address string |
| `language` | `string \| null` | BCP-47/ISO language code (e.g. `"en"`) |
| `external_url` | `string \| null` | External institution or application URL when present |
| `categories_raw` | `string[]` | Source-provided categories/tags |
| `content_hash` | `string` | SHA-256 hex digest of normalized content fields |
| `editorial_status` | `"pending_review" \| "approved" \| "rejected"` | Editorial curation status (preserved across updates) |
| `first_seen_at` | `string` | ISO 8601 UTC discovery timestamp |
| `last_seen_at` | `string` | ISO 8601 UTC last-seen timestamp |
| `updated_at` | `string` | ISO 8601 UTC timestamp of last content hash change |
