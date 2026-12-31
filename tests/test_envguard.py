"""Unit tests for envguard."""

import tempfile
import unittest
from pathlib import Path

from envguard.cli import check_env, generate_example, main, parse_env_file


class EnvGuardTests(unittest.TestCase):
    def test_parse_env_file_handles_comments_quotes_and_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(
                '# Database config\nexport DB_HOST="localhost"\nAPI_KEY=\'secret123\'\nEMPTY=\n',
                encoding="utf-8",
            )
            parsed = parse_env_file(env_file)
            self.assertEqual(
                parsed,
                {"DB_HOST": "localhost", "API_KEY": "secret123", "EMPTY": ""},
            )

    def test_check_env_detects_missing_extra_and_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            example_file = Path(tmp) / ".env.example"
            example_file.write_text("DB_HOST=\nAPI_KEY=\nPORT=\n", encoding="utf-8")
            env_file.write_text("DB_HOST=localhost\nAPI_KEY=\nDEBUG=true\n", encoding="utf-8")

            result = check_env(env_file, example_file)
            self.assertEqual(result.missing, ["PORT"])
            self.assertEqual(result.empty, ["API_KEY"])
            self.assertEqual(result.extra, ["DEBUG"])
            self.assertTrue(result.has_errors(strict=False))

    def test_generate_example_strips_values(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text("# App\nPORT=8080\nSECRET=topsecret\n", encoding="utf-8")

            output = generate_example(env_file)
            self.assertEqual(output, "# App\nPORT=\nSECRET=\n")

    def test_cli_check_passes_when_matching(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            example_file = Path(tmp) / ".env.example"
            example_file.write_text("PORT=\n", encoding="utf-8")
            env_file.write_text("PORT=3000\n", encoding="utf-8")

            exit_code = main(["check", "--env", str(env_file), "--example", str(example_file), "--strict"])
            self.assertEqual(exit_code, 0)


if __name__ == "__main__":
    unittest.main()
