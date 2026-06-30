import argparse
import csv
import sys

from prometheus_cli.auth import resolve_token
from prometheus_cli.client import fetch_metadata
from prometheus_cli.formatting import format_metrics_output
from prometheus_cli.types import MetricInfo


def run_metrics(args: argparse.Namespace) -> None:
    token = resolve_token(args.token)

    try:
        metrics = fetch_metadata(args.url, token)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    filter_str: str | None = args.filter
    if filter_str:
        filter_lower = filter_str.lower()
        metrics = [m for m in metrics if filter_lower in m.name.lower()]

    if args.csv_path:
        write_metrics_csv(metrics, args.csv_path)

    print(
        format_metrics_output(
            url=args.url,
            metrics=metrics,
            filter_str=filter_str,
            csv_path=args.csv_path,
        )
    )


def write_metrics_csv(metrics: list[MetricInfo], path: str) -> None:
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "type", "help"])
        for m in metrics:
            writer.writerow([m.name, m.type, m.help])
