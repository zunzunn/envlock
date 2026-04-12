"""Read and write logic for .envlock schema files."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

import yaml

from envlock.validator import infer_type

LOCK_VERSION = 1


def build_schema(env_vars: Mapping[str, str]) -> dict[str, Any]:
    """Build a lockfile schema dictionary from parsed env vars."""
    schema_vars: dict[str, dict[str, Any]] = {}
    for key, value in env_vars.items():
        schema_vars[key] = {"type": infer_type(value), "required": True, "hint": ""}
    return {"version": LOCK_VERSION, "vars": schema_vars}


def read_schema(path: str | Path = ".envlock") -> dict[str, Any]:
    """Read a .envlock YAML file from disk."""
    lock_path = Path(path)
    if not lock_path.exists():
        raise FileNotFoundError(f"{lock_path} was not found")
    data = yaml.safe_load(lock_path.read_text(encoding="utf-8")) or {}
    if "version" not in data:
        data["version"] = LOCK_VERSION
    if "vars" not in data or data["vars"] is None:
        data["vars"] = {}
    return data


def write_schema(data: Mapping[str, Any], path: str | Path = ".envlock") -> None:
    """Write a schema dictionary to a .envlock YAML file."""
    lock_path = Path(path)
    lock_path.write_text(yaml.safe_dump(dict(data), sort_keys=False), encoding="utf-8")

