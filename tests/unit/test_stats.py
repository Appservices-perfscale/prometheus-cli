import pytest

from prometheus_cli.stats import compute_stats


class TestComputeStats:
    def test_basic(self) -> None:
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = compute_stats("test", values)
        assert result.series_name == "test"
        assert result.count == 5
        assert result.min == 1.0
        assert result.max == 5.0
        assert result.mean == pytest.approx(3.0)
        assert result.median == pytest.approx(3.0)

    def test_single_value(self) -> None:
        result = compute_stats("single", [42.0])
        assert result.count == 1
        assert result.min == 42.0
        assert result.max == 42.0
        assert result.mean == 42.0
        assert result.stdev == 0.0

    def test_all_same(self) -> None:
        result = compute_stats("same", [5.0, 5.0, 5.0, 5.0])
        assert result.stdev == 0.0
        assert result.mean == 5.0
        assert result.p95 == 5.0

    def test_empty_raises(self) -> None:
        with pytest.raises(ValueError):
            compute_stats("empty", [])

    def test_percentiles(self) -> None:
        values = list(range(100))
        result = compute_stats("pct", [float(v) for v in values])
        assert result.p95 == pytest.approx(94.05, abs=1.0)
        assert result.p99 == pytest.approx(98.01, abs=1.0)

    def test_stdev(self) -> None:
        values = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
        result = compute_stats("stdev", values)
        assert result.stdev == pytest.approx(2.0, abs=0.1)
