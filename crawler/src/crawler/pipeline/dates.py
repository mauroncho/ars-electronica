"""Deadline text interpretation into ISO 8601 dates and typed deadline categories."""

from __future__ import annotations

import datetime as dt
import email.utils
import re

from crawler.models import DeadlineType

MONTH_MAP = {
    "january": 1,
    "jan": 1,
    "february": 2,
    "feb": 2,
    "march": 3,
    "mar": 3,
    "april": 4,
    "apr": 4,
    "may": 5,
    "june": 6,
    "jun": 6,
    "july": 7,
    "jul": 7,
    "august": 8,
    "aug": 8,
    "september": 9,
    "sept": 9,
    "sep": 9,
    "october": 10,
    "oct": 10,
    "november": 11,
    "nov": 11,
    "december": 12,
    "dec": 12,
}

ROLLING_RE = re.compile(
    r"\b(rolling|ongoing|continuous|open\s+until\s+filled|year[-\s]?round|no\s+deadline)\b",
    re.IGNORECASE,
)

MONTH_NAMES = "|".join(sorted(MONTH_MAP.keys(), key=len, reverse=True))

# Matches:
# - ISO: 2027-02-25
# - Month Day, Year: February 25, 2027 / Feb 25 2027 / Feb. 25, 2027
# - Day Month Year: 25 February 2027 / 25th Feb 2027
# - European numeric: 25.02.2027
DATE_TOKEN_RE = re.compile(
    rf"(?P<iso>\b(?P<iso_y>20\d{{2}})-(?P<iso_m>\d{{2}})-(?P<iso_d>\d{{2}})\b)"
    rf"|(?P<mdy>\b(?P<mdy_m>{MONTH_NAMES})\.?\s+(?P<mdy_d>\d{{1,2}})(?:st|nd|rd|th)?(?:,\s*|\s+)(?P<mdy_y>20\d{{2}})\b)"
    rf"|(?P<dmy>\b(?P<dmy_d>\d{{1,2}})(?:st|nd|rd|th)?\s+(?P<dmy_m>{MONTH_NAMES})\.?(?:,\s*|\s+)(?P<dmy_y>20\d{{2}})\b)"
    rf"|(?P<eu>\b(?P<eu_d>\d{{1,2}})\.(?P<eu_m>\d{{1,2}})\.(?P<eu_y>20\d{{2}})\b)",
    re.IGNORECASE,
)

RANGE_CONNECTOR_RE = re.compile(r"^\s*(?:[-–—]|to|through|until)\s*$", re.IGNORECASE)

YEARLESS_DATE_RE = re.compile(
    rf"(?P<md>\b(?P<md_m>{MONTH_NAMES})\.?\s+(?P<md_d>\d{{1,2}})(?:st|nd|rd|th)?\b(?!\s*,?\s*20\d{{2}}))"
    rf"|(?P<dm>\b(?P<dm_d>\d{{1,2}})(?:st|nd|rd|th)?\s+(?P<dm_m>{MONTH_NAMES})\.?\b(?!\s*,?\s*20\d{{2}}))",
    re.IGNORECASE,
)


def parse_published_date(published_at_raw: str | None) -> dt.date | None:
    """Best-effort parse of RFC 2822 / ISO publication date for yearless deadline disambiguation."""
    if not published_at_raw or not published_at_raw.strip():
        return None
    text = published_at_raw.strip()
    iso_match = re.match(r"^(20\d{2})-(\d{2})-(\d{2})", text)
    if iso_match:
        return _safe_date(int(iso_match.group(1)), int(iso_match.group(2)), int(iso_match.group(3)))
    try:
        parsed_dt = email.utils.parsedate_to_datetime(text)
        return parsed_dt.date()
    except (TypeError, ValueError):
        return None


def _safe_date(year: int, month: int, day: int) -> dt.date | None:
    try:
        return dt.date(year, month, day)
    except ValueError:
        return None


def _extract_dates_with_spans(text: str) -> list[tuple[dt.date, int, int]]:
    matches: list[tuple[dt.date, int, int]] = []
    for match in DATE_TOKEN_RE.finditer(text):
        parsed: dt.date | None = None
        if match.group("iso"):
            parsed = _safe_date(
                int(match.group("iso_y")),
                int(match.group("iso_m")),
                int(match.group("iso_d")),
            )
        elif match.group("mdy"):
            month = MONTH_MAP[match.group("mdy_m").lower()]
            parsed = _safe_date(
                int(match.group("mdy_y")),
                month,
                int(match.group("mdy_d")),
            )
        elif match.group("dmy"):
            month = MONTH_MAP[match.group("dmy_m").lower()]
            parsed = _safe_date(
                int(match.group("dmy_y")),
                month,
                int(match.group("dmy_d")),
            )
        elif match.group("eu"):
            parsed = _safe_date(
                int(match.group("eu_y")),
                int(match.group("eu_m")),
                int(match.group("eu_d")),
            )
        if parsed is not None:
            matches.append((parsed, match.start(), match.end()))
    return matches


def parse_deadline(
    deadline_raw: str | None,
    reference_date: dt.date | None = None,
) -> tuple[str | None, DeadlineType]:
    """Interpret raw deadline text into (ISO YYYY-MM-DD | None, deadline_type)."""
    if not deadline_raw or not deadline_raw.strip():
        return None, "unknown"

    text = " ".join(deadline_raw.split())
    if ROLLING_RE.search(text):
        return None, "rolling"

    extracted = _extract_dates_with_spans(text)
    if not extracted:
        if reference_date is not None:
            yearless_match = YEARLESS_DATE_RE.search(text)
            if yearless_match:
                if yearless_match.group("md"):
                    month = MONTH_MAP[yearless_match.group("md_m").lower()]
                    day = int(yearless_match.group("md_d"))
                else:
                    month = MONTH_MAP[yearless_match.group("dm_m").lower()]
                    day = int(yearless_match.group("dm_d"))
                inferred_year = reference_date.year
                candidate = _safe_date(inferred_year, month, day)
                if candidate is not None:
                    if candidate < reference_date:
                        candidate = _safe_date(inferred_year + 1, month, day)
                    if candidate is not None:
                        return candidate.isoformat(), "fixed"
        return None, "unknown"

    unique_dates: list[dt.date] = []
    for date_val, _, _ in extracted:
        if date_val not in unique_dates:
            unique_dates.append(date_val)

    if len(unique_dates) == 1:
        return unique_dates[0].isoformat(), "fixed"

    # If exactly two dates are joined by a range separator (e.g. "Dec 19, 2026–Feb 27, 2027"),
    # the closing date is a fixed application deadline.
    if len(extracted) == 2:
        between = text[extracted[0][2] : extracted[1][1]]
        if RANGE_CONNECTOR_RE.match(between):
            closing = max(extracted[0][0], extracted[1][0])
            return closing.isoformat(), "fixed"

    # Otherwise, multiple distinct deadlines are present (e.g. multiple rounds/cycles).
    earliest = min(unique_dates)
    return earliest.isoformat(), "multiple"
