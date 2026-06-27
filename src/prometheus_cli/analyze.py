import argparse

from prometheus_cli.csv_io import read_csv
from prometheus_cli.downsample import downsample
from prometheus_cli.formatting import format_downsampled, format_stats
from prometheus_cli.stats import compute_stats
from prometheus_cli.utils import parse_duration


def run_analyze(args: argparse.Namespace) -> None:
    columns, data = read_csv(args.file)

    if args.downsample:
        bucket_seconds = parse_duration(args.downsample)
        timestamps = [row["timestamp"] for row in data]
        for col in columns:
            values = [row.get(col, 0.0) for row in data]
            points = downsample(timestamps, values, bucket_seconds)
            print(format_downsampled(col, points))
    else:
        summaries = []
        for col in columns:
            values = [row[col] for row in data if col in row]
            if values:
                summaries.append(compute_stats(col, values))
        print(format_stats(summaries))
