# Operations, payments and legal: research for the business model

Internal research for Jordan Ellis (brand-marketing lead), feeding `docs/business/BUSINESS_MODEL_V1.md` sections 3, 4 and 10 and change requests CR-1 and CR-2. Nothing here is public. **Not legal or tax advice**: every legal point below is something to confirm with the attorney (D6).

Researched 2026-11-11. Every source was accessed on 2026-11-11 unless it says otherwise. **SECONDARY** marks anything taken from a third party, from memory of a policy, or not confirmed on an official page.

Ground rules this file assumes (from the plan): we sell offline licence keys, buyers never make an account with us, our servers keep no personal data, one owner in South Carolina runs the company with AI agents and no staff, and the paid plan includes mailed letters (CR-1).

---

## 1. Merchant of record or processor

### 1.1 What the choice means

- **Merchant of record (MoR):** the payment company is the legal seller. It collects and files sales tax and VAT everywhere, handles chargebacks and billing support, and the buyer's contract is with it. We get a monthly payout. This suits a company with no staff.
- **Processor (plain Stripe):** we are the seller. We register, collect and file sales tax ourselves (Stripe Tax only calculates it), we fight chargebacks ($15 each), and our name is the one regulators look at under the auto-renewal laws.

### 1.2 Side-by-side

| | **Paddle** (Billing) | **Lemon Squeezy** | **FastSpring** | **Stripe Managed Payments** (MoR) | **Plain Stripe + Billing + Tax** (processor) |
|---|---|---|---|---|---|
| Fee on a US card | **5% + 50¢**, all in [1] | **5% + 50¢**; "small additional fees" outside the US [6] | **Not published**; quoted by volume [9]. Commonly reported as about 5.9% + 95¢ (SECONDARY) | **2.9% + 30¢, plus 3.5%** [12]; subscriptions also need Billing, which normally adds 0.7% (SECONDARY whether it applies on top) | 2.9% + 30¢ + Billing 0.7% + Tax 0.5% = **4.1% + 30¢** [12]; +1.5% for foreign cards, +1% currency conversion |
| On $39 yearly | $2.45 | $2.45 | about $3.25 (SECONDARY) | $2.80 ($3.07 with Billing) | $1.90 |
| On $4.99 monthly | $0.75 | $0.75 | about $1.24 (SECONDARY) | $0.62 ($0.66) | $0.50 |
| Chargebacks | Paddle handles them, included [1] | Included | Included | Stripe handles them, but the **$15 dispute fee is still charged** [13] | We handle them; **$15 per dispute**, +$15 to counter [12] |
| Sales tax and VAT | Paddle collects, files and remits [1] | LS collects and remits | FastSpring collects and remits | Stripe files and remits in 80+ countries [13] | **We register and file.** EU and UK VAT have no threshold for non-resident sellers of digital services, so one EU sale means registering, or we sell US-only (SECONDARY: general VAT rule, check with the accountant) |
| Pause a subscription | Yes, by API or dashboard, open-ended or with a resume date; **buyers can't pause it themselves**, so the app's pause button calls our Worker, which calls the Paddle API [2] | Yes, by API (`pause.mode` void or free, optional `resumes_at`) [8] | Yes, by API and from the buyer's account page; it starts at the next renewal date [10] | Yes (Billing `pause_collection`) [14] | Yes (`pause_collection`, indefinite or until a date) [14] |
| Prepaid 2-year key that never renews | Yes: a one-time price (`billing_cycle: null`) [4] | Yes: a one-off product | Yes: a one-off product | Yes: one-time Checkout | Yes: one-time Checkout |
| Coupons and referral codes | Yes: codes with usage limits, expiry dates, product limits, and discounts that repeat for N billing periods; created by API [3]. **No built-in referral programme**: we would issue one code per referral via the API | Yes: discounts **and a built-in affiliate programme** | Yes: coupons (SECONDARY detail) | Yes: Stripe promotion codes (SECONDARY that all coupon types work under MoR) | Yes: promotion codes |
| Card-update (dunning) emails sent for us | **Yes, at no extra cost**: Retain sends up to 4 recovery emails (days 1, 3, 5, 7) plus smart retries; without Retain, 7 retries over 30 days [5][5a] | Yes: built-in failed-payment emails (SECONDARY) | Yes (SECONDARY) | Yes: Stripe sends failed-payment and expired-card emails from Link [13] | Yes: switch on "Send emails when card payments fail" and "expiring cards"; each has a link to update the card [15] |
| Licence keys | **No native keys** in Paddle Billing. Use the `transaction.completed` webhook to our key signer (design in 1.4) | **Native licence keys and a licence API** | **Native "remote server request"**: FastSpring calls our URL during the order and puts the returned key in its receipt email [11] | No native keys. Webhook to our signer | No native keys. Webhook to our signer |
| Does the buyer need an account? | **No.** Buyers manage their purchase in Paddle's portal by entering their email and clicking a link Paddle sends; no password [5b]. We can also open the portal for them by API | No (order page reached by email link, SECONDARY) | No (account page by email link) | **Guest checkout is allowed, but guests are asked to create a Link account** to manage or cancel orders [13]. We can offer the Stripe Customer Portal instead | No: Checkout as a guest, Customer Portal by email link |
| Refunds | We refund by API or dashboard. Paddle's buyer terms give EU/UK buyers a 14-day right to withdraw [7] | We refund | We refund | We refund; **Stripe may refund within 60 days without asking us, and will refund if we don't answer support within 48 hours** [13] | We refund |
| Payouts to a US single-member LLC | Yes. Monthly: created on the 1st, sent by the 15th, **$100 minimum** carried forward; wire or Payoneer [16] | Twice a month, bank or PayPal [6] | Yes (SECONDARY schedule) | To our Stripe balance on Stripe's normal schedule | Daily to weekly |
| What the buyer's card statement shows | Paddle | Lemon Squeezy / Link | FastSpring | **`LINK.COM* FREEMYID`** [13] | Our name |

### 1.3 Acceptable-use policies: the real risk for a privacy product

This matters more than half a percent of fees. **Two of the four ban categories we sit next to:**

- **Paddle** (help centre, updated 13 April 2026) [17] prohibits:
  - "Credit card and identity theft protection, including but not limited to age verification" (inside "Trading and financial services");
  - "System Health Products", including antivirus;
  - "'Physical products' or products that require physical delivery";
  - "Human services that are not related to a software offering".
  - It also says "VPN and proxies" is a restricted category needing extra checks, and "store credit, gift cards, vouchers" are listed as stored value.
- **Stripe** (restricted businesses, updated 22 September 2026) [18] prohibits "Identity theft protection services including monitoring and recovery" and "credit repair". Managed Payments also requires "a fully automated digital product" and excludes physical goods and "professional services" [19].
- **Lemon Squeezy** [20] prohibits "Services of any kind" and "Physical goods of any kind", and "Any products restricted by our payment processing partners" (Stripe's list above).
- **FastSpring's** published prohibited list is short (adult, tobacco, pharmaceuticals, gambling, hate, third-party payment processing) and does not name identity-theft protection [21]. But every product "must have digital fulfillments", and its full terms may say more (SECONDARY: we did not find a longer list).

**What this means for us:**
1. **Free My ID is not identity-theft protection.** It is downloadable software that sends opt-out and deletion requests from the buyer's own computer. It does not monitor credit, does not promise recovery and does not insure. But an underwriter skimming "removes your personal data from brokers" could file it under that heading. **The checkout description, the website and the seller application must say "privacy software" and never "identity theft protection", "identity monitoring" or "protect your identity"** (a copy rule for POSITIONING).
2. **The mailed letters are the weak point.** A paid add-on that puts paper in the post is "physical delivery" on a strict reading of Paddle, Lemon Squeezy and Stripe Managed Payments. **Safer:** sell no separate "letter top-up" product through the MoR at launch. Describe mailing as a feature of the software subscription ("the app can post your opt-out letter for you through our print partner, up to 10 a year"), which is how the plan already bundles it. Revisit top-ups once the MoR has approved the product in writing.
3. **Gift keys** should be sold as "a 2-year licence for someone else", not as a "gift card" or stored value.
4. **Before signing up, the owner must get written approval** of the exact product description from whichever MoR is chosen. This is the one open item that could change the recommendation. (We contacted no one; this is for the owner.)

### 1.4 History of bans and trouble

- **Paddle and the FTC (16 June 2025):** Paddle paid $5 million to settle FTC charges that it processed payments for deceptive tech-support schemes using fake virus alerts. It is now permanently barred from processing for tech-support merchants that use telemarketing or pop-up security messages, and must screen and monitor clients [22]. That is why antivirus and device "security" tools are now prohibited. Expect Paddle's onboarding to look hard at anything that sounds like security software. Our product is not that, but our first application must say so plainly.
- **Lemon Squeezy:** Stripe bought it in 2024. Its own CEO wrote on 28 January 2026 that the team's work on Stripe Managed Payments slowed support and product updates, and that the goal is "an easy way to migrate to Stripe Managed Payments" [23]. No shutdown date has been announced, but **starting on a platform that is being folded into another is a bad idea for a company with no staff.**
- **Data-removal competitors:** Optery's privacy policy names Stripe as its payment processor [24], so Stripe (as a processor) does accept at least one direct competitor despite the identity-theft line. We found no public case of a data-removal company being dropped by Paddle, FastSpring or Stripe (searched; absence of evidence only).
- **Stripe** is known for freezing accounts after sudden risk reviews (SECONDARY: widely reported, no single official source).

### 1.5 Licence-key delivery without keeping personal data (for CR-2)

Works with Paddle, Stripe Managed Payments or plain Stripe:

1. Buyer pays on the MoR's checkout. The MoR emails the receipt and order number; we never see the card and we never send that email.
2. The MoR calls our Cloudflare Worker with a signed webhook (`transaction.completed` on Paddle). The Worker checks the signature and signs a licence key holding **only**: key id, plan, expiry, and the MoR's subscription or transaction id. No name, no email.
3. The checkout success page (Paddle.js `checkout.completed` event gives the transaction id) asks the Worker for the key and shows it with a "copy into Free My ID" button. Nothing is stored apart from the key-id-to-subscription-id row that CR-2 needs for two-click cancel, pause and refund revocation.
4. **Lost key:** a "Find my key" page takes the order number from the MoR's receipt, the Worker looks it up by API and re-signs the key. The Worker must not log or keep the email that the MoR's API returns (qa-security check).
5. **Refunds:** the `adjustment.created` / refund webhook puts the key id on the signed revocation list in the feed (CR-2).

FastSpring's "remote server request" does the same in one step and puts the key in FastSpring's own receipt email, so we never handle delivery at all [11]. Lemon Squeezy has native keys but see 1.4.

### 1.6 Recommendation

**Paddle, conditional on written approval of the product description before any code is written against it.** Reasons:
- Lowest effective fee on the yearly plans we steer people to (6.3% on $39), with tax filing, disputes and dunning emails included and no $15 dispute fee.
- Buyers never need an account; the portal works by emailed link; pause, one-time 2-year prices and limited-use discount codes are all supported.
- Plain Stripe looks cheaper per charge, but makes us the seller: we would carry sales-tax registration, dispute fees and the auto-renewal compliance ourselves, which a no-staff company should not.

**Fallback order if Paddle says no:** (1) **FastSpring**, which has the shortest prohibited list, native remote licence keys and buyer-side pause, but get a written quote; (2) **Stripe Managed Payments**, but note the `LINK.COM*` statement line, the push to create a Link account and Stripe's own identity-theft ban; (3) plain Stripe + Billing + Tax, selling to US buyers only.

**Changes to Jordan's numbers:** keep Paddle at 5% + 50¢. The Stripe Managed Payments row in 4.1 should add the 0.7% Billing fee (SECONDARY) and the $15 dispute fee.

### Sources for section 1

1. Paddle pricing, https://www.paddle.com/pricing
2. Paddle, Pause subscriptions, https://developer.paddle.com/build/subscriptions/pause-subscriptions
3. Paddle, Discounts, https://developer.paddle.com/build/products/offer-discounts-promotions-coupons
4. Paddle, Products and prices, https://developer.paddle.com/build/products/create-products-prices
5. Paddle, Payment recovery and dunning, https://developer.paddle.com/build/retain/configure-payment-recovery-dunning ; 5a. Paddle Retain, "at no extra cost", https://www.paddle.com/retain ; 5b. Paddle, Customer portal, https://developer.paddle.com/concepts/customer-portal
6. Lemon Squeezy pricing, https://www.lemonsqueezy.com/pricing
7. Paddle checkout buyer terms, https://www.paddle.com/legal/checkout-buyer-terms
8. Lemon Squeezy API, Update a subscription, https://docs.lemonsqueezy.com/api/subscriptions/update-subscription
9. FastSpring pricing, https://fastspring.com/pricing/
10. FastSpring, Pausing subscriptions, https://developer.fastspring.com/docs/pausing-subscriptions
11. FastSpring, License keys (remote server request), https://developer.fastspring.com/docs/license-key-fulfillments
12. Stripe pricing, https://stripe.com/pricing
13. Stripe, How Managed Payments works, https://docs.stripe.com/payments/managed-payments/how-it-works
14. Stripe, Pause payment collection, https://docs.stripe.com/billing/subscriptions/pause-payment
15. Stripe, Automate customer emails, https://docs.stripe.com/billing/revenue-recovery/customer-emails
16. Paddle, When and how do I get paid?, https://www.paddle.com/help/manage/get-paid/when-and-how-do-i-get-paid
17. Paddle, What am I not allowed to sell (updated 13 April 2026), https://www.paddle.com/help/start/account-verification/what-am-i-not-allowed-to-sell-on-paddle
18. Stripe, Restricted businesses (updated 2026-09-22), https://stripe.com/legal/restricted-businesses
19. Stripe, Managed Payments eligibility, https://docs.stripe.com/payments/managed-payments/eligibility
20. Lemon Squeezy, Prohibited products, https://docs.lemonsqueezy.com/help/getting-started/prohibited-products
21. FastSpring, Managing your products ("Prohibited Sales"), https://developer.fastspring.com/docs/managing-your-products
22. FTC press release, 16 June 2025, https://www.ftc.gov/news-events/news/press-releases/2025/06/paddle-will-pay-5-million-settle-ftc-allegations-unfair-payment-processing-practices-facilitation
23. Lemon Squeezy, "2026 update" (28 January 2026), https://www.lemonsqueezy.com/blog/2026-update
24. Optery privacy policy (Stripe named as payment processor), https://www.optery.com/privacy-policy (via search snippet, SECONDARY)

---

## 2. Entity, licences, insurance, trademark, auto-renewal law

### 2.1 South Carolina single-member LLC

| Step | Cost | Notes |
|---|---|---|
| Articles of Organization, SC Secretary of State | **$110** | Set by statute, S.C. Code Title 33 Ch. 44 [25]. Filed online at businessfilings.sc.gov or on paper form F0006 [26]. Some guides add a $15 electronic-records fee for online filing (SECONDARY) |
| Annual report | **$0** | SC has no annual report for an LLC taxed as a disregarded entity or partnership. An LLC that elects corporate or S-corp tax pays at least $25 a year in corporate licence fee (SECONDARY, several guides; check with the accountant) |
| Registered agent | **$0 to about $300 a year** | The owner can be their own agent for free, but **the agent's street address goes on the public record**. For an owner who sells privacy, a commercial agent (typically $50 to $300 a year, SECONDARY) keeps the home address off the state database. Recommended |
| EIN from the IRS | **$0** | Free, online, issued at once (IRS; SECONDARY that the page is unchanged, the IRS site was not fetched) |
| Operating agreement | $0 (template) to attorney time | Not filed with the state, but banks and processors may ask for it |
| Business bank account | usually $0 | Paddle pays out by wire, so pick a bank with free or cheap incoming wires |

**Order of steps:** (1) name check and file the Articles (about $110 plus the agent); (2) EIN; (3) bank account; (4) local business licence; (5) then apply to the MoR, Microsoft or SignPath signing and the stores under the LLC's name and EIN.

### 2.2 Local business licence (Woodruff / Spartanburg County)

- **Spartanburg County** does not appear to require a county business licence in unincorporated areas (SC Association of Counties chart and a county resource page) [27]. SECONDARY: no current official county page found.
- **City of Woodruff:** if the business address is **inside the city limits**, a city business licence is required. The base fee is reported as **$40**, plus an amount based on gross income and business class [28] (SECONDARY: Harbor Compliance listing; the city's own schedule was not online). SC cities now use the standard statewide class schedule (Act 176 of 2020), so expect the fee to rise with gross receipts.
- **To do (owner):** confirm whether the address is inside Woodruff city limits; if so, call the city (864-476-8154 per the listing) for the current schedule. Budget **$40 to $150 a year** at our size [estimate].
- **SC retail licence ($50, Department of Revenue):** probably **not needed** while a merchant of record is the legal seller, because the MoR collects and remits the tax. With plain Stripe we would need it and would need to check whether SC taxes downloaded software (SECONDARY, accountant).

### 2.3 Insurance

| Cover | Typical cost | Basis |
|---|---|---|
| Technology E&O (professional liability), $1M/$1M, $2,500 deductible | **about $1,330 a year** ($111 a month) | Insureon's figure for software developers [29] |
| Cyber liability | **about $1,490 a year** ($124 a month) | Insureon, software developers [29] |
| General liability, $1M/$2M | about $385 a year | Insureon [29] |
| Range across all small IT firms | E&O $500 to $9,000+ a year; 45% of IT firms pay under $100 a month | Insureon tech overview (SECONDARY, search summary) |

**What we need:** tech E&O **with media liability** (a broker claiming defamation or interference over our letters) and **cyber** (a bad release, or a leaked signing key). Many tech E&O policies bundle cyber, which can bring a combined quote to roughly **$1,500 to $3,000 a year** (SECONDARY, estimate). General liability is cheap and some MoRs or partners ask for it. A privacy-tool business that sends legal-style letters may be rated higher than a plain software shop. **Jordan's $1,500 is the low end; use $2,500.** Get quotes only after the LLC exists (insurers quote the entity).

### 2.4 Trademark (USPTO fees in force for 2026)

From 37 CFR 2.6, current text [30]:

| Item | Fee per class |
|---|---|
| Electronic application (base) | **$350** |
| Surcharge: insufficient information | $100 |
| Surcharge: free-form description instead of the ID Manual wording | $200 |
| Surcharge: each extra 1,000 characters of description | $200 |
| Statement of use (intent-to-use filing) | $150 |
| Six-month extension to file the statement of use | $125 each |
| Section 8 declaration (years 5 to 6) | $325 |
| Renewal (every 10 years) | $325 (plus the section 8 filing) |

**Likely filing:** "FREE MY ID" (word mark) in **class 9** (downloadable software) and **class 42** (non-downloadable software / software services), using ID Manual wording to avoid surcharges.
- Already in use: 2 × $350 = **$700**.
- Intent to use: $700 now + 2 × $150 = **$1,000**, plus $250 per six-month extension if needed.
- A clearance search by an attorney typically adds **$500 to $1,500** (SECONDARY). "Free My ID" may draw a descriptiveness refusal; the attorney should judge (D7).
- **Jordan's $1,000 covers the government fees only; budget $1,500 to $2,500 with the clearance search.**

### 2.5 Auto-renewal laws: do the plan's terms fit?

The plan says: a reminder 14 days before a yearly renewal, two-click cancel from the app, pause, and the price lock.

**Federal:**
- The FTC's 2024 "click-to-cancel" amendments to the Negative Option Rule were **vacated in full by the Eighth Circuit on 8 July 2025**, days before the 14 July compliance date, because the FTC skipped the preliminary regulatory analysis [31].
- The FTC **restarted rulemaking**: an advance notice of proposed rulemaking was issued on 11 March 2026 asking whether to cover automatic renewals and free-trial conversions [32] (law-firm summaries; no proposed rule text found as of 2026-11-11, SECONDARY).
- **ROSCA still applies today**: clear disclosure of the material terms before billing, express informed consent, and a simple way to stop recurring charges. The FTC keeps enforcing it [32].

**California (Bus. & Prof. Code 17600 et seq., as amended by AB 2863, in force 1 July 2025)** [33][34]:
- Express affirmative consent to the renewal terms, separate from the rest; keep proof of consent for **3 years, or 1 year after the contract ends, whichever is longer**.
- An **annual reminder** of what the service is, how often and how much it charges, and how to cancel, sent by the same medium used to sign up.
- Online cancellation by the same medium, "without unnecessary barriers or delays": a **"click to cancel"** link or button.
- **Save offers are allowed only if a prominent button that cancels immediately is shown on the same page.** Our "pause instead?" offer must sit next to a working "Cancel now" button and must not add a step.
- Notice of a price change **7 to 30 days** before it takes effect, with how to cancel. (The price lock makes this rare, but the founding-to-standard change only affects new buyers, so it is fine.)

**New York (Gen. Bus. Law 527-a, latest revision 7 November 2025)** [35]:
- For an initial paid term of a year or more that renews for six months or more, the reminder must arrive **at least 15 and at most 45 days before the cancellation deadline**.
- Material changes such as a price rise: notice 5 business days to 30 days before the change. Save offers allowed but cancellation can't be obstructed or delayed.

**Other states** (law-firm and aggregator summaries, **SECONDARY**) [36][37]:
- Massachusetts (940 CMR 38.00, in force 2 September 2025): notice **5 to 30 days** before the cancellation deadline for plans longer than 31 days.
- Utah: reminder **30 to 60 days** before renewal for terms over 45 days.
- Minnesota (from 1 January 2025) and Connecticut (from 1 July 2026): at least one **annual** reminder whatever the term.
- Colorado: a one-step online cancellation link (from 6 August 2025); save offers only with a cancel button on the same page.
- Connecticut: when a buyer says "cancel" on the phone it must happen at once, and the buyer must be told they can cancel before any retention offer.
- North Carolina (one of the family states) has its own auto-renewal statute, N.C.G.S. 75-41 (SECONDARY: not fetched; check notice window).
- South Carolina: we found no SC auto-renewal statute (SECONDARY).

**Verdict: two-click cancel fits; the 14-day reminder does not.**

1. **Move the yearly-renewal reminder to 30 days before renewal.** Thirty days falls inside every window above: NY 15 to 45, MA 5 to 30, Utah 30 to 60. Fourteen days is **too late for New York and Utah**. A second, friendly reminder at 7 days is fine.
2. **Monthly plans need a yearly reminder** too (CA, MN, CT): one email a year with the price, the frequency and how to cancel.
3. **Who sends the reminders when we hold no emails?** Only the merchant of record has the buyer's email. Paddle's buyer terms say it sends "reminder notices about your Subscription where required by law in your territory of purchase" [7]. Stripe Managed Payments always sends a 12-month anniversary email 15 days ahead by default, adjustable but never under 7 days [13]. **15 days fits NY only at the edge and misses Utah**, so set it to 30. Before launch, confirm in writing that the MoR sends a reminder 30 days before each yearly renewal and once a year for monthly plans. The app can show the same notice on screen, but it doesn't replace the email.
4. **Two-click cancel:** fine, as long as the cancel button works in the app and in the MoR's portal. **Turn off or redesign Paddle's built-in Cancellation Flow retention offer** [5b] so that "Cancel now" sits on the same screen as any offer (CA, CO).
5. **Consent:** the checkout must show the renewal terms (price, how often, "renews until you cancel", how to cancel) next to a separate tick box or button. Keep the consent record: the MoR's transaction record should cover this. **Ask the attorney to confirm.**
6. **The 2-year prepaid key never renews,** so it is outside these laws. Its end-of-term reminders (30 and 14 days) are goodwill only.

### Sources for section 2

25. S.C. Code Title 33 Chapter 44 (LLC fees), https://www.scstatehouse.gov/code/t33c044
26. SC Secretary of State, downloadable forms (Articles of Organization F0006, $110), https://businessfilings.sc.gov/BusinessFiling/Home/DownloadForms?pdfCategoryId=2
27. SC Association of Counties, county business licence chart, https://www.sccounties.org/sites/default/files/uploads/services/research/local_taxes/business-license-registration.pdf ; OneSpartanburg resource hub, https://www.onespartanburginc.com/business/business-resource-hub/ (both SECONDARY, via search)
28. Harbor Compliance, City of Woodruff Code Enforcement Department, https://www.harborcompliance.com/agency/city-of-woodruff-code-enforcement-department-sc (SECONDARY)
29. Insureon, software developer insurance cost, https://www.insureon.com/technology-business-insurance/software-developers/cost
30. 37 CFR 2.6, trademark fees (eCFR, current), https://www.ecfr.gov/current/title-37/chapter-I/subchapter-A/part-2/subpart-A/section-2.6
31. Morgan Lewis, "FTC's click-to-cancel rule vacated ahead of planned July 14 effective date" (July 2025), https://www.morganlewis.com/pubs/2025/07/ftcs-click-to-cancel-rule-vacated-ahead-of-planned-july-14-effective-date ; Fenwick, https://www.fenwick.com/insights/publications/eighth-circuit-vacates-ftcs-click-to-cancel-rule
32. Gibson Dunn, "FTC restarts negative option rulemaking after Eighth Circuit vacatur; enforcement under ROSCA continues" (February 2026), https://gibsondunn.com/ftc-restarts-negative-option-rulemaking-after-eighth-circuit-vacatur-enforcement-under-rosca-continues/ ; Greenberg Traurig (March 2026), https://www.gtlaw.com/pt/insights/2026/3/ftc-seeks-comment-on-potential-updates-to-negative-option-rule
33. Fenwick, "California tightens requirements for automatically renewing subscriptions", https://fenwick.com/insights/publications/california-tightens-requirements-for-automatically-renewing-subscriptions
34. Barnes & Thornburg (7 July 2025), https://btlaw.com/en/insights/alerts/2025/california-expands-automatic-renewal-law-new-requirements-now-in-effect
35. New York General Business Law 527-a, https://www.nysenate.gov/legislation/laws/GBS/527-A
36. ZwillGen, auto-renewal update (updated 27 April 2026), https://www.zwillgen.com/auto-renewal/auto-renewal-update-legal-landscape-imposes-complex-obligations-subscription-businesses/
37. Loop, US automatic renewal laws summary, https://help.loopwork.co/en/articles/12708349-united-states-automatic-renewal-laws-requirements-loop-compliance (SECONDARY)

## 3. Print-and-mail vendors (CR-1)

### 3.1 Vendor comparison (one-page, black-and-white, first-class US letter, postage included)

| | **Lob** | **PostGrid** | **Click2Mail** | **LetterStream** |
|---|---|---|---|---|
| Price per letter, entry plan | **$1.060** on Developer ($0/month, up to 6,000 a year); $0.89 on Startup ($260/month); $0.86 on Growth ($550/month) [38][39] | **$1.059** on Starter ($0/month, up to 500 a month; overage by quote) [40] | about **$1.45**, +$0.75 an extra sheet (SECONDARY: aggregator dated 2026-09-02; Click2Mail's site refused automated reads) [41] | **from $1.27**, no monthly fee [42] |
| Extra page | $0.10 | $0.10 | $0.75 a sheet (SECONDARY) | not checked |
| Certified mail | +$6.95 [39] | $6.94 total, $9.85 with electronic return receipt [40] | yes (SECONDARY) | from $8.63; $11.54 with e-return receipt [42] |
| API | REST, well documented; webhooks | REST | REST, REST batch XML, SOAP; HTTP Basic auth (SECONDARY) [43] | API listed, not reviewed |
| **Published retention** | **Yes: mailpiece data and inline addresses deleted after 90 days by default; API logs kept 30 days** (33-day floor for billing). Shorter terms by request to security@lob.com [44] | **Nothing published.** The DELETE letter call only cancels a letter; it doesn't erase it [45] | **12 months** after mailing (90-day fulfilment + 9 months for USPS rules) [43] | **1 year** [42] |
| SOC 2 | **Type II, annual, all five trust criteria** [46] | Type II report for Print & Mail (Prescient Assurance), under NDA [47] | Summary under NDA (SECONDARY) | not stated |
| HIPAA / BAA | Yes (BAA; Enterprise plan per pricing page) [38][46] | Standard BAA on request; HIPAA on Enterprise [40][47] | BAA required for HIPAA users [43] | HIPAA badge [42] |
| Encryption | TLS 1.2+ in transit, AES-256 at rest [46] | "Encryption", on AWS, no detail [47] | not checked | not checked |
| US printing | "Nationwide network of printers", audited; no locations listed [46] | "Compliant Print Network", no locations [47] | US (SECONDARY) | US (SECONDARY) |
| Per-user keys or tokens for a device | No. Live and test secret keys only; publishable keys are for address checks (SECONDARY) | No (SECONDARY) | Per-account logins only | not checked |

**Note:** the old Lob "starting at $0.828 / $0.658" figures on the marketing page are not the first-class letter price. Jordan's model uses $1.059 (PostGrid); Lob Developer at $1.060 is the same cost.

### 3.2 Can the address go straight from the user's computer to the vendor?

**Not safely, with any vendor we checked.** Every API authenticates with an account-wide secret key. A key shipped inside the app can be pulled out by anyone and used to mail anything on our bill. None of the four offers a scoped, prepaid or single-use token a device could hold. Giving each user their own vendor account would break "no accounts". So **a small relay that holds the key is needed.** The honest goal is "**passes through, never stored**", not "never touches our server".

### 3.3 Proposed architecture: a transit-only mail relay

1. **Off by default.** Mailing is an opt-in switch in the app. The first time it is turned on, the app shows a short plain notice: what is sent (the letter, your name and your return address), to whom (Lob, named), how long Lob keeps it (90 days), and that our relay doesn't save it. The default without opt-in is "print it yourself": the app makes the PDF and the user posts it with a stamp. That costs us nothing and involves no third party.
2. **The app builds the letter on the device** (the existing jinja2 templates) as a PDF. It contains only what the broker needs: name, mailing address, and the request. No date of birth unless the broker's form requires it.
3. **The app sends one HTTPS request to a separate Worker route** (`mail.freemyid.org`), with:
   - the PDF;
   - the return address;
   - the broker id from the signed registry;
   - the licence key.
4. **The Worker, in memory only:**
   - checks the licence key's signature and the letter allowance. It counts by key id only, in a KV/Durable Object counter with no PII.
   - **looks up the recipient address from the registry by broker id.** The app never sends a free-form recipient, so the relay can only mail data brokers and can't be used to mail anyone else.
   - forwards the request to Lob with the secret key from Worker secrets;
   - returns only Lob's letter id and expected delivery date to the app.
5. **No storage, no logs.** For that route only:
   - Workers Logs, Logpush, tail and request sampling are off.
   - No R2, KV or D1 write contains the body or the address.
   - The body is streamed, never cached.
   - Errors are reported with a code, never with the payload.

   qa-security adds a test and a config check for this (CR-1 acceptance).
6. **The app keeps the receipt.** The Lob letter id and tracking go into the local evidence record (the evidence engine), not on our side.
7. **Vendor retention set to the minimum.** Ask Lob in writing for the shortest retention it allows (the documented floor is 33 days for billing). Don't use Lob's Addresses API, because saved addresses are excluded from automatic deletion [44].
8. **Named publicly.** On the transparency page:
   - the vendor's name and a link to its privacy policy and retention page;
   - the exact fields sent;
   - "Our mail relay passes your letter to Lob and keeps no copy. Lob keeps it for up to 90 days, then deletes it."

   POSITIONING and MARKETING_COPY must change "nothing is sent to us" to "nothing is stored by us; if you choose mailed letters, the letter passes through our relay to our print partner".
9. **Merchant of record fit.** Keep mailing inside the subscription as a software feature with an allowance (section 1.3, point 2). Don't sell a separate physical "letter pack" until the MoR approves it in writing.

**Vendor recommendation: Lob, Developer plan ($0 a month, $1.060 a letter).** It matches PostGrid on price and publishes a 90-day deletion policy, a SOC 2 Type II audit, and its encryption. PostGrid publishes no retention terms. Click2Mail and LetterStream keep data for a year and cost more. Move to Lob Startup ($260 a month, $0.89 a letter) only at about **1,530 letters a month** ($260 ÷ $0.17), where the saving ($0.17 a letter) pays for the plan. Lob Developer's cap of 6,000 letters a year covers about 3,000 people at 2 letters each, like PostGrid Starter's 500 a month.

### Sources for section 3

38. Lob print-and-mail pricing, https://www.lob.com/pricing/print-mail
39. Lob help, Pricing details (USPS rates effective 12 July 2026), https://help.lob.com/print-and-mail/ready-to-get-started/pricing-details
40. PostGrid print-and-mail pricing, https://www.postgrid.com/pricing-print-mail/
41. FrontDeskReview, Click2Mail pricing (updated September 2026), https://frontdeskreview.com/software/direct-mail-automation/click2mail/ (SECONDARY)
42. LetterStream pricing, https://www.letterstream.com/mailing/pricing
43. Click2Mail security page, https://click2mail.com/security (via search snippet; site blocked automated reads, SECONDARY); Click2Mail HIPAA statement, https://support.click2mail.com/article/6-hipaa-compliance-statement
44. Lob help, Data retention, https://help.lob.com/resources/data-retention
45. PostGrid API, Cancel letter, https://guides.postgrid.com/api/resources/print_mail/subresources/letters/methods/delete
46. Lob security, https://www.lob.com/security
47. PostGrid security, https://www.postgrid.com/security/

## 4. Costs not yet counted

### 4.1 Windows code signing

| Path | Cost | Publisher name shown on the installer | Catch |
|---|---|---|---|
| **SignPath Foundation** (applied 2026-11-07, pending) | **$0** | "SignPath Foundation", not us [48] | The project must use an OSI licence "without commercial dual-licensing for all components" and "may not contain any proprietary, non open-source component" [48]. AGPL with paid features unlocked by a licence key in the same open code should qualify, but **a paid tier is not addressed in their terms (page marked draft)**, so ask SignPath before relying on it. It also hides the owner's name, which suits a privacy product |
| **Azure Artifact Signing** (formerly Trusted Signing), Basic | **$9.99 a month = about $120 a year**; Premium $99.99 a month (SECONDARY: Microsoft's own page shows "$-" and the figures come from a mirror of Microsoft's SKU docs) [49][50]. Basic includes 5,000 signatures a month [49] | **The validated legal name**: custom CN/O is not allowed [51] | A paid Azure subscription is required (no free or trial). Billing starts when the account is created, not pro-rated [51]. **Individuals must be in the US or Canada**, and an individual certificate puts **the owner's own legal name** on every installer. Organisation validation is the alternative, but community answers say it needs **3 years of verifiable business history**, which a new LLC lacks (SECONDARY) [52]. No EV certificates [51] |

**Practical path:** keep SignPath as plan A. If it is refused, Azure Basic at about $120 a year is plan B. Signing as an individual puts the owner's legal name in public, so that needs the owner's explicit yes (Tier 3). Signing as the LLC may have to wait until the company is old enough (SECONDARY). Neither path gives instant SmartScreen reputation; it builds with downloads [51].

### 4.2 Browser stores and Apple

| Item | Cost | Notes |
|---|---|---|
| Chrome Web Store | **$5 once** | Google's page confirms a one-time fee but not the amount; $5 is from Google's 2010 announcement and later guides (SECONDARY) [53] |
| Microsoft Edge Add-ons | **$0** | "There is no registration fee" [54] |
| Firefox Add-ons (AMO) | **$0** | No developer fee (SECONDARY: not fetched) |
| Apple Developer Program (later, for macOS notarisation) | **$99 a year** [55] | Enrolling as an organisation needs a legal entity (no DBAs), a **D-U-N-S number** (free from Dun & Bradstreet), a work email on the company domain, and a working public website [55]. Fee waivers are for non-profits, schools and government only |

### 4.3 Domains and email

| Item | Cost | Notes |
|---|---|---|
| freemyid.org renewal at Cloudflare Registrar | **about $11.20 a year** | Cloudflare charges the registry and ICANN cost with no markup [56]. The .org wholesale price rose from $9.93 to **$11.00 on 1 June 2026** [57]; plus the ICANN fee of about $0.20 (SECONDARY). Budget $25 for two domains (for example a defensive .com) |
| Sending email (Resend) | **$0** on Free: 3,000 a month, 100 a day, 3 domains. Pro $20 a month for 50,000 [58] | We send very little: the MoR sends receipts, renewal notices and card-update emails. The free tier is enough until a newsletter or alerts exist |
| Receiving support email | **$0** with Cloudflare Email Routing (forward to the owner) | A real shared inbox to reply from (for example one Google Workspace or Zoho seat) is about $0 to $90 a year (SECONDARY) |

### 4.4 Other small items

- **Bank fees on payouts:** Paddle pays by wire once a month [16]. Incoming wires often cost $0 to $15 each, so $0 to $180 a year (SECONDARY). Choose a bank with free incoming wires, or use Payoneer.
- **Registered agent:** about $50 to $300 a year (2.1).
- **Woodruff business licence:** about $40 to $150 a year, only inside city limits (2.2).
- **Trademark upkeep:** $0 until years 5 to 6, then $325 a class for the section 8 declaration [30].
- **Federal beneficial ownership (BOI) report:** FinCEN exempted US-formed companies in March 2025, so **$0** (SECONDARY; confirm with the accountant).
- **Print-and-mail platform fee:** $0 on Lob Developer (3.3).

### Sources for section 4

48. SignPath Foundation, conditions (draft), https://signpath.org/terms
49. Azure Artifact Signing pricing (tiers and quotas; prices shown as "$-"), https://azure.microsoft.com/en-us/pricing/details/artifact-signing/
50. Mirror of Microsoft's "change SKU" doc listing $9.99 / $99.99, https://dotnet.territoriali.olinfo.it/en-us/azure/trusted-signing/how-to-change-sku (SECONDARY)
51. Microsoft Learn, Artifact Signing FAQ (updated 2026-10-27), https://learn.microsoft.com/en-us/azure/artifact-signing/faq
52. Microsoft Learn quickstart (individuals US/Canada only), https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart ; Microsoft Q&A threads on the 3-year rule, e.g. https://learn.microsoft.com/en-us/answers/questions/2243504/trusted-signing-for-other-countries (SECONDARY)
53. Chrome for Developers, Register your developer account, https://developer.chrome.com/docs/webstore/register ; 9to5Google (2020), https://9to5google.com/2020/03/12/chrome-web-store-fee/ (SECONDARY for the amount)
54. Microsoft Learn, Register as a Microsoft Edge extension developer, https://learn.microsoft.com/en-us/microsoft-edge/extensions/publish/create-dev-account
55. Apple, Enrollment, https://developer.apple.com/programs/enroll/
56. Cloudflare Registrar, https://www.cloudflare.com/products/registrar/
57. Domain Name Wire, ".org prices to increase on June 1" (12 March 2026), https://domainnamewire.com/2026/03/12/org-prices-to-increase-on-june-1/
58. Resend pricing, https://resend.com/pricing

---

## 5. Cost table and recommendations

### 5.1 One-off costs (replaces Jordan's "company formation $300" and "trademark about $1,000")

| Item | Low | **Use** | High | Status |
|---|---|---|---|---|
| SC LLC Articles of Organization | $110 | **$125** | $125 | $110 cited [25]; +$15 online fee SECONDARY |
| EIN, D-U-N-S, operating agreement (template) | $0 | **$0** | $0 | |
| Trademark, 2 classes: government fees (in use $700; intent to use $1,000) | $700 | **$1,000** | $1,500 (with extensions) | cited [30] |
| Trademark clearance search by an attorney | $0 | **$1,000** | $1,500 | SECONDARY |
| Chrome Web Store registration | $5 | **$5** | $5 | amount SECONDARY |
| Edge, Firefox, code-signing set-up | $0 | **$0** | $0 | |
| **Total one-off (this file's items)** | **$815** | **$2,130** | **$3,130** | Jordan had $1,300 for these items: **+$830** |

Jordan's other one-offs (security audit about $25,000; attorney review about $3,000) are outside this file and unchanged. **New one-off total: about $30,130** (was $29,300).

### 5.2 Yearly costs (replaces Jordan's "company upkeep $300", "insurance $1,500", signing $120, Apple $99, domains $30, mailbox $120)

| Item | Low | **Use** | High | Status |
|---|---|---|---|---|
| Registered agent (commercial, keeps the home address private) | $50 | **$125** | $300 | SECONDARY |
| SC annual report / LLC state fee | $0 | **$0** | $0 | SECONDARY (several guides) |
| Woodruff business licence (only inside city limits) | $0 | **$75** | $150 | base $40 SECONDARY |
| Insurance: tech E&O with media liability, plus cyber | $1,500 | **$2,500** | $3,000 | Insureon: E&O $1,330 + cyber $1,490 bought separately [29]; a bundle is cheaper |
| Windows code signing | $0 (SignPath) | **$120** (Azure Basic, to be safe) | $120 | price SECONDARY |
| Apple Developer Program (from macOS launch) | $0 | **$99** | $99 | cited [55] |
| Domains (.org plus one defensive) | $11 | **$25** | $40 | cited [56][57] |
| Email sending (Resend) | $0 | **$0** | $240 | cited [58] |
| Support inbox | $0 | **$84** | $90 | SECONDARY |
| Incoming payout wires | $0 | **$120** | $180 | SECONDARY |
| Print-and-mail platform fee (Lob Developer) | $0 | **$0** | $0 until about 1,530 letters a month | cited [38][39] |
| **Total yearly (this file's items)** | **about $1,560** | **about $3,150** | **about $4,220** | Jordan had $2,169 for these items: **+about $980** |

**Effect on Jordan's model:**
- Recurring total moves from about **$6,950 to about $7,930 a year**, with the $2,400 tooling example; bookkeeping and attorney time are unchanged.
- At $43.50 a household (founding prices), break-even on running costs rises from **about 160 to about 182 paying households**.
- Per-letter cost stays at **$1.06** (Lob Developer $1.060 = PostGrid $1.059).
- Payment fees: Paddle stays at **5% + 50¢**. In the comparison table, Stripe Managed Payments should be 2.9% + 30¢ + 3.5%, plus probably 0.7% Billing (SECONDARY), plus $15 a dispute.

### 5.3 Recommendations in one place

1. **Payments: Paddle**, but only after the owner gets written approval of the product description. Describe it as "privacy software that sends opt-out requests from your own computer". Never call it "identity theft protection", because both Paddle and Stripe ban that category.
   - Sell no separate physical "letter pack" at launch.
   - Fallbacks, in order: FastSpring (written quote), Stripe Managed Payments, plain Stripe for US buyers only.
   - Avoid Lemon Squeezy: it is being folded into Stripe.
2. **Licence keys:** the MoR webhook goes to our Worker, which signs a key holding only the subscription or transaction id. The key is shown on the success page, and a "Find my key" page uses the order number. No email is stored (1.5, CR-2).
3. **Entity:** SC single-member LLC ($110), a commercial registered agent for privacy, a free EIN, and a Woodruff licence only if the address is inside city limits. Then apply to the MoR, the stores and signing under the LLC.
4. **Insurance:** tech E&O with media liability, plus cyber. Budget $2,500 a year and get quotes once the LLC exists.
5. **Trademark:** FREE MY ID in classes 9 and 42 with ID Manual wording. $700 to $1,000 in government fees, plus a clearance search.
6. **Auto-renewal:**
   - **Move the renewal reminder from 14 to 30 days before a yearly renewal.** 14 days is too late for New York (15 to 45) and Utah (30 to 60).
   - Send a yearly reminder for monthly plans.
   - Make sure the MoR sends these emails, because we hold no emails.
   - Put "Cancel now" on the same screen as any pause or save offer, and turn off Paddle's default retention flow.
   - Two-click cancel is fine.
7. **Mail (CR-1):** Lob Developer behind a transit-only Worker relay that stores and logs nothing. Recipients come only from the signed registry. Opt-in, Lob named publicly, retention set to the minimum (90 days by default), and print-at-home as the free default. Public copy changes from "nothing is sent to us" to "nothing is stored by us".
8. **Code signing:** SignPath first ($0, shows "SignPath Foundation"); Azure Basic ($120 a year) second, with the owner's yes before their legal name goes on the certificate.

**Open items for the owner (we contacted no one):**
- the MoR's written approval of the product description and the mailing feature;
- Paddle's renewal-reminder timing;
- SignPath's view on a key-gated paid tier;
- Lob's shortest retention;
- Woodruff city limits and fee;
- attorney checks on the auto-renewal and consent wording.
