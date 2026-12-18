# Agent 04 — 24/7 Local Repo Watchdog (`Scheduled Tasks` Cron Agent, 100% Free Tier)

Part of the **QuantaScale 5 Free Antigravity Agents** toolkit.

## Why ChatGPT / Claude Web Can't Build This
Web chatbots stop running the second you close the browser tab—they cannot wake up on a recurring cron schedule on your local machine, execute your test suite, check `git status`, catch leaked `.env` or syntax errors, and notify you with a saved `WATCHDOG_REPORT.md`.

## Real Checks Built Into `watchdog_audit.py`
- Auto-detects and executes `unittest` or `npm test` (`--auto-test` or `--run-tests "..."`)
- Parses every `.py` file via AST to catch `SyntaxError` before deployment
- Flags leaked `.env*` files, `>5MB` oversized files, and uncommitted git changes (`--check-git`)
- Exits `1` on any alert (`--fail-on-alert`) and generates a timestamped `WATCHDOG_REPORT.md`.

## Ready Cron Prompt & Verification
See [`PROMPT.md`](./PROMPT.md) and [`schedule_config.json`](./schedule_config.json).
```bash
python -m unittest discover -s tests -v
```
