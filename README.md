# Security Repo & Secret Scanner (Week 1)

## Setup
    pip install pre-commit
    pre-commit install
    python scripts/generate_logs.py

## Layout
- `.gitleaks.toml`: default rules plus a narrow allowlist
- `.pre-commit-config.yaml`: scans staged changes before commit
- `.github/workflows/secret-scan.yml`: server-side scan of full history
- `.env.example`: configuration template (placeholders only)
- `scripts/generate_logs.py`: 10,000 synthetic events (git-ignored output)

## Verify the scanner
Create a throwaway file containing a fake, high-entropy token in a known format
(e.g. a made-up GitHub token), `git add` it and try to commit. The hook should
block it. Delete the file afterwards.
