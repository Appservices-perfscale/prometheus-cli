import csv
import tempfile
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

import pytest

from prometheus_cli.types import MetricInfo


class TestRunMetrics:
    def test_success_prints_output(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.metrics import run_metrics

        metrics = [
            MetricInfo("up", "gauge", "Whether the target is up."),
        ]
        args = Namespace(url="http://localhost:9090", token=None, filter=None, csv_path=None)

        with patch("prometheus_cli.metrics.resolve_token", return_value=None):
            with patch("prometheus_cli.metrics.fetch_metadata", return_value=metrics):
                run_metrics(args)

        captured = capsys.readouterr()
        assert "up" in captured.out
        assert "gauge" in captured.out

    def test_connection_error_exits(self) -> None:
        from prometheus_cli.metrics import run_metrics

        args = Namespace(url="http://localhost:9090", token=None, filter=None, csv_path=None)

        with patch("prometheus_cli.metrics.resolve_token", return_value=None):
            with patch(
                "prometheus_cli.metrics.fetch_metadata",
                side_effect=Exception("Connection refused"),
            ):
                with pytest.raises(SystemExit) as exc_info:
                    run_metrics(args)
                assert exc_info.value.code == 1

    def test_connection_error_message(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.metrics import run_metrics

        args = Namespace(url="http://localhost:9090", token=None, filter=None, csv_path=None)

        with patch("prometheus_cli.metrics.resolve_token", return_value=None):
            with patch(
                "prometheus_cli.metrics.fetch_metadata",
                side_effect=Exception("Connection refused"),
            ):
                with pytest.raises(SystemExit):
                    run_metrics(args)

        captured = capsys.readouterr()
        assert "Error:" in captured.err
        assert "Connection refused" in captured.err

    def test_filter_applies(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.metrics import run_metrics

        metrics = [
            MetricInfo("http_requests_total", "counter", "Total HTTP requests."),
            MetricInfo("up", "gauge", "Whether the target is up."),
        ]
        args = Namespace(url="http://localhost:9090", token=None, filter="http", csv_path=None)

        with patch("prometheus_cli.metrics.resolve_token", return_value=None):
            with patch("prometheus_cli.metrics.fetch_metadata", return_value=metrics):
                run_metrics(args)

        captured = capsys.readouterr()
        assert "http_requests_total" in captured.out
        assert (
            "up" not in captured.out.split("url:")[1].split("total:")[0]
            or "total: 1" in captured.out
        )

    def test_filter_no_matches(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.metrics import run_metrics

        metrics = [
            MetricInfo("up", "gauge", "Whether the target is up."),
        ]
        args = Namespace(
            url="http://localhost:9090", token=None, filter="nonexistent", csv_path=None
        )

        with patch("prometheus_cli.metrics.resolve_token", return_value=None):
            with patch("prometheus_cli.metrics.fetch_metadata", return_value=metrics):
                run_metrics(args)

        captured = capsys.readouterr()
        assert "No metrics found" in captured.out

    def test_csv_export(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.metrics import run_metrics

        metrics = [
            MetricInfo("http_requests_total", "counter", "Total HTTP requests."),
            MetricInfo("up", "gauge", "Whether the target is up."),
        ]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            csv_path = f.name

        args = Namespace(url="http://localhost:9090", token=None, filter=None, csv_path=csv_path)

        with patch("prometheus_cli.metrics.resolve_token", return_value=None):
            with patch("prometheus_cli.metrics.fetch_metadata", return_value=metrics):
                run_metrics(args)

        captured = capsys.readouterr()
        assert f"csv: {csv_path}" in captured.out

        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 2
        assert rows[0]["name"] == "http_requests_total"
        assert rows[0]["type"] == "counter"
        assert rows[0]["help"] == "Total HTTP requests."
        assert rows[1]["name"] == "up"

        Path(csv_path).unlink()

    def test_csv_columns(self) -> None:
        from prometheus_cli.metrics import run_metrics

        metrics = [MetricInfo("up", "gauge", "Up status")]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            csv_path = f.name

        args = Namespace(url="http://localhost:9090", token=None, filter=None, csv_path=csv_path)

        with patch("prometheus_cli.metrics.resolve_token", return_value=None):
            with patch("prometheus_cli.metrics.fetch_metadata", return_value=metrics):
                run_metrics(args)

        with open(csv_path, newline="") as f:
            reader = csv.reader(f)
            header = next(reader)

        assert header == ["name", "type", "help"]

        Path(csv_path).unlink()
