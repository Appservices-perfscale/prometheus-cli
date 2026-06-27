import pytest

from prometheus_cli.correlation import cross_correlate, pearson


class TestPearson:
    def test_perfect_positive(self) -> None:
        x = [1.0, 2.0, 3.0, 4.0, 5.0]
        y = [2.0, 4.0, 6.0, 8.0, 10.0]
        r, p = pearson(x, y)
        assert r == pytest.approx(1.0, abs=1e-10)
        assert p < 0.01

    def test_perfect_negative(self) -> None:
        x = [1.0, 2.0, 3.0, 4.0, 5.0]
        y = [10.0, 8.0, 6.0, 4.0, 2.0]
        r, p = pearson(x, y)
        assert r == pytest.approx(-1.0, abs=1e-10)

    def test_uncorrelated(self) -> None:
        x = [1.0, 2.0, 3.0, 4.0, 5.0]
        y = [3.0, 1.0, 4.0, 2.0, 5.0]
        r, _ = pearson(x, y)
        assert abs(r) < 0.8

    def test_insufficient_points(self) -> None:
        with pytest.raises(ValueError):
            pearson([1.0], [2.0])

    def test_constant_series(self) -> None:
        x = [5.0, 5.0, 5.0, 5.0]
        y = [1.0, 2.0, 3.0, 4.0]
        r, p = pearson(x, y)
        assert r == 0.0
        assert p == 1.0


class TestCrossCorrelate:
    def test_no_lag(self) -> None:
        x = [1.0, 4.0, 2.0, 8.0, 5.0, 3.0, 9.0, 6.0]
        y = [1.0, 4.0, 2.0, 8.0, 5.0, 3.0, 9.0, 6.0]
        lag, coeff = cross_correlate(x, y, max_lag=2)
        assert lag == 0
        assert coeff == pytest.approx(1.0, abs=0.01)

    def test_known_lag(self) -> None:
        signal = [1.0, 4.0, 2.0, 8.0, 5.0, 3.0, 9.0, 6.0]
        x = [0.0, 0.0] + signal
        y = signal + [0.0, 0.0]
        lag, coeff = cross_correlate(x, y, max_lag=3)
        assert abs(lag) == 2
        assert coeff > 0.5

    def test_max_lag_boundary(self) -> None:
        x = [1.0, 4.0, 2.0, 8.0, 5.0]
        y = [1.0, 4.0, 2.0, 8.0, 5.0]
        lag, coeff = cross_correlate(x, y, max_lag=1)
        assert abs(lag) <= 1
