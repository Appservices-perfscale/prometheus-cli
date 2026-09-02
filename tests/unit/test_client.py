import tempfile
from unittest.mock import MagicMock, patch

import pytest

from prometheus_cli.client import (
    fetch_label_names,
    fetch_label_values,
    fetch_metadata,
    fetch_range,
    load_query,
)
from prometheus_cli.types import MetricInfo, QueryResult
from tests.conftest import (
    PROMETHEUS_METADATA_RESPONSE,
    PROMETHEUS_RANGE_RESPONSE,
    PROMETHEUS_SERIES_RESPONSE,
)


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

    def test_http_error_shows_response_text(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 422
        mock_response.reason = "Unprocessable Entity"
        mock_response.text = (
            '{"status":"error","errorType":"bad_data","error":"found duplicate series"}'
        )

        with patch("requests.get", return_value=mock_response):
            with pytest.raises(Exception) as excinfo:
                fetch_range("http://prom:9090", "bad{", 0.0, 100.0, 15.0, None)

        assert "found duplicate series" in str(excinfo.value)

    def test_http_error_parses_json_error(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 422
        mock_response.reason = "Unprocessable Entity"
        mock_response.text = ""
        mock_response.json.return_value = {
            "status": "error",
            "errorType": "bad_data",
            "error": "found duplicate series for the match group",
        }

        with patch("requests.get", return_value=mock_response):
            with pytest.raises(Exception) as excinfo:
                fetch_range("http://prom:9090", "bad{", 0.0, 100.0, 15.0, None)

        assert "found duplicate series for the match group" in str(excinfo.value)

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

    def test_no_name_uses_empty_name(self) -> None:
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

        assert result.series[0].metric_name == ""
        assert result.series[0].column_header == ""

    def test_skips_empty_value_series(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": {
                "resultType": "matrix",
                "result": [
                    {"metric": {}, "values": []},
                    {"metric": {"label_x": "a"}, "values": [[1000.0, "1"]]},
                ],
            },
        }

        with patch("requests.get", return_value=mock_response):
            result = fetch_range("http://prom:9090", "avg by (label_x) (x)", 0.0, 100.0, 15.0, None)

        assert len(result.series) == 1
        assert result.series[0].column_header == '{label_x="a"}'


class TestFetchMetadata:
    def test_successful_fetch(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = PROMETHEUS_METADATA_RESPONSE

        with patch("requests.get", return_value=mock_response) as mock_get:
            result = fetch_metadata(url="http://prom:9090", token=None)

        assert len(result) == 3
        assert all(isinstance(m, MetricInfo) for m in result)
        assert result[0].name == "go_gc_duration_seconds"
        assert result[1].name == "http_requests_total"
        assert result[2].name == "up"
        mock_get.assert_called_once()

    def test_sorted_alphabetically(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = PROMETHEUS_METADATA_RESPONSE

        with patch("requests.get", return_value=mock_response):
            result = fetch_metadata(url="http://prom:9090", token=None)

        names = [m.name for m in result]
        assert names == sorted(names)

    def test_deduplicates_entries(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = PROMETHEUS_METADATA_RESPONSE

        with patch("requests.get", return_value=mock_response):
            result = fetch_metadata(url="http://prom:9090", token=None)

        names = [m.name for m in result]
        assert len(names) == len(set(names))

    def test_with_bearer_token(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "success", "data": {}}

        with patch("requests.get", return_value=mock_response) as mock_get:
            fetch_metadata("http://prom:9090", token="my-token")  # nosec B106

        call_kwargs = mock_get.call_args
        assert call_kwargs.kwargs["headers"]["Authorization"] == "Bearer my-token"

    def test_empty_metadata(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "success", "data": {}}

        with patch("requests.get", return_value=mock_response):
            result = fetch_metadata("http://prom:9090", token=None)

        assert result == []

    def test_missing_help_text(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": {"my_metric": [{"type": "gauge", "help": "", "unit": ""}]},
        }

        with patch("requests.get", return_value=mock_response):
            result = fetch_metadata("http://prom:9090", token=None)

        assert result[0].help == ""

    def test_missing_type(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": {"my_metric": [{"type": "", "help": "Some help", "unit": ""}]},
        }

        with patch("requests.get", return_value=mock_response):
            result = fetch_metadata("http://prom:9090", token=None)

        assert result[0].type == "unknown"

    def test_http_error(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.reason = "Internal Server Error"
        mock_response.text = "query engine out of order"

        with patch("requests.get", return_value=mock_response):
            with pytest.raises(Exception) as excinfo:
                fetch_metadata("http://prom:9090", token=None)

        assert "query engine out of order" in str(excinfo.value)


class TestFetchLabelNames:
    def test_successful_fetch(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = PROMETHEUS_SERIES_RESPONSE

        with patch("requests.get", return_value=mock_response) as mock_get:
            result = fetch_label_names(url="http://prom:9090", metric="up", token=None)

        assert result == ["instance", "job"]
        mock_get.assert_called_once()

    def test_uses_match_selector(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "success", "data": []}

        with patch("requests.get", return_value=mock_response) as mock_get:
            fetch_label_names("http://prom:9090", "up", None)

        params = mock_get.call_args.kwargs["params"]
        assert params["match[]"] == "up"

    def test_with_bearer_token(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "success", "data": []}

        with patch("requests.get", return_value=mock_response) as mock_get:
            fetch_label_names("http://prom:9090", "up", token="my-token")  # nosec B106

        call_kwargs = mock_get.call_args
        assert call_kwargs.kwargs["headers"]["Authorization"] == "Bearer my-token"

    def test_excludes_name_label(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": [{"__name__": "up", "job": "webapp"}],
        }

        with patch("requests.get", return_value=mock_response):
            result = fetch_label_names("http://prom:9090", "up", None)

        assert result == ["job"]

    def test_empty_series(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "success", "data": []}

        with patch("requests.get", return_value=mock_response):
            result = fetch_label_names("http://prom:9090", "nonexistent", None)

        assert result == []

    def test_names_sorted_unique(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": [
                {"__name__": "up", "job": "x", "zone": "1"},
                {"__name__": "up", "zone": "2", "region": "y"},
                {"__name__": "up", "job": "z"},
            ],
        }

        with patch("requests.get", return_value=mock_response):
            result = fetch_label_names("http://prom:9090", "up", None)

        assert result == ["job", "region", "zone"]

    def test_http_error(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.reason = "Internal Server Error"
        mock_response.text = "boom"

        with patch("requests.get", return_value=mock_response):
            with pytest.raises(Exception) as excinfo:
                fetch_label_names("http://prom:9090", "up", None)

        assert "boom" in str(excinfo.value)


class TestFetchLabelValues:
    def test_successful_fetch(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = PROMETHEUS_SERIES_RESPONSE

        with patch("requests.get", return_value=mock_response) as mock_get:
            result = fetch_label_values(url="http://prom:9090", metric="up", token=None)

        assert result == {
            "instance": ["db:9090", "web:9090"],
            "job": ["database", "webapp"],
        }
        mock_get.assert_called_once()

    def test_with_bearer_token(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "success", "data": []}

        with patch("requests.get", return_value=mock_response) as mock_get:
            fetch_label_values("http://prom:9090", "up", token="my-token")  # nosec B106

        call_kwargs = mock_get.call_args
        assert call_kwargs.kwargs["headers"]["Authorization"] == "Bearer my-token"

    def test_excludes_name_label(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": [{"__name__": "up", "job": "webapp"}],
        }

        with patch("requests.get", return_value=mock_response):
            result = fetch_label_values("http://prom:9090", "up", None)

        assert result == {"job": ["webapp"]}

    def test_empty_series(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "success", "data": []}

        with patch("requests.get", return_value=mock_response):
            result = fetch_label_values("http://prom:9090", "nonexistent", None)

        assert result == {}

    def test_values_sorted_deduped(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": [
                {"__name__": "up", "job": "b"},
                {"__name__": "up", "job": "a"},
                {"__name__": "up", "job": "b", "zone": "z"},
            ],
        }

        with patch("requests.get", return_value=mock_response):
            result = fetch_label_values("http://prom:9090", "up", None)

        assert list(result.keys()) == ["job", "zone"]
        assert result["job"] == ["a", "b"]

    def test_http_error(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.reason = "Internal Server Error"
        mock_response.text = "boom"

        with patch("requests.get", return_value=mock_response):
            with pytest.raises(Exception) as excinfo:
                fetch_label_values("http://prom:9090", "up", None)

        assert "boom" in str(excinfo.value)
