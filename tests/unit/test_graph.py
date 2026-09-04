import tempfile
from pathlib import Path

from prometheus_cli.graph import _one_line_heading, render_graph
from prometheus_cli.types import TimeSeries


def _png_path() -> str:
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        return f.name


class TestRenderGraph:
    def test_creates_png(self) -> None:
        ts = TimeSeries("up", {"instance": "web:9090"}, [0.0, 60.0, 120.0], [1.0, 0.0, 1.0])
        path = _png_path()
        render_graph([ts], path, query="up")
        assert Path(path).exists()
        assert Path(path).stat().st_size > 0

    def test_multi_series(self) -> None:
        ts_a = TimeSeries("up", {"instance": "a"}, [0.0, 60.0], [1.0, 0.0])
        ts_b = TimeSeries("up", {"instance": "b"}, [0.0, 60.0], [0.0, 1.0])
        path = _png_path()
        render_graph([ts_a, ts_b], path, query="up")
        assert Path(path).exists()

    def test_multi_day_x_axis_format(self) -> None:
        ts = TimeSeries(
            "up",
            {},
            [0.0, 86400.0 * 2],
            [1.0, 1.0],
        )
        path = _png_path()
        render_graph([ts], path, query="up")
        assert Path(path).exists()
        assert Path(path).stat().st_size > 0

    def test_empty_series_no_crash(self) -> None:
        path = _png_path()
        render_graph([], path, query="up")
        assert Path(path).exists()

    def test_unlabeled_series_no_legend_warning(self) -> None:
        import warnings

        # Invalid metric name + no labels -> column_header == ""; must not warn.
        ts = TimeSeries("123-invalid", {}, [0.0, 60.0], [1.0, 0.0])
        assert ts.column_header == ""
        path = _png_path()
        with warnings.catch_warnings():
            warnings.simplefilter("error")  # promote warnings to errors
            render_graph([ts], path, query="up")
        assert Path(path).exists()


class TestOneLineHeading:
    def test_short_query_kept(self) -> None:
        assert _one_line_heading("up") == "up"

    def test_newlines_collapsed_to_one_line(self) -> None:
        assert _one_line_heading("rate(up[5m])\n  and\n  down") == "rate(up[5m]) and down"

    def test_long_query_truncated_to_one_line(self) -> None:
        long_query = " ".join(["sum(rate(metric_a[5m]))"] * 20)
        heading = _one_line_heading(long_query)
        assert len(heading) <= 100
        assert heading.endswith("...")
        assert "\n" not in heading

    def test_truncates_by_chars_not_words(self) -> None:
        # Metric names are long unbroken tokens - must cut mid-word by chars.
        long_metric = "very_long_metric_name_without_any_spaces_" * 10
        heading = _one_line_heading(long_metric)
        assert len(heading) <= 100
        assert heading == long_metric[:97].rstrip() + "..."
        assert heading.endswith("...")
