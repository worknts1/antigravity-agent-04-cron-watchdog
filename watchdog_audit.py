import argparse
import ast
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".next", "__pycache__", ".venv", "venv", "dist", "build"}


def check_python_syntax(py_files: list[Path], root: Path) -> list[str]:
    errors = []
    for p in py_files:
        try:
            ast.parse(p.read_text(encoding="utf-8", errors="ignore"), filename=str(p))
        except SyntaxError as exc:
            rel = str(p.relative_to(root)).replace("\\", "/")
            errors.append(f"{rel}:{exc.lineno}: {exc.msg}")
    return errors


def check_git_dirty(root: Path) -> list[str]:
    if not (root / ".git").exists():
        return []
    try:
        proc = subprocess.run(
            ["git", "status", "--short"],
            cwd=str(root),
            text=True,
            capture_output=True,
            timeout=15,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip().splitlines()[:25]
    except (OSError, subprocess.SubprocessError):
        pass
    return []


def detect_test_command(root: Path) -> str | None:
    if (root / "tests").is_dir() and any((root / "tests").glob("test_*.py")):
        return f'"{sys.executable}" -m unittest discover -s tests -v'
    pkg = root / "package.json"
    if pkg.exists():
        try:
            scripts = json.loads(pkg.read_text(encoding="utf-8")).get("scripts", {})
            if "test" in scripts:
                return "npm test"
        except (OSError, json.JSONDecodeError):
            pass
    return None


def run_test_command(root: Path, command: str) -> dict:
    try:
        proc = subprocess.run(
            command,
            cwd=str(root),
            shell=True,
            text=True,
            capture_output=True,
            timeout=120,
        )
        output = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        tail = "\n".join(output.splitlines()[-20:])
        return {"command": command, "passed": proc.returncode == 0, "exit_code": proc.returncode, "output_tail": tail}
    except subprocess.TimeoutExpired:
        return {"command": command, "passed": False, "exit_code": -1, "output_tail": "Timed out after 120s"}


def audit_workspace(
    root: Path,
    max_file_mb: float = 5.0,
    run_tests_cmd: str | None = None,
    auto_test: bool = False,
    check_git: bool = False,
) -> dict:
    env_files = []
    large_files = []
    test_files = []
    py_files = []

    for p in sorted(root.rglob("*")):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts):
            continue
        rel = str(p.relative_to(root)).replace("\\", "/")
        if p.name == ".env" or (p.name.startswith(".env.") and p.name != ".env.example"):
            env_files.append(rel)
        size_mb = p.stat().st_size / (1024 * 1024)
        if size_mb > max_file_mb:
            large_files.append((rel, round(size_mb, 2)))
        if "test" in p.name.lower():
            test_files.append(rel)
        if p.suffix == ".py":
            py_files.append(p)

    syntax_errors = check_python_syntax(py_files, root)
    git_dirty = check_git_dirty(root) if check_git else []

    cmd = run_tests_cmd or (detect_test_command(root) if auto_test else None)
    test_result = run_test_command(root, cmd) if cmd else None

    alerts = bool(env_files or large_files or syntax_errors or (test_result and not test_result["passed"]))
    return {
        "root": str(root),
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "env_files": env_files,
        "large_files": large_files,
        "syntax_errors": syntax_errors,
        "test_count": len(test_files),
        "git_dirty": git_dirty,
        "test_result": test_result,
        "status": "ALERT" if alerts else "HEALTHY",
    }


def write_report(root: Path, out_md: Path, **audit_kwargs) -> dict:
    res = audit_workspace(root, **audit_kwargs)
    lines = [
        "# Repo Watchdog Report",
        "",
        f"- **Generated:** {res['timestamp_utc']}",
        f"- **Status:** `{res['status']}`",
        f"- **Test Files Detected:** {res['test_count']}",
        f"- **Exposed `.env` Files:** {len(res['env_files'])}",
        f"- **Oversized Files (>5MB):** {len(res['large_files'])}",
        f"- **Python Syntax Errors:** {len(res['syntax_errors'])}",
    ]
    if res["env_files"]:
        lines += ["", "## Exposed .env Files"] + [f"- `{f}`" for f in res["env_files"]]
    if res["large_files"]:
        lines += ["", "## Oversized Files"] + [f"- `{f}` ({mb} MB)" for f, mb in res["large_files"]]
    if res["syntax_errors"]:
        lines += ["", "## Python Syntax Errors"] + [f"- `{e}`" for e in res["syntax_errors"]]
    if res["git_dirty"]:
        lines += ["", "## Uncommitted Git Changes"] + [f"- `{g}`" for g in res["git_dirty"]]
    if res["test_result"]:
        tr = res["test_result"]
        lines += [
            "",
            f"## Test Suite Execution (`{'PASS' if tr['passed'] else 'FAIL'}`, exit {tr['exit_code']})",
            f"- Command: `{tr['command']}`",
            "```text",
            tr["output_tail"] or "(no output)",
            "```",
        ]
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="QuantaScale 24/7 Repo Watchdog Audit")
    parser.add_argument("--root", default=".", help="Repository root to audit")
    parser.add_argument("--out", default="WATCHDOG_REPORT.md", help="Output markdown report path")
    parser.add_argument("--run-tests", default=None, help="Explicit test command to run")
    parser.add_argument("--auto-test", action="store_true", help="Auto-detect and run unittest or npm test")
    parser.add_argument("--check-git", action="store_true", help="Report uncommitted git changes")
    parser.add_argument("--fail-on-alert", action="store_true", help="Exit 1 when status is ALERT")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    res = write_report(
        root,
        Path(args.out),
        run_tests_cmd=args.run_tests,
        auto_test=args.auto_test,
        check_git=args.check_git,
    )
    print(f"WATCHDOG {res['status']} -> {args.out}")
    return 1 if (args.fail_on_alert and res["status"] == "ALERT") else 0


if __name__ == "__main__":
    sys.exit(main())
