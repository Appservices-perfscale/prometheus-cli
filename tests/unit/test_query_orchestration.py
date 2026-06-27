import argparse
from unittest.mock import MagicMock, patch

import pytest

from prometheus_cli.query import run_query
from tests.conftest import PROMETHEUS_RANGE_RESPONSE


def _make_args(**kwargs: object) -> argparse.Namespace:
    defaults = {
        "token": None,  # nosec B105
        "url": "http://prom:9090",
        "query": "up",
        "start": "1970-01-01T00:16:40Z",
        "end": "1970-01-01T00:20:40Z",
        "interval": None,
        "step": None,
        "csv_path": None,
        "graph_path": None,
        "downsample": None,
    }
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def _mock_success() -> MagicMock:
    m = MagicMock()
    m.status_code = 200
    m.json.return_value = PROMETHEUS_RANGE_RESPONSE
    return m


class TestRunQueryOrchestration:
    def test_missing_start_and_interval_exits(self) -> None:
        args = _make_args(start=None, interval=None)
        with pytest.raises(SystemExit, match="2"):
            run_query(args)

    def test_network_error_exits(self) -> None:
        args = _make_args()
        with patch("requests.get", side_effect=ConnectionError("refused")):
            with pytest.raises(SystemExit, match="1"):
                run_query(args)

    def test_empty_result_no_crash(self) -> None:
        m = MagicMock()
        m.status_code = 200
        m.json.return_value = {
            "status": "success",
            "data": {"resultType": "matrix", "result": []},
        }
        args = _make_args()
        with patch("requests.get", return_value=m):
            run_query(args)

    def test_downsample_applied(self, capsys: pytest.CaptureFixture[str]) -> None:
        args = _make_args(downsample="2m")
        with patch("requests.get", return_value=_mock_success()):
            run_query(args)
        captured = capsys.readouterr()
        assert "downsample: 2m" in captured.out

    def test_no_downsample_shows_raw(self, capsys: pytest.CaptureFixture[str]) -> None:
        args = _make_args()
        with patch("requests.get", return_value=_mock_success()):
            run_query(args)
        captured = capsys.readouterr()
        assert "downsample:" not in captured.out
        assert "Metric 1" in captured.out
