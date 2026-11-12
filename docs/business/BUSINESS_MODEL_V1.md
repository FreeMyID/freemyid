# Free My ID: business model for version 1

Status: **DECIDED** (Jordan Ellis, owner-delegated, 2026-11-11). Internal only: no price, plan or comparison goes on the site until the owner announces the paid tier.
Owner ask (2026-11-11): "for version one, figure out how we make money: what we charge, retention, price points, the model, etc." The owner then delegated every answer to Jordan (brand-marketing, business and sales lead).
Research behind it, committed with this file: `docs/business/research/` (COMPETITORS, MARKET_AND_CUSTOMERS, CHANNELS, OPS_PAYMENTS_LEGAL). Projections: `docs/business/model_v1.py` (run `python3 -I docs/business/model_v1.py`).

How to read the numbers:
- **[cited]** means an outside number, with its source and check date in section 11 or in the research files.
- **[estimate]** means our own guess. Every estimate says what it rests on, and section 4.5 shows what happens if it is wrong.
- All prices are US dollars.

---

## Decisions (DECIDED: Jordan, owner-delegated, 2026-11-11)

| # | Decision | DECIDED | One-line reason |
|---|---|---|---|
| D5 | Prices | **Founding price, for anyone who buys before 1.0 and kept while subscribed: Plus $39/yr or $4.99/mo, Family $69/yr (up to 6). Standard price for new buyers from 1.0: Plus $49/yr or $5.99/mo, Family $89/yr.** Pro is included. | The 11-07 prices are honoured for every early buyer, and from 1.0 the price covers postage, the evidence engine and zero-touch while staying under half the next family plan (about $180). |
| D5a | Two-year prepaid key that never renews | **Yes.** Plus $75 / Family $129 founding; $89 / $159 standard. Sold as "a 2-year licence", and for gifts as "a 2-year licence for someone else" (never "gift card"). | It answers "I don't do auto-renew" honestly, and Paddle treats gift cards and vouchers as restricted stored value. |
| D4 | Payments | **Paddle (merchant of record, 5% + 50¢), only after written approval of the product description.** Fallbacks in order: FastSpring, Stripe Managed Payments, plain Stripe for US buyers only. **Not Lemon Squeezy.** | Cheapest on the yearly plans we steer people to, with tax, disputes and card-update emails included and no buyer account. Lemon Squeezy is being folded into Stripe. |
| D4a | How we describe the product to processors and on the site | **"Privacy software that sends opt-out and deletion requests from your own computer."** Never "identity theft protection", "identity monitoring" or "protect your identity". | Paddle and Stripe both ban identity-theft protection, and it isn't what we do. |
| D3 | Entity | **South Carolina single-member LLC (filing fee $110), commercial registered agent, free EIN, own bank account; a Woodruff business licence only if the address is inside city limits. Formed during 0.6.** Paddle, signing and the stores are applied for under the LLC. | It separates the owner from broker pushback and keeps the owner's home address off the public record. |
| L-1 | Lifetime licence | **No.** | The feed and postage cost money every year; the two-year key meets the real need. |
| L-2 | Launch pricing | **Founding price until 1.0, with no countdown.** The end is announced plainly when 1.0 has a date. | It is a real offer with a real end, not fake urgency. |
| L-3 | B2B | **Self-serve bulk key packs at 1.0** (15 / 25 / 35% off at 10 / 25 / 100 keys). **White-label and partner portal in 1.x** (D8). **Free Plus keys through safety organisations at 1.0**, after a safety review. | Business revenue arrives without a sales team (bar 9). |
| L-4 | Mailed letters | **Inside the subscription only: Plus 10 a year, Family 30 a year shared. No separate letter pack at launch and no certified mail in v1. Lob Developer ($1.06 a letter) behind a transit-only relay that stores and logs nothing, opt-in. Print-at-home stays the free default.** Public claim: "nothing stored by us". | A separate pack reads as "physical delivery" to merchants of record; Lob publishes 90-day deletion and a SOC 2 Type II report. |
| L-5 | Renewal terms | **Reminder 30 days before every yearly renewal (a second at 7 days is allowed). Monthly plans get one yearly reminder. The merchant of record sends them. "Cancel now" sits on the same screen as any pause offer (California, Colorado), and Paddle's built-in retention flow is off. Two-click cancel, 30-day refund and price lock stay.** | The old 14-day reminder is too late for New York (15 to 45 days) and Utah (30 to 60). |
| L-6 | Paid ads | **No ads that track, and no paid ads in v1.** One $300 newsletter test is allowed later, measured by its own discount code, only when at least 500 installs and a measured install-to-paid rate predict under $38 per paying household. | At about $0.70 a click, a customer costs about $233 against a lifetime value of about $114. |
| L-7 | Referrals | **Yes: a referral code on every paid licence. The new buyer gets 1 extra month; the referrer gets 2 months once the purchase passes the 30-day refund window; capped at 12 months a year. The share text says "I get a free month if you use my code."** | About $10 of foregone revenue per customer, no tracking, and the disclosure the FTC expects. |
| L-8 | Affiliate programme | **No open affiliate programme in v1.** Named partners only (libraries, credit unions, MSPs), with their share returned to their members as a discount and listed on a public partner page. We never take affiliate money from anyone. | Paying review sites to rank us is the paid placement our audience can't tell from a judgement (POSITIONING rules 2 and 4). |
| L-9 | Attribution | **One catalog discount code per channel in Paddle, referral codes, Search Console and Bing, store dashboards and GitHub download counts. No UTM tags, no beacon, no in-app "where did you hear" call.** | It measures what we need with nothing on the site and nothing sent from the app. |
| L-10 | First 90 days of marketing | **QW1:** a Radaris guide plus retitles of the five biggest guides (FastPeopleSearch, TruePeopleSearch, BeenVerified, Spokeo, Whitepages). **QW2:** a free library and advocate workshop kit (about $100) plus 10 contacts a week. **QW3:** an AlternativeTo listing (owner account) and Search Console / Bing DNS records (devops). | All three are $0 to $100 in cash, work with Free today, and start measurement. |
| L-11 | Lead offer for the adult child buying for a parent | **Family: "Set up Mom and Dad, and everyone else, on one plan: up to 6 people, helper included, $69 a year (founding)."** The gift version is the two-year licence for someone else. | Family is where we are clearly different on price (about $180 is the next cheapest family plan we found) and where the buyer has the income. |
| L-12 | Words we don't use | **Never: "AI" as a selling point, "identity theft protection", "protect your identity", "guaranteed", "erase", "the only", "Made in USA", fear and alert words, pop-up or "security alert" visuals, pseudo-legal phrases ("UCC 1-308", "under common law", "I hereby reserve all rights", "notice to agent").** Use: "I do not consent", "my information", "people-search sites", "take yourself off the market", "proof", "receipts", "yearly plan". | 59% of people 65+ worry about AI; scam pages look like alerts; pseudo-legal wording makes us look like a scam (MARKET 4.3). |
| L-13 | Senior and regional pricing | **No.** | Proof of age is data we don't want, and the feed is US-only. Free and the safety keys cover hardship. |
| D17 | Who answers support at paid launch | **Agents draft replies from tested templates through the mail gateway; the owner approves at first; target 2 business days. Every case that reaches the owner becomes a template, a self-repair or a bug fix.** | It meets bar 7 without staff and shrinks the owner's queue each release (bar 9). |

**What is still ours** (COMPETITORS section 14): we are **not** the only local tool. Redact, Infobreaker and Lacuna also run on the user's device. What we found no one else combining: a one-click Windows installer and wizard built for older non-technical people; AGPL code with a paid, signed broker feed; legal escalation with an evidence bundle generated on the person's own computer; mailed letters; and a household plan for up to 6 people under $100. We never say "the only".

### What the owner must do personally (no agent can do these)

1. **Get Paddle's written approval** of the exact product description (D4a), including mailing as a software feature. In the same request, confirm Paddle sends the renewal reminder 30 days before each yearly renewal and once a year for monthly plans.
2. **File the South Carolina LLC** (Articles of Organization, $110) and get the EIN. Then open the business bank account, choosing one with free incoming wires.
3. **Hire a commercial registered agent** (about $50 to $300 a year) so the home address stays off the state record.
4. **Check whether the business address is inside Woodruff city limits.** If it is, get the city business licence (base fee reported as $40).
5. **Create the AlternativeTo account** (the listing text is ready in the SEO listings file).
6. **Have the attorney check the auto-renewal wording**: the 30-day reminder, the checkout consent to renewal terms, and the cancel-and-pause screen (D6).
7. **Ask SignPath** whether a project with a key-gated paid tier still qualifies for free signing.
8. Smaller: ask Lob in writing for its shortest retention period, and get insurance quotes (tech E&O with media liability, plus cyber, about $2,500 a year) once the LLC exists.

---

## 0. The short version

- **What we sell:** the signed, daily-updated broker feed plus the automation that uses it (more brokers, faster re-checks, mailed letters inside the plan, the legal-escalation ladder, right-to-know audits). It is privacy software. The code stays AGPL and free, and safety features stay free.
- **Who pays:** mostly the adult child setting up their parents (Family), then the tech-wary person who wants it hands-off (Plus).
- **Prices:** see D5 above. The founding price is the 11-07 price; the standard price applies from 1.0.
- **Why it works without staff:** a paid household costs us about $6 to $15 a year in card fees, postage and refunds [estimate], so gross margin is about 77 to 86%. Running costs are about **$6,230 a year**, including the owner's real agent tooling of $720 [estimate, OPS 5.2]. **Break-even is 143 paying households at founding prices**, or 488 if we also pay back the about $30,130 of one-off costs (security audit, attorney, legal set-up) within two years. Section 4.
- **Base case at month 24** [estimate]: 887 paying households (about 1,560 people), $57,200 yearly recurring revenue, the one-off costs paid back in month 21. Section 8.
- **What keeps people:** brokers re-list people, so the job never ends; a monthly proof report shows the work; Family ties a household together; yearly by default with a price lock. Section 5.
- **What we never do:** sell or share data, show ads, run tracking ads, take affiliate or attorney referral money, fake urgency, or make cancelling hard. Section 1.4.

---

## 1. Revenue streams

### 1.1 What we sell, and what we never sell

| Stream | What the buyer gets | When | Recommendation |
|---|---|---|---|
| **Plus** (one person) | Full feed (400+ brokers, updated daily), every verified automatic route, re-checks every 7 to 30 days, mailed letters with postage included up to a fair-use allowance, full escalation ladder, right-to-know audits (opt-in), helper features | 0.8 | **Yes, the core product** |
| **Family** (up to 6 people, one key) | Everything in Plus for each person, one renewal, helper relay | 0.8 | **Yes, the main seller** (the adult child buying for parents) |
| **Pro** (headless, self-host) | The same key used by file or environment variable | 0.8 | **Yes, included in Plus**, as decided 2026-11-07 |
| **Two-year prepaid key, no auto-renew** | Plus or Family for 24 months, paid once, never renews; a reminder before it ends | 0.8 or 1.0 | **Yes.** Many in our audience distrust subscriptions. This answers "I don't do auto-renew" honestly. It replaces the lifetime-deal idea (1.3). |
| **Two-year licence for someone else** (the gift) | A prepaid, non-renewing Plus or Family key to give someone | 1.0 | **DECIDED yes.** The same product as the prepaid key, for holidays and birthdays. Never called a "gift card" or voucher, which Paddle treats as restricted stored value (OPS 1.3). |
| **Letter top-up** (postage pass-through) | More mailed letters after the yearly allowance | not at launch | **DECIDED no at launch.** A separate paper product can read as "physical delivery", which Paddle, Lemon Squeezy and Stripe Managed Payments prohibit (OPS 1.3). Revisit only with the merchant of record's written approval. See 1.2. |
| **Bulk key packs** (self-serve B2B) | 10, 25 or 100 Family or Plus keys on one checkout, volume discount | 1.0 | **Yes.** Business needs no sales staff this way. See 1.5. |
| **Partner and white-label editions** (employers, credit unions, MSPs, insurers, PC makers) | Partner-branded build, seat management, PII-free aggregate stats | 1.x (decision D8) | **Yes, later.** Needs the white-label build and partner portal first. |
| **One-time "privacy check-up"** | A single paid full-feed sweep with a report | not planned | **No.** See 1.3. |
| **Lifetime licence** | Plus forever for one payment | not planned | **No.** See 1.3. |
| **Certified mail** | Letters with USPS proof of mailing | not in v1 | **No in v1** unless the attorney (D6) names a statute where certified mail changes the outcome. At about $7 a letter [cited: Lob +$6.95, PostGrid $6.94], it would cost more than the plan earns per person. |

### 1.2 Mailed letters: a feature of the subscription (DECIDED, L-4)

The roadmap (bar 9, section 7a) says "the paid plan covers postage; nobody prints or posts anything." Postage is our only real per-letter cost, so the plan has a limit that is honest and generous.

- **Plus:** up to 10 mailed letters a year. **Family:** up to 30 a year for the household, shared. [estimate: the median person should need about 2; see 4.3]
- Mailing is described as a feature of the software subscription ("the app can post your opt-out letter for you through our print partner, up to 10 a year"), never as a separate physical product.
- **After the allowance**, or with mailing switched off, the app makes the finished letter as a PDF to print and post yourself. Mailing never blocks a request.
- **Vendor and route:** Lob, Developer plan ($0 a month, $1.06 a letter, postage included [cited, OPS 3.1]), behind a transit-only relay. The relay checks the licence and the allowance by key id, takes the recipient address only from the signed registry, forwards the letter to Lob, and stores and logs nothing (OPS 3.3, CR-1). It is **off by default**, and the first time it is turned on the app says plainly what is sent, to whom, and that Lob keeps it for up to 90 days.
- **Public wording changes** from "nothing is sent to us" to **"nothing is stored by us; if you choose mailed letters, the letter passes through our relay to our print partner."**
- **Free users** always get the letter as a PDF to print and mail themselves. A legal right is never behind a paywall; only the convenience of us mailing it is.

### 1.3 Two one-time products we evaluated and recommend against

**Lifetime licence: no.**
- The paid product is the daily feed and the postage, and both cost us money every year forever. A lifetime price has to guess how long the company and the customer live. If we guess low, the oldest customers become a loss we cannot cut; if we guess high, nobody buys.
- Lifetime deals attract deal-hunters rather than the families we serve, and they pull forward revenue that the feed needs later.
- The real need behind "lifetime" is "I don't want a subscription that renews behind my back." The **two-year prepaid key that never auto-renews** meets that need without the liability.

**One-time "privacy check-up": no.**
- The Free edition already does the scan, and the honest message is that brokers re-list people, so a one-time sweep is not protection. Selling one would contradict our own copy (POSITIONING rule 2).
- It would also cannibalise the annual plan for a smaller amount of money.
- The good part of the idea (a nice one-off gift) is covered by the two-year licence for someone else.

At least one competitor (Redact) sells a lifetime option and Lacuna charges $29 once (COMPETITORS section 14). Neither changes the reasoning: our costs recur.

### 1.4 What we will never do (and say so publicly once paid launches)

- **Never sell, rent or share personal data.** We don't hold it: the app keeps it on the person's computer. Payment data stays with the merchant of record and is never joined to app data (0.8 exit test).
- **Never show ads,** in the app, the reports, the extension or the site, and **never buy ads that track** (no pixel, no beacon; the site stays script-free).
- **Never sell ourselves as identity-theft protection.** Free My ID is privacy software that sends opt-out and deletion requests from the person's own computer. It does not monitor credit, insure, or promise recovery (D4a).
- **Never take affiliate or kickback money**, and run no open affiliate programme in v1 (L-8): no payments from data brokers, people-search sites, identity-theft insurance, VPNs, credit-monitoring companies or "background check" services. We may recommend free government tools (credit freezes, the California DROP platform), and we earn nothing for that.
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
| **Redact** (local-first) | Premium $95.88/yr or $7.99/mo (2 profiles); Ultimate $179.88/yr (4 profiles); a lifetime option, price not shown | Ultimate covers 4 profiles | not specified | none stated | "runs most removal steps on your device"; email requests go through Redact and Mailgun (COMPETITORS 14) |
| **Infobreaker** (local-first) | free for non-commercial use (public beta) | n/a | 57 tracked, 3 fully automated | none | "runs 100% locally", no account; macOS and Windows, needs Chrome (COMPETITORS 14) |
| **Lacuna** (local-first) | $29 one-time | n/a | 25 | none | "100% local"; needs Python, technical users only (COMPETITORS 14) |

**Changes since our 2026-11-07 table:**
- **Permission Slip, Consumer Reports' free app, now redirects to DeleteMe** ("Permission Slip has joined DeleteMe!"); its free tier remains, with a paid PLUS tier. The page gives no date for the move.
- **Mozilla Monitor Plus is gone** (shut down 17 Dec 2025), so one well-known mid-price option left the market.
- Optery Core now says 375+ sites (was 380+). Incogni's monthly Standard price is $15.98.
- New: OneRep's Family plan covers 6 people for about $180 a year (SECONDARY), the closest match to our 6-person Family.
- **Local-first rivals exist** (Redact, Infobreaker, Lacuna; research file COMPETITORS section 14). We are not the only tool that runs on your computer.
- Surfshark Group now owns Incogni and a majority of Optery; DeleteMe bought Block Party and Permission Slip (COMPETITORS section 13).

**What the table tells us (internal, not for publication):**
1. **Almost every big service uses human staff for its higher tiers** (DeleteMe, Incogni Unlimited, Optery Extended and Ultimate, Privacy Bee Pro and Signature, Permission Slip PLUS). Only EasyOptOuts says it is 100% automated, and it is the cheapest. Staff are why the human tiers cost $149 to $800 a year. Our zero-staff design (bar 9) is what lets us price low and still make a margin.
2. **The big brands hold your details on their servers** to act for you, behind an account. Small local-first tools now exist too (Redact, Infobreaker, Lacuna), so "runs on your computer" is no longer unique. **Never say "the only".** What we found no one else combining: a Windows wizard built for older people, AGPL code with a paid signed feed, locally generated legal evidence, mailed letters, and a 6-person household plan under $100.
3. **Free tiers exist, but they stop short of broker removals.** Optery Free is a report plus self-service tools. Permission Slip's free tier files opt-out and deletion requests to companies; its automatic broker opt-outs are on PLUS. Our Free sends real removal requests to the core set of about 60 people-search and broker sites. Before we say anything like this publicly, re-check both free tiers.
4. **One-person yearly prices cluster at about $96 to $129** (Incogni, OneRep, DeleteMe), with Optery Core ($39) and EasyOptOuts ($19.99) below. **Families of 5 or 6 pay about $180 to $384** (OneRep, Incogni, DeleteMe, Aura).
5. **Kanary already lists attorney-general escalation.** So we cannot say "nobody escalates." What we can say, once it ships, is the specific thing: a dated, tamper-evident evidence bundle the person controls, made on their own computer.

---

## 3. Price points

### 3.1 v1 prices (DECIDED: Jordan, owner-delegated, 2026-11-11; D5)

| Edition | Founding price: buy before 1.0, kept while subscribed | Standard price from 1.0 | 2026-11-07 decision |
|---|---|---|---|
| **Free** | $0 | $0 | $0 |
| **Plus**, yearly (the default) | **$39 a year** | **$49 a year** | $39 a year |
| **Plus**, monthly | **$4.99 a month** | **$5.99 a month** | $4.99 a month |
| **Family**, up to 6 people, yearly | **$69 a year** | **$89 a year** | $69 a year |
| **Pro** | included in Plus or Family | included | included |
| **Two-year prepaid key**, never renews | Plus $75, Family $129 | Plus $89, Family $159 | new |
| **Two-year licence for someone else** (gift) | same as the two-year prepaid key | same | new |
| **Mailed letters** | inside the plan: Plus 10 a year, Family 30 shared; no separate pack | same | new |
| **Bulk key packs** | 15 / 25 / 35% off at 10 / 25 / 100 keys | same | "quoted per seat" |
| **Business / partner** | quoted | quoted | quoted |

**In one sentence:** the 11-07 prices stay, as the founding price, for everyone who joins before 1.0; from 1.0, new buyers pay about $10 a year more for Plus and $20 more for Family, because by then the plan includes mailed letters with postage, the evidence engine and zero-touch removals.

### 3.2 Why these numbers

**The anchor.** Our buyer compares us with what a friend uses or what a review site lists. One-person plans that remove you from brokers mostly cost $96 to $129 a year (Incogni $95.88, OneRep $99.96 SECONDARY, DeleteMe $129 SECONDARY). Families of 5 or 6 pay $180 to $384 (section 2). At $49 we are about half of the cheapest of those; at $89, Family is under half of OneRep's 6-person plan. Optery Core ($39), EasyOptOuts ($19.99), Lacuna ($29 once) and the free Infobreaker beta are cheaper for one person, and we should not pretend otherwise. We are not the cheapest, and we are not the only local tool. We combine running on your computer, no account, mailed letters inside the plan, a legal record, and a 6-person household price that is under half the next family plan we found (COMPETITORS section 18). Do not go below $39 for Plus: we would lose the margin and still lose on price.

**The value metric: people × brokers × automation.** We charge for the three things that cost us money or save the buyer effort:
- **People.** One person (Plus) or a household of up to 6 (Family). Each extra person adds postage and feed use, so Family costs more than Plus but much less per head.
- **Brokers.** Free gets the core set (about 60); paid gets the full feed (400+, updated daily). The registry has 428 brokers today (`brokers/registry.yaml`, 2026-11-11).
- **Automation.** Free gets email and assisted removals plus automatic browser removals for about the top 10; paid gets every verified automatic route, mailed letters and the full escalation ladder.

We do **not** meter per broker, per removal or per re-check. Older, non-technical buyers want one plain number, not a bill that moves.

**Why raise the standard price at 1.0, and why not now.**
- The 11-07 prices were set before bar 9 (no staff), before the evidence engine, and before the plan included postage. Postage alone is about $2 a person a year in a typical case and up to $10.59 at the allowance [estimate, 4.3].
- Raising prices on people who already trust us breaks that trust. Raising them for **new** buyers at a real milestone (1.0: signed on every desktop, audited, hands-off) is normal and honest, and the price lock means nobody who joined earlier ever pays more.
- The founding price is a real, dated offer: "the price for people who join before version 1.0." **No countdown timer, no "only 3 left", no fake deadline.** The end date is the 1.0 release, announced in plain words when we know it (POSITIONING rule 3).
- Keeping $39 / $4.99 / $69 forever would still clear running costs, but leaves about 17% less yearly revenue by month 24 in the base case (4.5). Market research supports $39 to $49 as the zone where ordinary people stop saying no (MARKET 2.3); we will not go above $49 for Plus without real conversion data.

**Monthly versus yearly.**
- Yearly is the default and the better deal: $49 a year against $71.88 for 12 months of monthly. We say plainly that yearly saves money, and we show both prices on the same screen.
- Monthly exists for people who want to try before committing. It costs us more: the card fee on $4.99 is 75 cents, 15% of the price (Paddle 5% + 50¢ [cited]); on $39 yearly it is 6.3%. That fixed 50 cents is why the standard monthly price moves to $5.99.
- Recurly reports that annual plans bring in 50 to 60% more revenue per subscriber than monthly plans [cited, Recurly, 14 Jan 2026].

**Family.** Family is the plan we expect most buyers to choose, because the buyer is often the adult child setting up their parents (POSITIONING, ROADMAP section 2). $89 for up to 6 people is about $15 a head with 6 people and still under two Plus plans. The family plan's risk is postage when all 6 people need many letters; the shared 30-letter allowance caps that (4.3).

**Two-year prepaid key.** The price is about 10% under two yearly payments at the matching price level ($75 against 2 × $39 founding; $89 against 2 × $49 standard). It never renews, so the automatic-renewal laws don't apply to it. The app reminds the person 30 and 14 days before it ends as a courtesy, and then falls back to Free, with nothing lost.

**Senior pricing: no separate price.** A senior discount means asking for age or proof of age, which is data we don't want, and it would make the regular price look inflated. The regular prices are already low, Free stays fully useful, and Family covers the parents. Instead, safety organisations get **free Plus keys** for the people at real risk (1.5).

**Regional pricing: not in v1.** The broker feed covers US brokers; buyers outside the US get little from it today. The merchant of record handles sales tax and VAT. Revisit when the feed covers another country.

### 3.3 Price-change rules (so the price lock stays real)

- Price lock: anyone with an unbroken subscription keeps the price they started at (decided 2026-11-07). Founding buyers keep the founding price.
- A pause (5.3) does not break the subscription. A cancellation, a lapse after the 14-day grace period, or a refund does.
- Any future change applies only to new buyers and is announced at least 30 days ahead on the site. No one is moved to a more expensive plan automatically.

---

## 4. Unit economics

All figures from `docs/business/model_v1.py` unless cited. Inputs follow the research files (MARKET 6.1, OPS 5).

### 4.1 What a paying household costs us each year (per subscription)

Base inputs: card fees through Paddle at 5% + 50¢ per charge [cited]; postage at $1.06 a letter, one page, black and white, first class, postage included (Lob Developer [cited, OPS 3.1]); 2 mailed letters per person per year [estimate, 4.3]; Family averages 3 people [estimate]; **4% of sales refunded** [estimate from Adapty's 2 to 5%, yearly plans 4.2%, MARKET 3.5]; no staff (bar 9); no per-user server cost for removals, because they run on the person's own computer.

| Plan (price) | Revenue a year | Card fees | Postage | Refunds | **Left after variable costs** | **Gross margin** |
|---|---|---|---|---|---|---|
| Plus yearly ($39 founding) | $39.00 | $2.45 | $2.12 | $1.56 | **$32.87** | **84%** |
| Plus yearly ($49 standard) | $49.00 | $2.95 | $2.12 | $1.96 | **$41.97** | **86%** |
| Plus monthly ($4.99 × 12) | $59.88 | $8.99 | $2.12 | $2.40 | **$46.37** | **77%** |
| Plus monthly ($5.99 × 12) | $71.88 | $9.59 | $2.12 | $2.88 | **$57.29** | **80%** |
| Family ($69 founding, 3 people) | $69.00 | $3.95 | $6.36 | $2.76 | **$55.93** | **81%** |
| Family ($89 standard, 3 people) | $89.00 | $4.95 | $6.36 | $3.56 | **$74.13** | **83%** |
| Family ($69, worst case: 6 people, 5 letters each) | $69.00 | $3.95 | $31.80 | $2.76 | **$30.49** | **44%** |
| Two-year prepaid Plus ($89, per 2 years) | $89.00 | $4.95 | $4.24 | $3.56 | **$76.25** | **86%** |

**Processor comparison** (D4 is decided for Paddle; this shows why):

| Charge | Paddle (5% + 50¢) [cited] | Stripe Managed Payments (2.9% + 30¢ + 3.5%, plus probably 0.7% Billing, SECONDARY) [cited, OPS 1.2] |
|---|---|---|
| $4.99 monthly | $0.75 (15.0%) | $0.66 (13.1%) |
| $39 yearly | $2.45 (6.3%) | $3.07 (7.9%) |
| $69 Family | $3.95 (5.7%) | $5.20 (7.5%) |
| $89 Family | $4.95 (5.6%) | $6.62 (7.4%) |
| Each dispute | included | $15 |

### 4.2 Running costs (the whole company, per year)

| Item | Per year | Basis |
|---|---|---|
| Cloudflare Workers paid plan (feed, licence checks, helper relay, mail relay) | $60 | $5 a month minimum [cited] |
| Feed file storage and downloads (Cloudflare R2) | $0 | inside the free tier [cited] |
| CI build minutes | $300 | [estimate: $0 to $600] |
| Windows code signing (Azure Basic, budgeted to be safe; SignPath would be $0) | $120 | $9.99 a month [cited, SECONDARY; OPS 4.1] |
| Apple Developer Program (from macOS launch) | $99 | [cited, OPS 4.2] |
| Domains (.org plus one defensive) | $25 | [cited, OPS 4.3] |
| Email sending (Resend free tier) | $0 | [cited, OPS 4.3]; the merchant of record sends receipts and reminders |
| Support inbox | $84 | [SECONDARY, OPS 4.3] |
| Print-and-mail platform fee (Lob Developer) | $0 | [cited]; up to 6,000 letters a year |
| Timestamp authority | $0 now | owner decision E2 |
| **Infrastructure subtotal** | **$688** | |
| Registered agent (keeps the home address off the record) | $125 | [SECONDARY, OPS 2.1] |
| South Carolina LLC yearly fee | $0 | [SECONDARY, OPS 2.1] |
| Woodruff business licence (only inside city limits) | $75 | [estimate, OPS 2.2] |
| Insurance: tech E&O with media liability, plus cyber | $2,500 | [estimate from Insureon figures, OPS 2.3] |
| Payout wire fees | $120 | [SECONDARY, OPS 4.4] |
| Bookkeeping and tax preparation | $1,000 | [estimate] |
| Attorney time after the first review | $1,000 | [estimate] |
| **Company subtotal** | **$4,820** | |
| The owner's agent tooling: 3 Claude Pro seats at $20 a month (Codex and Grok dropped) | **$720** | owner figure, 2026-11-11 |
| **Total running costs** | **$6,228 a year** (about $519 a month) | |

**One-off costs before or at 1.0:** independent security audit (D18) about $25,000 [estimate; $15,000 to $40,000, less through a funded open-source audit programme]; attorney review of terms, privacy and refund policies (D6) about $3,000 [estimate]; LLC filing, trademark fees and clearance search, Chrome Web Store fee about $2,130 [OPS 5.1]. **Total about $30,130.**

**Step costs to watch:**
- Lob Developer allows about 6,000 letters a year, which covers about 3,000 people at 2 letters each. Lob Startup ($260 a month, $0.89 a letter) pays for itself at about 1,530 letters a month [cited, OPS 3.3]. The strong scenario reaches that around month 24.
- Workers requests above 10 million a month cost $0.30 per extra million [cited]: not a concern below about 300,000 installs.

### 4.3 Postage: how many letters per person?

Mail is our only cost that grows with use, so this estimate matters.
- **Today's registry:** of 428 brokers, none uses postal mail as its main removal route, and 2 list it as an alternative (`brokers/registry.yaml`, checked 2026-11-11). Priya's route research found no postal route among the top people-search sites (`docs/research/AUTOMATION_ROUTES.md`).
- **So mail is mostly an escalation step:** the statutory-deadline letter after email is ignored, letters to a parent company, right-to-know requests to a broker with no working email, and mail-only brokers as the feed grows.
- **Estimate:** 2 letters per person per year in a typical case, 5 in a heavy case, 10 at most under the Plus allowance. [estimate: a person with 30 to 60 listings, about 10% unresolved after email follow-ups, about half of those escalated by mail]
- **How we will know without collecting PII:** the relay's per-key allowance counter (key ids only) and the Lob invoice count letters per month. We revisit the allowance after the first 3 months of mailing.

Effect on one Plus yearly plan at $39: 0 letters leaves $34.99; 2 leave $32.87; 10 (the full allowance) leave $24.39, still a 63% margin.

**Privacy design (DECIDED, CR-1):** a mailed letter carries the person's name and address to Lob, through our relay. The relay keeps nothing: logging, sampling and storage are off for that route, and qa-security tests it. Mailing is opt-in, Lob is named on the transparency page, Lob's retention is set to the minimum it allows (90 days by default), and the public claim becomes **"nothing stored by us"** (1.2, OPS 3.3).

### 4.4 Break-even

A paying household leaves, on average, **$43.64 a year at founding prices** and **$56.29 at standard prices** after card fees, postage and refunds [estimate; base mix of 45% Plus yearly, 20% Plus monthly, 35% Family, so 80% of buyers on yearly plans].

| Costs covered | Per year | Paying households needed (founding prices) | (standard prices) |
|---|---|---|---|
| Infrastructure only | $688 | **16** | 12 |
| Plus the company (insurance, agent, licence, bookkeeping, attorney, wires) | $5,508 | **126** | 98 |
| Plus the owner's agent tooling ($720, real figure) | $6,228 | **143** | 111 |
| Plus paying back the one-off costs ($30,130) over two years | $21,293 | **488** | 378 |

**Plain-language answer:** **143 paying households** cover every running cost. About **490** also pay back the audit and legal set-up within two years. In the base case (section 8), households pass 143 in month 7 and the one-off costs are paid back in month 21.

### 4.5 Sensitivity (what moves the result)

Base scenario (section 8), month 24: yearly recurring revenue (ARR) and cumulative cash after running costs, before the one-off costs.

| Change | ARR at month 24 | Cumulative cash at month 24 |
|---|---|---|
| **Base case** | **$57,187** | **$46,842** |
| Conversion 1.5% instead of 3% | $32,904 | $21,213 |
| Conversion 5% | $89,563 | $81,013 |
| Monthly-plan churn 10% a month instead of 6.5% | $55,525 | $45,944 |
| Monthly churn 5% | $58,101 | $47,313 |
| Plus renewal 45% instead of 60% | $56,310 | $46,078 |
| Plus renewal 75% | $58,064 | $47,606 |
| Refunds 6% instead of 4% | $57,187 | $45,451 |
| 5 letters per person instead of 2 | $57,187 | $42,709 |
| 1 letter per person | $57,187 | $48,219 |
| No standard price at 1.0 (keep $39 / $4.99 / $69 for everyone) | $47,474 | $38,572 |

**What this says:**
1. **Conversion is by far the biggest lever.** Going from 3% to 5% adds about $32,000 of ARR by month 24, and dropping to 1.5% removes about $24,000. That is why section 6 matters more than any price tweak.
2. **Renewal looks small here only because 24 months is just one renewal cycle.** From year 3 it compounds. The base case reaches about 2,000 households and $134,000 ARR by month 36 [estimate].
3. **Postage is not a threat at the planned allowance.** Going from 2 to 5 letters per person adds about $4,100 of cost over two years in the base case.
4. **The standard price adds about 20% to ARR by month 24.** Welcome, but conversion matters more.

---

## 5. Retention: why people stay, done honestly

### 5.1 The reasons to stay are real

1. **The job never ends.** Brokers re-list people: data comes back from new public records, new purchases and new sister sites. We say this up front (POSITIONING rule 2), and it is the honest reason a subscription exists at all. Paid re-checks every 7 to 30 days catch re-listings and re-send automatically.
2. **The proof is visible.** A plain monthly report, made on the person's computer: "Asked 61 companies. 48 confirmed removal. 6 still waiting. 3 came back and were asked again. 2 refused; complaints prepared." The dashboard line "removed X, blocked Y, complaints filed Z" shows work the person would otherwise never see. People cancel what they can't see working.
3. **The household is tied together.** One Family key covers parents, grandparents and the adult child; the helper sees counts for everyone (D10). Cancelling means one person deciding for six.
4. **Yearly is the default, and the price is locked.** Yearly plans renew once a year rather than offering twelve chances to leave, and the price lock rewards staying.
5. **The legal record grows.** Evidence bundles, deadlines and complaint history pile up over time. They stay exportable on Free (1.4), so this is never a lock-in, but the paid plan keeps adding to them.

**Top three levers, in order:** (1) re-listing catches shown in the monthly report, (2) Family, (3) yearly-by-default with the price lock.

### 5.2 Churn assumptions [all estimates]

There is no published churn figure for data-removal services. Recurly reports an overall churn rate of 3.60% across its network, 2.34% voluntary and 1.25% involuntary (failed payments) [cited, July 2026 data; the page does not say whether 3.60% is monthly or yearly]. Recurly also reports that 53% of failed monthly payments are recovered, against about 23% of failed yearly renewals [cited, 14 Jan 2026].

| Assumption | Conservative | Base | Strong | Why (MARKET 3.2 to 3.4, 6.1) |
|---|---|---|---|---|
| Monthly plan: share cancelling each month | 8% | **6.5%** | 5% | ChartMogul medians: 6.1% for products under $25 a month, 6.8% under $10 [cited in MARKET]. Recurly's 3.6% is all-industry and too low for a $5 consumer plan |
| Plus yearly: share renewing at the year mark | 45% | **60%** | 75% | Floor: mobile apps keep 27 to 28% after year 1 (RevenueCat 2026); ceiling: Gen Digital about 78% (SECONDARY). A new brand starts in the middle |
| Family yearly: share renewing | 55% | **70%** | 80% | One person decides for a household; cancelling ends protection for everyone |
| Buyers on yearly plans | 75% | **80%** | 85% | This category sells yearly by default (DeleteMe and Kanary are yearly only) |
| Refunds, share of sales | 5% | **4%** | 3% | Adapty: 2 to 5% of payers, yearly plans 4.2% |
| Chargebacks | alarm above 0.65% of transactions | | | Paddle's acceptable rate (SECONDARY) |

### 5.3 Keeping people without dark patterns

The cancel rule stays: **cancel in two clicks, inside the app** (decided 2026-11-07).

- **Pause instead of cancel, offered side by side, never as a hurdle (DECIDED, L-5).** The cancel screen shows two buttons of equal size: "Cancel now" and "Pause for up to 3 months." "Cancel now" works immediately from that same screen, as California and Colorado require of any save offer, and choosing pause is never a step before cancelling. Paddle's built-in retention flow is switched off. Paddle buyers can't pause from Paddle's own portal, so the app's pause button calls our Worker, which calls the Paddle API by subscription id (OPS 1.2). While paused, the app runs as Free and nothing is deleted.
- **Renewal reminder 30 days before every yearly renewal** (DECIDED, L-5; replaces the 11-07 "14 days"), with an optional second reminder at 7 days. Thirty days fits every state window we found: New York 15 to 45, Massachusetts 5 to 30, Utah 30 to 60 (OPS 2.5). **Monthly plans get one reminder a year** (California, Minnesota, Connecticut). The merchant of record sends them, because only it has the buyer's email; the owner confirms this in writing before launch. The app shows the same notice on screen as well.
- **Consent at checkout:** the renewal terms (price, how often, "renews until you cancel", how to cancel) sit next to a separate tick box or button, and the merchant of record keeps the record. The attorney checks the wording (D6).
- **Failed payments (dunning) without accounts.** Paddle retries the card and, through Retain at no extra cost, sends up to 4 card-update emails [cited, OPS 1.2]. The licence keeps working for a 14-day grace period. The app says calmly: "Your renewal payment didn't go through. Check the email from our payment company for a link to update your card." No red screens and no countdown.
- **After a plan ends.** The app falls back to Free. It keeps every record, and the monthly report says honestly what Free will and won't do from now on, for example: "Free re-checks every 90 days. 2 sites re-listed you since your plan ended; Free can resend to 1 of them." That note is made on the person's computer from their own data; nothing is sent to us. **No win-back email campaigns.** The merchant of record sends only its required transactional notices.
- **Measured without accounts.** Renewals, cancellations, pauses, refunds and chargebacks come from the merchant of record's reports. Active paid installs come from feed downloads counted per day by plan, without keeping key ids. Nothing joins payment data to app data (0.8 exit test).

---

## 6. Free-to-paid conversion

### 6.1 Free has to be good on its own

Free is not a trial. It earns trust by doing real work: real removal requests by email and assisted steps to the core set of about 60 sites, automatic removals on about the top 10, re-checks every 90 days, a basic proof report, every safety checklist, the browser extension, and, for blocked requests, an evidence record plus a complaint draft and a printable letter. Someone who never pays is still better off, and tells their friends. That word of mouth is our main channel (section 7).

A common rule of thumb is that 2 to 5% of free users of freemium products become paying customers [cited, Appcues, April 2026; a vendor blog, not a study]. The closest consumer benchmark is RevenueCat's: a median 2.1% of freemium app downloads pay by day 35, and 2.6 to 2.8% for all apps in North America [cited in MARKET 3.1]. We plan on **3% of new installs paying in the base case** (1.5% conservative, 5% strong), plus 0.05% a month of older installs upgrading (0.03% and 0.10%) [estimate]. That gives about 4.2% of a month-1 install paying by month 24. A deliberate desktop download and the Family buyer, who often arrives intending to pay, are why we sit above the app median, but not at the top of the work-tool range.

### 6.2 Upgrade triggers (calm, honest, made on the person's computer)

Each prompt appears once when its event happens, says what Free will still do, and has "Don't show this again." At most one upgrade prompt a month. Never fear words, never a timer.

| Trigger (detected locally) | What the app says (internal draft, not final copy) | Plan |
|---|---|---|
| **A removed listing came back** on the 90-day re-check | "Spokeo listed you again. Free will ask again at the next 90-day check. Plus checks every 7 to 30 days and asks again on its own." | Plus |
| **Adding a second person** | "Free covers one person. Family covers up to 6 on one key, for $89 a year." | Family |
| **A site blocked a lawful request** and the ladder reaches the letter step | "The letter is ready. You can print and mail it yourself, or Plus mails it for you, postage included." | Plus |
| **Sites outside the core set** | "Free covers about 60 sites. Plus covers 400+." We say only the count of sites. We **never** say "you are listed on 30 more" unless the app actually checked. | Plus |
| **The to-do list keeps growing** (assisted steps waiting) | "You have 7 steps waiting. Plus finishes more of these on its own." | Plus |
| **Right-to-know audit** (opt-in) | "Want to see exactly what a site holds about you before it deletes it? That's in Plus." | Plus |
| **The helper sets up a parent** | "Setting up someone else? Family includes the helper view for everyone on the plan." | Family |

**Never used as a trigger:** a breach alert, a scary exposure score, a countdown, or anything that implies harm is about to happen.

---

## 7. Acquisition

### 7.1 What a customer is worth, and what we can afford to spend

Estimated lifetime value of a paying household at founding prices [estimate, using the base churn in 5.2]: Plus yearly $32.87 a year for 2.5 years ≈ **$82**; Plus monthly $3.86 a month for about 15 months ≈ **$59**; Family $55.93 a year for about 3.3 years ≈ **$186**. **Blended: about $114.** A safe ceiling for the cost of winning one customer is about a third of that: **about $38**.

**Paid ads don't pay at our price.** Facebook traffic ads averaged $0.70 a click in 2025 across all industries [cited, WordStream]. If 10% of clicks install [estimate] and 3% of installs pay (base), one customer costs $0.70 ÷ (0.10 × 0.03) = **about $233**, six times the ceiling. Even at 20% and 5% it is $70. Ad targeting also runs on a tracking pixel, which our script-free site refuses. **DECIDED (L-6): no ads that track and no paid ads in v1.** The one exception is a single $300 newsletter test with its own discount code, run only once at least 500 installs and a measured install-to-paid rate predict under $38 per paying household (CHANNELS 4.3).

### 7.2 Channels by segment (from POSITIONING.md)

| Segment | Where they are | Channel | Cash cost | What it costs instead |
|---|---|---|---|---|
| **The "I do not consent" Facebook crowd** (older, Facebook and email, shares protective posts) | Facebook feeds and groups | The shareable "I did the real thing" post (no PII), made after the first run; a myth-vs-fact page for the "I do not consent post" search; Facebook page posts | $0 | Copy and art time; the owner posting, or seo-growth posting once approved |
| **Patriotic, tech-wary Americans** | Local news, community radio, Facebook, word of mouth | Earned media built on cited facts (ODNI report, PADFA); later the **obstruction index** (PII-free, per broker), published after 0.9 and after attorney review (decision E3) | $0 | Attorney review of the index (D6); careful, non-partisan pitching |
| **Adult children** (the Family buyer) | Search, Reddit (through the official API), Hacker News, privacy podcasts, holiday gift searches | The Families page, gift keys, release notes, developer and Pro pages | $0 | Writing time |
| **Anyone who doesn't want their details sold** | Search | SEO pages mapped to the BRAND.md queries | $0 | Writing time |
| **Business and partners** | Credit-union and employer networks | Inbound only: a partner page and bulk key packs (1.5) | $0 | Owner time for the occasional large deal |

### 7.3 Product-led growth (the product brings the next user)

- **The browser extension.** Free. On a known people-search domain it shows a small, calm banner: "This site lists people's details. Free My ID can ask it to remove you." The domain list ships inside the extension and matching happens in the browser: no browsing history leaves the device, and the extension makes no tracking calls. The web stores are a free distribution channel. The website itself stays script-free.
- **Referrals without accounts.** Every paid key shows a short referral code in the app. A new buyer who enters it gets 1 month free added to their first year. The referrer's key is extended by 2 months once that purchase passes the 30-day refund window, up to 12 months a year. It runs on merchant-of-record discount codes plus the key-id webhook, so no names or emails come to us. The share text includes "I get a free month if you use my code," because the FTC's endorsement rules expect that kind of disclosure (*verify wording with the attorney, D6*).
- **The helper.** Every adult child who sets up a parent with the helper tools is a likely Family buyer and often sets up a second household.
- **The proof report.** A printable report that a person shows a relative is the most trusted ad we can have, and it carries no PII unless the person chooses to share it.

### 7.4 Attribution without analytics (DECIDED, L-9)

| Method | What it counts |
|---|---|
| **One Paddle catalog discount code per channel** (for example one per library programme, newsletter or partner) | Paid purchases from that channel. Paddle's discount report counts redemptions; only catalog codes appear in reports (CHANNELS 3.2) |
| **Referral codes on licence keys** | Purchases referred by existing customers |
| **Search Console and Bing Webmaster Tools** (DNS verification by devops) | Queries, impressions and clicks for each guide |
| **Store dashboards** (extension stores, later the Microsoft Store) | Installs per store |
| **GitHub release download counts** | Installer downloads per release |
| **Before-and-after** | Weekly downloads and sales either side of a press piece or talk, logged in the outreach log |

Not used: UTM tags, any beacon or pixel, IP logging, and any in-app "where did you hear about us" question (netpolicy forbids that call). We accept that much growth will show as "direct". Even with full analytics, about 36 to 38% of DeleteMe's and Incogni's traffic does (CHANNELS 3.2).

### 7.5 Affiliates (DECIDED, L-8)

**No open affiliate programme in v1.** At a 40% commission on $39 (about $16), it would pay for itself (CHANNELS 2.9). But it would pay review sites to rank us, and their "best of" lists are exactly where our audience can't tell a paid placement from a judgement (POSITIONING rules 2 and 4). We accept being absent from affiliate-driven lists. Allowed instead: customer referrals with disclosure (7.3), and **named partners** (libraries, credit unions, MSPs) whose share goes back to their members as a discount, listed on a public partner page. We never take affiliate money from anyone (1.4).

### 7.6 The first 90 days (DECIDED, L-10; CHANNELS 4.4)

Cash budget for the first year: $0 to about $600 [estimate]: $5 Chrome Web Store fee, about $100 for workshop kits, $300 held for the gated newsletter test, the rest contingency.

1. **QW1, guides where the searches are (time only, starts now).** A Radaris guide (about 1,000 searches a month; broker-researcher verifies the steps first). Retitle and refresh the five biggest guides to match what people type: FastPeopleSearch removal, TruePeopleSearch removal, BeenVerified opt out, Spokeo opt out, Whitepages opt out. Each carries a "last checked" date. Title, description and link changes go to web-developer as `seo:` WR rows.
2. **QW2, a library and advocate kit plus 10 contacts a week (about $100).** A printable one-hour workshop: what people-search sites are, opting out of 3 big sites by hand, what Free My ID adds, and what it doesn't do. Contacts are library digital-literacy staff, senior centres and safety-net programmes, reached through their own contact forms. It works with Free today, before any paid plan exists.
3. **QW3, the free comparison slot and measurement.** The owner creates the AlternativeTo account (listing text ready). devops adds the Search Console and Bing DNS records, so from month 2 we can see which guides rank.

**Rules:** any channel that takes 20 hours of owner time with no measurable lift after 90 days stops. Never pay for reviews or rankings, never run pixel ads, never use fear or urgency.

### 7.7 The lead offer and the words (DECIDED, L-11 and L-12; MARKET 4.3 and 6.3)

**Who buys first:** the adult child (about 35 to 64) setting up a parent; next, patriotic and tech-wary adults aged 50 to 64; the "I do not consent" crowd aged 65+ is the largest group and our Free and word-of-mouth engine, but the most price-sensitive (MARKET 6.3) [estimate].

**Lead offer for the adult child:** Family. "Set up Mom and Dad, and everyone else, on one plan: up to 6 people, helper included, $69 a year (founding)." The gift is the two-year licence for someone else. The honest promise is that removal makes a phone number and address harder for strangers to find. We **never** say it stops scam calls (MARKET 6.2).

**Words we don't use** (and why): "AI" as a selling point (59% of people 65+ are more worried than excited about AI); "identity theft protection", "identity monitoring", "protect your identity" (not what we do, and banned by the processors); "guaranteed", "erase you from the internet", "100% removed"; "the only"; "Made in USA"; fear and alert words, red screens, pop-up or "security alert" visuals (the tech-support-scam look); pseudo-legal phrases ("UCC 1-308", "under common law", "I hereby reserve all rights", "notice to agent is notice to principal"), which belong to movements courts reject and would make us look like a scam. "Cloud" only inside "No cloud. No account.", with the note that requests carry your details to the sites you ask.

**Words we use:** "I do not consent", "my information", "my pictures", "people-search sites", "take yourself off the market", "proof", "receipts", "dated record", "yearly plan" with the price, the 30-day reminder and two-click cancel on the same line.

---

## 8. Projections: 24 months from the paid launch (0.8) [all estimates]

These are planning scenarios, not forecasts; we have no sales data yet. Re-run with `python3 -I docs/business/model_v1.py`. Month 1 is the month payments open. Founding prices apply in months 1 to 12, and standard prices to new buyers from month 13 (assuming 1.0 lands about a year after 0.8). Family averages 3 people and 35% of buyers. Running costs are $6,228 a year (4.2). Inputs come from the research (MARKET 6.1), re-run 2026-11-11.

| Inputs | Conservative | Base | Strong |
|---|---|---|---|
| New Free installs in month 1 | 200 | 600 | 1,500 |
| Monthly growth in new installs | 3% | 6% | 8% |
| New installs that become paying | 1.5% | **3%** | 5% |
| Older Free installs that upgrade each month | 0.03% | 0.05% | 0.10% |
| Monthly-plan churn per month | 8% | **6.5%** | 5% |
| Plus yearly renewal | 45% | **60%** | 75% |
| Family yearly renewal | 55% | **70%** | 80% |
| Buyers on yearly plans | 75% | **80%** | 85% |
| Refunds | 5% | **4%** | 3% |

| Result | Conservative | Base | Strong |
|---|---|---|---|
| Total Free installs by month 24 | 6,900 | 30,500 | 100,100 |
| Paying households, month 12 | 44 | 316 | 1,537 |
| Paying households, month 24 | 93 | **887** | 5,339 |
| People covered by paid plans, month 24 | 166 | 1,562 | 9,254 |
| Monthly recurring revenue (MRR), month 12 | $199 | $1,406 | $6,712 |
| MRR, month 24 | $508 | $4,766 | $28,182 |
| Yearly recurring revenue (ARR = MRR × 12), month 24 | $6,100 | **$57,200** | $338,200 |
| Gross margin (after card fees, postage, refunds) | 84% | 85% | 87% |
| Cash after running costs, months 1 to 24 added up | **−$5,800** | **+$46,800** | **+$331,100** |
| The same, after the one-off costs ($30,130) | **−$35,900** | **+$16,700** | **+$301,000** |
| Month the one-off costs are paid back | not within 24 months | **month 21** | month 8 |

**How to read it:**
- **Base** passes the 143 households that cover running costs in month 7 (cash is positive from month 1, because yearly plans are paid up front) and pays back the one-off costs in month 21. By month 36 it reaches about 2,000 households and $134,000 ARR.
- **Conservative** never reaches 143 households in two years (93 at month 24). If month-12 numbers look like this: keep costs at the infrastructure level, choose a funded audit programme over a paid one, delay insurance beyond the minimum, and put the effort into conversion (section 6), not price.
- **Strong** needs Lob's Startup plan once letters pass about 1,530 a month (around month 24; it pays for itself at that volume), and support load near zero (bar 9). At about 5,300 households, every support mail that reaches the owner matters.
- The research's own estimate before this re-run was $55,000 to $65,000 ARR and 900 to 1,000 households at month 24 (MARKET 6.1). The re-run lands at the bottom of that range.
- Yearly plans are counted as cash when paid, so cash in a month can jump while MRR rises smoothly.

---

## 9. Risks and what we do about them

| Risk | What could happen | What we do |
|---|---|---|
| **Chargebacks** | Older buyers don't recognise the card-statement name and dispute the charge | The merchant of record handles disputes inside its fee (Paddle [cited]); a clear statement name that includes "FREEMYID"; the 14-day renewal reminder; the receipt explains the charge in plain words |
| **Refund abuse with offline keys** | Someone buys, copies the key, refunds and keeps using it | The refund webhook adds the key id to a revoked list inside the signed feed; the app then stops getting the full feed and drops to Free. Key ids only, no PII. Key sharing stays on the honour system (D14), with the feed rate-limited per key |
| **Postage blow-out** | A heavy household uses far more mail than estimated | Fair-use allowances (1.2), top-ups at cost, the printable-letter option, a monthly look at the mail invoice; re-size the allowance after 3 months |
| **The mail vendor sees personal data** | Breaks "nothing sent to us" if done carelessly | Opt-in mailing, pass-through without storage, vendor named on the transparency page, minimum vendor retention, honest wording (CR-1) |
| **Subscription law** | State automatic-renewal laws (California's amended law since 1 July 2025) or a revived FTC rule | Our terms already exceed them: 14-day reminder, two-click cancel, pause as an equal option, clear consent to the renewal terms. The FTC's click-to-cancel rule was struck down by the Eighth Circuit on 8 July 2025 [cited], but the FTC still enforces ROSCA and Section 5. Attorney review (D6) before launch |
| **Unauthorised practice of law** | Complaint drafts or the attorney handoff look like legal advice | The person files; the app prepares (E1). The handoff only sends the person's own bundle to an attorney the person chooses; no fee (1.4). Attorney review (D6) |
| **Broker legal pushback** | Cease-and-desist letters, especially about the obstruction index; a broker blocks our user-agent suffix | Index only after 0.9 and attorney review (E3), facts with evidence only; insurance (4.2); a block becomes an evidence record and a complaint, never an evasion (EVIDENCE_ENGINE.md section 1) |
| **Competitor price war** | Someone matches $39 or offers free removals | Our costs are low (no staff, no per-user server work), so we can hold price. We compete on local-first, no account, postage included and the evidence trail, not on being cheapest |
| **Open-source forks** | A fork builds its own feed and gives it away | The AGPL allows forks, and they serve the mission. Our edge is the self-healing feed (nightly canaries, daily signed updates, section 7a), which costs real ongoing work to copy. The name and logo are protected by trademark (D7), so a fork can't sell as "Free My ID" |
| **One-person company** | The owner is the only human; illness or burnout stops payments, signing or support | Write down every money and signing process; a trusted person with sealed access instructions; renewals pause rather than fail if the feed stops |
| **Conversion stays at the low end** | Conservative scenario | Keep fixed costs lean; work the upgrade triggers (6.2); grow Family and bulk packs |

---

## 10. Decisions for the owner

| # | Decision | Options | Recommendation |
|---|---|---|---|
| **D5** | Final prices | (a) keep $39 / $4.99 / $69 forever; (b) **founding price = the 11-07 prices, locked; standard from 1.0 = $49 / $5.99 / $89**; (c) raise now | **(b).** Keeps the 11-07 decision for every early buyer, prices the postage and evidence work for later buyers, uses no fake urgency |
| **D4** | Merchant of record | **Paddle** (5% + 50¢, chargebacks and tax included); Lemon Squeezy (same headline fee, extra fees outside the US); Stripe Managed Payments (cheaper on monthly, dearer on yearly); plain Stripe plus a tax service (no merchant of record) | **Paddle.** Cheapest on the yearly plans we steer people to, handles sales tax and disputes [cited]. Before signing up, confirm (not yet checked) that it supports pausing, failed-payment card-update emails, non-renewing prepaid products and discount codes for referrals, all without our own customer accounts |
| **D3** | Business entity | Single-member LLC in the owner's home state; sell under the owner's own name; later | **LLC, formed during 0.6**, with its own bank account and EIN. It separates the owner's assets from broker legal pushback and is what processors, Apple and Microsoft signing expect. Check with the attorney (D6); this is not legal advice |
| **L-1** (new) | Lifetime licence | Yes; no | **No.** Offer the two-year prepaid key that never renews instead (1.3) |
| **L-2** (new) | Launch pricing | Founding price until 1.0; a percentage discount; none | **Founding price until 1.0**, locked for as long as the person stays subscribed. No countdown, and the end date announced plainly |
| **L-3** (new) | B2B timing | Partner programme now; bulk packs at 1.0 and partners in 1.x; nothing until 1.x | **Self-serve bulk key packs at 1.0; white-label and partner portal in 1.x (D8).** Safety-organisation free keys at 1.0 |
| **L-4** (new) | Mail allowance and top-ups | Unlimited postage; allowance plus top-up at cost; no mailing | **Plus 10 letters a year, Family 30 shared, top-up 10 for $12 at cost**; revisit after 3 months of real counts. Certified mail not in v1 |
| **L-5** (new) | Paid ads | Small test; none | **None in v1** (7.1). Revisit with real conversion data |
| **L-6** (new) | Referral reward | None; 2 months for the referrer and 1 month for the new buyer, capped; cash | **2 months / 1 month, capped at 12 months a year**, paid only after the 30-day refund window |
| **D17** | Who answers support at paid launch | (as in ROADMAP_TO_1.0) | Agents draft, owner approves at first, shrinking per bar 9. Budget the owner's time as the real support cost |

---

## 11. Sources (all checked 2026-11-11 unless noted)

Competitors:
- DeleteMe plan names, inclusions, human experts, renewal: https://joindeleteme.com/pricing/ (prices hidden on page). Prices SECONDARY: https://www.offlist.me/deleteme-pricing (source says checked 2026-10-23; OfflistMe sells a competing one-time product)
- Incogni: https://incogni.com/pricing
- Optery: https://www.optery.com/pricing/ (first 100,000 characters read); family: https://www.optery.com/family/
- Kanary: https://www.kanary.com/pricing
- Aura: https://www.aura.com/pricing
- EasyOptOuts: https://easyoptouts.com/ and refund terms https://easyoptouts.com/terms
- Privacy Bee: https://privacybee.com/pricing
- OneRep: own page https://onerep.com/pricing returned HTTP 403; prices SECONDARY from https://www.offlist.me/onerep-pricing (checked by the source 2026-10-23)
- Permission Slip: https://www.permissionslipcr.com/ redirects (301) to https://joindeleteme.com/permission-slip/
- Mozilla Monitor Plus shutdown: https://cyberinsider.com/mozilla-to-retire-monitor-plus-refocuses-on-core-privacy-services/ (published 2025-11-21); launch price: https://betanews.com/article/mozilla-monitor-plus (2024)

Costs:
- Paddle fees: https://www.paddle.com/pricing
- Lemon Squeezy fees: https://www.lemonsqueezy.com/pricing
- Stripe and Stripe Managed Payments: https://stripe.com/pricing
- PostGrid letter and certified prices, Starter cap: https://www.postgrid.com/pricing-print-mail/
- Lob plans: https://www.lob.com/pricing/print-mail
- USPS July 2026 prices (Forever stamp 82¢, certified fee $5.55), context only: https://www.letterstream.com/blog/usps-july-2026-postage-rate-increase-what-businesses-need-to-know/
- Cloudflare Workers: https://developers.cloudflare.com/workers/platform/pricing/ ; R2: https://developers.cloudflare.com/r2/pricing/
- Azure Artifact Signing $9.99 (SECONDARY; the official table hides the price): https://www.devclass.com/security/2026/01/14/code-signing-windows-apps-may-be-easier-and-more-secure-with-new-azure-artifact-service/4079554 and https://azure.microsoft.com/en-us/pricing/details/artifact-signing/

Benchmarks and law:
- Recurly churn benchmarks (July 2026 data): https://www.recurly.com/research/churn-rate-benchmarks
- Recurly, 76 million subscribers (2026-01-14): https://recurly.com/blog/analyzing-trends-of-76-million-subscribers/
- Freemium conversion rule of thumb (vendor blog, April 2026): https://www.appcues.com/blog/free-to-paid-conversion
- Facebook ads 2025 benchmarks: https://www.wordstream.com/blog/facebook-ads-benchmarks-2025
- FTC click-to-cancel rule vacated, 8 July 2025: https://www.cooley.com/news/insight/2025/2025-07-11-click-to-cancel-just-got-cancelled-eighth-circuit-vacates-entirety-of-ftcs-negative-option-rule
- California automatic-renewal law amendments, 1 July 2025 (law-firm summary): https://www.lowenstein.com/news-insights/publications/client-alerts/ftc-click-to-cancel-rule-on-hold-but-california-s-automatic-renewal-law-remains-intact-what-companies-need-to-know-privacy
- ABA Model Rule 7.2 (page returned 403 to us; *verify with the attorney*): https://www.americanbar.org/groups/professional_responsibility/publications/model_rules_of_professional_conduct/rule_7_2_communications_concerning_a_lawyers_services_specific_rules/

Internal: `docs/ROADMAP.md` section 2; `docs/roadmap/ROADMAP_TO_1.0.md` sections 2, 5, 7a and decisions; `docs/POSITIONING.md`; `docs/marketing/competitor-pricing.md`; branch `integrate/evidence-engine`: `docs/EVIDENCE_ENGINE.md`, `docs/roadmap/LEVERAGE.md`; `brokers/registry.yaml`; `docs/research/AUTOMATION_ROUTES.md`.
