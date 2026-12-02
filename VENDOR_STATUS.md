# WO-122 status (Lucia Ferraro, Copilot web-designer)

## Done
- Wrote `docs/vendor/web-contrast-audit.md` (only new file besides this one). Nothing under `web/` changed.
- Reviewed `tokens.css`, `global.css`, `theme.css` and all shared components (`web/src/components/**`) in light and dark; read `web-qa.md` and the two existing tests first and did not repeat them.
- Ratios are **computed** from token hex values (WCAG formula, run as SQL). All text pairs pass AA (lowest 6.45:1). Findings:
  - CA-1 (P2): `onBrand` button hover in dark mode, `#162543` on `#121a26`, 1.15:1 (`button-variants.ts:19`).
  - CA-2 (P2): `Section tone="brand"` (`Section.astro:25`) overrides button text colours; invisible or 1.57:1 buttons if one is placed inside. Page use unverified.
  - CA-3 to CA-7 (P3/notes): light focus ring relies on its inner ring (passes as designed), Copy button disables itself (focus may drop), SmartScreen hard-coded colours (fine), no `forced-colors` rules, decorative borders are 1.2 to 1.55:1.

## Next
- In-house web-designer to decide on CA-1 and CA-2 fixes and check whether any page uses `tone="brand"` with a button.
- Browser pass (360px, 200% zoom, forced colors, real focus order) to turn the "unverified" items into verified ones.

## Questions for the owner
- Shell, glob and grep were blocked in this session (sandbox could not start), so I could not search other pages or run tests/ruff. Please run `grep -rn 'tone="brand"\|onBrand' web/src/pages` to size CA-2.
- No bug in an in-house-only area was found.

## How to test
- Nothing to run: documentation only. No tests or ruff were run (shell unavailable); no code or test files changed.
- Spot-check a ratio: WCAG formula on `#162543` vs `#121a26` gives about 1.15:1 (CA-1).
- Verified: ratios (computed from `tokens.css`). Unverified: everything needing a rendered page (see "Method and limits" in the audit).
