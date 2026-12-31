# envguard

A lightweight, zero-dependency Python CLI tool to validate `.env` files against `.env.example`, catch missing or empty environment variables, and generate clean `.env.example` templates.

## Features

- **Validate `.env` against `.env.example`**: Detects missing required keys, extra undocumented keys, and empty values.
- **Generate `.env.example`**: Strips secret values from a `.env` file while preserving keys and comments.
- **Zero dependencies**: Uses only the Python standard library (Python 3.10+).
- **CI-friendly**: Returns non-zero exit codes when validation fails.

## Installation

```bash
pip install -e .
```

Or run directly without installing:

```bash
python -m envguard --help
```

## Usage

### Check `.env` against `.env.example`

```bash
python -m envguard check --env .env --example .env.example
```

Use `--strict` to also fail when extra undocumented keys exist in `.env` or when values are empty:

```bash
python -m envguard check --strict
```

### Generate `.env.example` from `.env`

```bash
python -m envguard init --env .env --output .env.example
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT
