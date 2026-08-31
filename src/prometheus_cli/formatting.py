from prometheus_cli.types import (
    CorrelationResult,
    DownsampledPoint,
    MetricInfo,
    StatsSummary,
    TimeSeries,
)
from prometheus_cli.utils import fmt_num, ts_to_iso


def format_stats(summaries: list[StatsSummary]) -> str:
    if not summaries:
        return ""
    blocks: list[str] = []
    for s in summaries:
        lines = [
            f"series: {s.series_name}",
            f"  count: {s.count}",
            f"  min: {fmt_num(s.min)}",
            f"  max: {fmt_num(s.max)}",
            f"  mean: {fmt_num(s.mean)}",
            f"  median: {fmt_num(s.median)}",
            f"  stdev: {fmt_num(s.stdev)}",
            f"  p95: {fmt_num(s.p95)}",
            f"  p99: {fmt_num(s.p99)}",
        ]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def format_downsampled(series_name: str, points: list[DownsampledPoint]) -> str:
    lines = [f"series: {series_name}"]
    for p in points:
        start_str = ts_to_iso(p.bucket_start)
        end_str = ts_to_iso(p.bucket_end)
        lines.append(f"  bucket: {start_str} - {end_str}")
        lines.append(f"  mean: {fmt_num(p.mean)}")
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
    lines.append(f"range: {ts_to_iso(start)} - {ts_to_iso(end)}")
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
        parts = [fmt_num(vals[i]) if i in vals else "" for i in range(len(metric_names))]
        padded = [p.ljust(len(metric_names[i])) for i, p in enumerate(parts)]
        row = f"{ts_to_iso(t)} | " + " | ".join(padded)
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
                parts.append(fmt_num(data[i].mean))
                sample_count = max(sample_count, data[i].count)
            else:
                parts.append("")
        parts.append(f"({sample_count})")
        padded = [p.ljust(len(col_headers[i])) for i, p in enumerate(parts)]
        row = f"{ts_to_iso(t)} | " + " | ".join(padded)
        lines.append(row)


def format_metrics_output(
    url: str,
    metrics: list[MetricInfo],
    filter_str: str | None = None,
    csv_path: str | None = None,
) -> str:
    lines: list[str] = []

    lines.append(f"url: {url}")
    if filter_str:
        lines.append(f"filter: {filter_str}")
    lines.append(f"total: {len(metrics)}")
    lines.append("")

    if not metrics:
        if filter_str:
            lines.append(f'No metrics found matching "{filter_str}".')
        else:
            lines.append("No metrics found.")
    else:
        name_width = max(len(m.name) for m in metrics)
        name_width = max(name_width, 4)
        type_width = max(len(m.type) for m in metrics)
        type_width = max(type_width, 4)

        header = f"{'name':<{name_width}} | {'type':<{type_width}} | help"
        lines.append(header)
        for m in metrics:
            lines.append(f"{m.name:<{name_width}} | {m.type:<{type_width}} | {m.help}")

    lines.append("")
    if csv_path:
        lines.append(f"csv: {csv_path}")

    return "\n".join(lines).rstrip() + "\n"


def format_labels_output(
    url: str,
    metric: str,
    labels: list[str],
    csv_path: str | None = None,
) -> str:
    """Format distinct label names for a metric."""
    lines: list[str] = []

    lines.append(f"url: {url}")
    lines.append(f"metric: {metric}")
    lines.append(f"total_labels: {len(labels)}")
    lines.append("")

    if not labels:
        lines.append(f'No labels found for metric "{metric}".')
    else:
        lines.extend(labels)

    lines.append("")
    if csv_path:
        lines.append(f"csv: {csv_path}")

    return "\n".join(lines).rstrip() + "\n"


def format_label_values_output(
    url: str,
    metric: str,
    label_values: dict[str, list[str]],
    csv_path: str | None = None,
) -> str:
    """Format distinct label names and their values for a metric into a table."""
    lines: list[str] = []

    lines.append(f"url: {url}")
    lines.append(f"metric: {metric}")
    lines.append(f"total_labels: {len(label_values)}")
    lines.append("")

    if not label_values:
        lines.append(f'No labels found for metric "{metric}".')
    else:
        name_width = max(len(name) for name in label_values)
        name_width = max(name_width, len("label"))
        count_width = max(len(str(len(vals))) for vals in label_values.values())
        count_width = max(count_width, len("count"))

        header = f"{'label':<{name_width}} | {'count':>{count_width}} | values"
        lines.append(header)
        for name, vals in label_values.items():
            values_str = ", ".join(vals)
            line = f"{name:<{name_width}} | {len(vals):>{count_width}} | {values_str}"
            lines.append(line)

    lines.append("")
    if csv_path:
        lines.append(f"csv: {csv_path}")

    return "\n".join(lines).rstrip() + "\n"


def format_correlation(result: CorrelationResult) -> str:
    lines = [
        f"series_a: {result.series_a}",
        f"series_b: {result.series_b}",
        f"n_points: {result.n_points}",
        f"coefficient: {fmt_num(result.coefficient)}",
        f"p_value: {fmt_num(result.p_value)}",
    ]
    if result.lag_offset is not None:
        lines.append(f"lag_offset: {result.lag_offset}")
    if result.lag_seconds is not None:
        lines.append(f"lag_seconds: {fmt_num(result.lag_seconds)}")
    if result.lag_coefficient is not None:
        lines.append(f"lag_coefficient: {fmt_num(result.lag_coefficient)}")
    return "\n".join(lines) + "\n"
