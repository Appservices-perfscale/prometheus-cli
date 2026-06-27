import argparse
import tempfile

import pytest

from prometheus_cli.correlate import run_correlate
from prometheus_cli.csv_io import write_csv
from prometheus_cli.types import QueryResult, TimeSeries


def _make_csv(metric: str, values: list[float]) -> str:
    ts = TimeSeries(
        metric,
        {"host": "a"},
        [float(i * 60) for i in range(len(values))],
        values,
    )
    qr = QueryResult(metric, 0.0, float((len(values) - 1) * 60), 60.0, [ts])
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
        path = f.name
    write_csv(qr, path)
    return path


class TestRunCorrelateOrchestration:
    def test_nonexistent_file_raises(self) -> None:
        args = argparse.Namespace(
            file1="/nonexistent/a.csv", file2="/nonexistent/b.csv", column=None, lag=False
        )
        with pytest.raises(FileNotFoundError):
            run_correlate(args)

    def test_insufficient_data_exits(self) -> None:
        path_a = _make_csv("cpu", [1.0, 2.0])
        path_b = _make_csv("mem", [3.0, 4.0])
        args = argparse.Namespace(file1=path_a, file2=path_b, column=None, lag=False)
        with pytest.raises(SystemExit, match="1"):
            run_correlate(args)

    def test_correlated_output(self, capsys: pytest.CaptureFixture[str]) -> None:
        path_a = _make_csv("cpu", [float(i) for i in range(10)])
        path_b = _make_csv("mem", [float(i * 2) for i in range(10)])
        args = argparse.Namespace(file1=path_a, file2=path_b, column=None, lag=False)
        run_correlate(args)
        captured = capsys.readouterr()
        assert "coefficient:" in captured.out
        assert "p_value:" in captured.out

    def test_lag_output(self, capsys: pytest.CaptureFixture[str]) -> None:
        path_a = _make_csv("cpu", [float(i) for i in range(10)])
        path_b = _make_csv("mem", [float(i * 2) for i in range(10)])
        args = argparse.Namespace(file1=path_a, file2=path_b, column=None, lag=True)
        run_correlate(args)
        captured = capsys.readouterr()
        assert "lag_offset:" in captured.out

    def test_empty_csv_exits(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w") as f:
            f.write("timestamp\n")
            path = f.name
        args = argparse.Namespace(file1=path, file2=path, column=None, lag=False)
        with pytest.raises(SystemExit, match="1"):
            run_correlate(args)
