import argparse
import sys
from datetime import datetime, timezone

from prometheus_cli.auth import resolve_token
from prometheus_cli.client import fetch_range, load_query
from prometheus_cli.csv_io import write_csv
from prometheus_cli.downsample import downsample, parse_duration
from prometheus_cli.formatting import format_query_output
from prometheus_cli.graph import render_graph


def _now_timestamp() -> float:
    return datetime.now(tz=timezone.utc).timestamp()


def _iso_to_ts(iso_str: str) -> float:
    return datetime.fromisoformat(iso_str.replace("Z", "+00:00")).timestamp()


def _auto_step(start: float, end: float) -> float:
    duration = end - start
    if duration < 3600:
        return 15.0
    if duration < 86400:
        return 60.0
    return 300.0


def run_query(args: argparse.Namespace) -> None:
    query = load_query(args.query)
    token = resolve_token(args.token)

    end_ts = _iso_to_ts(args.end) if args.end else _now_timestamp()

    if args.interval:
        interval_seconds = parse_duration(args.interval)
        start_ts = end_ts - interval_seconds
    elif args.start:
        start_ts = _iso_to_ts(args.start)
    else:
        print("Error: must provide --start or --interval", file=sys.stderr)
        sys.exit(2)

    step = parse_duration(args.step) if args.step else _auto_step(start_ts, end_ts)

    try:
        result = fetch_range(args.url, query, start_ts, end_ts, step, token)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.csv_path:
        write_csv(result, args.csv_path)

    if args.graph_path:
        render_graph(result.series, args.graph_path)

    downsampled = None
    downsample_str = None
    if args.downsample:
        downsample_str = args.downsample
        bucket_seconds = parse_duration(downsample_str)
        downsampled = [downsample(ts.timestamps, ts.values, bucket_seconds) for ts in result.series]

    print(
        format_query_output(
            query=query,
            start=start_ts,
            end=end_ts,
            step=step,
            series_list=result.series,
            downsample_str=downsample_str,
            downsampled=downsampled,
            csv_path=args.csv_path,
            graph_path=args.graph_path,
        )
    )
