# Handoff: business model v1 (brand-marketing, Jordan Ellis)

Date: 2026-11-11. Branch `integrate/business-model` (worktree `.claude/worktrees/business-model`), not pushed.
Status: **DECIDED** (Jordan, owner-delegated, 2026-11-11). Internal only; nothing is public until the paid tier is announced.

## Files
- `docs/business/BUSINESS_MODEL_V1.md`: the model, with the Decisions table and the owner's to-do list at the top.
- `docs/business/model_v1.py`: reproducible projections (`python3 -I docs/business/model_v1.py`, stdlib only).
- `docs/business/research/`: COMPETITORS, MARKET_AND_CUSTOMERS, CHANNELS, OPS_PAYMENTS_LEGAL (research team inputs, committed under Jordan).
- `docs/ROADMAP.md` section 2: the pointer records the decided rows; the 11-07 rows are kept for history.

## Decisions (one-line reasons in the model)
| # | DECIDED |
|---|---|
| D5 | Founding price before 1.0, kept while subscribed: Plus $39/yr or $4.99/mo, Family $69/yr. Standard from 1.0: $49 / $5.99 / $89 |
| D5a | Two-year prepaid key that never renews: Plus $75 / Family $129 founding ($89 / $159 standard); the gift is "a 2-year licence for someone else" |
| D4 | Paddle, after written approval; fallbacks FastSpring, Stripe Managed Payments, plain Stripe (US only); not Lemon Squeezy |
| D4a | Always "privacy software"; never "identity theft protection" (Paddle and Stripe ban it) |
| D3 | South Carolina single-member LLC during 0.6, commercial registered agent, EIN; Woodruff licence only if inside city limits |
| L-1 | No lifetime licence |
| L-2 | Founding price until 1.0, no countdown |
| L-3 | Bulk key packs at 1.0; white-label in 1.x; free safety-organisation keys at 1.0 |
| L-4 | Mail inside the plan (Plus 10, Family 30); no letter pack, no certified; Lob Developer behind a transit-only relay; opt-in; "nothing stored by us" |
| L-5 | Renewal reminder 30 days ahead (yearly), a yearly reminder for monthly plans; "Cancel now" beside pause; Paddle retention flow off |
| L-6 | No ads that track, no paid ads in v1; one gated $300 newsletter test with its own code |
| L-7 | Referral codes: +1 month new buyer, +2 months referrer after the refund window, cap 12 months a year, disclosure line |
| L-8 | No open affiliate programme; named partners pass their share to members |
| L-9 | Attribution by per-channel Paddle catalog codes, referral codes, Search Console/Bing, store and GitHub counts; no UTM, no beacon |
| L-10 | 90-day quick wins: guides (Radaris + 5 retitles), library/advocate kit + 10 contacts a week, AlternativeTo + Search Console |
| L-11 | Lead offer for the adult child: Family, "Set up Mom and Dad, and everyone else, on one plan" |
| L-12 | Words list (no "AI", no identity-theft wording, no "the only", no pseudo-legal phrases, no fear or alert visuals) |
| L-13 | No senior or regional pricing |
| D17 | Agents draft from templates, owner approves at first, 2 business days |

## Numbers (estimates; model_v1.py)
- Running costs $6,228 a year (OPS table plus the owner's real tooling of $720). One-off costs about $30,130.
- Break-even: **143 paying households** (founding prices; 111 at standard). 488 to also pay back the one-off costs within 2 years.
- Base case at month 24: **887 households, about 1,560 people, $57,200 ARR, gross margin 85%**; cash +$46,800 after running costs, +$16,700 after the one-off costs; payback in month 21.

## Owner to-do (personal; no agent can do these)
1. Get Paddle's written approval of the product description and mailing feature; confirm the 30-day and yearly reminders.
2. File the SC LLC ($110) and get the EIN; open the bank account (free incoming wires).
3. Hire a commercial registered agent.
4. Check Woodruff city limits; get the city licence if inside.
5. Create the AlternativeTo account.
6. Have the attorney check the auto-renewal and checkout-consent wording (D6).
7. Ask SignPath whether a key-gated paid tier qualifies.
8. Smaller: ask Lob for its shortest retention; get insurance quotes once the LLC exists.

## Change requests
- **CR-1 (Morgan; Dana builds, Marcus reviews):** the mail relay per OPS 3.3: opt-in, recipient address only from the signed registry, licence and allowance counted by key id, no logs or storage on that route (with a test), Lob letter id returned to the local evidence record.
- **CR-2 (Morgan/Dana):** a Paddle webhook signs keys holding only the key id, plan, expiry and subscription id. Refund-revoked key ids go into the signed feed. The app's pause and cancel buttons call the Worker, which calls the Paddle API. A "Find my key" page works by order number and stores no email.
- **CR-3 (Morgan, POSITIONING and copy owners):** change "nothing is sent to us" to "nothing is stored by us; if you choose mailed letters, the letter passes through our relay to our print partner", effective when mailing ships. Add D4a ("privacy software", never "identity theft protection") and the L-12 words list to the copy rules. Change the 11-07 "reminder 14 days before renewal" wording everywhere to 30 days.

## Open items
- Re-check before any public use: DeleteMe and OneRep prices (SECONDARY), Permission Slip PLUS price, Paddle's reminder timing, ABA Rule 7.2, FTC endorsement wording for referral codes.
- Re-size the mail allowance after 3 months of real letter counts.
- No WR filed: nothing is public until the paid tier is announced (WR-69 still held). The QW1 `seo:` WR rows are filed when QW1 starts.
