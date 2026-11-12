# Market and customers: research for the v1 business model

Status: DRAFT, internal research for Jordan Ellis (feeds `docs/business/BUSINESS_MODEL_V1.md`). Not for publication, and nothing here goes on the site. Researched 2026-11-11; every source was accessed on that date unless marked otherwise.

Labels used throughout:
- **[cited]**: read on the source page itself.
- **SECONDARY**: taken from a search summary, a vendor blog, a press repeat or a source we could not open. Treat it as unverified until someone opens the original.
- **[estimate]**: our own arithmetic or judgement. The working is shown.
- **Vendor survey**: a poll run by a company that sells privacy products or earns affiliate fees from them. Real data, but with a commercial interest. Use it for direction, not as a precise figure.

Sections: 1 Market size · 2 Customer · 3 Subscription benchmarks · 4 Segment voice · 5 Regulation tailwinds · 6 Recommendations for the model · Sources

---

## 1. Market size

### 1.1 What analysts say (and why to distrust the precision)

There is no audited figure for the personal data removal market. Two research firms publish one, and they disagree by almost three times on the size and more than twice on the growth rate. Both are the kind of syndicated "market report" sold for a few thousand dollars, with methods not shown on the free page.

| Publisher (page date) | Scope | 2025 size | Forecast | Growth they state | Consumer share | US / North America |
|---|---|---|---|---|---|---|
| Marketintelo, "Personal Data Removal Services Market" (last updated 11 Jun 2026; listed as "Upcoming") [cited] | Global | **$1.2 billion** | $4.9 billion in 2034 | 14.8% a year (2026 to 2034) | Individual consumers 44.1% ($529 million); enterprise 42.6%; government 9.2% | North America 42.5% = **$510 million** |
| Fact.MR, "Personal Data Removal Services Market" (last updated 22 Jun 2026) [cited] | Global | **$0.45 billion** | $0.6 billion in 2026, $11.5 billion in 2036 | 34.4% a year (2026 to 2036) | "Individual Consumers and Families" 46.0% in 2026; "Consumer Subscription Plans" 44.0% | US named fastest-growing country at 38.4% a year; no US dollar figure |

Checks on their arithmetic [estimate]:
- Marketintelo: $1.2B growing to $4.9B over 9 years is (4.9 ÷ 1.2)^(1/9) − 1 ≈ **16.9% a year**, not the 14.8% printed. The page does not explain the gap.
- Fact.MR: $0.6B to $11.5B over 10 years is (11.5 ÷ 0.6)^(1/10) − 1 ≈ 34.4%, which matches. A 19-fold rise in a decade is an aggressive forecast; treat it as the top of the range.

Both name the same players: DeleteMe, Incogni (Surfshark), Optery, Kanary, OneRep; Marketintelo adds ReputationDefender, PrivacyDuck, Removaly, Privacy Bee and BrandYourself [cited].

**The wider "identity protection" market, for scale.** Data removal is increasingly sold inside identity-theft bundles (Aura, Norton/Gen). IBISWorld puts US identity theft protection services at about **$5.7 billion in 2025**, growing about 2.5% a year, and says no company holds more than 5% (SECONDARY, search summary). P&S Intelligence says $5.2 billion in 2024, 7.3% a year to 2032 (SECONDARY). Javelin's April 2026 report is titled "U.S. Market Poised to Hit $18 Billion by 2027" (SECONDARY, title only; its definition is wider). Gen Digital, the largest consumer-security company, reported **79 million paid customers** worldwide at the end of fiscal 2026 (all products, not removal alone), and its identity-heavy "Trust-Based Solutions" segment is "nearing $1.7 billion" with revenue up 23% pro forma (SECONDARY, earnings-call summaries, May 2026).

**Our reading [estimate]:** US consumer spending on stand-alone data removal is most likely in the range of **$150 to $250 million a year in 2025**, growing **15 to 30% a year**. Working: Marketintelo's North America $510M × 44.1% consumer share ≈ $225M (and the US is most of North America); Fact.MR's global $0.45B × 46% consumer ≈ $207M worldwide, of which the US is the largest part. The two firms disagree on everything except that the consumer slice is roughly $200M.

### 1.2 How many people already pay

**No company publishes a subscriber count.** DeleteMe says only "trusted by thousands" and "over 100 million pieces of personal information" removed in 10+ years (SECONDARY). Incogni's figure is removal requests, not people: more than 245 million requests since January 2022, covered by a Deloitte **limited assurance** report dated 6 Aug 2025 (status as of 18 Jul 2025) [cited via Incogni's blog and a press release; "limited assurance" is not an audit]. Incogni also quotes rivals' self-reported totals: OneRep 19 million removals, Optery 30 million, DeleteMe 50 million (SECONDARY, a competitor's blog).

Surveys of the public give a rough upper bound:

| Survey | Sample and date | Using a data removal service | Notes |
|---|---|---|---|
| Security.org (vendor survey) | 1,002 US adults, web poll, 2024; page updated 23 Mar 2026 [cited] | **6%** ("about 15 million"; the page also says 14 million) | **About half of users relied on free services.** Paying users reported $15 to $20 a month or $120 to $150 a year |
| All About Cookies (vendor survey) | 1,000 US adults, online, June 2026; published 8 Jul 2026 [cited] | **9%** | 32% tried removing their data themselves |

**Paying people, industry-wide [estimate]:** about **1.5 to 4 million** US people pay for removal, stand-alone or in a bundle. Two independent routes:
- From spending: $150M to $250M ÷ about $100 a year per paid person (the price cluster in BUSINESS_MODEL_V1 section 2) ≈ **1.5 to 2.5 million** paid stand-alone accounts.
- From surveys: 6% of 267 million adults ≈ 16 million users; about half on free tools leaves ≈ 8 million. Self-reports overcount (people count credit monitoring, bank alerts or a bundle as "a removal service"), so cut by half again ≈ **4 million**, including bundles.

The point for the model: **paying customers are still a single-digit share of adults (roughly 1 to 3%)**, so the market is far from saturated. That supports growth, but it also means most of our audience has never paid for privacy and has to be persuaded from zero.

### 1.3 TAM, SAM and SOM for Free My ID

All rows are [estimate] unless the input is marked [cited]. People, then households where it matters. We count people, because Free covers one person and Family covers a household.

**Inputs:**
- US population 340.1 million, adults about 267 million, 1 July 2024 (Census Vintage 2024, released 19 Dec 2024) (SECONDARY: from a summary of the Census release; the official table is NST-EST2024 / SCPRC-EST2024-18+POP).
- Adults 65 and over: **61.2 million** in 2024, up 3.1% in a year, 18.0% of the population (Census, released 26 Jun 2025) [cited via the Census release summary].
- US households: **134.8 million** in 2025 (Census CPS ASEC via FRED series TTLHH) [cited].
- Adults 65+ who ever use Facebook: **59%**; 50 to 64: **71%**. YouTube: 65% and 85% (Pew, survey 30 Jan to 18 Jun 2026) [cited].
- Adults 65+ with a smartphone: **79%**; 14% have a cellphone that is not a smartphone (Pew mobile fact sheet, same 2026 survey) [cited].
- Windows: 56% of US desktop-and-tablet web traffic, May 2026; among Windows desktops, Windows 11 is 79% and Windows 10 is 19% (StatCounter) (SECONDARY; StatCounter measures web traffic, not machines).
- Computer ownership among people 65+: **no current Pew figure found**. Pew's last broken-out number we could find is from 2012 (48% desktop, 32% laptop). We assume **60 to 70%** of people 65+ have a desktop or laptop at home [estimate, flagged for replacement].

**TAM: anyone in the US who could pay for removal from people-search sites.**
- People: about **267 million adults**.
- Money: the analysts' **$150 to $250 million** a year of current consumer spend (1.1). If every household paid our Family standard price, the theoretical ceiling would be 134.8M × $89 ≈ $12 billion; nobody should quote that number.

**SAM: the people Free My ID v1 can actually serve and reach**: Windows PC at home, English-speaking, and in our two core segments (POSITIONING): older, Facebook-first, privacy-minded people, plus the adult children who set up a parent.

| Step | 65+ | 50 to 64 | Source |
|---|---|---|---|
| People | 61.2M | ≈ 62M (SECONDARY / estimate; Census age detail not opened) | Census |
| × use Facebook | 59% → 36.1M | 71% → 44.0M | Pew 2026 [cited] |
| × have a PC at home | 65% → 23.5M | 75% → 33.0M | [estimate] |
| × the PC runs Windows | 65% → 15.3M | 65% → 21.5M | [estimate, from StatCounter's 56% traffic share, adjusted up because older buyers skew to Windows] |
| × already worried enough to act (tried a removal or a service, or "very concerned") | 30 to 40% → **4.6 to 6.1M** | 30 to 40% → **6.4 to 8.6M** | [estimate, anchored on All About Cookies: 32% tried DIY removal, 9% used a service, 59% very or extremely concerned] |

**SAM ≈ 11 to 15 million people aged 50+**, of whom **about 5 to 6 million are 65+**. In money, at a blended $63 a paying household a year (Jordan's base mix at founding prices: $83,100 ARR ÷ 1,315 households, section 8) and an industry-like 1 to 3% paying share, the SAM is worth about 11M to 15M × 1 to 3% × $63 ≈ **$7 million to $28 million a year** [estimate].

The adult-child buyer (30 to 64, setting up a parent) sits inside this through Family; we do not count them twice.

**SOM: what we can realistically win in 24 months.** Jordan's own scenarios (BUSINESS_MODEL_V1 section 8) are the right SOM, and they are modest against the SAM:

| Scenario (month 24) | Free installs | Share of SAM (about 13M) | Paying households | ARR | Share of US consumer removal spend ($200M midpoint) |
|---|---|---|---|---|---|
| Conservative | 6,900 | 0.05% | 141 | $8,800 | 0.004% |
| Base | 30,500 | 0.23% | 1,315 | $83,100 | 0.04% |
| Strong | 100,100 | 0.77% | 6,672 | $422,900 | 0.21% |

**Conclusion for section 1:** the market is big enough that **market size is not our constraint; reach and conversion are**. Even the strong scenario needs well under 1% of the SAM to install. The risk sits in the funnel, not the ceiling.

---

## 2. Customer

### 2.1 Who cares: older people care most, but act least

This is the single most useful finding for Free My ID. **Older adults are the most worried about their data and the least likely to do anything about it themselves.** That gap is the product: Free My ID does the acting for them.

| Finding | Source |
|---|---|
| 74% of adults 65+ say limiting who can access their data is "very important", against 61% of all adults and 47% of 18 to 29s. Only 13% of 65+ agree "people only worry about data online if they have something to hide" (27% of 18 to 29s) | YouGov, Data Privacy Day 2026, nationally representative rolling data Dec 2024 to Dec 2025 [cited] |
| Over 40% of 18 to 34s have used a data access right, against **15% of 55 to 64s and 6% of those 75+** | Cisco 2023 Consumer Privacy Survey, 2,600 adults in 12 countries, summarised by IAPP, 20 Oct 2023 [cited]. Global, not US only |
| Privacy concern was highest among adults 55+ and lowest among 18 to 24; awareness of data brokers was also higher among 55+ | Security.org vendor survey, 1,002 US adults, 2024 [cited]; the page gives directions, not figures by age |
| **93%** of older adults surveyed are uncertain how to protect their personal information online; 70% lack confidence about what is safe to share with AI tools; nearly half want training | Senior Planet from AARP, press release 1 Oct 2026 [cited]; sample and dates not given |
| Data privacy is the biggest barrier to adopting new technology, named by one-third of adults 50+ | AARP 2025 Tech Trends, 3,605 adults, Sept 2024 [cited] |
| 67% of Americans say they understand little or nothing about what companies do with their data (59% in 2019); about 8 in 10 are concerned about company data use; 71% are concerned about government data use (64% in 2019); 77% have little or no trust in social media leaders to own up to data misuse | Pew, "How Americans View Data Privacy", 5,101 adults, May 2023 (SECONDARY: Pew blocked our fetch; figures from search summaries, and two summaries give 73% vs 81% for the company figure) |
| 94% are at least somewhat concerned about their online data, 59% very or extremely; 68% feel little or no control; 73% back a federal law making brokers delete data on request | All About Cookies vendor survey, 1,000 adults, June 2026 [cited] |
| People-search sites are what Americans worry about most when someone searches their name, ahead of Facebook and court records; 53% of those who tried to remove their information failed or only partly succeeded | Cloaked vendor survey, 1,057 adults, 2026 [cited via a PR repost]; dates not stated |

### 2.2 Who actually buys

**No public source breaks down data-removal buyers by age or income.** Security.org, All About Cookies and Cloaked publish no buyer demographics, and Pew, Gallup, IAPP and AARP do not ask about paid removal at all (checked 2026-11-11). What we can say, with the evidence for each:

- **Paying buyers are a small minority**: 6 to 9% say they use a service, and about half of those use a free one (2.1, 1.2).
- **They pay about $10 to $20 a month or $120 to $150 a year** when they pay (Security.org users) [cited]. That matches the list prices of DeleteMe, Incogni and OneRep (BUSINESS_MODEL_V1 section 2).
- **Non-users' reasons for not buying**: too expensive **31%**; don't trust that they work **27%**; no reason to **20%**; prefer to do it by hand **16%**; haven't found one that fits **15%**; not sure **30%** (Security.org, multiple answers) [cited]. **Price and doubt are about equal barriers.** That is the strongest argument for a genuinely useful Free tier with visible proof.
- **12% of non-users** say they are extremely or very likely to start within a year (Security.org) [cited]. That is a soft intention, not a forecast.
- **[estimate]** On price, the buyer skews middle-income and up: $100 to $130 a year for a single person is discretionary spending. AARP finds about 2 in 5 adults 50+ wanted to buy a tech product last year but didn't because of financial pressure or inflation (2025 Tech Trends) [cited]. **Our $39 to $49 price opens the market below the current buyer**, to retirees on fixed incomes who would never pay $129.
- **[estimate]** There is a second, high-need buyer: people who have a specific reason to hide an address (domestic-abuse survivors, judges, police, election workers, public officials). States have written special laws for them (section 5). They pay more and need more. Free My ID should not market itself as a safety tool for them without a partner organisation (BUSINESS_MODEL_V1's free safety keys are the honest route).
- **[estimate]** The **adult-child buyer** (roughly 35 to 64) setting up a parent is the most likely payer for Family. No survey measures this directly. AARP's finding that 71% of adults 50+ want tech support designed for older users [cited] supports the helper features.

### 2.3 Willingness to pay

Recent, independent price-sensitivity data for privacy is thin. What exists:

| Data point | Source | Use |
|---|---|---|
| About 80% want online services to collect less data, but support drops by **53 points** once a monthly fee is attached; only about **27%** would pay a monthly subscription for more privacy | Center for Data Innovation poll, 3,240 US adults, Dec 2018 (SECONDARY; an industry-funded think tank that opposes strict privacy rules, so it frames privacy as a cost) | Direction only: "care a lot" does not mean "will pay" |
| Most respondents would give up any one type of privacy for under $10 a month; contact information valued at about $3.50 a month in the US | Technology Policy Institute study (SECONDARY; date not confirmed) | Supports a low price point |
| Paying users spend $15 to $20 a month or $120 to $150 a year; 31% of non-users say services are too expensive | Security.org 2024 [cited] | The current market price and its biggest objection |
| Competitors' one-person yearly prices cluster at $96 to $129; Optery Core $39; EasyOptOuts $19.99 | BUSINESS_MODEL_V1 section 2 (Jordan, fetched 2026-11-11) | Our anchor |

**[estimate] Conclusion:** our audience's price ceiling is low, but the evidence says the bigger barrier is doubt ("do they work?"), which Free answers. **$39 to $49 a year sits right where the CDI and TPI results say ordinary people stop saying no**, and well under the price the current buyer already pays. I would not raise the standard Plus price above $49 without real conversion data.

### 2.4 What triggers a purchase

No survey ranks triggers for data removal. The evidence, by strength:

1. **Scam calls, texts and fraud attempts aimed at the person.** Adults 60+ filed **147,127** complaints and lost about **$4.8 to $4.9 billion** to internet crime in 2024, the most of any age group and up 43% in a year (FBI IC3 2024, SECONDARY via AARP and press summaries). FTC: older adults reported about **$2.4 billion** in fraud losses in 2024, four times 2020's $600 million; median losses for people 80+ exceeded $1,600; tech-support scams cost older adults $159 million (FTC report to Congress, released 1 Dec 2025) [cited]. In the All About Cookies survey, 62% had been targeted by a scam or phishing attempt and 34% had unwanted calls from debt collectors or lawyers [cited]. Security.org users name "reducing marketing and robocalls" among their reasons [cited]. **This is the everyday trigger for our audience.** Honest framing only: removal reduces how easily strangers find a phone number and address; it does not stop scams.
2. **A breach notice or breach news.** Security.org's early adopters name protection from identity theft and breaches as the top reason [cited]. The 2024 National Public Data breach, a background-check data broker, exposed records on billions of people and made "data broker" household news (SECONDARY; scale figures vary by report). **No source shows sign-ups spiking after it** (we searched; none found). The FTC still frames breaches as identity-theft risk, which is not our product; we must not sell removal as identity-theft protection (agent brief hard limit).
3. **Finding yourself on a people-search site, or someone showing up who shouldn't know your address.** People-search sites are the top worry when someone looks a person up (Cloaked) [cited]. In June 2025 the man charged with killing a Minnesota legislator and her husband had a notebook listing 11 people-search sites and reportedly found addresses through them (FBI affidavit, as reported by The Record, Star Tribune and others; SECONDARY). This drove a wave of coverage and state bills. **For internal context only: never use this case in marketing.** It is a tragedy, it involves named politicians (partisan risk), and it is fear selling (POSITIONING rules 3 and the patriotic-not-partisan rule).
4. **Life events [estimate, no survey]:** a move, a death in the family (and the flood of mail and calls after it), a divorce, retirement, a new grandchild, and the adult child noticing a parent being targeted. These suit the Family and gift-key offers.
5. **Platform news about Facebook and AI [estimate]:** the "I do not consent" posts spread in waves after platform policy news (section 4). Each wave is a moment when our core audience is thinking about consent.

### 2.5 Older adults' tech habits and trust

| Habit | Figure | Source |
|---|---|---|
| Use Facebook | 65+: 59%; 50 to 64: 71% | Pew, 2026 survey [cited] |
| Use YouTube | 65+: 65%; 50 to 64: 85% | Pew, 2026 [cited] |
| Use Truth Social / X / Reddit | 65+: 4% / 7% / 6% | Pew, 2026 [cited]. Facebook and YouTube are the only big channels for this age group |
| Use Nextdoor | 65+: 18% | Pew, 2026 [cited]. A small but local, trust-based channel |
| Own a smartphone | 65+: 79% (14% have a phone that is not a smartphone) | Pew, 2026 [cited] |
| Own a laptop / desktop (50+) | 72% / 50% | AARP 2025 Tech Trends [cited]; 2026 report says 70% laptops (SECONDARY) |
| Average tech spending a year (50+) | about $753 to $756 | AARP 2025 [cited] and 2026 (SECONDARY) |
| Feel technology is not designed for their age | 59 to 60% | AARP 2025 [cited] / 2026 (SECONDARY) |
| Trust AI answers | about a third trust, a third distrust, a third neutral | AARP 2026 (SECONDARY) |
| Paid for an AI tool | 10% of users | AARP 2025 [cited] |
| Hold 4+ monthly subscriptions | just over a third of Boomers and older online adults (fewer than younger groups) | Forrester 2024 (SECONDARY) |
| Forgot to cancel a free trial | 48% of all adults; Millennials 65%, Gen Z 59%, older groups less | CNET/YouGov 2024 (SECONDARY) |
| Windows version on US desktops | Windows 11 about 79%, Windows 10 about 19% | StatCounter, June 2026 (SECONDARY) |

**What this means for trust in software and payments [estimate, built on the above]:**
- Older buyers are **careful, not careless**, with subscriptions: they hold fewer and forget fewer. When they cancel, it is deliberate. That is good for honest renewal reminders and bad for anything that looks like a trap.
- They will pay for things they understand (streaming, home security apps are their common paid apps, AARP 2025 [cited]), and they are wary of AI (only a third trust its answers).
- The 79% / 19% Windows 11 / 10 split means our installer must keep working on Windows 10 for a long tail, even though Microsoft ended support for Windows 10 on 14 Oct 2025 (paid extended security updates continue).

---

## 3. Subscription benchmarks

**There is no published conversion, churn or refund figure for data-removal services specifically** (searched 2026-11-11). The figures below are the nearest honest proxies. Each has a bias, noted in the last column.

### 3.1 Free-to-paid conversion

| Benchmark | Figure | Source | Bias for us |
|---|---|---|---|
| Freemium mobile apps, download to paid by day 35 (median) | **2.1%**; hard paywall 10.7% | RevenueCat, State of Subscription Apps 2026 (115,000+ apps, $16B revenue; published 19 Mar 2026) [cited] | Mobile, impulse installs; our installs are more deliberate (a desktop download), so ours could be higher |
| All subscription apps, download to paid by day 35 (median) | **2.0%** worldwide; North America 2.6% to 2.8% (the page gives both) | RevenueCat 2026 [cited] | Same |
| Self-serve freemium products, new accounts paying within 6 months | **3 to 5% "good", 6 to 8% "great"** | Lenny Rachitsky and Kyle Poyar survey of 1,000+ products, 2023 (SECONDARY: paywalled; summary only) | Mostly work tools (Canva, Trello, Typeform), paid for by people at work. Optimistic for older consumers |
| Freemium rule of thumb | 2 to 5% | Appcues blog, April 2026 (already in Jordan's draft) | A vendor blog |
| Among people who use a removal service, share on a free one | about **half** | Security.org 2024 [cited] | Not a conversion rate, but it shows free use is normal in this category |

**Jordan's assumption (4% base, 2% conservative, 6% strong) plus 0.10% a month of older installs upgrading.** Combined, a month-1 install in the base case reaches about 4% + 23 × 0.10% ≈ **6.3% paying by month 24** (before churn) [estimate]. That is at the "great" end of work-tool benchmarks and about **three times** the consumer-app median. I recommend lowering it (section 6).

### 3.2 Churn: monthly plans

| Benchmark | Figure | Source | Note |
|---|---|---|---|
| Recurly network, all industries | **3.60%** total = 2.34% voluntary + 1.25% involuntary | Recurly churn benchmarks, July 2026 data [cited] | **The page does not say monthly or yearly**, and labels its industry table "median annual". The values (3 to 4%) only make sense as monthly figures for consumer subscriptions; read them as monthly. The page also contradicts itself (SaaS 3.04% in the text, 3.22% in the chart) |
| Recurly, $10 to $25 a month price tier | **4.29%** | Recurly [cited] | Closest Recurly proxy for B2C; no B2C split given. "B2B generally runs lower than B2C" |
| Recurly, digital media and entertainment | 4.14% (1.59% involuntary) | Recurly [cited] | Consumer, mostly monthly |
| ChartMogul, products under $25 a month (median monthly customer churn) | **6.1%** | ChartMogul, data Nov 2021 to Jan 2022, published Feb 2022 [cited] | Old; SaaS, not B2C only |
| ChartMogul, products under $10 a month | **6.8%** median monthly | ChartMogul 2023 retention report (SECONDARY) | Our $4.99 to $5.99 monthly plan sits here |
| B2C SaaS rule of thumb | 3 to 5% "good", under 2% "great" | Lenny's Newsletter, 8 Feb 2022 [cited] | A target, not a median |

**Jordan's monthly churn (6% base, 8% conservative, 5% strong)** matches the ChartMogul under-$10 median and sits above Recurly's network figure. **Keep it.** The 3.6% figure the brief mentions is Recurly's all-industry figure, dominated by B2B and higher prices, and it is too optimistic for a $5 consumer plan.

### 3.3 Churn: yearly plans (renewal at the year mark)

| Benchmark | Figure | Source | Note |
|---|---|---|---|
| Mobile apps, yearly subscribers still paying after year 1 | **27 to 28%** (freemium 28%, hard paywall 27%); about **72%** of annual subscribers cancelled in year 1 in 2026, up from about 56% in 2025; 95% of annual subscribers who cancel never come back | RevenueCat 2026 [cited, blog summary of the report] | The floor. Mobile, impulse, often after a short trial |
| Gen Digital (Norton, LifeLock, Avast), company-wide customer retention | about **78%** | Zacks summary of Gen's results (SECONDARY; Gen's PDF blocked us) | The ceiling: a 30-year brand, auto-renew by default, mostly annual. Its rebuilt Norton 360 cohort (about 3 million customers) is "touching 90%" (SECONDARY, earnings call May 2026) |
| Failed-payment recovery | monthly 53%, yearly about 23% | Recurly, 14 Jan 2026 (already in Jordan's draft) | Card expiry over a year makes renewal day risky; dunning matters more for yearly plans |

**Jordan's yearly renewal (Plus 55 / 65 / 75%; Family 65 / 75 / 82%)** puts our base case close to Gen Digital's mature-brand figure in year 1. A new product with no brand will not start there. I recommend Plus 45 / 60 / 75% and Family 55 / 70 / 80% (section 6). The case for staying above the RevenueCat floor: desktop buyers are deliberate, older buyers forget subscriptions less (2.5), and re-listing gives a visible reason to renew.

### 3.4 Annual-plan share

| Benchmark | Figure | Source |
|---|---|---|
| All subscription apps, share of subscriptions | 42% monthly, 34% yearly (the rest weekly and other) | RevenueCat 2026 [cited] |
| Median prices | monthly $10, yearly $34.80 (the page also gives a monthly median of $7 to $8) | RevenueCat 2026 [cited] |
| Data-removal competitors | DeleteMe and Kanary sell yearly only; Incogni, Optery and OneRep default to yearly and show monthly as the dearer option | BUSINESS_MODEL_V1 section 2 [cited there] |
| Annual plans' revenue per subscriber | 50 to 60% more than monthly | Recurly, 14 Jan 2026 (Jordan's draft) |

**Jordan's mix (50% Plus yearly, 15% Plus monthly, 35% Family yearly = 85% yearly)** is above the app-store mix but in line with how this category sells. Keep 80 to 85%; use 75% as the conservative case.

### 3.5 Refunds and chargebacks

| Benchmark | Figure | Source |
|---|---|---|
| Subscription apps, share of payers asking for a refund | **2 to 5%**; yearly plans **4.2%** (highest), monthly 3.0 to 3.5%; the US above 3% | Adapty, updated 10 Feb 2026 (11,000+ apps; also cites RevenueCat) [cited] |
| Paddle's acceptable chargeback rate | below **0.65%** of transactions (its support page says below 1%) | Paddle risk guidance (SECONDARY, search summary) |
| All-industry chargeback average | 0.26% of transactions, Q3 2025 | Sift, via Chargeback.io (SECONDARY) |
| Competitors' refund promises | 30-day money-back is the norm (Incogni, Optery, Privacy Bee); Aura 60 days on yearly plans; EasyOptOuts 150 days | BUSINESS_MODEL_V1 section 2 [cited there] |

**Jordan's 3% of sales refunded** is at the low end. Yearly plans refund more (4.2%), and our buyer is often the adult child paying for a parent who may not want it. **Use 4% as the base, 3 to 6% as the range.** Keep chargebacks under 0.65% with a recognisable statement name and the 14-day renewal reminder (both already in the draft).

---

## 4. Segment voice: what our two core segments say, and which words work

Public sources only. Reddit is blocked to us and was skipped. Facebook groups are not searchable from here, so this section relies on fact-checks, news coverage and national polls that describe these groups, not on their own posts. **Every "lands / backfires" judgement below is a hypothesis to test, not a measured result** (the site is script-free, so testing has to come from download counts per page and replies to organic posts).

### 4.1 The "I do not consent" crowd

What the public record shows:
- The copy-and-paste "I do not give Facebook permission…" post dates from **November 2012** (Snopes, as reported by CBS News; SECONDARY) and came back every year from 2012 to 2018 (Above the Law, 2019; SECONDARY). A 2023 version told Meta it had no permission to use the poster's data (Snopes, 22 May 2023; SECONDARY).
- The **September 2024 "Goodbye Meta AI"** wave started from a Facebook post on 1 Sep 2024 (Lead Stories) and was shared by **more than 500,000** people (Time) or **over 600,000** (TechSpot), including celebrities (SECONDARY, search summaries of all three). Snopes, Lead Stories, Time, Logically Facts and PetaPixel all rated it false. Lead Stories noted the one real route: people in Europe can object through Meta's own settings form.
- **The trigger for each wave is platform news**: a policy change, AI training on photos, a privacy scare. The waves are predictable and recur (2012 to 2024).

What they believe and want, as shown by the text they share [estimate, from the post wording quoted in the fact-checks]:
- That **their pictures and information are theirs**, and that a company should need their permission.
- That a **plain, formal declaration** ought to count. The post borrows legal-sounding phrases ("attorney advised", statute-like wording). Above the Law called it "pseudo-legalese" (2016 and 2019).
- That **sharing protects others**: it spreads because it feels like warning friends.

**What this means for copy:**
- The instinct and the ritual fit Free My ID's "My declaration" idea (POSITIONING), but the fact-checks are blunt that the post does nothing. We must say plainly where the legal force comes from: the site's own removal process, or a request under a state privacy law where one applies. **Never** imitate the post's legal-sounding wording, and never add phrases like "under common law", "UCC 1-308", "I hereby reserve all rights" or "notice to agent is notice to principal". Those phrases belong to pseudo-legal "sovereign" movements, which courts reject, and borrowing them would make us look like a scam and could mislead people about their rights. ("Sovereignty-minded" in this brief should mean people who want control of their own information, not that movement.)
- **Timing:** the next Meta policy or AI-training news will bring the next wave. A calm "Does posting 'I do not consent' work? Here's what does" page, ready in advance, is the honest way to meet it (already in POSITIONING as the myth-vs-fact card).

### 4.2 The patriotic, tech-wary segment

| Finding | Source |
|---|---|
| Confidence in large technology companies fell to **20%**, a record low (32% when first asked in 2020); "very little or no confidence" rose from 32% in 2025 to **41%**, the only institution with a jump that size. **Small business: 67%** | Gallup, 1,001 adults by phone, 1 to 15 Jun 2026, published 13 Jul 2026 [cited] |
| Republicans typically express **more** confidence in big tech than Democrats do (Gallup 2026); in 2021, 37% of Republicans had little or no confidence in big tech against 22% with a great deal or quite a lot | Gallup 2026 [cited]; Gallup 2021 (SECONDARY) |
| The House passed the Fourth Amendment Is Not For Sale Act (stop government buying Americans' data from brokers without a warrant) **219 to 199** on 17 Apr 2024, with **123 Republicans and 96 Democrats** voting yes; it earlier cleared the Judiciary Committee 30 to 0 | Tech Policy Press tracker and Common Dreams (SECONDARY); no Senate action found |
| PADFA's House bill passed **unanimously** in March 2024 | Hunton and National Law Review summaries (SECONDARY) |
| 49% saw TikTok as a national security threat in 2025 (59% in 2023); among people backing a ban, **83%** named users' data security and 75% Chinese ownership as major reasons | Pew, 5,123 adults, 24 Feb to 2 Mar 2025 (SECONDARY: Pew blocked our fetch) |
| FBI Director Christopher Wray: "If you are an American adult, it is more likely than not that China has stolen your personal data" | Quoted in The Dispatch (SECONDARY). **Do not use in marketing**: it is about hacking, not data brokers, and using it would overclaim what removal does |

**Reading [estimate]:** distrust of big tech is now **broad, not partisan**: Gallup has it at a record low with both parties, and the government-buying-data and China-data bills drew votes from both sides. That backs the POSITIONING rule (patriotic, not partisan). The patriotic message that is both true and cross-party is: **your details are for sale to anyone, including foreign buyers and government agencies; take yourself off the market; this runs on your own computer and answers to you.** The high trust in small business (67%) suggests that "a small, independent team" is a trust signal, provided we say it only while it is literally true.

### 4.3 Words that land and words that cause distrust

| Word or idea | Evidence | Recommendation |
|---|---|---|
| **"AI"** | **59% of adults 65+** are more concerned than excited about AI in daily life (52% of all adults; 37% in 2021) (Pew, 3,488 adults, 22 to 28 Jun 2026) [cited]. A third of adults 50+ distrust AI answers (AARP 2026, SECONDARY). The 2024 Meta wave was about AI training on photos | **Don't use "AI" as a selling point anywhere.** If any part of the product ever uses AI, say exactly what it does and that it runs on their computer. "No AI reads your information" only if engineering confirms it is literally true |
| **"Subscription", "auto-renew"** | 41% of US online adults say subscriptions are too hard to cancel; half cancelled one in the last 12 months (Forrester, blog 1 Aug 2025) [cited]. 55% plan to cut back significantly in 2026 (NerdWallet, via news, Apr 2026; SECONDARY, method not stated). Among non-buyers of removal, 31% say it's too expensive (Security.org) [cited] | **Lead with Free.** Say "yearly plan" with the price, the 14-day reminder and two-click cancel on the same line. Offer the two-year key that never renews (already in Jordan's draft) as the answer for "I don't do auto-renew" |
| **"Cloud"** | No direct survey found. Gallup's record-low trust in big tech is the nearest evidence | Keep "No cloud. No account." (POSITIONING), and always pair it with the accuracy note that removal requests carry your details to the sites you ask. Hypothesis: strong for this segment |
| **"Free" + "download"** | Tech-support scams usually start with a pop-up or call and push the person to install or let someone in; people 60+ were about **five times** as likely to report losing money to them (FTC data spotlight, 2019; SECONDARY). Older adults lost $159 million to tech-support scams in 2024 (FTC, Dec 2025) [cited] | An unsigned download from a site they don't know looks like a scam pattern. Put trust facts **before** the download button: who we are, what we never ask for (SSN, bank, card in the app, remote access), that no one will ever call them, how to uninstall. Never use pop-up style or "security alert" visuals |
| **Fear words** ("hackers have your data", red alerts, countdowns) | Same scam pattern (FTC); POSITIONING rule 3 | Never |
| **"I do not consent", "my information", "my pictures", "people-search sites"** | The wording the segment already uses (4.1) | Use, per POSITIONING rule 5 |
| **"Take yourself off the market", "for sale"** | Literally true of the broker model; matches the 2024 bills' framing (data sold to anyone, including governments and foreign buyers) | Use |
| **"Proof", "receipts", "dated record"** | The biggest reason non-buyers give after price is doubt that services work (27%, Security.org) [cited]; Consumer Reports' 2024 test found only 35% of listings removed after four months across seven paid services (32 volunteers, not nationally representative) (SECONDARY via CR press release) | Use. Proof answers the doubt, and our numbers must stay literal ("asked 42, 30 confirmed, 12 waiting") |
| **"Guaranteed", "erase you from the internet", "identity theft protection", "Made in USA"** | Hard limits in the brief and POSITIONING | Never |

---

## 5. Regulation tailwinds: why this market grows

Each item below is a reason demand rises or a reason removal requests get a real answer. None is a promise that a site must comply in a given state (POSITIONING legal-accuracy rule).

| Development | What it does | Status (as found 2026-11-11) | Source |
|---|---|---|---|
| **State comprehensive privacy laws** | Give residents rights to delete and opt out of sale; many cover brokers | **23 states enacted** under IAPP's method as of April to August 2026 (19 in effect, 4 starting 2027 to 2028); one June 2026 blog says 24 | OfflistMe and Captain Compliance citing the IAPP tracker; IAPP Jan 2026 article said 19 (SECONDARY: the IAPP tracker is members-only) |
| **California Delete Act and DROP** | One free state request reaches every registered broker. Consumers since **January 2026**; brokers must process from **1 Aug 2026, at least every 45 days** (every 30 days from 1 Jan 2027 under AB 883); **$200 a day** per unprocessed request | Live | California Privacy Protection Agency, privacy.ca.gov/data-brokers [cited] |
| DROP uptake | about **285,000** registrations by 1 May 2026; about **450,000** deletion requests by the August 2026 board meeting; about 30% of brokers processing in the first week; 500 to 600+ registered brokers | Early | Clym and DataGrail blogs citing CPPA/IAPP (SECONDARY) |
| **State broker registries** | California, Vermont, Texas and Oregon before 2026; **Connecticut** (2026 law; registration from Oct 2026 or Jan 2027, sources differ) and **New Jersey** (signed 30 Jun 2026; registry planned spring 2027) | Growing | Davis+Gilbert, Faegre Drinker, DataGrail (SECONDARY) |
| **PADFA** (Protecting Americans' Data from Foreign Adversaries Act) | Bars brokers from selling Americans' sensitive data to foreign adversaries or entities they control; FTC enforces, civil penalties up to **$53,088 per violation** | Pub. L. 118-50, signed 24 Apr 2024 (verified 2026-11-07, POSITIONING). **No FTC case yet found**; FTC sent warning letters to **13 brokers on 9 Feb 2026** | FTC warning-letter template [cited via search]; Wiley/MoFo summaries (SECONDARY) |
| **DOJ bulk-data rule** (28 CFR Part 202) | Restricts bulk transfers of Americans' sensitive data to countries of concern | Effective 8 Apr 2025 (verified 2026-11-07, POSITIONING) | — |
| **DELETE Act (federal), S. 1287 / H.R. 2612** | An FTC broker registry and one federal deletion portal, plus audits every 3 years; would not override stronger state laws | Introduced 3 and 8 Apr 2025 (Cassidy and Ossoff in the Senate; Trahan in the House); **in committee, no action found** | Cassidy press release, bill trackers (SECONDARY) |
| **Fourth Amendment Is Not For Sale Act** | Bars government agencies buying Americans' data from brokers without a warrant | Passed House 219 to 199, 17 Apr 2024; no Senate action found | 4.2 (SECONDARY) |
| **Florida Attorney General unit** | Investigates companies that send Floridians' data to foreign adversaries | Created by early 2026 | MoFo, Feb 2026 (SECONDARY) |
| **Judicial and official privacy laws** | Let judges and some officials have home addresses taken down (federal Daniel Anderl Judicial Security and Privacy Act, 2022; New Jersey's Daniel's Law) | In force | Not re-verified today (SECONDARY) |

**What this means for the model [estimate]:**
1. **The regulation trend is one-way.** States add broker laws every year, and both parties back the federal bills. More rights mean more requests that must be answered, which is our Plus value (escalation, evidence, letters).
2. **Free public tools are arriving.** DROP is free for Californians, and the federal DELETE Act would offer the same nationally. That is a real threat to a paid service that only sends requests, and it supports Jordan's design: Free must be good, and Plus has to sell what a portal does not (people-search sites outside the registry, re-checks, proof, escalation, the helper and Family).
3. **Uptake of free tools is low.** About 285,000 to 450,000 DROP users or requests in a state of about 30 million adults [estimate: about 1 to 1.5%] in the first months. Even a free, official, one-click tool reaches few people without promotion. **Awareness, not price, is the bottleneck.** That backs Jordan's no-paid-ads, word-of-mouth plan and a share-driven Free tier.
4. Our family test states (NC, SC, AZ) need checking against the current IAPP list before any state-specific claim (not verified here).

---

## 6. Recommendations for Jordan's model

### 6.1 Conversion and churn ranges to use

| Assumption | Jordan's draft (cons / base / strong) | **Recommended (cons / base / strong)** | Why |
|---|---|---|---|
| New installs that pay (first 6 months) | 2% / 4% / 6% | **1.5% / 3% / 5%** | RevenueCat freemium median 2.1% (North America all apps 2.6 to 2.8%); Lenny/Poyar "good" 3 to 5% is for work tools. 3% assumes the deliberate desktop download and the Family buyer lift us above the app median, but not to the top of the work-tool range |
| Older Free installs that upgrade each month | 0.05% / 0.10% / 0.15% | **0.03% / 0.05% / 0.10%** | Combined with 4% up front, the draft's base means about 6.3% of a month-1 install pays by month 24, three times the consumer median. Recommended base gives 3% + 23 × 0.05% ≈ **4.2% by month 24** [estimate], the "good" end of the benchmarks |
| Monthly-plan churn per month | 8% / 6% / 5% | **8% / 6.5% / 5%** | ChartMogul median 6.1% (under $25) and 6.8% (under $10); Recurly $10 to $25 tier 4.29%. Recurly's 3.6% is all-industry, mostly B2B, and too low for a $5 consumer plan |
| Plus yearly renewal at the year mark | 55% / 65% / 75% | **45% / 60% / 75%** | Floor: mobile apps keep 27 to 28% (RevenueCat 2026). Ceiling: Gen Digital about 78% company-wide (SECONDARY). A new brand starts nearer the middle |
| Family yearly renewal | 65% / 75% / 82% | **55% / 70% / 80%** | Same range, raised for the household tie and one decision-maker |
| Share of buyers on yearly plans | about 85% | **75% / 80% / 85%** | App mix is 34% yearly (RevenueCat), but this category sells yearly by default (DeleteMe and Kanary are yearly only) |
| Refunds, share of sales | 3% | **5% / 4% / 3%** | Adapty: 2 to 5% of payers, yearly plans 4.2%, the US above 3%; an adult child buying for a parent adds risk |
| Chargebacks | — | **under 0.65% of transactions** (alarm level) | Paddle's acceptable rate (SECONDARY) |

**Effect [estimate, not re-run]:** Jordan's sensitivity table puts base ARR at month 24 at $83,100 with 4% conversion and $50,300 with 2%. At 3% up front, the lower monthly upgrade rate and the lower renewals, expect a base case of roughly **$55,000 to $65,000 ARR at month 24**, about 900 to 1,000 paying households. That still clears the 160-household running-cost break-even. It does **not** clear the about 500 households needed to pay back the audit and legal set-up in two years unless installs beat the base. Jordan should re-run section 8 with these inputs instead of relying on this estimate.

### 6.2 The top 3 buying triggers to design for

1. **"Someone is calling or texting me (or Mom) who shouldn't have this number."** Scam contact is the everyday experience of our audience (FBI: $4.8 to $4.9B lost by people 60+ in 2024; FTC: $2.4B reported; 62% targeted by scams or phishing in one 2026 survey). Design: the adult child's "set up a parent" path, Family, gift keys, and plain copy that removal makes a phone number and address harder for strangers to find, **not** that it stops scams.
2. **"I found myself on one of these sites" or "my listing came back."** Seeing the listing is what turns worry into action, and re-listing is the honest reason to pay (Jordan's 6.2 trigger). Design: Free shows real, dated proof per site; the 90-day re-check names the site that re-listed and offers Plus once, calmly.
3. **News moments: platform AI or privacy changes, and breach notices.** "I do not consent" waves follow platform news (2012 to 2024, with 500,000+ shares in September 2024), and breach news is what early buyers name first (Security.org). Design: have the myth-vs-fact page and the shareable "I did the real thing" post ready **before** the next wave. These moments bring **Free installs**, not direct sales, so they feed triggers 1 and 2.

### 6.3 Segments ranked by willingness to pay [estimate; no survey measures any of these directly]

| Rank | Segment | Why |
|---|---|---|
| 1 | **The adult child (about 35 to 64) setting up a parent**, buying Family or a gift key | Buying protection for someone else, with working-age income; the Family price ($69 to $89 for up to 6 people) is under half of comparable family plans; AARP finds 2 in 5 adults 50+ held back a tech purchase for money reasons, which affects the parents more than the child |
| 2 | **Patriotic, tech-wary adults aged 50 to 64** (still working, Windows PC, 71% on Facebook) | Will pay for control and "runs on my computer", but distrust subscriptions. Best offer: the two-year key that never renews |
| 3 | **The "I do not consent" crowd aged 65+** (59% on Facebook, fixed incomes) | The largest group and the most concerned (74% say limiting access is very important), but the most price-sensitive ("too expensive" is the top reason for not buying, 31%) and the least likely to act alone. They are the **Free and word-of-mouth engine**; their revenue comes mainly through ranks 1 and 2 |
| Separate | **High-need people** (abuse survivors, judges, election workers, officials) | Highest need and willingness to pay, but serve them through partner organisations and free keys (Jordan 1.5), not as a sales segment; making safety claims to them needs a partner and a lawyer |

### 6.4 Top findings in one place

1. **The market is not the constraint.** US consumer spending on data removal is about $150 to $250 million a year and growing 15 to 30% a year [estimate from two analyst reports that disagree], and only about 1 to 3% of adults pay. Our SAM is about 11 to 15 million people aged 50+.
2. **Older adults care most and act least** (YouGov 74% vs Cisco 6% for those 75+ using a data right). Free My ID's job is to do the acting for them.
3. **Doubt is as big a barrier as price** (27% vs 31%). Proof beats persuasion.
4. **Jordan's conversion and renewal assumptions are optimistic** against every benchmark found; the monthly churn assumption is fair.
5. **Free government tools (DROP, and a possible federal portal) are arriving, but uptake is tiny without promotion.** Awareness is the bottleneck, and Plus must sell what a portal does not.
6. **Don't sell AI, don't hide the subscription, and look nothing like a tech-support scam.** 59% of people 65+ are more worried than excited about AI; 41% of adults say subscriptions are too hard to cancel.

---

## Sources (all accessed 2026-11-11)

Market size
- Marketintelo, Personal Data Removal Services Market (updated 11 Jun 2026): https://marketintelo.com/report/personal-data-removal-services-market
- Fact.MR, Personal Data Removal Services Market (updated 22 Jun 2026): https://www.factmr.com/report/personal-data-removal-services-market
- IBISWorld, Identity Theft Protection Services in the US (SECONDARY): https://www.ibisworld.com/united-states/market-size/identity-theft-protection-services/4588/
- P&S Intelligence, US identity theft protection services (SECONDARY): https://www.psmarketresearch.com/market-analysis/us-identity-theft-protection-services-market
- Javelin, 2026 US Identity Protection Services Market Report (title only, SECONDARY): https://javelinstrategy.com/node/35387
- Gen Digital Q4 FY26 call summaries (SECONDARY): https://marketchameleon.com/articles/b/2026/5/8/gen-digital-surpasses-5b-revenue-milestone-trust-based-solutions-fuel-growth ; https://www.marketbeat.com/instant-alerts/gen-digital-q4-earnings-call-highlights-2026-05-07/
- Incogni, Deloitte limited assurance report: https://blog.incogni.com/deloitte-independent-limited-assurance-report/
- Census, older adults outnumber children (26 Jun 2025): https://www.census.gov/newsroom/press-releases/2025/older-adults-outnumber-children.html
- Census, Vintage 2024 population release (19 Dec 2024; totals SECONDARY): https://www.census.gov/newsroom/press-releases/2024/population-estimates-international-migration.html
- FRED, Total Households (Census CPS ASEC): https://fred.stlouisfed.org/series/TTLHH
- StatCounter, US desktop and tablet OS share (SECONDARY): https://gs.statcounter.com/os-market-share/desktop-tablet/united-states-of-america ; Windows versions: https://gs.statcounter.com/windows-version-market-share/desktop/united-states-of-america/

Customer
- Pew, Social Media Fact Sheet (2026 survey): https://www.pewresearch.org/internet/fact-sheet/social-media/
- Pew, Mobile Fact Sheet (2026 survey): https://www.pewresearch.org/internet/fact-sheet/mobile/
- Pew, How Americans View Data Privacy (May 2023; SECONDARY, fetch blocked): https://www.pewresearch.org/internet/2023/10/18/how-americans-view-data-privacy/
- YouGov, Data Privacy Day US 2026: https://yougov.com/en-us/articles/53862-data-privacy-day-us-2026-how-concerned-are-americans-about-data-security
- IAPP summary of the Cisco 2023 Consumer Privacy Survey: https://iapp.org/news/a/study-younger-consumers-are-more-active-on-privacy
- Security.org, only 6% have used data removal services (vendor survey): https://www.security.org/?p=51372
- All About Cookies, data removal survey (vendor survey, June 2026): https://allaboutcookies.org/data-removal-survey
- Cloaked survey via Agility PR (vendor survey): https://www.agilitypr.com/pr-agency-news/new-study-reveals-americans-feel-overexposed-online-with-53-struggling-to-remove-personal-information/
- Senior Planet from AARP, press release 1 Oct 2026: https://www.aarp.org/press/releases/2026-10-1-most-older-adults-unsure-how-to-protect-their-online-privacy-senior-planet-from-aarp-research-finds/
- AARP 2025 Tech Trends: https://www.aarp.org/pri/topics/technology/internet-media-devices/2025-technology-trends-older-adults/
- AgeTech Collaborative summary of AARP 2026 Tech Trends (SECONDARY): https://home.agetechcollaborative.org/blogs/mark-ogilbee/2026/01/15/the-tech-habits-defining-adults-50-plus-in-2026
- Center for Data Innovation, willingness to pay for privacy (2019; SECONDARY): https://itif.org/publications/2019/01/16/national-survey-finds-few-americans-willing-pay-privacy/
- FTC, annual report to Congress on protecting older adults (1 Dec 2025): https://www.ftc.gov/news-events/news/press-releases/2025/12/ftc-issues-annual-report-congress-agencys-actions-protect-older-adults
- FBI IC3 2024, via AARP (SECONDARY): https://www.aarp.org/money/scams-fraud/fbi-report-fraud-2024/
- Minnesota shootings and people-search sites (SECONDARY; internal context only): https://therecord.media/alleged-killer-minnesota-lawmaker-data-brokers-list ; https://www.startribune.com/vance-boelter-people-search-sites/601374802
- Consumer Reports, Data Defense (2024; SECONDARY): https://advocacy.consumerreports.org/press_release/consumer-reports-evaluation-of-people-search-site-removal-services-finds-that-they-are-largely-ineffective/
- Forrester, US consumers want subscription companies to do better (1 Aug 2025): https://www.forrester.com/blogs/us-consumers-want-subscription-companies-to-do-better/
- CNET/YouGov free-trial survey and subscription data (SECONDARY): https://www.digitalinformationworld.com/2025/09/americans-pull-back-on-subscriptions-as.html

Benchmarks
- Recurly churn benchmarks (July 2026 data): https://www.recurly.com/research/churn-rate-benchmarks
- RevenueCat, State of Subscription Apps 2026: https://www.revenuecat.com/state-of-subscription-apps-2026/ ; blog: https://www.revenuecat.com/blog/growth/subscription-app-trends-benchmarks-2026
- ChartMogul, good customer churn rate (Feb 2022): https://chartmogul.com/blog/good-customer-churn-rate/ ; 2023 retention report (SECONDARY): https://chartmogul.com/saas-retention-report/
- Lenny's Newsletter, monthly churn benchmarks (8 Feb 2022): https://www.lennysnewsletter.com/p/monthly-churn-benchmarks ; free-to-paid conversion (SECONDARY, paywalled): https://lennysnewsletter.com/p/what-is-a-good-free-to-paid-conversion
- Adapty, refund rate benchmarks (updated 10 Feb 2026): https://adapty.io/blog/refund-rate-metrics-and-benchmarking/
- Gen Digital retention, Zacks summary (SECONDARY): https://www.zacks.com/ (search result only; Gen's own PDF returned 403)
- Paddle chargeback guidance (SECONDARY): https://www.paddle.com/resources/chargebacks

Segment voice
- Time, "Goodbye Meta AI" fact check (SECONDARY): https://time.com/7024218/fact-check-goodbye-meta-ai-privacy-hoax-instagram-viral-copypasta
- Lead Stories fact check (SECONDARY): https://leadstories.com/hoax-alert/2024/09/fact-check-legal-statement-does-not-protect-user-data-from-metas-generative-ai-its-made-up.html
- CBS News on the 2012 post (SECONDARY): https://www.cbsnews.com/news/dont-fall-for-viral-facebook-hoaxes
- Above the Law, "pseudo-legalese" (SECONDARY): https://abovethelaw.com/2016/10/stop-posting-that-facebook-privacy-notice-your-pseudo-legalese-means-nothing/
- Snopes, 2023 variant (SECONDARY): https://www.snopes.com/news/2023/05/22/everyone-slowly-getting-hijacked-facebook/
- Gallup, confidence in institutions (13 Jul 2026): https://news.gallup.com/poll/712436/confidence-institutions-remains-near-time-low.aspx
- Pew, young adults increasingly wary of AI (survey 22 to 28 Jun 2026): https://www.pewresearch.org/short-reads/2026/08/18/young-adults-in-the-us-are-increasingly-wary-of-ai-concerned-it-will-take-jobs/
- Pew, TikTok views 2025 (SECONDARY): https://www.pewresearch.org/short-reads/2025/03/25/fewer-americans-now-support-tiktok-ban-see-the-platform-as-a-national-security-threat-than-in-spring-2023/
- Fourth Amendment Is Not For Sale Act vote (SECONDARY): https://techpolicy.press/tracker/fourth-amendment-is-not-for-sale-act-hr4639 ; https://commondreams.org/news/fourth-amendment-is-not-for-sale-act
- FTC tech-support scam spotlight 2019 (SECONDARY): https://www.ftc.gov/system/files/attachments/blog_posts/Older%20adults%20hardest%20hit%20by%20tech%20support%20scams/tech_support_spotlight_march2019.pdf

Regulation
- California Privacy Protection Agency, data brokers and DROP: https://privacy.ca.gov/data-brokers
- DROP uptake (SECONDARY): https://www.clym.io/blog/california-drop-compliance-data-brokers ; https://www.datagrail.io/blog/data-privacy/data-broker-compliance/
- IAPP state law count (SECONDARY): https://www.offlist.me/us-state-privacy-bills-tracker ; https://iapp.org/news/a/new-year-new-rules-us-state-privacy-requirements-coming-online-as-2026-begins
- New Jersey broker law (SECONDARY): https://www.faegredrinker.com/en/insights/publications/2026/7/new-jersey-enacts-sweeping-data-broker-and-data-collector-registration-law
- FTC PADFA warning-letter template: https://www.ftc.gov/system/files/ftc_gov/pdf/military-padfaa-warning-letter-template.pdf ; MoFo Q&A Feb 2026 (SECONDARY): https://www.mofo.com/resources/insights/260218-a-mofo-privacy-minute-qa-us-cyber-and-privacy-regulators
- DELETE Act S. 1287 (SECONDARY): https://www.cassidy.senate.gov/newsroom/press-releases/cassidy-reintroduces-bill-to-protect-americans-online-privacy-data
- PADFA and DOJ rule: verified 2026-11-07 in docs/MARKETING_COPY.md (Sources)

