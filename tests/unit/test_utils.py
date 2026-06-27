from prometheus_cli.utils import iso_to_ts, parse_duration, ts_to_iso


class TestTsToIso:
    def test_epoch_zero(self) -> None:
        assert ts_to_iso(0.0) == "1970-01-01T00:00:00Z"

    def test_known_timestamp(self) -> None:
        assert ts_to_iso(1000.0) == "1970-01-01T00:16:40Z"


class TestIsoToTs:
    def test_epoch_zero(self) -> None:
        assert iso_to_ts("1970-01-01T00:00:00Z") == 0.0

    def test_round_trip(self) -> None:
        assert iso_to_ts(ts_to_iso(12345.0)) == 12345.0


class TestParseDuration:
    def test_seconds(self) -> None:
        assert parse_duration("30s") == 30.0

    def test_minutes(self) -> None:
        assert parse_duration("5m") == 300.0

    def test_hours(self) -> None:
        assert parse_duration("2h") == 7200.0

    def test_days(self) -> None:
        assert parse_duration("7d") == 604800.0

    def test_bare_number(self) -> None:
        assert parse_duration("60") == 60.0
