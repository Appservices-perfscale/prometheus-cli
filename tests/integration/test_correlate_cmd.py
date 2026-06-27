import tempfile

from prometheus_cli.cli import main
from prometheus_cli.csv_io import write_csv
from prometheus_cli.types import QueryResult, TimeSeries


def _create_correlated_csvs() -> tuple[str, str]:
    ts_a = TimeSeries(
        "cpu",
        {"host": "a"},
        [float(i * 60) for i in range(20)],
        [float(i) for i in range(20)],
    )
    ts_b = TimeSeries(
        "mem",
        {"host": "a"},
        [float(i * 60) for i in range(20)],
        [float(i * 2) for i in range(20)],
    )
    qr_a = QueryResult("cpu", 0.0, 1140.0, 60.0, [ts_a])
    qr_b = QueryResult("mem", 0.0, 1140.0, 60.0, [ts_b])

    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
        path_a = f.name
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
        path_b = f.name
    write_csv(qr_a, path_a)
    write_csv(qr_b, path_b)
    return path_a, path_b


class TestCorrelateCmd:
    def test_basic(self) -> None:
        path_a, path_b = _create_correlated_csvs()
        main(["correlate", path_a, path_b])

    def test_with_lag(self) -> None:
        path_a, path_b = _create_correlated_csvs()
        main(["correlate", path_a, path_b, "--lag"])

    def test_column_flag(self) -> None:
        ts_a = TimeSeries("cpu", {"host": "a"}, [0.0, 60.0, 120.0], [1.0, 2.0, 3.0])
        ts_b = TimeSeries("extra", {}, [0.0, 60.0, 120.0], [10.0, 20.0, 30.0])
        qr = QueryResult("test", 0.0, 120.0, 60.0, [ts_a, ts_b])

        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            path = f.name
        write_csv(qr, path)
        main(["correlate", path, path, "--column", 'cpu{host="a"}'])
