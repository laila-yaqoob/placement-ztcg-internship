# Security Policy

## Reporting a vulnerability
Use GitHub's private vulnerability reporting (Security tab > Report a vulnerability).
Do not open a public issue. We aim to acknowledge reports within 3 working days.

## Secret hygiene
- Secrets live in `.env` (git-ignored) or GitHub Actions secrets, never in code.
- Gitleaks runs at pre-commit; Gitleaks and TruffleHog run in CI on every push and PR.
- Allowlist entries must be narrow (specific file and pattern) and reviewed.

## If a secret leaks
1. Revoke and rotate it immediately.
2. Check access logs for misuse.
3. Remove it from git history (`git filter-repo`) and force-push.
4. Record the incident and the fix.

## Branch protection
Protect `main`: require pull requests, passing secret-scan checks and signed commits.
