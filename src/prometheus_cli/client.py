from pathlib import Path

import requests

from prometheus_cli.types import MetricInfo, QueryResult, TimeSeries


def _http_error_detail(resp: requests.Response) -> str:
    """Build a human-readable detail string from a failed HTTP response."""
    try:
        data = resp.json()
    except ValueError:
        data = None
    if isinstance(data, dict):
        detail = data.get("error") or data.get("message")
        if detail:
            return f"{resp.status_code} {resp.reason}: {detail}"
    text = resp.text.strip()
    if text:
        return f"{resp.status_code} {resp.reason}: {text}"
    return f"{resp.status_code} {resp.reason}"


def _ensure_ok(resp: requests.Response) -> None:
    """Raise a descriptive HTTPError when the response is not successful."""
    if resp.status_code >= 400:
        raise requests.HTTPError(_http_error_detail(resp), response=resp)


def load_query(query_arg: str) -> str:
    if query_arg.startswith("@"):
        filepath = query_arg[1:]
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Query file not found: {filepath}")
        content = path.read_text().strip()
        if not content:
            raise ValueError(f"Query file is empty: {filepath}")
        return content
    return query_arg


def fetch_range(
    url: str,
    query: str,
    start: float,
    end: float,
    step: float,
    token: str | None,
) -> QueryResult:
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    api_url = f"{url.rstrip('/')}/api/v1/query_range"
    params = {
        "query": query,
        "start": str(start),
        "end": str(end),
        "step": str(step),
    }

    response = requests.get(api_url, params=params, headers=headers, timeout=30)
    _ensure_ok(response)

    data = response.json()
    results = data.get("data", {}).get("result", [])

    series_list: list[TimeSeries] = []
    for item in results:
        metric = dict(item.get("metric", {}))
        metric_name = metric.pop("__name__", "")
        labels = dict(metric)
        raw_values = item.get("values", [])
        if not raw_values:
            continue
        timestamps = [float(v[0]) for v in raw_values]
        values = [float(v[1]) for v in raw_values]
        series_list.append(TimeSeries(metric_name, labels, timestamps, values))

    return QueryResult(query, start, end, step, series_list)


def fetch_metadata(url: str, token: str | None) -> list[MetricInfo]:
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    api_url = f"{url.rstrip('/')}/api/v1/metadata"
    response = requests.get(api_url, headers=headers, timeout=30)
    _ensure_ok(response)

    data = response.json().get("data", {})

    metrics: list[MetricInfo] = []
    for name, entries in data.items():
        help_text = ""
        metric_type = "unknown"
        for entry in entries:
            if not help_text and entry.get("help"):
                help_text = entry["help"]
            if metric_type == "unknown" and entry.get("type"):
                metric_type = entry["type"]
        metrics.append(MetricInfo(name, metric_type, help_text))

    return sorted(metrics, key=lambda m: m.name)


def fetch_label_names(url: str, metric: str, token: str | None) -> list[str]:
    """Fetch distinct label names for a metric.

    Queries /api/v1/series?match[]=<metric> once, unions label names across all
    matching series, excluding __name__.
    """
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    api_url = f"{url.rstrip('/')}/api/v1/series"
    params = {"match[]": metric}

    response = requests.get(api_url, params=params, headers=headers, timeout=30)
    _ensure_ok(response)

    data = response.json().get("data", [])

    names: set[str] = set()
    for item in data:
        for name in item:
            if name == "__name__":
                continue
            names.add(name)

    return sorted(names)


def fetch_label_values(url: str, metric: str, token: str | None) -> dict[str, list[str]]:
    """Fetch distinct label names and their values for a metric.

    Queries /api/v1/series?match[]=<metric> once, unions label names across
    matching series (excluding __name__), and collects distinct values per name.
    Returns dict mapping label name to sorted value list, sorted by name.
    """
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    api_url = f"{url.rstrip('/')}/api/v1/series"
    params = {"match[]": metric}

    response = requests.get(api_url, params=params, headers=headers, timeout=30)
    _ensure_ok(response)

    data = response.json().get("data", [])

    value_sets: dict[str, set[str]] = {}
    for item in data:
        for name, value in item.items():
            if name == "__name__":
                continue
            value_sets.setdefault(name, set()).add(value)

    return {name: sorted(values) for name, values in sorted(value_sets.items())}
