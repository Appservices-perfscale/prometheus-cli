import pytest

from prometheus_cli.downsample import auto_bucket_seconds, downsample


class TestDownsample:
    def test_basic_bucketing(self) -> None:
        timestamps = [0.0, 60.0, 120.0, 180.0, 240.0, 300.0]
        values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        result = downsample(timestamps, values, bucket_seconds=180.0)
        assert len(result) == 2
        assert result[0].count == 3
        assert result[0].mean == pytest.approx(2.0)
        assert result[1].count == 3
        assert result[1].mean == pytest.approx(5.0)

    def test_single_point(self) -> None:
        result = downsample([100.0], [5.0], bucket_seconds=60.0)
        assert len(result) == 1
        assert result[0].mean == 5.0
        assert result[0].count == 1

    def test_empty_input(self) -> None:
        result = downsample([], [], bucket_seconds=60.0)
        assert result == []

    def test_all_in_one_bucket(self) -> None:
        timestamps = [10.0, 20.0, 30.0]
        values = [3.0, 6.0, 9.0]
        result = downsample(timestamps, values, bucket_seconds=3600.0)
        assert len(result) == 1
        assert result[0].mean == pytest.approx(6.0)
        assert result[0].count == 3

    def test_bucket_boundaries(self) -> None:
        result = downsample([0.0, 60.0], [1.0, 2.0], bucket_seconds=60.0)
        assert len(result) == 2


class TestAutoBucketSeconds:
    def test_under_1h(self) -> None:
        assert auto_bucket_seconds(0.0, 1800.0) == 60.0

    def test_1h_to_6h(self) -> None:
        assert auto_bucket_seconds(0.0, 3600.0) == 300.0

    def test_6h_to_24h(self) -> None:
        assert auto_bucket_seconds(0.0, 43200.0) == 900.0

    def test_1d_to_7d(self) -> None:
        assert auto_bucket_seconds(0.0, 86400.0) == 3600.0

    def test_over_7d(self) -> None:
        assert auto_bucket_seconds(0.0, 700000.0) == 21600.0
