# Repo Architect Skill (`repo-analyzer`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Validate Skill & Scripts](https://github.com/alimdrinku/repo-architect-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/alimdrinku/repo-architect-skill/actions/workflows/validate.yml)
[![Claude Code Plugin](https://img.shields.io/badge/Claude%20Code-Plugin%20Ready-blueviolet)](https://docs.anthropic.com/en/docs/claude-code)
[![ChatGPT Compatible](https://img.shields.io/badge/ChatGPT-Custom%20GPT%20Ready-10a37f)](chatgpt/custom-gpt-instructions.md)

Turn **Claude Code**, **Claude**, and **ChatGPT** into a **Senior Software Architect** that audits any GitHub repository URL or local codebase and generates an evidence-backed engineering report.

---

## What It Generates

Give your AI assistant any GitHub repository URL (for example: *"Review https://github.com/owner/repo as a senior software architect"*) and receive a structured 6-module report ([see a full sample report](examples/sample-architecture-review.md)):

1. **System Architecture & Data Flow** — Architectural pattern breakdown, entry points, external integrations, and an auto-generated **Mermaid.js diagram**.
2. **Folder Structure Analysis** — Ownership table for every major directory, architectural strengths, and tech-debt warnings.
3. **Security & Risk Review** — Automated secret/key scan plus an OWASP-inspired audit covering auth, injection, CORS, Docker, and lockfiles.
4. **Missing Documentation & DX Audit** — Checks for `README.md`, `.env.example`, `CONTRIBUTING.md`, `LICENSE`, and undocumented environment variables.
5. **Verified Setup & Quickstart** — Exact install, env, build, and test commands extracted directly from real manifests (`package.json`, `pyproject.toml`, `Dockerfile`, `Makefile`).
6. **Contributor Onboarding Guide** — Recommended file reading order, safe extension points, and tailored "Good First Issues."

---

## Installation

### Option 1: Claude Code (Plugin Marketplace — Recommended)
Run these two commands inside Claude Code:
```text
/plugin marketplace add alimdrinku/repo-architect-skill
/plugin install repo-architect-skill@alimdrinku-repo-architect-skill
```

### Option 2: Claude Code / Codex CLI (Manual Global Skill)
Clone the repository and copy `repo-analyzer` into your global skills directory:
```bash
git clone https://github.com/alimdrinku/repo-architect-skill.git
cp -r repo-architect-skill/skills/repo-analyzer ~/.claude/skills/
```

### Option 3: ChatGPT (Custom GPT or Project)
1. Open **ChatGPT -> Explore GPTs -> Create** (or open a **ChatGPT Project**).
2. Paste the contents of [`chatgpt/custom-gpt-instructions.md`](chatgpt/custom-gpt-instructions.md) into the **Instructions** field.
3. Paste any GitHub URL or upload a repository `.zip` archive to generate a full review.

---

## Usage Examples

```text
Review https://github.com/fastapi/fastapi as a senior software architect.
```

```text
Analyze this repository for security risks, missing documentation, and setup instructions: https://github.com/owner/project
```

```text
Review my local codebase as a senior software architect and save the report to ARCHITECTURE_REVIEW.md.
```

---

## How It Prevents Hallucinations

Most AI repo reviewers guess file paths or overflow the context window on large repositories. `repo-analyzer` ships with a **zero-dependency Python snapshot extractor** (`skills/repo-analyzer/scripts/fetch_repo.py`) built strictly with the Python standard library:
- Performs a fast shallow clone (`git clone --depth 1`) in an isolated temporary directory and cleans up automatically.
- Filters out `node_modules`, build artifacts, lockfiles, and binary assets.
- Prioritizes manifests, entry points, auth/config modules, and documentation within a strict token budget.
- Runs pre-flight regex scans for accidentally committed `.env` files and leaked API keys.

---

## Repository Structure

```text
repo-architect-skill/
├── .claude-plugin/
│   └── plugin.json                        # Claude Code 1-command plugin manifest
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   └── bug_report.md                  # Standardized GitHub bug report template
│   └── workflows/
│       └── validate.yml                   # Automated CI validation on push & PR
├── skills/
│   └── repo-analyzer/
│       ├── SKILL.md                       # Core skill prompt & execution workflow
│       ├── scripts/
│       │   └── fetch_repo.py              # Zero-dependency GitHub & local repo extractor
│       └── references/
│           ├── security-rubric.md         # Security & supply-chain audit checklist
│           └── report-template.md         # Standardized 6-section architect template
├── chatgpt/
│   └── custom-gpt-instructions.md         # Ready-to-paste ChatGPT / Custom GPT prompt
├── examples/
│   └── sample-architecture-review.md      # Complete example output for users
├── CONTRIBUTING.md                        # Contributor guidelines & CI checks
├── LICENSE                                # MIT License
└── README.md                              # Documentation & installation guide
```

---

## License
Released under the [MIT License](LICENSE).
