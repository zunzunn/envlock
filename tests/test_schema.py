"""Tests for .envlock read/write behavior."""

from envlock.schema import read_schema, write_schema


def test_schema_roundtrip(tmp_path) -> None:
    """Write then read should preserve schema structure and values."""
    lockfile = tmp_path / ".envlock"
    schema = {
        "version": 1,
        "vars": {
            "DATABASE_URL": {
                "type": "url",
                "required": True,
                "hint": "Get from your Supabase dashboard",
            },
            "PORT": {"type": "number", "required": False, "default": "3000"},
        },
    }
    write_schema(schema, lockfile)
    assert read_schema(lockfile) == schema

