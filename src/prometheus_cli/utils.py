from datetime import datetime, timezone


def ts_to_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def iso_to_ts(iso: str) -> float:
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


def fmt_num(value: float) -> str:
    if isinstance(value, int):
        return str(value)
    formatted = f"{value:.4g}"
    if "e" not in formatted:
        return formatted
    if value == 0:
        return "0"
    from math import floor, log10

    magnitude = floor(log10(abs(value)))
    rounded = round(value, -magnitude + 3)
    if rounded == int(rounded):
        return str(int(rounded))
    return f"{rounded:.10f}".rstrip("0").rstrip(".")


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
