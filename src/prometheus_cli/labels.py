import argparse
import csv
import sys

from prometheus_cli.auth import resolve_token
from prometheus_cli.client import fetch_label_names, fetch_label_values
from prometheus_cli.formatting import format_label_values_output, format_labels_output


def run_labels(args: argparse.Namespace) -> None:
    """Orchestrate the labels subcommand: fetch, export CSV, print."""
    token = resolve_token(args.token)

    try:
        if args.with_values:
            label_values = fetch_label_values(args.url, args.metric, token)
        else:
            label_names = fetch_label_names(args.url, args.metric, token)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.csv_path:
        if args.with_values:
            write_label_values_csv(label_values, args.csv_path)
        else:
            write_labels_csv(label_names, args.csv_path)

    if args.with_values:
        print(
            format_label_values_output(
                url=args.url,
                metric=args.metric,
                label_values=label_values,
                csv_path=args.csv_path,
            )
        )
    else:
        print(
            format_labels_output(
                url=args.url,
                metric=args.metric,
                labels=label_names,
                csv_path=args.csv_path,
            )
        )


def write_labels_csv(labels: list[str], path: str) -> None:
    """Write label names to a CSV file, one per row."""
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["label"])
        for name in labels:
            writer.writerow([name])


def write_label_values_csv(label_values: dict[str, list[str]], path: str) -> None:
    """Write label rows (label, count, values) to a CSV file."""
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["label", "count", "values"])
        for name, values in label_values.items():
            writer.writerow([name, len(values), ", ".join(values)])
