import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from watchdog_audit import audit_workspace, main as watchdog_main, write_report  # noqa


class TestWatchdog(unittest.TestCase):
    def test_healthy_env_syntax_and_passing_tests(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tests_dir = root / "tests"
            tests_dir.mkdir()
            (tests_dir / "test_ok.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_p(self): self.assertTrue(True)\n",
                encoding="utf-8",
            )
            (root / ".env.example").write_text("KEY=\n", encoding="utf-8")
            report = root / "WATCHDOG_REPORT.md"
            res = write_report(root, report, auto_test=True)
            self.assertEqual(res["status"], "HEALTHY")
            self.assertTrue(res["test_result"]["passed"])
            self.assertIn("Test Suite Execution (`PASS`", report.read_text(encoding="utf-8"))

    def test_alerts_on_env_syntax_error_and_failing_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("SECRET=123\n", encoding="utf-8")
            (root / "broken.py").write_text("def broken(:\n", encoding="utf-8")
            res = audit_workspace(root, run_tests_cmd=f'"{sys.executable}" -c "import sys; sys.exit(2)"')
            self.assertEqual(res["status"], "ALERT")
            self.assertIn(".env", res["env_files"])
            self.assertEqual(len(res["syntax_errors"]), 1)
            self.assertFalse(res["test_result"]["passed"])
            self.assertEqual(watchdog_main(["--root", tmp, "--out", str(root / "R.md"), "--fail-on-alert"]), 1)


if __name__ == "__main__":
    unittest.main()
