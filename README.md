# envlock

`envlock` is a Python CLI for defining and validating shared `.env` schemas.

## Install

```bash
pip install -e .
```

## Commands

```bash
envlock init
envlock check
envlock generate
envlock encrypt
envlock decrypt
```

`envlock check` exits with a nonzero status when a required variable is missing or
has the wrong type. It reports the expected type without printing the local
value, so validation output is safe to include in CI logs.

