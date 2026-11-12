"""Projection model behind docs/business/BUSINESS_MODEL_V1.md (sections 4 and 8).

Run: python3 -I docs/business/model_v1.py
Stdlib only, no network. All inputs are estimates unless the doc cites them.
Research inputs: docs/business/research/MARKET_AND_CUSTOMERS.md section 6.1,
OPS_PAYMENTS_LEGAL.md section 5 (costs), decided 2026-11-11 (Jordan, owner-delegated).
"""

LETTER = 1.06  # Lob Developer, one-page B&W first class, postage included (OPS 3.1)
LETTERS_PER_PERSON = 2  # estimate, BUSINESS_MODEL 4.3

FOUNDING = {"plus_y": 39.0, "plus_m": 4.99, "family": 69.0}
STANDARD = {"plus_y": 49.0, "plus_m": 5.99, "family": 89.0}
PEOPLE = {"plus_y": 1, "plus_m": 1, "family": 3}  # Family averages 3 people (estimate)

# Running costs per year (OPS 5.2 "use" column + the unchanged lines of BUSINESS_MODEL 4.2)
FIXED = {
    "Cloudflare Workers paid": 60,
    "CI minutes": 300,
    "Windows signing (Azure Basic, to be safe)": 120,
    "Apple Developer": 99,
    "Domains": 25,
    "Email sending (Resend free)": 0,
    "Support inbox": 84,
    "Lob Developer platform fee": 0,
    "Registered agent": 125,
    "SC LLC annual fee": 0,
    "Woodruff licence (if inside city limits)": 75,
    "Insurance (tech E&O + media + cyber)": 2500,
    "Payout wire fees": 120,
    "Bookkeeping and tax prep": 1000,
    "Attorney time after first review": 1000,
    "Owner agent tooling (3 x Claude Pro)": 720,
}
ONE_OFF = 25000 + 3000 + 2130  # audit, attorney review, OPS 5.1 items = 30,130


def paddle(price):
    return 0.05 * price + 0.50


SCENARIOS = {
    #              I0   growth conv   trickle  m_churn plus_r fam_r  mix(plus_y, plus_m, family)  refunds
    "conservative": (200, 0.03, 0.015, 0.0003, 0.080, 0.45, 0.55, (0.40, 0.25, 0.35), 0.05),
    "base":         (600, 0.06, 0.030, 0.0005, 0.065, 0.60, 0.70, (0.45, 0.20, 0.35), 0.04),
    "strong":       (1500, 0.08, 0.050, 0.0010, 0.050, 0.75, 0.80, (0.50, 0.15, 0.35), 0.03),
}


def run(I0, g, conv, trickle, mchurn, rp, rf, mix, refund, lpp=LETTERS_PER_PERSON,
        founding_months=12, standard=True, months=24):
    fixed_month = sum(FIXED.values()) / 12
    cohorts, cum_installs, cash, rows = [], 0.0, 0.0, []
    plans = ("plus_y", "plus_m", "family")
    for t in range(1, months + 1):
        installs = I0 * (1 + g) ** (t - 1)
        cum_installs += installs
        new = conv * installs + trickle * cum_installs
        prices = FOUNDING if (t <= founding_months or not standard) else STANDARD
        for k, share in zip(plans, mix):
            cohorts.append([t, k, new * share, prices[k]])
        rev = var = 0.0
        for c in cohorts:
            start, k, _, p = c
            age = t - start
            if k == "plus_m":
                if age > 0:
                    c[2] *= 1 - mchurn
                n = c[2]
                rev += n * p
                var += n * (paddle(p) + refund * p) + n * lpp * LETTER / 12
            else:
                if age > 0 and age % 12 == 0:
                    c[2] *= rp if k == "plus_y" else rf
                n = c[2]
                if age % 12 == 0:
                    rev += n * p
                    var += n * (paddle(p) + refund * p)
                var += n * PEOPLE[k] * lpp * LETTER / 12
        cash += rev - var - fixed_month
        mrr = sum(c[2] * (c[3] if c[1] == "plus_m" else c[3] / 12) for c in cohorts)
        rows.append({
            "month": t, "installs": cum_installs, "households": sum(c[2] for c in cohorts),
            "people": sum(c[2] * PEOPLE[c[1]] for c in cohorts), "mrr": mrr,
            "rev": rev, "var": var, "cash": cash,
        })
    return rows


def net_per_household(prices, mix, refund, lpp=LETTERS_PER_PERSON):
    def net(p, people, periods=1):
        return periods * (p - paddle(p) - refund * p) - people * lpp * LETTER
    plus_y = net(prices["plus_y"], 1)
    plus_m = net(prices["plus_m"], 1, periods=12)
    fam = net(prices["family"], 3)
    return mix[0] * plus_y + mix[1] * plus_m + mix[2] * fam, (plus_y, plus_m, fam)


def main():
    fixed = sum(FIXED.values())
    print(f"running costs/yr {fixed:,.0f}; one-off {ONE_OFF:,.0f}")
    for name, a in SCENARIOS.items():
        r = run(*a)
        print(f"\n{name}")
        for m in (6, 12, 18, 24):
            x = r[m - 1]
            print(f"  m{m:2d} installs {x['installs']:8,.0f} households {x['households']:6,.0f} "
                  f"people {x['people']:6,.0f} MRR {x['mrr']:8,.0f} ARR {x['mrr'] * 12:9,.0f} "
                  f"cash {x['cash']:9,.0f}")
        for lo, hi, lab in ((0, 12, "yr1"), (12, 24, "yr2")):
            rev = sum(x["rev"] for x in r[lo:hi])
            var = sum(x["var"] for x in r[lo:hi])
            print(f"  {lab} cash revenue {rev:9,.0f} gross margin {100 * (rev - var) / rev:4.1f}%")
        print(f"  cash after one-offs m24 {r[23]['cash'] - ONE_OFF:,.0f}")
        rf = next((x["month"] for x in r if x["cash"] >= ONE_OFF), None)
        hh = next((x["month"] for x in r if x["households"] * BLENDED_BASE >= fixed), None)
        print(f"  households x base blended net cover running costs from month {hh}; one-offs paid back by month {rf}")
    _, _, _, _, _, _, _, mix, refund = SCENARIOS["base"]
    for label, prices in (("founding", FOUNDING), ("standard", STANDARD)):
        b, parts = net_per_household(prices, mix, refund)
        print(f"\nnet/household/yr {label}: blended {b:.2f} (plus_y {parts[0]:.2f}, "
              f"plus_m {parts[1]:.2f}, family {parts[2]:.2f})")
        print(f"  break-even running costs: {fixed / b:.0f} households; "
              f"+ one-offs over 2 yrs: {(fixed + ONE_OFF / 2) / b:.0f}")
    b, parts = net_per_household(FOUNDING, mix, refund)
    ltv = (mix[0] * parts[0] / (1 - 0.60) + mix[1] * (parts[1] / 12) / 0.065
           + mix[2] * parts[2] / (1 - 0.70))
    print(f"\nblended LTV (founding, base churn): {ltv:.0f}; ceiling CAC (1/3): {ltv / 3:.0f}")
    print("\nsensitivity, base, m24 ARR / cash before one-offs:")
    base = list(SCENARIOS["base"])
    for lab, idx, vals in (("conversion", 2, (0.015, 0.03, 0.05)),
                           ("monthly churn", 4, (0.05, 0.065, 0.10)),
                           ("plus renewal", 5, (0.45, 0.60, 0.75)),
                           ("refunds", 8, (0.03, 0.04, 0.06))):
        for v in vals:
            a = base[:]
            a[idx] = v
            x = run(*a)[23]
            print(f"  {lab:14s} {v:6} ARR {x['mrr'] * 12:9,.0f} cash {x['cash']:9,.0f}")
    for lpp in (1, 2, 5):
        x = run(*base, lpp=lpp)[23]
        print(f"  letters/person {lpp}  ARR {x['mrr'] * 12:9,.0f} cash {x['cash']:9,.0f}")
    x = run(*base, standard=False)[23]
    print(f"  no standard price  ARR {x['mrr'] * 12:9,.0f} cash {x['cash']:9,.0f}")
    x = run(*base, months=36)[35]
    print(f"  base month 36: households {x['households']:,.0f} ARR {x['mrr'] * 12:,.0f} cash {x['cash']:,.0f}")


BLENDED_BASE = net_per_household(FOUNDING, SCENARIOS["base"][7], SCENARIOS["base"][8])[0]

if __name__ == "__main__":
    main()
