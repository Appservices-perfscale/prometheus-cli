import argparse
import sys

from prometheus_cli.alignment import align_by_timestamp, min_step
from prometheus_cli.correlation import cross_correlate, pearson
from prometheus_cli.csv_io import read_csv
from prometheus_cli.formatting import format_correlation
from prometheus_cli.types import CorrelationResult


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

    vals_a, vals_b = align_by_timestamp(data_a, data_b, col_a, col_b)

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
        step = min_step(timestamps_a) or 60.0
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
