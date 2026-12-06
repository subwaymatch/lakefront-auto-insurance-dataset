# Lakefront auto insurance dataset realism audit

**Coding-agent handoff · December 6, 2026 · `main` at `cdb508fe3c647d587440d960ddd498224aa23b98` · unreleased follow-up to v1.1.19**

This audit compares the latest build with real Illinois and regional personal auto insurers of similar size. Both full builds reproduced the content hashes recorded after PR #35 and passed all 411 checks.

Premium, loss ratios, retention and the group's leverage track Illinois market figures and the smaller Chicago-area writers. The departures are in what an insurer of this size must hold or pay. The smallest company, Prairie Path Casualty, runs with less surplus than Illinois requires of any stock casualty company. General expenses are an exact 13% of earned premium in every month and company. Electric vehicles are about twice their share of the cars on the road and of new-car sales. Shares of fault are spread evenly over odd percents. On the first day, entry-level claims adjusters have held their desks longer than their supervisors. The Illinois theft prevention fee is not booked. [Audited commit][commit] · [PR #35][pr35]

## Findings and acceptance criteria

| Priority | Finding | Evidence |
| --- | --- | --- |
| High | Prairie Path Casualty's surplus is below Illinois' statutory minimum | It opens with $1.1m (default) and $1.0m (seed 101), falls to $0.65m and $0.69m, and is still under $1.5m at the end of 2024 in both. The smallest Illinois auto writers held $11m to $24m at the end of 2025. |
| Medium | General expenses are a flat 13.00% of earned premium | Exactly 13.00% in every month, company and year. The cost per policy rises 46% (default; 48% seed 101) from 2022 to 2026, while pay rose 17% and policies in force 10%. |
| Medium | Electric cars are about twice their real share | 2.90% (2.84%) of the cars insured on July 1, 2025, against 1.71% of U.S. vehicles in operation. 10.5–13.1% of model years 2024–2026, against 5.8–8.1% of U.S. new-car sales. Illinois buys fewer. |
| Medium | A split of fault is spread evenly over odd percents | Of 2,472 (2,339) split crashes, 19% (20%) are multiples of 5 and 12% (11%) fall on the tens or 25/75; the shares take 94 distinct values. |
| Low | The first day's claims roster has entry-level adjusters with veterans' tenure | Median tenure on January 1, 2022: adjusters 13.9 years (10.7), supervisors 4.4 years (13.9), senior adjusters 10.8 (10.8). |
| Low | Illinois' theft prevention fee is not booked | Premium taxes, licenses and fees are exactly 0.50% of premiums written; the $1 per car-year fee of 20 ILCS 4005/8(d) is absent. |
| Low | A second replacement for cars written off together does not re-rate the first (found while fixing the above) | No case in the audited builds; two in a rebuild with the other fixes, one of which failed two renewal checks. |
| Low | A formula injury reserve at 2021's costs can be set as low as the nominal one (found checking more seeds) | 7 to 15 lone injury features in each audited build open between the most judgment puts on the nominal reserve and the least it puts on the formula one. After the other fixes, three of six seeds had a represented injury claim that never rose above the nominal level after the attorney's letter. |
| Low | A renewal issued before an earlier write-off is reported drops a car its offer still counted (found checking more seeds) | No case in the audited builds. One in a seed-42 rebuild: offered for three cars at $1,196.74 and taken as offered, but written for two at $836.67. |

### 1. Prairie Path Casualty holds less than Illinois' minimum surplus

**Evidence.** I summed the equity, revenue and expense accounts of `gl_journal` by company and month, as the [dictionary][gl-dictionary] defines a company's surplus.

| Company, default (seed 101) | Opening surplus | Lowest month-end surplus | Year-end 2022 | Year-end 2024 | Net written 2025 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lakefront Preferred | $4.3m ($4.4m) | $2.98m, Sep 2022 ($2.78m) | $3.65m ($3.47m) | $5.59m | $16.7m |
| Lakefront Mutual (group) | $27.8m ($26.5m) | $19.75m, Sep 2023 ($18.24m) | $22.43m ($21.73m) | $23.83m | $30.9m |
| Prairie Path Casualty | $1.1m ($1.0m) | $0.65m, Mar 2023 ($0.69m, Apr 2022) | $0.77m ($0.88m) | $1.35m | $4.3m |

Illinois requires a stock company writing vehicle liability to hold $1,000,000 of paid-up capital and $500,000 of surplus besides (215 ILCS 5/13). Its surplus as regards policyholders can therefore never fall below $1.5 million. Prairie Path stays below that from its opening until 2025 in both books. The parent's capital rule only tests leverage, at three times net premium. A company this small never trips it, while losing a third of its surplus. The two contributions it received ($1.3m and $0.8m) went in for leverage, not for the minimum.

The smallest real Illinois personal auto companies hold much more:

- American Heartland: $11.0m of surplus on $19.4m of net premium at the end of 2025.
- United Equitable: $11.9m on $24.6m.
- Stonegate: $21.6m.
- American Alliance: $23.8m.

The NAIC's 2025 median ratio of net premium to surplus was 75% [S7].

**Cause.** The opening surplus is half a year's premium in force for each subsidiary ([config][opening-config], [ledger][opening-ledger]), without a floor. [`capital_needed`][capital-needed] tests leverage only.

**Implementation and acceptance.**

- Open each company with at least $5 million.
- Have the parent top a company back up to a floor of twice the statutory minimum at a quarter end, through the existing contribution mechanism and on the ledger's own balances.
- Check that every company opens with at least $5 million and holds more than $1.5 million at every month end.

### 2. General expenses are a fixed share of earned premium

**Evidence.**

- Account 6200 is exactly 13.00% of the month's earned premium in every month and for every company. That gives $4.59m in 2022 rising to $7.29m in 2026 (default) and $4.36m to $7.06m (seed 101).
- Per average policy in force, that is $224 rising to $328 (default) and $214 to $317 (seed 101).
- Over the same years the claims department's pay level rose about 17%, policies in force about 10%, and premium per car about 40%, after rate increases.

Real general expenses do not move one for one with premium. The salaries of underwriting, billing and service follow policy counts and new business. Rent, systems and officers are largely fixed. Rate increases therefore lower the ratio, and new business raises it. A constant 13.00% across three companies of very different size and product is a fingerprint of the rule, not of a book.

**Cause.** [`GENERAL_EXPENSE_RATIO = 0.13`][ge-ratio] is applied to each month's earned premium [in the ledger][ge-ledger]. The validator [checks the same share][ge-validator].

**Implementation and acceptance.**

- Build general expenses each month from what drives them:
  - a fixed group overhead;
  - a yearly servicing cost per policy in force at the month end, as then known;
  - a cost per new-business policy booked;
  - a cost per quote;
  - a small share of earned premium.
- Put the first three at the year's pay level.
- Calibrate 2022 to about the old 13%.
- Count policies only as the books knew them at each month end. A cancellation or endorsement booked later, though dated earlier, must not count, so the expense is point-in-time.
- Have the validator recompute the build-up from the published tables.

### 3. Electric cars are about twice their real share

**Evidence.**

| Measure | Default | Seed 101 | Benchmark |
| --- | ---: | ---: | --- |
| Electric share of cars insured July 1, 2022 | 1.09% | 1.09% | under 1% of U.S. vehicles in operation |
| Electric share of cars insured July 1, 2025 | 2.90% | 2.84% | 1.71% of U.S. vehicles in operation, Q2 2025 (Experian) |
| Electric share of cars insured December 31, 2026 | 4.05% | 4.01% | 1.96% of U.S. vehicles in operation, end of 2025 |
| Model year 2024 | 10.5% | 10.6% | 8.1% of U.S. new-vehicle sales in 2024 (Kelley Blue Book) |
| Model year 2025 | 11.9% | 11.6% | 7.8% in 2025, 5.8% after the federal credit ended on September 30 |
| Model year 2026 | 13.1% | 13.0% | 5.8% in the first quarter of 2026 |

Illinois buys fewer than the nation: 8.4% of new vehicles sold in the state in the third quarter of 2025 against 10.5% nationally (Experian). Electric models are rated and lose differently, so their share moves the physical damage results.

**Cause.**

- The catalogue's popularity weights come from Chicago crash records. They put electric models above the national sales share, at 10.4% for the 2026 model year from its first months.
- [`draw_vehicles`][ev-affinity] then scales electric models' weight by relative household income, measured against $85,000. The area's average household is about 1.3 times that, so the scaling lifts the whole book's electric share about 1.4 times instead of only moving electric cars toward richer households.

**Implementation and acceptance.**

- Anchor each model year's electric share to the U.S. sales share times Illinois' relative share. The catalogue's other weights stay as they are.
- Centre the income tilt on the area's average household.
- The share of cars insured mid-2025 should be near the national 1.7%, a little under it for Illinois. Model year 2026 should be near 5%.

### 4. Shares of fault are spread evenly over odd percents

**Evidence.**

- Of 2,472 claims (default) split between drivers, 19.2% are multiples of 5 and 11.7% fall on 10/90, 20/80, 25/75, 30/70 or 40/60. The 2,339 of seed 101 give 19.9% and 11.3%.
- The most common values are 60%, 75%, 84%, 64% and 90%, each under 2%. The shares take 94 distinct values.

An adjuster's liability decision or an inter-company arbitration apportions a two-car crash in round terms, such as 60/40, 70/30, 75/25 or 80/20. A share of 84% or 63% would be unusual in a claim file.

**Cause.** [`FAULT_SHARE`][fault-config] draws the split crashes uniformly over 51–99 and 5–49. [`truth.fault_share`][fault-truth] implements this, and `claims._claim_detail` repeats it for claims handed in without a share.

**Implementation and acceptance.**

- Draw splits from round steps with weights heaped on tens and 25/75, a few on the fives between, and none on odd percents.
- Keep the means: about 75% when at fault, about 27% when not.
- Keep the 51% bar: no split at 50.
- Compute the expected loss from the same points.
- Every split share should be a multiple of 5, and at least 80% should be on tens or 25/75.

### 5. On the first day, entry-level adjusters have veterans' tenure

**Evidence.** Median tenure of the people at each desk on January 1, 2022, from `employee.hire_date`:

| Title | Default (median, max) | Seed 101 (median, max) |
| --- | ---: | ---: |
| Claims Adjuster | 13.9, 15.4 years | 10.7, 16.3 years |
| Senior Claims Adjuster | 10.8, 13.4 | 10.8, 15.4 |
| Claims Supervisor | 4.4, 11.8 | 13.9, 15.8 |
| Claims Manager | 15.8 | 14.9 |

A desk adjuster is the entry-level claims job: someone still in it after 14 years would usually have been promoted. A supervisor typically has years as a senior adjuster behind them. U.S. wage and salary workers' median tenure with their employer was 3.9 years in January 2024 (BLS).

**Cause.** [`payments.employees`][roster] draws every first holder's start from the same 200–6,000 days before the extract, whatever the title.

**Implementation and acceptance.**

- Draw the first holder's tenure from a range by title:
  - adjuster: about three months to six years;
  - senior adjuster: three to sixteen years;
  - supervisor: five to twenty years;
  - manager: ten to twenty-five years.
- The median adjuster should have less tenure than the median senior adjuster, and every first holder should fall within their title's range.

### 6. The theft prevention fee is missing

**Evidence.** `Premium taxes, licenses and fees` (account 6210) is exactly 0.50% of premiums written each month. That is Illinois' privilege tax (215 ILCS 5/409), and nothing else is booked. Every insurer writing private passenger auto in Illinois also pays $1 a year for each earned car-year with physical damage cover, before April 1, to the Vehicle Hijacking and Motor Vehicle Theft Prevention and Insurance Verification Trust Fund (20 ILCS 4005/8(d)). For this book that is about $30,000 to $34,000 a year.

**Cause.** The ledger books only [`PREMIUM_TAX_RATE`][tax-ledger].

**Implementation and acceptance.**

- Accrue a twelfth of $1 a month for each car with collision or comprehensive cover in force at the month end, as then known.
- Pay it with the privilege tax return on March 15.
- Have the validator recompute it from the published premium transactions and exposure.

### 7. A second replacement for cars written off together does not re-rate the first

This came up while rebuilding with the fixes above, and it is latent in the audited code. Neither audited build has a case.

**Evidence.**

- After the other fixes, the default rebuild had two exposure rows that ran past the start of their term's next endorsement.
- In one, both cars on a policy were written off in a crash on April 5, 2023. Replacements arrived on May 10 and June 3.
- The first was rated alone, without the multi-car discount, and kept that rating after the second arrived.
- The renewal offer, priced from the books, came to $2,436.76. The renewal was written at $2,316.06 with both cars discounted, so two existing renewal checks failed.

**Cause.** In [`_simulate_rows`][replacement], a household that has lost every car takes each replacement bought before the period's end into the same period. That means no endorsement re-rates the cars already back.

**Implementation and acceptance.**

- Let only the first replacement join within the period.
- Have the next one arrive as an endorsement that re-rates every car on the policy.
- Check that no exposure row runs past the start of its term's next endorsement. The ledger's count of cars in force also relies on this.

### 8. A formula injury reserve at 2021's costs can be set as low as the nominal one

This came up when I validated seeds 7, 11, 23 and 42 after the fixes. It is latent in the audited code: those four seeds, the default and seed 101 all passed at `cdb508f`.

**Evidence.**

- In seeds 7, 23 and 42, one represented injury feature on an at-fault crash was still at $3,400 to $3,500 three business days after the attorney's letter, so the existing check that such a reserve is raised off the nominal one failed.
- All three opened in late 2021. They were on the formula reserve, not the nominal one. At 2021's costs the $12,000 formula reserve is $7,920 (the injury severity index is 0.66 of 2024's). A judgment draw of about −2.7 standard deviations takes it to $3,450, inside the nominal reserve's range.
- Each audited build has 7 to 15 lone injury features whose first reserve falls between the most judgment puts on the $2,500 nominal reserve and the least it puts on the formula one: 10 (default), 7 (seed 101), 11 (seed 23) and 15 (seed 42).
- Seed 11's failure was the validator's. A third claimant's reserve was held at $2,616, which is what was left of the $50,000 per-accident limit after the other two claimants were paid $47,383.25. It could not be raised.

**Cause.** [`_reserve_history`][reserve-judgment] moves the formula and nominal reserves by an unbounded log-normal judgment (`exp(0.3 z)`). A table reserve is the company's average, but nothing stops an adjuster setting a file at a quarter of it. The [attorney's-letter check][attorney-check] takes any reserve at or under $3,500 for a nominal one, including one held to the limit left.

**Implementation and acceptance.**

- Bound the judgment on a table reserve at 2.5 standard deviations (a factor of about 2.1 either way), folding a draw beyond it back inside so that no reserve piles up on the bound. The formula injury reserve then never falls below about $3,700, even at 2021's costs.
- Check that no lone injury feature's first reserve falls between the nominal reserve's most and the formula reserve's least at the crash date's costs.
- In the attorney's-letter check, spare a reserve whose accident has used up its per-accident limit, counting the other claimants' payments and this reserve.

### 9. A renewal issued before an earlier write-off is reported drops a car its offer still counted

This came up in the same rebuild of seed 42. It is latent in the audited code, and no audited build has a case.

**Evidence.**

- One car on a policy was written off on December 8, 2022, but the claim was reported only on July 18, 2023. The term that renewed on December 22 was therefore re-rated from its start on the report day, and every later row of that term was rated then.
- A second car was destroyed on February 26, 2023, and its claim was reported on March 3. A replacement arrived on April 21. Both changes waited for July 18 to be booked.
- The renewal offer of May 19 was made from the books as they then stood: the term as issued, with the destroyed car and without its replacement. It came to three cars at $1,196.74.
- The renewal was issued on June 22 from the same books, but without the destroyed car. It was written for two cars at $836.67. Taken as offered, it failed the check that such a renewal is written at the offered premium.

**Cause.** [`_unbooked_changes`][unbooked] issues such a renewal from the books its offer saw: a replacement they did not yet hold stays off, and a car they still held stays on. It makes one exception, for a car written off and reported by the rating day. That exception exists for a renewal rated on its first day, whose books are those of the day before. It also caught a car reported months before the offer whose removal was still waiting for the earlier write-off's report.

**Implementation and acceptance.**

- Leave off the renewal as issued only a car reported after the books' day and by the rating day. One the books still held is issued as the offer saw it, and the re-rating on the report day takes it off with the lost car.
- Test both cases: a car reported before the offer stays on the renewal as issued, and one reported on the renewal date of a renewal rated that day is left off.

## Build and regression evidence

I built from a clean checkout of the audited SHA with Python 3.13.5, NumPy 2.5.3, pandas 3.0.5 and PyArrow 26.0.1. The full builds each cover January 1, 2022 through December 31, 2026. Both content hashes match those reported for PR #35.

| Measure | Default seed 20250101 | Seed 101 |
| --- | ---: | ---: |
| Policies | 43,368 | 43,368 |
| Policy terms | 196,769 | 196,566 |
| Exposure rows | 456,626 | 454,851 |
| Claims including roadside | 30,317 | 30,133 |
| Claim features | 48,421 | 47,797 |
| Claim payments | 71,993 | 70,360 |
| Reserve transactions | 128,621 | 126,293 |
| Billing invoices | 850,920 | 849,264 |
| Journals | 3,305 | 3,305 |
| Claims staff | 40 | 38 |
| Content hash | `e43e21c78330bed5` | `22b704b258e8088f` |
| Operating-table hash | `a3286ae1c9e0a595` | `74f5fec1253156fb` |
| Answer-key hash | `d01d85c70ce18ebf` | `2615ad15291d49e8` |
| Validator | 411 passed, 0 warnings | 411 passed, 0 warnings |

## Benchmarked against Illinois and regional peers

Illinois private passenger auto is a $11 billion market with about 190 writers. A Lakefront-sized writer, with about $54m of direct premium in 2025, ranks around 35th. The closest Illinois analogs are the Chicago non-standard companies and the downstate mutuals. Peer figures come from the Illinois Department of Insurance market-share reports [S1–S4] and the NAIC's 2025 IRIS ratios [S7]. The ceded shares are my estimates from the IRIS ratios.

| Company (type) | Illinois PPA direct premium 2022 → 2025 ($m) | Surplus / net premium, 2025 ($m) | Net premium ÷ surplus | Notes |
| --- | --- | --- | ---: | --- |
| United Equitable + American Heartland (Morton Grove; non-standard) | 32.1 → 43.9 | 11.9 / 24.6; 11.0 / 19.4 | 2.06; 1.76 | Closest size analog; no reinsurance ceded |
| Unique (Chicago; non-standard) with Stonegate | 54.0 → 54.6; 5.2 → 9.2 | 45.9 / 61.7; 21.6 / 29.2 | 1.34 | KBRA BBB-: combined ratio above 100% each year 2021–24 [S12] |
| American Alliance Casualty (Chicago; Illinois-only non-standard) | 87.0 → 103.4 | 23.8 / 77.4 | 3.26 | About 25% ceded; adverse reserve development [S7, S11] |
| First Chicago + United Security (non-standard) | 22.4 → 76.5; 1.4 → 18.2 | 126.0 / 210.1; 34.8 / 64.2 | 1.67 | AM Best B; affiliated quota share for surplus relief in 2025 [S15] |
| Founders (Des Plaines; Utica National) | 44.4 → 14.1 | 112.3 / 92.8 | 0.83 | Shrinking Illinois book |
| Rockford Mutual (multi-line) | 21.0 → 17.3 | 31.4 / 71.7 | 2.28 | Downgraded to B++ in December 2025 after three years of falling surplus [S13] |
| Madison Mutual (Edwardsville) | 11.4 → 11.5 | 35.8 / 41.5 | 1.16 | Auto about 43% of premium |
| Western Reserve Group (Ohio; three mutuals) | total 269.3 → 358.7 | 356.1 surplus | | Combined ratio 113.3, 112.4, 102.2, 100.8 in 2022–25; about 8 staff per $10m [S18] |
| **Lakefront group (default, audited)** | 36.7 → 53.7 | 28.5 / 51.9 | 1.82 | Prairie Path $1.8m / $4.3m; Lakefront Preferred $7.1m / $16.7m |

**Consistent with the market and peers:**

- **Loss ratios.** Accident-year loss ratios of 84%, 77%, 65% and 63% for 2022–25 track Illinois' direct loss ratios of 79.6%, 72.9%, 63.4% and 60.1% [S1–S4].
- **Premium.** Average earned premium per car-year runs from about $1,024 in 2022 to $1,380 in 2024. Illinois' NAIC average expenditure was $993 rising to $1,264, and its 2024 average premium was $1,383 [S8].
- **Retention.** Twelve-month policy retention of 77–85% by year, and 51–61% for the non-standard tier, sits around the industry's 78–83% [S25].
- **Leverage and reinsurance.**
  - Group net premium is 1.6 to 2.1 times surplus, between United Equitable's 2.1 and Unique's 1.3.
  - Surplus dips in 2022–23, as Western Reserve's and Rockford's did.
  - Prairie Path's 25% quota share is in line with American Alliance (about 25%) and First Chicago (about 31%).
- **Commission and claims staff.**
  - Commission near 7% of premium sits below Illinois' 9.1–9.4% average [S5, S6], as expected for a book partly written direct.
  - Claims headcount is calibrated to the adjustment expense ratio.
- **Taxes and fees.** Illinois' taxes, licenses and fees ratio of 1.3–2.1% for the whole market includes the retaliatory taxes that out-of-state insurers pay and payroll taxes. A domestic company pays the 0.5% privilege tax plus the fees in finding 6.
- **Legal timing.** Laws taking effect in 2027 (the SB 714 rate review, the right to appraisal, the rental-coverage notice) correctly leave no trace before then.

## Reproduction

Run from a clean checkout of the audited SHA with the pinned dependencies.

```bash
python -m pip install -r requirements.txt
python generate.py --out /tmp/lakefront-default
python generate.py --seed 101 --out /tmp/lakefront-101
python validate.py --out /tmp/lakefront-default
python validate.py --out /tmp/lakefront-101
```

Save the script below to a file outside the repository and run it with each output folder as its argument.

```python
import sys

import numpy as np
import pandas as pd

D = sys.argv[1]
r = lambda n, **k: pd.read_csv(f"{D}/{n}.csv", low_memory=False, **k)

# 1 surplus by company and month; 2 and 6 expense and tax ratios
acc, gl = r("gl_account"), r("gl_journal")
gl = gl.merge(acc[["account_number", "account_type", "account_name"]], on="account_number")
eq = gl[gl.account_type.isin(["Equity", "Revenue", "Expense"]) & (gl.journal_type != "Year-end closing")]
surplus = (eq.credit - eq.debit).groupby([eq.accounting_period, eq.company_id]).sum().unstack().fillna(0).sort_index().cumsum()
print("opening", surplus.iloc[0].round(-4).to_dict(), "least", surplus.min().round(-4).to_dict())
inc = eq[eq.account_type != "Equity"].assign(y=lambda d: d.accounting_period.str[:4], amt=lambda d: d.credit - d.debit)
t = inc.pivot_table(index="account_name", columns="y", values="amt", aggfunc="sum")
earned = t.loc["Premiums written"] + t.loc["Change in unearned premium"]
print("general expenses / earned", (-t.loc["General expenses"] / earned).round(4).to_dict())
print("taxes / written", (-t.loc["Premium taxes, licenses and fees"] / t.loc["Premiums written"]).round(4).to_dict())

# 3 electric share
ex = r("exposure", usecols=["insured_vehicle_id", "coverage_start_date", "coverage_end_date"])
cars = r("insured_vehicle").merge(r("vehicle_model_year"), on="vehicle_model_year_id").set_index("insured_vehicle_id")
on = ex[(ex.coverage_start_date <= "2025-07-01") & (ex.coverage_end_date > "2025-07-01")].insured_vehicle_id.unique()
print("electric in force 2025-07-01", (cars.loc[on].fuel_type == "Electric").mean())
print("electric by model year", cars[cars.model_year >= 2024].groupby("model_year").fuel_type.apply(lambda s: (s == "Electric").mean()).to_dict())

# 4 fault splits
f = r("claim").insured_fault_pct.dropna()
split = f[(f > 0) & (f < 100)]
print("splits", len(split), "multiples of 5", (split % 5 == 0).mean(),
      "tens or 25/75", split.isin([10, 20, 25, 30, 40, 60, 70, 75, 80, 90]).mean(), "distinct", split.nunique())

# 5 first-day roster
emp = r("employee", parse_dates=["hire_date"])
first = emp[emp.hire_date < "2022-01-01"]
years = (pd.Timestamp("2022-01-01") - first.hire_date).dt.days / 365.25
print(years.groupby(first.job_title).agg(["median", "max"]).round(1))

# 7 rows running past the start of the term's next endorsement
e = r("exposure", usecols=["policy_term_id", "endorsement_number", "coverage_start_date", "coverage_end_date"])
nxt = e.groupby(["policy_term_id", "endorsement_number"]).coverage_start_date.first().rename("next").reset_index()
nxt["endorsement_number"] -= 1
m = e.merge(nxt, on=["policy_term_id", "endorsement_number"])
print("rows over the next endorsement", int((m.coverage_end_date > m.next).sum()))
```

### Sources

- [S1] Illinois Department of Insurance, [2022 property and casualty market share report](https://idoi.illinois.gov/content/dam/soi/en/web/insurance/reports/reports/2022-pc-ms-report-final.pdf)
- [S2] [2023 report](https://idoi.illinois.gov/content/dam/soi/en/web/insurance/reports/reports/2023-pc-ms-report-final.pdf)
- [S3] [2024 report](https://idoi.illinois.gov/content/dam/soi/en/web/insurance/reports/reports/2024-pc-market-share-report.pdf)
- [S4] [2025 report](https://idoi.illinois.gov/content/dam/soi/en/web/insurance/reports/reports/2025-pc-market-share-report.pdf)
- [S5] Illinois cost containment report, [2024 data](https://idoi.illinois.gov/content/dam/soi/en/web/insurance/reports/reports/2025-cc-report.pdf)
- [S6] Illinois cost containment report, [2025 data](https://idoi.illinois.gov/content/dam/soi/en/web/insurance/reports/reports/2026-cc-report.pdf)
- [S7] NAIC, [IRIS ratios means and medians, data year 2025](https://content.naic.org/sites/default/files/publication-iris-means-median-2025.pdf)
- [S8] NAIC, [2024 auto insurance database average premium supplement](https://content.naic.org/sites/default/files/2024-adb-average-premium-supplement.pdf)
- [S11] Weiss Ratings insurer pages (November 2026)
- [S12] [KBRA, Unique Insurance Company](https://www.kbra.com/publications/RZWLJgQV)
- [S13] [AM Best, Rockford Mutual, December 11, 2025](https://www.businesswire.com/news/home/20251211368970/en/)
- [S15] Insurance Journal, [February 2025](https://amp.insurancejournal.com/news/midwest/2025/02/10/811437.htm) and [March 2026](https://amp.insurancejournal.com/news/midwest/2026/03/06/860910.htm) on First Chicago
- [S18] [Western Reserve Group annual report](https://wrg-ins.com/AboutUs/annual-report-pdf)
- [S25] Insurance Journal, [policy retention, June 2025](https://www.insurancejournal.com/news/national/2025/06/16/827711.htm)
- Statutes:
  - [215 ILCS 5/13](https://www.ilga.gov/legislation/ilcs/documents/021500050K13.htm) (minimum capital and surplus)
  - [215 ILCS 5/409](https://www.ilga.gov/legislation/ilcs/documents/021500050K409.htm) (privilege tax)
  - [20 ILCS 4005/8](https://www.ilga.gov/legislation/ilcs/documents/002040050K8.htm) (theft prevention fee)
  - [735 ILCS 5/2-1116](https://www.ilga.gov/legislation/ilcs/documents/073500050K2-1116.htm) (modified comparative fault)
- Electric vehicles:
  - Experian vehicles-in-operation reports;
  - Kelley Blue Book / Cox Automotive quarterly EV sales reports;
  - Argonne National Laboratory light-duty electric drive sales.
- BLS, [Employee Tenure in 2024](https://www.bls.gov/news.release/tenure.nr0.htm)

[commit]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/commit/cdb508fe3c647d587440d960ddd498224aa23b98
[pr35]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/pull/35
[gl-dictionary]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/site/dictionary/claims_finance.toml#L244
[opening-config]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/config.py#L917-L926
[opening-ledger]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/ledger.py#L434-L439
[capital-needed]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/ledger.py#L288-L295
[ge-ratio]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/ledger.py#L168-L175
[ge-ledger]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/ledger.py#L491
[ge-validator]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/validate.py#L5253
[ev-affinity]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/population.py#L1045
[fault-config]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/config.py#L685-L693
[fault-truth]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/truth.py#L42-L50
[roster]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/payments.py#L155
[tax-ledger]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/ledger.py#L178-L183
[replacement]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/simulate.py#L1131-L1142
[reserve-judgment]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/claims.py#L664-L665
[attorney-check]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/validate.py#L3846
[unbooked]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/blob/cdb508f/autoins/simulate.py#L665-L694
