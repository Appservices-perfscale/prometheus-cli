from datetime import datetime, timezone

from prometheus_cli.types import (
    CorrelationResult,
    DownsampledPoint,
    StatsSummary,
    TimeSeries,
)


def _ts_to_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def format_stats(summaries: list[StatsSummary]) -> str:
    if not summaries:
        return ""
    blocks: list[str] = []
    for s in summaries:
        lines = [
            f"series: {s.series_name}",
            f"  count: {s.count}",
            f"  min: {s.min}",
            f"  max: {s.max}",
            f"  mean: {s.mean}",
            f"  median: {s.median}",
            f"  stdev: {s.stdev}",
            f"  p95: {s.p95}",
            f"  p99: {s.p99}",
        ]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def format_downsampled(series_name: str, points: list[DownsampledPoint]) -> str:
    lines = [f"series: {series_name}"]
    for p in points:
        start_str = _ts_to_iso(p.bucket_start)
        end_str = _ts_to_iso(p.bucket_end)
        lines.append(f"  bucket: {start_str} - {end_str}")
        lines.append(f"  mean: {p.mean}")
        lines.append(f"  count: {p.count}")
        lines.append("")
    return "\n".join(lines) + "\n"


def format_query_output(
    query: str,
    start: float,
    end: float,
    step: float,
    series_list: list[TimeSeries],
    downsample_str: str | None = None,
    downsampled: list[list[DownsampledPoint]] | None = None,
    csv_path: str | None = None,
    graph_path: str | None = None,
) -> str:
    lines: list[str] = []

    lines.append(f"query: {query}")
    lines.append(f"range: {_ts_to_iso(start)} - {_ts_to_iso(end)}")
    lines.append(f"step: {step}s")
    if downsample_str:
        lines.append(f"downsample: {downsample_str} (number of samples per bucket in parenthesis)")
    lines.append("")

    metric_names: list[str] = []
    for i, ts in enumerate(series_list, 1):
        label = f"Metric {i}"
        metric_names.append(label)
        lines.append(f"{label}: {ts.column_header}")
    lines.append("")

    if downsampled and downsample_str:
        _format_downsampled_table(lines, metric_names, downsampled)
    else:
        _format_raw_table(lines, metric_names, series_list)

    lines.append("")
    if csv_path:
        lines.append(f"csv: {csv_path}")
    if graph_path:
        lines.append(f"graph: {graph_path}")

    return "\n".join(lines).rstrip() + "\n"


def _format_raw_table(
    lines: list[str],
    metric_names: list[str],
    series_list: list[TimeSeries],
) -> None:
    header = "timestamp            | " + " | ".join(metric_names)
    lines.append(header)

    all_timestamps: set[float] = set()
    for ts in series_list:
        all_timestamps.update(ts.timestamps)

    ts_to_values: dict[float, dict[int, float]] = {}
    for idx, ts in enumerate(series_list):
        for t, v in zip(ts.timestamps, ts.values):
            ts_to_values.setdefault(t, {})[idx] = v

    for t in sorted(all_timestamps):
        vals = ts_to_values.get(t, {})
        parts = [f"{vals.get(i, '')}" for i in range(len(metric_names))]
        padded = [p.ljust(len(metric_names[i])) for i, p in enumerate(parts)]
        row = f"{_ts_to_iso(t)} | " + " | ".join(padded)
        lines.append(row)


def _format_downsampled_table(
    lines: list[str],
    metric_names: list[str],
    downsampled: list[list[DownsampledPoint]],
) -> None:
    col_headers = metric_names + ["samples"]
    header = "timestamp            | " + " | ".join(col_headers)
    lines.append(header)

    bucket_starts: set[float] = set()
    for points in downsampled:
        for p in points:
            bucket_starts.add(p.bucket_start)

    start_to_data: dict[float, dict[int, DownsampledPoint]] = {}
    for idx, points in enumerate(downsampled):
        for p in points:
            start_to_data.setdefault(p.bucket_start, {})[idx] = p

    for t in sorted(bucket_starts):
        data = start_to_data.get(t, {})
        parts: list[str] = []
        sample_count = 0
        for i in range(len(metric_names)):
            if i in data:
                parts.append(str(data[i].mean))
                sample_count = max(sample_count, data[i].count)
            else:
                parts.append("")
        parts.append(f"({sample_count})")
        padded = [p.ljust(len(col_headers[i])) for i, p in enumerate(parts)]
        row = f"{_ts_to_iso(t)} | " + " | ".join(padded)
        lines.append(row)


def format_correlation(result: CorrelationResult) -> str:
    lines = [
        f"series_a: {result.series_a}",
        f"series_b: {result.series_b}",
        f"n_points: {result.n_points}",
        f"coefficient: {result.coefficient}",
        f"p_value: {result.p_value}",
    ]
    if result.lag_offset is not None:
        lines.append(f"lag_offset: {result.lag_offset}")
    if result.lag_seconds is not None:
        lines.append(f"lag_seconds: {result.lag_seconds}")
    if result.lag_coefficient is not None:
        lines.append(f"lag_coefficient: {result.lag_coefficient}")
    return "\n".join(lines) + "\n"
