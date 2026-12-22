"""Pydantic data models for source definitions, extraction stages, and the shared JSON contract."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

SourceType = Literal["rss", "html", "api"]
DeadlineType = Literal["fixed", "rolling", "multiple", "unknown"]
EditorialStatus = Literal["pending_review", "approved", "rejected"]
RunStatus = Literal[
    "success_new",
    "success_no_changes",
    "partial_failure",
    "source_failure",
]


class SourceDefinition(BaseModel):
    """Metadata and configuration for a registered opportunity source."""

    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    base_url: str = Field(min_length=1)
    source_type: SourceType
    entry_points: list[str] = Field(min_length=1)
    enabled: bool = True
    config: dict[str, Any] = Field(default_factory=dict)


class ListingItem(BaseModel):
    """Lightweight opportunity candidate discovered from a feed or listing page."""

    source_id: str
    source_url: str
    title_raw: str
    organization_raw: str | None = None
    published_at_raw: str | None = None
    description_html_raw: str | None = None
    categories_raw: list[str] = Field(default_factory=list)


class RawOpportunity(BaseModel):
    """Raw extracted fields from a source before normalization."""

    source_id: str
    source_name: str
    source_url: str
    title_raw: str = Field(min_length=1)
    description_raw: str | None = None
    organization_raw: str | None = None
    deadline_raw: str | None = None
    published_at_raw: str | None = None
    location_raw: str | None = None
    country_raw: str | None = None
    language: str | None = None
    external_url: str | None = None
    categories_raw: list[str] = Field(default_factory=list)


class OpportunityRecord(BaseModel):
    """Normalized record persisted to data/opportunities.json and consumed by Astro."""

    id: str
    source_id: str
    source_name: str
    source_url: str
    title_raw: str
    description_raw: str | None = None
    organization_raw: str | None = None
    deadline_raw: str | None = None
    deadline_at: str | None = None
    deadline_type: DeadlineType = "unknown"
    published_at_raw: str | None = None
    country: str | None = None
    location_raw: str | None = None
    language: str | None = None
    external_url: str | None = None
    categories_raw: list[str] = Field(default_factory=list)
    content_hash: str
    editorial_status: EditorialStatus = "pending_review"
    first_seen_at: str
    last_seen_at: str
    updated_at: str


class OpportunityDataset(BaseModel):
    """Top-level JSON container written to data/opportunities.json."""

    schema_version: str = "1.0"
    generated_at: str
    count: int
    opportunities: list[OpportunityRecord] = Field(default_factory=list)


class RunSummary(BaseModel):
    """Execution summary and observability counters for a crawler run."""

    source_id: str
    status: RunStatus
    discovered: int = 0
    filtered_out: int = 0
    processed: int = 0
    created: int = 0
    updated: int = 0
    unchanged: int = 0
    failed: int = 0
    errors: list[str] = Field(default_factory=list)
