from unittest.mock import patch

from prometheus_cli.auth import resolve_token


class TestResolveToken:
    def test_explicit_token(self) -> None:
        assert resolve_token("my-token") == "my-token"

    def test_oc_whoami_success(self) -> None:
        fake_token = "sha256~abc123"  # nosec B105
        with patch("subprocess.run") as mock_run:
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = f"{fake_token}\n"
            token = resolve_token(None)
        assert token == fake_token
        mock_run.assert_called_once()

    def test_oc_not_found(self) -> None:
        with patch("subprocess.run", side_effect=FileNotFoundError):
            token = resolve_token(None)
        assert token is None

    def test_oc_failure(self) -> None:
        with patch("subprocess.run") as mock_run:
            mock_run.return_value.returncode = 1
            mock_run.return_value.stdout = ""
            token = resolve_token(None)
        assert token is None
