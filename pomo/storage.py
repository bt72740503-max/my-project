"""Local JSON storage for completed focus sessions."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

DEFAULT_STATS_FILE = Path.home() / ".pomo_stats.json"


@dataclass
class FocusRecord:
    """One finished focus session."""

    finished_at: str
    minutes: float


def load_records(path: Path = DEFAULT_STATS_FILE) -> list[FocusRecord]:
    """Read stored records, returning an empty list on any problem."""
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []

    records: list[FocusRecord] = []
    for item in raw if isinstance(raw, list) else []:
        try:
            records.append(
                FocusRecord(
                    finished_at=str(item["finished_at"]),
                    minutes=float(item["minutes"]),
                )
            )
        except (KeyError, TypeError, ValueError):
            continue
    return records


def add_record(
    minutes: float,
    path: Path = DEFAULT_STATS_FILE,
    finished_at: datetime | None = None,
) -> FocusRecord:
    """Append a finished focus session and persist the file."""
    record = FocusRecord(
        finished_at=(finished_at or datetime.now()).isoformat(timespec="seconds"),
        minutes=float(minutes),
    )
    records = load_records(path)
    records.append(record)

    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(item) for item in records]
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return record


def summarize(records: list[FocusRecord], today: str | None = None) -> dict[str, float | int]:
    """Aggregate totals overall and for a single day (default: today)."""
    day = today or datetime.now().date().isoformat()
    today_records = [item for item in records if item.finished_at[:10] == day]
    return {
        "total_sessions": len(records),
        "total_minutes": round(sum(item.minutes for item in records), 1),
        "today_sessions": len(today_records),
        "today_minutes": round(sum(item.minutes for item in today_records), 1),
    }