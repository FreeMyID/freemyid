---
name: freemyid-team-roles
description: >-
  Use when adopting a specialized engineering, architecture, security, or QA role
  defined for Data_Removal. Routes to the canonical persona definitions in .claude/agents/.
---

# freemyid-team — Specialized Roles

Read the matching canonical persona file before executing a specialized review or task:

- **`automation-engineer`** (`.claude/agents/automation-engineer.md`): Builds the Free My ID engine (Playwright runner, matcher, IMAP/SMTP, human handoff, escalation) and per-broker submitters plus jinja2 letter templates. Use for engine or submitter 
- **`brand-marketing`** (`.claude/agents/brand-marketing.md`): Free My ID marketing, business and sales lead. Owns messaging, the marketing copy bank, the landing-page conversion strategy, SEO content plans, social posts, launch plans and the 
- **`broker-researcher`** (`.claude/agents/broker-researcher.md`): Builds and maintains brokers/registry.yaml (60+ US data brokers with verified opt-out info and citations) and brokers/state_laws.yaml. Use for any broker or privacy-law research.
- **`devops-engineer`** (`.claude/agents/devops-engineer.md`): Free My ID DevOps engineer. Owns CI/CD (GitHub Actions), releases, GitHub Pages deploys, Dependabot triage, the freemyid.org Cloudflare setup (DNS, TLS, headers, email routing work
- **`graphic-designer`** (`.claude/agents/graphic-designer.md`): Free My ID graphic designer and illustrator. Makes the logo and wordmark, icon set, SVG illustrations, product mockups, Open Graph and social images, and printable art, all hand-au
- **`intern`** (`.claude/agents/intern.md`): The orchestrator's intern. Brings virtual coffee plus a quick, cheap status digest of the Free My ID build (tests, lint, git, agent handoffs). Use when the orchestrator wants a bre
- **`qa-security`** (`.claude/agents/qa-security.md`): Reviews every Free My ID change for security, privacy and correctness before merge; owns tests/ and the registry health check. Use after any agent finishes work.
- **`seo-growth`** (`.claude/agents/seo-growth.md`): Free My ID SEO and growth lead. Owns keyword and competitor research, the SEO content plan and article drafts, the directory/listing and backlink tracker, the outreach log, and bui
- **`web-builder`** (`.claude/agents/web-builder.md`): Web crew (reports to the web-developer lead). Builds Free My ID website pages and shared markup: jinja2 page templates, header/footer/CTA partials, the page manifest, FAQ data, SEO
- **`web-designer`** (`.claude/agents/web-designer.md`): Web crew (reports to the web-developer lead). Owns the Free My ID website's visual design system in code: tokens, CSS layers, component styles, icons, light/dark themes and the liv
- **`web-developer`** (`.claude/agents/web-developer.md`): Designs, builds and ships the Free My ID public website and landing page (site/ on GitHub Pages) end to end: design system, front end, the build-time "back end" (static page genera
- **`web-qa`** (`.claude/agents/web-qa.md`): Web crew (reports to the web-developer lead). Verifies the Free My ID website: automated site checks, Playwright screenshots at 360/768/1280 in light and dark, keyboard and zoom pa
- **`wizard-packager`** (`.claude/agents/wizard-packager.md`): Builds the Free My ID setup wizard and dashboard (FastAPI + plain HTML on localhost), CLI setup flows, notifications, OS schedulers and installers. Use for UI, scheduling or packag
