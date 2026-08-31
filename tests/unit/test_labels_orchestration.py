import csv
import tempfile
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

import pytest


class TestRunLabels:
    def test_success_prints_output(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.labels import run_labels

        labels = ["instance", "job"]
        args = Namespace(url="http://localhost:9090", token=None, metric="up", csv_path=None)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch("prometheus_cli.labels.fetch_label_names", return_value=labels):
                run_labels(args)

        captured = capsys.readouterr()
        assert "metric: up" in captured.out
        assert "instance" in captured.out
        assert "job" in captured.out

    def test_connection_error_exits(self) -> None:
        from prometheus_cli.labels import run_labels

        args = Namespace(url="http://localhost:9090", token=None, metric="up", csv_path=None)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch(
                "prometheus_cli.labels.fetch_label_names",
                side_effect=Exception("Connection refused"),
            ):
                with pytest.raises(SystemExit) as exc_info:
                    run_labels(args)
                assert exc_info.value.code == 1

    def test_connection_error_message(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.labels import run_labels

        args = Namespace(url="http://localhost:9090", token=None, metric="up", csv_path=None)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch(
                "prometheus_cli.labels.fetch_label_names",
                side_effect=Exception("Connection refused"),
            ):
                with pytest.raises(SystemExit):
                    run_labels(args)

        captured = capsys.readouterr()
        assert "Error:" in captured.err
        assert "Connection refused" in captured.err

    def test_csv_export(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.labels import run_labels

        labels = ["instance", "job"]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            csv_path = f.name

        args = Namespace(url="http://localhost:9090", token=None, metric="up", csv_path=csv_path)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch("prometheus_cli.labels.fetch_label_names", return_value=labels):
                run_labels(args)

        captured = capsys.readouterr()
        assert f"csv: {csv_path}" in captured.out

        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 2
        assert rows[0]["label"] == "instance"
        assert rows[1]["label"] == "job"

        Path(csv_path).unlink()

    def test_csv_columns(self) -> None:
        from prometheus_cli.labels import run_labels

        labels = ["job"]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            csv_path = f.name

        args = Namespace(url="http://localhost:9090", token=None, metric="up", csv_path=csv_path)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch("prometheus_cli.labels.fetch_label_names", return_value=labels):
                run_labels(args)

        with open(csv_path, newline="") as f:
            reader = csv.reader(f)
            header = next(reader)

        assert header == ["label"]

        Path(csv_path).unlink()
