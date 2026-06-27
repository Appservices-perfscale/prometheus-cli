from prometheus_cli.formatting import (
    format_correlation,
    format_downsampled,
    format_stats,
)
from prometheus_cli.types import (
    CorrelationResult,
    DownsampledPoint,
    StatsSummary,
)


class TestFormatStats:
    def test_single_series(self, sample_stats: StatsSummary) -> None:
        output = format_stats([sample_stats])
        assert 'series: up{instance="web:9090",job="webapp"}' in output
        assert "  min: 0.0" in output
        assert "  max: 1.0" in output
        assert "  mean: 0.8" in output
        assert "  median: 1.0" in output
        assert "  stdev: 0.4" in output
        assert "  p95: 1.0" in output
        assert "  p99: 1.0" in output
        assert "  count: 5" in output

    def test_multiple_series(self) -> None:
        stats = [
            StatsSummary("series_a", 10, 0.0, 1.0, 0.5, 0.5, 0.1, 0.9, 0.95),
            StatsSummary("series_b", 20, 1.0, 5.0, 3.0, 3.0, 1.0, 4.5, 4.9),
        ]
        output = format_stats(stats)
        assert "series: series_a" in output
        assert "series: series_b" in output

    def test_empty_list(self) -> None:
        assert format_stats([]) == ""


class TestFormatDownsampled:
    def test_single_series(self, sample_downsampled: list[DownsampledPoint]) -> None:
        output = format_downsampled("test_series", sample_downsampled)
        assert "series: test_series" in output
        assert "  bucket:" in output
        assert "  mean:" in output
        assert "  count:" in output

    def test_empty_buckets(self) -> None:
        output = format_downsampled("test", [])
        assert "series: test" in output


class TestFormatCorrelation:
    def test_basic(self) -> None:
        cr = CorrelationResult("a", "b", 0.847, 0.00001, 1440)
        output = format_correlation(cr)
        assert "series_a: a" in output
        assert "series_b: b" in output
        assert "coefficient: 0.847" in output
        assert "p_value: 1e-05" in output
        assert "n_points: 1440" in output
        assert "lag_offset" not in output

    def test_with_lag(self) -> None:
        cr = CorrelationResult("a", "b", 0.847, 0.00001, 1440, 5, 300.0, 0.923)
        output = format_correlation(cr)
        assert "lag_offset: 5" in output
        assert "lag_seconds: 300.0" in output
        assert "lag_coefficient: 0.923" in output
