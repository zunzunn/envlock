"""Type inference and validation for env values."""

from __future__ import annotations

import re
from typing import Literal

EnvType = Literal["string", "number", "boolean", "url", "email"]

BOOL_VALUES = {"true", "false", "1", "0", "yes", "no"}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
URL_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*://\S+$")


def is_boolean(value: str) -> bool:
    """Return True when value is a boolean token."""
    return value.strip().lower() in BOOL_VALUES


def is_number(value: str) -> bool:
    """Return True when value can be parsed as int or float."""
    try:
        float(value.strip())
    except ValueError:
        return False
    return True


def is_url(value: str) -> bool:
    """Return True when value matches a scheme-based URL pattern."""
    return bool(URL_RE.match(value.strip()))


def is_email(value: str) -> bool:
    """Return True when value matches a basic email pattern."""
    return bool(EMAIL_RE.match(value.strip()))


def infer_type(value: str) -> EnvType:
    """Infer the env type from a string value."""
    if is_boolean(value):
        return "boolean"
    if is_number(value):
        return "number"
    if is_url(value):
        return "url"
    if is_email(value):
        return "email"
    return "string"


def validate_type(value: str, expected_type: str) -> bool:
    """Validate a value against an expected env type."""
    validators = {
        "string": lambda _: True,
        "number": is_number,
        "boolean": is_boolean,
        "url": is_url,
        "email": is_email,
    }
    validator = validators.get(expected_type, validators["string"])
    return validator(value)

