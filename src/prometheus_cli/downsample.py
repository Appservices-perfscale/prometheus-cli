from prometheus_cli.types import DownsampledPoint


def auto_bucket_seconds(start: float, end: float) -> float:
    duration = end - start
    if duration < 3600:
        return 60.0
    if duration < 21600:
        return 300.0
    if duration < 86400:
        return 900.0
    if duration < 604800:
        return 3600.0
    return 21600.0


def parse_duration(duration_str: str) -> float:
    s = duration_str.strip().lower()
    if s.endswith("d"):
        return float(s[:-1]) * 86400
    if s.endswith("h"):
        return float(s[:-1]) * 3600
    if s.endswith("m"):
        return float(s[:-1]) * 60
    if s.endswith("s"):
        return float(s[:-1])
    return float(s)


def downsample(
    timestamps: list[float],
    values: list[float],
    bucket_seconds: float,
) -> list[DownsampledPoint]:
    if not timestamps:
        return []

    origin = timestamps[0]
    buckets: dict[int, tuple[float, float, int]] = {}

    for ts, val in zip(timestamps, values):
        bucket_idx = int((ts - origin) / bucket_seconds)
        if bucket_idx in buckets:
            total, _, count = buckets[bucket_idx]
            buckets[bucket_idx] = (total + val, 0.0, count + 1)
        else:
            buckets[bucket_idx] = (val, 0.0, 1)

    result: list[DownsampledPoint] = []
    for idx in sorted(buckets):
        total, _, count = buckets[idx]
        bucket_start = origin + idx * bucket_seconds
        bucket_end = bucket_start + bucket_seconds
        result.append(DownsampledPoint(bucket_start, bucket_end, total / count, count))

    return result
