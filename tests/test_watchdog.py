import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from watchdog_audit import audit_workspace, write_report  # noqa


class TestWatchdog(unittest.TestCase):
    def test_healthy_and_alert_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "test_app.py").write_text("assert True\n", encoding="utf-8")
            (root / ".env.example").write_text("KEY=\n", encoding="utf-8")
            res1 = write_report(root, root / "WATCHDOG_REPORT.md")
            self.assertEqual(res1["status"], "HEALTHY")
            self.assertEqual(res1["test_count"], 1)

            (root / ".env").write_text("SECRET=123\n", encoding="utf-8")
            res2 = audit_workspace(root)
            self.assertEqual(res2["status"], "ALERT")
            self.assertIn(".env", res2["env_files"])


if __name__ == "__main__":
    unittest.main()
