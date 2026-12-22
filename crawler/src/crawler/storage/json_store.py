"""Atomic, deterministic JSON storage for opportunity records."""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from crawler.models import OpportunityDataset, OpportunityRecord
from crawler.pipeline.processor import utc_now_iso


@dataclass(frozen=True)
class MergeStats:
    """Counters describing the result of merging incoming records into existing storage."""

    created: int = 0
    updated: int = 0
    unchanged: int = 0


class StorageError(Exception):
    """Raised when loading or atomically saving the JSON dataset fails."""


class JsonOpportunityStore:
    """Reads, merges, validates, and atomically writes data/opportunities.json."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> dict[str, OpportunityRecord]:
        """Load existing records keyed by normalized source_url."""
        if not self.path.exists():
            return {}
        try:
            raw_text = self.path.read_text(encoding="utf-8")
            payload = json.loads(raw_text)
            if isinstance(payload, list):
                records = [OpportunityRecord.model_validate(item) for item in payload]
            else:
                dataset = OpportunityDataset.model_validate(payload)
                records = dataset.opportunities
        except Exception as exc:
            raise StorageError(f"Failed to load existing dataset at {self.path}: {exc}") from exc

        return {record.source_url: record for record in records}

    @staticmethod
    def merge(
        existing: dict[str, OpportunityRecord],
        incoming: list[OpportunityRecord],
        now_iso: str | None = None,
    ) -> tuple[list[OpportunityRecord], MergeStats]:
        """Merge incoming records into existing ones without duplicating or losing editorial state."""
        timestamp = now_iso or utc_now_iso()
        merged: dict[str, OpportunityRecord] = dict(existing)

        # Deduplicate incoming records by normalized source_url within the same run.
        deduped_incoming: dict[str, OpportunityRecord] = {}
        for record in incoming:
            deduped_incoming[record.source_url] = record

        created = 0
        updated = 0
        unchanged = 0

        for source_url, new_record in deduped_incoming.items():
            prev = merged.get(source_url)
            if prev is None:
                merged[source_url] = new_record
                created += 1
                continue

            if new_record.content_hash != prev.content_hash:
                merged[source_url] = new_record.model_copy(
                    update={
                        "id": prev.id,
                        "editorial_status": prev.editorial_status,
                        "first_seen_at": prev.first_seen_at,
                        "last_seen_at": timestamp,
                        "updated_at": timestamp,
                    }
                )
                updated += 1
            else:
                merged[source_url] = prev.model_copy(
                    update={
                        "last_seen_at": timestamp,
                    }
                )
                unchanged += 1

        ordered = sorted(
            merged.values(),
            key=lambda r: (r.deadline_at is None, r.deadline_at or "", r.source_url),
        )
        return ordered, MergeStats(created=created, updated=updated, unchanged=unchanged)

    def save(
        self,
        records: list[OpportunityRecord],
        now_iso: str | None = None,
    ) -> OpportunityDataset:
        """Validate and atomically write the dataset to disk using a temporary file."""
        timestamp = now_iso or utc_now_iso()
        ordered = sorted(
            records,
            key=lambda r: (r.deadline_at is None, r.deadline_at or "", r.source_url),
        )
        dataset = OpportunityDataset(
            schema_version="1.0",
            generated_at=timestamp,
            count=len(ordered),
            opportunities=ordered,
        )
        serialized = json.dumps(
            dataset.model_dump(mode="json"),
            indent=2,
            ensure_ascii=False,
        ) + "\n"

        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix=f".{self.path.name}.",
                suffix=".tmp",
                delete=False,
            ) as tmp_file:
                tmp_path = Path(tmp_file.name)
                tmp_file.write(serialized)
                tmp_file.flush()
                os.fsync(tmp_file.fileno())
            os.replace(tmp_path, self.path)
        except Exception as exc:
            if tmp_path is not None and tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise StorageError(f"Failed to atomically write dataset to {self.path}: {exc}") from exc

        return dataset
