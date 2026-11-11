# Free My ID: business model for version 1

Status: DRAFT, internal only. Nothing here is public, and no price, plan or comparison goes on the site until the owner announces the paid tier.
Owner ask (2026-11-11): "for version one, figure out how we make money: what we charge, retention, price points, the model, etc."
Author: Jordan Ellis (brand-marketing, business and sales). Checked 2026-11-11.

How to read the numbers:
- **[cited]** means an outside number, with the source and the date we checked it in section 11.
- **[estimate]** means our own guess. Every estimate says what it rests on, and section 4.5 shows what happens if it is wrong.
- All prices are US dollars.

---

## 0. The short version

- **What we sell:** the signed, daily-updated broker feed plus the automation that uses it (more brokers, faster re-checks, mailed letters with postage paid, the legal-escalation ladder, right-to-know audits). The code stays AGPL and free. Safety features stay free.
- **Who pays:** mostly the adult child setting up their parents (Family), and the tech-wary person who wants it hands-off (Plus).
- **Prices (proposed):** keep the 2026-11-07 prices as a **founding price** for everyone who buys before 1.0, locked for as long as they stay subscribed. From 1.0, new buyers pay a **standard price** that reflects what the product now does (postage, evidence engine, zero-touch): Plus $49 a year or $5.99 a month, Family $89 a year. Section 3.
- **Why it works without staff:** a paid household costs us about $6 to $14 a year in card fees, postage and refunds [estimate], so gross margin is about 80 to 87%. Fixed costs are small: about $7,000 a year including the owner's agent tooling [estimate]. **Break-even is about 160 paying households at founding prices** (about 500 if we also pay back a security audit and the legal set-up over two years). Section 4.
- **What keeps people:** brokers re-list people, so the job never ends; a monthly proof report shows the work; Family ties a household together; annual-by-default with a price lock. Section 5.
- **What we never do:** sell or share data, show ads, take affiliate money from brokers or identity-theft companies, take referral fees from attorneys, fake urgency, or make cancelling hard. Section 1.4.

---

## 1. Revenue streams

### 1.1 What we sell, and what we never sell

| Stream | What the buyer gets | When | Recommendation |
|---|---|---|---|
| **Plus** (one person) | Full feed (400+ brokers, updated daily), every verified automatic route, re-checks every 7 to 30 days, mailed letters with postage included up to a fair-use allowance, full escalation ladder, right-to-know audits (opt-in), helper features | 0.8 | **Yes, the core product** |
| **Family** (up to 6 people, one key) | Everything in Plus for each person, one renewal, helper relay | 0.8 | **Yes, the main seller** (the adult child buying for parents) |
| **Pro** (headless, self-host) | The same key used by file or environment variable | 0.8 | **Yes, included in Plus**, as decided 2026-11-07 |
| **Two-year prepaid key, no auto-renew** | Plus or Family for 24 months, paid once, never renews; a reminder before it ends | 0.8 or 1.0 | **Yes.** Many in our audience distrust subscriptions. This answers "I don't do auto-renew" honestly. It replaces the lifetime-deal idea (1.3). |
| **Gift key** | A prepaid, non-renewing Plus or Family key to give someone | 1.0 | **Yes.** It is the same product as the prepaid key, sold for holidays and birthdays to the adult-child buyer. |
| **Letter top-up** (postage pass-through) | More mailed letters after the yearly allowance, at cost | 0.8, with mailing | **Yes, at cost only.** See 1.2. |
| **Bulk key packs** (self-serve B2B) | 10, 25 or 100 Family or Plus keys on one checkout, volume discount | 1.0 | **Yes.** Business needs no sales staff this way. See 1.5. |
| **Partner and white-label editions** (employers, credit unions, MSPs, insurers, PC makers) | Partner-branded build, seat management, PII-free aggregate stats | 1.x (decision D8) | **Yes, later.** Needs the white-label build and partner portal first. |
| **One-time "privacy check-up"** | A single paid full-feed sweep with a report | not planned | **No.** See 1.3. |
| **Lifetime licence** | Plus forever for one payment | not planned | **No.** See 1.3. |
| **Certified mail** | Letters with USPS proof of mailing | not in v1 | **No in v1** unless the attorney (D6) names a statute where certified mail changes the outcome. At about $7 a letter [cited, PostGrid Starter $6.94], it would be a per-letter pass-through, never included. |

### 1.2 Mailed letters: included allowance, then at cost

The roadmap (bar 9, section 7a) says "the paid plan covers postage; nobody prints or posts anything." Postage is our only real per-letter cost, so the plan needs a limit that is honest and generous.

- **Plus:** up to 10 mailed letters a year included. **Family:** up to 30 a year for the household, shared. [estimate: the median person should need about 2; see 4.3]
- After the allowance, the app offers two choices, side by side: print the letter yourself (free, as Free users do), or buy a **letter top-up: 10 letters for $12**. That is the print-and-mail price plus the card fee, with no markup [cited inputs: PostGrid $1.059 a letter, Paddle 5% + 50¢; 10 × $1.059 + $0.60 + $0.50 = $11.69].
- **Free users** always get the finished letter as a PDF to print and mail themselves. A legal right is never behind a paywall; only the convenience of us mailing it is.

### 1.3 Two one-time products we evaluated and recommend against

**Lifetime licence: no.**
- The paid product is the daily feed and the postage, and both cost us money every year forever. A lifetime price has to guess how long the company and the customer live. If we guess low, the oldest customers become a loss we cannot cut; if we guess high, nobody buys.
- Lifetime deals attract deal-hunters rather than the families we serve, and they pull forward revenue that the feed needs later.
- The real need behind "lifetime" is "I don't want a subscription that renews behind my back." The **two-year prepaid key that never auto-renews** meets that need without the liability.

**One-time "privacy check-up": no.**
- The Free edition already does the scan, and the honest message is that brokers re-list people, so a one-time sweep is not protection. Selling one would contradict our own copy (POSITIONING rule 2).
- It would also cannibalise the annual plan for a smaller amount of money.
- The good part of the idea (a nice one-off gift) is covered by the gift key.

### 1.4 What we will never do (and say so publicly once paid launches)

- **Never sell, rent or share personal data.** We don't hold it: the app keeps it on the person's computer. Payment data stays with the merchant of record and is never joined to app data (0.8 exit test).
- **Never show ads,** in the app, the reports, the extension or the site.
- **Never take affiliate or kickback money** that conflicts with the mission: no payments from data brokers, people-search sites, identity-theft insurance, VPNs, credit-monitoring companies or "background check" services. We may recommend free government tools (credit freezes, the California DROP platform), and we earn nothing for that.
- **Never take attorney referral fees.** The attorney handoff (LEVERAGE V3) is opt-in, per person, and free. Lawyer ethics rules in most states restrict paying anyone for recommending a lawyer (ABA Model Rule 7.2(b), *verify with the attorney, D6*), and owner decision L3 sends any fee arrangement to the attorney first. Our recommendation is simpler: no fee, ever, so our handoff can never look bought.
- **Never charge for safety.** Credit-freeze guides, breach checks, the identity-safety checklists, the address-confidentiality helper and the browser extension stay free for everyone.
- **Never hold a person's own records hostage.** Proof, evidence bundles and complaint drafts that the app has already made stay exportable on Free, including after a paid plan ends.

### 1.5 Business and partner revenue

Bar 9 rules out a sales team, so business revenue has to arrive in a form that needs no staff.

| Partner type | Why they would buy | How (no staff) | When |
|---|---|---|---|
| **Credit unions** | Member perk and fraud prevention; they already teach members about scams | Bulk Family key packs; the credit union emails keys to members itself | Bulk packs at 1.0; a named pilot once the owner has a contact |
| **Employers** (benefit) | Employee safety, especially for staff the public can find (healthcare, schools, local government) | Bulk packs at 1.0; the employer benefit page and onboarding emails in 1.x (ROADMAP 3.12) | 1.0 / 1.x |
| **MSPs and IT shops** | Something useful to resell to small-business clients | Bulk packs at a reseller discount | 1.0 |
| **Insurers** (cyber and identity policies) | A removal tool that does not hold customer PII is easier for them to approve | White-label build, per-member pricing | 1.x |
| **PC makers and security vendors (OEM)** | A privacy app to pre-load or bundle | White-label build and per-install licence | 1.x, only with signing everywhere (bar 3) |
| **Safety organisations** (domestic-violence advocates, address-confidentiality programmes) | Their clients need it most and can least afford it | **Free Plus keys** issued through the organisation; we pay the postage | 1.0, as a mission programme, capped |

**Bulk pack prices (proposed, not public):** 10 to 24 keys at 15% off, 25 to 99 at 25% off, 100 or more at 35% off, annual, self-serve checkout. Larger deals are quoted by email by the owner. [estimate: the discounts match what volume buyers expect; Kanary's Team plan needs 5 seats minimum, cited]

**What B2B must not do:** give the employer or partner any personal data. The partner sees counts only (keys activated, removals sent), never names (ROADMAP 3.12).

---

## 2. Competitor pricing, refreshed 2026-11-11

Method: each vendor's own pricing page, fetched 2026-11-11. Where the vendor page hides prices (loaded by script) or blocked us, the figure comes from a named secondary source and is marked **SECONDARY**. Prices change often with sales and coupons, so re-check before any public comparison. Internal use only. Never use these figures in a disparaging claim (BRAND and the agent brief).

| Service | One person | Family / multi-person | Coverage claimed | Human staff? | Refund / renewal |
|---|---|---|---|---|---|
| **DeleteMe** | $129/yr; 2 years $209; no monthly option (SECONDARY, checked by the source 2026-10-23) | 2 people $229/yr (2 yrs $349); 4 people $329/yr (2 yrs $499) (SECONDARY) | "all major data broker websites", no count; quarterly reports | **Yes**: "our privacy experts take it from there"; a personal DeleteMe expert; phone and chat support | "100% Satisfaction Guarantee", terms not on page; 1-year plans auto-renew; US residents only |
| **Incogni** | Standard $7.99/mo billed yearly ($95.88); $15.98 billed monthly (page FAQ). Unlimited $14.99/mo billed yearly ($179.88) | Family (up to 5) $191.88/yr; Family Unlimited $275.88/yr | 420+ | **Only on Unlimited plans**: "privacy specialists and live phone support" | 30-day money-back on all plans; monthly "cancel anytime" |
| **Optery** | Free Basic $0 (exposure report, self-service tools); Core $39/yr or $3.99/mo; Extended $149/yr or $14.99/mo; Ultimate $249/yr or $24.99/mo (monthly decimals inferred from page text) | Family page: unlimited people, discount grows to 30% off; no prices shown | Core 375+; Extended 555+; Ultimate 620+ | **Extended and Ultimate**: an assigned human Privacy Agent; Core fully automated | 30-day money-back on paid plans; "cancel any time" |
| **Kanary** | Core $250/yr; Advanced $500/yr; no monthly | each family member 50% off (Core $125, Advanced $250) | search engines, brokers, social, AI; monthly scans, weekly/daily extra | "Managed removals", not said whether by people; lists **attorney-general escalation** as a mitigation | not on page |
| **Aura** (identity-theft bundle, removal is one feature) | $12/mo billed yearly; $15 monthly | Couple $22/mo yearly ($29 monthly); Family (5 adults, unlimited kids) $32/mo yearly ($50 monthly) | 425+ brokers, people-search sites, junk-mailers | not stated | 60-day money-back on annual plans only; 14-day free trial |
| **EasyOptOuts** | $19.99/yr | none listed (a business option exists) | 200+; re-scan every 4 months | **No**: "100% automated opt-outs" | full refund within 150 days of sign-up; cancel any time |
| **Privacy Bee** | Essentials about $8/mo, Pro about $16/mo, Signature about $67/mo (all approximate, billed yearly) | "small discounts on multi-person and multi-year plans", no amounts | Essentials 556 people-search sites; Pro and Signature 1,353 | **Pro**: automation plus human analysts (non-US team); **Signature**: US-based W2 analysts in Atlanta | 30-day money-back on Essentials and Pro, not Signature |
| **OneRep** | $99.96/yr ($8.33/mo) or $14.95 monthly; Pro $191.40/yr (SECONDARY, checked by the source 2026-10-23; OneRep's own page returned 403 to us) | Family (6 people) $180/yr or $27.95 monthly; Family Pro $359.40/yr (SECONDARY) | 317 to 876 sites by plan (SECONDARY) | not stated | not checked |
| **Permission Slip** | **Free**: opt-out and deletion requests, request tracking. "Permission Slip PLUS" adds automatic opt-outs from 100+ brokers and bulk requests; price not shown | n/a | 100+ brokers on PLUS | **Yes on PLUS**: "concierge requests" where agents fill in complex forms | n/a |
| **Mozilla Monitor Plus** | **Discontinued**: Mozilla shut it down on 17 Dec 2025. Launch price in 2024 was $8.99/mo billed yearly. The free Mozilla Monitor breach-alert service continues. | n/a | n/a | n/a (it was run with OneRep, which Mozilla ended) | refunds were given to standalone subscribers |

**Changes since our 2026-11-07 table:**
- **Permission Slip, Consumer Reports' free app, now redirects to DeleteMe** ("Permission Slip has joined DeleteMe!"); its free tier remains, with a paid PLUS tier. The page gives no date for the move.
- **Mozilla Monitor Plus is gone** (shut down 17 Dec 2025), so one well-known mid-price option left the market.
- Optery Core now says 375+ sites (was 380+). Incogni's monthly Standard price is $15.98.
- New: OneRep's Family plan covers 6 people for about $180 a year (SECONDARY), the closest match to our 6-person Family.

**What the table tells us (internal, not for publication):**
1. **Almost every big service uses human staff for its higher tiers** (DeleteMe, Incogni Unlimited, Optery Extended and Ultimate, Privacy Bee Pro and Signature, Permission Slip PLUS). Only EasyOptOuts says it is 100% automated, and it is the cheapest. Staff are why the human tiers cost $149 to $800 a year. Our zero-staff design (bar 9) is what lets us price low and still make a margin.
2. **Every paid competitor holds your details on its servers** to act for you. Ours runs on your computer. We can state that structural difference only in those literal terms.
3. **Free tiers exist, but they stop short of broker removals.** Optery Free is a report plus self-service tools. Permission Slip's free tier files opt-out and deletion requests to companies; its automatic broker opt-outs are on PLUS. Our Free sends real removal requests to the core set of about 60 people-search and broker sites. Before we say anything like this publicly, re-check both free tiers.
4. **One-person yearly prices cluster at about $96 to $129** (Incogni, OneRep, DeleteMe), with Optery Core ($39) and EasyOptOuts ($19.99) below. **Families of 5 or 6 pay about $180 to $384** (OneRep, Incogni, DeleteMe, Aura).
5. **Kanary already lists attorney-general escalation.** So we cannot say "nobody escalates." What we can say, once it ships, is the specific thing: a dated, tamper-evident evidence bundle the person controls, made on their own computer.
