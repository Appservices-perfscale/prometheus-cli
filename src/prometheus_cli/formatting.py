from datetime import datetime, timezone

from prometheus_cli.types import CorrelationResult, DownsampledPoint, StatsSummary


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
