import tempfile
from unittest.mock import MagicMock, patch

import pytest

from prometheus_cli.client import fetch_range, load_query
from prometheus_cli.types import QueryResult
from tests.conftest import PROMETHEUS_RANGE_RESPONSE


class TestLoadQuery:
    def test_direct_string(self) -> None:
        assert load_query("up") == "up"

    def test_file_reference(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("rate(http_requests_total[5m])\n")
            path = f.name
        assert load_query(f"@{path}") == "rate(http_requests_total[5m])"

    def test_file_not_found(self) -> None:
        with pytest.raises(FileNotFoundError):
            load_query("@/nonexistent/query.txt")

    def test_empty_file(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("")
            path = f.name
        with pytest.raises(ValueError, match="empty"):
            load_query(f"@{path}")


class TestFetchRange:
    def test_successful_query(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = PROMETHEUS_RANGE_RESPONSE

        with patch("requests.get", return_value=mock_response) as mock_get:
            result = fetch_range(
                url="http://prom:9090",
                query="up",
                start=1000.0,
                end=1240.0,
                step=60.0,
                token=None,
            )

        assert isinstance(result, QueryResult)
        assert len(result.series) == 2
        assert result.series[0].metric_name == "up"
        mock_get.assert_called_once()

    def test_with_bearer_token(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = PROMETHEUS_RANGE_RESPONSE

        with patch("requests.get", return_value=mock_response) as mock_get:
            fetch_range("http://prom:9090", "up", 1000.0, 1240.0, 60.0, "my-token")

        call_kwargs = mock_get.call_args
        assert "Authorization" in call_kwargs.kwargs.get("headers", {})

    def test_http_error(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = "bad query"
        mock_response.raise_for_status.side_effect = Exception("400 Bad Request")

        with patch("requests.get", return_value=mock_response):
            with pytest.raises(Exception):
                fetch_range("http://prom:9090", "bad{", 0.0, 100.0, 15.0, None)

    def test_empty_result(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": {"resultType": "matrix", "result": []},
        }

        with patch("requests.get", return_value=mock_response):
            result = fetch_range("http://prom:9090", "nonexistent", 0.0, 100.0, 15.0, None)

        assert len(result.series) == 0

    def test_no_name_uses_query(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": {
                "resultType": "matrix",
                "result": [{"metric": {}, "values": [[1000.0, "42"]]}],
            },
        }

        with patch("requests.get", return_value=mock_response):
            result = fetch_range("http://prom:9090", "count(up)", 0.0, 100.0, 15.0, None)

        assert result.series[0].metric_name == "count(up)"
