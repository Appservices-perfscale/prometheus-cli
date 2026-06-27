import tempfile

from prometheus_cli.cli import main
from prometheus_cli.csv_io import write_csv
from prometheus_cli.types import QueryResult, TimeSeries


def _create_test_csv() -> str:
    ts = TimeSeries(
        "cpu",
        {"host": "a"},
        [float(i * 60) for i in range(10)],
        [float(i) for i in range(10)],
    )
    qr = QueryResult("cpu", 0.0, 540.0, 60.0, [ts])
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
        path = f.name
    write_csv(qr, path)
    return path


class TestAnalyzeCmd:
    def test_basic_stats(self) -> None:
        path = _create_test_csv()
        main(["analyze", path])

    def test_with_downsample(self) -> None:
        path = _create_test_csv()
        main(["analyze", path, "--downsample", "5m"])

    def test_multi_column(self) -> None:
        ts_a = TimeSeries("cpu", {"host": "a"}, [0.0, 60.0, 120.0], [1.0, 2.0, 3.0])
        ts_b = TimeSeries("mem", {"host": "a"}, [0.0, 60.0, 120.0], [10.0, 20.0, 30.0])
        qr = QueryResult("test", 0.0, 120.0, 60.0, [ts_a, ts_b])
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            path = f.name
        write_csv(qr, path)
        main(["analyze", path])
