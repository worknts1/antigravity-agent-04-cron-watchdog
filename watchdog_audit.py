import subprocess
from pathlib import Path


def audit_workspace(root: Path, max_file_mb: float = 5.0) -> dict:
    env_files = []
    large_files = []
    test_files = []

    for p in root.rglob("*"):
        if not p.is_file() or any(part in {".git", "node_modules", ".next", "__pycache__"} for part in p.parts):
            continue
        rel = str(p.relative_to(root))
        if p.name == ".env" or (p.name.startswith(".env.") and p.name != ".env.example"):
            env_files.append(rel)
        size_mb = p.stat().st_size / (1024 * 1024)
        if size_mb > max_file_mb:
            large_files.append((rel, round(size_mb, 2)))
        if "test" in p.name.lower():
            test_files.append(rel)

    return {
        "env_files": env_files,
        "large_files": large_files,
        "test_count": len(test_files),
        "status": "ALERT" if (env_files or large_files) else "HEALTHY",
    }


def write_report(root: Path, out_md: Path) -> dict:
    res = audit_workspace(root)
    lines = [
        "# Weekly Repo Watchdog Report",
        "",
        f"- **Status:** `{res['status']}`",
        f"- **Test Files Detected:** {res['test_count']}",
        f"- **Exposed .env Files:** {len(res['env_files'])}",
        f"- **Oversized Files (>5MB):** {len(res['large_files'])}",
    ]
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return res
