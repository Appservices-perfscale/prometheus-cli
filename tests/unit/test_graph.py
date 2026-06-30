import tempfile
from pathlib import Path

from prometheus_cli.graph import render_graph
from prometheus_cli.types import TimeSeries


class TestRenderGraph:
    def test_creates_png(self) -> None:
        ts = TimeSeries("up", {"instance": "web:9090"}, [0.0, 60.0, 120.0], [1.0, 0.0, 1.0])
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            path = f.name
        render_graph([ts], path)
        assert Path(path).exists()
        assert Path(path).stat().st_size > 0

    def test_multi_series(self) -> None:
        ts_a = TimeSeries("up", {"instance": "a"}, [0.0, 60.0], [1.0, 0.0])
        ts_b = TimeSeries("up", {"instance": "b"}, [0.0, 60.0], [0.0, 1.0])
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            path = f.name
        render_graph([ts_a, ts_b], path)
        assert Path(path).exists()

    def test_multi_day_x_axis_format(self) -> None:
        ts = TimeSeries(
            "up",
            {},
            [0.0, 86400.0 * 2],
            [1.0, 1.0],
        )
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            path = f.name
        render_graph([ts], path)
        assert Path(path).exists()
        assert Path(path).stat().st_size > 0

    def test_empty_series_no_crash(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            path = f.name
        render_graph([], path)
        assert Path(path).exists()
