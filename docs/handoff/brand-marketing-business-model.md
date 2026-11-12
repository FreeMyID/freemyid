# Handoff: business model v1 (brand-marketing, Jordan Ellis)

Date: 2026-11-11. Branch `integrate/business-model` (worktree `.claude/worktrees/business-model`), not pushed.
Deliverable: `docs/business/BUSINESS_MODEL_V1.md` (internal draft, nothing public). Pointer added to `docs/ROADMAP.md` section 2, marked PROPOSED; the decided 11-07 rows are untouched.

## Headline
- Founding price (buy before 1.0, locked while subscribed) = the 11-07 prices: Plus $39/yr or $4.99/mo, Family $69/yr.
- Standard price from 1.0 (PROPOSED): Plus $49/yr or $5.99/mo, Family $89/yr.
- Gross margin per tier is 78 to 87% [estimate]. Break-even is about 160 paying households for running costs, or about 500 including the audit and legal set-up paid back over 2 years.
- Base scenario: 1,315 paying households and about $83k ARR at month 24 [estimate].

## Owner decisions (each with a recommendation; detail in section 10)
| # | Decision | Recommendation |
|---|---|---|
| D5 | Final prices | Founding = 11-07 prices, locked; standard $49 / $5.99 / $89 from 1.0 |
| D4 | Merchant of record | Paddle (5% + 50¢, tax and chargebacks included); first confirm pause, card-update emails, prepaid products and discount codes |
| D3 | Entity | Single-member LLC during 0.6, own bank account and EIN; attorney check |
| L-1 | Lifetime licence | No; a two-year prepaid key that never auto-renews instead |
| L-2 | Launch pricing | Founding price until 1.0, no countdown |
| L-3 | B2B timing | Self-serve bulk key packs at 1.0; white-label and partner portal in 1.x; free keys for safety organisations at 1.0 |
| L-4 | Mail allowance | Plus 10 letters/yr, Family 30 shared, top-up 10 for $12 at cost; no certified mail in v1 |
| L-5 | Paid ads | None in v1 (estimated CAC about $175 against an estimated LTV of about $137) |
| L-6 | Referral reward | Referrer gets 2 months, new buyer 1 month, capped at 12 months a year, after the refund window |
| D17 | Support at launch | Agents draft, owner approves, shrinking per bar 9 |

## Change requests
- **CR-1 (Morgan, privacy design, before the mail add-on is sold):** mailed letters carry the person's name and address to the print-and-mail vendor, and through our Worker if it holds the vendor's API key. That is an exception to "nothing sent to us". Needed: opt-in, pass-through without storage, vendor named on the transparency page, minimum vendor retention, and public wording that names the exception. Copy in POSITIONING/MARKETING_COPY must be adjusted when mailing ships.
- **CR-2 (Morgan/Dana, licence design):** refund-revoked key ids published in the signed feed, so a refunded key drops to Free (BUSINESS_MODEL section 9). Two-click cancel and pause from the app need a key-id-to-subscription mapping that holds ids only.

## Open items
- Verify before any public use: DeleteMe and OneRep prices (SECONDARY), Optery family prices, the Paddle features listed above, ABA Model Rule 7.2 wording, California automatic-renewal "save offer" limits, and FTC endorsement wording for referral codes (attorney, D6).
- The owner fills in their real agent-tooling cost (the model uses $2,400 a year as an example).
- Re-size the mail allowance after 3 months of real letter counts.
- No WR filed: nothing is public until the paid tier is announced (WR-69 is still held).
