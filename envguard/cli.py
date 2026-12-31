"""CLI and core logic for envguard."""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CheckResult:
    """Result of comparing an env file against an example template."""

    missing: list[str]
    extra: list[str]
    empty: list[str]

    def has_errors(self, strict: bool = False) -> bool:
        """Return True if validation should fail."""
        if self.missing:
            return True
        if strict and (self.extra or self.empty):
            return True
        return False


def parse_env_file(path: Path) -> dict[str, str]:
    """Parse a .env file into an ordered dictionary of key -> value."""
    entries: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        if key:
            entries[key] = value
    return entries


def check_env(env_path: Path, example_path: Path) -> CheckResult:
    """Compare env_path against example_path and report discrepancies."""
    env_vars = parse_env_file(env_path)
    example_vars = parse_env_file(example_path)

    missing = [k for k in example_vars if k not in env_vars]
    extra = [k for k in env_vars if k not in example_vars]
    empty = [k for k, v in env_vars.items() if k in example_vars and v == ""]
    return CheckResult(missing=missing, extra=extra, empty=empty)


def generate_example(env_path: Path) -> str:
    """Generate a .env.example template string with values stripped."""
    output_lines: list[str] = []
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            output_lines.append(raw_line)
            continue
        if "=" not in stripped:
            output_lines.append(raw_line)
            continue
        prefix = ""
        body = stripped
        if body.startswith("export "):
            prefix = "export "
            body = body[len("export ") :].lstrip()
        key, _ = body.split("=", 1)
        output_lines.append(f"{prefix}{key.strip()}=")
    return "\n".join(output_lines) + "\n"


def _cmd_check(args: argparse.Namespace) -> int:
    env_path = Path(args.env)
    example_path = Path(args.example)

    if not example_path.exists():
        print(f"Error: example file not found: {example_path}", file=sys.stderr)
        return 2
    if not env_path.exists():
        print(f"Error: env file not found: {env_path}", file=sys.stderr)
        return 2

    result = check_env(env_path, example_path)
    if result.missing:
        print("Missing keys:", ", ".join(result.missing))
    if result.empty:
        print("Empty values:", ", ".join(result.empty))
    if result.extra:
        print("Extra keys:", ", ".join(result.extra))

    if not result.has_errors(strict=args.strict):
        print("OK: environment file matches template.")
        return 0
    return 1


def _cmd_init(args: argparse.Namespace) -> int:
    env_path = Path(args.env)
    output_path = Path(args.output)

    if not env_path.exists():
        print(f"Error: env file not found: {env_path}", file=sys.stderr)
        return 2

    template = generate_example(env_path)
    output_path.write_text(template, encoding="utf-8")
    print(f"Generated {output_path} from {env_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="envguard",
        description="Validate .env files against .env.example templates.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser("check", help="Validate .env against .env.example")
    check_parser.add_argument("--env", default=".env", help="Path to .env file")
    check_parser.add_argument("--example", default=".env.example", help="Path to .env.example file")
    check_parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail on extra undocumented keys or empty values",
    )
    check_parser.set_defaults(func=_cmd_check)

    init_parser = subparsers.add_parser("init", help="Generate .env.example from .env")
    init_parser.add_argument("--env", default=".env", help="Path to source .env file")
    init_parser.add_argument("--output", default=".env.example", help="Path to output file")
    init_parser.set_defaults(func=_cmd_init)

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
