"""Centralized configuration for the crawler."""

from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel, Field


def _load_dotenv(env_path: Path) -> None:
    """Load simple KEY=VALUE lines from a local .env file without overriding existing env vars."""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


class CrawlerConfig(BaseModel):
    """Runtime settings for HTTP fetching, source limits, and local JSON persistence."""

    user_agent: str = Field(
        default="ElectronicArtsOpportunitiesCrawler/0.1 (+local-mvp; respectful-bot)"
    )
    request_timeout: float = Field(default=20.0, gt=0)
    request_delay: float = Field(default=1.0, ge=0)
    max_retries: int = Field(default=3, ge=1, le=5)
    eflux_feed_pages: int = Field(default=2, ge=1, le=10)
    eflux_max_items: int = Field(default=25, ge=1, le=100)
    output_path: Path = Field(default=Path("data/opportunities.json"))
    log_level: str = Field(default="INFO")

    @classmethod
    def from_env(cls, env_file: Path | None = None) -> CrawlerConfig:
        """Build configuration from environment variables and an optional .env file."""
        _load_dotenv(env_file or Path(".env"))
        return cls(
            user_agent=os.getenv(
                "CRAWLER_USER_AGENT",
                "ElectronicArtsOpportunitiesCrawler/0.1 (+local-mvp; respectful-bot)",
            ),
            request_timeout=float(os.getenv("CRAWLER_REQUEST_TIMEOUT", "20.0")),
            request_delay=float(os.getenv("CRAWLER_REQUEST_DELAY", "1.0")),
            max_retries=int(os.getenv("CRAWLER_MAX_RETRIES", "3")),
            eflux_feed_pages=int(os.getenv("CRAWLER_EFLUX_FEED_PAGES", "2")),
            eflux_max_items=int(os.getenv("CRAWLER_EFLUX_MAX_ITEMS", "25")),
            output_path=Path(os.getenv("CRAWLER_OUTPUT_PATH", "data/opportunities.json")),
            log_level=os.getenv("CRAWLER_LOG_LEVEL", "INFO").upper(),
        )
