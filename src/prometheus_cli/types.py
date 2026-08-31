import re
from dataclasses import dataclass, field

_METRIC_NAME_RE = re.compile(r"^[a-zA-Z_:][a-zA-Z0-9_:]*$")


@dataclass(frozen=True)
class TimeSeries:
    metric_name: str
    labels: dict[str, str]
    timestamps: list[float] = field(default_factory=list)
    values: list[float] = field(default_factory=list)

    def __post_init__(self) -> None:
        if len(self.timestamps) != len(self.values):
            raise ValueError("timestamps and values must have equal length")

    @property
    def column_header(self) -> str:
        is_real_name = bool(_METRIC_NAME_RE.match(self.metric_name))
        if not self.labels:
            return self.metric_name
        sorted_labels = sorted(self.labels.items())
        label_str = ",".join(f'{k}="{v}"' for k, v in sorted_labels)
        if is_real_name:
            return f"{self.metric_name}{{{label_str}}}"
        return f"{{{label_str}}}"


@dataclass(frozen=True)
class QueryResult:
    query: str
    start: float
    end: float
    step: float
    series: list[TimeSeries] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.start > self.end:
            raise ValueError("start must be <= end")
        if self.step <= 0:
            raise ValueError("step must be > 0")


@dataclass(frozen=True)
class StatsSummary:
    series_name: str
    count: int
    min: float
    max: float
    mean: float
    median: float
    stdev: float
    p95: float
    p99: float

    def __post_init__(self) -> None:
        if self.count <= 0:
            raise ValueError("count must be > 0")


@dataclass(frozen=True)
class CorrelationResult:
    series_a: str
    series_b: str
    coefficient: float
    p_value: float
    n_points: int
    lag_offset: int | None = None
    lag_seconds: float | None = None
    lag_coefficient: float | None = None

    def __post_init__(self) -> None:
        if not -1.0 <= self.coefficient <= 1.0:
            raise ValueError("coefficient must be between -1.0 and 1.0")
        if not 0.0 <= self.p_value <= 1.0:
            raise ValueError("p_value must be between 0.0 and 1.0")


@dataclass(frozen=True)
class DownsampledPoint:
    bucket_start: float
    bucket_end: float
    mean: float
    count: int


@dataclass(frozen=True)
class MetricInfo:
    name: str
    type: str
    help: str


@dataclass(frozen=True)
class LabelInfo:
    """Distinct label name and its values for a metric."""

    name: str
    values: list[str]
