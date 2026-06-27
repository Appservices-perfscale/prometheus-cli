import sys

import numpy as np


def min_step(timestamps: list[float]) -> float | None:
    if len(timestamps) < 2:
        return None
    return min(timestamps[i + 1] - timestamps[i] for i in range(len(timestamps) - 1))


def align_by_timestamp(
    data_a: list[dict[str, float]],
    data_b: list[dict[str, float]],
    col_a: str,
    col_b: str,
) -> tuple[list[float], list[float]]:
    ts_a = {row["timestamp"]: row[col_a] for row in data_a if col_a in row}
    ts_b = {row["timestamp"]: row[col_b] for row in data_b if col_b in row}
    common = sorted(set(ts_a.keys()) & set(ts_b.keys()))

    if not common:
        step_a = min_step(sorted(ts_a.keys()))
        step_b = min_step(sorted(ts_b.keys()))
        if step_a and step_b:
            step = max(step_a, step_b)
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
