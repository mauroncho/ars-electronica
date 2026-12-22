# AGENTS.md — Electronic Arts Opportunities Crawler

## 1. Project Goal

Build a Python-based crawler that collects open calls, artist residencies, grants, awards, festivals, and other opportunities related to electronic, digital, multimedia, audiovisual, and sound arts.

The crawler is part of a larger product consisting of two independent components:

- **Crawler:** Python-based extraction and data processing.
- **Frontend:** Astro-based interface for discovering and browsing opportunities.

During the initial MVP, both components communicate through a shared local JSON dataset.

The immediate objective is to deliver a working end-to-end vertical slice: extract real opportunities from e-flux, normalize the data, export it to JSON, and display it in the existing Astro frontend.

Supabase will be introduced in a subsequent development stage.

## 2. Current Development Scope

The initial MVP must operate entirely locally.

### Included

- HTTP-based extraction.
- HTML and RSS/Atom parsing.
- Source-specific parsers.
- Data validation and normalization.
- Basic duplicate detection.
- JSON persistence.
- Local integration with Astro.
- Automated tests and local fixtures.

### Explicitly excluded for now

- Supabase and PostgreSQL.
- External databases.
- Authentication.
- Custom API servers.
- LLM-based translation and classification.
- Advanced crawling frameworks.
- Scheduled production execution.
- Additional infrastructure not required by the first vertical slice.

Do not implement future functionality prematurely.

## 3. Technical Stack

- **Language:** Python 3.11+
- **HTTP requests:** httpx
- **HTML parsing:** BeautifulSoup4
- **RSS/Atom parsing:** feedparser
- **Data validation:** Pydantic
- **Testing:** pytest
- **Frontend:** Existing Astro application
- **Data exchange:** Local JSON

Use Playwright only if a source requires JavaScript rendering and cannot be accessed through HTTP requests or an alternative structured endpoint.

Do not introduce Scrapy, Crawlee, Airflow, Celery, or other frameworks during the initial MVP.

Keep the architecture modular enough to allow future migration to Scrapy if actual crawling complexity justifies it.

## 4. Architecture

Keep responsibilities separated without introducing unnecessary abstractions.

### 4.1. Source Registry (`sources/`)

Maintain a registry of supported sources.

Each source definition should specify:

- Unique source identifier.
- Name.
- Base URL.
- Source type (RSS, HTML, API).
- Entry points.
- Enabled/disabled status.
- Source-specific configuration when necessary.

Avoid hardcoding source-specific rules throughout the application.

### 4.2. Fetchers (`fetchers/`)

Responsible exclusively for retrieving source content.

Implement reusable HTTP and RSS fetching utilities.

Requirements:

- Use httpx for HTTP requests.
- Configure request timeouts.
- Use an identifiable User-Agent.
- Implement bounded retries for temporary failures.
- Respect robots.txt and source-specific crawling restrictions.
- Apply conservative request rates and delays.
- Handle HTTP errors explicitly.
- Validate responses before passing content to parsers.

Prefer RSS, Atom, or public APIs whenever available. Use HTML scraping when structured alternatives are unavailable or insufficient.

Fetchers must not perform classification, translation, or persistence operations.

### 4.3. Parsers (`parsers/`)

Each source must have its own parser.

Separate discovery from detail extraction:

- **Listing parser:** extracts opportunity links and basic metadata from listing pages or feeds.
- **Detail parser:** extracts complete information from individual opportunity pages.

Extract raw information without making assumptions or inventing missing values.

Initial raw fields:

- `title_raw`
- `source_url`
- `organization_raw`
- `description_raw`
- `deadline_raw`
- `published_at_raw`
- `location_raw`
- `language`

Additional fields may be introduced when justified by actual source requirements.

Preserve original text and source attribution.

### 4.4. Pipeline (`pipeline/`)

Process extracted items through clearly separated stages.

Recommended processing order:

1. Validate extracted data.
2. Normalize URLs and common fields.
3. Normalize dates when possible.
4. Detect existing opportunities.
5. Detect content changes.
6. Evaluate basic relevance.
7. Prepare records for JSON persistence.

Do not discard opportunities exclusively through keyword filtering.

For the initial MVP, prioritize extraction quality and data integrity over advanced semantic classification.

### 4.5. Data Persistence (`storage/`)

During the initial MVP, JSON is the only persistence mechanism.

The crawler must:

- Write normalized records to `data/opportunities.json`.
- Validate records before writing.
- Avoid duplicate opportunities.
- Preserve existing records when appropriate.
- Update existing records when their content changes.
- Write files safely using temporary files and atomic replacement.
- Use deterministic serialization where practical.

Keep persistence isolated from parsing and normalization so that JSON can later be replaced by Supabase without rewriting source-specific extraction logic.

Do not implement database abstractions or repositories prematurely.

## 5. Initial Sources (MVP)

Start with the following three sources, implementing and validating one at a time.

### Priority 1: e-flux Announcements

URL: https://www.e-flux.com/announcements/

- Investigate RSS availability before implementing HTML extraction.
- Determine whether the feed contains all relevant announcements or only a subset.
- Identify available fields in listings and individual announcements.

### Priority 2: TransArtists

URL: https://www.transartists.org/

- Distinguish individual open calls from permanent residency listings.
- Investigate available structured information.

### Priority 3: On the Move

URL: https://on-the-move.org/

- Investigate categories, deadlines, and available structured information.
- Preserve source-provided metadata when available.

Do not implement all three parsers before validating the first source against real data.

## 6. Data Integrity and Normalization

### 6.1. Original Data

Always preserve original source content.

Never overwrite original text with translations or normalized values.

Missing information must be stored as null rather than inferred or fabricated.

### 6.2. Data Identification and Deduplication

Use multiple mechanisms:

- Normalized source URL as the primary identification mechanism.
- SHA-256 content hash to detect content changes.

Remove tracking parameters and normalize URLs where appropriate.

A changed content hash must trigger an update to the existing opportunity, not the creation of a duplicate.

Do not rely exclusively on content hashes for identification.

### 6.3. Dates

Preserve original deadline text in `deadline_raw`.

Normalize dates into ISO 8601-compatible formats when possible.

Support the following deadline types:

- `fixed`
- `rolling`
- `multiple`
- `unknown`

Do not discard opportunities because their deadlines cannot be interpreted.

Never confuse publication dates, discovery dates, and deadlines.

### 6.4. Editorial Status

Keep editorial status separate from temporal status.

Editorial statuses:

- `pending_review`
- `approved`
- `rejected`

New opportunities must default to `pending_review`.

Temporal status should be derived from deadline information when reliable.

An approved opportunity can subsequently become expired without losing its editorial approval.

Never automatically delete an opportunity because it disappears from a source listing.

## 7. Shared JSON Data Contract

The JSON dataset is the temporary interface between the crawler and Astro.

Define and document a stable schema before implementing the complete integration.

Initial opportunity fields:

- `id`
- `source_id`
- `source_name`
- `source_url`
- `title_raw`
- `description_raw`
- `organization_raw`
- `deadline_raw`
- `deadline_at`
- `deadline_type`
- `published_at_raw`
- `country`
- `location_raw`
- `language`
- `content_hash`
- `editorial_status`
- `first_seen_at`
- `last_seen_at`
- `updated_at`

All fields must have consistent types.

Use null for unavailable optional values.

The JSON structure must be predictable and compatible with Astro's data consumption.

Document the schema so both components can evolve without introducing incompatible changes.

Do not create separate schemas for each source.

## 8. Frontend Integration

The crawler and Astro frontend must remain independent components.

The crawler must not modify Astro application code unless explicitly requested.

The Astro frontend must consume the shared JSON dataset and display its opportunities using the existing frontend design.

Before implementing integration:

1. Inspect the existing Astro project structure.
2. Identify the current opportunity card and listing components.
3. Understand the data fields expected by the frontend.
4. Compare those requirements with the crawler's data contract.
5. Propose the smallest necessary adjustments.

Avoid duplicating opportunity data or maintaining separate manually edited datasets.

Use a predictable local file path and ensure Astro can access the generated JSON during development.

Do not expose crawler implementation details to the frontend.

If a frontend field is not available from the source, handle it gracefully rather than inventing content.

## 9. Classification and Translation

The project focuses on opportunities related to:

- Electronic arts.
- Digital arts.
- Multimedia arts.
- Sound art.
- Experimental music.
- Audiovisual arts.
- Interactive installations.
- Creative coding.
- Generative art.
- New media art.
- Bioart and related interdisciplinary practices.

For the initial MVP:

- Preserve source-provided categories.
- Implement only simple and transparent relevance rules when needed.
- Avoid overly restrictive keyword filtering.
- Keep classification separate from extraction.

LLM-based classification and translation are explicitly deferred.

Always preserve the original language and content.

## 10. Error Handling and Observability

Differentiate between:

- Successful executions with no new opportunities.
- Successful executions with extracted opportunities.
- Partial extraction failures.
- Complete source failures.

Requirements:

- A single failed item must not interrupt unrelated items.
- Use bounded retries for temporary network failures.
- Configure request timeouts.
- Log parsing errors separately from HTTP errors.
- Validate response content, not only HTTP status codes.
- Report the number of discovered, processed, created, updated, and failed records.

A failed extraction must not overwrite a previously valid JSON dataset with incomplete data.

## 11. Testing and Fixtures

Use local fixtures to develop and test parsers.

Save representative HTML, XML, or JSON samples in `tests/fixtures/`.

Requirements:

- Test listing extraction independently.
- Test detail extraction independently.
- Test date normalization.
- Test URL normalization.
- Test duplicate detection.
- Test missing fields.
- Test JSON serialization.
- Test that repeated executions do not create duplicates.
- Test that failed runs do not corrupt existing datasets.

Avoid hitting live servers during regular test execution.

Live integration tests should be explicit and separate from the regular test suite.

## 12. Ethics and Crawling Practices

Respect the technical and legal conditions of each source.

- Check robots.txt.
- Review terms of use.
- Prefer public feeds and APIs.
- Use an honest User-Agent identifying the project.
- Avoid excessive requests.
- Apply conservative delays between requests to the same domain.
- Do not bypass authentication, paywalls, or anti-bot protections.
- Do not attempt to circumvent access restrictions.

If a source blocks automated access, investigate legitimate alternatives.

## 13. Development Conventions

- Keep code, variables, functions, and filenames in English.
- Use type hints where they improve clarity.
- Use Pydantic for data validation.
- Prefer simple, readable functions.
- Keep source-specific parsing logic isolated.
- Avoid unnecessary dependencies and abstraction layers.
- Keep configuration centralized.
- Never commit secrets or local environment files.
- Maintain `.env.example` if environment variables are required.

Do not introduce functionality before the project actually needs it.

## 14. Initial Project Structure

Use a lightweight structure that can evolve with the project:

```text
crawler/
├── AGENTS.md
├── pyproject.toml
├── .env.example
│
├── src/
│   └── crawler/
│       ├── main.py
│       ├── config.py
│       ├── sources/
│       │   ├── registry.py
│       │   └── definitions/
│       ├── fetchers/
│       │   ├── http.py
│       │   └── rss.py
│       ├── parsers/
│       ├── pipeline/
│       └── storage/
│
├── data/
│   └── opportunities.json
│
├── tests/
│   └── fixtures/
│
└── README.md
```

Do not create empty modules or implement future functionality prematurely.

Introduce files and abstractions only when the corresponding functionality is needed.

## 15. Development Workflow

Work incrementally.

For each new source:

1. Investigate the website and its available access methods.
2. Identify RSS, Atom, API, and HTML alternatives.
3. Inspect real pages and their structure.
4. Save representative fixtures.
5. Implement listing extraction.
6. Validate extracted URLs and metadata.
7. Implement detail extraction.
8. Validate resulting data.
9. Integrate with the common pipeline.
10. Export validated JSON.
11. Verify that Astro can consume and display the data.

Do not proceed to another source until the current source has a working and tested extraction process.

## 16. First Development Task

Start with e-flux.

Before implementing the crawler:

- Investigate its RSS feed and HTML structure.
- Determine whether the feed contains all relevant announcements or only a subset.
- Identify the fields available in listings and individual announcements.
- Identify potential extraction difficulties.
- Recommend the simplest reliable implementation.

Present the findings before writing substantial code.

After validating the extraction strategy, implement the first working crawler and integrate its JSON output with the existing Astro frontend.

Do not modify the frontend design unnecessarily.

## 17. Definition of Done: First End-to-End Slice

The first milestone is complete when:

- Real opportunities have been extracted from e-flux.
- Approximately 10–20 valid opportunities are available, if the source provides sufficient suitable content.
- Records are normalized and validated.
- A local JSON dataset is generated.
- Re-running the crawler does not create duplicates.
- Failed executions do not corrupt previously valid data.
- Astro successfully reads the generated JSON.
- Opportunities are visible in the local frontend.
- Original source URLs are accessible.
- No credentials or secrets are exposed.

Report what was implemented, how to run it locally, which tests were executed, and any known limitations.