import pytest

from prometheus_cli.alignment import align_by_timestamp, min_step


class TestMinStep:
    def test_regular(self) -> None:
        assert min_step([0.0, 60.0, 120.0]) == 60.0

    def test_irregular(self) -> None:
        assert min_step([0.0, 30.0, 120.0]) == 30.0

    def test_single_point(self) -> None:
        assert min_step([100.0]) is None

    def test_empty(self) -> None:
        assert min_step([]) is None


class TestAlignByTimestamp:
    def test_exact_overlap(self) -> None:
        data_a = [
            {"timestamp": 0.0, "val": 1.0},
            {"timestamp": 60.0, "val": 2.0},
            {"timestamp": 120.0, "val": 3.0},
        ]
        data_b = [
            {"timestamp": 0.0, "val": 10.0},
            {"timestamp": 60.0, "val": 20.0},
            {"timestamp": 120.0, "val": 30.0},
        ]
        va, vb = align_by_timestamp(data_a, data_b, "val", "val")
        assert va == [1.0, 2.0, 3.0]
        assert vb == [10.0, 20.0, 30.0]

    def test_partial_overlap(self) -> None:
        data_a = [
            {"timestamp": 0.0, "val": 1.0},
            {"timestamp": 60.0, "val": 2.0},
            {"timestamp": 120.0, "val": 3.0},
        ]
        data_b = [
            {"timestamp": 60.0, "val": 20.0},
            {"timestamp": 120.0, "val": 30.0},
            {"timestamp": 180.0, "val": 40.0},
        ]
        va, vb = align_by_timestamp(data_a, data_b, "val", "val")
        assert va == [2.0, 3.0]
        assert vb == [20.0, 30.0]

    def test_no_overlap_interpolates(self) -> None:
        data_a = [
            {"timestamp": 0.0, "val": 1.0},
            {"timestamp": 60.0, "val": 2.0},
            {"timestamp": 120.0, "val": 3.0},
        ]
        data_b = [
            {"timestamp": 30.0, "val": 10.0},
            {"timestamp": 90.0, "val": 20.0},
            {"timestamp": 150.0, "val": 30.0},
        ]
        va, vb = align_by_timestamp(data_a, data_b, "val", "val")
        assert len(va) > 0
        assert len(va) == len(vb)

    def test_no_overlap_no_range(self) -> None:
        data_a = [{"timestamp": 0.0, "val": 1.0}]
        data_b = [{"timestamp": 1000.0, "val": 2.0}]
        va, vb = align_by_timestamp(data_a, data_b, "val", "val")
        assert va == []
        assert vb == []

    def test_missing_column(self) -> None:
        data_a = [{"timestamp": 0.0, "other": 1.0}]
        data_b = [{"timestamp": 0.0, "val": 2.0}]
        va, vb = align_by_timestamp(data_a, data_b, "val", "val")
        assert va == []
        assert vb == []
