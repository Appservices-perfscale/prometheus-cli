import argparse
import csv
import sys

from prometheus_cli.auth import resolve_token
from prometheus_cli.client import fetch_label_values
from prometheus_cli.formatting import format_labels_output
from prometheus_cli.types import LabelInfo


def run_labels(args: argparse.Namespace) -> None:
    """Orchestrate the labels subcommand: fetch, export CSV, print."""
    token = resolve_token(args.token)

    try:
        labels = fetch_label_values(args.url, args.metric, token)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.csv_path:
        write_labels_csv(labels, args.csv_path)

    print(
        format_labels_output(
            url=args.url,
            metric=args.metric,
            labels=labels,
            csv_path=args.csv_path,
        )
    )


def write_labels_csv(labels: list[LabelInfo], path: str) -> None:
    """Write label rows (label, count, values) to a CSV file."""
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["label", "count", "values"])
        for li in labels:
            writer.writerow([li.name, len(li.values), ", ".join(li.values)])
