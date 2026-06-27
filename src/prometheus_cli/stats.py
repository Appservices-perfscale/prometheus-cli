import math
import statistics

from prometheus_cli.types import StatsSummary


def _percentile(sorted_values: list[float], pct: float) -> float:
    n = len(sorted_values)
    k = (pct / 100.0) * (n - 1)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_values[int(k)]
    d = k - f
    return sorted_values[f] * (1 - d) + sorted_values[c] * d


def compute_stats(series_name: str, values: list[float]) -> StatsSummary:
    if not values:
        raise ValueError("cannot compute stats on empty values")

    sorted_vals = sorted(values)
    n = len(sorted_vals)
    mean = sum(sorted_vals) / n
    median = statistics.median(sorted_vals)

    if n < 2:
        stdev = 0.0
    else:
        stdev = statistics.pstdev(sorted_vals)

    return StatsSummary(
        series_name=series_name,
        count=n,
        min=sorted_vals[0],
        max=sorted_vals[-1],
        mean=mean,
        median=median,
        stdev=stdev,
        p95=_percentile(sorted_vals, 95.0),
        p99=_percentile(sorted_vals, 99.0),
    )
