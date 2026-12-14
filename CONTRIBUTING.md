# Contributing to Repo Architect Skill

Thank you for helping improve `repo-architect-skill`!

## Ground Rules
1. **Zero External Dependencies:** `skills/repo-analyzer/scripts/fetch_repo.py` must strictly use the Python 3.9+ standard library so users never need `pip install`.
2. **Cross-Platform Parity:** Improvements to the 6-module output structure or security checklist should be mirrored in both `skills/repo-analyzer/` and `chatgpt/custom-gpt-instructions.md`.
3. **Pass CI Checks:** Ensure `.github/workflows/validate.yml` checks pass locally before opening a pull request:
   ```bash
   python3 -m py_compile skills/repo-analyzer/scripts/fetch_repo.py
   python3 skills/repo-analyzer/scripts/fetch_repo.py .
   ```

## How to Submit a Pull Request
1. Fork the repository and create a feature branch (`git checkout -b feat/your-improvement`).
2. Make your changes and test against at least one real GitHub repository URL.
3. Open a pull request describing the problem solved and sample output improvements.
