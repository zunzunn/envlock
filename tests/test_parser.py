"""Tests for .env parser behavior."""

from textwrap import dedent

from envlock.parser import parse_env_content


def test_parse_multiline_env_string() -> None:
    """Parser should handle comments, exports, quoting, and empty values."""
    content = dedent(
        """
        # Local configuration
        DATABASE_URL=postgres://localhost:5432/app
        PORT=3000
        DEBUG=true
        EMAIL=dev@example.com
        NAME="Env Lock"
        export EMPTY=
        TOKEN=abc123 # inline comment
        """
    )
    parsed = parse_env_content(content)
    assert parsed == {
        "DATABASE_URL": "postgres://localhost:5432/app",
        "PORT": "3000",
        "DEBUG": "true",
        "EMAIL": "dev@example.com",
        "NAME": "Env Lock",
        "EMPTY": "",
        "TOKEN": "abc123",
    }

