import argparse
import sys

import numpy as np

from prometheus_cli.correlation import cross_correlate, pearson
from prometheus_cli.csv_io import read_csv
from prometheus_cli.formatting import format_correlation
from prometheus_cli.types import CorrelationResult


def _align_by_timestamp(
    data_a: list[dict[str, float]],
    data_b: list[dict[str, float]],
    col_a: str,
    col_b: str,
) -> tuple[list[float], list[float]]:
    ts_a = {row["timestamp"]: row[col_a] for row in data_a if col_a in row}
    ts_b = {row["timestamp"]: row[col_b] for row in data_b if col_b in row}
    common = sorted(set(ts_a.keys()) & set(ts_b.keys()))

    if not common:
        min_step_a = _min_step(sorted(ts_a.keys()))
        min_step_b = _min_step(sorted(ts_b.keys()))
        if min_step_a and min_step_b:
            step = max(min_step_a, min_step_b)
            all_a = sorted(ts_a.keys())
            all_b = sorted(ts_b.keys())
            start = max(all_a[0], all_b[0])
            end = min(all_a[-1], all_b[-1])
            if start < end:
                interp_ts = np.arange(start, end, step)
                vals_a = np.interp(interp_ts, all_a, [ts_a[t] for t in all_a])
                vals_b = np.interp(interp_ts, all_b, [ts_b[t] for t in all_b])
                return list(vals_a), list(vals_b)
        print("Warning: no overlapping timestamps", file=sys.stderr)
        return [], []

    return [ts_a[t] for t in common], [ts_b[t] for t in common]


def _min_step(timestamps: list[float]) -> float | None:
    if len(timestamps) < 2:
        return None
    return min(timestamps[i + 1] - timestamps[i] for i in range(len(timestamps) - 1))


def run_correlate(args: argparse.Namespace) -> None:
    cols_a, data_a = read_csv(args.file1)
    cols_b, data_b = read_csv(args.file2)

    if args.column:
        col_a = col_b = args.column
    else:
        if not cols_a or not cols_b:
            print("Error: CSV files must have at least one value column", file=sys.stderr)
            sys.exit(1)
        col_a = cols_a[0]
        col_b = cols_b[0]

    vals_a, vals_b = _align_by_timestamp(data_a, data_b, col_a, col_b)

    if len(vals_a) < 3:
        print("Error: insufficient aligned data points for correlation", file=sys.stderr)
        sys.exit(1)

    r, p = pearson(vals_a, vals_b)

    lag_offset = None
    lag_seconds = None
    lag_coefficient = None

    if args.lag:
        max_lag = max(1, len(vals_a) // 4)
        lag_offset, lag_coefficient = cross_correlate(vals_a, vals_b, max_lag)

        timestamps_a = sorted({row["timestamp"] for row in data_a})
        step = _min_step(timestamps_a) or 60.0
        lag_seconds = float(lag_offset) * step

    result = CorrelationResult(
        series_a=col_a,
        series_b=col_b,
        coefficient=r,
        p_value=p,
        n_points=len(vals_a),
        lag_offset=lag_offset,
        lag_seconds=lag_seconds,
        lag_coefficient=lag_coefficient,
    )
    print(format_correlation(result))
