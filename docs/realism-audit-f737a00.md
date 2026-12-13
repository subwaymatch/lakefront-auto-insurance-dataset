# Lakefront auto insurance dataset realism audit

**Coding-agent handoff · December 13, 2026 · `main` at `f737a0008c1ce22d8b4b1b403e6ea8557351d727` · follow-up to PR #37**

This audit compares `main` at `f737a00` against Illinois statutory filings, Illinois Department of Insurance market-share reports, CCC Crash Course 2026 total-loss patterns, and carrier roadside assistance operations. Both audited builds (default seed `20250101` and seed `101`) reproduced their recorded content hashes and passed all 419 dataset checks.

Six realism gaps were identified in the audited build, and four latent edge cases surfaced while rebuilding and validating multiple seeds after the changes. All ten are addressed below. [Audited commit][commit]

## Findings and acceptance criteria

| # | Finding | Evidence at `f737a00` (default; seed 101) | After fix (default; seed 101) |
| --- | --- | --- | --- |
| 1 | Illinois' $4 motor vehicle insurance assessment (`20 ILCS 4005/8.6`) is omitted | Only the $1 theft-prevention fee (`20 ILCS 4005/8(d)`) was booked; premium taxes, licenses and fees were `0.56%–0.58%` of WP (`$1.33m` over 5 years), omitting `$119,000–$135,000/yr`. | `$5.00`/earned PD car-year (`$1 + $4`) accrued monthly, trued up at Dec 31, and reconciled/paid by Mar 31 from point-in-time earned PD exposure (`0.80%–0.91%` / `0.80%–0.92%` of WP; `$1.98m` / `$1.94m` over 5 years). |
| 2 | Privilege tax (`215 ILCS 5/409`) paid annually in March instead of quarterly installments | Every company clears Illinois' `$5,000` prior-year tax threshold, yet all tax payments posted in month `03` (`$313k` payable at year-end 2026). | Companies clearing `$5,000` prior-year privilege tax pay four quarterly estimated installments (Apr 15, Jun 15, Sep 15, Dec 15; Form PRT1) plus a March 15 true-up with overpayment carryforward; year-end 2026 payable is `$185k` / `$188k`. |
| 3 | Loss ratio comparison mixes expected accident-year losses with published calendar-year results | `validate.py` compared answer-key expected AY loss ratios against calendar-year Illinois DOI reports without showing Lakefront's statutory calendar-year ledger basis (`81.3%–82.9%` in 2023 vs `72.8%` Illinois). | Added `validate.calendar_year_loss_ratios` rebuilt from `gl_journal` (`$0.00` tie-out), split into Liability vs Physical Damage beside Illinois statewide results and mid-sized Illinois peer ranges; 2023→2025 improves `+20.2pt` (`82.5% → 62.3%`) / `+18.2pt` (`80.7% → 62.5%`). |
| 4 | Extract cutoff drops in-flight quotes with January 2027 proposed effective dates | New-quote volume fell from `55.5/day` (Dec 1–15) to `26.7/day` (Dec 16–31), ratio `0.48`, with `0` pending quotes. | Quotes arriving on/before Dec 31 with `proposed_effective_date` in `[2027-01-01, 2027-01-14]` stay in `quote` as `quote_status = "Pending"`; late-December volume ratio is `0.98` (`60.1 → 58.7/day`, `493` Pending) / `1.10` (`54.8 → 60.3/day`, `495` Pending). |
| 5 | Total-loss decisions over-total older, lower-value vehicles | 2024–2025 paid COLL+COMP (excl. glass) total-loss rate was `28.6%` (`58.8%` on age `13+`, `76.7%` of TLs on age `7+`, mean TL value `$10,329`) vs CCC's `22.1%–22.8%` of all appraisals (`72%` age `7+`, `45.3%` age `13+`). | Age- and value-scaled repair cost, peril repair elasticity across non-glass COMP perils, and value-dependent total-loss threshold (`0.83 → 0.73`) bring 2024–2025 TL rate to `24.5%` / `24.6%` (`44.3%` / `40.9%` on age `13+`, `72.8%` / `70.6%` age `7+` share, mean TL value `$11,401` / `$11,922`). |
| 6 | Roadside assistance timestamps are distorted by claims-office business-day intake | `45.7%` of vendor-paid weekend roadside incidents had `report_date > loss_date` vs `5.8%` on weekdays, distorting response metrics. | Added 44th table `roadside_dispatch` (`6,071` / `5,985` rows) with 24/7 `request_timestamp` and `dispatch_timestamp` (median lags `5m` and `11m`; weekend next-day dispatch `0.06%` / `0.11%` vs weekday `0.02%` / `0.02%`). |
| 7 | Warm-up physical-damage claim could exceed published `exposure.vehicle_value` (latent, found on rebuild) | `_warm_up` computed `ctx["acv"]` in late 2021 while the published exposure row used its 2022 `acv`; one 2021 glass claim paid `$2,595.61` against `$2,590` published value. | `_warm_up` now receives the exposure row's published `acv` (`autoins/simulate.py`). |
| 8 | Destroyed-car cancellation check swept in unrelated `Insured Deceased` cancellations (latent, found on rebuild) | `integrity_audit_v1115` matched any non-lapse cancellation on a 1-car policy with a write-off, falsely catching a natural-mortality `Insured Deceased` cancellation the day after a non-fatal crash. | Narrowed the destroyed-car cancellation match in `validate.py` to `change_reason == "Insured Request"`. |
| 9 | `_scheduled_at_renewal` mutated ownership on already-written-off vehicles (latent, found on rebuild) | A financed car written off before a renewal whose loan matured before the offer date and whose claim was reported after the offer date was overwritten to `Owned`, clearing `lienholder_vendor_id` despite paying the lender on the total loss. | Restricted `_scheduled_at_renewal` to active vehicles (`v["active"]`); `_as_booked` and `evaluate_offers` already apply `_contract_ended` and `_stepped_down` without mutating the lost vehicle's record. |
| 10 | Tax-and-fees foresight check misclassified an open supplement reopening past the 30-day window (latent, found on seed 101) | An open total-loss feature reopened in November 2026 for an ordinary supplement payable in January 2027 had a replacement car added 68 days after settlement (outside `215 ILCS 5/154.9`'s 30-day window). | Gated the foresight check in `validate.py` to paid `Tax and Fees` features and open features whose replacement falls within the 30-day statutory window (and is not owner-retained salvage). |

### 1. Book Illinois' $4 motor vehicle insurance assessment

**Evidence.** Under `20 ILCS 4005/8(d)` and `20 ILCS 4005/8.6` ([Illinois Motor Vehicle Insurance Fee form][il-fee-form]), Illinois auto insurers pay `$1` per earned physical-damage car-year to the Vehicle Hijacking and Motor Vehicle Theft Prevention and Insurance Verification Trust Fund **and** `$4` per earned physical-damage car-year for the motor vehicle insurance assessment (`$5.00` combined), filed and paid by March 31 on the prior calendar year's earned physical-damage exposure. At `f737a00`, `autoins/ledger.py` accrued only `$1` on month-end cars in force without a year-end true-up or March reconciliation to earned exposure, omitting `$119,000–$135,000` per year.

**Implementation.**
- Added `MOTOR_VEHICLE_FEE_PER_CAR_YEAR = 4.00` alongside `THEFT_FEE_PER_CAR_YEAR = 1.00` in `autoins/ledger.py`.
- Added point-in-time `ledger.earned_pd_car_years(T, day, year, as_of_day, companies)` reconstructing earned physical-damage car-years strictly from transactions and exposure rows booked on or before `as_of_day` (zero hindsight).
- Monthly accruals book `1/12 × $5.00` per in-force PD vehicle; December 31 books a year-end true-up to `earned_pd_car_years` as of December 31; March books the final filing true-up and payment as of the March filing date (last business day on or before March 31).
- `validate.py` independently recomputes `earned_pd_car_years_as_of` and ties every monthly accrual, year-end true-up, and March reconciliation/payment to `$0.01`.

### 2. Model quarterly Illinois privilege-tax payments

**Evidence.** Under `215 ILCS 5/409` ([Form PRT1][il-prt1]), any company whose prior-year Illinois privilege tax exceeded `$5,000` must remit four quarterly estimated installments (April 15, June 15, September 15, December 15, moved to the next business day) equal to one-quarter of the prior year's tax, followed by a March 15 final true-up (with any overpayment carried forward against subsequent installments). All three modeled companies clear `$5,000` on the full book, yet `f737a00` paid the full prior-year tax once each March.

**Implementation.**
- Added `ledger.privilege_tax_payments` implementing the `$5,000` threshold (`PRIVILEGE_TAX_ESTIMATE_THRESHOLD = 5_000.00`), quarterly installments (`PRIVILEGE_TAX_INSTALLMENT_DATES`), March 15 reconciliation (`PRIVILEGE_TAX_FINAL_DUE`), and overpayment carryforward.
- Small books or companies below `$5,000` prior-year tax continue paying annually on March 15.
- `validate.py` verifies exact payment timing and cash/tax-payable balances and checks that companies clearing `$5,000` pay in April, June, September, and December as well as March.

### 3. Compare loss ratios on the same reporting basis

**Evidence.** At `f737a00`, `validate.py` compared answer-key expected accident-year loss ratios against published calendar-year Illinois DOI market results ([2023 Illinois Market Share Report][il-mkt-report]). On the actual statutory calendar-year ledger basis, Lakefront's 2023 direct pure loss ratio was `81.3%–82.9%` versus `72.8%` statewide, while tracking the market's 2023→2025 improvement.

**Implementation.**
- Added `validate.calendar_year_loss_ratios`, reconstructing statutory calendar-year direct earned premium and direct incurred losses (paid net of salvage/subrogation + change in case reserves + change in bulk IBNR, excluding LAE) by `Liability` and `Physical Damage` from the subledgers and tying both to `gl_journal` to `$0.00`.
- Displays Lakefront alongside Illinois DOI statewide results and mid-sized Illinois peer ranges (`ILLINOIS_CY_LOSS_RATIO`, `ILLINOIS_PEER_CY_LOSS_RATIO`) without forcing Lakefront to match the statewide mean, while checking that Lakefront reflects the 2023→2025 market hardening (`>= 8pt` improvement).

### 4. Keep in-flight quotes at the extract cutoff

**Evidence.** At `f737a00`, `autoins/quotes.py` capped `proposed_effective_date` at the valuation date (`2026-12-31`), dropping shoppers arriving in late December for January 2027 coverage and cutting daily new quotes from `55.5/day` (Dec 1–15) to `26.7/day` (Dec 16–31).

**Implementation.**
- `autoins/population.py` (`shopper_day_weights`) and `autoins/quotes.py` now retain shoppers arriving on or before the valuation date whose `proposed_effective_date` falls in `[valuation + 1, valuation + 14]` with `quote_status = "Pending"`, `bound = "N"`, and blank `policy_id` (unless declined by underwriting on `quote_date`).
- Added `"Pending"` to `validate.QUOTE_STATUSES` and updated `scripts/readme_figures.py` to exclude pending quotes from resolved conversion denominators while reporting pending volume separately.
- `validate.integrity_audit_f737a00` checks pending quote invariants and holds the final-15-day to prior-15-day daily new-quote ratio in `[0.70, 1.35]` (`0.99` on default, `1.12` on seed 101).

### 5. Refine total-loss decisions by vehicle age and value

**Evidence.** At `f737a00`, 2024–2025 paid collision and comprehensive claims excluding glass had a `28.6%` total-loss rate (`58.8%` on cars 13+ years old; `76.7%` of total losses on cars 7+ years old; mean written-off value `$10,329`), versus roughly `22.1%–22.8%` of all CCC appraisals ([CCC Crash Course 2026][ccc-2026], where `72%` of total losses are on cars 7+ years old and `45.3%` of appraisals on 13+ year-old vehicles are total losses). Because CCC includes third-party and unpaid appraisals, paid first-party claims should run slightly higher while matching age gradients closely.

**Implementation.**
- Refined repair cost in `autoins/config.py` and `autoins/truth.py` by vehicle age (`REPAIR_AGE_KNOTS`, `REPAIR_AGE_FACTOR`) and actual cash value (`REPAIR_VALUE_REF`, `REPAIR_VALUE_EXPONENT`, `REPAIR_VALUE_RANGE`), added peril-specific repair elasticity across non-glass comprehensive perils (`COMP_REPAIR_EXPONENT`), and replaced the flat total-loss cutoff with a value-dependent threshold (`total_loss_threshold`: `0.83` for low-value vehicles down to `0.73` for high-value vehicles).
- Kept `truth.expected()` quadrature aligned with `truth.simulate()` (non-catastrophe A/E = `1.000` on default, `0.999` on seed 101; Triple-I like-for-like COLL severity `0.96`, COMP severity `1.09`).
- 2024–2025 paid COLL+COMP (excl. glass) total-loss rate drops from `28.6%` to `24.5%` (default) / `24.6%` (seed 101); age `13+` drops from `58.8%` to `44.3%` / `40.9%`; age `7+` share of total losses aligns to `72.8%` / `70.6%` (all-years `72.0%` / `72.5%` vs CCC's `72%`); mean written-off ACV rises to `$11,401` / `$11,922` (COLL total losses `$12,021`).

### 6. Record roadside dispatch separately from claims intake

**Evidence.** At `f737a00`, `45.7%` of vendor-paid weekend roadside incidents had `claim.report_date > claim.loss_date` versus `5.8%` on weekdays because weekend notices followed the claims-office business-day calendar rather than 24/7 roadside dispatch ([carrier example][allstate-roadside]).

**Implementation.**
- Added the 44th student table `roadside_dispatch` (`dispatch_id`, `claim_id`, `service_type`, `request_channel`, `request_timestamp`, `dispatch_timestamp`, `vendor_id`) in `autoins/payments.py`, `autoins/tables.py`, `autoins/schema.py`, and `autoins/identifiers.py`.
- Every vendor-dispatched `ROADSIDE` claim receives 24/7 `request_timestamp` and `dispatch_timestamp` within minutes of `claim.loss_time` (median request lag `5m`, median dispatch lag `11m`; weekend next-day dispatch `0.06%` / `0.11%` vs weekday `0.02%` / `0.02%`), while insured-reimbursed private tows have no dispatch row and `claim.report_date` keeps the business-day claims intake calendar.
- Updated `site/dictionary/claims_finance.toml`, `web/scripts/site_content.py`, `site/content/data-model.md`, and `site/content/get-the-data.md`.

## Build and regression evidence

Built with Python 3.12.16, NumPy 2.5.3, and pandas 3.0.5 over January 1, 2022 through December 31, 2026.

| Measure | Default seed `20250101` | Seed `101` |
| --- | ---: | ---: |
| Policies | 43,368 | 43,368 |
| Policy terms | 197,908 | 197,485 |
| Exposure rows | 456,290 | 453,774 |
| Claims including roadside | 30,400 | 30,166 |
| Claim features | 48,200 | 47,702 |
| Claim payments | 70,287 | 69,441 |
| Reserve transactions | 126,950 | 125,622 |
| Roadside dispatches | 6,071 | 5,985 |
| Quote versions (`Pending` quotes) | 166,817 (493) | 167,114 (495) |
| Billing invoices | 856,262 | 854,730 |
| GL journal lines | 8,159 | 8,154 |
| Claims staff | 37 | 38 |
| Content hash | `1dcc2c3fc3f630a9` | `bb46deb4c46fe0fa` |
| Operating-table hash | `289d3bae304f7558` | `ac57e08ac931eeec` |
| Answer-key hash | `4690ed8548b37520` | `ca9f5fd3eadf15d6` |
| Validator | 431 passed, 0 warnings | 431 passed, 0 warnings |

[commit]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/commit/f737a0008c1ce22d8b4b1b403e6ea8557351d727
[il-fee-form]: https://idoi.illinois.gov/content/dam/soi/en/web/insurance/companies/documents/25-motor-vehicle-insurance-fee-formfy2023.pdf
[il-prt1]: https://idoi.illinois.gov/content/dam/soi/en/web/insurance/companies/documents/26-prt1-2025-b-est-tax-updated-2.pdf
[il-mkt-report]: https://idoi.illinois.gov/content/dam/soi/en/web/insurance/reports/reports/2023-pc-ms-report-final.pdf
[ccc-2026]: https://www.cccis.com/reports/crash-course-2026
[allstate-roadside]: https://www.allstate.com/roadside-assistance
