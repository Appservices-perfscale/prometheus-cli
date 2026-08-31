import csv
import tempfile
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

import pytest


def _args(with_values: bool, csv_path: str | None = None) -> Namespace:
    return Namespace(
        url="http://localhost:9090",
        token=None,
        metric="up",
        csv_path=csv_path,
        with_values=with_values,
    )


class TestRunLabels:
    def test_success_prints_output(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.labels import run_labels

        labels = ["instance", "job"]
        args = _args(with_values=False)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch("prometheus_cli.labels.fetch_label_names", return_value=labels):
                run_labels(args)

        captured = capsys.readouterr()
        assert "metric: up" in captured.out
        assert "instance" in captured.out
        assert "job" in captured.out

    def test_with_values_prints_table(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.labels import run_labels

        label_values = {
            "instance": ["db:9090", "web:9090"],
            "job": ["database", "webapp"],
        }
        args = _args(with_values=True)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch("prometheus_cli.labels.fetch_label_values", return_value=label_values):
                run_labels(args)

        captured = capsys.readouterr()
        assert "metric: up" in captured.out
        assert "instance" in captured.out
        assert "db:9090, web:9090" in captured.out

    def test_connection_error_exits(self) -> None:
        from prometheus_cli.labels import run_labels

        args = _args(with_values=False)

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

        args = _args(with_values=False)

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

        args = _args(with_values=False, csv_path=csv_path)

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

        args = _args(with_values=False, csv_path=csv_path)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch("prometheus_cli.labels.fetch_label_names", return_value=labels):
                run_labels(args)

        with open(csv_path, newline="") as f:
            reader = csv.reader(f)
            header = next(reader)

        assert header == ["label"]

        Path(csv_path).unlink()

    def test_with_values_csv_export(self, capsys: pytest.CaptureFixture[str]) -> None:
        from prometheus_cli.labels import run_labels

        label_values = {
            "instance": ["db:9090", "web:9090"],
            "job": ["database", "webapp"],
        }

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            csv_path = f.name

        args = _args(with_values=True, csv_path=csv_path)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch("prometheus_cli.labels.fetch_label_values", return_value=label_values):
                run_labels(args)

        captured = capsys.readouterr()
        assert f"csv: {csv_path}" in captured.out

        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 2
        assert rows[0]["label"] == "instance"
        assert rows[0]["count"] == "2"
        assert rows[0]["values"] == "db:9090, web:9090"
        assert rows[1]["label"] == "job"

        Path(csv_path).unlink()

    def test_with_values_csv_columns(self) -> None:
        from prometheus_cli.labels import run_labels

        label_values = {"job": ["database"]}

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            csv_path = f.name

        args = _args(with_values=True, csv_path=csv_path)

        with patch("prometheus_cli.labels.resolve_token", return_value=None):
            with patch("prometheus_cli.labels.fetch_label_values", return_value=label_values):
                run_labels(args)

        with open(csv_path, newline="") as f:
            reader = csv.reader(f)
            header = next(reader)

        assert header == ["label", "count", "values"]

        Path(csv_path).unlink()
