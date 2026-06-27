import subprocess


def resolve_token(token_arg: str | None) -> str | None:
    if token_arg:
        return token_arg
    try:
        result = subprocess.run(
            ["oc", "whoami", "-t"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return None
