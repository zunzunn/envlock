"""Typer CLI entry point for envlock."""
from __future__ import annotations
import shutil
from pathlib import Path
import typer
from rich.console import Console
from rich.progress import Progress
from rich.table import Table
from envlock.crypto import decrypt_text, encrypt_text
from envlock.parser import parse_env_file
from envlock.schema import build_schema, read_schema, write_schema
from envlock.validator import validate_type

app = typer.Typer(help="Define, share, and validate .env schemas with a lockfile.")
console = Console()

def _fail(message: str) -> None:
    """Print a red error and exit with code 1."""
    console.print(f"[red]{message}[/red]")
    raise typer.Exit(code=1)


def _load_schema() -> dict:
    """Load .envlock or exit with a friendly message."""
    try:
        return read_schema(".envlock")
    except FileNotFoundError:
        _fail("Could not find .envlock. Run `envlock init` first.")
    except OSError as exc:
        _fail(f"Failed to read .envlock: {exc}")


def _load_env(error_msg: str) -> dict[str, str]:
    """Load .env values or exit with a friendly message."""
    try:
        return parse_env_file(".env")
    except FileNotFoundError:
        _fail(error_msg)
    except OSError as exc:
        _fail(f"Failed to read .env: {exc}")


@app.command()
def init() -> None:
    """Infer schema from .env and write .envlock."""
    env_vars = _load_env("Could not find .env. Create it first, then run init again.")
    schema_data = build_schema(env_vars)
    try:
        write_schema(schema_data, ".envlock")
    except OSError as exc:
        _fail(f"Failed to write .envlock: {exc}")
    console.print(f"[green]Wrote .envlock with {len(env_vars)} keys.[/green]")
    for key, spec in schema_data["vars"].items():
        console.print(f"  - {key}: {spec['type']}")


@app.command()
def check() -> None:
    """Validate local .env values against .envlock schema."""
    schema_data = _load_schema()
    env_vars = _load_env("Could not find .env.")
    table = Table(title="envlock check")
    table.add_column("Key")
    table.add_column("Status")
    table.add_column("Message")
    errors = 0
    for key, spec in schema_data.get("vars", {}).items():
        expected, required = str(spec.get("type", "string")), bool(spec.get("required", False))
        value = env_vars.get(key)
        if value is None and required:
            errors += 1
            table.add_row(key, "[red]✗ ERROR[/red]", "Missing required variable")
        elif value is None:
            table.add_row(key, "[green]✓ OK[/green]", "Optional and missing")
        elif validate_type(value, expected):
            table.add_row(key, "[green]✓ OK[/green]", f"Valid {expected} value")
        else:
            errors += 1
            table.add_row(key, "[red]✗ ERROR[/red]", f"Expected type {expected}; value hidden")
    console.print(table)
    if errors:
        raise typer.Exit(code=1)


@app.command()
def generate() -> None:
    """Generate a template .env from .envlock schema."""
    schema_data, env_path = _load_schema(), Path(".env")
    if env_path.exists() and not typer.confirm(".env already exists. Overwrite it?"):
        console.print("[yellow]Aborted. Existing .env was not changed.[/yellow]")
        raise typer.Exit()
    lines: list[str] = []
    for key, spec in schema_data.get("vars", {}).items():
        req = str(bool(spec.get("required", False))).lower()
        comment = f"type: {spec.get('type', 'string')} | required: {req}"
        hint = str(spec.get("hint", "")).strip()
        if hint:
            comment += f" | hint: {hint}"
        lines.extend([f"# {comment}", f"{key}=", ""])
    try:
        env_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    except OSError as exc:
        _fail(f"Failed to write .env: {exc}")
    console.print("[green]Generated .env from .envlock.[/green]")


@app.command()
def encrypt() -> None:
    """Encrypt .env into .envlock.enc using a passphrase."""
    env_path, out_path = Path(".env"), Path(".envlock.enc")
    if not env_path.exists():
        _fail("Could not find .env to encrypt.")
    passphrase = typer.prompt("Passphrase", hide_input=True, confirmation_prompt=True)
    try:
        with Progress(console=console) as progress:
            task = progress.add_task("[cyan]Encrypting .env...", total=3)
            payload = encrypt_text(env_path.read_text(encoding="utf-8"), passphrase)
            progress.advance(task)
            out_path.write_text(payload + "\n", encoding="utf-8")
            progress.advance(task, 2)
    except OSError as exc:
        _fail(f"Encryption failed during file operations: {exc}")
    console.print("[green]Wrote .envlock.enc[/green]")
    console.print("Share the passphrase only through a secure channel.")


@app.command()
def decrypt() -> None:
    """Decrypt .envlock.enc and write .env with backup."""
    in_path, env_path, backup_path = Path(".envlock.enc"), Path(".env"), Path(".env.bak")
    if not in_path.exists():
        _fail("Could not find .envlock.enc to decrypt.")
    passphrase = typer.prompt("Passphrase", hide_input=True)
    try:
        with Progress(console=console) as progress:
            task = progress.add_task("[cyan]Decrypting .envlock.enc...", total=4)
            plaintext = decrypt_text(in_path.read_text(encoding="utf-8").strip(), passphrase)
            progress.advance(task, 2)
            if env_path.exists():
                shutil.copy2(env_path, backup_path)
            progress.advance(task)
            env_path.write_text(plaintext, encoding="utf-8")
            progress.advance(task)
    except ValueError as exc:
        _fail(f"Decryption failed: {exc}")
    except OSError as exc:
        _fail(f"Decryption failed during file operations: {exc}")
    console.print("[green]Decrypted .envlock.enc to .env[/green]")
    if backup_path.exists():
        console.print("[yellow]Existing .env was backed up to .env.bak[/yellow]")
