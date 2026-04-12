"""Tests for type validation and inference."""

import pytest

from envlock.validator import infer_type, validate_type


@pytest.mark.parametrize(
    ("value", "type_name"),
    [
        ("true", "boolean"),
        ("42", "number"),
        ("https://example.com", "url"),
        ("dev@example.com", "email"),
        ("anything", "string"),
    ],
)
def test_valid_values_pass(value: str, type_name: str) -> None:
    """Each declared type should accept at least one valid value."""
    assert validate_type(value, type_name)


@pytest.mark.parametrize(
    ("value", "type_name"),
    [
        ("maybe", "boolean"),
        ("abc", "number"),
        ("notaurl", "url"),
        ("not-an-email", "email"),
    ],
)
def test_invalid_values_fail(value: str, type_name: str) -> None:
    """Non-matching values should fail for strict types."""
    assert not validate_type(value, type_name)


def test_infer_type_order_prefers_boolean_over_number() -> None:
    """Numeric-like booleans should infer as boolean first."""
    assert infer_type("1") == "boolean"

