"""Configuration security regression tests; subprocesses isolate dotenv and import state."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ("SECRET_KEY", "RADIUS_SECRET", "ADMIN_USERNAME", "ADMIN_PASSWORD")
TEST_VALUES = {
    "SECRET_KEY": "unit-test-secret-key",
    "RADIUS_SECRET": "unit-test-radius-secret",
    "ADMIN_USERNAME": "unit-test-admin",
    "ADMIN_PASSWORD": "unit-test-admin-password",
}


class RequiredConfigurationTests(unittest.TestCase):
    def run_config_import(self, overrides=None):
        env = os.environ.copy()
        for name in (*REQUIRED, "DB_PASSWORD"):
            env.pop(name, None)
        env.update({"DB_PASSWORD": "unit-test-database-password"})
        env.update(TEST_VALUES)
        if overrides:
            for name, value in overrides.items():
                if value is None:
                    env.pop(name, None)
                else:
                    env[name] = value
        env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
        with tempfile.TemporaryDirectory() as cwd:
            return subprocess.run(
                [sys.executable, "-c", "import config"],
                cwd=cwd,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_each_required_secret_fails_when_missing(self):
        for name in REQUIRED:
            with self.subTest(name=name):
                result = self.run_config_import({name: None})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"{name} is required", result.stderr)

    def test_each_required_secret_fails_when_blank_or_whitespace(self):
        for name in REQUIRED:
            for value in ("", "   ", "\t"):
                with self.subTest(name=name, value=repr(value)):
                    result = self.run_config_import({name: value})
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(f"{name} is required", result.stderr)

    def test_configuration_loads_when_all_required_values_are_supplied(self):
        result = self.run_config_import()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_database_password_remains_required(self):
        env = os.environ.copy()
        for name in REQUIRED:
            env.pop(name, None)
        env.pop("DB_PASSWORD", None)
        env.update(TEST_VALUES)
        env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run(
                [sys.executable, "-c", "import config"],
                cwd=cwd,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DB_PASSWORD is not set", result.stderr)


if __name__ == "__main__":
    unittest.main()
