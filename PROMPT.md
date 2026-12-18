# Ready-to-Copy Setup & Cron Prompt (Free Tier: Gemini 4 Hydrogen)

## 1. Run Manually on Any Repo Right Now
Copy `watchdog_audit.py` into your project and run:
```bash
python watchdog_audit.py --root . --auto-test --check-git --out WATCHDOG_REPORT.md
```

---

## 2. Set Up 24/7 Weekly/Daily Automation in Antigravity (`/schedule`)
Open **Scheduled Tasks** in Antigravity's Left Sidebar (or type `/schedule`), pick **Gemini 4 Hydrogen**, set cron `0 9 * * 1` (Monday 9 AM) or `0 9 * * *` (daily), and paste:

```text
Run `python watchdog_audit.py --root . --auto-test --check-git --out WATCHDOG_REPORT.md --fail-on-alert`.
Read WATCHDOG_REPORT.md and create a concise Artifact listing any failing tests, Python syntax errors, leaked .env files, >5MB assets, or uncommitted git files. Do not modify code automatically unless I approve.
```
