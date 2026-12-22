"""Simple, transparent candidate filtering for e-flux announcements.

In the MVP, we do not perform aggressive semantic/keyword filtering by art discipline;
instead, we separate actionable open opportunities (open calls, residencies, grants,
fellowships, prizes, commissions, study programs) from exhibition press releases,
winner announcements, and faculty/executive job postings.
"""

from __future__ import annotations

import re

from bs4 import BeautifulSoup

from crawler.models import ListingItem

# Titles that clearly announce past winners, appointments, or closed milestones rather than open calls.
NON_OPPORTUNITY_TITLE_RE = re.compile(
    r"\b("
    r"winners?\s+of|"
    r"awarded\b|"
    r"receives?\s+the|"
    r"selected\s+for|"
    r"named\s+(?:winner|recipient|fellow|curator|director)|"
    r"joins\s+.+\s+as|"
    r"appoints?\b|"
    r"grantees\b|"
    r"announces?\s+winners?|"
    r"conclusion\s+of"
    r")\b",
    re.IGNORECASE,
)

# Academic/executive recruitment notices (not artist open calls/grants/residencies).
JOB_POSTING_TITLE_RE = re.compile(
    r"\b("
    r"recruiting\b|"
    r"professorship\b|"
    r"tenure[-\s]track|"
    r"assistant\s+or\s+associate\s+professor|"
    r"visiting\s+professors?|"
    r"head\s+of\s+programmes?|"
    r"executive\s+director|"
    r"job\s+opening|"
    r"vacancy"
    r")\b",
    re.IGNORECASE,
)

# Clear positive opportunity signals in title.
OPPORTUNITY_TITLE_RE = re.compile(
    r"\b("
    r"open\s+call|"
    r"call\s+for|"
    r"residen(?:cy|cies|t)|"
    r"grant(?:s)?|"
    r"fellowship(?:s)?|"
    r"prize(?:s)?|"
    r"award(?:s)?|"
    r"commission(?:s)?|"
    r"stipend(?:s)?|"
    r"scholarship(?:s)?|"
    r"competition|"
    r"funding|"
    r"independent\s+study\s+program|"
    r"seminar\s+in|"
    r"mfa\b|ma\s+programme|master['’]?s\s+programme|march\b|mphil\b"
    r")\b",
    re.IGNORECASE,
)

# Explicit application/deadline cues in the opening of the announcement body.
OPPORTUNITY_BODY_DEADLINE_RE = re.compile(
    r"\b("
    r"application\s+deadline|"
    r"proposal\s+deadline|"
    r"submission\s+deadline|"
    r"deadline\s+for\s+(?:applications|submissions|proposals)|"
    r"applications?\s+(?:close|are\s+now\s+open|are\s+open|due)|"
    r"open\s+call\s+for|"
    r"call\s+for\s+(?:applications|proposals|entries|submissions|projects|papers)"
    r")\b",
    re.IGNORECASE,
)


def _strip_html_preview(html: str | None, max_chars: int = 1200) -> str:
    if not html:
        return ""
    text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
    return " ".join(text.split())[:max_chars]


def is_opportunity_candidate(item: ListingItem) -> bool:
    """Return True if an e-flux listing item appears to be an actionable opportunity."""
    title = item.title_raw.strip()
    if not title:
        return False

    if NON_OPPORTUNITY_TITLE_RE.search(title):
        return False
    if JOB_POSTING_TITLE_RE.search(title):
        return False

    lower_cats = {c.lower() for c in item.categories_raw}
    if "call for applications" in lower_cats or "open call" in lower_cats:
        return True

    if OPPORTUNITY_TITLE_RE.search(title):
        return True

    body_preview = _strip_html_preview(item.description_html_raw)
    if OPPORTUNITY_BODY_DEADLINE_RE.search(body_preview):
        return True

    return False
