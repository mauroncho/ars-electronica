"""Registry of supported opportunity sources."""

from __future__ import annotations

from crawler.models import SourceDefinition
from crawler.sources.definitions.eflux import EFLUX_SOURCE


class SourceRegistry:
    """In-memory registry for looking up configured sources."""

    def __init__(self, sources: list[SourceDefinition] | None = None) -> None:
        initial = sources if sources is not None else [EFLUX_SOURCE]
        self._sources: dict[str, SourceDefinition] = {src.id: src for src in initial}

    def get(self, source_id: str) -> SourceDefinition:
        if source_id not in self._sources:
            available = ", ".join(sorted(self._sources))
            raise KeyError(f"Unknown source '{source_id}'. Available sources: {available}")
        return self._sources[source_id]

    def list_all(self) -> list[SourceDefinition]:
        return list(self._sources.values())

    def list_enabled(self) -> list[SourceDefinition]:
        return [src for src in self._sources.values() if src.enabled]
