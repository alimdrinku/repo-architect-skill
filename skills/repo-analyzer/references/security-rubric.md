# Senior Architect Security & Risk Audit Rubric

Evaluate the repository against every category below. Only report issues backed by concrete file paths and code evidence. If a check cannot be verified from available files, mark it as `Unverified / Needs Manual Check`.

## 1. Secrets & Sensitive Configuration
- **Committed `.env` files:** Check if `.env`, `.env.local`, or `.env.production` are tracked in Git instead of ignored via `.gitignore`.
- **Hardcoded Credentials:** Look for API keys, JWT secrets, database connection strings with embedded passwords, private keys (`BEGIN PRIVATE KEY`), or cloud tokens.
- **Missing `.env.example`:** Flag if code references `process.env.*` / `os.environ` without documenting required variables safely.

## 2. Authentication & Access Control
- **Missing Auth Middleware:** Check API routes, admin endpoints, or mutations for missing authentication/authorization guards.
- **Insecure Session/Token Handling:** Look for hardcoded JWT secrets, `algorithm="none"`, missing token expiration, or sensitive tokens stored insecurely.
- **Overly Permissive CORS:** Flag `Access-Control-Allow-Origin: *` paired with credentials or sensitive endpoints.

## 3. Injection & Unsafe Execution
- **SQL / NoSQL Injection:** Flag raw string interpolation inside database queries instead of parameterized queries/ORMs.
- **Command / Code Injection:** Flag `eval()`, `exec()`, `child_process.exec()`, or `subprocess.run(..., shell=True)` receiving user-controlled input.
- **XSS & Unsafe Rendering:** Flag `dangerouslySetInnerHTML`, `innerHTML`, or unescaped template rendering.
- **Path Traversal & SSRF:** Flag unvalidated file paths passed to `fs.readFile`/`open()` or unvalidated user URLs passed to server-side HTTP clients.

## 4. Dependency & Supply Chain Hygiene
- **Missing Lockfiles:** Check whether `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `poetry.lock`, `uv.lock`, or `Cargo.lock` is present for deterministic builds.
- **Unpinned or Risky Dependencies:** Note wildcards (`*`, `latest`) or deprecated packages in dependency manifests.
- **Container & CI Security:** Check `Dockerfile` for running as `root` without a non-root `USER`, or GitHub Actions workflows with overly broad `permissions: write-all`.

## Severity Classification
- **CRITICAL:** Exploitable vulnerability or exposed production secret requiring immediate remediation.
- **HIGH:** Significant security flaw (missing auth on sensitive route, SQL/command injection risk, committed `.env`).
- **MEDIUM:** Defense-in-depth weakness (permissive CORS, missing rate limiting, running Docker as root, missing lockfile).
- **LOW / INFO:** Hardening recommendations and best-practice improvements.
