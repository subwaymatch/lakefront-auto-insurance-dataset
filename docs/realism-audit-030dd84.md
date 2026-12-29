# Lakefront auto insurance dataset realism audit

**Coding-agent handoff · December 29, 2026 · `main` at `030dd84` · follow-up to PR #44**

This audit rebuilt `main` at `030dd84` (immediately after PR #44) for both the default seed (`20250101`, reproducing its recorded content hash `947608e5031080fb`) and seed `101` (`0836a73957aa3020`), and audited cross-table operational, statutory, demographic, and financial realism across all 44 operating tables and 9 answer-key tables. Every candidate anomaly was checked against primary statutes (Illinois Compiled Statutes and Illinois Administrative Code), public data (FRED `TB3MS`, CDC NCHS mortality, US Census ACS, Experian automotive finance, Illinois Secretary of State vehicle plate rules, NHTSA/CDC pedestrian trauma distributions), and cross-table join invariants.

The audit identified **ten multi-domain findings** spanning roadside dispatch, telematics, injury and litigation handling, SIU workflows, medical/vendor/claimant coherence, total-loss tax reimbursement and total theft timelines, billing mechanics, Illinois vehicle identifiers and general ledger sequencing, vehicle acquisition/demographics/leasing/EV parking, and monthly Treasury cash yields. All ten are fixed. Six-seed verification (`20250101`, `101`, `7`, `11`, `23`, `42`) then turned up **one latent generator hindsight fault** and **two latent validator edge cases** that a sound book can hit; those three are fixed too. [Audited commit][commit]

## Findings and acceptance criteria

| # | Finding | Evidence at `030dd84` (default; seed 101) | After fix (default; seed 101) |
| --- | --- | --- | --- |
| 1 | Electric vehicles run out of gas, cars in repair shops call roadside, and 70-year-olds book roadside by app like 20-year-olds | EV `Fuel Delivery` dispatches: `5/54` / `4/78`. Roadside calls while car is in shop for paid repair: `3` / `6`. `Mobile App` request share `<35` vs `70+`: `56.6% vs 54.3%` / `52.1% vs 54.6%`; `2022→2026`: `55.6%→55.7%` / `55.2%→51.4%`. | EV `Fuel Delivery`: `0/70` / `0/60`. Roadside calls during paid repair: `0` / `0`. `Mobile App` `<35` vs `70+`: `71.8% vs 22.5%` / `68.6% vs 18.6%`; `2022→2026`: `44.2%→53.5%` / `43.9%→51.2%`. |
| 2 | Seniors speed more on telematics and totaled owner-retained cars keep emitting trips | Speeding `50–64` vs `75+`: `1.72% vs 2.10%` / `1.73% vs 2.23%`; accel `0.52 vs 0.61` / `0.51 vs 0.64`; M/F speeding `1.75%/1.76%` / `1.78%/1.73%`. Salvage-term score overlaps: `32/162` / `27/156`. | Speeding `50–64` vs `75+`: `1.52% vs 0.89%` / `1.52% vs 0.90%`; accel `0.45 vs 0.29` / `0.45 vs 0.29`; M/F `2.12%/1.61%` / `2.09%/1.60%`. Salvage-term overlaps: `0/177` / `0/163`. |
| 3 | Injury settlements precede lawyers, pile up at 1 day, and litigated legal bills are identical | Final loss payment before `attorney_date`: `17` / `12`. Non-litigated 1-day close-minus-attorney pile-up: `5.14%` / `5.24%`. Closed suits with 3 identical 25/35/40% bills: `100.0%` / `100.0%` (1st-bill std `0.000`). Mid-suit non-Close Expense reserve drops to $0: `89` / `90`. | Final payment before `attorney_date`: `0` / `0`. 1-day pile-up: `0.00%` / `0.00%`. 3-bill closed suits: `14.4%` / `15.0%` (bill-count/duration *r* = `0.98` / `0.97`, 1st-bill std `0.289` / `0.311`). Mid-suit $0 Expense reserves: `0` / `0`. |
| 4 | SIU pays claims mid-investigation and ignores fire and early-inception red flags | Post-referral loss payments before SIU `closed_date`: `243/388` / `243/417`. Referral rates: `FIRE` `0.0%` / `1.6%`, first-30-day (`Early Inception`) `0.9%` / `2.8%` vs baseline `1.4%` / `1.5%`. | Post-referral loss payments before SIU close: `0/535` / `0/454`. Referral rates: `FIRE` `10.8%` / `8.5%`, `Early Inception` `8.2%` / `9.0%` vs baseline `1.8%` / `1.6%`. |
| 5 | Struck pedestrians suffer seat-belt injuries, fatal medical bills go to chiropractors, and third-party claims lose coherence | `AF_PED` seat-belt/dashboard codes: `3/67` / `6/86` (lower/head `26.9%` vs whiplash `41.8%` / `37.2%` vs `30.2%`). `Hospital/ER` vendors: `0` / `0` (fatal MED to chiro/PT `15/28` / `0/21`). `AF_SV` PD/BI claimant merges: `29` / `31`. 3P PD body shop median dist (>10 mi) claimant vs insured: `17.0 vs 8.7 mi` / `16.8 vs 8.1 mi`. Multi-BI same firm: `0.0%` / `0.0%`. MED+UM missing MED attorney: `9/9` / `9/10`. | `AF_PED` seat-belt/dash: `0/85` / `0/89` (lower/head `85.9%` vs whiplash `3.5%` / `84.3%` vs `3.4%`). `Hospital/ER` MED payments: `59` / `72` (fatal MED to chiro/PT `0/41` / `0/17`). `AF_SV` merges: `0` / `0`. 3P PD median dist claimant vs insured: `7.6 vs 18.7 mi` / `7.2 vs 19.4 mi`. Multi-BI same firm: `66.7%` / `65.7%`. MED+UM missing MED attorney: `0/14` / `0/13`. |
| 6 | Total-loss sales tax ignores the replacement-value cap and total thefts follow collision timelines | `Tax and Fees` max excess over `min(old, new)` statutory cap: `$1,444.98` / `$863.42` (`base/min` `0.601..12.324` / `0.600..15.221`). `THEFT_TOTAL` TL valuation median `10.0d` / `9.0d` (`123`/`123` outside 10–18 bday window); recovered repair median close `47.0d` / `46.0d`; recovered total-theft salvage `$0` / `$0`. | `Tax and Fees` max excess: `$0.36` / `$0.37` (`base/min` `0.997..1.101` / `0.997..1.117`). `THEFT_TOTAL` TL valuation median `21.0d` / `21.0d` (`0`/`0` outside window); recovered repair close `20.0d` / `18.0d`; recovered total-theft salvage `$70,706` / `$92,172`. |
| 7 | Non-EFT bills pay the day before due, mailed checks arrive instantaneously, and late fees/estate payments drift | Non-EFT `diff_due` (`-1` vs `0`): `15,672 vs 80` / `15,943 vs 82`. Fast `<3d` billed checks: `4,558` / `4,432`. Open past-due bills missing $10 fee: `35/35` / `43/43`. Post-death non-Check receipts: `22/29` / `27/30`. Reinstated lapse-due late fees: `203/541` / `213/584`. | Non-EFT `diff_due` (`-1` vs `0`): `20,264 vs 34,261` / `20,306 vs 34,820`. Fast `<3d` billed checks: `0` / `0`. Open past-due missing $10 fee: `0/39` / `0/42`. Post-death non-Check: `0/38` / `0/32`. Reinstated lapse-due late fees: `0/551` / `0/569`. |
| 8 | Illinois plates ignore EV and pickup classes and use I/O, VIN WMIs collide, and GL line IDs jump | EV `EL` plates: `0.0%` / `0.0%`; Pickup Class `B`: `0.0%` / `0.0%`; plates with `I`/`O`: `9,864` / `9,687`. VIN WMI make collisions: `2` / `2`. Non-consecutive GL `journal_line_id` entries: `529` / `502`. | EV `EL`: `100.0%` / `100.0%`; Pickup `B`: `100.0%` / `100.0%`; plates with `I`/`O`: `0` / `0`. WMI collisions: `0` / `0`. Non-consecutive GL entries: `0` / `0`. |
| 9 | Vehicle acquisition, mileage, demographics, leasing, and EV parking contradict public patterns | Pre-2022 owned Oct 1–2: `7.07%` / `6.67%`. Ineligible Business (`<21`/good student): `334` / `348`. Business vs Commute true miles: `12,734 vs 14,707` / `12,727 vs 14,667`. Address Change Commute: `33.5%→24.0%` / `33.1%→23.9%`. Deaths `<65` vs `65–74`: `12 vs 397` / `8 vs 398`. Divorce `<45` vs `60+`: `3.06% vs 3.43%` / `3.01% vs 2.81%`. Leased `Sold`: `162` / `171`. EV vs Gas street parking: `19.5% vs 19.6%` / `19.3% vs 20.3%`. New-car lease EV/Lux/Eco & Prime/Subprime: `20.4%/21.1%/20.7%; 22.0%/21.9%` / `22.8%/22.5%/21.0%; 22.2%/21.3%`. | Pre-2022 Oct 1–2: `0.52%` / `0.63%`. Ineligible Business: `0` / `0`. Business vs Commute miles: `17,474 vs 14,601` / `17,277 vs 14,668`. Address Change Commute: `34.2%→34.4%` / `33.9%→33.4%`. Deaths `<65` vs `65–74`: `543 vs 424` / `525 vs 387`. Divorce `<45` vs `60+`: `4.13% vs 0.88%` / `4.72% vs 0.71%`. Leased `Sold`: `0` / `0`. EV vs Gas street: `3.3% vs 20.2%` / `3.6% vs 20.3%`. New-car lease EV/Lux/Eco & Prime/Subprime: `34.7%/32.1%/15.3%; 25.7%/3.6%` / `37.6%/32.7%/15.2%; 25.7%/5.0%`. |
| 10 | Cash investment yield jumps 200 bp overnight on January 1, 2023 | Annualized cash yield flat at `2.00%` all of 2022, stepping `+2.00 pp` overnight on Jan 1, 2023 to `4.00%`. | Smooth monthly `TB3MS × 85%` ramp: `0.13%` (Jan 2022) → `3.61%` (Dec 2022) → `3.86%` (Jan 2023); max month-to-month step `0.63 pp`. |
| 11 | Replacement ACV in `reconcile_tax_fees` reads end-of-run mutated odometer (latent, seed 42) | Seed 42 claim `172510`: replacement vehicle's later mileage redraw mutated `odo_at`, pulling `base/min(old,new)` down to `0.931`. | Passes immutable inception `st.v["odo0"]` on `st.v["added_day"]`: `base/min(old,new)` is `0.997..1.117` across all seeds. |
| 12 | UIM per-person reserve check double-counts same-day payments (latent check, seed 11) | Seed 11 features `289926` and `332438`: pre-payment reserve row (`Initial Reserve`/`Reserve Review`/`Reopen`) summed `payment_date <= d` including same-day settlement. | Sums `< d` for pre-payment reserve rows and `<= d` for `Payment`/`Close`; all six seeds pass. |
| 13 | Voided renewal-offer vehicle check misses co-policy removal held for late write-off (latent check, seed 42) | Seed 42 policy `224353` (`offer 2474085`): co-policy vehicle `698242` had its removal endorsement held until a late hail write-off report (`rating_date > offer_date`). | Includes co-policy vehicles whose final exposure `rating_date > offer_date` on voided renewal terms; all six seeds pass. |

### 1. Stop dispatching fuel trucks to electric vehicles, suppress in-shop roadside calls, and model app adoption

**Evidence.** Electric vehicles have no fuel tank, yet 5 of 54 EV roadside dispatches on the default seed (4 of 78 on seed 101) were `Fuel Delivery`. Three cars on default (6 on seed 101) also triggered a `ROADSIDE` call while sitting in a repair shop during a paid collision/comprehensive repair. Meanwhile, `roadside_dispatch.request_channel` assigned `Mobile App` at a flat ~55% regardless of driver age (`56.6%` under 35 vs `54.3%` at 70+) or year (`55.6%` in 2022 vs `55.7%` in 2026).

**Implementation.**
- In `autoins/claims.py` (`_roadside_dispatch_detail`), battery electric vehicles (`fuel_type == "Electric"`) shift the `Fuel Delivery` service weight onto `Tow` (keeping total roadside volume unchanged while producing zero EV fuel deliveries).
- `OFF_ROAD_PERILS` in `autoins/config.py` (and `OFF_ROAD_CAUSES` in `validate.py`) now includes `ROADSIDE`, preventing roadside dispatches while a vehicle is off the road in a body shop.
- `ROADSIDE_APP_AGE_FACTOR` and `ROADSIDE_APP_YEAR_TREND` in `autoins/config.py` (ASSUMED) make `Mobile App` adoption decline steeply with driver age (`71.8%` under 35 vs `22.5%` at 70+ on default) and grow steadily from 2022 (`44.2%`) to 2026 (`53.5%`), keeping the overall channel balance near historical averages.

### 2. Keep senior speeding curves realistic and silence telematics on owner-retained salvage

**Evidence.** Prior audit PR #44 gave telematics phone handling and night driving age-declining curves, but `speeding_pct` and `rapid_accel_per_100mi` still followed overall driver crash propensity, which curves upward past age 70. As a result, drivers aged 75+ sped *more* than 50–64-year-olds (`2.10%` vs `1.72%`), accelerated more sharply (`0.61` vs `0.52`), and men and women sped identically (`1.75%` vs `1.76%`). Separately, owner-retained salvage vehicles kept emitting `telematics_score` periods after their total loss while off-road awaiting salvage rebuild (`32/162` salvage terms on default, `27/156` on seed 101).

**Implementation.**
- `autoins/telematics.py` (`by_driver`) adds age-declining curves (`SPEEDING_AGE_FACTOR`, `ACCEL_AGE_FACTOR`, ASSUMED) and an adult male speeding multiplier (`SPEEDING_MALE_FACTOR`, ASSUMED) normalized to keep aggregate score distributions and telematics discount cost unchanged.
- `autoins/telematics.py` and `autoins/simulate.py` stop generating `telematics_score` windows once a vehicle is owner-retained salvage (after `total_loss_date`, respecting point-in-time knowledge; the car retains only its participation discount if kept on the policy without physical damage cover).

### 3. Align represented injury timelines, negotiation windows, and defense legal billing

**Evidence.** Four separate defects surfaced in injury and litigation handling:
1. Seventeen represented injury features (12 on seed 101) paid their final settlement *before* `attorney_date`.
2. Non-litigated represented claims piled up with `close_date - attorney_date == 1` day (`5.14%` on default, `5.24%` on seed 101) because attorney dates were clamped against an already-drawn close date.
3. Every closed lawsuit (`100.0%` on both seeds) had exactly three defense legal bills at deterministic `25% / 35% / 40%` shares of total defense cost (`r = nan` between bill count and suit duration; first-bill share standard deviation `0.000`).
4. Eighty-nine litigated claims (`90` on seed 101) saw their non-Close Expense reserve fall to `$0` mid-suit after an interim defense bill exhausted the case expense estimate.

**Implementation.**
- `autoins/claims.py` (`_injury_detail`) ensures non-advance loss payments occur on or after `attorney_date`, gives non-litigated represented claims a bounded negotiation window (`ATTORNEY_TO_CLOSE_MIN`/`ATTORNEY_TO_CLOSE_MAX`, ASSUMED) rather than clamping to `close - 1`, and preserves the Illinois 2-year statute of limitations (`735 ILCS 5/13-202`) for unsued BI claims.
- `autoins/claims.py` (`_defense_bills`) replaces the 3-bill 25/35/40 split with stochastic quarterly defense billing (`DEFENSE_BILL_DAYS = (65, 115)`, lognormal bill sizes reconciled to total DCC) so bill count scales with suit duration (`r = 0.98` default, `0.97` seed 101).
- `autoins/claims.py` (`_expense_reserves`) runs 180-day litigated expense reserve reviews and enforces a `$500` floor (`MIN_EXPENSE_RESERVE`) on open lawsuits until close, eliminating mid-suit `$0` drops while staying strictly hindsight-free.

### 4. Hold post-referral loss payments during SIU review and target genuine fraud indicators

**Evidence.** On `030dd84`, 243 of 388 post-referral loss payments on SIU-referred claims (243 of 417 on seed 101) were issued *before* `siu_referral.closed_date`, violating standard claim-hold controls. Moreover, `FIRE` claims (`0.0%` default, `1.6%` seed 101) and first-30-day (`Early Inception`) claims (`0.9%` / `2.8%`) were referred no more often than routine claims (`1.4%` / `1.5%`).

**Implementation.**
- `autoins/claim_files.py` and `autoins/claims.py` hold post-referral indemnity payments (loss payments other than prior advances or emergency tows/rentals) until on or after `siu_referral.closed_date`, keeping SIU closure strictly hindsight-free and within the 180-day operational window.
- `autoins/claim_files.py` adds explicit referral probability bumps for `FIRE` claims (`+0.11`, ASSUMED) and claims occurring within 30 days of policy inception (`+0.06`, ASSUMED), lifting referral rates to `10.8%` / `8.5%` for fire and `8.2%` / `9.0%` for early inception while keeping total referrals near ~1.2% of non-roadside claims.

### 5. Fix pedestrian trauma coding, hospital vendors, and third-party claim coherence

**Evidence.** Six cross-table defects appeared in medical, vendor, and third-party claimant records:
1. Struck pedestrians (`AF_PED`) were drawn from the occupant injury table, giving 3/67 (6/86 on seed 101) seat-belt or dashboard contusions and 41.8% whiplash vs only 26.9% lower-extremity/head trauma — the inverse of NHTSA/CDC pedestrian trauma patterns [NHTSA][nhtsa_ped].
2. `vendor` had zero hospitals or emergency departments (`Hospital/ER`), so fatal and severe trauma medical bills went to outpatient chiropractic or physical therapy clinics (`15/28` fatal MED payments on default).
3. In 29 single-vehicle crashes (`AF_SV`, 31 on seed 101) that had both a PD fixed-object owner and an injured BI passenger, both features shared the same `claimant_id`, merging a property owner with a vehicle occupant.
4. Third-party PD body shops were picked near the *insured's* ZIP instead of the *claimant's* ZIP (among pairs >10 miles apart, median distance to claimant was `17.0 mi` vs `8.7 mi` to insured).
5. In multi-claimant BI crashes, co-claimants never shared an attorney firm (`0.0%` on both seeds).
6. When an insured had both a represented UM claim and a MED feature on the same crash, `MED` lacked the attorney link (`9/9` default, `9/10` seed 101).

**Implementation.**
- `autoins/claims.py` and `autoins/claim_files.py` add a pedestrian-specific ICD-10-CM trauma mix (`PED_INJURY_WEIGHTS`, dominated by lower-extremity fractures, head/brain trauma, pelvis, and rib/thorax injuries, with zero seat-belt/dashboard codes).
- `autoins/payments.py` adds 30 regional `Hospital/ER` vendors across the seven Chicago counties (expanding `vendor` from 685 to 715 rows) and routes fatal and severe trauma MED provider payments to hospitals/ERs rather than chiropractors/PT.
- `autoins/claim_files.py` keeps `AF_SV` PD property owners distinct from BI passenger claimants, introduces correlated counsel retention (`rho = 0.65`, 70% same plaintiff firm, ASSUMED) for multi-BI co-claimants, and links shared counsel across MED and UM features for the same insured claimant.
- `autoins/payments.py` selects third-party PD body shops near the claimant's ZIP code (`claimant.zip_code`), reversing the median distance (>10 mi pairs) to `7.6 mi` from claimant vs `18.7 mi` from insured.

### 6. Cap total-loss tax reimbursement at replacement value and model total-theft timelines

**Evidence.** Under Illinois law (`215 ILCS 5/154.9`; `50 Ill. Adm. Code 919.80(c)`), an insurer reimbursing sales tax on a replaced total loss caps the taxable base at the *lesser* of the totaled vehicle's actual cash value and the replacement vehicle's purchase price [215 ILCS 5/154.9][il_tax]. On `030dd84`, `Tax and Fees` always taxed the totaled vehicle's ACV even when the insured bought a much cheaper replacement (exceeding the statutory cap by up to `$1,444.98` default / `$863.42` seed 101, with `base/min(old,new)` up to `12.3x` / `15.2x`). Meanwhile, `THEFT_TOTAL` claims used collision timing: unrecovered total thefts were valued in a median `10.0` calendar days instead of waiting through an investigation/recovery window (`123/123` outside 10–18 business days), recovered repairable thefts waited a median `47.0` days to close, and stripped recovered total thefts produced `$0` salvage.

**Implementation.**
- `autoins/simulate.py` (`reconcile_tax_fees`) looks up the replacement vehicle's inception ACV at replacement (see Latent Fault #11) and caps the `Tax and Fees` sales-tax base at `min(totaled_acv, replacement_acv)` using the exposure's county tax rate (`exposure.location_id`) plus `$190` title/transfer fees (`site/content/illinois.md` also corrects the UMPD citation to `215 ILCS 5/143a-2(7)` [215 ILCS 5/143a-2][il_umpd]).
- `autoins/claims.py` adds a dedicated `THEFT_VALUATION_BUSINESS_DAYS = (10, 18)` (ASSUMED) desk-valuation window for unrecovered total thefts, closes recovered repairable thefts on standard repair timelines (median `20.0d` / `18.0d`), and lets recovered stripped total thefts generate auction salvage (`$70,706` default / `$92,172` seed 101).

### 7. Fix billing receipt timing, check mail transit, open late fees, estate checks, and reinstatement waivers

**Evidence.** Five billing anomalies appeared across `billing_invoice` and `billing_receipt`:
1. Non-EFT on-time receipts peaked at `due_date - 1` (`15,672` rows) with almost none on `due_date` itself (`80` rows), an off-by-one boundary artifact.
2. `4,558` paper checks (`4,432` on seed 101) posted on billed invoices within 0–2 days of `issue_date` (physically impossible for mailed checks).
3. All `35` open past-due bills at valuation (`43` on seed 101) were missing their `$10` late fee because late fees were only added when payment cleared.
4. `22` of `29` receipts (`27/30` on seed 101) posted after an `Insured Deceased` cancellation arrived by EFT or card instead of an estate check.
5. `203` of `541` reinstated invoices (`213/584` on seed 101) whose due date fell during the lapse still carried an extra `$10` late fee despite reinstatement terms.

**Implementation.**
- `autoins/billing.py` fixes the non-EFT receipt date distribution so payments peak on `due_date` (`34,261` on due date vs `20,264` one day prior), enforces a `>= 3` calendar-day mail-transit floor on billed `Check` receipts (respecting `mail_floor` on post-death checks too), accrues `$10` late fees (or `$25` returned-payment fees) on open past-due invoices as of the valuation date, routes post-death payments on `Insured Deceased` policies through estate `Check` receipts, and waives duplicate late fees on reinstated bills whose due date fell inside the lapse window.

### 8. Match Illinois license plate classes, deduplicate synthetic VIN WMIs, and sequence GL line IDs

**Evidence.** Under Illinois law (`625 ILCS 5/3-805`, `625 ILCS 5/3-815`), battery electric vehicles carry `EL`-suffix plates, pickup trucks carry Class `B` plates, and Illinois Secretary of State passenger plate series omit `I`, `O`, and `Q` [IL SOS][il_sos]. On `030dd84`, 0% of EVs had `EL` plates, 0% of pickups had `B` plates, and `9,864` plates (`9,687` seed 101) contained `I` or `O`. In `vehicle_model_year`, two pairs of distinct makes collided on the same synthetic 3-character VIN WMI prefix (`2` collisions on both seeds). In `gl_journal`, `529` journal entries (`502` seed 101) had non-consecutive `journal_line_id` gaps inside the same `journal_id`.

**Implementation.**
- `autoins/identifiers.py` formats Illinois plates by vehicle class: `EL` plates for `fuel_type == "Electric"`, Class `B` plates for `body_style == "Pickup"`, and standard passenger letters drawn strictly from the Illinois SOS alphabet excluding `I`, `O`, and `Q`.
- `autoins/identifiers.py` and `autoins/refdata.py` assign every distinct make a deterministic, collision-free synthetic WMI prefix (`0` collisions).
- `autoins/ledger.py` sorts journal lines by `(accounting_date, journal_id, line_order)` before assigning `journal_line_id`, ensuring contiguous line IDs within every journal entry (`0` gaps).

### 9. Align vehicle acquisition, business use, demographics, leasing, and EV parking

**Evidence.** Eight policy and underwriting distributions diverged sharply from public benchmarks:
1. Pre-2022 owned vehicle `added_date` piled up on October 1–2 (`7.07%` of all pre-2022 owned cars on two days) due to a fixed seasonal clamp.
2. `334` exposure rows (`348` seed 101) assigned `Business` use to drivers under 21 or flagged `good_student = 'Y'`, and `Business` vehicles averaged *fewer* true annual miles than `Commute` vehicles (`12,734` vs `14,707`).
3. After an `Address Change` endorsement, `Commute` use dropped from `33.5%` to `24.0%` because redrawing use forgot the prior use distribution.
4. Adult mortality cut off below age 65 (`12` deaths under 65 vs `397` aged 65–74), contradicting CDC NCHS adult mortality rates [CDC][cdc_mort].
5. Divorce rates were flat-to-rising with age (`3.06%` under 45 vs `3.43%` at 60+), opposite US Census ACS patterns where divorce declines steeply past 50 [Census ACS][acs_div].
6. `162` leased vehicles (`171` seed 101) left the policy with `removal_reason = 'Sold'`, even though a lessee cannot sell a leased car without first buying out the lease.
7. EVs parked on the street at the same rate as gas vehicles (`19.5%` vs `19.6%`), ignoring home-charging garage/driveway selection.
8. New-car leasing was flat across body/fuel types (`20.4%` EV, `21.1%` luxury, `20.7%` economy) and credit tiers (`22.0%` prime vs `21.9%` subprime), whereas Experian automotive finance data shows much higher leasing on EVs and luxury vehicles and near-zero subprime leasing [Experian][experian].

**Implementation.**
- `autoins/population.py` smooths pre-2022 acquisition dates (`0.52%` on Oct 1–2), restricts `Business` use to drivers aged 21+ without `good_student` (`0` ineligible) with an explicit mileage lift (`Business` true miles `17,474` vs `Commute` `14,601`), preserves `Commute` share across `Address Change` endorsements (`34.2%→34.4%`), extends CDC age-specific mortality down to age 16 (`543` deaths `<65` vs `424` aged `65–74`), adds `DIVORCE_AGE_FACTOR` so divorce falls with age (`4.13%` `<45` vs `0.88%` `60+`), routes leased-vehicle exits to `Lease Returned` or lease buyout (`0` leased `Sold`), shifts EV parking strongly toward garage/driveway (`3.3%` street vs `20.2%` gas), and tilts new-car leasing toward EVs (`34.7%`), luxury (`32.1%`), and prime credit (`25.7%` vs `3.6%` subprime) while keeping the overall new-car lease share near Experian's benchmark (`NEW_PURCHASE["lease"] = 0.155`, `LEASE_TILT_NORM = 0.86`).

### 10. Track monthly 3-Month Treasury yields for cash investment income

**Evidence.** Cash and short-term investment income in `gl_journal` earned a flat `2.00%` annualized yield throughout all 12 months of 2022 and jumped overnight by `+2.00` percentage points on January 1, 2023 to `4.00%`. In reality, the Federal Reserve lifted the 3-month Treasury bill rate (`TB3MS`) steadily across 2022 from `0.15%` in January to `4.25%` in December [FRED TB3MS][fred_tb3ms].

**Implementation.**
- `autoins/config.py` (`MONTHLY_CASH_YIELD`) and `autoins/ledger.py` replace the flat annual step function with monthly `TB3MS × 85%` (2022–2026), yielding a smooth ramp from `0.13%` (Jan 2022) through `3.61%` (Dec 2022) to `3.86%` (Jan 2023) with a maximum month-to-month change of `0.63` percentage points.

### 11 to 13. Three faults six-seed verification turned up

- **Hindsight odometer mutation in `reconcile_tax_fees`** (`autoins/simulate.py`, caught on seed `42` claim `172510`). `reconcile_tax_fees` called `truth.car_value(st.v, ...)` after the five-year simulation finished, when `st.v["odo_at"]` and `st.v["odo_day"]` had already been mutated by subsequent annual mileage redraws (`_redraw_mileage`), depressing one replacement vehicle's appraised ACV so `base/min(old,new)` fell to `0.931`. Passing each replacement vehicle's immutable inception odometer `st.v["odo0"]` on `st.v["added_day"]` eliminates the hindsight dependency and tightens `base/min(old,new)` to `0.997..1.117` across all seeds.
- **Same-day payment double-counting in UIM reserve check** (`validate.py` `integrity_audit_a43648e_claims`, caught on seed `11` features `289926` and `332438`). The per-person UIM reserve-cap check summed all payments with `payment_date <= d` against every reserve transaction on day `d`, double-counting same-day settlements against pre-payment `Initial Reserve`, `Reserve Review`, and `Reopen` rows. Summing strictly prior payments (`< d`) for pre-payment rows and `<= d` for `Payment`/`Close` rows aligns the check with ledger sequencing.
- **Co-policy late-write-off removal in voided renewal-offer check** (`validate.py` `integrity_renewals`, caught on seed `42` policy `224353`, offer `2474085`). When a voided renewal term had a second vehicle whose removal endorsement was held until a late write-off report (`rating_date > offer_date`), counting only vehicles in `writeoff_known` under-counted the offer-date vehicles. Taking `max(writeoff_known.known, last_exposure.rating_date)` on voided terms matches the insurer's exact offer-date view.

## Build and regression evidence

Six full builds with the final code: the default seed (`20250101`), `101`, `7`, `11`, `23`, and `42`, each of 43,368 policies to 31 December 2026. **All six pass all 516 validation checks with zero failures and zero warnings**, every calibration band included. A second build of the default seed is bit-for-bit identical across all 53 CSV files (`0` byte differences).

| | Default: before | Default: after | Seed 101: before | Seed 101: after |
|---|--:|--:|--:|--:|
| Policy terms | 196,716 | 196,594 | 196,876 | 196,719 |
| Drivers | 77,483 | 77,405 | 77,323 | 77,257 |
| Insured vehicles | 108,891 | 108,823 | 109,001 | 108,668 |
| Exposure rows | 453,505 | 454,655 | 451,308 | 450,905 |
| Claims | 30,350 | 30,581 | 30,273 | 30,216 |
| Claim features | 48,860 | 49,160 | 47,944 | 48,233 |
| Payments | 71,162 | 72,554 | 69,851 | 70,497 |
| Reserve transactions | 128,601 | 130,737 | 125,636 | 127,117 |
| Claimants | 9,150 | 9,058 | 8,676 | 8,913 |
| Driver incidents | 40,600 | 40,707 | 40,289 | 40,187 |
| Invoices | 852,021 | 850,998 | 852,997 | 847,267 |
| Receipts | 866,251 | 865,180 | 867,220 | 860,814 |
| Customer contacts | 393,111 | 393,969 | 393,647 | 392,718 |
| General ledger lines | 8,165 | 8,148 | 8,143 | 8,107 |
| Claims staff | 40 | 40 | 38 | 38 |
| SIU referrals | 266 | 382 | 292 | 345 |
| Roadside dispatches | 5,871 | 5,802 | 5,943 | 5,922 |
| Vendors | 685 | 715 | 685 | 715 |
| Overall loss ratio | 72.7% | 69.0% | 70.1% | 71.1% |
| Non-catastrophe losses against expected | 1.024 | 0.974 | 0.987 | 1.004 |
| Validation checks passed | 482 of 482 | 516 of 516 | 482 of 482 | 516 of 516 |
| Content hash | `947608e5031080fb` | `73bca2455acfa3cd` | `0836a73957aa3020` | `aaf1f009d2be8315` |
| Operating-table hash | `7b27545964226b5c` | `624208ab4ff3a69f` | `99686b4ed371e4f6` | `32f786de5bb8c28f` |
| Answer-key hash | `070298bb9171efbc` | `41ea9525707690cd` | `9910b423f109523d` | `2f8f558ddc70c521` |

Six-seed summary with the final code:

| Seed | Content hash | Operating-table hash | Answer-key hash | Overall LR | Non-cat A/E | Checks |
|---|---|---|---|--:|--:|---|
| `20250101` (default) | `73bca2455acfa3cd` | `624208ab4ff3a69f` | `41ea9525707690cd` | 69.0% | 0.974 | 516/516 (0 warn) |
| `101` | `aaf1f009d2be8315` | `32f786de5bb8c28f` | `2f8f558ddc70c521` | 71.1% | 1.004 | 516/516 (0 warn) |
| `7` | `056d4ff4de2fcbf7` | `b740cf186fb61d6b` | `8727f7718505dbed` | 68.8% | 0.969 | 516/516 (0 warn) |
| `11` | `04c2566a32fbcd8f` | `8412a0e62498998c` | `4f20dd9891b57705` | 70.2% | 0.984 | 516/516 (0 warn) |
| `23` | `cd3d0b7d66950833` | `01f580d3bd011cad` | `9daa810f73bc9f8f` | 68.6% | 0.968 | 516/516 (0 warn) |
| `42` | `4bfd26aec19a9d93` | `b9a7ebaaf6b3557d` | `a83837df69afc4db` | 69.3% | 0.981 | 516/516 (0 warn) |

Across all six seeds, non-catastrophe losses average **0.980** of the answer key's expected losses (standard error **0.005**). On the 5-seed spread check (`scripts/seed_spread.py` across seeds `20250101`, `7`, `11`, `23`, `42`), all **83 of 83** calibration bands pass 5 of 5 with 0 integrity failures. The default run's loss ratio moved from `72.7%` to `69.0%` primarily from seed draw luck (non-cat A/E moved from `1.024` to `0.974`; expected loss ratios stayed within ~0.3 points by year).

The validator adds **34 new checks** in `integrity_audit_030dd84` and tightens **5 existing checks** (total-loss theft valuation window, single-vehicle PD/BI claimant split, off-road shop-repair check including `ROADSIDE`, Illinois plate classes, and monthly Treasury yield smoothness), bringing the suite from 482 to 516 checks. On `main`'s baseline builds (`030dd84`, default and seed 101), **all 39 of those checks fail on both builds while the remaining 477 pass**, confirming exact detection of every audited issue.

The unit test suite passes across all 27 `tests/test_*.py` files: **541 passed, 2 skipped**, including 20 new tests in `tests/test_audit_030dd84.py` covering every fix and negative controls for the new validator checks, plus the `reconcile_tax_fees` inception-odometer invariance test. `web/scripts` unit tests pass (`8/8 OK`), and `scripts/data_dictionary.py` validates every table and column against `site/dictionary/*.toml` with zero missing descriptions.

## What is still simpler than life

[limitations.md](limitations.md) records the remaining simplifications alongside these changes:

- Telematics speeding and rapid-acceleration age curves, adult male speeding tilt, and roadside `Mobile App` age/year adoption curves are ASSUMED shapes around aggregate targets.
- Non-litigated attorney negotiation windows (`ATTORNEY_TO_CLOSE_*`), multi-BI co-claimant counsel sharing (`rho = 0.65`, 70% same firm), stochastic defense billing intervals (`65–115` days), the `$500` litigated expense-reserve floor, SIU `FIRE`/`Early Inception` referral bumps, and the 10–18 business-day desk valuation window for unrecovered total thefts are ASSUMED operational parameters.
- All 30 `Hospital/ER` vendors are fictional regional facilities placed in seven-county ZIP codes; outpatient vs hospital routing uses injury severity rather than itemized CPT/DRG billing codes.
- Cash investment income tracks `TB3MS × 85%` on the entire cash balance rather than modeling a laddered fixed-income bond portfolio with coupon income, amortization, and market-value unrealized gains/losses.
- Illinois license plate classes cover standard passenger, `EL` electric, and Class `B` pickup plates; specialty, vanity, fleet, and multi-ton commercial plates are not modeled.

[commit]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/commit/030dd84
[nhtsa_ped]: https://crashstats.nhtsa.dot.gov/
[il_tax]: https://www.ilga.gov/legislation/ilcs/fulltext.asp?DocName=021500050K154.9
[il_umpd]: https://www.ilga.gov/legislation/ilcs/fulltext.asp?DocName=021500050K143a-2
[il_sos]: https://www.ilsos.gov/departments/vehicles/license_plate_guide/home.html
[cdc_mort]: https://www.cdc.gov/nchs/products/databriefs/db548.htm
[acs_div]: https://data.census.gov/
[experian]: https://www.experian.com/automotive/auto-credit-webinar-form
[fred_tb3ms]: https://fred.stlouisfed.org/series/TB3MS
