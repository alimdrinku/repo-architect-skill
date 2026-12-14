# Senior Software Architect Review: `<REPO_NAME>`

> **Repository:** `<REPO_URL>`  
> **Primary Stack:** `<LANGUAGES_AND_FRAMEWORKS>`  
> **Architecture Style:** `<e.g., Modular Monolith / Full-Stack Next.js / CLI Tool / Microservices>`  

---

## 1. System Architecture & Data Flow
- **High-Level Overview:** Summarize what the system does, who it serves, and its core architectural pattern.
- **Core Entry Points:** List the exact entry files (e.g., `src/index.ts`, `app/main.py`) and how requests/data flow through the system.
- **Key External Integrations:** Databases, caches, message queues, third-party APIs, and SDKs detected in manifests.

```mermaid
flowchart TD
    Client[Client / User] --> Entry[Entry Point]
    Entry --> Core[Core Logic / Services]
    Core --> Data[(Storage / External APIs)]
```
*(Customize the Mermaid diagram above to reflect the actual modules, routes, and data stores found in the repository.)*

---

## 2. Folder Structure Analysis
| Path | Responsibility | Architectural Assessment |
|---|---|---|
| `<dir/>` | `<What this folder owns>` | `<Clean separation / Tightly coupled / Missing tests>` |

- **What Works Well:** Highlight clean boundaries, modularity, or strong conventions.
- **Structural Anti-Patterns / Tech Debt:** Flag god files, mixed concerns (e.g., DB queries inside UI components), circular dependencies, or dead code.

---

## 3. Security & Risk Review
*(Apply `references/security-rubric.md`. Include exact file paths for every finding.)*

| Severity | Category | File / Location | Finding & Remediation |
|---|---|---|---|
| **CRITICAL / HIGH / MEDIUM / LOW** | `<Secrets / Auth / Injection / Supply Chain>` | `<path/to/file>` | `<Concise issue description + exact fix>` |

- **Security Positives:** Note existing safeguards (e.g., `.gitignore` rules, parameterized queries, Zod/Pydantic validation, CI scanning).

---

## 4. Missing Documentation & Developer Experience (DX)
| Artifact | Status | Notes / Action Needed |
|---|---|---|
| `README.md` | Present / Incomplete / Missing | `<Assessment>` |
| `.env.example` | Present / Missing | `<List undocumented env vars found in code>` |
| `CONTRIBUTING.md` | Present / Missing | `<Assessment>` |
| `LICENSE` | Present / Missing | `<License type or missing warning>` |
| API / Architecture Docs | Present / Missing | `<Assessment>` |

---

## 5. Verified Setup & Quickstart Instructions
*(Only include commands verified directly from `package.json`, `pyproject.toml`, `Makefile`, `Dockerfile`, or `README.md`.)*

### Prerequisites
- `<Runtime & version, e.g., Node.js >= 20, Python >= 3.11, Docker>`

### Local Installation & Run
```bash
# 1. Clone the repository
git clone <REPO_URL>
cd <REPO_NAME>

# 2. Install dependencies
<verified install command>

# 3. Configure environment
<verified env setup command>

# 4. Run development server / CLI
<verified run command>

# 5. Run test suite
<verified test command>
```

---

## 6. Contributor Onboarding Guide
- **Recommended Reading Order (First 30 Minutes):**
  1. `<file_1>` — `<why read this first>`
  2. `<file_2>` — `<core logic / routing>`
  3. `<file_3>` — `<data layer / tests>`
- **Safe Extension Points:** Where new features, plugins, or endpoints can be added cleanly without refactoring core modules.
- **High-Impact "Good First Issues":**
  1. `<Concrete improvement #1 grounded in repo gaps>`
  2. `<Concrete improvement #2 grounded in repo gaps>`
  3. `<Concrete improvement #3 grounded in repo gaps>`
