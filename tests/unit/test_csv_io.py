import tempfile

import pytest

from prometheus_cli.csv_io import read_csv, write_csv
from prometheus_cli.types import QueryResult, TimeSeries


class TestWriteCsv:
    def test_single_series(self) -> None:
        ts = TimeSeries("up", {"instance": "web:9090"}, [1000.0, 1060.0], [1.0, 0.0])
        qr = QueryResult("up", 1000.0, 1060.0, 60.0, [ts])
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="r") as f:
            path = f.name
        write_csv(qr, path)
        columns, data = read_csv(path)
        assert 'up{instance="web:9090"}' in columns
        assert len(data) == 2

    def test_multi_series(self, sample_query_result: QueryResult) -> None:
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="r") as f:
            path = f.name
        write_csv(sample_query_result, path)
        columns, data = read_csv(path)
        assert len(data) == 5
        assert 'up{instance="web:9090",job="webapp"}' in columns
        assert 'up{instance="db:9090",job="database"}' in columns


class TestReadCsv:
    def test_round_trip(self, sample_query_result: QueryResult) -> None:
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="r") as f:
            path = f.name
        write_csv(sample_query_result, path)
        columns, data = read_csv(path)
        assert "timestamp" not in columns
        assert len(columns) >= 2
        assert len(data) == 5

    def test_read_values(self) -> None:
        content = (
            "timestamp,metric_a,metric_b\n"
            "1970-01-01T00:16:40Z,1.0,2.0\n"
            "1970-01-01T00:17:40Z,3.0,4.0\n"
        )
        with tempfile.NamedTemporaryFile(
            suffix=".csv", delete=False, mode="w", newline=""
        ) as f:
            f.write(content)
            path = f.name
        columns, data = read_csv(path)
        assert columns == ["metric_a", "metric_b"]
        assert data[0] == {"timestamp": 1000.0, "metric_a": 1.0, "metric_b": 2.0}

    def test_nonexistent_file_raises(self) -> None:
        with pytest.raises(FileNotFoundError):
            read_csv("/nonexistent/path.csv")
