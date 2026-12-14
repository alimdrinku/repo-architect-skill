#!/usr/bin/env python3
"""Zero-dependency GitHub & local repository snapshot extractor for AI Architects."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    "dist",
    "build",
    ".next",
    ".nuxt",
    "target",
    "vendor",
    ".idea",
    ".vscode",
    "coverage",
    ".pytest_cache",
    ".mypy_cache",
    ".cache",
}

IGNORE_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg", ".pdf",
    ".zip", ".tar", ".gz", ".7z", ".rar", ".exe", ".dll", ".so", ".dylib",
    ".bin", ".dat", ".sqlite", ".db", ".mp4", ".mp3", ".wav", ".woff",
    ".woff2", ".ttf", ".eot", ".pyc", ".pyo", ".class", ".jar", ".lock",
}

PRIORITY_FILENAMES = {
    "readme.md",
    "readme",
    "contributing.md",
    "license",
    "license.md",
    "security.md",
    "architecture.md",
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "cargo.toml",
    "go.mod",
    "pom.xml",
    "build.gradle",
    "gemfile",
    "composer.json",
    "dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "makefile",
    ".env.example",
    ".env.sample",
    ".env.template",
    "tsconfig.json",
    "next.config.js",
    "next.config.mjs",
    "vite.config.ts",
    "vite.config.js",
}

ENTRY_POINT_STEMS = {
    "main", "app", "index", "server", "cli", "manage", "wsgi", "asgi", "mod", "lib"
}

MAX_FILE_BYTES = 16_000
MAX_TOTAL_CHARS = 85_000
MAX_TREE_LINES = 350


def is_valid_github_url(url: str) -> bool:
    pattern = r"^https?://(www\.)?github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(/.*)?$"
    return bool(re.match(pattern, url.strip()))


def normalize_github_url(url: str) -> str:
    clean = url.strip().rstrip("/")
    clean = re.sub(r"/(tree|blob)/.*$", "", clean)
    if not clean.endswith(".git"):
        clean += ".git"
    return clean


def build_tree(root: Path) -> tuple[list[str], dict[str, int]]:
    tree_lines = []
    ext_counts: dict[str, int] = {}

    for current_root, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".git"))
        files = sorted(files)
        rel_root = Path(current_root).relative_to(root)
        depth = 0 if str(rel_root) == "." else len(rel_root.parts)
        indent = "  " * depth

        if str(rel_root) != ".":
            tree_lines.append(f"{indent}{rel_root.name}/")

        sub_indent = "  " * (depth + 1) if str(rel_root) != "." else ""
        for fname in files:
            ext = Path(fname).suffix.lower() or "<no-ext>"
            ext_counts[ext] = ext_counts.get(ext, 0) + 1
            if len(tree_lines) < MAX_TREE_LINES:
                tree_lines.append(f"{sub_indent}{fname}")

    if len(tree_lines) >= MAX_TREE_LINES:
        tree_lines.append("... [directory tree truncated at 350 entries] ...")

    return tree_lines, ext_counts


def score_file(rel_path: Path) -> int:
    name_lower = rel_path.name.lower()
    stem_lower = rel_path.stem.lower()
    depth = len(rel_path.parts)

    if name_lower in PRIORITY_FILENAMES:
        return 100 - depth
    if any(part.startswith(".github") for part in rel_path.parts) and rel_path.suffix in {".yml", ".yaml"}:
        return 85 - depth
    if stem_lower in ENTRY_POINT_STEMS and depth <= 3:
        return 80 - depth
    if any(k in name_lower for k in ("auth", "security", "config", "route", "schema", "model", "middleware")):
        return 70 - depth
    if depth <= 2:
        return 50 - depth
    return 10


def collect_key_files(root: Path) -> list[tuple[str, str]]:
    candidates: list[tuple[int, Path]] = []

    for current_root, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for fname in files:
            full_path = Path(current_root) / fname
            ext = full_path.suffix.lower()
            if ext in IGNORE_EXTENSIONS and fname.lower() not in PRIORITY_FILENAMES:
                continue
            rel_path = full_path.relative_to(root)
            candidates.append((score_file(rel_path), full_path))

    candidates.sort(key=lambda item: (-item[0], str(item[1])))

    extracted = []
    total_chars = 0

    for _, full_path in candidates:
        if total_chars >= MAX_TOTAL_CHARS:
            break
        try:
            if full_path.stat().st_size > MAX_FILE_BYTES * 4:
                continue
            raw = full_path.read_bytes()
            if b"\x00" in raw[:1024]:
                continue
            text = raw.decode("utf-8", errors="replace")
            if len(text) > MAX_FILE_BYTES:
                text = text[:MAX_FILE_BYTES] + "\n... [truncated for token budget] ..."
            rel_str = str(full_path.relative_to(root))
            extracted.append((rel_str, text))
            total_chars += len(text)
        except OSError:
            continue

    return extracted


def detect_risk_signals(root: Path) -> list[str]:
    signals = []
    secret_patterns = [
        (r"AKIA[0-9A-Z]{16}", "Potential AWS Access Key ID"),
        (r"sk-[A-Za-z0-9]{20,}", "Potential OpenAI/Stripe Secret Key"),
        (r"ghp_[A-Za-z0-9]{36}", "Potential GitHub Personal Access Token"),
        (r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----", "Private cryptographic key committed"),
        (r"(?i)(password|secret|api_key|token)\s*=\s*['\"][^'\"]{8,}['\"]", "Hardcoded credential assignment"),
    ]

    for current_root, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for fname in files:
            full_path = Path(current_root) / fname
            rel_str = str(full_path.relative_to(root))
            if fname == ".env" or (fname.startswith(".env.") and fname not in {".env.example", ".env.sample", ".env.template"}):
                signals.append(f"[HIGH] Committed environment file detected: `{rel_str}`")
            if full_path.suffix.lower() in IGNORE_EXTENSIONS:
                continue
            try:
                if full_path.stat().st_size > 200_000:
                    continue
                content = full_path.read_text(encoding="utf-8", errors="ignore")
                for pattern, label in secret_patterns:
                    if re.search(pattern, content):
                        signals.append(f"[CRITICAL] {label} pattern matched in `{rel_str}`")
            except OSError:
                continue

    return signals[:30]


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python3 fetch_repo.py <github_url_or_local_path>", file=sys.stderr)
        sys.exit(1)

    target = sys.argv[1].strip()
    temp_dir = None

    try:
        if target in {".", "./"} or os.path.exists(target):
            repo_root = Path(target).resolve()
            source_label = f"Local directory: {repo_root.name}"
        elif is_valid_github_url(target):
            clone_url = normalize_github_url(target)
            temp_dir = tempfile.mkdtemp(prefix="repo_architect_")
            repo_root = Path(temp_dir) / "repo"
            result = subprocess.run(
                ["git", "clone", "--depth", "1", "--single-branch", clone_url, str(repo_root)],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if result.returncode != 0:
                print(f"Error cloning repository: {result.stderr.strip()}", file=sys.stderr)
                sys.exit(1)
            source_label = target
        else:
            print("Error: Provide a valid public GitHub repository URL or an existing local path.", file=sys.stderr)
            sys.exit(1)

        tree_lines, ext_counts = build_tree(repo_root)
        risk_signals = detect_risk_signals(repo_root)
        key_files = collect_key_files(repo_root)

        print(f"# REPOSITORY SNAPSHOT: {source_label}\n")
        print("## 1. FILE EXTENSION DISTRIBUTION")
        print(json.dumps(dict(sorted(ext_counts.items(), key=lambda x: -x[1])[:20]), indent=2))
        print("\n## 2. AUTOMATED SECURITY & HYGIENE SIGNALS")
        if risk_signals:
            for sig in risk_signals:
                print(f"- {sig}")
        else:
            print("- No obvious committed `.env` files or high-entropy key patterns matched.")

        print("\n## 3. DIRECTORY STRUCTURE")
        print("```text")
        print("\n".join(tree_lines))
        print("```")

        print("\n## 4. KEY ARCHITECTURAL & CONFIGURATION FILES")
        for rel_path, content in key_files:
            print(f"\n### FILE: `{rel_path}`")
            print("```")
            print(content)
            print("```")

    finally:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
