# Agent 04 — 24/7 Local Repo Watchdog (`Scheduled Tasks` Cron Agent, 100% Free Tier)

Part of the **QuantaScale 5 Free Antigravity Agents** collection.

## Why ChatGPT / Claude Web Can't Build This
Web chatbots stop existing the second you close the browser tab—they cannot wake up on a recurring cron schedule on your local machine, scan your private repository, run tests, and notify you with an Artifact report.

## How It Works on Free Antigravity (`Gemini 4 Hydrogen`)
1. Open **Scheduled Tasks** in the Antigravity App Left Sidebar (or run `/schedule`).
2. Set cron `0 9 * * 1` (every Monday 9 AM) using `schedule_config.json` and **Gemini 4 Hydrogen**.
3. The agent runs `watchdog_audit.py`, executes tests, and leaves `WATCHDOG_REPORT.md` in your Artifacts pane.

## Verify Locally
```bash
python -m unittest discover -s tests -v
```
