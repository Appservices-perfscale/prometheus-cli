import pytest

from prometheus_cli.types import (
    CorrelationResult,
    DownsampledPoint,
    MetricInfo,
    QueryResult,
    StatsSummary,
    TimeSeries,
)


class TestTimeSeries:
    def test_valid_creation(self) -> None:
        ts = TimeSeries("up", {"instance": "web:9090"}, [1.0, 2.0], [1.0, 0.0])
        assert ts.metric_name == "up"
        assert ts.values == [1.0, 0.0]

    def test_mismatched_lengths_raises(self) -> None:
        with pytest.raises(ValueError, match="equal length"):
            TimeSeries("up", {}, [1.0, 2.0], [1.0])

    def test_column_header_with_labels(self) -> None:
        ts = TimeSeries("up", {"job": "webapp", "instance": "web:9090"}, [], [])
        assert ts.column_header == 'up{instance="web:9090",job="webapp"}'

    def test_column_header_no_labels(self) -> None:
        ts = TimeSeries("up", {}, [], [])
        assert ts.column_header == "up"

    def test_column_header_query_fallback_with_labels(self) -> None:
        ts = TimeSeries("avg(rate(http_total[5m]))", {"job": "web"}, [], [])
        assert ts.column_header == '{job="web"}'

    def test_column_header_query_fallback_no_labels(self) -> None:
        ts = TimeSeries("count(up)", {}, [], [])
        assert ts.column_header == "count(up)"

    def test_empty_series(self) -> None:
        ts = TimeSeries("up", {}, [], [])
        assert len(ts.timestamps) == 0


class TestQueryResult:
    def test_valid_creation(self) -> None:
        qr = QueryResult("up", 100.0, 200.0, 15.0)
        assert qr.query == "up"

    def test_start_after_end_raises(self) -> None:
        with pytest.raises(ValueError, match="start must be <= end"):
            QueryResult("up", 200.0, 100.0, 15.0)

    def test_zero_step_raises(self) -> None:
        with pytest.raises(ValueError, match="step must be > 0"):
            QueryResult("up", 100.0, 200.0, 0.0)

    def test_negative_step_raises(self) -> None:
        with pytest.raises(ValueError, match="step must be > 0"):
            QueryResult("up", 100.0, 200.0, -1.0)


class TestStatsSummary:
    def test_valid_creation(self) -> None:
        ss = StatsSummary("up", 100, 0.0, 1.0, 0.5, 0.5, 0.1, 0.9, 0.99)
        assert ss.count == 100

    def test_zero_count_raises(self) -> None:
        with pytest.raises(ValueError, match="count must be > 0"):
            StatsSummary("up", 0, 0.0, 1.0, 0.5, 0.5, 0.1, 0.9, 0.99)


class TestCorrelationResult:
    def test_valid_creation(self) -> None:
        cr = CorrelationResult("a", "b", 0.85, 0.001, 100)
        assert cr.coefficient == 0.85

    def test_coefficient_out_of_range_raises(self) -> None:
        with pytest.raises(ValueError, match="coefficient"):
            CorrelationResult("a", "b", 1.5, 0.001, 100)

    def test_negative_coefficient_valid(self) -> None:
        cr = CorrelationResult("a", "b", -1.0, 0.001, 100)
        assert cr.coefficient == -1.0

    def test_pvalue_out_of_range_raises(self) -> None:
        with pytest.raises(ValueError, match="p_value"):
            CorrelationResult("a", "b", 0.5, -0.1, 100)

    def test_with_lag(self) -> None:
        cr = CorrelationResult("a", "b", 0.85, 0.001, 100, 5, 300.0, 0.92)
        assert cr.lag_offset == 5
        assert cr.lag_seconds == 300.0


class TestDownsampledPoint:
    def test_valid_creation(self) -> None:
        dp = DownsampledPoint(100.0, 200.0, 0.5, 10)
        assert dp.mean == 0.5


class TestMetricInfo:
    def test_valid_creation(self) -> None:
        mi = MetricInfo("http_requests_total", "counter", "Total HTTP requests.")
        assert mi.name == "http_requests_total"
        assert mi.type == "counter"
        assert mi.help == "Total HTTP requests."

    def test_empty_help(self) -> None:
        mi = MetricInfo("up", "gauge", "")
        assert mi.help == ""

    def test_unknown_type(self) -> None:
        mi = MetricInfo("custom_metric", "unknown", "Some metric")
        assert mi.type == "unknown"

    def test_frozen(self) -> None:
        mi = MetricInfo("up", "gauge", "Up status")
        with pytest.raises(AttributeError):
            mi.name = "down"  # type: ignore[misc]
