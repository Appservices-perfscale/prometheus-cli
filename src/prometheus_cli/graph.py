from datetime import datetime, timezone

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from prometheus_cli.types import TimeSeries


def _one_line_heading(query: str, max_len: int = 80) -> str:
    """Collapse a query into a single-line heading, truncated to max_len.

    Newlines and repeated spaces are collapsed to single spaces; a query
    longer than max_len is cut at a word boundary and suffixed with "...".
    """
    line = " ".join(query.split())
    if len(line) <= max_len:
        return line
    cut = line[: max_len - 1]
    last_space = cut.rfind(" ")
    if last_space > 0:
        cut = cut[:last_space]
    return cut.rstrip() + "..."


def render_graph(series_list: list[TimeSeries], output_path: str, query: str | None = None) -> None:
    fig, ax = plt.subplots(figsize=(12, 6))

    if query:
        ax.set_title(_one_line_heading(query))

    for ts in series_list:
        dates = [datetime.fromtimestamp(t, tz=timezone.utc) for t in ts.timestamps]
        ax.plot(dates, ts.values, label=ts.column_header)

    ax.set_xlabel("Time")
    ax.set_ylabel("Value")
    all_ts = [t for ts in series_list for t in ts.timestamps]
    if all_ts:
        t_min = datetime.fromtimestamp(min(all_ts), tz=timezone.utc)
        t_max = datetime.fromtimestamp(max(all_ts), tz=timezone.utc)
        spans_days = t_min.date() != t_max.date()
    else:
        spans_days = False
    fmt = "%Y-%m-%d %H:%M" if spans_days else "%H:%M"
    ax.xaxis.set_major_formatter(mdates.DateFormatter(fmt))
    if series_list:
        ax.legend(fontsize="small")

    fig.tight_layout()
    fig.savefig(output_path, dpi=100)
    plt.close(fig)
