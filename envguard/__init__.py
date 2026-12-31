"""envguard - Validate .env files against .env.example."""

from .cli import CheckResult, check_env, generate_example, parse_env_file

__all__ = ["CheckResult", "check_env", "generate_example", "parse_env_file"]
__version__ = "0.1.0"
