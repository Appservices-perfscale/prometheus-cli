import argparse
import sys


def _add_query_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    p = subparsers.add_parser("query", help="Query Prometheus and export data")
    p.add_argument("--query", required=True, help="PromQL query or @filepath")
    p.add_argument("--start", help="Range start (ISO 8601)")
    p.add_argument("--end", help="Range end (ISO 8601), default: now")
    p.add_argument("--interval", help="Relative duration (e.g. 1h, 24h, 7d)")
    p.add_argument("--step", help="Query step (e.g. 15s, 1m), default: auto")
    p.add_argument("--csv", dest="csv_path", help="Output CSV file path")
    p.add_argument("--graph", dest="graph_path", help="Output PNG graph path")
    p.add_argument("--downsample", help="Downsample duration for stdout (e.g. 1h)")


def _add_analyze_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    p = subparsers.add_parser("analyze", help="Analyze exported CSV data")
    p.add_argument("file", help="CSV file path")
    p.add_argument("--downsample", help="Downsample duration for bucketed stats")


def _add_metrics_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    p = subparsers.add_parser("metrics", help="List available metrics with descriptions")
    p.add_argument("--filter", help="Filter metrics by name (case-insensitive substring)")
    p.add_argument("--csv", dest="csv_path", help="Output CSV file path")


def _add_labels_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    p = subparsers.add_parser("labels", help="List distinct labels for a metric")
    p.add_argument("metric", help="Metric name (e.g. node_load1)")
    p.add_argument("--with-values", action="store_true", help="Also list distinct values per label")
    p.add_argument("--csv", dest="csv_path", help="Output CSV file path")


def _add_correlate_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    p = subparsers.add_parser("correlate", help="Correlate two datasets")
    p.add_argument("file1", help="First CSV file")
    p.add_argument("file2", help="Second CSV file")
    p.add_argument("--column", help="Column name to correlate (default: first value column)")
    p.add_argument("--lag", action="store_true", help="Enable lag detection")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prometheus-cli",
        description="CLI for querying Prometheus, analyzing data, and computing correlations",
    )
    parser.add_argument("--url", help="Prometheus API base URL")
    parser.add_argument("--token", help="Bearer token for Prometheus auth")
    subparsers = parser.add_subparsers(dest="command", required=True)
    _add_query_parser(subparsers)
    _add_analyze_parser(subparsers)
    _add_correlate_parser(subparsers)
    _add_metrics_parser(subparsers)
    _add_labels_parser(subparsers)
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "query":
        if not args.url:
            parser.error("--url is required for the query command")
        from prometheus_cli.query import run_query

        run_query(args)
    elif args.command == "analyze":
        from prometheus_cli.analyze import run_analyze

        run_analyze(args)
    elif args.command == "correlate":
        from prometheus_cli.correlate import run_correlate

        run_correlate(args)
    elif args.command == "metrics":
        if not args.url:
            parser.error("--url is required for the metrics command")
        from prometheus_cli.metrics import run_metrics

        run_metrics(args)
    elif args.command == "labels":
        if not args.url:
            parser.error("--url is required for the labels command")
        from prometheus_cli.labels import run_labels

        run_labels(args)
    else:
        parser.print_help()
        sys.exit(2)
