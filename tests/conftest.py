import pytest

from prometheus_cli.types import (
    DownsampledPoint,
    LabelInfo,
    MetricInfo,
    QueryResult,
    StatsSummary,
    TimeSeries,
)


@pytest.fixture
def sample_series() -> TimeSeries:
    return TimeSeries(
        metric_name="up",
        labels={"instance": "web:9090", "job": "webapp"},
        timestamps=[1000.0, 1060.0, 1120.0, 1180.0, 1240.0],
        values=[1.0, 1.0, 0.0, 1.0, 1.0],
    )


@pytest.fixture
def sample_series_b() -> TimeSeries:
    return TimeSeries(
        metric_name="up",
        labels={"instance": "db:9090", "job": "database"},
        timestamps=[1000.0, 1060.0, 1120.0, 1180.0, 1240.0],
        values=[0.0, 1.0, 1.0, 0.0, 1.0],
    )


@pytest.fixture
def sample_query_result(sample_series: TimeSeries, sample_series_b: TimeSeries) -> QueryResult:
    return QueryResult(
        query="up",
        start=1000.0,
        end=1240.0,
        step=60.0,
        series=[sample_series, sample_series_b],
    )


@pytest.fixture
def sample_stats() -> StatsSummary:
    return StatsSummary(
        series_name='up{instance="web:9090",job="webapp"}',
        count=5,
        min=0.0,
        max=1.0,
        mean=0.8,
        median=1.0,
        stdev=0.4,
        p95=1.0,
        p99=1.0,
    )


@pytest.fixture
def sample_downsampled() -> list[DownsampledPoint]:
    return [
        DownsampledPoint(1000.0, 1120.0, 0.67, 3),
        DownsampledPoint(1120.0, 1240.0, 1.0, 2),
    ]


@pytest.fixture
def sample_csv_content() -> str:
    return (
        'timestamp,up{instance="db:9090",job="database"},'
        'up{instance="web:9090",job="webapp"}\r\n'
        "1970-01-01T00:16:40Z,0.0,1.0\r\n"
        "1970-01-01T00:17:40Z,1.0,1.0\r\n"
        "1970-01-01T00:18:40Z,1.0,0.0\r\n"
        "1970-01-01T00:19:40Z,0.0,1.0\r\n"
        "1970-01-01T00:20:40Z,1.0,1.0\r\n"
    )


@pytest.fixture
def sample_metrics() -> list[MetricInfo]:
    return [
        MetricInfo(
            "go_gc_duration_seconds", "summary", "A summary of the GC invocation durations."
        ),
        MetricInfo("http_requests_total", "counter", "Total number of HTTP requests."),
        MetricInfo("up", "gauge", "Whether the target is up."),
    ]


PROMETHEUS_METADATA_RESPONSE: dict = {
    "status": "success",
    "data": {
        "go_gc_duration_seconds": [
            {"type": "summary", "help": "A summary of the GC invocation durations.", "unit": ""}
        ],
        "http_requests_total": [
            {"type": "counter", "help": "Total number of HTTP requests.", "unit": ""},
            {"type": "counter", "help": "Total number of HTTP requests.", "unit": ""},
        ],
        "up": [{"type": "gauge", "help": "Whether the target is up.", "unit": ""}],
    },
}


PROMETHEUS_SERIES_RESPONSE: dict = {
    "status": "success",
    "data": [
        {"__name__": "up", "instance": "web:9090", "job": "webapp"},
        {"__name__": "up", "instance": "db:9090", "job": "database"},
    ],
}


@pytest.fixture
def sample_labels() -> list[LabelInfo]:
    return [
        LabelInfo("instance", ["db:9090", "web:9090"]),
        LabelInfo("job", ["database", "webapp"]),
    ]


PROMETHEUS_RANGE_RESPONSE: dict = {
    "status": "success",
    "data": {
        "resultType": "matrix",
        "result": [
            {
                "metric": {"__name__": "up", "instance": "web:9090", "job": "webapp"},
                "values": [
                    [1000.0, "1"],
                    [1060.0, "1"],
                    [1120.0, "0"],
                    [1180.0, "1"],
                    [1240.0, "1"],
                ],
            },
            {
                "metric": {"__name__": "up", "instance": "db:9090", "job": "database"},
                "values": [
                    [1000.0, "0"],
                    [1060.0, "1"],
                    [1120.0, "1"],
                    [1180.0, "0"],
                    [1240.0, "1"],
                ],
            },
        ],
    },
}
