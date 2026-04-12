"""Parser utilities for .env files."""

from __future__ import annotations

from pathlib import Path


def _strip_inline_comment(value: str) -> str:
    """Strip inline comments from unquoted values."""
    return value.split(" #", 1)[0].rstrip() if " #" in value else value


def _normalize_value(value: str) -> str:
    """Normalize a raw .env value into a plain string."""
    if not value:
        return ""
    if value[0] in {'"', "'"} and len(value) >= 2 and value[-1] == value[0]:
        return value[1:-1]
    return _strip_inline_comment(value)


def parse_env_content(content: str) -> dict[str, str]:
    """Parse .env content and return a key-value dictionary."""
    parsed: dict[str, str] = {}
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        key, raw_value = line.split("=", 1)
        key = key.strip()
        if not key:
            continue
        parsed[key] = _normalize_value(raw_value.strip())
    return parsed


def parse_env_file(path: str | Path = ".env") -> dict[str, str]:
    """Read and parse an env file from disk."""
    env_path = Path(path)
    if not env_path.exists():
        raise FileNotFoundError(f"{env_path} was not found")
    return parse_env_content(env_path.read_text(encoding="utf-8"))

