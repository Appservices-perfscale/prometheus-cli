from datetime import datetime, timezone

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from prometheus_cli.types import TimeSeries


def render_graph(series_list: list[TimeSeries], output_path: str) -> None:
    fig, ax = plt.subplots(figsize=(12, 6))

    for ts in series_list:
        dates = [datetime.fromtimestamp(t, tz=timezone.utc) for t in ts.timestamps]
        ax.plot(dates, ts.values, label=ts.column_header)

    ax.set_xlabel("Time")
    ax.set_ylabel("Value")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    if series_list:
        ax.legend(fontsize="small")

    fig.tight_layout()
    fig.savefig(output_path, dpi=100)
    plt.close(fig)
