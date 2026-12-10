# Antigravity / Gemini overlay — Free My ID

## 5-Provider Equal-Peer Authority (Owner Decision 2026-12-10)
Antigravity / Gemini has the **exact same permissions, capabilities, and repository authority** as
Claude Code, OpenAI Codex, xAI Grok Build, and GitHub Copilot. No provider is another provider's
boss. Antigravity may read, edit any part of the repo, run shell commands and tests, review, commit,
and push feature branches under the same engineering and security rules as every other provider.

## Key project rules
1. **Privacy and test data:** Never use, ask for, or invent real people's personal data. Use
   obviously fake people (`Jane Q Testperson, Springfield IL`).
2. **Security:** Never commit secrets, credentials, `.env`, session files, or unencrypted personal
   data. Never weaken CSRF/origin checks or network allowlists without explicit review.
3. **User-facing copy:** Follow `docs/POSITIONING.md`: calm, clear language for older,
   non-technical readers; no fear selling; never "guarantee", "erase", or "100%".
4. **Code standards:** Python 3.11+, typed, ruff-clean (100-char lines), tests in `tests/` with
   fake data only. No AI attribution lines in commits or files.

## Antigravity runtime customizations
- `.agents/hooks.json` enforces Free My ID's destructive-command and secret/PII-path guards
  (`PreToolUse`, mirroring `.claude/settings.json`).
- `.agents/plugins/freemyid-team/` exposes all 14 canonical roles from `.claude/agents/`.
- Keep `.claude/`, `.codex/`, `.grok/`, and `CLAUDE.md` intact when updating shared rules.

Context: `AGENTS.md`, `docs/ROADMAP.md`, `docs/POSITIONING.md`, `docs/PLAN_V1.md`, `README.md`.
