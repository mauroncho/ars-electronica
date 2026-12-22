"""Source definition for e-flux Announcements."""

from crawler.models import SourceDefinition

EFLUX_SOURCE = SourceDefinition(
    id="eflux",
    name="e-flux Announcements",
    base_url="https://www.e-flux.com",
    source_type="rss",
    entry_points=["https://www.e-flux.com/feed.xml"],
    enabled=True,
    config={
        "max_feed_pages": 2,
        "max_items": 25,
        "announcement_path_prefix": "/announcements/",
    },
)
