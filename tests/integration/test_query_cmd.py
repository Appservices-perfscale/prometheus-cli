import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

from prometheus_cli.cli import main
from tests.conftest import PROMETHEUS_RANGE_RESPONSE


def _mock_response() -> MagicMock:
    mock = MagicMock()
    mock.status_code = 200
    mock.json.return_value = PROMETHEUS_RANGE_RESPONSE
    return mock


class TestQueryCmd:
    def test_csv_output(self, capsys: object) -> None:
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            csv_path = f.name

        with patch("requests.get", return_value=_mock_response()):
            main(
                [
                    "query",
                    "--url",
                    "http://prom:9090",
                    "--query",
                    "up",
                    "--start",
                    "1970-01-01T00:16:40Z",
                    "--end",
                    "1970-01-01T00:20:40Z",
                    "--csv",
                    csv_path,
                ]
            )

        content = Path(csv_path).read_text()
        assert "timestamp" in content
        assert len(content.strip().split("\n")) > 1

    def test_graph_output(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            graph_path = f.name

        with patch("requests.get", return_value=_mock_response()):
            main(
                [
                    "query",
                    "--url",
                    "http://prom:9090",
                    "--query",
                    "up",
                    "--start",
                    "1970-01-01T00:16:40Z",
                    "--end",
                    "1970-01-01T00:20:40Z",
                    "--graph",
                    graph_path,
                ]
            )

        assert Path(graph_path).stat().st_size > 0

    def test_stdout_only(self, capsys: object) -> None:
        with patch("requests.get", return_value=_mock_response()):
            main(
                [
                    "query",
                    "--url",
                    "http://prom:9090",
                    "--query",
                    "up",
                    "--start",
                    "1970-01-01T00:16:40Z",
                    "--end",
                    "1970-01-01T00:20:40Z",
                ]
            )

        # just verify no crash — stdout has downsampled output

    def test_downsample_flag(self, capsys: object) -> None:
        with patch("requests.get", return_value=_mock_response()):
            main(
                [
                    "query",
                    "--url",
                    "http://prom:9090",
                    "--query",
                    "up",
                    "--start",
                    "1970-01-01T00:16:40Z",
                    "--end",
                    "1970-01-01T00:20:40Z",
                    "--downsample",
                    "2m",
                ]
            )

    def test_interval_flag(self) -> None:
        with patch("requests.get", return_value=_mock_response()):
            with patch("prometheus_cli.query._now_timestamp", return_value=1240.0):
                main(
                    [
                        "query",
                        "--url",
                        "http://prom:9090",
                        "--query",
                        "up",
                        "--interval",
                        "4m",
                    ]
                )

    def test_file_query(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("up\n")
            query_file = f.name

        with patch("requests.get", return_value=_mock_response()):
            main(
                [
                    "query",
                    "--url",
                    "http://prom:9090",
                    "--query",
                    f"@{query_file}",
                    "--start",
                    "1970-01-01T00:16:40Z",
                    "--end",
                    "1970-01-01T00:20:40Z",
                ]
            )
