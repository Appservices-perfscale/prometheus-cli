import csv
from datetime import datetime, timezone
from pathlib import Path

from prometheus_cli.types import QueryResult


def _ts_to_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _iso_to_ts(iso: str) -> float:
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


def write_csv(result: QueryResult, path: str) -> None:
    headers = sorted({s.column_header for s in result.series})
    all_timestamps: set[float] = set()
    for s in result.series:
        all_timestamps.update(s.timestamps)
    sorted_timestamps = sorted(all_timestamps)

    ts_to_values: dict[float, dict[str, float]] = {}
    for s in result.series:
        for t, v in zip(s.timestamps, s.values):
            ts_to_values.setdefault(t, {})[s.column_header] = v

    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp"] + headers)
        for ts in sorted_timestamps:
            row_values = ts_to_values.get(ts, {})
            row = [_ts_to_iso(ts)] + [str(row_values.get(h, "")) for h in headers]
            writer.writerow(row)


def read_csv(path: str) -> tuple[list[str], list[dict[str, float]]]:
    if not Path(path).exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return [], []
        columns = [c for c in reader.fieldnames if c != "timestamp"]
        data: list[dict[str, float]] = []
        for row in reader:
            parsed: dict[str, float] = {"timestamp": _iso_to_ts(row["timestamp"])}
            for col in columns:
                val = row.get(col, "")
                if val != "":
                    parsed[col] = float(val)
            data.append(parsed)
    return columns, data
