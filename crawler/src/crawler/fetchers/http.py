"""Reusable HTTP fetcher with robots.txt compliance, rate limiting, and bounded retries."""

from __future__ import annotations

import logging
import time
from collections.abc import Sequence
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx

logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class FetchError(Exception):
    """Base exception for HTTP fetching failures."""


class RobotsDisallowedError(FetchError):
    """Raised when robots.txt disallows crawling the requested URL."""


class HttpStatusError(FetchError):
    """Raised when an HTTP request returns an error status code."""

    def __init__(self, url: str, status_code: int) -> None:
        self.url = url
        self.status_code = status_code
        super().__init__(f"HTTP {status_code} while fetching {url}")


class InvalidContentError(FetchError):
    """Raised when response content is empty or has an unexpected content type."""


class HttpFetcher:
    """Polite synchronous HTTP client backed by httpx."""

    def __init__(
        self,
        user_agent: str,
        timeout: float = 20.0,
        request_delay: float = 1.0,
        max_retries: int = 3,
        respect_robots: bool = True,
        client: httpx.Client | None = None,
    ) -> None:
        self.user_agent = user_agent
        self.timeout = timeout
        self.request_delay = request_delay
        self.max_retries = max_retries
        self.respect_robots = respect_robots
        self._owns_client = client is None
        self._client = client or httpx.Client(
            headers={
                "User-Agent": user_agent,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
            },
            timeout=timeout,
            follow_redirects=True,
        )
        self._last_request_by_domain: dict[str, float] = {}
        self._robots_cache: dict[str, RobotFileParser | None] = {}

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> HttpFetcher:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _apply_rate_limit(self, domain: str) -> None:
        if self.request_delay <= 0:
            return
        last_ts = self._last_request_by_domain.get(domain)
        if last_ts is not None:
            elapsed = time.monotonic() - last_ts
            remaining = self.request_delay - elapsed
            if remaining > 0:
                time.sleep(remaining)
        self._last_request_by_domain[domain] = time.monotonic()

    def _get_robots_parser(self, url: str) -> RobotFileParser | None:
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin in self._robots_cache:
            return self._robots_cache[origin]

        robots_url = urljoin(origin, "/robots.txt")
        rp = RobotFileParser()
        rp.set_url(robots_url)
        try:
            self._apply_rate_limit(parsed.netloc)
            response = self._client.get(robots_url)
            if response.status_code == 200:
                rp.parse(response.text.splitlines())
                self._robots_cache[origin] = rp
                logger.debug("Loaded robots.txt for %s", origin)
                return rp
            if response.status_code in (404, 410):
                self._robots_cache[origin] = None
                return None
            logger.warning(
                "Unexpected HTTP %s when fetching %s; proceeding cautiously",
                response.status_code,
                robots_url,
            )
            self._robots_cache[origin] = None
            return None
        except httpx.HTTPError as exc:
            logger.warning("Could not fetch %s: %s", robots_url, exc)
            self._robots_cache[origin] = None
            return None

    def check_robots(self, url: str) -> None:
        """Raise RobotsDisallowedError if robots.txt forbids fetching url."""
        if not self.respect_robots:
            return
        rp = self._get_robots_parser(url)
        if rp is not None and not rp.can_fetch(self.user_agent, url):
            raise RobotsDisallowedError(f"Blocked by robots.txt: {url}")

    def get_text(
        self,
        url: str,
        expected_content_types: Sequence[str] = ("html", "xml", "rss", "atom", "text"),
    ) -> str:
        """Fetch a URL as validated text with robots check, rate limiting, and bounded retries."""
        self.check_robots(url)
        domain = urlparse(url).netloc
        last_error: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            self._apply_rate_limit(domain)
            try:
                response = self._client.get(url)
            except (httpx.TimeoutException, httpx.ConnectError, httpx.RemoteProtocolError) as exc:
                last_error = exc
                logger.warning(
                    "Transient HTTP error on %s (attempt %d/%d): %s",
                    url,
                    attempt,
                    self.max_retries,
                    exc,
                )
                if attempt < self.max_retries:
                    time.sleep(min(2.0 ** (attempt - 1), 5.0))
                continue
            except httpx.HTTPError as exc:
                raise FetchError(f"HTTP client error while fetching {url}: {exc}") from exc

            if response.status_code in RETRYABLE_STATUS_CODES:
                last_error = HttpStatusError(url, response.status_code)
                logger.warning(
                    "Retryable HTTP %d on %s (attempt %d/%d)",
                    response.status_code,
                    url,
                    attempt,
                    self.max_retries,
                )
                if attempt < self.max_retries:
                    time.sleep(min(2.0 ** (attempt - 1), 5.0))
                continue

            if response.status_code >= 400:
                raise HttpStatusError(url, response.status_code)

            content_type = response.headers.get("content-type", "").lower()
            if expected_content_types and not any(
                token in content_type for token in expected_content_types
            ):
                raise InvalidContentError(
                    f"Unexpected Content-Type '{content_type}' for {url}"
                )

            text = response.text
            if not text or not text.strip():
                raise InvalidContentError(f"Empty response body received from {url}")

            return text

        if isinstance(last_error, FetchError):
            raise last_error
        raise FetchError(f"Failed to fetch {url} after {self.max_retries} attempts: {last_error}")
