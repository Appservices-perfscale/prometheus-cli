from prometheus_cli.formatting import (
    format_correlation,
    format_downsampled,
    format_label_values_output,
    format_labels_output,
    format_metrics_output,
    format_query_output,
    format_stats,
)
from prometheus_cli.types import (
    CorrelationResult,
    DownsampledPoint,
    MetricInfo,
    StatsSummary,
    TimeSeries,
)


class TestFormatStats:
    def test_single_series(self, sample_stats: StatsSummary) -> None:
        output = format_stats([sample_stats])
        assert 'series: up{instance="web:9090",job="webapp"}' in output
        assert "  min: 0" in output
        assert "  max: 1" in output
        assert "  mean: 0.8" in output
        assert "  median: 1" in output
        assert "  stdev: 0.4" in output
        assert "  p95: 1" in output
        assert "  p99: 1" in output
        assert "  count: 5" in output

    def test_multiple_series(self) -> None:
        stats = [
            StatsSummary("series_a", 10, 0.0, 1.0, 0.5, 0.5, 0.1, 0.9, 0.95),
            StatsSummary("series_b", 20, 1.0, 5.0, 3.0, 3.0, 1.0, 4.5, 4.9),
        ]
        output = format_stats(stats)
        assert "series: series_a" in output
        assert "series: series_b" in output

    def test_empty_list(self) -> None:
        assert format_stats([]) == ""


class TestFormatDownsampled:
    def test_single_series(self, sample_downsampled: list[DownsampledPoint]) -> None:
        output = format_downsampled("test_series", sample_downsampled)
        assert "series: test_series" in output
        assert "  bucket:" in output
        assert "  mean:" in output
        assert "  count:" in output

    def test_empty_buckets(self) -> None:
        output = format_downsampled("test", [])
        assert "series: test" in output


class TestFormatQueryOutput:
    def test_info_section(self, sample_series: TimeSeries) -> None:
        output = format_query_output("up", 1000.0, 1240.0, 60.0, [sample_series])
        assert "query: up" in output
        assert "range:" in output
        assert "step: 60.0s" in output

    def test_legend(self, sample_series: TimeSeries) -> None:
        output = format_query_output("up", 1000.0, 1240.0, 60.0, [sample_series])
        assert "Metric 1:" in output
        assert sample_series.column_header in output

    def test_raw_table(self, sample_series: TimeSeries) -> None:
        output = format_query_output("up", 1000.0, 1240.0, 60.0, [sample_series])
        assert "timestamp" in output
        assert "Metric 1" in output
        lines = output.split("\n")
        data_lines = [line for line in lines if line and line[0].isdigit()]
        assert len(data_lines) == 5

    def test_multi_series_table(
        self, sample_series: TimeSeries, sample_series_b: TimeSeries
    ) -> None:
        output = format_query_output("up", 1000.0, 1240.0, 60.0, [sample_series, sample_series_b])
        assert "Metric 1" in output
        assert "Metric 2" in output

    def test_downsampled_table(self, sample_series: TimeSeries) -> None:
        points = [
            DownsampledPoint(1000.0, 1120.0, 0.67, 3),
            DownsampledPoint(1120.0, 1240.0, 1.0, 2),
        ]
        output = format_query_output(
            "up",
            1000.0,
            1240.0,
            60.0,
            [sample_series],
            downsample_str="2m",
            downsampled=[points],
        )
        assert "downsample: 2m" in output
        assert "samples" in output
        assert "(3)" in output

    def test_file_notices(self, sample_series: TimeSeries) -> None:
        output = format_query_output(
            "up",
            1000.0,
            1240.0,
            60.0,
            [sample_series],
            csv_path="data.csv",
            graph_path="graph.png",
        )
        assert "csv: data.csv" in output
        assert "graph: graph.png" in output

    def test_no_file_notices(self, sample_series: TimeSeries) -> None:
        output = format_query_output("up", 1000.0, 1240.0, 60.0, [sample_series])
        assert "csv:" not in output
        assert "graph:" not in output


class TestFormatMetricsOutput:
    def test_header_lines(self, sample_metrics: list[MetricInfo]) -> None:
        output = format_metrics_output(
            url="http://localhost:9090",
            metrics=sample_metrics,
        )
        assert "url: http://localhost:9090" in output
        assert "total: 3" in output

    def test_table_columns(self, sample_metrics: list[MetricInfo]) -> None:
        output = format_metrics_output(
            url="http://localhost:9090",
            metrics=sample_metrics,
        )
        assert "name" in output
        assert "type" in output
        assert "help" in output

    def test_metric_data_in_output(self, sample_metrics: list[MetricInfo]) -> None:
        output = format_metrics_output(
            url="http://localhost:9090",
            metrics=sample_metrics,
        )
        assert "go_gc_duration_seconds" in output
        assert "counter" in output
        assert "Total number of HTTP requests." in output

    def test_empty_metrics(self) -> None:
        output = format_metrics_output(
            url="http://localhost:9090",
            metrics=[],
        )
        assert "No metrics found." in output

    def test_csv_path_in_output(self, sample_metrics: list[MetricInfo]) -> None:
        output = format_metrics_output(
            url="http://localhost:9090",
            metrics=sample_metrics,
            csv_path="metrics.csv",
        )
        assert "csv: metrics.csv" in output

    def test_no_csv_path(self, sample_metrics: list[MetricInfo]) -> None:
        output = format_metrics_output(
            url="http://localhost:9090",
            metrics=sample_metrics,
        )
        assert "csv:" not in output

    def test_filter_in_header(self, sample_metrics: list[MetricInfo]) -> None:
        output = format_metrics_output(
            url="http://localhost:9090",
            metrics=sample_metrics,
            filter_str="http",
        )
        assert "filter: http" in output

    def test_empty_filtered_message(self) -> None:
        output = format_metrics_output(
            url="http://localhost:9090",
            metrics=[],
            filter_str="nonexistent",
        )
        assert 'No metrics found matching "nonexistent".' in output

    def test_no_filter_empty_message(self) -> None:
        output = format_metrics_output(
            url="http://localhost:9090",
            metrics=[],
        )
        assert "No metrics found." in output


class TestFormatCorrelation:
    def test_basic(self) -> None:
        cr = CorrelationResult("a", "b", 0.847, 0.00001, 1440)
        output = format_correlation(cr)
        assert "series_a: a" in output
        assert "series_b: b" in output
        assert "coefficient: 0.847" in output
        assert "p_value: 0.00001" in output
        assert "n_points: 1440" in output
        assert "lag_offset" not in output

    def test_with_lag(self) -> None:
        cr = CorrelationResult("a", "b", 0.847, 0.00001, 1440, 5, 300.0, 0.923)
        output = format_correlation(cr)
        assert "lag_offset: 5" in output
        assert "lag_seconds: 300" in output
        assert "lag_coefficient: 0.923" in output


class TestFormatLabelsOutput:
    def test_header_lines(self) -> None:
        output = format_labels_output(
            url="http://localhost:9090",
            metric="up",
            labels=["instance", "job"],
        )
        assert "url: http://localhost:9090" in output
        assert "metric: up" in output
        assert "total_labels: 2" in output

    def test_label_names_in_output(self) -> None:
        output = format_labels_output(
            url="http://localhost:9090",
            metric="up",
            labels=["instance", "job"],
        )
        assert "instance" in output.split("total_labels: 2\n\n", 1)[1]
        assert "job" in output.split("total_labels: 2\n\n", 1)[1]

    def test_no_values_in_output(self) -> None:
        output = format_labels_output(
            url="http://localhost:9090",
            metric="up",
            labels=["instance", "job"],
        )
        assert "db:9090" not in output
        assert "| count |" not in output

    def test_empty_labels(self) -> None:
        output = format_labels_output(
            url="http://localhost:9090",
            metric="nonexistent",
            labels=[],
        )
        assert 'No labels found for metric "nonexistent".' in output

    def test_csv_path_in_output(self) -> None:
        output = format_labels_output(
            url="http://localhost:9090",
            metric="up",
            labels=["instance", "job"],
            csv_path="labels.csv",
        )
        assert "csv: labels.csv" in output

    def test_no_csv_path(self) -> None:
        output = format_labels_output(
            url="http://localhost:9090",
            metric="up",
            labels=["instance", "job"],
        )
        assert "csv:" not in output


class TestFormatLabelValuesOutput:
    def test_header_lines(self, sample_label_values: dict[str, list[str]]) -> None:
        output = format_label_values_output(
            url="http://localhost:9090",
            metric="up",
            label_values=sample_label_values,
        )
        assert "url: http://localhost:9090" in output
        assert "metric: up" in output
        assert "total_labels: 2" in output

    def test_table_columns(self, sample_label_values: dict[str, list[str]]) -> None:
        output = format_label_values_output(
            url="http://localhost:9090",
            metric="up",
            label_values=sample_label_values,
        )
        assert "| count |" in output
        assert "| values" in output

    def test_values_in_output(self, sample_label_values: dict[str, list[str]]) -> None:
        output = format_label_values_output(
            url="http://localhost:9090",
            metric="up",
            label_values=sample_label_values,
        )
        assert "instance" in output
        assert "job" in output
        assert "db:9090, web:9090" in output
        assert "database, webapp" in output

    def test_empty_labels(self) -> None:
        output = format_label_values_output(
            url="http://localhost:9090",
            metric="nonexistent",
            label_values={},
        )
        assert 'No labels found for metric "nonexistent".' in output

    def test_csv_path_in_output(self, sample_label_values: dict[str, list[str]]) -> None:
        output = format_label_values_output(
            url="http://localhost:9090",
            metric="up",
            label_values=sample_label_values,
            csv_path="labels.csv",
        )
        assert "csv: labels.csv" in output

    def test_no_csv_path(self, sample_label_values: dict[str, list[str]]) -> None:
        output = format_label_values_output(
            url="http://localhost:9090",
            metric="up",
            label_values=sample_label_values,
        )
        assert "csv:" not in output
