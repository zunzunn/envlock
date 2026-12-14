"""CLI checks should fail safely without printing environment values."""

from typer.testing import CliRunner

from envlock.main import app


def test_check_rejects_invalid_value_without_leaking_it(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".envlock").write_text(
        "version: 1\nvars:\n  API_TOKEN:\n    type: url\n    required: true\n",
        encoding="utf-8",
    )
    (tmp_path / ".env").write_text("API_TOKEN=super-secret-token\n", encoding="utf-8")

    result = CliRunner().invoke(app, ["check"])

    assert result.exit_code == 1
    assert "Expected type url" in result.output
    assert "super-secret-token" not in result.output


def test_check_succeeds_for_valid_value(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".envlock").write_text(
        "version: 1\nvars:\n  WEBSITE:\n    type: url\n    required: true\n",
        encoding="utf-8",
    )
    (tmp_path / ".env").write_text("WEBSITE=https://example.com\n", encoding="utf-8")

    result = CliRunner().invoke(app, ["check"])

    assert result.exit_code == 0
    assert "Valid url value" in result.output
