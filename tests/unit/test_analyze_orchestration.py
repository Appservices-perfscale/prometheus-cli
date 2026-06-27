import argparse
import tempfile

import pytest

from prometheus_cli.analyze import run_analyze
from prometheus_cli.csv_io import write_csv
from prometheus_cli.types import QueryResult, TimeSeries


def _make_csv() -> str:
    ts = TimeSeries("cpu", {"host": "a"}, [0.0, 60.0, 120.0], [1.0, 2.0, 3.0])
    qr = QueryResult("cpu", 0.0, 120.0, 60.0, [ts])
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
        path = f.name
    write_csv(qr, path)
    return path


class TestRunAnalyzeOrchestration:
    def test_nonexistent_file_raises(self) -> None:
        args = argparse.Namespace(file="/nonexistent/file.csv", downsample=None)
        with pytest.raises(FileNotFoundError):
            run_analyze(args)

    def test_stats_output(self, capsys: pytest.CaptureFixture[str]) -> None:
        path = _make_csv()
        args = argparse.Namespace(file=path, downsample=None)
        run_analyze(args)
        captured = capsys.readouterr()
        assert "min:" in captured.out
        assert "max:" in captured.out
        assert "mean:" in captured.out

    def test_downsample_output(self, capsys: pytest.CaptureFixture[str]) -> None:
        path = _make_csv()
        args = argparse.Namespace(file=path, downsample="2m")
        run_analyze(args)
        captured = capsys.readouterr()
        assert "bucket:" in captured.out
