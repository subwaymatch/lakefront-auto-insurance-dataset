# Responses to the external reviews of November 2026

An outside reviewer (another AI coding assistant) has reviewed the generator three times, a dataset realism
audit followed on 20 November 2026, two further realism audits on 22 November 2026, follow-up checks of the
release that fixed them, an audit of v1.1.7 on 23 November 2026, audits of v1.1.8 on 24 November and v1.1.9
on 25 November 2026, audits of v1.1.10 and v1.1.11 the same day, an audit of v1.1.12 on 28 November 2026,
one of v1.1.13 on 29 November, one of v1.1.14 on 30 November, one of v1.1.15 on 1 December, those of v1.1.16
and v1.1.17 on 2 December, one of v1.1.18 on 4 December, one of v1.1.19 on 5 December, one of `main` at
`a43648e` (after the fixes for that audit) the same day, one of `main` at `cdb508f` on 6 December, one of
`main` at `f737a00` on 13 December, one of `main` at `4920d6b` on 18 December, with a case-study readiness
review of the same release that day, one of `main` at `b189d01` on 22 December, one of `main` at
`d79ee54` on 23 December, one of `main` at `d5fdc35` on 25 December, one of `main` at `030dd84` on
29 December, and one of `main` at `9ba45c4` on 1 January 2027. The newest is answered first, then
the audits of `030dd84`, `d5fdc35`, `d79ee54` and `b189d01`, the case-study review and the audit of `4920d6b`, then the earlier
ones in reverse order: the audits of `f737a00`, `cdb508f`, `a43648e`, v1.1.19, v1.1.18, v1.1.17, v1.1.16,
v1.1.15, v1.1.14, v1.1.13, v1.1.12, v1.1.11, v1.1.10, v1.1.9, v1.1.8 and v1.1.7, the follow-up checks, the two audits, the 20 November audit at commit `03c2634` and the
third review at `9fe6062`; the first two follow. Each finding is answered: **confirmed and fixed**,
**already addressed**, **not adopted** (a suggestion outside this dataset's scope, now listed in
[limitations.md](limitations.md)), or **agreed, already documented**.

## Audit of 9ba45c4 (1 January 2027)

An audit of `main` at `9ba45c4` (after PR #45; report in [realism-audit-9ba45c4.md](realism-audit-9ba45c4.md)) rebuilt
the default run and seed 101, confirmed their hashes, and followed single claims, payments, bills and letters across
tables. It reported eleven findings, all **confirmed and fixed**. Rebuilding seed 23 turned up a rare generator fault and
a check that a sound book can fail (12 and 13), fixed too.

"After" figures are from the default run after these changes (content hash `dc1f35a1ce362d70`) and seed 101
(`68468054a757ae7c`). Both, and seeds 7, 11, 23 and 42, pass all 530 checks with no warnings, and a repeat default build
is byte-identical. `tests/test_audit_9ba45c4.py` tests the fixes, with negative controls for the validator's new checks.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | Non-payment cancellations spike as the extract opens | A term already running carries only the risk it has left | 581 in the first quarter of 2022, then 270 a quarter on average / 615, then 264 | 274, then 263 / 302, then 278 |
| 2 | Other drivers' cars are never written off, and shops repair them for up to $100,000 | `third_party_total_loss`, one payment to the owner or their insurer, salvage, and the sales tax and fees Illinois requires | 0 of 5,109 / 0 of 5,091 cars paid for; 57 / 58 shop payments of $20,000 or more | 1,127 of 5,160 (21.8%) / 1,112 of 5,109 (21.8%); 12 / 4, the largest $28,758 / $20,000 |
| 3 | Medical reviews are billed the day a claim closes | They are billed while it is being settled | Bodily injury 99.0% / 98.6% | 0.1% / 0.1% |
| 4 | Injury claims no one pursued have a paid medical review | Few unpaid claims are reviewed | 69.3% / 70.1% of bodily injury features closed unpaid | 14.4% / 13.0% |
| 5 | A manager was hired before the company existed (1 January 2000) | Nobody starts before the founding | 20 August 1997 / 14 July 1998 | 3 January 2000 on both |
| 6 | A payment held for a fraud review goes out the day it closes | The file is cleared 1 to 7 business days before | 85.6% of 285 / 84.3% of 248 | 0 of 239 / 0 of 275 |
| 7 | Another insurer's demand is paid in installments | One payment, never reopened | 464 / 492 demands | 0 / 0 |
| 8 | Injury claims are paid again after a release | They no longer reopen for a supplement | 66 / 73 supplements | 0 / 0 |
| 9 | Telematics scores pile up at 100 | Points above 80 get harder to earn | 3,899 / 3,857 scores of 100, against 479 / 543 of 99 | 467 / 440, against 570 / 554 |
| 10 | No check is ever returned | About 0.7% are | 0 / 0 | 468 / 467 |
| 11 | A cancellation is confirmed before the company books it | The letter waits for the booking | 9 of 9 / 6 of 6 waiting on the valuation date | 0 of 4 / 0 of 5 |
| 12 | A claim is paid for less than the $25 minimum (latent) | No one claims another party's property damage of less | One payment of $15.92 on an interim seed 23 build | None on any of the six |
| 13 | A check takes a medical claim's second close for its first (latent) | It asks whether counsel was retained by the first close | One claim of an interim seed 23 build | Passes on all six |

## Audit of 030dd84 (29 December 2026)

An audit of `main` at `030dd84` (after PR #44; report in [realism-audit-030dd84.md](realism-audit-030dd84.md)) rebuilt
the default run and seed 101, verified their hashes, and audited cross-table operational, statutory, demographic, and
financial realism across all 44 operating tables and 9 answer-key tables. It reported ten findings spanning roadside
dispatch, telematics, injury/litigation handling, SIU workflows, medical/vendor/claimant records, total-loss tax and
theft handling, billing mechanics, Illinois identifiers and ledger sequencing, vehicle acquisition/demographics/leasing/parking,
and monthly Treasury yields — all **confirmed and fixed**. Six-seed verification then uncovered one latent generator
hindsight fault and two latent validator edge cases (11 to 13), fixed too.

"After" figures are from the default run after these changes (content hash `73bca2455acfa3cd`) and seed 101
(`aaf1f009d2be8315`). Both, and seeds 7, 11, 23 and 42, pass all 516 checks with zero warnings, every calibration band
included, and a repeat default build is bit-for-bit identical across all 53 CSVs. `tests/test_audit_030dd84.py` tests
every fix, with negative controls for the validator's new checks.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | EVs run out of gas, in-shop cars call roadside, and 70-year-olds book via app like 20-year-olds | EV `Fuel Delivery` shifted to `Tow`; `ROADSIDE` added to `OFF_ROAD_PERILS`; `Mobile App` falls with age and rises 2022→2026 | EV fuel deliveries 5/54 / 4/78; in-shop roadside 3 / 6; Mobile App `<35` vs `70+` 56.6% vs 54.3% / 52.1% vs 54.6%; 2022→2026 55.6%→55.7% / 55.2%→51.4% | 0/70 / 0/60; 0 / 0; 71.8% vs 22.5% / 68.6% vs 18.6%; 44.2%→53.5% / 43.9%→51.2% |
| 2 | Seniors speed more on telematics and totaled owner-retained cars keep driving | Speeding/acceleration decline past 65 with adult male speeding tilt; owner-retained salvage cars stop generating telematics score periods | Speeding 50–64 vs 75+ 1.72% vs 2.10% / 1.73% vs 2.23%; M/F 1.75%/1.76% / 1.78%/1.73%; salvage-term overlaps 32/162 / 27/156 | 1.52% vs 0.89% / 1.52% vs 0.90%; M/F 2.12%/1.61% / 2.09%/1.60%; 0/177 / 0/163 |
| 3 | Injury settlements close before lawyers arrive, pile up at 1 day, and litigated legal bills are identical | Attorney retention precedes non-advance payments; bounded negotiation window; stochastic defense billing + 180-day reviews with $500 expense-reserve floor | Final payment before `attorney_date` 17 / 12; 1-day close-attorney share 5.14% / 5.24%; identical 25/35/40% 3-bill closed suits 100% / 100%; mid-suit $0 Expense reserves 89 / 90 | 0 / 0; 0.00% / 0.00%; 14.4% / 15.0% (bill-count/duration *r*=0.98 / 0.97); 0 / 0 |
| 4 | SIU pays claims mid-investigation and ignores fire and early-inception losses | Post-referral loss payments wait until SIU `closed_date`; `FIRE` and first-30-day claims trigger higher SIU referral rates | Post-referral payments before SIU close 243/388 / 243/417; referral rates FIRE 0.0% / 1.6%, Early Inception 0.9% / 2.8% | 0/535 / 0/454; FIRE 10.8% / 8.5%, Early Inception 8.2% / 9.0% (baseline 1.8% / 1.6%) |
| 5 | Struck pedestrians suffer seat-belt injuries, fatal medical bills go to chiropractors, and third-party claims lose coherence | Pedestrian ICD-10-CM distribution; 30 Hospital/ER vendors for severe/fatal MED; single-vehicle PD/BI claimant split; 3P PD shops near claimant; co-claimant attorney sharing; MED+UM counsel link | `AF_PED` seat-belt/dash 3/67 / 6/86 (lower/head 26.9% / 37.2%); Hospitals 0 / 0 (fatal MED to chiro/PT 15/28 / 0/21); `AF_SV` merges 29 / 31; 3P PD median shop dist claimant vs insured 17.0 vs 8.7 mi / 16.8 vs 8.1 mi; multi-BI same firm 0% / 0%; MED+UM missing MED attorney 9/9 / 9/10 | 0/85 / 0/89 (lower/head 85.9% / 84.3%); 59 / 72 Hospital/ER payments (0/41 / 0/17 fatal to chiro/PT); 0 / 0; 7.6 vs 18.7 mi / 7.2 vs 19.4 mi; 66.7% / 65.7%; 0/14 / 0/13 |
| 6 | Total-loss tax reimbursement ignores the replacement-value cap and total thefts follow collision timelines | `Tax and Fees` capped at `min(totaled_acv, replacement_acv)` (`215 ILCS 5/154.9`); unrecovered `THEFT_TOTAL` valued at 10–18 bdays, recovered repairable thefts close normally, stripped recovered total thefts yield salvage | Tax & Fees max excess over statutory cap $1,444.98 / $863.42 (`base/min` up to 12.3x / 15.2x); `THEFT_TOTAL` TL val median 10d / 9d (123/123 outside window), recovered repair close 47d / 46d, salvage $0 / $0 | $0.36 / $0.37 (`base/min` 0.997–1.101 / 0.997–1.117); val median 21d / 21d (0/0 outside), recovered repair 20d / 18d, salvage $70,706 / $92,172 |
| 7 | Non-EFT bills pay the day before due, mailed checks arrive instantaneously, and late fees/estate payments drift | Due-date peak for non-EFT receipts; ≥3-day mail transit for billed checks; open past-due bills accrue $10 late fee; post-death payments by estate check; reinstated lapse-due bills carry no late fee | Non-EFT `diff_due` (-1 vs 0) 15,672 vs 80 / 15,943 vs 82; <3d billed checks 4,558 / 4,432; open past-due missing $10 fee 35/35 / 43/43; post-death non-Check 22/29 / 27/30; reinstated lapse-due late fees 203/541 / 213/584 | 20,264 vs 34,261 / 20,306 vs 34,820; 0 / 0; 0/39 / 0/42; 0/38 / 0/32; 0/551 / 0/569 |
| 8 | Illinois plates ignore EV and pickup classes and use I/O, VIN WMIs collide, and GL line IDs jump | `EL` plates for EVs, Class `B` for pickups, no `I`/`O`/`Q`; deterministic unique WMI per make; contiguous `gl_journal.journal_line_id` within every journal entry | EV `EL` 0% / 0%, Pickup `B` 0% / 0%, `I`/`O` plates 9,864 / 9,687; WMI collisions 2 / 2; non-consecutive GL entries 529 / 502 | 100% EV `EL`, 100% Pickup `B`, 0 / 0 with `I`/`O`; 0 / 0; 0 / 0 |
| 9 | Vehicle acquisition, mileage, demographics, leasing, and EV parking contradict public patterns | Smooth pre-2022 acquisition curve; Business use ≥21 & not good student with higher true miles; Address Change preserves commute share; adult mortality 16+ & age-declining divorce; no `Sold` leases; EV garage/driveway parking & EV/luxury/prime lease tilt | Pre-2022 Oct 1–2 pile-up 7.07% / 6.67%; ineligible Business 334 / 348; Business vs Commute miles 12,734 vs 14,707 / 12,727 vs 14,667; Address Change Commute 33.5%→24.0% / 33.1%→23.9%; deaths `<65` vs 65–74 12 vs 397 / 8 vs 398; divorce `<45` vs 60+ 3.06% vs 3.43% / 3.01% vs 2.81%; Leased `Sold` 162 / 171; EV vs Gas street 19.5% vs 19.6% / 19.3% vs 20.3%; new lease EV/Lux/Eco & Prime/Subprime flat (~21% / ~22%) | 0.52% / 0.63%; 0 / 0; 17,474 vs 14,601 / 17,277 vs 14,668; 34.2%→34.4% / 33.9%→33.4%; 543 vs 424 / 525 vs 387; 4.13% vs 0.88% / 4.72% vs 0.71%; 0 / 0; 3.3% vs 20.2% / 3.6% vs 20.3%; EV 34.7%/37.6%, Lux 32.1%/32.7%, Eco 15.3%/15.2%, Prime 25.7%/25.7%, Subprime 3.6%/5.0% |
| 10 | Cash investment yield jumps 200 bp overnight on January 1, 2023 | Monthly `TB3MS × 85%` investment yield schedule (2022–2026) replaces flat annual rates | Flat 2.00% throughout 2022 jumping +2.00 pp to 4.00% in Jan 2023 | Smooth monthly ramp: 0.13% (Jan 2022) → 3.61% (Dec 2022) → 3.86% (Jan 2023); max month-to-month step 0.63 pp |
| 11 | Replacement ACV in `reconcile_tax_fees` reads end-of-run mutated odometer (latent, seed 42) | Pass each replacement vehicle's immutable inception `odo0` on `added_day` into `truth.car_value` | Seed 42 claim `172510`: `base/min(old,new)` = 0.931 after later mileage redraw | `0.997..1.117` across all seeds |
| 12 | UIM per-person reserve check double-counts same-day payments (latent check, seed 11) | Sum payments strictly prior (`< d`) for pre-payment reserve rows and `<= d` for `Payment`/`Close` | Seed 11: 2 features (`289926`, `332438`) falsely flagged over limit | Passes on all six seeds |
| 13 | Voided renewal-offer vehicle check misses co-policy removal held for late write-off (latent check, seed 42) | Include co-policy vehicles whose final exposure `rating_date > offer_date` on voided renewal terms | Seed 42 policy `224353` (`offer 2474085`) falsely flagged for vehicle count | Passes on all six seeds |

## Audit of d5fdc35 (25 December 2026)

An audit of `main` at `d5fdc35` (after PR #43; report in [realism-audit-d5fdc35.md](realism-audit-d5fdc35.md)) rebuilt
the default run, verified its hash, and compared how the parts of a claim, a driver's record and an account fit together
with Chicago's crash records, FBI arrest tables, NHTSA's roadside observations, and Illinois' statutes and claim rules.
It reported seven findings, all **confirmed and fixed**. Rebuilding the seeds turned up two latent generator faults and
two validator checks that sound books can fail (8 to 11), fixed too.

"After" figures are from the default run after these changes (content hash `947608e5031080fb`) and seed 101
(`0836a73957aa3020`). Both, and seeds 7, 11, 23 and 42, pass all 482 checks with zero warnings, every calibration band
included. `tests/test_audit_d5fdc35.py` tests every fix, with a negative control for each of the validator's new checks.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | A hard crash is not hard on everyone | Tows, injuries and repairs follow one severity more closely; a police report is likelier after a tow or an injury | Injury paid in the end after a tow 32.7% / 30.6%, without one 17.0% / 17.5%; police report 70.9% and 67.1% / 71.1% and 68.4% | 38.9% / 34.8% and 15.9% / 14.0%; 83.5% and 59.4% / 83.2% and 59.6% |
| 2 | People are hurt at noon as often as at midnight | Crashes that hurt someone come later in the day | Injury paid at night 27.2% / 27.2%, by day 27.4% / 26.9% | 36.4% / 37.4% and 27.5% / 24.7% |
| 3 | Convictions fit anybody | Offenses by sex and age from the city's crash records; DUIs by age, sex and weekday | DUIs: men 59.3% / 61.1%, Friday to Sunday 47.9% / 43.8%; speeding 47.0% / 46.9% of tickets from 65 | 66.5% / 66.9%, 54.4% / 57.5%; 35.0% / 35.5% |
| 4 | The old use the phone at the wheel | Phone use and night driving by age and sex, at the same average | 2.35 / 2.33 minutes per 100 miles from 75, 1.95 / 1.94 at 35 to 49 | 0.47 / 0.48 and 2.42 / 2.34 |
| 5 | Nobody watches the two-year deadline | A quarter of suits wait for the last months; unsued claims settle before it | 3 of 254 / 1 of 228 suits in the last six months; 42 / 52 unsued claims paid after it | 58 of 262 / 67 of 252; none first settled after it |
| 6 | No one explains a delay | A letter after 40 days, as Illinois requires | None | 1,656 / 1,628 |
| 7 | Every refund is a check | Refunds go to the card or account that paid | 100% / 100% checks | 44.7% / 44.5% checks, 36.0% / 35.8% card, 19.4% / 19.7% account |
| 8 | A renewal is written with a discount the company had not heard of (latent) | The multi-policy discount comes from the company's books, as the rest of the renewal does | One renewal of a 3,000-policy test book: offered at $1,652.80, written at $1,521.75 | Written at $1,652.80 |
| 9 | A conviction counts in the premium and is missing from the record (latent) | `driver_incident` holds what a late re-rating read | One driver of an interim default build | None |
| 10 | A check mistakes a customer's own cancellation for a lost car's | It leaves out cancellations processed before the loss was known | One policy of an interim default build | Passes on all six |
| 11 | A check mistakes a shared limit for a lawyer ignored | It allows a reserve cut that only gives way to the accident's limit | One reserve of an interim default build | Passes on all six |

## Audit of d79ee54 (23 December 2026)

An audit of `main` at `d79ee54` (after PR #42; report in [realism-audit-d79ee54.md](realism-audit-d79ee54.md)) rebuilt
the default run, verified its hash, and compared when and to whom things happen with Chicago's crash records, Census
and CDC tables, Enterprise's rental reports, Experian's loan rates, and State Farm's and HLDI's theft counts. It
reported seven findings, all **confirmed and fixed**. Rebuilding the seeds turned up three latent generator faults and
two validator checks that sound books can fail (8 to 12), fixed too.

"After" figures are from the default run after these changes (content hash `e45aed2d166d90e3`) and seed 101
(`f5a7276a1940216c`). Both, and seeds 7, 11, 23 and 42, pass all 471 checks with zero warnings, every calibration band
included. `tests/test_audit_d79ee54.py` tests every fix, with a negative control for each of the validator's new checks.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | A storm damages one car and spares the one beside it | A storm reaches an address, then each car kept there | Another car damaged 0.7% / 0.7% of the time | 27.1% / 26.4%, at the same hour |
| 2 | Household events ignore the calendar | Moves, marriages, deaths, purchases and departures by month, weekday and dealers' hours | Moves in June to August 25% / 25%; 15.0% / 15.3% of cars bought when dealers are shut | 31% / 32%; 2.2% / 2.1% |
| 3 | Lenders and lessors ask nothing of the cover | Deductible of $1,000 at most; 100/300 or more on a lease | 10,281 / 10,066 rows over; 5,044 / 4,930 under | None; none |
| 4 | Thieves of parts take from any car | Converter thefts by car and year | Hybrids of before 2016 9.7 / 10.1 a year per 1,000, others 8.4 / 8.6 | 16.0 / 18.9 and 7.5 / 7.7 |
| 5 | No insured hits a person on foot or on a bicycle | A new cause of loss, `AF_PED` | None | 72 / 75, or 1.0% / 1.1% of at-fault crashes |
| 6 | Repairs and rentals never took longer | Days by year, as Enterprise reports them | $522 / $521 a rental in 2022 and 2023, $537 / $522 in 2024 and 2025 | $562 / $545 and $511 / $511 |
| 7 | Car loan rates fall while the market's rise | The market's average rate on the day of the loan | Used cars 10.0% / 10.1% in 2021 and 2022, 9.7% / 9.7% in 2023 and 2024 | 8.6% / 8.7% and 10.8% / 10.8% |
| 8 | Nobody to approve a large payment (latent) | The next claims manager starts by the last one's final working day | An interim default build stopped | None |
| 9 | A car already lost keeps a multi-car discount (latent) | Every other car is re-rated when one leaves | One renewal of an interim build of seed 11 | None |
| 10 | Two cars lost in one storm change a renewal already offered (latent) | The replacement becomes the main car from the day it joins | One renewal of an interim default build | None |
| 11 | A band lies above the published figure | The floor on adjustment expenses is 8% of premium, not 9% | Just under 9.0% on an interim seed 11 (US 2024: 8.7%; Illinois 7.9%) | Passes on all six |
| 12 | A check adds up half cents | Premium taxes are rounded on cents, as the ledger does | Seed 11: 3.0 cents out in five years | To the cent on all six |

## Audit of b189d01 (22 December 2026)

An audit of `main` at `b189d01` (after PR #41; report in [realism-audit-b189d01.md](realism-audit-b189d01.md)) rebuilt
the default run, verified its hash, and compared the people in the data with Chicago's crash records (drivers' sex,
age and cars, crash hours, how far apart the two drivers live), Census tables, and published surveys of couples, car
buyers and bill payers. It reported seven findings, all **confirmed and fixed**. Rebuilding the seeds turned up two
latent generator faults and two validator checks that sound books fail by chance (8 to 11), fixed too.

"After" figures are from the default run after these changes (content hash `f35a5d08733316f0`) and seed 101
(`599f3059884b50d7`). Both, and seeds 7, 23 and 42, pass all 454 checks with zero warnings. Seed 11 misses one
calibration band by 0.01: comprehensive severity is 1.16 times national, where the band ends at 1.15. That is chance (the
six seeds average 1.07, as before this audit), so the band stays. `tests/test_audit_b189d01.py` tests every fix, with
negative controls for the validator's new checks.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | A car ignores who drives it | Every car is drawn for its main driver's sex and age, from 590,000 drivers in the city's crash records | Correlation of models' men-to-women ratio with the city's -0.04 / 0.05; pickups 7.6% of men's and women's cars | 0.96 / 0.96; pickups 11.9% / 11.9% of men's cars, 2.3% / 2.2% of women's |
| 2 | A replacement forgets the car it replaced | Buyers may insist on the make, the body style or an electric car | Same make 7.3% / 7.3%, same body style 34.9% / 35.1% | 26.0% / 25.9% and 60.4% / 60.2% |
| 3 | All crashes keep the same hours | Hours by kind of crash and by driver | Single-car crashes at night 17.1% / 17.3%, between cars 17.7% / 18.4% | 28.3% / 26.1% and 11.9% / 12.1% |
| 4 | No crash brings a ticket; leaving the scene needs no crash | Police-reported at-fault crashes can bring a conviction that day | 0% of them; 0 of 177 / 185 with a crash | 13.4% / 13.8%; all 47 / 35 with a crash |
| 5 | Household facts | Couples' ages and sexes, widowhood, siblings, license days, surnames | Age gap 0.0 years; 270 / 278 impossible sibling pairs; 14% of licenses on a Sunday | 2.2 / 2.2 years; none; under 0.1% |
| 6 | Habits ignore age, offices are open every day, quotes ignore the start | Checks and paper by age; agency payments on business days; lead times fall off | Checks 17% at any age; 31% / 31% of agency payments on closed days; 23% of quotes within 3 days of the start | 9% under 45 and 30% from 65; none; 44% |
| 7 | The other driver lives with the insured; never a third car | Homes at the distances the city's records show; a second damaged car | 90.6% / 90.6% in the same ZIP code; 0 | 13.3% / 12.7%; 6.4% / 6.6% of accidents |
| 8 | An underinsured reserve knows the tender (latent) | The estimate firms up only after it | One row of an interim build | None |
| 9 | Luck prices the whole book (latent) | Base rates balanced to the target loss ratio | An interim default build 3 points above the industry path | Expected loss over premium 67.5% to 68.5% on the six seeds |
| 10 | A check fails on a sound book | The floor on the 2023 to 2025 improvement is 4 points, not 8 | Sound builds ran 6.3 to 15.8 | Passes on all six |
| 11 | Another check fails on a coincidence | One underinsured reserve may land on the net limit before the tender, in a book with 50 or more rows there | Seed 42: 1 row of 91, on a claim that later settled for another amount | Passes on all six |

## Case-study readiness review of 4920d6b (18 December 2026)

A review of the `latest` release (the default build at `4920d6b`: SQLite, 30,400 claims, 43,368 policies) ran about
150 SQL checks to judge the data for use in case studies. It found nothing that blocks classroom use, and its
"checked and found clean" list (section 5) matched this repository's own checks. Four of its findings are
**confirmed and fixed** as findings 11 to 14 of [realism-audit-4920d6b.md](realism-audit-4920d6b.md). Two more,
the roadside season and the out-of-state law firms, were found independently by the audit of the same release and
are fixed there (findings 3 and 1). The rest are realistic features of the data, now gathered in the README's
"What to tell students before an assignment".

"After" figures are from the default run after all the changes (content hash `7f011f7bf5138135`) and seed 101
(`41207358b938e26e`), using the review's definitions: net incurred losses on accidents from 2022 over earned premium.

| Item | Answer | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|
| 1.1 Good-student finding points the wrong way | **Confirmed and fixed** (finding 12) | 1,289 / 1,218 good-student car-years (12% of under-25 car-years); actual loss ratio 62.3% / 93.0% against 70.4% / 70.2%; indicated relativity 0.936 / 0.833 | 2,297 / 2,213 car-years (22%); actual 91.1% / 82.9% against 70.5% / 68.8%; indicated 0.958 / 0.934, and 0.934 to 0.991 on six seeds |
| 1.2 Kia/Hyundai wave too small to see | **Confirmed and fixed** (finding 13) | Whole-vehicle thefts of exposed cars 9, 9, 4, 3, 2 / 4, 16, 5, 4, 0 (2022 to 2026); attempts at other cars' rate | 18, 40, 11, 5, 3 / 14, 25, 10, 6, 3: 35% and 50% / 22% and 38% of all thefts in 2022 and 2023; attempts 2 to 6 times other cars' rate in 2022 to 2024 |
| 1.3 Other planted findings modest; paid in full the wrong way | **Agreed, already documented**; README reworded | Actual: married 72.3% against 67.7%, multi-car 71.5% against 67.3%, paid in full 71.4% against 69.6% | Married 72.2% / 69.5% against 69.1% / 68.5%; multi-car 70.9% / 69.7% against 70.8% / 67.4%; paid in full 70.5% / 67.4% against 71.1% / 70.1% |
| 2.1 Roadside has no winter peak | **Confirmed and fixed** (finding 3) | Jump-starts 275 from December to February against 249 from June to August (default); winter calls a day 1.00 / 0.96 times summer's | Jump-starts 599 / 632 in winter against 224 / 258 in summer; winter calls a day 1.36 / 1.33 times summer's |
| 2.2 Roadside pays the same for every service; Benford false positive | **Confirmed and fixed** (finding 11) | Every service $95.60 to $96.60, 77% to 83% at $100; 7,162 payments of $100; leading 1s 35.2% / 35.0% | Tow $95.49 / $95.60 (77% / 76% at $100), jump-start $71, flat tire $75 to $76, lockout $82 to $83, fuel $72 to $73; 4,832 / 4,730 at $100; leading 1s 31.9% / 32.0% (28.9% / 29.2% without `TOW`) |
| 2.3 Plaintiff law firms out of state | **Confirmed and fixed** (finding 1) | 89 of 150 firms out of state; 41 in Chicago | All 150 in seven-county ZIP codes; 104 / 109 in Chicago |
| 2.4 Fields that never vary | Treaties **confirmed and fixed** (finding 14); the rest **agreed, already documented** or kept | Every quota share 25% ceded, 25% commission | 30%, 30%, 25%, 25%, 20% ceded; commission 28.0%, 26.0%, 24.5%, 26.5%, 27.5% |
| 2.5 VINs cannot be decoded | **Agreed, already documented** | | |
| 2.6 Very old drivers | **Agreed, already documented** | 110 drivers 95 or older at the end of 2026, of 73,561 on the books | 105 of 73,666 (0.14%); seed 101: 133 of 73,578 |
| 2.7 Collision seasonality | **Checked; kept** | | |
| 3 Traps | **Agreed, already documented**; gathered in the README | | |
| 4 Practical issues | Answered in the README; no change to the site | | |

**1.1 Good-student discount.** Confirmed and fixed.
- The reviewer is right that the segment was too small and, on this run, pointed the wrong way. Only a child on a
  parent's policy could earn the discount, with B grades 40% of the time. Any driver under 25 in full-time school
  now qualifies, with B grades half the time (`GOOD_STUDENT_GRADES_P`, loosely anchored on the national
  high-school GPA of about 3.1, [NCES via Education Week][cs-nces]). Good students are 22% of under-25 car-years.
- The truth's effect is now 11% fewer at-fault crashes (`GOOD_STUDENT_FACTOR` 0.89, was 0.80), so the filed 10%
  discount is more than the risk justifies on every seed (indicated relativity 0.934 to 0.991 on six seeds). Before,
  seed 101's indicated relativity, 0.833, meant the discount was too small.
- The one-way actual loss ratio now points the planted way on both seeds checked (91.1% against 70.5%; 82.9% against
  68.8%), but within an age band it is still noise: on seed 101, good students at 16 to 19 ran 85.5% against 90.9%.
  The README's row says so: the finding is in `relativities_indicated` and in the answer key's expected loss ratio
  compared like for like (85.9% against 84.6% at 16 to 19, 79.0% against 71.1% at 20 to 24 on the default run).

**1.2 Kia/Hyundai theft wave.** Confirmed and fixed.
- The multiplier on the exposed cars' theft rate is now anchored on Chicago's figures. Kias and Hyundais were about
  7% of the city's vehicles and 41% of its thefts in 2022, and over half in 2023 ([WTTW][cs-wttw],
  [CBS Chicago][cs-cbs]). `KIA_HYUNDAI_THEFT` is 10 in 2022, 16 in 2023, 7 in 2024, 4 in 2025 and 2.5 in 2026 (it
  peaked at 6). It now also raises attempted thefts (`THEFT_PARTIAL`), at an assumed 30% of the excess: a failed attempt's
  damage often falls under the deductible or is never claimed.
- The exposed cars (about 3% of comprehensive car-years) now take 35% of the default run's whole-vehicle thefts in
  2022 and 50% in 2023 (seed 101: 22% and 38%). The peak is 2023 on all six seeds. The counts are in the tens, not
  the hundreds: the company insures about 1% of the area's cars, and about 950 exposed comprehensive car-years a year.
  A chart of thefts by year now shows the wave. A rate per car-year shows it best.

**1.3 Other planted findings.** Agreed, already documented.
- These gaps are a few points of loss ratio, and one run's claims cannot show them reliably; the reviewer's actual
  loss ratios point the planted way for married and multi-car, as they do after the changes. The README's row now
  gives each discount's size from `relativities_indicated` on six seeds: married 0% to 3% against 5% filed,
  multi-car 5% to 7% against 10%, paid in full 10% against 6%.
- Paid in full: the one-way comparison does not show the gap even in the answer key's expected loss ratios. Within
  each insurance-score band, paid-in-full and other terms are within 1.2 points of each other (default run). Paying
  in full goes with other rated traits (36% of paid-in-full car-years have a score of 800 or more, against 16% of
  the others), and the gap appears only once those are held fixed, as `relativities_indicated` does. The README now
  says this. The payment-plan ordering the reviewer found (bill worst, bank draft best) is a planted finding of its
  own.

**2.1 Roadside winter peak.** Confirmed and fixed (audit finding 3). Calls rise with the cold and more of them are
for batteries, anchored on AAA's reports of cold snaps; see the audit for the figures.

**2.2 Roadside pay by service.** Confirmed and fixed.
- The service is now drawn with the call, and each has its own cost (`ROADSIDE_SERVICE_COST`, medians $70 to $85,
  anchored on State Farm's published ranges, [State Farm][cs-sf]; [CostHelper][cs-ch]). A tow (median $135,
  assumed) is usually paid the full $100 limit, and the others rarely are. The answer key's expected roadside cost
  follows the season's share of battery calls.
- The Benford spike shrinks but does not vanish: about 4,800 tows are still paid at the limit, as in any book with
  a $100 towing cover. The README's section for teachers says so and suggests testing by coverage.

**2.3 Plaintiff law firms.** Confirmed and fixed (audit finding 1). All law firms, independent appraisers and
salvage auctions now have a seven-county ZIP code, law firms mostly downtown, and are picked by size and distance.

**2.4 Fields that never vary.**
- Quota share terms: confirmed and fixed (finding 14). A treaty's cession and ceding commission now change at each
  renewal (`reinsurance.QUOTA_SHARE_TERMS`), and a claim's recovery follows its accident year's treaty.
- `driver.license_state` and `claim.denial_reason`: agreed, already documented in
  [limitations.md](limitations.md), and now also in the README's section for teachers.
- `telematics_enrollment.participation_discount_pct` and `agency_statement.payment_method`: kept, plausible as
  the reviewer says: one telematics program with a flat sign-up discount, and commissions paid by bank transfer.

**2.5 VINs.** Agreed, already documented. The VINs are fictional by design, so none can match a real car: the data
dictionary's `vin` entry says position 1 is always `0`, and the README's section for teachers now adds that no VIN
decodes in NHTSA's vPIC; the make, model and year come from `vehicle_model_year`.

**2.6 Very old drivers.** Agreed, already documented. Nobody gives up driving in this book, and the oldest named
insureds are drawn evenly from 85 to 93 at the start of a policy, so about 0.15% of drivers on the books are 95 or
older, roughly twice what the population would suggest ([limitations.md](limitations.md)). Of the reviewer's 191,
81 had already left a policy by the end of 2026; 110 were still on one.

**2.7 Collision seasonality.** Checked; kept. Crash days follow the City of Chicago's daily traffic crash counts,
which are themselves lowest in January and February and highest in May and June: the city's own monthly index runs
0.854 in January and 1.103 in June. Snow days raise crashes (16% more on days with 2 inches or more, in the city's
counts), but there are few of them, and less driving in winter outweighs them.

**3. Documented traps.** Agreed, already documented. The README's new section "What to tell students before an
assignment" gathers the four: the three premium bases (`policy_term.written_premium` as first written,
`exposure.total_premium` full-term, quotes annual), the 2021 warm-up year, and roadside calls counted as claims, with
small segments, Benford and the policy limit, fictional VINs and the fields that never vary.

**4. Practical issues.** The site's SQL viewer shares one database, whose provider refuses a burst of heavy queries
for a few seconds; this repository cannot change that. The README now tells teachers to use the viewer to explore
and run heavy queries locally (SQLite, Parquet with DuckDB, Polars, pandas or R). A smaller book for the classroom
is one command (`python generate.py --policies 10000`, the same company at a quarter of the size), described under
"File sizes, and a smaller build for the classroom".

[cs-nces]: https://www.edweek.org/teaching-learning/12th-graders-took-harder-courses-and-got-higher-gpas-but-test-scores-fell-what-gives/2022/03
[cs-wttw]: https://news.wttw.com/node/45251
[cs-cbs]: https://www.cbsnews.com/chicago/news/kia-hyundai-theft-data
[cs-sf]: https://www.statefarm.com/simple-insights/auto-and-vehicles/how-roadside-assistance-coverage-may-save-you-money
[cs-ch]: https://cars.costhelper.com/emergency-road-service-assistance-cost.html

## Audit of 4920d6b (18 December 2026)

An audit of `main` at `4920d6b` (after PR #39; report in [realism-audit-4920d6b.md](realism-audit-4920d6b.md))
rebuilt the default run, verified its hash and all 431 dataset checks, and compared the book with Chicago's daily
weather (NOAA's record at O'Hare), AAA's reports of roadside calls in cold snaps, and where claim vendors work
(Illinois Supreme Court Rule 707 on out-of-state lawyers).

It reported five findings, and the fixes add a weather reference file. Rebuilding six seeds afterwards turned up
five latent generator faults (7 to 10 and 15), each in the code at `4920d6b`, and three validator checks that
failed a correct book by a narrow reading (16 to 18). All are **confirmed and fixed**. Findings 11 to 14 came from
the case-study review and are answered in the section above.

"After" figures are from the default run after these changes (content hash `7f011f7bf5138135`) and seed 101
(`41207358b938e26e`). Both, and seeds 7, 11, 23 and 42, pass all 438 checks with zero warnings, and
`tests/test_audit_4920d6b.py` tests every fix, with negative controls for the validator's new checks.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | Law firms, appraisers and salvage auctions out of state or with no place in the area | `payments.VENDOR_TYPES` reach, `AREA_REACH_MILES`, `DOWNTOWN_SHARE` | Represented features with an out-of-area firm 1,361 / 1,313 (all); appraisal fees outside the area 15,371 / 14,776 (all); defense payments out of state 280 of 652 / 302 of 618; salvage outside the area 2,633 / 2,657 (all) | 0 / 0 on every count; 91 / 97 of the 150 law firms downtown |
| 2 | No weather data | `scripts/build_weather_reference.py`, `reference/weather_daily.csv`, `refdata.weather_on` | Only the catastrophes and the city's crash and theft counts (to 30 September 2026) carry real days | 2,222 days: 2,197 observed at O'Hare (to 6 December 2026), 12 model, 13 forecast |
| 3 | Roadside calls flat across the year; service mix ignores the cold | `ROADSIDE_COLD`, `refdata._roadside_intensity`, `tables._roadside_dispatch` | Winter / summer calls a day 1.00 / 0.96; jump-starts on days of 10F or less 17.6% / 16.7% | 1.36 / 1.33; 47.1% / 49.1% (17.1% / 17.8% on days of 40F or more) |
| 4 | Hail, wind and flood claims ignore the day's weather | `WEATHER_DAY`, `FLOOD_DAY`, `refdata._month_normalized` | April to September `WEATHER` claims on stormy days 20.8% / 20.3%; `FLOOD` claims on rainy days 5.6% / 4.5% | 63.7% / 64.8%; 62.1% / 52.3% |
| 5 | Crash and theft days after 30 September 2026 ignore the weather | `DAILY_WEATHER_EFFECT`, `refdata._daily_index` | Weekday averages only | Weather effect fitted on 2,099 days (crash R² 0.269 to 0.304) |
| 6 | Loss time in the skipped spring-forward hour; roadside lags ignore clock changes | `refdata.dst_change`, `refdata.local_clock`, `validate._elapsed_minutes` | 1 / 0 loss times in the skipped hour | 0 / 0 |
| 7 | A reserve review on a Sunday (latent, seed 11) | `claims._presentation` | A bodily injury feature opened on a Saturday and paid on the Monday reviewed on the Sunday | No weekend review on any of six builds |
| 8 | A kept wreck's cover removed before the company could know the owner kept it (latent, seed 23) | `simulate._simulate_rows` (`salvage_known`), `integrity_audit_v1112` | Owner-retained wrecks losing the cover before `total_loss_date`: 37 of 174 / 33 of 159 | 0 / 0 |
| 9 | A renewal offered with no car (latent, seed 42) | `simulate` (a household left with no car) | A renewal offered on 11 December 2026 for a policy whose last car went on 18 November | No offer for no car on any of six builds |
| 10 | A voided renewal with no cancellation on the books (latent, default seed) | `tables._transactions` | Policy 126887's renewal, voided once its term was cancelled back before it, had its cancellation processed after the valuation date | Keyed with the expiring term's cancellation; every voided renewal has its cancellation by the valuation date |
| 15 | A driver killed in a crash leaves before the claim's first notice (latent, default seed) | `simulate` (the family's call) | 2 `Insured Deceased` cancellations processed before the claim's report date | 0 on six builds |
| 16 | A correct transfer then non-renewal fails the validator (default seed) | `integrity_audit_v1119_policies` check 4 | Policy 62710 failed: the offer named a 2023 DUI, but the rule was met only by an accident learned after the review | Judged on the driver's whole record known at the review; passes on six builds, with two new tests |
| 17 | The validator misses a voided renewal after a car left without a claim (seed 7) | `integrity_audit_v1112` | Policy 185002: 7 voided renewals against 6 matched | Also matches a cancellation keyed the day a write-off was reported, dated back; passes on six builds |
| 18 | A quarter-end reserve check fails by chance (seed 101) | `integrity_audit_v1118_reserves` | 95.1% of one quarter's 61 features on one side (58), over the 95% bound | Bound applied to each year's quarter ends together: worst year 78% to 85% on six builds |

**1. Place law firms, appraisers and salvage auctions where the work is.** Confirmed and fixed.
- Each vendor type has a reach (`local`, `area` or `national`). Area firms (law firms, independent appraisers,
  salvage auctions) are placed in seven-county ZIP codes, law firms mostly downtown (`DOWNTOWN_SHARE`), and picked
  by size and distance (`AREA_REACH_MILES`); defense counsel is the insurer's choice, by size alone.

**2. Add a daily weather reference.** Confirmed and fixed.
- `scripts/build_weather_reference.py` writes `reference/weather_daily.csv` from NOAA GHCN-Daily at O'Hare, with
  Open-Meteo's estimate and forecast for the days after NOAA's last observation (6 December 2026), each row marked
  in `source`. Rerun it with `--refresh` once NOAA publishes the rest of December.

**3. Make roadside calls follow the cold.** Confirmed and fixed.
- `ROADSIDE_COLD` raises a day's battery calls by 15.1% and the others by 0.755% for each degree of its low below
  32F (2.4 times a mild day's calls, 55% for batteries, at -10F, as AAA Mid-Atlantic reported); the daily intensity
  averages 1, so the yearly rate is unchanged. The dispatched service type follows the same day's low.

**4. Put weather and flood claims on stormy and rainy days.** Confirmed and fixed.
- `WEATHER_DAY` and `FLOOD_DAY` weight each day by O'Hare's thunder, hail, gusts and rain, normalized within each
  calendar month so `WEATHER_SEASONALITY` keeps the monthly level.

**5. Carry the weather into crash and theft days after the city's file ends.** Confirmed and fixed.
- `DAILY_WEATHER_EFFECT`, fitted on the 2,099 days both files cover, moves the days after 30 September 2026 by
  their snow, rain and cold, at an unchanged average level.

**6. Respect Chicago's clock changes.** Confirmed and fixed.
- A loss in the skipped 2:00 hour moves to 3:00; roadside lags are elapsed minutes (`refdata.local_clock`), and the
  validator reads them back across both clock changes (`validate._elapsed_minutes`).

**7. A reserve review on a Sunday.** Confirmed and fixed.
- `cal.business_between` keeps a day it cannot move into its window. A feature opened on a Saturday and paid on the
  Monday has only the Sunday between, so the review that cuts a precautionary reserve now rolls to the next business
  day, the payment's, where no review is held.

**8. A salvage title known before the car is valued.** Confirmed and fixed.
- The owner's choice to keep a wreck is made at the settlement, and the claim shows it only from `total_loss_date`;
  the policy side acted on it from the claim's report. Now the company learns it the day it values the car: the
  renewal rated by then is written without the physical damage cover, one rated between the offer and the renewal
  date is revised that day, and one in force is adjusted back to its start that day. A new check in
  `integrity_audit_4920d6b` requires every `Physical Damage Removed (Salvage Title)` endorsement to follow the
  valuation of an owner-retained total loss on the policy.

**9. A renewal offered for no car.** Confirmed and fixed.
- A household left with no car cancels unless a replacement comes before the renewal can be offered, or no offer
  is to be made. A term due to end early (for non-payment, say) counted as no offer even when it ended after the
  offer; now only one ending by the earliest offer day does.

**10. A voided renewal with no cancellation on the books.** Confirmed and fixed.
- A term cancelled back before its renewal date voids the renewal. The void was keyed from the renewal's own date,
  so when the cancellation was processed late in December it fell after the valuation date. It is now keyed with
  the expiring term's cancellation, the same day.

**15. A driver killed in a crash leaves before the claim is reported.** Confirmed and fixed.
- The family's call, the claim's first notice, was dated from the crash with its own delay; the driver's leaving
  was capped separately, so it could come first. The call is now dated the day the driver leaves.

**16 to 18. Three validator checks read too narrowly.** Confirmed and fixed; the generator was right each time.
- The transfer check took a non-renewal's named incident as the reason. On a policy in force five years the offer
  names the incident with the statutory ground (a DUI), even when the rule was completed by a later accident. It now
  asks whether the driver's record known on the review day already met a rule.
- The voided-renewal check matched only a cancellation dated the day a written-off car left. A term can also be
  cancelled back to the day its last car left without a claim, once a write-off in the term is reported.
- The quarter-end purity bound (95%) was applied to each quarter's 60 or so features, where one quarter in 19 can
  cross it by chance (seed 101: 58 of 61). It now pools each year's four quarter ends (about 250 features); a
  reserve that told the outcome would still fail it in every year.

## Audit of f737a00 (13 December 2026)

An audit of `main` at `f737a00` (after PR #37; report in [realism-audit-f737a00.md](realism-audit-f737a00.md))
rebuilt the default run and seed 101, verified both hashes and all 419 dataset checks, and checked Illinois
statutory tax and fee filings, calendar-year direct loss ratio comparisons, late-December quote funnel behavior,
total-loss rates by vehicle age and value, and weekend roadside dispatch timing.

It reported six findings, and four latent edge cases surfaced while rebuilding and validating multiple seeds after
the fixes. All ten are **confirmed and fixed**.

"After" figures are from the default run after these changes (content hash `1dcc2c3fc3f630a9`) and seed 101
(`bb46deb4c46fe0fa`). Both pass all 431 checks with zero warnings, and `tests/test_audit_f737a00.py` tests every
fix with point-in-time checks and negative controls.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | Illinois' $4 motor vehicle insurance assessment (`20 ILCS 4005/8.6`) omitted; `$1` theft fee not trued up to earned exposure | Ledger: `earned_pd_car_years`, monthly accruals, Dec 31 true-up, March filing | 0.56%–0.58% of WP ($1.33m over 5 yrs); $1 fee only | 0.80%–0.91% / 0.80%–0.92% of WP ($1.98m / $1.94m over 5 yrs); `$5.00`/earned PD car-year reconciled |
| 2 | Privilege tax (`215 ILCS 5/409`) paid annually in March instead of quarterly installments (`Form PRT1`) | Ledger: `privilege_tax_payments`, cash & tax-payable balances | Paid in month `03` only; `$313k` payable at Dec 31, 2026 | Paid in months `03, 04, 06, 09, 12` (quarterly estimates + Mar 15 true-up); `$185k` / `$188k` payable |
| 3 | Validator compares expected accident-year losses with published calendar-year Illinois results | Validator: `calendar_year_loss_ratios` | No statutory CY comparison table in `validate.py` | CY direct pure LR tied to `$0.00` vs `gl_journal` by Liability & Physical Damage beside IL DOI & peers (`82.5% → 62.3%` / `80.7% → 62.5%`) |
| 4 | Extract cutoff caps `proposed_effective_date` at Dec 31, creating a late-December quote cliff | Quotes: `shopper_day_weights`, `Pending` status | Dec 1–15 `55.5/day` → Dec 16–31 `26.7/day` (`0.48` ratio); `0` Pending | `60.1 → 58.7/day` (`0.98`, `493` Pending); `54.8 → 60.3/day` (`1.10`, `495` Pending) |
| 5 | Total-loss decisions over-total older, lower-value cars (`28.6%` in 2024–25; `58.8%` on age `13+`) | `config.py`, `truth.py` repair-cost & threshold model | `28.6%` 2024–25 TL rate, `58.8%` age `13+`, `76.7%` age `7+` share, mean ACV `$10,329` | `24.5%` / `24.6%`, `44.3%` / `40.9%` age `13+`, `72.8%` / `70.6%` age `7+` share (CCC: `72%`), mean ACV `$11,401` / `$11,922` |
| 6 | Roadside assistance lacks separate 24/7 dispatch timestamps (`45.7%` weekend `report_date > loss_date`) | New 44th table `roadside_dispatch` | No dispatch table (`report_date > loss_date`: `45.7%` wknd vs `5.8%` wkday) | `6,071` / `5,985` dispatches; next-day dispatch `0.06%` / `0.11%` wknd vs `0.02%` wkday (median lags `5m` / `11m`) |
| 7 | Warm-up physical-damage claim could exceed published `exposure.vehicle_value` (latent) | `simulate._warm_up` ACV alignment | 1 warm-up glass claim `$2,595.61` vs `$2,590` published value on rebuild | 0 |
| 8 | Destroyed-car cancellation check matched unrelated `Insured Deceased` cancellations (latent) | `validate.integrity_audit_v1115` | 1 false positive on natural-mortality death day after non-fatal crash | 0 |
| 9 | `_scheduled_at_renewal` mutated ownership on already-written-off financed cars (latent) | `simulate._scheduled_at_renewal` | 1 written-off financed car overwritten to `Owned` after lienholder payment | 0 |
| 10 | Tax-and-fees foresight check flagged an open supplement reopening past the 30-day statutory window (latent) | `validate.integrity_audit_v1115` | 1 open supplement reopening (`bought = settled + 68d`) flagged on seed 101 | 0 |

**1. Book Illinois' $4 motor vehicle insurance assessment.** Confirmed and fixed.
- Added `ledger.MOTOR_VEHICLE_FEE_PER_CAR_YEAR = 4.00` beside `THEFT_FEE_PER_CAR_YEAR = 1.00` (`$5.00` combined per earned physical-damage car-year under `20 ILCS 4005/8(d)` and `8.6`), accrued monthly, trued up at December 31, and reconciled/paid by March 31 from point-in-time `ledger.earned_pd_car_years`.

**2. Model quarterly Illinois privilege-tax payments.** Confirmed and fixed.
- Added `ledger.privilege_tax_payments`: companies whose prior-year Illinois privilege tax (`215 ILCS 5/409`, `Form PRT1`) clears `$5,000` remit four quarterly estimated installments (Apr 15, Jun 15, Sep 15, Dec 15, next business day) plus a March 15 true-up with overpayment carryforward; smaller companies continue paying annually on March 15.

**3. Compare loss ratios on the same reporting basis.** Confirmed and fixed.
- Added `validate.calendar_year_loss_ratios`, rebuilding statutory calendar-year direct earned premium and direct incurred losses (excluding LAE, including bulk IBNR) by `Liability` and `Physical Damage`, tied to `$0.00` against `gl_journal`, and printing Illinois DOI statewide results alongside mid-sized Illinois peer ranges without forcing Lakefront to match the statewide mean.

**4. Keep in-flight quotes at the extract cutoff.** Confirmed and fixed.
- Retained shoppers arriving on or before valuation whose `proposed_effective_date` falls in `[valuation + 1, valuation + 14]` as `quote_status = "Pending"` (`bound = "N"`, blank `policy_id`), eliminating the late-December quote volume drop (`0.98` default, `1.10` seed 101) while keeping `Pending` excluded from resolved conversion denominators.

**5. Refine total-loss decisions by vehicle age and value.** Confirmed and fixed.
- Added vehicle-age and ACV repair-cost scaling (`REPAIR_AGE_*`, `REPAIR_VALUE_*`), peril repair elasticity across non-glass comprehensive perils (`COMP_REPAIR_EXPONENT`), and a value-dependent total-loss threshold (`0.83 → 0.73`), keeping `truth.expected()` quadrature matched to `truth.simulate()` (non-catastrophe A/E = `1.000` default / `0.999` seed 101).

**6. Record roadside dispatch separately from claims intake.** Confirmed and fixed.
- Added the 44th student table `roadside_dispatch` (`dispatch_id`, `claim_id`, `service_type`, `request_channel`, `request_timestamp`, `dispatch_timestamp`, `vendor_id`) capturing 24/7 roadside assistance requests and dispatches for all vendor-dispatched `ROADSIDE` claims independently of claims-office business-day intake (`claim.report_date`).

**7–10. Latent edge cases surfaced during multi-seed rebuilds.** Confirmed and fixed.
- Aligned `_warm_up` physical-damage ACV with the published 2022 exposure row; restricted `integrity_audit_v1115`'s destroyed-car cancellation match to `Insured Request`; restricted `_scheduled_at_renewal` to active vehicles so late-reported write-offs keep their ownership and lienholder at the loss; and spared open ordinary-supplement reopenings outside `215 ILCS 5/154.9`'s 30-day replacement window (or with owner-retained salvage) from the tax-and-fees foresight check.

## Audit of cdb508f (6 December 2026)

An audit of `main` at `cdb508f` (after PR #35 and the SQL viewer's PR #36; report in
[realism-audit-cdb508f.md](realism-audit-cdb508f.md)) rebuilt the default run and seed 101, which matched their
content hashes and passed all 411 checks. It then compared the book with Illinois' market and with regional and
Chicago-area personal auto writers of similar size: their surplus, leverage, reinsurance, expense and loss ratios,
retention and staffing, from the Illinois Department of Insurance's market-share reports and the NAIC's IRIS ratios.

Premium, loss ratios, retention, the group's leverage and its quota share were in line with those companies. The
departures were in what a company of this size must hold or pay, and in a few distributions with a visible
fingerprint of the rule that drew them.

It reported six findings: one high, three medium and two low. A seventh came up while rebuilding with the fixes, and
two more when seeds 7, 11, 23 and 42 were validated after them. All nine are **confirmed and fixed**.

"After" figures are from the default run after these changes (content hash `ccab1999af7b2243`) and seed 101
(`de96aea873cae3ec`). Both pass all 419 checks, as do seeds 7, 11, 23 and 42. Each of those four seeds passed at
`cdb508f`, and all four failed a check after the first seven fixes.

The fault steps, the electric share and the re-rated replacement change the simulated book, so every table moves:
30,136 claims (30,317 before) and an overall loss ratio of 71.4% (69.7%).

- The default book's 2022 accident year comes out 12% over its expected losses (89.6% against 80.1%). That is inside
  the validator's 0.85–1.15 band, and seed 101's 2022 runs at 1.02.
- The expected loss ratio of seed 101 is unchanged (41.6% of written premium before, 41.5% after).

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | Prairie Path Casualty's opening and lowest month-end surplus, against Illinois' $1.5 million minimum | Ledger: opening entry, capital contributions | $1.1m and $0.65m; $1.0m and $0.69m | $5.0m and $4.26m; $5.0m and $3.99m |
| 2 | General expenses as a share of earned premium, 2022 to 2026; per average policy in force | Ledger: general expenses | 13.00% every month; $224 to $328; $214 to $317 | 13.3% to 10.6%, $225 to $263; 13.6% to 10.7%, $225 to $261 |
| 3 | Electric cars' share of the cars insured on July 1, 2025; of model year 2026 | Vehicles, and everything downstream | 2.90%, 13.1%; 2.84%, 13.0% | 1.73%, 4.9%; 1.66%, 4.9% |
| 4 | Split shares of fault that are multiples of 5; on tens or 25/75 | Claims, liability payments, subrogation | 19.2%, 11.7%; 19.9%, 11.3% | 100%, 90.8%; 100%, 91.5% |
| 5 | Median tenure on the first day of claims adjusters; of supervisors | `employee.hire_date` | 13.9, 4.4 years; 10.7, 13.9 years | 3.5, 14.7 years; 3.9, 17.6 years |
| 6 | Premium taxes, licenses and fees as a share of premiums written | Ledger: premium taxes | 0.50%; 0.50% | 0.56% to 0.58% (about $30,000 to $34,000 a year of fee); 0.56% to 0.59% |
| 7 | Exposure rows running past the start of their term's next endorsement | Exposure, renewals | 0; 0 (2 in a rebuild with the other fixes) | 0; 0 |
| 8 | Lone injury features whose first reserve falls between the nominal reserve's most and the formula reserve's least | Reserve transactions, case reserves | 10; 7 (11 and 15 on seeds 23 and 42) | 0; 0 |
| 9 | Renewals taken as offered but written at another premium | Renewals, premium | 0; 0 (1 on seed 42 after the other fixes) | 0; 0 |

**1. Prairie Path Casualty held less than Illinois' minimum surplus.** Confirmed.

- **What was wrong.**
  - Each subsidiary opened with half a year's premium in force as surplus: $1.1 million for Prairie Path.
  - The parent paid capital in only when a company wrote more than three times its surplus. A company this small
    never got there while it lost a third of its surplus.
  - Prairie Path ran below the $1.5 million of capital and surplus Illinois requires of a stock casualty company
    (215 ILCS 5/13) from its opening until 2025.
  - The smallest real Illinois auto writers held $11 million to $24 million at the end of 2025.
- **What changed.**
  - Every company opens with at least $5 million (`ledger.OPENING_SURPLUS_MIN`).
  - At a quarter end the parent also tops a company up to $3 million, twice the minimum (`ledger.CAPITAL_FLOOR`), with
    the same contribution entries.
  - The validator checks the opening and that every company holds more than $1.5 million at every month end.
  - The group opens with $32.0 million of surplus and writes 1.4 to 2.0 times it in net premium a year.
- **What remains.**
  - The floor is tested at quarter ends, so a company can dip below $3 million between them (Lakefront Preferred to
    $2.9 million at the end of 2022, paid back in January), never below $1.5 million.
  - Risk-based capital is not computed.

**2. General expenses were a fixed share of earned premium.** Confirmed.

- **What was wrong.** Account 6200 was exactly 13% of each month's earned premium for every company, so the cost per
  policy rose 46% from 2022 to 2026 with the rate increases, while pay rose 17% and the book 10%.
- **What changed.** General expenses are built up each month from what drives them (`ledger.GENERAL_EXPENSE`,
  `general_expenses`):
  - $1 million a year of group overhead, shared by earned premium;
  - $85 a year for each policy in force at the month end;
  - $250 for each new-business policy;
  - $14 for each quote, shared by new business;
  - 1.5% of earned premium.

  The first three are at the year's pay level. Policies in force are counted as the books knew them at the month end
  (`ledger.known_in_force`): a cancellation or endorsement booked later, though dated earlier, does not count yet. 2022
  comes to 13.3%, about the old share. The ratio then falls to 10.6% as rates outran costs, and the underwriting expense
  ratio falls from 20.3% to 18.0% of written premium. The validator recomputes the build-up from the published
  premium transactions, exposure and quotes.
- **What remains.** The unit costs are assumed. Advertising does not follow the market cycle, and there is no separate
  cost for agency appointments or terminations.

**3. Electric cars were about twice their real share.** Confirmed.

- **What was wrong.**
  - The catalogue's weights, read off Chicago crash records, put electric models above the national sales share.
  - The income tilt that sends them to richer households was measured against $85,000 rather than the area's average
    household (about 1.3 times that), which lifted the whole book's share about 1.4 times.
- **What changed.**
  - Each model year from 2018 is anchored to the U.S. battery-electric share of new-vehicle sales (Kelley Blue Book and
    Argonne) times 0.8 for Illinois (Experian: 8.4% against 10.5% in the third quarter of 2025;
    `config.EV_NEW_SHARE`, `EV_AREA_SHARE`, `refdata.anchor_ev_share`).
  - The tilt is centred on the area's average household (`config.EV_INCOME_NORM`).
  - The validator holds the share of cars insured in mid-2025 between 1.0% and 2.6% (U.S. 1.71%), and that of the
    2026 model year between 2% and 8%.
- **What remains.** The national sales share stands in for each model year's share. Used electric cars are as common in
  each model year as new ones were.

**4. Shares of fault were spread evenly over odd percents.** Confirmed.

- **What was wrong.** A split crash's share was drawn uniformly over 51–99 or 5–49, so 63% or 84% were as common as 70%
  or 80%.
- **What changed.**
  - Splits are drawn from round steps (`config.FAULT_SHARE`): mostly 60/40, 70/30, 75/25, 80/20 and 90/10, a few at
    the fives between, none on odd percents and none at 50 (Illinois' 51% bar).
  - The means are kept: 74.5% at fault and 25.6% not, against 75% and 27%.
  - The expected loss uses the same points (`truth._fault_points`).
  - The validator checks that every split is a multiple of 5 and at least 80% are on tens or 25/75.
- **What remains.** An even 50/50 split, common in practice, is still not drawn: under the bar both drivers would then
  recover half, a crash the model does not have ([limitations.md](limitations.md)).

**5. The first day's claims roster had entry-level adjusters with veterans' tenure.** Confirmed.

- **What was wrong.** Every first holder had held their desk 200 to 6,000 days, whatever the title, so desk adjusters
  had a median of 14 years (default) and a supervisor four.
- **What changed.**
  - The first holder's tenure follows the title (`payments.OPENING_TENURE_DAYS`): an adjuster three months to six
    years, a senior adjuster three to sixteen, a supervisor five to twenty, the manager ten to twenty-five.
  - The validator checks the ranges and that the median adjuster is junior to the median senior adjuster.
- **What remains.** Promotions during the extract are not modeled: a desk is filled from outside.

**6. Illinois' theft prevention fee was missing.** Confirmed.

- **What was wrong.** Only the 0.5% privilege tax was booked. Each insurer writing private passenger auto in Illinois
  also pays $1 a year for each earned car-year with physical damage cover (20 ILCS 4005/8(d)).
- **What changed.**
  - A twelfth of $1 is accrued each month for each car with collision or comprehensive cover in force at the month
    end, as the books then knew it (`ledger.THEFT_FEE_PER_CAR_YEAR`).
  - It is paid with the privilege tax return on March 15.
  - The validator recomputes it.
- **What remains.**
  - The return's own count of earned car-years is not trued up against the monthly accruals.
  - Illinois' market-wide ratio of taxes, licenses and fees (1.3–2.1%) also holds out-of-state insurers' retaliatory
    taxes and payroll taxes, which this domestic company's ledger does not book there.

**7. A second replacement for cars written off together did not re-rate the first.** Confirmed (found while fixing).

- **What was wrong.**
  - When every car on a policy was written off at once and more than one was replaced, each replacement joined within
    the same period.
  - The first was rated alone, without the multi-car discount, and kept that rating after the next arrived.
  - In a rebuild with the other fixes, the renewal offer of one such policy, priced from the books, came to $2,436.76
    while the renewal was written at $2,316.06, and two renewal checks failed.
- **What changed.**
  - Only the first replacement joins within the period. The next arrives as an endorsement that re-rates every car on
    the policy (`simulate._simulate_rows`).
  - The validator checks that no exposure row runs past the start of its term's next endorsement. The ledger's count of
    cars in force relies on this.
- **What remains.** Nothing known.

**8. A formula injury reserve at 2021's costs could be set as low as the nominal one.** Confirmed (found checking
more seeds).

- **What was wrong.**
  - An adjuster's judgment moved a table reserve (the formula one, or the nominal one) by an unbounded log-normal
    factor.
  - At 2021's costs the $12,000 formula injury reserve is $7,920, and a draw of about −2.7 standard deviations takes it
    to $3,450, the nominal reserve's level.
  - After the first seven fixes, seeds 7, 23 and 42 each had a represented injury claim from late 2021 still at
    $3,400 to $3,500 three business days after the attorney's letter. It looked unpursued, and the check that such a
    reserve is raised off the nominal one failed.
  - Each audited build had 7 to 15 lone injury features opening between the two table reserves.
  - Seed 11's failure was the check's own. A third claimant's reserve was held at the $2,616 left of the $50,000
    per-accident limit after the other two claimants were paid, and could not be raised.
- **What changed.**
  - Judgment moves a table reserve by at most 2.5 standard deviations, a factor of about 2.1 either way
    (`claims.TABLE_JUDGMENT_MOST`, `claims._judged`). The formula injury reserve never falls below about $3,700.
  - A draw beyond the bound is folded back inside it rather than cut off. A cut, tried first, piled those draws on the
    bound. At 2026's costs the underinsured motorist formula reserve's bound rounds to $25,000, the limit commonly left
    after the other driver's insurer pays, and seed 11 then failed the check that no reserve sits there before the
    tender.
  - The validator checks that no lone injury feature opens between the nominal reserve's most and the formula
    reserve's least at the crash date's costs.
  - The attorney's-letter check spares a reserve whose accident has used up its per-accident limit.
  - In the default run the opening case reserves are $1.28 million ($1.29 million), and the group's surplus is $23.6
    million at the end of 2024 and $36.0 million at the end of 2026 ($23.7 million and $36.1 million). Little else
    moves.
- **What remains.** The bound is assumed. Real adjusters' first reserves on unusual files can sit further from the
  company's averages.

**9. A renewal issued before an earlier write-off was reported dropped a car its offer still counted.** Confirmed
(found checking more seeds).

- **What was wrong.**
  - One car on a seed-42 policy was written off in December 2022 and reported only in July 2023, so the term was
    re-rated from its start on the report day, and its later changes waited for that day.
  - A second car was destroyed in February and reported in March, and a replacement came in April.
  - The May offer, made from the books as they stood, listed three cars at $1,196.74.
  - The renewal was issued from the same books without the destroyed car, at $836.67, and was taken as offered. The
    check that such a renewal is written at the offered premium failed.
  - The rule that left the car off was meant for a car reported on the rating day of a renewal rated on its first
    day, whose books are those of the day before.
- **What changed.** Only a car reported after the books' day and by the rating day is left off the renewal as issued
  (`simulate._unbooked_changes`). The policy's renewal is now written at the offered $1,196.74, and the re-rating on the
  report day takes $507.14 back.
- **What remains.**
  - The re-rating on the report day is booked as one endorsement named for the late write-off. The destroyed car and
    its replacement are in its amount, but not in its reason.
  - Changes made while a term waits for a late report are not booked until that report, as before.

## Audit of a43648e (5 December 2026)

An audit of `main` at `a43648e` (after PR #33, the fixes for the audit of v1.1.19; report in
[realism-audit-a43648e.md](realism-audit-a43648e.md)) rebuilt the default run and seed 101, which matched their
content hashes and passed all 406 checks, and replayed billing, claim routing and underinsured motorist reserves
with fixed inputs.

It looked for records that a later event rewrites, or that act on something not yet known: billing draws that
move when a later bill is added, files moved to the total-loss unit before the car was valued, and reserves capped
by a payment the other insurer had not yet made.

It reported four findings: one high, two medium and one low. All four are **confirmed and fixed**. It also asked
that the samples' README say which edition they show; it now does.

"After" figures are from the default run after these changes (content hash `e43e21c78330bed5`) and seed 101
(`22b704b258e8088f`). Both pass all 411 checks, as do seeds 7, 11, 23 and 42. Claims, payments and loss ratios are
unchanged (69.7% overall); bills, receipts, notices, premium transaction processing days, case reserves on
underinsured motorist claims and claim transfers change.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | Receipts through March 7, 2023 of the audit's two-term replay changed by a \$50 endorsement on May 16 | Bills, receipts, notices, ledger | 3 of 4 moved, 1 more removed | 0 of 4 (and none of 60 households' bills, payments, refunds and notices, after a later endorsement or cancellation) |
| 2 | Transfers to the Total Loss and Theft Unit before the car was valued | Claim assignments, claim office | 2,096 of 2,438; 2,070 of 2,345 | 0 of 2,389; 0 of 2,297 |
| 3 | Underinsured motorist features with a reserve at the eventual net limit before the other insurer tendered; the audit's opening reserve with a \$25,000 or \$45,000 offset still to come | Case reserves | 5; 1; \$7,500 or \$5,000 | 0; 0; \$7,500 either way, reviewed to \$5,000 the day of the tender |
| 4 | The explanation of underinsured motorist claims opened at notice | Documentation | | Corrected |

**1. A later endorsement rewrote earlier receipts.** Confirmed.
- **What was wrong:** billing drew each kind of draw (whether a bill is paid late, how late, a returned draft, a
  refund's timing) as one block from a single stream, one draw per bill in the order of the schedule. A bill added
  later (an endorsement, a cancellation's refund) lengthened a block and shifted every draw after it, so payments,
  late fees and returned drafts already in the books moved. In the audit's replay a \$50 endorsement in May moved
  three January and February receipts and removed a March one.
- **What changed:** every billing draw is keyed to what it is for (`refdata.keyed`, a counter-based hash of the
  seed, the purpose and the keys): a household's way of paying to the policy; a bill's payment, lateness, returned
  draft and redraft to the bill, identified by its term and instalment, and an endorsement's own bill also by the
  day the endorsement took effect, so two changes of one term are two bills; a settlement to its term; a refund to
  the change or settlement it repays; the gaps in invoice numbers to the bill. The premium ledger's processing days
  and the customer notices are keyed the same way (`tables._transactions`, `_communications`). A later event
  adds its own records and leaves the ones before it as they were: bills, their numbers and IDs, payments,
  late fees, returned drafts, refunds and notices. `tests/test_audit_a43648e.py` replays 60 households on all three
  plans, settled and not, with an endorsement and, separately, a cancellation after the earlier date.
- **What remains:** this holds for one simulated book cut at two dates. `generate.py --valuation` with another
  date simulates another book (the horizon sets who is in it), so its records differ throughout.

**2. Total-loss transfers before the car was valued.** Confirmed.
- **What was wrong:** routing found a car a total loss three business days after its feature opened (or at an
  earlier payment), while claims valued it 3 to 10 business days after the opening. Most transfers to the Total
  Loss and Theft Unit came before the valuation, by six days at the median.
- **What changed:** routing reads the valuation day itself (`payments.routing`, from claims' `value_day`): the file
  moves the day the car is valued (the next business day if it is not one), with theft known from the report and
  catastrophe and injury claims staying where they are. The day is published as `claim_feature.total_loss_date`
  (3,800 valued total losses on the default run, 3,634 on seed 101), and `validate.py` checks the transfer against
  it, and the reserve that day against the settlement, whether or not the valuation wrote a reserve row (one that
  found the reserve already at the settlement writes none: 528 of 3,759 on the default run). The routing fixture
  values a car on the tenth business day after its feature opened; it stays with its field office through the ninth.

**3. Underinsured motorist reserves capped by a payment not yet made.** Confirmed.
- **What was wrong:** the other insurer's payment came off the claim's limits from the day it opened, although the
  tender was drawn later and only decided when the amount was shown. A larger payment still to come lowered the
  opening reserve and the share of the accident's limit.
- **What changed:** the tender is drawn first, once for the accident (`claims.tender_days`): a business day after
  its first underinsured motorist feature opens and before the company's first loss payment on any of them. Until
  then reserves stay within the policy's own per-person and per-accident limits; from the tender, within those
  limits less what that insurer paid, with a reserve review that day where that lowers a reserve, the accident's
  claimants sharing what is left. A claimant who presents after the tender opens with it known. The day is published as
  `claim_feature.other_insurer_payment_date` (42 of 47 claims by the valuation date on the default run; 43 of 48 on
  seed 101). In the audit's fixture the reserves before the tender are the same whatever the offset to come.

**4. The explanation of underinsured motorist claims opened at notice.** Confirmed. The answer to finding 8 of
the audit of v1.1.19 described such a claim as the insured's car, without collision cover, written off by the
other driver, as if underinsured motorist cover paid for the car. It covers the insured's injuries. The claim is
set up at notice because the insured's first call takes the wrecked car off the policy (with no collision cover,
it has no damage claim) or reports a death; the injury claim is the first set up that day. Those opened within a
week are fractures, head or spinal injuries and lacerations. The answer is corrected, and the validator counts
these claims by that first call, not by the absence of a damage feature.

## Audit of v1.1.19 (5 December 2026)

An audit of `main` at `c0b0cf4` (after PR #30, the code released as v1.1.19; report in
[realism-audit-v1.1.19.md](realism-audit-v1.1.19.md)) rebuilt the default run and seed 101. Both matched their
content hashes and passed all 391 checks.

It looked for information a point-in-time extract should not hold: records that told what would happen later
(a notice of cancellation or a final balance only for the households that would lapse, renewal keys minted only for
the offers that would be taken, an investigator chosen on when they would leave), records pulled across the
valuation date, and amounts that ignored what the file showed (injury reserves that took no notice of attorneys,
suits and payments; underinsured motorist claims opened with the other insurer's payment known).

It reported 23 findings: six high, eleven medium and six lower. All 23 are **confirmed and fixed**.

"After" figures are from the default run after these changes (content hash `b2bc9cdb365df5ef`) and seed 101
(`6b2540ed30cdd966`). Both pass all 406 checks, as do seeds 7, 11, 23 and 42.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | Returned bank drafts (2022 on) with a notice of cancellation the day they came back: canceled for non-payment, reinstated, cleared when taken again | Customer contacts | 979 of 979, 275 of 275, 0 of 5,692; 1,014 of 1,014, 278 of 278, 0 of 5,684 | 1,036 of 1,036, 269 of 269, 5,686 of 5,686; 1,015 of 1,015, 259 of 259, 5,781 of 5,782 (the other on a term that had ended) |
| 2 | Standing non-payment cancellations with a final balance within 14 days (reinstated ones: none either way) | Bills | 4,014 of 4,030; 4,128 of 4,146 | 0 of 4,080 (median 31 days); 0 of 4,102 |
| 3 | Endorsements booked on the last business day of 2022 to 2026 | Premium transactions, ledger, commission | 49, 57, 54, 48, 162; 140 in 2026 | 56, 61, 62, 58, 68; 50, 60, 37, 55, 73 |
| 4 | Monthly renewals with the second instalment billed on or before the first's due date; bank-draft renewals' first draft, days after the renewal date | Bills, receipts | 37,179 (42.2%), 10; 36,854 (42.0%), 10 | 0, 0; 0, 0 |
| 5 | At-fault injury features raised after an attorney's letter (median days from the letter); suits and interim payments before the raise; precautionary features cut after the attorney | Case reserves | 319 (74 days), 6, 29, 66 of 1,035; 263 (75 days), 7, 37, 66 of 1,004 | 243 (3 days), 0, 0, 0 of 1,009; 234 (3 days), 0, 0, 0 of 951 |
| 6 | New policies' first cars (2022 on) with delivery miles; fourth-quarter next model year | Vehicles, exposure, premium | 15 (0.04%), 0; 11 (0.03%), 0 | 1,339 (3.4%), 172; 1,263 (3.3%), 163 |
| 7 | Denied collision features opened at \$250 | Case reserves | 27 of 27; 28 of 28 | 0 of 17; 0 of 32 |
| 8 | Underinsured motorist features opened within a week of the crash; open ones with the other insurer's payment filled in | Claim features | 57 (80.3%), 14 of 14; 47 (81.0%), 6 of 6 | 5 (8.3%), 4 of 12; 14 (25.0%; 7 of them on claims with no other coverage, set up at notice), 3 of 9 |
| 9 | Bulk reserve's reported losses rising after full reporting, accident years 2022 to 2024 | IBNR, ledger | +\$12,985, +\$15,842, +\$11,367; +\$3,518, +\$18,034, +\$22,986 | +\$1,785, +\$1,960, +\$3,112; +\$5,510, +\$1,496, +\$1,752 |
| 10 | Cars or policies that left still financed past the loan's last payment | Vehicles, gap cover | 558; 524 | 0; 0 |
| 11 | Quote revisions removing a driver that left the premium unchanged; adding one | Quotes | 887 of 887, 1,115 of 1,528; 829 of 829, 1,088 of 1,495 | 0 of 855, 0 of 439; 0 of 820, 0 of 417 |
| 12 | Third-party claimants' mean age in 2022 and 2026; aged 16 to 19 in 2026 | Claimants | 47.3, 51.5, 0; 46.5, 51.0, 0 | 44.4, 43.7, 132; 43.5, 44.3, 109 |
| 13 | Company non-renewals first told they would move to another company (on a record already known) | Contacts, renewal offers | 100 of 533 (99); 101 of 521 (95) | 2 of 527 (0); 6 of 541 (0) |
| 14 | Unrevised renewals rated on their effective date with no change by the customer that the replay sees | Terms, exposure rows | 731 of 17,424; 695 of 17,212 | 180 of 16,931 (early loan payoffs, the customer's choice); 154 of 16,695 |
| 15 | Telematics scores of a window after the customer left, applied to a renewal | Exposure rows | 10 (7 policies); 12 | 0; 0 |
| 16 | Same-day pairs in which the crash is numbered before the roadside call | Claim and feature keys | 0.646; 0.649 | 0.504; 0.499 |
| 17 | January 2026 renewals numbered below December 2025's new business (median) | Term and exposure keys | 51.8%; 41.9% | 0.0%; 0.0% |
| 18 | Files referred in the 180 days before an investigator left, held by them: closing before they left, after | Special investigations | none left (latent); 12 of 19, 0 of 5 | none left; 16 of 24, 0 of 2 (assigned at random on referral; files open on the day they left were handed over) |
| 19 | Company non-renewals at five years on the renewal date but four on the offer date | Renewal offers | 25 of 533 (20 without a statutory ground); 19 of 521 (14) | 1 of 527 (0); 1 of 541 (0) |
| 20 | Unclaimed property notices to insureds (of them, in July and August 2026) | Contacts | 9 (6); 7 (4) | 11 (7); 14 (10) |
| 21 | Prairie Path Casualty's share of the 2026 catastrophe treaty's cost, against its share of physical damage premium (gross; net of the quota share) | Reinsurance | 10.7% (7.2%, 5.5%); 10.3% | 7.7% (7.8%, 6.0%); 7.2% (7.6%, 5.8%) |
| 22 | Open total losses not yet valued showing the owner keeping the wreck, or the car removed as a total loss | Claim features, vehicles | 2, 11; 2, 21 | 0, 0; 0, 0 (cars removed as a total loss after valuation: 7; 6) |
| 23 | Stale documentation | Documentation | | Corrected |

**1. A notice of cancellation only for the households that would lapse.** Confirmed.
- **What was wrong:** a returned bank draft got its `Notice of Cancellation` the day it came back only when the
  simulation had already decided that the household would stop paying. Every returned draft that went on to clear
  when taken again had none, so the notice told who would lapse with no error.
- **What changed:** every draft the bank returns, on a term in force and not in a reinstatement lapse, gets its
  returned-payment notice and its notice of cancellation the day it comes back. The notice is withdrawn when the
  draft taken again clears, as before for mailed bills.

**2. A final balance only for the cancellations that would stand.** Confirmed.
- **What was wrong:** after a non-payment cancellation the account was settled (unpaid bills canceled, a final
  balance billed) the next business day, but only if the household would not be reinstated. A final balance
  within days of the cancellation meant the policy would never come back, and a year-end cut showed it before the
  reinstatement window had closed.
- **What changed:** the account is held until the 30-day reinstatement window has closed (`billing.reinstatement_window_closes`,
  the next business day on or after it), reinstated or not. A household reinstated in the window is settled as
  before; one that is not gets its final balance after the window, whatever happens next.

**3. Changes pulled onto the valuation date.** Confirmed.
- **What was wrong:** a change or cancellation that took effect by the valuation date but would have been keyed
  after it was booked on the valuation date itself. December 31, 2026 had 162 endorsements against about 50 on the
  last day of earlier years, and a book cut at the end of 2024 differed from the same simulation's 2026 book.
- **What changed:** a change is booked when it is keyed, without exception. One keyed after the valuation date is
  on the policy records (exposure rows, vehicles, drivers) from its effective date, as the household reported it,
  and is not in `premium_transaction`, the ledger or the commission statements yet: the same as every December's
  late changes, booked in January. `validate.py`'s earned-premium check allows for the premium of those changes
  earned by the valuation date.
- **Not adopted:** hiding the change from the policy records until it is keyed. The records hold what the household
  told the company, and a real extract shows a change on the policy before accounting books it. Now listed in
  [limitations.md](limitations.md).

**4. Two monthly bills out at once.** Confirmed.
- **What was wrong:** a renewal's first bill is due 10 days after the renewal date, and its second instalment was
  issued 20 days before it fell due a month after the renewal date, so 42% of monthly renewals had their second
  bill out on or before the first's due date. A bank-draft renewal's first draft was taken 10 days late.
- **What changed:** an instalment is issued 20 days before it falls due but never before the instalment before it
  has fallen due (`billing._issue_days`). On the bank-draft plan the first instalment of a renewal falls due, and
  is drafted, on the renewal date.

**5. Injury reserves that ignored attorneys, suits and payments.** Confirmed.
- **What was wrong:** an at-fault injury feature opened on the nominal reserve was raised 30 to 150 days in,
  whatever happened in the file: an attorney's letter, a suit or even a partial payment could come first. A
  precautionary feature could be cut to the nominal reserve after the claimant had hired an attorney.
- **What changed:** an attorney's letter of representation or a suit brings a review within three business days
  that raises the reserve, and a payment is preceded by one (`claims._presentation`). A precautionary feature whose
  claimant is represented is not cut while represented, and one already cut is raised again. The validator counts
  the three days as business days (a letter dated the Sunday before Thanksgiving is reviewed the Monday after).

**6. New policies' cars were never new.** Confirmed.
- **What was wrong:** the v1.1.18 fix made a quarter of the cars bought during a policy new, but a new policy's
  first cars were all drawn from the in-force fleet: 0.04% had delivery miles.
- **What changed:** a household shopping because it has just bought a car new is common. About one new policy in
  twenty (more in richer households; `config.NEW_BUSINESS_NEW_CAR`, ASSUMED) starts with a car bought new the day
  the policy was written, of the model year then on sale (the next one from October), and financed or leased as a
  new car is.

**7. Denied collision claims all opened at $250.** Confirmed.
- **What was wrong:** a claim denied at the desk opened every feature on the same $250 floor, which only denied
  claims used.
- **What changed:** a denied claim opens on its coverage's ordinary first-notice reserve, like any other, and is
  closed within 35 days without a payment. The validator checks that no one amount opens more than half of a
  coverage's denied features.

**8. Underinsured motorist claims opened at the crash, with the other insurer's payment known.** Confirmed.
- **What was wrong:** an underinsured motorist feature opened on the bodily injury lag (80% within a week), and
  `other_insurer_payment` was filled in from the day it opened, even while nothing had been paid.
- **What changed:** underinsured motorist cover is excess over the at-fault driver's liability limit (215 ILCS
  5/143a-2), claimed once treatment shows the injury is worth more: its own lag, a median of about two months, an
  eighth within a week (ASSUMED). The other insurer tenders its limit on a business day between the opening and the
  company's first loss payment (`claims.tender_days`, ASSUMED), and `other_insurer_payment` is blank until then.
- **What remains:** an injured insured's underinsured motorist claim is set up at once when their first call is
  to take the car the other driver wrecked off the policy (with no collision cover, it has no damage claim) or to
  report a death: that call is the claim's first notice. On seed 101 eight of the fourteen opened within a week are
  on such claims (fractures, head or spinal injuries and lacerations); the validator counts them apart. (Corrected
  after the audit of a43648e: the first answer read as if the cover paid for the car.)

**9. Deductible reimbursements in the bulk reserve's reported losses.** Confirmed.
- **What was wrong:** `ibnr_estimate.reported_incurred` counted `Deductible Reimbursement` payments, which pass part
  of a subrogation recovery on to the insured, without the recovery. Mature physical damage years jumped after
  they were fully reported, and the Cape Cod a priori rose by 50 to 77 basis points.
- **What changed:** reported losses leave deductible reimbursements out, as they leave out salvage and
  subrogation.

**10. Loans past their last payment when the car left.** Confirmed.
- **What was wrong:** v1.1.18 recorded lease buyouts when a car or policy left, but not a loan's last payment, so
  558 cars left the book still financed past maturity.
- **What changed:** a loan whose last instalment came by the day the car or the policy leaves (by the valuation
  date) is paid off then (`simulate._settle_buyouts`), its lienholder and gap cover with it.

**11. Removing a driver never changed a quote.** Confirmed.
- **What was wrong:** a quote revision that took a driver off removed an adult rated on no car, which the rating plan
  does not price, so the premium never moved; the data dictionary said it did.
- **What changed:** a driver revision is one the plan prices. A driver added is the household's only driver under 25
  without a car of their own, and brings the occasional youthful operator surcharge; a driver removed is such a
  driver still listed on the earlier version, which carried the surcharge on its least valuable car.

**12. Claimants growing older every year.** Confirmed.
- **What was wrong:** third-party claimants were born uniformly from 1945 to 2005 whatever the accident year, so
  their mean age rose four years from 2022 to 2026 and no claimant of 2026 was a teenager.
- **What changed:** a claimant's age at their first loss is drawn from fixed age bands, 16 to 90
  (`payments.CLAIMANT_AGE_BANDS`, ASSUMED from crash-involvement shares), and the birth date follows from it.

**13. Notices of transfer before a non-renewal.** Confirmed.
- **What was wrong:** the pre-renewal review moved policies to another company on their score without looking at
  the underwriting review, so a fifth of the company non-renewals had just been told they would move, on a record
  the company already had.
- **What changed:** a policy the underwriting review would flag on the review day, on what was known then, is left
  where it is; whether it is renewed at all is decided with its offer.

**14. The company's own renewal changes re-rated the renewal.** Confirmed.
- **What was wrong:** a loan's scheduled payoff, a lease's buyout and a deductible stepped down as the car lost value
  were made after the offer, so a renewal taken as offered was re-rated on its effective date as if the customer had
  changed it.
- **What changed:** what the company changes itself, all known on the offer day, is applied first and priced in the
  offer (`simulate._scheduled_at_renewal`); only the customer's own changes re-rate a renewal. The offer judges a
  contract's end from its own dates and takes the car's value as valued when the offer was made, so it is the same
  with the whole later history (`RenewalTimelineTest`). A renewal issued before the company learned of a write-off
  is written as offered: its cars as the books held them on the rating day, the lost car included, with these
  changes made to them too (`simulate._as_booked`).
- **What remains:** the renewals still rated on their effective date with no change the replay recognizes are early
  loan payoffs, a customer's choice at the renewal, which the replay does not see.

**15. Telematics opt-outs on the scoring day.** Confirmed.
- **What was wrong:** a customer could leave the programme on the first day of a scoring window, the day the window
  before was scored for the renewal, so the discount ran through a term after they had left.
- **What changed:** a customer leaves on a later day of the window (`telematics.dropout`); no one leaves a one-day
  window.

**16. Keys that told the peril.** Confirmed.
- **What was wrong:** claims and features of a day were numbered in the order they were generated, so a crash came
  before a roadside call of the same day 65% of the time and gap features first.
- **What changed:** within a day, claims and the claims a feature opens on come in random order; a claim's features
  opened together stay together, in feature order.

**17. Renewal keys minted at the offer.** Confirmed.
- **What was wrong:** `policy_term_id` and `exposure_id` were numbered by the offer date, but only renewals the customer
  went on to take have a term, so a January renewal numbered among December's new business told the outcome.
- **What changed:** a term is numbered when issued (new business when bound, a renewal when it takes effect), and
  its exposure rows no sooner (`identifiers.term_issued`, `exposure_issued`).

**18. Special investigators chosen on their future.** Confirmed.
- **What was wrong:** a file went to an investigator still employed when it would close, a choice made with the
  close date and the investigator's leaving date.
- **What changed:** a file goes to an investigator at work on the referral day and the next business day, at random;
  if they leave before the file closes, it is handed to one at work on their last day (`claim_files._siu_holder`).
  The claims manager takes a file only while both desks are vacant.

**19. The five-year protection judged on the offer date.** Confirmed.
- **What was wrong:** 215 ILCS 5/143.19.1 protects a policy in force five years or more from non-renewal on
  accidents alone, but the review counted the years to the offer date.
- **What changed:** the years are counted to the renewal date, which the expiring term completes.

**20. Unclaimed property notices cut by the valuation date.** Confirmed.
- **What was wrong:** an insured's notice of an uncashed check was sent only if the check would be reported by the
  valuation date, so a mid-year cut dropped notices already sent.
- **What changed:** the notice goes 60 days to a year before the check would be reported, whether or not that falls
  by the valuation date.

**21. The catastrophe treaty's cost on gross premium.** Confirmed.
- **What was wrong:** each company's share of the treaty's cost was its gross premium of every line, so the
  non-standard company paid about twice its share of the physical damage the treaty protects, before its quota
  share.
- **What changed:** the companies share the treaty's cost by the physical damage premium each has in force when it
  incepts, the quota-shared company's net of its 25% cession (`reinsurance.CAT_EXPOSED_GROUP`).

**22. Total-loss findings before the car was valued.** Confirmed.
- **What was wrong:** an open total loss could show the owner keeping the wreck, and the car removed as a total loss,
  before the company had valued the car.
- **What changed:** both are the company's findings once it has valued the car (3 to 10 business days after the
  feature opens) or closed the feature. A car lost before then shows `Destroyed or Stolen`.
- **What remains:** a valuation that leaves the reserve where it was writes no reserve row, so the replay still
  counts a few valued total losses as unvalued. The validator judges by timing instead.

**23. Stale documentation.** Confirmed. The README's vehicle valuation (condition and odometer move a car's value)
and license plates, and the under-16 claimants passage in `docs/limitations.md`, are corrected.

## Audit of v1.1.18 (4 December 2026)

An audit of `main` after PR #26 (`30514bc`, called v1.1.18; report in
[realism-audit-v1.1.18.md](realism-audit-v1.1.18.md)) rebuilt the default run and seed 101. Both matched their
content hashes and passed all 343 checks.

It was wider than the earlier audits. Four reviews covered claims operations, finance and capital, underwriting and
billing, and vehicles, drivers and telematics. A research pass benchmarked the book against Erie Insurance, Illinois
and Midwest regional carriers, the NAIC's and the Texas Department of Insurance's expense data, and Illinois law.

It reported 21 findings: three high, eight medium and ten lower. The last of them is an Illinois notice rule the
research turned up. All 21 are **confirmed and fixed**.

Two benchmark observations are **agreed, now documented** rather than changed:
- Telematics scores never raise a premium.
- Agents earn no profit-sharing commission.

"After" figures are from the default run after these changes (content hash `3e92e80f97e88422`) and seed 101
(`59ad94ca95169c25`). Both pass all 391 checks, as do seeds 7, 11, 23 and 42.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | Renewed offers with a renewal booking or bill before the renewal date (other outcomes: none either way); renewal premium booked in December 2025 and 2026 | Premium transactions, bills, receipts | 150,603 of 150,639, \$4.10m and \$0.10m; 150,228 of 150,260, \$4.19m and \$0.11m | 0 of 150,035, \$3.81m and \$4.12m; 0 of 149,636, \$3.68m and \$3.81m |
| 2 | At-fault injury features opened at \$3,500 or less that were ever paid | Case reserves | 0 of 1,997; 1 of 1,978 | 702 of 1,527; 587 of 1,354 |
| 3 | Cars bought during a policy (2022 on) that were new; fourth-quarter purchases of the next model year | Vehicles, exposures, premium | 1.7%, 0; 1.7%, 0 | 27.5%, 1,389; 27.0%, 1,386 |
| 4 | Unrevised renewals rated on the offer date but written at another premium | Terms, exposure rows, bookings | 16,197; 16,141 | 0; 0 |
| 5 | Renewals taken as offered with a stale occasional-youthful surcharge: offer / written premium | Renewal offers | 1.184 (270); 1.146 (291) | 1.000 (232); 1.000 (262) |
| 6 | Assignments to injury-unit adjusters dated before the claim's first injury feature | Claim assignments, office, approvers | 707; 643 | 0; 0 |
| 7 | Settled total losses: first reserve equal to the settlement; settled the day they opened | Reserves, settlement dates | 471, 131; 513, 135 | 17, 0; 11, 0 |
| 8 | Same-day settlements above the approver's authority | Payment approvers | 67; 73 | 0; 0 |
| 9 | Lakefront Preferred, highest twelve-month net written premium / surplus at a month end | Ledger capital | 12.6×; 19.0× | 3.9×; 3.6× (contributions \$8.8m; \$7.1m) |
| 10 | Adjustment expenses / earned premium, 2022 to 2026 | Ledger | 3.6% to 5.0%; 3.8% to 4.5% | 9.3% to 11.8%; 9.7% to 12.1% |
| 11 | Replacements of handed-back leases: leased, new | Vehicles, lienholders | 1.2%, 2.0%; 0.9%, 1.4% | 42.1%, 85.2%; 45.3%, 85.3% |
| 12 | Total-loss rentals paid more than 10 days past settlement | Rental payments | 257; 243 | 0; 0 |
| 13 | Roadside calls reported more than 30 days late and paid to the tow company | Roadside payees | 95; 93 | 0; 0 |
| 14 | Bulk reserve change in January 2025 and 2026 | IBNR, ledger | −\$171,201, −\$92,859; −\$65,094, −\$31,354 | +\$22,513, −\$15,406; +\$5,920, +\$11,815 |
| 15 | Paid-in-full bills paid 5 and 6 days late | Bills | 653, 2,668; 650, 2,598 | 879, 755; 879, 718 |
| 16 | Bought-out leases still `Leased` after the policy ended | Vehicles | 28; 19 | 0; 0 |
| 17 | 72-to-84-month loans on cars 12 or more years old; loans under \$3,000 | Answer key loans, gap | 196, 58; 211, 66 | 0, 0; 0, 0 |
| 18 | Telematics trips a day, 99th percentile; correlation of trip length with miles | Telematics scores | 12.9, 0.06; 13.3, 0.06 | 5.0, 0.85; 5.1, 0.85 |
| 19 | `Prior Carrier Report` accidents on or after the driver joined | Driver incidents | 41; 50 | 0; 0 |
| 20 | Stale published figures | Documentation | | Refreshed |
| 21 | Renewals moved to another company (from March 21, 2022) with a notice 60 or more days ahead | Contacts, review timing | 0 of 4,572; 0 of 4,473 | 4,585 of 4,585; 4,565 of 4,565 |

**1. Renewals booked and billed before they are taken.** Confirmed.
- **What was wrong:** a renewal's `Renewal` transaction was processed on its rating day, and its first bill went out the same day. But only renewals the customer went on to take have a term. So an offer with a booking or a bill weeks before the renewal date was, without exception, one the customer would accept. That was a leak no extract valued before the renewal date could contain.
- **What changed:** statutory accounting records written premium on the contract's effective date (SSAP No. 53). A renewal is now written and booked on the day it takes effect, and its first bill goes out that day, due 10 days later (ASSUMED, `billing.RENEWAL_DUE_DAYS`).
- **What stays the same:** the offer and its contact still go out 30 to 45 days ahead for every renewal. Nothing of the renewal term is dated before it begins.
- **Simplification:** a real insurer often bills a renewal with the offer, to every customer offered, and learns of a departure from the unpaid bill. Here the renewal's bill exists only for the term written. It is dated the renewal date so that it reveals nothing.
- **Effects:**
  - Renewal premium processed in December is about the same in 2025 and 2026 (\$3.81m in December 2025 and \$4.12m in December 2026 on the default run, against \$4.10m and \$0.10m before).
  - The ledger, commission statements and bulk reserve date by the later of the effective and processed dates, so their months do not move.
  - Premiums receivable rises a little, since renewal cash now arrives after the effective date.

**2. An injury reserve that told whether the claim would pay.** Confirmed.
- **What was wrong:** an at-fault crash's precautionary bodily injury feature, one never pursued, opened with a nominal reserve and kept it. Every other injury feature opened on the formula reserve. A first reserve of $3,500 or less therefore marked, without exception, a feature that would never pay.
- **Never-pursued features:** 65% now open on the formula reserve, like any other, and are cut to the nominal reserve at a review 30 to 90 days in.
- **Pursued features:** half of those set up at first notice open on the nominal reserve, and are raised when the claimant presents, 30 to 150 days in and before any settlement. All shares are ASSUMED.
- **Effect:** the first reserve no longer sorts payers from non-payers. Of features opened at the nominal level, 46% are eventually paid, as are 40% of the others. Which features pay, and how much, is unchanged.

**3. New cars.** Confirmed.
- **What was wrong:** a car bought during a policy drew its age from a gamma distribution with no weight at zero, and added cars used the in-force fleet's ages. So 1.7% of purchases were new, and a car became the next model year only on January 1.
- **What changed:** a purchase is now new about a quarter of the time (a 22% base, more for richer households; anchored to US new and used vehicle sales, Cox Automotive, and tuned), otherwise a used car of a used car's age. A new car bought from October is the next model year.
- **Effects:**
  - New cars are now 27.5% of in-extract purchases.
  - In force on July 1, 2024, model year 2023 is 5.6% of cars and model year 2024, on sale since October 2023, 3.8%.
  - The fleet's mean age stays in its band.

**4. Renewal changes on the offer date.** Confirmed.
- **What was wrong:** some changes are the customer's own at the renewal: a payment plan, limits, cover, deductibles, another policy, or the use and mileage declared. These were already in the renewal's exposure rows, booking and first bill dated the offer date, as if known then.
- **What changed:** a renewal whose terms the customer changed at the renewal is now rated on the renewal date: its `policy_term.rating_date` and the exposure rows' `rating_date`. One taken as offered is written at exactly the premium offered.

**5. The occasional youthful operator surcharge.** Confirmed. A renewal offer copied the flag from the expiring term,
so a household whose young driver had turned 25 by the renewal date was still surcharged on the offer, though not
on the term written. The offer now judges the flag on the renewal date, from the drivers listed on the offer date,
as the rating plan does.

**6. Claims routed on injuries reported later.** Confirmed.
- **What was wrong:** a claim's office was chosen from all its features, including an injury reported months later, so the injury unit held the file, and approved its first payments, from the report day.
- **What changed:** a claim is now routed on what is known on its report day. When an injury feature opens, the file moves to the Casualty and Injury Unit; when the car is found a total loss, to the Total Loss and Theft Unit. Each move is a `claim_assignment` row with reason `Transferred`, on that day or the next business day.
- **Effect:** About 3,000 transfers per book. `claim.claim_office_id` is the office holding the file at close or at the valuation date.

**7. Total losses valued on first notice.** Confirmed.
- **What was wrong:** a total loss's reserve was capped at the car's exact value less the deductible from the report day, so a first reserve often equaled the settlement to the cent. Some files were settled on the day they opened.
- **What changed:** a total loss is now valued 3 to 10 business days after the feature opens (ASSUMED), and settled no sooner than the next business day. Until it is valued, its reserve is capped at the value on the exposure row less the deductible, rounded to $50.
- **Effect:** no total loss is now paid within three business days of opening.

**8. Settlements split around an adjuster's authority.** Confirmed. Authority was checked payment by payment, so a
settlement split between lienholder and insured could exceed the approver's limit. It is now checked on all of a
feature's loss payments that day, approved by one person whose authority covers the total.

**9. Capital.** Confirmed.
- **What was wrong:** each company kept its own results on an opening surplus of half its premium. Lakefront Preferred, growing and losing money in 2022 to 2023, ran up to 12.6× its surplus in net premium on the default run (19.0× on seed 101), far past the NAIC's 3× test. Real groups keep a small preferred company solvent by pooling or by putting capital in.
- **What changed:**
  - Lakefront Mutual, the mutual that owns the other two, now opens with surplus equal to a year's premium (ASSUMED). It pays capital into a company when a quarter end finds that company's latest twelve months of net premium written above 3× its surplus.
  - The amount is what brings it back to 2.5×, paid on the 10th of the next month (`Capital contribution`, account 3010).
  - Lakefront Mutual carries the companies it owns at their surplus (account 3020).
- **Effect:**
  - **Contributions:** ten in the default run (\$7.3m to Lakefront Preferred, \$1.5m to Prairie Path) and nine on seed 101 (\$7.1m).
  - **Leverage:** Lakefront Preferred's highest ratio at any month end falls from 12.6× to 3.9× (seed 101: 19.0× to 3.6×). The highest values come at the quarter end that sets off a contribution, before it arrives; the contribution brings the company back to 2.5×.
  - **Year ends:** a company can still close a year just above 3× when its contribution is paid in January, as Lakefront Preferred did at the end of 2022 (3.55×).
  - **Opening:** Lakefront Mutual opens with \$28.1m of surplus, its own and that of the companies it owns, about four-fifths of a year's premium for the group.

**10. Adjustment expenses.** Confirmed.
- **What was wrong:** the ledger's adjustment expense held only what claim files paid vendors, 3.6% to 5.0% of earned premium, against 8.7% to 10.2% for private passenger auto in 2022 to 2024.
- **What changed:** the claims department now costs what its people would.
  - **Salaries:** Chicago-area pay by job title (BLS OEWS 2023), raised about 4% a year.
  - **Benefits:** a 30% load for benefits and payroll taxes.
  - **Booking:** charged to `Claims staff expenses` (account 5120) and shared between the companies by the claim features open each month.
- **Staffing:** the desks had been sized on light caseloads. They are now TUNED to a few hundred physical damage and about 130 injury claims a year per adjuster.
- **Effect:** adjustment expenses are 9.3% to 11.8% (default) and 9.7% to 12.1% (seed 101) of earned premium. Six offices, each with a supervisor, keep a book this size somewhat above the industry; see limitations.

**11. Leases.** Confirmed. A handed-back lease was replaced like any trade-in, so leasing withered (1.9% of cars in
force to 0.8%). A returned lease is now replaced by a new car, leased about half the time (ASSUMED). The lease share
holds near 3.5% across the five years.

**12. Total-loss rentals.** Confirmed. The rental on a total loss is now cut to the days until the settlement plus
up to five, and the rental's paid, gross and subrogation amounts scale down with it.

**13. Late roadside calls.** Confirmed. A roadside call is paid to the towing company only when it is reported within
its dispatch window: by the next day, or by the second business day when the call or the next day is not a business
day. A call reported after that is reimbursed to the insured.

**14. The Cape Cod a priori.** Confirmed. The a priori loss ratio now uses a rolling 36 months of accident months,
each accident year weighted by its months in the window. It no longer steps down each January. December estimates,
and the valuation date's IBNR, are unchanged.

**15. Late paid-in-full payments.** Confirmed. Lateness on a paid-in-full bill is now drawn from its own
distribution, truncated to 1 to 6 days, instead of being capped at day 6. Counts now fall day by day.

**16. Lease buyouts.** Confirmed. A buyout or a scheduled loan payoff is recorded at the first renewal rated on or
after it, not the first that takes effect after it. A buyout is settled when the policy ends by cancellation or
non-renewal.

**17. Loan terms.** Confirmed. A loan's term now depends on the car's age at the loan's start, and smaller purchases
are paid for in cash (both ASSUMED).

**18. Telematics trips.** Confirmed. A trip's average length now grows with the miles driven a day, so heavily
driven cars record longer trips rather than many more.

**19. Prior-carrier accidents.** Confirmed. An excluded adult's accidents before the quote are dated before they
joined the policy, so none labelled `Prior Carrier Report` falls on or after the driver's `added_date`.

**20. Published figures.** Confirmed.
- **README, company page and `docs/limitations.md`:** refreshed from this run.
- **`autoins/reserving.py`:** its claim that opening reserves ran off "within 4%" is corrected.
- **Release notes:** no longer call the last year partial.

**21. Transfers between the group's companies.** Confirmed. Illinois asks for at least 60 days' notice of a move
between a group's insurers (215 ILCS 5/143.11b). The company's pre-renewal review, the score refresh and the move
between companies, now runs on a business day 65 to 79 days before the renewal, so that a letter mailed that day
arrives 60 days ahead. A moved policy gets a `Notice of Transfer` that day, whatever then becomes of the renewal,
and the offer then rates it in its new company. Renewals early in 2022 were reviewed in late 2021, before the
contacts begin, so their notices are not in the extract.

**Also fixed.**
- **Saturday calls:** a staff call due on a holiday Friday is now made on the Saturday, not the Monday. Revised renewal offers that had gone unsent are now phoned in time.
- **Cases found while rebuilding:**
  - **A draft just before a cancellation:** a bank draft taken the day before a cancellation booked on the valuation date now shows its bill as paid, with the refund to follow.
  - **A loss not yet reported at a renewal:** a renewal issued before a write-off or a kept wreck was reported is now priced as the books held each car on its rating day (cover, gap, use, mileage), not from what the simulation already knew. Only what the company had learned by the renewal comes in: a car joining with it, and the household's own changes at it.
  - **Two renewals before the report:** a kept wreck keeps its cover on every renewal issued before the claim was reported, each adjusted back once it is.

**Agreed, now documented.**
- **Telematics:** DriveCheck never raises a premium. Maryland's insurers raised premium for about a quarter of enrolled policies, but discount-only designs are a choice, and this one is stated.
- **Agent commission:** no agent earns a profit-sharing (contingent) commission.

## Audit of v1.1.17 (2 December 2026)

An audit of `main` after PR #25 (`86cfc11`, called v1.1.17; report in
[realism-audit-v1.1.17.md](realism-audit-v1.1.17.md)) rebuilt the default run and seed 101, both matching their
content hashes and passing all 339 checks. It reported two high findings, three medium and two lower ones, most of
them a decision or a figure that used something not yet known on its date. Every finding reproduces on both books,
and all seven are **confirmed and fixed** (one part of finding 5, which the extract cannot support, is **agreed, now documented**). A second report delivered with it, from another reviewer, was byte for
byte the report on v1.1.16 answered below, so it adds nothing new. Findings 1 to 4 and 6 change records; 5 changes
the bulk reserve's coverage split (and with it the ledger's bulk reserve by group, not its premium); 7 is in the
analysis scripts only. "After" figures are from the default run after these changes (content hash `f102a20055cd4a02`) and
seed 101 (`9f68417ace3e05f5`); both pass all 343 checks, as do seeds 7, 11, 23 and 42.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | Total-loss case reserves before settlement above the car's value less the deductible (by more than $5; open at a year end by more than $55, the 2026 excess) | Case reserves and the ledger's case reserve | 883 (15, $9,751); 921 (9, $8,468) | 0 (0, $0); 0 (0, $0) |
| 2 | Renewal offers after a move made after an earlier offer: unrevised renewals of an unchanged policy written at another premium than offered (largest gap) | Renewal offers, their outcomes and the renewals written | 37 of 38 ($863.80); 52 of 62 ($619.44) | 0 of 54; 0 of 50 |
| 3 | Investigations: longest file; files closed exactly one business day before the first payment; files open on a closed claim | Investigation dates and outcomes | 1,323 days, 10, 2; 439 days, 14, 7 | 189 days, 0, 4 (claims closed in the last week, files closing days later); 180 days, 0, 0 |
| 4 | Lease buyouts: cars removed after the buyout still `Leased`; a cash buyout's gap shortfall in the fixture (a loan buyout's) | Vehicles, gap claims and the answer key | 11, $3,000 ($3,000, should be $1,086.86); 6, the same | 0, $0 ($1,086.86); 0, the same |
| 5 | The bulk reserve's earned premium recomputed from the extract cut at a year end, against the full extract (largest difference) | The coverage groups' earned premium and bulk reserve | $39.94 (2022); $0.72 (2024) | $0.00 at every year end; $0.00 |
| 6 | Notices of cancellation after a non-renewed policy expired; revised renewal offers mailed after the renewal date (all policies) | Billing notices and contacts | 4, 17; 7, 26 | 0, 0 (10 phoned, 7 made on a Sunday renewal date not sent); 0, 0 |
| 7 | README figures: rows joined to the latest mileage and multi-policy flag; the claim-retention ratio with roadside calls; in-force policies by `policy_status` | Benchmarks only | 51,954 and 15,872 rows; 1.46x; 22,638 (seed 101: 52,039 and 16,435; 1.45x; 22,722) | Each row's own rating; 1.66x; 22,688 (seed 101: 1.65x, 22,681) |

**1. Total-loss reserves.** Confirmed. The cap on a total loss's case reserve (the car's value less the deductible,
plus the replacement's sales tax and fees) included the tax and fees from the day the claim opened, so a reserve set
weeks before the settlement could hold, to the cent, an amount only a purchase made after it would justify. Until
the insured shows a replacement was bought, the cap is now the value less the deductible; the tax and fees join it
from that day (on a file reopened for them, the reopening). Before the settlement, as after it, a reserve therefore
never anticipates a purchase. `validate.py` checks every collision and comprehensive total loss's reserve before both
the settlement and the replacement against that cap, and a test reserves a total loss before and after a replacement
is shown.

**2. The account's history.** Confirmed. The simulation kept one dated record of a policy's account (score and tier,
pay plan and other policies) and every change rewrote all four: a move after a renewal's offer day recorded the
household's current score, so a later look-up on the offer day found the older or newer score and company, and the
review recorded the plan and multi-policy flag of the day it ran. The two halves are now recorded apart: the
company's review records only the score and tier, a household's change only the plan and its other policies. The
audit's downstream check (renewals offered and written on an unchanged policy that differ) is now 0 of 54 on the default run and 0 of 50 on seed 101 (37 of 38 and 52 of 62 before). A test
records a review, a move and a later review and reads each half back on each day.

**3. Investigations without lookahead.** Confirmed. A file with no loss paid by the end of its investigation closed
the business day before the claim's first payment, a day only a later extract could know: a file open at one
valuation date could appear closed on an earlier day at a later one (the audit's Fixture A), files ran for years on
claims paid late, and a few stayed open on claims long closed. A file now closes at the first of: a few days after
the claim stands closed (paid or not), if it still does; the end of the investigation, if a loss has been paid by
then; the day of the claim's first payment (the payment is held until the file is cleared and made that day); or 180
days after the referral, the longest an investigation runs (one that has found nothing by then is cleared and the
claim goes on). Each is decided on what had happened by that day. The outcome is still drawn from the claim as it
stood on the close day. Fixture A now closes on the same day at both valuation dates; tests cover it and a file
closing with its claim, and `validate.py` checks the longest file and that no file is left open on a claim closed
weeks before the valuation date.

**4. Lease buyouts.** Confirmed. A buyout was recorded on the car only at the next renewal, but the balance a total
loss's gap cover and payees read (`truth.loan_balance`) kept amortizing the lease, so a car bought with cash could
still draw a gap payment on a lease nobody owed (Fixture B: $3,000, should be nothing), and one bought with a loan
was owed the lease's balance rather than the new loan's (Fixture C: $3,000, should be $1,086.86). The balance now
follows the buyout from its day: nothing for a cash buyout, the new loan's amortized balance for a loan. A car that
leaves the policy after its buyout (traded in, sold, written off, or taken by a leaving driver) leaves as bought
instead of still `Leased`, and the answer key shows a lease's end only for a car still insured on the day it matured
(a policy that ended first leaves it blank, as one that left does). A car bought with cash can still show gap cover
on its exposure rows until the renewal records the buyout; it pays nothing, as the dictionary now says. Tests cover
the fixtures and a car leaving before and after its buyout, and `validate.py` checks the lease ends and that no car
leaves `Leased` after its buyout.

**5. The bulk reserve's coverage split, as booked.** Confirmed. `reserving.coverage_legs` matched each transaction
against the whole extract's exposure rows: a cancellation for non-payment was split by the rows in force only once its
later reinstatement was in the extract, and a renewal whose rows were rated again after a write-off reported later
fell back to the book's default split. Each transaction is now split using only the rows rated by the day it was
booked: a cancellation returns the rows ending on its day and those still in force (the same rows whether or not a
reinstatement follows); a renewal whose rows were re-rated after it was booked is split as the term it renewed, and
the endorsement taking the term back to its first day writes the re-rated rows less what the renewal wrote on each
group, so the term adds up to its rows. Rebuilding `ibnr_estimate` from the extract cut at each year end from 2022 to
2025 now gives the full extract's figures to the cent on both books (earned premium and IBNR). One part stands, and
is **agreed, now documented**: the extract keeps only the re-rated rows of such a renewal, so a later extract cannot
recover the split it was issued on. In the audit's Fixture D the January extract still splits the renewal exactly and
the February one cannot; the split now comes from the term the policy renewed (the fixture has none, so it falls to
the default) and stays the same in every later extract, and the endorsement then brings the term to its rows. Keeping
superseded rows in `exposure` would change what a row means for every user of the table; it affects 34
renewals on the default run. The fixture (with an earlier term) and a cross-month reinstatement are tests in
`CoverageLegsTest`.

**6. Notices after a policy ended.** Confirmed. Billing sent a notice of cancellation on a late endorsement bill after
a non-renewed policy had expired, and a revised renewal offer made on a weekend just before the renewal date was
mailed the next business day, after it. Billing now sends no notice of cancellation from a non-renewed policy's
expiration (a bill still unpaid then gets past-due notices only), and the contacts drop any that slip through. A
revised offer the post would deliver only after the renewal date is phoned through on a day staff call (Saturdays
included); one made on the renewal date itself, a Sunday, is not sent to a household on paper (the renewal is
issued as revised), and a paperless household gets it by email that day. Tests cover both, and `validate.py` checks
that no notice of cancellation follows a non-renewed expiration and every revised offer reaches the customer by the
renewal date.

**7. The analysis scripts.** Confirmed. `scripts/readme_figures.py` reads each exposure row's own
`rated_annual_mileage` and `multi_policy_discount` (scored telematics windows are compared with the mileage of the
row in force when they began, or the car's first row for a window before the extract), leaves roadside calls out of
the claim-retention figures, and declined prospects out of the independent agents' bind rates. The in-force counts
of the README and the release notes now count policies with a term covering the valuation date, so a policy sent a
company non-renewal in December for a January expiration counts (`policy_status` still turns `Non-Renewed` on the
notice, as documented). On the default run the README's figures move accordingly: mileage expected loss ratios stay 63% under 5,000 miles and 78% at 16,000 and more; the claim-retention ratio is 1.66 (1.46 with roadside calls); renewal offers after a claim are taken up 85.6% of the time (87.4%); independent-agent quotes below the best competitor bind 36% (34%) and those above 13% (12%); 22,688 policies are in force on the valuation date (22,638), and the README's two counts now agree.

**Found while rebuilding.** The changes moved enough draws for two rare cases in the claim payments to appear on
seeds 101 and 11, and the validator caught both: a reissued check that itself went stale was voided without its
check number (and left `Outstanding`), and an advance cheque reissued after the claimant had retained an attorney
went to the claimant alone. The void now carries the number of the cheque it cancels, whichever it is, and a reissue
after the attorney's retention is made out jointly, as every payment from then on is. Seed 6 no longer holds the
write-off fixtures `WriteOffChronologyTest` needs; it now uses seed 19, the next one that does.

## Audit of v1.1.16 (2 December 2026)

An audit of `main` after PR #24 (`3aa2fcf`, called v1.1.16; report in
[realism-audit-v1.1.16.md](realism-audit-v1.1.16.md)) rebuilt the default run (content hash `7f6e97ef3d50d064`,
matching byte for byte) and seed 101 (`f6c43c713f57780c`); both passed all 338 checks. It reported five medium
findings and one lower one, mostly about how the generator or its analysis scripts reconstruct a past date. Every
finding reproduces exactly on both books, and all six are **confirmed and fixed**. As the audit asked, the response
keeps apart what changes the accounts and what changes only a benchmark: findings 1 and 6 are in the analysis
scripts (no table changes); 2 and 3 change records (vehicles, claims, investigations); 4 and 5 change the
reinsurance and bulk reserve figures, and with them the ledger's ceded premium and bulk reserve, but not the premium
written and earned or the losses. "After" figures are from
the default run after these changes (content hash `fc09dbeaaab67a7e`) and seed 101 (`f638c4d2489a009f`); both pass all 339
checks, as do seeds 7, 11, 23 and 42.

| # | Finding | What it changes | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|---|
| 1 | The real-data comparison, the README figures and the validator's summary read a policy's latest payment plan and score for every past term: vehicle-terms with the wrong installment flag; with the wrong score band | Benchmarks only | 15,616 and 23,114; 15,422 and 23,586 | 0 and 0; 0 and 0 |
| 2 | Leases run on past maturity: leased cars insured more than one year past it (two years; longest); leases begun on an extra car more than a model year old | Vehicle, exposure and claim records | 251 (87; 1,761 days), 150 of 173; 244 (86; 1,739 days), 142 of 162 | 0 (0; 321 days), 0 of 21; 0 (0; 333 days), 0 of 24 |
| 3 | Partial denials with no feature standing closed unpaid on the day the file closed | Investigation labels | 10 of 25; 6 of 17 | 0 of 9; 0 of 8 |
| 4 | Catastrophe treaty subject premium leaving out booked endorsements (XOL-2026: subject premium; limit) | Treaty retention, limit, premium and its split between companies | $50.77 million, $5.10 million; $50.51 million, $5.10 million | $51.85 million, $5.20 million; $50.95 million, $5.10 million |
| 5 | Physical-damage-only endorsements: premium split outside physical damage in the bulk reserve's earned premium | The coverage groups' earned premium and bulk reserve | $53,877 of $94,911 on 1,668 endorsements; $50,541 of $89,193 on 1,617 | $0 on 1,680 such endorsements; $0 on 1,690 |
| 6 | Claims with a cost put in another year by the term-start key in the persistence benchmark | Benchmarks only | 8,379 of 26,585; 8,463 of 26,918 | 0 (calendar years); 0 |

**1. Each term's own plan and score in the analyses.** Confirmed. `scripts/compare_real_data.py` joins the payment
plan and insurance score of each vehicle-term's own policy term (`policy_term`), keeping the channel on `policy`,
where it does not change; `scripts/readme_figures.py` does the same for its segment figures and the score bands, and
groups renewal offers by the expiring term's plan; the validator's expected loss ratio by plan reads each row's term.
A missing score is its own band ("no score": the pinned pandas left `astype(str).replace("nan", ...)` blank, so
no-hit scores had dropped out of the README's score figures). On the default run the shared-factor model's
installment relativity is 1.10 and its held-out Gini 0.085 (the audit found, on its book, 1.066 becoming 1.074 and
0.0869 becoming 0.0868: the benchmark gap stands). A test checks every vehicle-term's flag and band against its own
term, and that some earlier terms differ from their policy's latest.

**2. Leases end.** Confirmed. A maturing lease is decided when the term it falls in is scheduled (by the term's end,
the renewal day included): the car is handed back in the lease's last weeks and replaced (62%), extended month to
month for one to six months and then handed back (8%), or bought for its residual value (30%; 55% of buyers with a
new loan of 36 to 60 months at a used car's rate). These shares are assumed; industry reports put buyouts near a
third of maturities while used-car values ran above residuals. A buyout is recorded at the first renewal on or after
it, as a paid-off loan is (a car can show `Leased` until then; the validator checks that no term began after the
buyout while it does); a loss after the buyout is settled with the owner, or with the new lender for what the loan
then owes, never with the lessor, and a total loss records the buyout at once. A trade-in or sale of a leased car is
its hand-back. The answer key dates each end (`insured_vehicle_truth.lease_end`: `Returned`, `Extended and
Returned`, `Extended` for an extension running at the valuation date or cut short by a loss, `Purchased`,
`Purchased with a Loan`; `lease_end_date`), and a buyout loan replaces the lease's terms in the loan columns: as the
audit noted, no earlier settlement depends on them, since a total loss ends the car or pays the lease off. A car added
to a policy draws its ownership as a replacement does (leased only if it is no more than a model year old), and an
opening-book lease is drawn to run at least into the extract's first day (69 had ended in the months before it).
The leased cars still insured past their end on the new default run are extensions (at most six months) and buyouts
awaiting the next renewal (the longest 321 days). `validate.py` checks each lease's cover against its end, and tests
take a collision before and after a buyout, an extension to its end and an early trade-in.

**3. Investigations decided on the day.** Confirmed, with the audit's second option: the decision waits for
support. A file closes at the first of: a few days after the claim stands closed with no loss paid (a denial, a
withdrawal or a referral to the prosecutor can follow); the end of the investigation, if a loss has been paid by then;
or, if not, the business day before the claim's first loss payment, which waits for the file to be cleared. Its
outcome is drawn from the claim as it stood on the day it closed (each feature's status history and the loss it had
paid by then), including when an investigator leaving closes it early. The random draws are one row per referral, so
appending later referrals leaves the earlier ones' draws alone. The audit's fixture is a test: 100 referrals seen at
day 399 and again at day 700 with a bodily injury feature added from day 400 keep the same investigators, close days
and outcomes, with an investigator who leaves before some decisions. `validate.py` replays each outcome from
`claim_status_history` and `claim_payment` on its close date. More files are open at the valuation date (6 on the
default run, 11 on seed 101) because a claim with nothing paid keeps its file open.

**4. The treaty's subject premium.** Confirmed: the treaty is now sized on the premium in force as booked, as its
name says. Each endorsement booked by the day before the treaty incepts, on a term then in force, counts at its
full-term rate (its written premium times the term's days over the days left from its effective date), annualized
with the term's own premium; the same booking guard and cancelled-term rule apply to both. On the audited books the
new formula gives the audit's own revised figures exactly (default XOL-2023 $35.709 million, retention $890,000,
limit $3.6 million; XOL-2026 $51.586 million, limit $5.2 million; seed 101 XOL-2025 $46.539 million, retention $1.2
million, limit $4.7 million). Tests cover a car added, a removal booked after the cutoff, a six-month term, a cancelled
term, a renewal booked ahead and a backdated change; the validator recomputes each treaty's figure.

**5. The bulk reserve's coverage split.** Confirmed. Each premium transaction is split by what it changed in each
coverage group, on the same timing basis as `tables._transactions`: new business and renewals by the exposure rows
that begin with the term; an endorsement by the rows starting on its effective date less those ending on it, for the
rest of the term; a cancellation by the rows ending on its date (unless an endorsement that day returned them); a
non-payment lapse and its reinstatement by the rows in force that day. A waived amount comes off the groups in
proportion to their size, so an endorsement that moves premium between groups keeps its legs even when it writes
nothing in all; the legs add up to the written premium to the cent. The few transactions the rows do not reproduce
(about 120 a run: renewals issued with a car later found written off before they began, the adjustments back to
their start, and a few cancellations on the day of another change) keep the old proportional split. On the default run about $1.1 million of earned premium moves to
physical damage (injury $0.7 million less, property damage liability $0.4 million less); because the a priori loss
ratio is a Cape Cod ratio of each group's own experience, the carried bulk reserve moves by only $6,300 in all.

**6. Calendar years in the comparison.** Confirmed. Claim persistence is counted on each vehicle's calendar years:
its exposure split at January 1 (car-years conserved exactly), its claims by the accident's year. The severity table
shows the vehicle-calendar-year costs and, as a check on partial years, only years insured throughout on both sides
(those leave out the year a car was destroyed or stolen, and so most total losses). The term-start tables keep their
label ("period start year"). On the default run: 94,129 persistence pairs, a ratio of 1.24 after a claim; the
costliest 1% of vehicle-years with a claim hold 19.5% of cost. A test takes a July-to-June term with a March claim
and a December loss.

**Also.** A supplement's subrogation recovery could be banked before the claim's own recovery, and when the latter
(which passes the deductible back) fell after the valuation date the extract showed a recovery with no pass-back
(once, on seed 11): a supplement's share now follows the claim's own recovery. The validator no longer takes a
cancellation for non-payment on the same day for a written-off car's removal (once each on seeds 101 and 42: billing
cancels on the day a cancellation takes effect, whatever else happens that day). And, at the
owner's request, the GitHub release summary now gives the drivers listed in the period and the policies in force on
the valuation date with the drivers then on them.

## Audit of v1.1.15 (1 December 2026)

An audit of the unreleased state after PR #23 (`main` at `4b59d7f`, called v1.1.15; report in
[realism-audit-v1.1.15.md](realism-audit-v1.1.15.md)) rebuilt the default run (content hash `1fbc42682560c17c`,
matching byte for byte) and seed 101 (`fe8947e323fbe4d8`); both passed all 322 checks. It reported one high and seven
medium findings, four lower ones and a list of small items and documentation drift. Every finding reproduces exactly on
both books. All twelve are **confirmed and fixed**, two of them with a correction to how the audit measured them (F3,
F4); of the small items five are fixed, one is **agreed, now documented** and the IBNR re-check is reported below.
"After" figures are from the default run after these changes (content hash `7f6e97ef3d50d064`) and seed 101
(`f6c43c713f57780c`); both pass all 338 checks, as do seeds 7, 11, 23 and 42.

| # | Finding | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|
| F1 | Ledger, bulk reserve, reinsurance and policy numbers used the policy's latest company: Prairie Path's surplus at the valuation date; quota share recoveries on terms another company wrote; policy numbers whose code is not the first term's company | -$3.55 million, $2.01 million (2,253 rows), 3,812; -$2.45 million, $1.87 million (2,354 rows), 3,801 | +$3.61 million, 0, 0; +$3.01 million, 0, 0 |
| F2 | Renewal plan switches applied after the term's non-payment draws: non-payment cancellations after a switch off paid in full; `Insured Request` cancellations after a switch from monthly bill to paid in full (paid in full throughout: 1.74%; 1.80%) | 0 of 1,062 and 6.68%; 0 of 1,018 and 6.81% | 12 of 1,021 and 2.79%; 10 of 1,047 and 2.98% |
| F3 | Reinstatement: later installments paid late without a fee; payments before the reinstatement on a loss while the policy stood canceled; reinstated terms left out of the catastrophe treaty's subject premium | 480 of 480, 5 payments, 94 to 119 terms a year; 525 of 525, 0, 97 to 118 | 0 of 481, 0, 0; 0 of 548, 0, 0 |
| F4 | December total-loss settlements not replaced by December 31: holding a reserve at the year end, among those who replace in January and those who never do | 25 of 25 against 0 of 90; 23 of 23 against 0 of 100 | 0 of 43 against 0 of 88; 0 of 20 against 0 of 119 |
| F5 | Renewal company moves decided on the drivers at the end of the term: upgrades with a driver on the offer date carrying points; downgrades on a driver added after it | 8 and 4; 16 and 4 | 0 and 0; 0 and 0 |
| F6 | `policy.insurance_score` differing from the last term's | 5,405; 5,344 | 0; 0 |
| F7 | Crashes with an excluded driver: without `insured_fault_pct`; longest open bodily injury feature; excluded adults with no major violation; opening-book exclusions added after the term was rated; referred to SIU | 28 of 28, 915 days, 7, 13, 0; 31 of 31, 176 days, 7, 27, 1 | 0 of 33, 29 days, 0, 0, 0; 0 of 32, 28 days, 0, 0, 0 |
| F8 | Offered conversion of no-prior, low-score quotes against the rest; revisions keeping the competitor's premium in Lakefront's own proportion (telematics toggles; limit changes) | 43.3% against 19.9%, 485 and 5,634; 40.4% against 19.9%, 451 and 5,556 | 18.1% against 19.7%, 0 and 633; 17.2% against 19.6%, 0 and 678 |
| F9 | Single-vehicle property damage paid to body shops | 81 payments, $425,556; 64, $356,938 | 0; 0 |
| F10 | People whose medical payments and uninsured motorist features carry two injury types | 8 of 12; 8 of 14 | 0 of 11; 0 of 8 |
| F11 | Quota share recoveries on stale-check voids, reissues and remittances | 20 rows; 12 rows | 0; 0 |
| F12 | Values above 125% of the price new (highest); financed loans above 150% of it (highest); leases above it | 735 (1.57x), 146 (2.05x), 48.9%; 711 (1.72x), 151 (2.00x), 50.4% | 0 (1.15x), 0 (1.50x), 23.9%; 0 (1.15x), 0 (1.50x), 23.1% |

**F1. The companies' books by term.** Confirmed. The ledger, the bulk reserve, the quota share and the catastrophe
treaty now take each premium transaction, bill, receipt, claim, payment and reserve change to the company of the policy
term it belongs to (`policy_term.company_id`; a claim to the term the loss happened in), through one helper
(`ledger.company_index`). The policy number carries the code of the company that first wrote the policy (its first
term in the extract) and keeps it when the policy moves. All three companies end solvent on both seeds (default: cash
$13.2, $30.5 and $5.3 million, surplus $2.7, $15.4 and $3.6 million). Lakefront Preferred's surplus is thin because its
policies' own loss ratio is the highest of the three (the audit's "true" column shows it too): that is the rating plan's
pricing of the preferred tier, left as it is. `validate.py` ties each company's written premium, paid losses and case
reserves to its terms to the cent, and checks the policy number's code.

**F2. The plan a renewal is billed on.** Confirmed. The customer's changes to the account (payment plan, other
policies) now take effect before the term's non-payment and missed-installment draws, so they are drawn on the plan
chosen. The rates now follow the new plan; what remains of the difference is who switches: people leaving a monthly
plan are less settled than those who stay on paid in full (and more of them are on twelve-month terms), so their
`Insured Request` rate sits between the two plans', and those leaving paid in full miss fewer installments than the
monthly plans' average.

**F3. Reinstatement.** Confirmed in part. The late fee and the suspension of returned drafts now apply only to the bills
the reinstatement paid; later installments are billed as anyone's. The catastrophe treaty's subject premium counts a
term reinstated by the day it is measured. A loss while the policy stood canceled is not paid until the reinstatement
restores the cover (it can be reported and reserved). Two parts of the finding are corrected: all nine endorsements
effective in the lapse were processed on or after the reinstatement, backdated as a change is when cover is restored
without a lapse (the dictionary says so: "A change that falls while a policy stands canceled for non-payment is
processed the day it is reinstated"); and most of the 19 payments in the lapse were on losses before the cancellation,
which are owed whatever happens to the policy later. The `Reinstatement` rows written at $0 (1; 5) are kept, **agreed,
now documented**: each is a policy with no car on it on the lapse date (its replacement on the way), so the
cancellation itself returned nothing, and the reinstatement still restores the policy the replacement joins.

**F4. Tax and fees without foresight.** Confirmed, with the audit's option (a). The payment for the car settles the
feature and takes its reserve to nothing, and reserve reviews before then estimate the settlement without tax and fees.
The day the insured shows the purchase the adjuster reserves the tax and fees (a reserve review if the file is still
open; a reopening if it has closed) and pays them a business day or more later. A feature reopened for tax and fees is
not also reopened for a supplement. The audit's query counts a file open on December 31 from its final `close_date`,
which for a file closed in December and reopened in January is the January close; read from `claim_status_history`, 6
of 43 files that go on to reimburse in January are open at the year end against 11 of 88 that do not (5 of 20 and 9 of
119 on seed 101), and none holds a reserve. `validate.py` checks that no reserve after a settlement comes before the
replacement joined the policy and that every reimbursement follows such a reserve. (A household may insure the new
car elsewhere or leave at its renewal: the law asks for proof of purchase, not insurance with the company, so those
are reimbursed too, and the purchase is not in the data.)

**F5. The renewal review's drivers.** Confirmed. The review counts the drivers on the policy on the offer date
(added by then, not removed by then), as the non-renewal review already did. `validate.py` recomputes each move's
points from `driver_incident` and checks both directions. (The audit's query still finds one downgrade on the default
seed and one upgrade on seed 101: the downgrade rests on the points of drivers already on the policy, and the upgrade's
incident falls before the three years ending on the renewal date, which is the window the review uses.)

**F6. The policy's score.** Confirmed. `policy.insurance_score` is the last term's, as `company_id` and `payment_plan`
already were, and the validator compares all three.

**F7. Crashes with an excluded driver.** Confirmed. They draw the insured's share of fault as any crash does; their
features close within about five weeks (two on average) with a nominal reserve at most, and are never referred to special
investigations. An excluded adult is 19 or older, licensed two years or more by the quote, and has the major violation
they were excluded for on the record by then; on the opening book an exclusion is on the policy before its first term
in the extract was rated.

**F8. Declines and competitors.** Confirmed, with the audit's option of a separate stream. Underwriting reviews a
prospect before a policy can be bound, so the declined prospects are now households of their own (`quotes._declined`),
drawn and rated as the other prospects are and added to the quotes offered, not taken from those not taken: the offered
quotes convert as the funnel made them in every segment. Each rule declines half of those it refers (the score rule was
70% of those who did not buy), so about 4.3% of quotes are declined (was 2.5%). On a revision, the best competing
premium stays put when only Lakefront's own telematics discount, term or filed rate changes, and moves with a limit, a
car or a driver the same way as Lakefront's, by a change of its own size (a lognormal factor on the log change, spread
0.25, assumed).

**F9. Single-vehicle property damage.** Confirmed. Its owner (or the owner's property insurer) is paid, never a body
shop, and the owner of a fence or wall is not followed across claims as a repeat claimant.

**F10. One person, one injury.** Confirmed. A person's medical payments and uninsured motorist features take the more
severe of the two injury types, which is the one their diagnosis was already drawn from.

**F11. A stale check's housekeeping.** Confirmed. Voids, reissues and remittances as unclaimed property are left out of
both treaties' cessions (they net to nothing; the loss was ceded when the check was first issued), and the validator's
quota share check says so.

**F12. Values and loans.** Confirmed. The car's own condition and mileage factor now sits inside the 115% cap, a loan
is at most 130% of the car's value (was 140%), and a lease is written from the price new (capitalized cost 94% to 102%
of it, residual a share of it). Physical damage premiums and losses barely move.

**Small items.** *Kept wrecks and deaths in revised renewals*: fixed (a renewal offered or revised after a kept wreck is
known is priced without its physical damage cover, as it is written, and a revised offer uses the named insured of the
revision day). *UMPD repairs*: a paid uninsured motorist property damage repair now keeps the car in the shop. *Producer
hires*: capped at the agency's termination. *SIU denials*: **agreed, now documented** in `siu_referral.outcome`
(`claim.denial_reason` stays blank). *IBNR shortfall*: re-checked after F1. Against the answer key's IBNR and IBNER at
the valuation date the bulk reserve now holds 96% (seed 101: 79%) of injury, was 63% (66%); property damage liability
126% (73%), was 103% (106%), on small amounts; and physical damage 67% (66%), was 64% (72%): its pattern was tuned before tax and fees and deductible
reimbursements were paid after settlement, outside the case reserves (about $150,000), and is left as is.
*Documentation drift*: all ten items corrected.

**Found while fixing.** A tow cost had no floor, so about one in 75,000 came out under the $25 a claim payment is at
least (one tow of $20.97 in one build): tows now cost at least an assumed $50 hook-up charge. The validator's check
that physical damage payments stay within the car's value lacked the cent of tolerance its neighbors have, and failed on
a payment exactly at the bound after subtracting tax and fees.

### What changed in the data

Most figures move a little, as the random draws do. The default run has 30,234 claims (was 30,310) and an overall loss
ratio of 73.9% (was 74.3%); accident years 2022 to 2026 run 93.1%, 78.4%, 68.9%, 69.1% and 67.3% (were 87.8%, 81.6%,
67.8%, 69.2% and 70.8%), against expected loss ratios of 82.1%, 75.5%, 66.5%, 64.5% and 65.7% that barely move: the
default seed draws a heavy 2022 (1.13 times its expected, inside the 0.85 to 1.15 band), and seed 101 runs 71.4% overall.
The quote table has 124,181 quotes in 166,055 versions (5,375 declined, were 2,960). `validate.py` runs 338 checks (were
322); run on the build the audit examined, the new checks fail on every finding (20 checks; the producer hiring
check passes there, the bug being latent). The test suite adds `tests/test_audit_v1115.py`.

## Audit of v1.1.14 (30 November 2026)

An audit of v1.1.14 (`main` at `80003e5`, report in [realism-audit-v1.1.14.md](realism-audit-v1.1.14.md)) rebuilt the
default run (content hash `e93b8a9a87f74f35`, matching the release byte for byte) and seed 101; both passed all 220
checks. It reported seven findings and a list of small items, and reviewed which of the limitations in
[limitations.md](limitations.md) could be built. All seven findings reproduce on both books and are **confirmed and
fixed**; of the small items four are fixed and two are **agreed, now documented**. The limitations review was taken
up as well: every item of its first two tiers is built (the changelog lists them), and the four structural items are
**not adopted**. "After" figures are from the default run after these changes (content hash `1fbc42682560c17c`) and
seed 101 (`fe8947e323fbe4d8`); both pass all 322 checks.

| # | Finding | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|
| F1 | A destroyed car with no physical damage claim was taken off the policy, the other cars re-rated and a pending renewal revised before the claim's first notice | 278 of 1,890; 319 of 1,917 | 0 of 2,050; 0 of 1,954 |
| F2 | Cars driven about half as far as real ones: reported mileage (median / mean) and true mean | 4,500 / 6,098 and 6,599; 4,500 / 6,111 and 6,611 | 7,500 / 8,963 and 9,690; 7,500 / 8,958 and 9,675 |
| F3 | No total-loss settlement added Illinois sales tax and title fees | 0 of 3,430; 0 of 3,356 | 2,232 of 3,689 ($1.98 million); 2,115 of 3,584 ($1.87 million) |
| F4 | Endorsements, bills and refund checks under $5 | 3,114, 1,229 and 1,077; 3,331, 1,293 and 1,144 | 0, 0 and 0; 0, 0 and 0 (3,424 and 3,706 transactions waive $8,141 and $8,911) |
| F5 | Partial payments numbered after the final payment; one payee paid twice on a day | 527 and 456; 525 and 412 | 0 and 0; 0 and 0 |
| F6 | Checks never cashed whatever their size, outstanding for years | 34 ($193,208, largest $31,271, 16 over three years); 26 ($146,234, largest $19,525, 11) | none over a year of $250 or more (largest $179; $114); 4 and 8 remitted to the State Treasurer |
| F7 | Drivers first licensed before 17, before 18 and at 21 or later | 61.1%, 83.4% and 1.8%; 60.7%, 83.3% and 1.6% | 31.8%, 50.8% and 19.7%; 31.8%, 50.7% and 19.5% (drivers 25 and over) |

**F1. First notice before the removal.** Confirmed. A household that takes a wrecked car off the policy is telling the
company of the crash: for a car destroyed with no claim under its own coverages, that call (the day after the loss) is
now the claim's first notice, so `claim.report_date` is never after the booking of the removal, and the feature that
opens soonest opens then. The same holds for a listed driver killed in a crash. Claims with a physical damage, rental
or towing feature already followed the report.

**F2. Mileage at real levels.** Confirmed. The miles a car is driven apart from commuting were raised
(`config.NON_COMMUTE_MILES`), so a car averages 9,690 true miles a year against FHWA's 11,026 for the nation's
light-duty vehicles in 2023 (a metropolitan book runs below), and reported mileage follows. The mileage at which the
base frequencies apply moved with it (`MILEAGE_REFERENCE`), so claim frequency keeps its level; the rating plan's
mileage bands are unchanged and are now populated across their range.

**F3. Tax and fees on a total loss.** Confirmed. An insured who replaces the car within 30 days of the settlement is
reimbursed the sales tax on the car's value and $190 of title and transfer fees (215 ILCS 5/154.9), as a `Tax and Fees`
payment once the purchase is shown; the file stays open until then. The simulation already knew when each replacement
arrived. The expected losses in the answer key include it.

**F4. A waiver rule.** Confirmed. An additional or return premium under $5 on a change or a cancellation is waived, and
a change or cancellation that would leave less than $5 on the account is written for the amount that settles it.
`premium_transaction.waived_premium` records the amount, so every tie still holds with it.

**F5. Payments in the order made.** Confirmed. Same-day legs are numbered interim payment, lienholder payoff, final
payment, tax and fees, supplement; an interim payment due on the settlement day is part of the settlement, and legs to
one payee on one day are one payment.

**F6. Stale checks and unclaimed property.** Confirmed, with the reviewer's follow-up on Illinois law. The chance a
check is never cashed now falls with its amount. One of $250 or more is voided and reissued about six months on. A
smaller one stays outstanding until it is remitted to the State Treasurer with the report filed before November 1 of
the year it has been outstanding three years by June 30 (765 ILCS 1026), after a notice to an insured owed $50 or more.

**F7. Licensing ages.** Confirmed. The age a driver was first licensed is drawn from the share of people licensed by
each age (FHWA Table DL-20, the anchor the generator already cited for teenagers), later where more people commute by
transit, with a tail of adults who learned late. A fifth of adult drivers are now licensed at 21 or later, so the
inexperienced-operator surcharge is no longer a teenager flag.

**Small items.** *Claim payments of cents* and *collision cover that cannot pay*: fixed (no loss payment under $25; a
collision deductible is at most half the car's value when rated and steps down at renewal as the car loses value, so
every feature has reserve rows). *Open features with no reserve*: the dictionary now says what the data does (a feature
is open with nothing outstanding between its final payment and its close). *Documentation drift*: corrected.
*Deaths known within days* and *bodily injury at the limit*: agreed, now documented in
[limitations.md](limitations.md); a longer notice lag for deaths would need the renewal chronology to treat a death as
it treats a late-reported write-off, and the limit shares rest on an assumed severity shape with no US benchmark.

**The limitations review.** Built: claim handling and status history, special investigations files, diagnosis codes and
claimants as people; roadside assistance; plates and a mailing ZIP; the lienholder and an amortized loan; a car off the
road while repaired; an income statement in the ledger with a bulk reserve, and reinsurance; reinstatement; the score,
payment plan, bundling and company over time; first jobs and retirement; comparative fault and the deductible
recovered by subrogation; mid-term coverage changes; excluded drivers; uninsured motorist property damage and gap
cover; agency terminations and producer departures; quote versions and declines; odometer and condition in a car's
value; and a retune of the tenure and payment-plan links. **Not adopted** (structural, and the data would grow
several-fold): claims from accidents before the warm-up year, billing accounts spanning several policies, a journal
entry for each transaction, and trip-level telematics data. Reinstatement after a gap in cover is also left out.

### What changed in the data

Almost everything moves: later random draws change, ten features add records, and nine tables are new (43 data tables,
were 34). Loss ratios by accident year are 87.8%, 81.6%, 67.8%, 69.2% and 70.8% for 2022 to 2026 (were 78.9%, 76.6%,
64.8%, 61.5% and 69.0%), overall 74.3% (was 69.3%); the answer key's expected loss ratios with catastrophes are 82.3%,
79.1%, 68.5% and 65.5% for 2022 to 2025 (were 81.2%, 78.5%, 67.7% and 64.5%), so about a point of the rise is level
(tax and fees, and more inexperienced adult drivers) and the rest is the default seed's draw: seed 101 runs 81.0%,
77.3% without catastrophes, and 71.0% overall. 30,310 claims (were 23,102; 6,837 of the new ones are roadside
assistance calls). `validate.py` runs 322 checks (were 220), all passing on the default run and on seeds 101, 7, 11, 23 and 42. The test
suite has 222 tests (221 pass, and one needs `pyarrow`). The default run's files total 461 MB (were 390 MB).

## Audit of v1.1.13 (29 November 2026)

An audit of v1.1.13 (`main` at `a698d00`, report in [realism-audit-v1.1.13.md](realism-audit-v1.1.13.md)) rebuilt the
default run (content hash `0c7f9c9ced41ba29`, matching the release byte for byte) and seed 101 (`dbec253450113d56`);
both passed all 215 checks, and its own queries confirmed the previous round's five fixes. It reported five findings,
all side effects of what the insurer knew and when. All five reproduce exactly on both books and are **confirmed and
fixed**. "After" figures are from the default run after these changes (content hash `e93b8a9a87f74f35`) and seed 101
(`f2c09d2eab349c39`); both pass all 220 checks.

| # | Finding | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|
| F1 | Telematics worked from backdated removals and cancellations: voided renewals billed without their discount; scores applied to a renewal written with the car left blank; enrolled cars written off but not yet reported left unscored; opt-ins without the participation discount on such a car | 3, 6, 10 and 2; 5, 16, 7 and 0 | 0, 0, 0 and 0; 0, 0, 0 and 0 (the audit's second query still returns 2 and 1 scores: cars destroyed with only a liability claim, which the customer took off the day after the loss, as the company knew) |
| F2 | A kept wreck reported between the offer and the renewal date: rating date left stale, removal booked only at inception, physical damage cash collected after the settlement | 26, 25 and 14; 39, 39 and 14 | 0; 0. The renewal is revised on the report (28 and 35 such renewals) |
| F3 | Fatal unnamed claimants paid in their own name; unnamed uninsured motorist passengers coded `Fatality` | 8 payments ($652,302) and 2 passengers; 9 payments ($762,500, one by EFT) and 0 | 0 and 0; 0 and 0 (6 and 6 payments, all to an estate, by check) |
| F4 | A replacement on the policy from an enrolled term's first day not in the program | 4 rows; 1 | 0; 0 |
| F5 | Duplicate cancellation confirmations; change confirmations and past-due notices suppressed from a backdated cancellation date | 16, 12 and 1; 9, 15 and 6 | 0, 2 and 0; 0, 1 and 0 (the three: changes keyed after an insured's death, which ends the policy that day) |

**F1. Telematics as the company knew the policy.** Confirmed, all four. The program now gates every step on the car as
known that day (`simulate.known_on`: still on the policy, or removed in a way the company learned of only later).
A car written off but not yet reported is scored on its driving up to the loss (the device has nothing after it), so a
renewal written with it carries the discount it earned; its score's `applied_to_policy_term_id` is that renewal unless
the company knew by the renewal date that the car had gone; and an opt-in gives it the 5% participation discount. A
renewal issued before the company learned the policy had ended (the voided renewals of the previous round) no longer
has its enrollment ended, and its discount zeroed, on the backdated cancellation before it is written: the enrollment
runs on with the renewal and ends on its cancellation date, the renewal's first day, and an opt-in made with it starts.
Such a renewal makes no coverage elections, so it is written exactly as offered (14 and 14 of them, each equal to its
`renewal_premium`). The paired test adds the audit's fixture: a one-car paid-in-full policy in the program whose car is
written off after the offer, run twice with the report moved later; both runs write and bill the renewal at the offered
premium, the bill identical, the offer-day score applied to it and the enrollment ending with it. A check covers voided
renewals and scoring to the loss (11 and 6 enrolled cars written off before an offer but reported after it).

**F2. A kept wreck reported before the renewal takes effect.** Confirmed; option (a). The previous round kept such a
renewal on the issue-then-adjust path so that the bill sent on the offer day would not move. That left the term's
rating date behind its re-rated rows and collected physical damage cash after the settlement. Now a kept wreck, like a car
written off, reported between the offer and the renewal date revises the pending renewal on the report (`_rerated`
takes any removal or kept wreck the company learns of in that window, even one lost a term earlier). The rating date,
`revised_offer_date`, the renewal transaction and the first bill all fall on the report, without the cover. A report
after the renewal date still adjusts it by endorsement (1 and 5 such renewals), and a report after the valuation date
leaves the cover. This gives up the previous audit's "same bill on the offer day" for this window, as every revised
renewal already does (`limitations.md`); the paired test now checks a report between offer and renewal as a revision
and keeps the identical-bill test for a report after the renewal date against one never reported by the valuation date.
A check requires the revision.

**F3. Estates.** Confirmed. A claimant whose feature is a `Fatality` is paid through their estate on every payment of
every feature they claim under (`payments.details`); the existing rule that a payment to an estate is a cheque then
applies. Unnamed uninsured motorist claimants, the insured car's other occupants, are now capped below `Fatality` as
the household's own people are (only listed drivers' deaths are modeled), which matches `limitations.md`; that page
now says a bodily injury claimant outside the car can be a fatality, paid to the estate. A check covers every loss
payment to a person on such a feature. With fewer unnamed fatalities, the costliest 1% of positive-cost vehicle-years
now carry 15.6% of synthetic cost (17.8% in v1.1.13; the real portfolio's 23.8%).

**F4. Replacements on a renewal's first day.** Confirmed: `_pending_arrivals` added them after the term's enrollment
step. A car added on the first day of a term on an enrolled policy now joins the program then, on the participation
discount. A check requires every first-day row on an enrolled term to be in the program (75,349 and 74,619 rows).

**F5. Contacts.** Confirmed, both. Cancellation confirmations are one per policy and day, as change confirmations
already were, and confirmations, past-due notices and notices of cancellation stop from the day the cancellation is on
the books rather than from its backdated date; an insured's death still ends the policy's contacts that day (the
estate gets letters). `validate.py` applies the same rule and requires one confirmation a day.

**Found while checking.** The seed spread turned up a policy left with no car whose replacement would arrive after the
renewal could be offered, in a term running past the valuation date: the rule that cancels such a policy skipped every
term cut at the valuation date, so its renewal was offered with no car. The rule now skips only a term ending for
another reason or one whose renewal could not be offered by the valuation date. Three checks were tightened to what the
generator intends: kept wrecks traded in before the renewal, and cars added mid-term (monitored only from the next
renewal), are left out of the new checks. The rating suite's divide warning stays gone.

**Where the book resembles real data.** Agreed, already documented; no change.

### What changed in the data

Later random draws move, so every figure moves a little: loss ratios by accident year 78.9%, 76.6%, 64.8%, 61.5% and
69.0% for 2022 to 2026 (were 80.2%, 84.7%, 71.8%, 63.1% and 69.9%), overall 69.3% (was 72.9%; 69.3% to 74.2% across
five seeds); 23,102 claims (was 23,184); annualized retention 81.6% (was 81.5%). `validate.py` runs 220 checks (was
215), all passing on the default run and seed 101. On seeds 7, 11, 23 and 42 every integrity check passes; one
calibration band misses on seed 7 (its 2023 loss ratio without catastrophes is 1.21 times its expected, above 1.15), on a
heavy year of bodily injury claims that `benchmarks.md` describes. The test suite has 106 tests (105 pass, and one
needs `pyarrow`).

## Audit of v1.1.12 (28 November 2026)

An audit of v1.1.12 (`main` at `936ac8c`, report in [realism-audit-v1.1.12.md](realism-audit-v1.1.12.md)) rebuilt the
default run (content hash `fd98210cf77e83ca`, matching the release byte for byte) and seed 101 (`d7222a17a76d0047`);
both passed all 212 checks, and it confirmed the previous round's adjusted renewals, offers and non-renewal reasons. It
reported five findings. All five reproduce exactly on both books and are **confirmed and fixed**. "After" figures are
from the default run after these changes (content hash `0c7f9c9ced41ba29`) and seed 101 (`dbec253450113d56`); both
pass all 215 checks.

| # | Finding | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|
| F1 | An owner-retained wreck's renewal written and billed without physical damage cover before the loss was reported | 40 (32 billed before the loss itself); 37 (33) | None. The audit's query still lists 29 and 41 renewals, each now written and billed with the cover and adjusted back to its start on the report, the adjustment equal to the cover removed |
| F2 | A renewal suppressed when the last car's backdated cancellation was reported after the renewal date | 18 offers `Canceled Before Renewal`; 16 | 0; 0. The customer's decision stands: 16 renewed then cancelled from their first day; 12 renewed and 2 declined |
| F3 | One claimant number for the insured driver's medical payments and a third party's bodily injury claim | 90 claims; 76 | 0; 0 |
| F4 | Every injury feature that never pays coded `Soft Tissue` | 3,168 of 3,168; 2,978 of 2,978. Open bodily injury features coded worse than soft tissue and unpaid so far: 156 of 156 and 168 of 168 paid in the end | 3,014 of 3,180; 2,843 of 2,981 (the rest fractures, lacerations, head or spinal injuries and one fatality). 169 of 186 and 143 of 153 |
| F5 | The five-year rule's 36-month conviction window measured from the offense | Offense date, 1,095 days | Court date (`conviction_date`, drawn once with the violation), in calendar months; 13 and 26 offers whose conviction falls inside the window and offense outside it |

**F1. A retained wreck's renewal as the company knew it.** Confirmed: `_renewal_changes` stripped physical damage
cover from every car on a salvage title at the boundary, whether or not the company had heard of the loss, and the
renewal was then rated, booked and billed that way on its offer day. The loss's first notice is now recorded on the car
(`salvage_known`), and the cover comes off at renewal as the company knows of it (`simulate._salvage_at_renewal`).
Reported by the renewal's rating day (151 and 147 renewals), the renewal is written without it, as before. Reported
after it but by the valuation date (29 and 41), the renewal is written, booked and billed with the cover, and on the
report an endorsement effective on the term's first day (`Physical Damage Removed (Salvage Title)`) takes it off: the
same mechanism as a car written off and reported late (`simulate._issued_before_known`). Not reported by the valuation
date, the company does not know: the cover stays and the wreck, which no one drives, has no further losses. The
adjusted term's rows are rated on the report day with the driving record as known when the renewal was rated, so the
adjustment is exactly the cover removed (and the same now holds for a car written off and reported late). The
customer's own coverage changes at renewal no longer touch a car on a salvage title. The audit's query still lists such
renewals, as it expected for a before-and-after comparison: each now has the adjustment, and none strips the cover
without one. A paired test runs one book three times with one one-car, paid-in-full policy's first notice moved: before
the offer (written without the cover), between the offer and the renewal date, and after the renewal date. The last two
leave the bill sent on the offer day, the renewal transaction and the written premium identical, and each reconciles
to the premium ledger and the bills less refunds. A check covers all three cases on every renewal after a retained
total loss.

**F2. A renewal that took effect before the company learned the policy had ended.** Confirmed: the offer outcome was
decided from the cancellation whenever the company learned of it, so a report after the renewal date still turned the
outcome into `Canceled Before Renewal`. Now only a cancellation known by the renewal date does that. Known later, the
renewal is decided as the policy then stood, the lost car still on it as far as the company knew. A renewal the
customer takes is issued, booked and billed. On the report it is cancelled from its first day (`Insured Request`,
processed on or after the report), returning all it wrote; it has no exposure rows (the loss ended the car's cover the
day after it), and billing refunds what was paid. A declined renewal ends `Insured Did Not Renew`, and the expiring
term's backdated cancellation follows on the report. Default: 21 such terms, all renewed and cancelled from their first
day. Seed 101: 16 terms, 14 renewed and 2 declined. When the report comes after the next offer too, that offer is made
as well, and it ends `Canceled Before Renewal` if the report lands before its renewal date (one in seed 101). The
paired test runs a one-car policy with
the report between the offer and the renewal date (the control: `Canceled Before Renewal`), and after the renewal
date with the customer's decision set to accept and to decline. For the accepted renewal it checks the books the day
before the report (the renewal as written) and after it (nothing left), the bills all issued before the report, and the
wrecked car's cover ending the day after the loss.

**F3. One claimant number, one person.** Confirmed: bodily injury claimants and the insured car's own people were
numbered from 1 independently. `truth.number_claimants` now keeps the insured car's numbering, which uninsured
motorist and medical payments claims already share (the driver 1, listed household members riding along 2 and up, the
car's other occupants after them), and numbers bodily injury claimants, people outside the car, after the last of them.
The payee generator keys unnamed people by that person (`payments.claimant_person`); the other property's owner, paid
under property damage liability, stays the claim's first bodily injury claimant. A check requires one listed driver
(or none) per claim and claimant number, no bodily injury claimant sharing a number with the car's people, and the
driver at the wheel as claimant 1 when they claim; a unit test covers an injured driver with a third party and a driver
with medical payments and uninsured motorist claims. The dictionary now says that `(claim_id, claimant_number)` is
one person.

**F4. Injury type from the harm.** Confirmed: `claims._injury_detail` forced the lowest severity whenever the feature's
eventual payment was zero. The injury is now coded from its damages whatever the feature pays, so a denied or withdrawn
fracture stays a fracture; only a claim presented with no injury damages (a precautionary claim, one never pursued,
`truth.simulate`'s nominal claims) is an alleged soft-tissue injury. The policy's own people are still a fatality
exactly when they died, and otherwise at worst a head or spinal injury. Closing without payment does not depend on how
severe the injury is (limits, denials and withdrawals are drawn as before), so serious injuries close unpaid at the
base rate; real denials probably concentrate in minor injuries, which has no target here and is listed in
`limitations.md`. The audit's table now reads, by type (never paid / paid in the end): soft tissue 3,014 / 1,534,
laceration 71 / 436, fracture 90 / 587, head or spinal 5 / 80, fatality 0 / 26 (seed 101: 2,843 / 1,447, 47 / 370,
82 / 544, 8 / 78, 1 / 16). Third-party fatality codes rise from 15 to 26, as claims closed without payment keep theirs.
The coding changes no payment, so the share of closed injury claims without payment is as before. The check that an
unpaid claim is soft tissue is replaced by one that unpaid claims include worse injuries, and a paired unit test holds a
fracture fixed while the claim is paid or denied.

**F5. The conviction window from the court date.** Confirmed: the review measured the DUI and leaving-the-scene
window from the offense, and the conviction date was drawn later, in the tables. The court date is now drawn once with
the violation (`population.conviction_days`, a few days to two weeks before it posts to the record, after the offense),
carried on the driver's record (`simulate.Records`) and published as `driver_incident.conviction_date`. The statutory
grounds use calendar months back from the notice, counted as ages are (fewer than n whole months completed, so a
conviction on the notice's day 36 months earlier is outside, and twelve months from 29 February end on 1 March):
a DUI or leaving-the-scene conviction in the 36 months before the notice, a license under suspension in the 12 months
before it (the driving-while-suspended violation's date), and convictions for three or more moving violations in those
12 months (215 ILCS 5/143.19.1(e)(1) and (e)(5), as quoted in the previous round). Every ground is still known by the
notice day, and eligibility is still decided before the company's discretionary draw. Company non-renewals of policies
in force five years or more are 12 and 19 (were 13 and 13), each citing a ground the validator recomputes from the
published conviction dates. Unit tests cover the audit's example (offense outside the window, conviction inside), a
conviction on the boundary day, one learned after the notice, and three tickets around a leap day.

**External comparisons.** Agreed, already documented. The section repeats the comparisons answered in earlier rounds
(the tail of claim cost, the claim-count Gini on shared factors, collision frequency against the national figure on
its own definition); `real_data_comparison.md`, `benchmarks.md` and `limitations.md` give them with these figures, and
none was used for tuning. No change.

### What changed in the data

These changes move later random draws (renewals cancelled from their first day, salvage cars kept out of coverage
elections, claimant names), so every figure moves a little: loss ratios by accident year 80.2%, 84.7%, 71.8%, 63.1% and
69.9% for 2022 to 2026 (were 82.4%, 83.7%, 67.5%, 61.3% and 68.1%), overall 72.9% (was 71.4%; 69.3% to 72.9% across five
seeds); 23,184 claims (was 23,104); annualized retention 81.5% (was 81.6%); terms with a claim end the policy 1.52 times
as often as terms without (was 1.54). `validate.py` runs 215 checks (was 212), all passing on the default run and seed
101. The test suite has 105 tests (104 pass, and one needs `pyarrow`); the rating suite's invalid-divide warning, from
a fit with no losses, is gone.

## Audit of v1.1.11 (25 November 2026)

An audit of v1.1.11 (`main` at `04e6659`, report in [realism-audit-v1.1.11.md](realism-audit-v1.1.11.md)) rebuilt the
default run (content hash `f50d197acf7a40b4`, matching the release byte for byte) and seed 101 (`f7c338f8f7c20dce`);
both passed all 207 checks, and its own joins confirmed the previous round's fixes. It reported three findings about
what the insurer knew when it acted. All three reproduce exactly and are **confirmed and fixed**. "After" figures are
from the default run after this change (content hash `fd98210cf77e83ca`) and seed 101 (`d7222a17a76d0047`); both pass
all 212 checks.

| # | Finding | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|
| F1 | A renewal rated, booked and first billed without a car written off before it but reported only after it took effect | 36 renewals, 28 of them revised on the backdated removal day; 28 and 24 | None. 45 and 25 renewals are written and billed with the car and re-rated back to their first day when the claim is reported; none is revised before the report |
| F2 | No renewal offer for a term cancelled from the day after its last car was written off, the claim reported after the offer was due | 4; 5 | 0; 0 (5 and 5 such offers, ending `Canceled Before Renewal`) |
| F3 | Company non-renewals of policies in force five years or more on short notice, with no recorded reason; household-summed triggers | 178 of 898 (30 resting on two drivers' single accidents); 175 of 855 | 13 of 508 and 12 of 479, each citing a statutory ground; every non-renewal records its reason, driver and incident |

**F1. Renewal chronology.** Confirmed, both causes. The write-off's endorsement, applied at the backdated removal day,
set the pending renewal's change day to that day, so the renewal was revised before the report; and the renewal term
was rated from the vehicles still active, which no longer held the lost car. Now a change revises a pending renewal
on the day it is known (`simulate.revision_day`: a backdated removal on its report, and other changes in between wait
for it), and not at all if that is after the renewal takes effect. A renewal rated before such a report is issued as
the company knew the policy (`simulate._issued_before_known`): with the lost car, the other cars' drivers and
multi-car discount as they then stood, and the renewal's own coverage changes. Its written premium and first bill are
that premium. On the report the term is re-rated back to its first day without the car: an endorsement effective on
the term's first day, booked on the report (`Vehicle Removed (Total Loss)`), which billing spreads over the bills
still to come or refunds; the term's rows are rated on the report day and hold no lost car, so it has no exposure
after the loss. An offer made before the report sees the term as written. The audit's example now reads: policy
250999's offer of February 4, 2022, three cars for $1,070.65, is the renewal written and billed that day (paid in
full); on March 16, the report, an endorsement effective March 15 returns $412.60, and the two remaining cars are
rated that day ($658.05). The audit's query still lists such terms (32 and 17) for a before-and-after comparison, as
it expected: each now carries the adjustment. Two checks cover it: an adjusted renewal's booking, first bill,
adjustment and first rows, and a renewal reported between its offer and its effective date re-rated no earlier than
the report (235 and 224 of them). A test follows one such renewal and one cancelled policy through a small book.

**F2. Offers before a backdated cancellation was known.** Confirmed. Offer selection used the cancellation's
effective date; it now uses the later of that date and the day the company learned of it (`simulate.offer_due`; for a
last-car cancellation, the claim's report). Such a policy is offered its renewal and the offer ends `Canceled Before
Renewal` once the report arrives; a policy is offered only once. A customer's own cancellation, on the books the day
it takes effect, still stops the offer, so the two stay distinct (the last-car cancellation keeps the `Insured Request`
label, and is recognizable by the write-off removed that day). The renewal check now accepts a cancellation dated
before the offer when it was known only after it (19 and 25 offers), and a new check requires the offer for every
term the audit's query selects.

**F3. Non-renewal grounds.** Confirmed. The review now judges each driver: one driver with two or more at-fault
accidents, two or more major violations, or one of each in three years flags the policy (two drivers with one accident
each no longer do). A policy in force five years or more on the notice day, counted in completed calendar years from
its first inception, is non-renewed only on a ground 215 ILCS 5/143.19.1 lists that the driver's record shows (the
grounds as the Illinois Department of Insurance's private passenger auto checklist quotes them, pp. 13-14): a DUI or
leaving-the-scene conviction in the 36 months before the notice, a license under suspension in the 12 months before it
(the driver's driving-while-suspended violation), or three or more moving violations in those 12 months. This is the
narrower implementation the audit allowed: the statute's other route, a notice mailed 60 days ahead without a listed
ground, is not modeled, and such policies are renewed. `renewal_offer` gains `underwriting_reason`,
`underwriting_driver_id` and `underwriting_incident_id` (the driver's record, followed for a mature policy by the
statutory ground it rests on). Company non-renewals fall from 898 to 508 (4.5% of non-renewals, was 7.8%; band 3% to
15%), and annualized retention rises from 81.3% to 81.6%. Checks require every non-renewal's reason, driver and
incident, and for a mature policy a cited ground the published record supports; unit tests cover the anniversary,
two drivers with one accident each, and each ground.

### What changed in the data

Fewer policies are non-renewed, so more renew (196,925 terms, was 195,464), and later random draws move: loss ratios
by accident year 82.4%, 83.7%, 67.5%, 61.3% and 68.1% for 2022 to 2026 (were 89.9%, 74.5%, 66.4%, 64.6% and 66.9%),
overall 71.4% (was 71.2%); 23,104 claims (was 22,831); terms with a claim end the policy 1.54 times as often as
terms without (was 1.60). `validate.py` runs 212 checks (was 207), all passing on the default run and seed 101. The
test suite has 99 tests.

## Audit of v1.1.10 (25 November 2026)

An audit of v1.1.10 (`main` at `7f6f4d1`, report in [realism-audit-v1.1.10.md](realism-audit-v1.1.10.md)) rebuilt the
default run (content hash `9774ec39a673aeea`) and seed 101 (`ccf9e0445a89c5c8`); both passed all 203 checks. It
reported eight findings, with record IDs, code locations and acceptance tests. All eight reproduce on the same
builds. Seven are **confirmed and fixed** in the generator; F3 is **confirmed and fixed in the documentation** (the
field keeps its values, whose meaning is now stated). "After" figures are from the default run after this change
(content hash `f50d197acf7a40b4`) and seed 101 (`f7c338f8f7c20dce`); both pass all 207 checks. On v1.1.10's default
run the four new checks and three that were tightened fail (seven in all; F7's needs a December valuation).

| # | Finding | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|
| F1 | Original renewal offers made from a car list and premiums rewritten later by a backdated write-off | 41 offers; 41 (the audit's counts) | 0; 0 (50 and 39 offers now keep the lost car, at the premiums of the day) |
| F2 | Hard-braking and rapid-acceleration rates that no whole number of events can give | 40,916 and 41,213 of 61,927 windows; 40,431 and 40,652 of 61,062 | 0 and 0; 0 and 0 |
| F3 | `driver_incident.known_date` documented as the day the insurer learned of the incident | 12,233 of 16,644 new-business rows dated before the quote | Values kept; documented as the record's posting date |
| F4 | Every 2011-21 non-electric Kia and Hyundai without an immobilizer and in the theft wave | 6,216 of 6,216; 6,248 of 6,248 | 3,562 of 6,248; 3,490 of 6,185 |
| F5 | Rated ages counted in 365.25-day years, so a driver changed class a day late | 577 rows (315 drivers, 70 across a class boundary); 521 (305, 58) | 0; 0 |
| F6 | A void numbered before the check it cancels | 8 of 75 voids; 9 of 59 | 0 of 47; 0 of 46 |
| F7 | A mid-December valuation closes the year early | 36 closing lines on 15 December, $891,643.64 to surplus (seed 11, 1,500 policies) | 0; the year to date stays open |
| F8 | Animal collisions charged to the named insured | 529 claims, all naming the named insured; 579 | 566, naming the car's drivers as other crashes do; 582 |

**F1. Original offers and backdated write-offs.** Confirmed. The offer was evaluated from the expiring term's rows in
force on the offer day, after the whole term had been simulated, so a car written off before the offer but reported
after it was already gone, and the other cars already carried the re-rating made at the report (without the
multi-car discount). `simulate.known_in_force` now rebuilds the policy as the company knew it on the offer day: a row
counts once it is rated, and a row that ended at a change learned of later (the lost car's, and the others' rows cut
at the backdated removal) is still running. Read this way, the audit's example (policy 48529's April 8, 2022
offer in the v1.1.10 data) holds both cars and $1,839.21 of expiring premium, as the audit worked out; the revision
on the report date, May 9, drops the lost car. `validate.py`'s renewal check rebuilds the same view from the
published rows (a row's end is known when the term's rows starting there were rated, or, for a write-off with no such
row, at the claim's report) instead of the rewritten intervals. As the audit expected, its SQL still matches
backdated rows (70 and 60 rows); the check is on the offer values. A unit test builds the two-car case and moves the
report later: the original offer is unchanged and the revision moves with the report. **Remaining, documented:**
when the claim is reported only after the renewal has taken effect (8 cars in each book), the renewal term is still
rated without the lost car from its start ([limitations.md](limitations.md)).

**F2. Event rates.** Confirmed. `telematics.metrics` now draws each driver's underlying rates, then whole events over
the whole miles driven (`miles_driven` is what the device counted), and publishes the rates from those counts; a
customer who leaves part-way is shown the miles and events up to then (`telematics.part_of`, a binomial share of the
window's events) and the score of that driving. The score reads the events with the average driver's rate over the
first 100 miles (`CREDIBILITY_MILES`), so a window with no events (429 in the default run) is scored, and a window
of a few miles says little either way; zero miles record zero events. The score and discount distributions barely
move (mean score 76.3 before and after; average earned discount 17.9% against 18.0%; windows under 500 miles score
81.3 against 81.4). A new check confirms every rate is a whole number of events over the miles.

**F3. What `known_date` means.** Confirmed: the date is the source's posting date (the conviction reaching the
driving record, the accident reaching a claims-history report, or the company's own claim crossing $1,000), not the
day Lakefront first looked. That is the date rating and underwriting use (an incident counts from it), and the
insurer pulls the reports at the quote and when a driver is added, so incidents posted before then are known then.
The values are kept and the dictionary, README and website now say so; a carrier-receipt column was not added.

**F4. The theft wave's cars.** Confirmed. A 2011-21 Kia or Hyundai now has an immobilizer as its series had one that
model year (`config.KIA_HYUNDAI_IMMOBILISER`): for 2015-19 from HLDI Bulletin 38(28) (December 2021), Table 1, which
lists the series with the immobilizer optional or not available (so a series it leaves out had it as standard);
other model years take the nearest year HLDI documents; series first sold after 2019 follow the 2023 software
campaign (the 2020-21 Venue and the 2021 K5 and Seltos had steel-key trims; the Telluride is not on Kia's list).
Where it was optional, 40% of cars are assumed to have it (the push-button-start trims, `KIA_HYUNDAI_OPTIONAL_SHARE`):
no trim mix is published, and at 40% about three in five of the brands' 2011-21 cars are key-start, about what the
campaign's 8.3 million eligible vehicles imply. The answer key's `kia_hyundai_theft_exposure` is now exactly the
cohort's cars without an immobilizer. `validate.py` checks HLDI's corroborated cases (the Rio and the 2015-17 Accent
never have one; the 2017-19 Sorento, the 2019 Veloster and the series HLDI leaves out always do; the big optional
series have both) and prints the insured-car mix (43% of the cohort with an immobilizer) apart from HLDI's series
mix (26% of 2015 series standard). Thefts per 1,000 comprehensive vehicle-years of the exposed cars are now 9.2,
15.1, 8.2, 3.6 and 5.2 in 2022 to 2026 (others 1.0 to 1.5): the rate per exposed car is as before, and the equipped
cars no longer dilute it; the counts are small, so the peak year moves between runs.

**F5. Ages.** Confirmed. Ages are now completed calendar years (`refdata.completed_years`, `Calendar.age`): an age goes
up on the birthday, and a 29 February birthday is reached on 1 March in a common year. The rated age, the class, the
under-25 occasional operator, the good-student age limit, three years licensed (inexperienced operator) and the
quote's ages all use it. The audit's driver (born 19 January 2001) is rated 21, class `21-24 F`, on her 21st
birthday. A check compares every
rated age with the driver's birth date and the class with its age band; unit tests cover the day before, on and
after a class-changing birthday and the 29 February convention.

**F6. Void order.** Confirmed: same-day legs were ordered by signed amount, so a void (negative) came first.
`claims.in_order` now puts a void after the check it cancels and the reissue after the void, the rest by amount, and
payment IDs follow it. A check confirms every void's ID is above its check's; a unit test replays an issue, void,
reissue and an unrelated payment on one day without the paid balance going negative.

**F7. Year-end on a December valuation.** Confirmed with the audit's build: three closings on 15 December moved
$891,643.64 to surplus. `ledger.build` now closes a year only when its 31 December is on or before the valuation date.
The ledger check now requires every closing on 31 December, once per company, for exactly the years ended by the
valuation date. The same build now closes 2022 to 2024 only and passes; a unit test builds a mid-December book.

**F8. Animal collisions.** Confirmed: the comprehensive path drew no driver, so the claim fell back to the named
insured. A collision with an animal now draws the driver at the wheel from the car's usage, as other crashes do
(`truth.simulate`); it stays a comprehensive, not-at-fault loss, and payments to the insured still go to the named
insured. Parked-car and other comprehensive losses keep the named-insured fallback, documented as such. A check
confirms that on cars whose rated driver is not the named insured most animal claims name someone else (84%, as
84% of not-at-fault crashes; v1.1.10: 0%).

**Found while checking.** Seed 101 turned up one more defect of the occasional youthful kind: a replacement for a car
written off that joins in the same period was rated before the household's car assignments were refreshed, so a
young driver whose own car had been lost still counted as having one (one period). The assignments are now
refreshed before the replacement is rated.

### External comparisons

The audit's external comparisons are **agreed, already documented**; none supports retuning. Collision and
comprehensive take-up (83.3% and 88.2% of 2023 exposure against Illinois' 82.6% and 87.5%) and national collision
frequency and severity (1.31 and 0.90 times) are inside their bands and are tuning targets, so agreement is by
construction, as [benchmarks.md](benchmarks.md) says. More but smaller collision claims than the national table is
what an urban book with an older fleet would show, and the severity side is the damage model's known pull toward
total losses on older, cheaper cars (benchmarks §3), which would need its own evidence on repair cost by age to
change. The tail (the costliest 1% of vehicle-years with a claim carry 16.0% of synthetic cost, 23.8% of real) and
the shared-factor Gini (0.106 against 0.222) are against a Spanish portfolio with effectively unlimited injury
cover, other products and defective claim counts; [real_data_comparison.md](real_data_comparison.md) already lists
both as material differences and names the frequency level, claim-count dispersion and coverage mix as things not
to change on that evidence. The comparison script already works on vehicle-years (the audit's period-length
caveat): rerun on this change's default book it gives 17.7% and 0.104. The audit's conclusion, that the book suits
portfolio analysis better than extreme-loss estimates or model performance for a real Chicago insurer, matches
[limitations.md](limitations.md).

### What changed in the data

Every 2011-21 Kia and Hyundai with an immobilizer leaves the theft wave (2,686 of 6,248 cars in the default run);
telematics rates are whole events; rated ages move to the birthday (577 rows in v1.1.10's book, 70 of them across a
class boundary); animal claims name
the car's driver; a few dozen original offers keep a lost car. These change later random draws, so every figure of
the default run moves a little: loss ratios by accident year 89.9%, 74.5%, 66.4%, 64.6% and 66.9% for 2022 to 2026
(were 83.7%, 80.3%, 65.0%, 60.2% and 69.1%); 2022's actual is 1.11 times its expected, inside its band, from a few
large injury claims (that year's bodily injury total has a standard deviation of 3.5% of premium); overall 71.2%
(was 70.5%); annualized retention 81.3%; 22,831 claims (was 22,670). `validate.py` runs 207 checks (was 203), all
passing on the default run and seed 101. The test suite has 93 tests.

## Audit of v1.1.9 (25 November 2026)

An audit of v1.1.9 (`main` at `de3495e`) rebuilt the default run (content hash `4612b99cdbc9e521`) and seed 101
(`edd0a9d11cbe5828`); both passed all 193 checks, with the previous round's 18 fixes holding. It reported ten
findings no check covered. All reproduce (F9 on seed 101 only) and all are **confirmed and fixed**; for F7 the
opening book's placement is documented rather than reconstructed (below). "After" figures are from the default run
after this change (content hash `9774ec39a673aeea`) and seed 101 (`ccf9e0445a89c5c8`). Each finding has a check in
`validate.py`; on v1.1.9 the new checks fail on the default run (8) and seed 101 (9; the salvage check fails only
there).

| # | Finding | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|
| F1 | A car lost in a claim removed, re-rated, booked and confirmed before the claim was reported (some unreported at the valuation date) | 8 unreported claims' cars removed, 1,113 bookings and 1,810 re-rated rows before the report; 6, 1,145, 1,768 | 0; 0 |
| F2 | Occasional youthful operator surcharge with no young driver lacking a car, or on two cars | 98 periods, 3 with two cars; 124, 19 | 0; 0 |
| F3 | Divorced spouses still married; a couple killed together leaving a widow | 646 of 646; 650 of 650 and 1 couple | 0; 0 |
| F4 | Fatal crashes without a police report; a rental after the only driver died | 3 and 1 rental ($680); 7 and 1 ($640) | 0; 0 |
| F5 | A lapsing policy paying endorsement bills due after its missed installment | 14 (5 by bank draft); 10 | 0; 0 |
| F6 | Staff calls on Saturday holidays; change confirmations and billing notices on or after a cancellation | 15, 844, 11; 17, 825, 15 | 0; 0 |
| F7 | New policies placed with a company on incidents known after the quote | 85 with such an incident, 30 placed otherwise; 93, 31 | 0; 0 |
| F8 | Opening telematics enrollments on random days rather than a term's effective date | 1,602; 1,568 | 0; 0 |
| F9 | A car its owner kept after a total loss claiming again in the same term | 0; 2 | 0; 0 |
| F10 | Dictionary and website wording | 5 items | fixed |

**F1. Removals before the claim is reported.** Confirmed: a car's removal, the other cars' re-rating, the
endorsement and the cancellation of an emptied policy all happened the day after the loss, whenever the claim was
reported. The simulation now draws the claim's first notice when the loss happens (`claims.first_notice`, used by
claims development too). A car lost in a claim with a physical damage, rental or towing feature (all opened at first
notice, so on the claim's report date) is taken off once the company knows: the removal is still backdated to the day
after the loss, as insurers do, but the re-rated rows carry the report date as their `rating_date`, and the
endorsement, the cancellation and their confirmations are booked no earlier. A car whose claim is not reported by
the valuation date stays on the policy, as far as the extract knows, with no further losses (its renewal includes
it). A wreck with only liability claims, presented later, is the customer taking the car off, the next day.
`validate.py`'s rule that a row is rated by its start now allows exactly these backdated rows.

**F2. Occasional youthful operators.** Confirmed, all three causes. Ranks are never reused (a car written off keeps
its rank for its replacement); a driver left with only a spare car drives it as their main car, re-rated from the
change (`simulate._promote_spares`); and a newly licensed teenager or a new spouse without a car takes over a spare
car the household already has (`_give_spare_car`). The surcharge now falls on one car, and only when a listed driver
under 25 has no car of their own.

**F3. Marital status.** Confirmed. A divorcing spouse is now divorced too, and when a couple dies on the same day
neither is recorded as widowed: the spouse of a named insured who dies that day does not take the policy over as a
widow, and the policy ends with its named insured.

**F4. Fatal crashes.** Confirmed. A crash that killed an insured carries that fact to its claim even when no claim of
the victim's own records it (no medical payments cover), so it has a police report; so does a crash whose driver
died by the next day, whatever the death is put down to. A rental ends when the household's only driver dies
(`simulate._rentals_until_death`), and one already settled from a loss late in a term is cut back when the death
falls early in the next (`claims.Development.stop_rentals`: the payment and the other insurer's repayment shrink to the
days before the death).

**F5. Endorsement bills on a lapsing policy.** Confirmed. Every bill due on or after the missed installment of a
policy cancelled for non-payment now goes unpaid; only the missed installment's own draft is attempted.

**F6. Contacts.** Confirmed. No staff calls on a Saturday holiday; a change and a cancellation are confirmed when they
are booked (`premium_transaction.processed_date`); and nothing is confirmed, chased or warned of from a policy's
cancellation day on.

**F7. Company placement.** Confirmed. A new policy's quote day is now drawn with the population, and its company is
chosen on the score, prior insurance and record known that day; the simulation and the quote table use the same day.
**Opening book, documented:** a policy already renewing when the extract begins is placed on its record as it
entered the extract (known before its opening term could be offered), because its record when first written, often
years before, is not retained (driving records go back three years). `limitations.md` and the dictionary say so.

**F8. Opening telematics enrollments.** Confirmed. A policy already enrolled on 1 January 2022 joined on one of its
earlier term effective dates, within about three years.

**F9. Salvage cars.** Confirmed on seed 101: a car kept on a salvage certificate lost no further claims in its own
period but could in a later period of the same term. It now has none for the rest of the term, a storm's included
(a catastrophe no longer strikes a car on a salvage certificate).

**F10. Documentation.** Confirmed and fixed: the prior-carrier report source, `telematics_enrolled`, the claim table's
"totals", the ZIP code example and the v1.1.9 changelog entry.

### What changed in the data

Removals after a claim are booked and confirmed later, at the report, and a few cars lost late in 2026 stay on
their policies; spare cars pass to drivers without one, so fewer cars carry the occasional youthful operator
surcharge; lapsing policies collect less; contacts after cancellations drop; a few new policies change company.
These change later random draws, so every figure of the default run moves a little: loss ratios by accident year
83.7%, 80.3%, 65.0%, 60.2% and 69.1% for 2022 to 2026 (were 82.5%, 81.0%, 67.4%, 59.5% and 66.4%), overall 70.5%
(was 70.1%; 68.3% to 71.3% across five seeds), annualized retention 81.2%; 22,670 claims (was 22,725).
`validate.py` runs 203 checks (was 193), all passing on the default run and on seeds 7, 11, 23 and 101. Seed 42 passes
every integrity check but falls just below one tuning band: its bodily injury frequency is 0.67 paid claims per 100
car-years against a floor of 0.70. Its injury losses are 0.97 times the answer key's expected ones, so the book that
seed drew has fewer injury claims, not bad luck; like for like against national it is 0.91, inside its band, and the
band is not widened ([benchmarks.md](benchmarks.md)). The test suite has 88 tests.

Checking the seeds turned up three more defects of the same kinds, fixed here: a storm could strike a car on a
salvage title (seed 23; F9), a rental settled from a loss late in a term could run past the death of the household's
only driver early in the next (seed 42; F4), and when a couple died on the same day the spouse could take the policy
over as a widow first (seed 23; F3).

## Audit of v1.1.8 (24 November 2026)

An audit of v1.1.8 (`main` at `635ea6f`, the merged PR #16) rebuilt the default run (content hash `4a9b0599022f5117`) and
seed 101 (`df2bb4217f33dc5e`); both passed all 175 checks. It found the previous round's fixes holding and
reported 18 record-level findings that no check covered. All 18 reproduce on both books (F6 and F14 on the
default only in the form reported; F14 measured as rows that span a write-off) and all are **confirmed and
fixed**, F10's third part in part (below). "After" figures are from the default run after this change (content
hash `4612b99cdbc9e521`) and seed 101 (`edd0a9d11cbe5828`). Each finding now has a check in `validate.py`; the new checks fail on the
old default run (17 of them; the vendor-concentration and solo-death rental checks pass there and failed only on
seed 101).

| # | Finding | Before (default; seed 101) | After (default; seed 101) |
|---|---|---|---|
| F1 | Medical providers never paid: every medical payment went to the insured (some jointly with an attorney) | 0 of 220 providers used; 0 of 220 | 154 of 220 providers used, 54% of medical payments to a provider; 147 of 220, 61% |
| F2 | A revised renewal billed, and paid, its re-rated premium before the change that re-rated it | 8,583 first bills before the rating date, 1,027 paid; 8,450, 955 | 0; 0 |
| F3 | Expense reserve left open on a litigated feature between its close and a reopening | 2 features; 2 (one at the valuation date) | 0; 0 |
| F4 | Loss reserve held after the supplemental payment that settles a reopening | 325 of 692 reopenings; 305 of 613 | 0; 0 |
| F5 | Endorsements with no change: a period ended at a change that could not happen, re-rating the policy and sending a change confirmation | 458 endorsements (785 rows); 509 | 0; 0 |
| F6 | A revised offer dated after the valuation date | 1; 0 | 0; 0 |
| F7 | Fatal crashes without a police report; a rental after a crash that killed the household's only driver | 3 of 13; 9 of 20 and 2 rentals | 0; 0 |
| F8 | A car traded in on the day the policy ended with its insured's death (no exposure); main driver reassigned on a policy that had ended | 1 car, 3 drivers; 0, 8 | 0; 0 |
| F9 | Injury claims closed without payment labeled as fractures, head injuries or a fatality | 139; 128 (one fatality) | 0; 0 |
| F10 | Cash below zero (refunds before payment); a final balance before a returned draft; cancellations keyed after the valuation date | 75 terms, 2, 9; 74, 1, 9 | 0, 0, 0; 0, 0, 0 |
| F11 | Named insured not yet licensed, or under 18, at inception; policies with no driver at inception | 84 policies, 15 with another driver first; 93, 26 | 0; 0 |
| F12 | A quote's youngest driver a year older than its named insured | 125; 129 | 0; 0 |
| F13 | Prior-carrier reports known after the driver left | 2; 3 | 0; 0 |
| F14 | Multi-car discount kept after a write-off left one car | 3,042 rows; 2,892 | 0; 0 |
| F15 | One vendor taking almost a whole trade (Pareto weights with no mean) | top rental firm 58%, 3 of 6 unused; top appraiser 99.7% | top rental firm 67%, all 6 used; top appraiser 22%, all 10 used |
| F16 | A crash's rental and tow subrogation months apart from its repair's | 1.5% the same day; 1.1% | 100%; 100% (a reopening's share apart) |
| F17 | Payments to an estate by EFT; calls and notices to a dead insured after the cancellation | 9 of 26 by EFT, 6 contacts; 26 of 60, 4 | 0; 0 |
| F18 | 1985 Subaru RX Turbo without engine data; dictionary drift | 1 row; 1 | 0; 0 |

**F1. Medical payments.** Confirmed: once every medical payments feature named its injured driver (PR #16), the
step that pays the policy's own people as the insured overwrote the 60% of medical payments meant for providers.
It now applies to uninsured motorist claims only; medical payments go to a provider or to the person (their estate
after a death), never jointly with an attorney. `claim_payment.payee_type` now lists `Insured and Attorney`.

**F2. Revised renewals billed early.** Confirmed. The first bill was dated the offer day but billed the premium
booked on the rating day. It is now issued on the rating day (the revised offer, for a renewal re-rated before it
took effect), so it bills a premium known that day and cannot be paid before it.

**F3 and F4. Reserves after a close or a supplement.** Confirmed. The expense reserve now closes at the feature's
first close (every legal bill is paid by then; a reopening pays no expense), and a supplemental payment ends the
loss reserve as a final payment does.

**F5. Endorsements with no change.** Confirmed: a scheduled change that would be refused when applied (a trade of a
car already written off, a sale from a one-car household, a teenager whose parents are too young) still ended the
period. Changes are now checked against the policy as it stands before they can set a boundary (`simulate._feasible`),
and a boundary set by a change to a car lost in the same period is moved to the next change that can still happen.
A car written off the day before its own scheduled sale or trade is recorded as removed on that boundary.

**F6. Revised offer after the valuation date.** Confirmed: a car wrecked on the valuation date leaves the next day,
and that change reached the pending offer. A change after the valuation date no longer revises an offer.

**F7. Fatal crashes.** Confirmed. Every crash that killed someone now has a police report, and an injury or medical
payments claim counts as someone hurt at the scene. A crash that killed every listed driver of the household pays
no rental.

**F8. Same-day death and changes.** Confirmed. Drivers leaving are now applied first each day; a death that ends the
policy (no one to take it over) stops that day's other changes, and its cars are not handed over.
`insured_vehicle.primary_driver_id` is the driver on the car's latest exposure row, as its use and mileage are.

**F9. Unpaid injuries.** Confirmed: injury type and attorney involvement read the claim's gross damages rather
than what was paid, so a claim closed without payment could be labeled severe. Both now read the payment.

**F10. Billing timing.** Confirmed. (1) A refund now goes out once the bills already sent are paid and the premium
received covers it and the refunds before it (`billing._covered`); one that is never covered is settled by the
cancellation. (2) A final balance waits for any bank draft still in flight. (3) A cancellation at the customer's
request is keyed within at most ten days, and one in effect by the valuation date (as is any endorsement) is booked
by then. **In part:** a cancellation is still keyed a few days after it took effect, backdated, as in practice, so
a bill sent in between is canceled and anything paid on it refunded; the check is that no cancellation in effect
is missing from the ledger and that cash never goes below zero.

**F11. Named insured at inception.** Confirmed. A tenure that would have begun before the named insured turned 18 is
shortened, and one written after a late licence means they were licensed by then, so every policy's first driver
joined it at its inception.

**F12. Quote ages.** Confirmed: the named insured's age used the unrounded age, the youngest driver's the whole-day
birth day. Both now use the birth day (`quotes._age_on`).

**F13. Prior-carrier reports.** Confirmed. A prior-carrier claims report, like a driving record, is ordered only
while the driver is insured here.

**F14. Multi-car discount after a write-off.** Confirmed. A car written off while another stays is now removed by an
endorsement on the day it leaves (`simulate._cut_at_removal`, as a crash death cuts a period), re-rating the other
cars. When a household loses two cars this way, one after the other, and is left with none, a replacement that
would come after its renewal can be offered now cancels the policy, as it does when it loses its only car (found
while fixing this: a renewal offer for no cars).

**F15. Vendor concentration.** Confirmed. Vendor sizes are now log-normal: a few vendors take more than their share
of a trade, none nearly all of it, and every vendor gets work in a full-size run. Rentals stay the most concentrated
trade on purpose (an insurer bills most replacement rentals directly through one main rental company: 67% in the
default run, up to 91% on another seed); the check that no vendor takes three quarters of a trade leaves rentals
out.

**F16. Subrogation timing.** Confirmed. The other insurer repays a crash's repair, rental and tow together, after the
last of them closes; a reopening's share still comes after its own supplement.

**F17. Estates.** Confirmed. Payments to an estate are checks, from the day the person is removed (`<=`). After a
policy ends with its insured's death every contact is a letter to the estate, with no notice of cancellation or
change confirmation.

**F18. Catalog and dictionary.** Confirmed. The 1985 Subaru RX Turbo has its engine (four cylinders, 1.8 litres:
EPA's record is blank, filled in `build_vehicle_catalogue.ENGINE_GAPS`), and the dictionary's payee types, first
bill date, final balance date and change reasons match the data.

### What changed in the data

Medical payments go to providers again; revised renewals are billed later and refunds wait for the cash, so
receipts move; write-offs on multi-car policies add an endorsement (exposure rows 446,579, was 439,321) and end
the multi-car discount sooner, which changes premiums a little; drivers who were added after their policy's
inception now join at it, shortening a few opening-book tenures. These change later random draws, so every figure
of the default run moves a little: loss ratios by accident year 82.5%, 81.0%, 67.4%, 59.5% and 66.4% for 2022 to
2026 (were 84.5%, 79.5%, 65.6%, 62.9% and 63.3%), overall 70.1% (was 69.8%; 69.6% to 72.2% across five seeds),
annualized retention 81.3%; 22,725 claims (was 22,933). `validate.py` runs 193 checks (was 175), all passing on
the default run and on seeds 7, 11, 23, 42 and 101; the test suite has 83 tests.

## Audit of v1.1.7 (23 November 2026)

An audit of v1.1.7 (commit `529956c`) rebuilt the default run (content hash `6a360e75d7d87f3f`) and an
independent seed (101, `dc2325b798e03cb4`), found the previous round's five fixes holding, and reported three
record-level issues; both books passed every check. All three reproduce and are **confirmed and fixed**; for
the third, at the owner's request, crash deaths are now modeled rather than excluded: of the insured at the
wheel, and of the household's other drivers riding along. "After" figures are from the default run after
this change (content hash `4a9b0599022f5117`) and seed 101 (`df2bb4217f33dc5e`).

| # | Finding | Verdict | Before (default; seed 101) | After |
|---|---|---|---|---|
| F1 | Subrogation received before a reopening's supplement had been paid | Confirmed and fixed | 15 features ($7,934); 15 | 0; 0 |
| F2 | A car handed to another driver keeps the old driver's mileage and use | Confirmed and fixed | 1,295 of 1,295 switches unchanged; 1,421 of 1,421 | 1,339 switches, 93% re-rated; seed 101: 1,431, 92% |
| F3 | A first-party fatality whose driver keeps driving | Confirmed and fixed: crash deaths modeled | 0; 1 | 0; 0 (everyone killed in a crash, at the wheel or riding along, recorded as deceased) |

**F1. Recoveries ahead of payments.** Confirmed, and the cause is as described: subrogation was set on the
feature's eventual paid loss and received after its first close, so a feature that later reopened had already
received the supplement's share. The other insurer repays a claim as it is shown it: the share for the payments
to the first close (never more than they come to, less the salvage) is now received after that close, and a
reopening's share after its supplement is paid (`claims._schedule`). The total recovered, and so every ultimate,
is unchanged. Salvage is the sale of the wreck, one sale received after the settlement and never more than the
whole settlement; on a cheap car with a high deductible it can fetch more than the payments before a reopening,
and then the wreck is sold once the supplement is paid (found on seeds 7 and 101 after the first fix). `validate.py` checks the cumulative position on every payment date, and a unit test feeds the check
the audit's example (claim 133163).

**F2. Handover without new usage.** Confirmed. `_hand_over_cars` gave the car a new main driver but never
redrew its mileage and use, as moves and replacement cars already did. It now does, from the new driver's
commute, age, employment and whether the car is an extra one for them, dated to the handover so earlier
telematics periods keep their mileage (`Sim.mile_changes`); the re-rated row starts that day. A child under 16 is
no longer given the car. Not every switch changes the rated figures (a redraw can land on the same rounded
mileage); `validate.py` checks that most do.

**F3. First-party fatality.** Confirmed on seed 101: an uninsured motorist claim's first claimant, the policy's
own driver, was labeled a fatality while staying on the policy. Injury types were set from a claim's eventual cost
after the simulation, so a death never reached the household's records. A crash can now kill the insured at the
wheel (`config.CRASH_DEATH_*`: assumed rates sized on NHTSA's counts, higher in single-vehicle and severe crashes
and for older drivers), and the death is fed back into the simulation as the audit recommends: the driver leaves
the policy the day after dying, on the day of the crash or within a month (a LEAVE event, `simulate._crash_deaths`),
so a surviving spouse takes the policy over or it is canceled, their cars pass to the household's other drivers,
the policy's rows end that day and it is re-rated without them, and they drive nothing after the crash. Their own
claims (medical payments, uninsured or underinsured motorist) are fatalities, valued above the limit and so paid
it, and paid to their estate after the death; any other first-party injury is at worst a head or spinal one, and
third-party claimants, whom the data does not follow, can still be killed. A death that cannot be placed
coherently (in a replacement car that joined mid-period, or on a term's last day) leaves the driver badly hurt
instead. At the owner's further request, the household's other listed drivers riding along (`config.RIDE_ALONG_P`)
can die in the same crash, at a little less than the driver's risk: all of a crash's dead leave the policy the same
day, each has a medical payments claim of their own (and an uninsured motorist claim when the other driver was
uninsured or underinsured), and the new column `claim_feature.injured_driver_id` names the listed driver each such
feature is for. A household member killed while another drove has no bodily injury claim on the policy (Illinois
enforces the household exclusion then, 215 ILCS 5/143.01). `validate.py` checks that everyone killed in a crash
is recorded as deceased within a month of it and drives in no later crash, and that a feature's injured driver was
on the policy; unit tests check how a death cuts a policy's period, with a driver and a passenger killed together.
Children under 16 and passengers from outside the household are not followed, and the answer key's expected
losses leave out the deaths' own claims, a small amount ([limitations.md](limitations.md)).

### What changed in the data

Recoveries move later on reopened features (their totals are unchanged); cars passed to another driver are
re-rated on new mileage and use, which changes their premiums and true claim rates a little; drivers and the
household's other drivers riding along can die in crashes (11 in the default run, 2 of them riding along; 6 with a
claim of their own), which ends or passes on their policies. Because these change later random draws, every
figure of the default run moves a little: loss ratios by accident year 84.5%, 79.5%, 65.6%, 62.9% and 63.3% for
2022 to 2026 (were 81.3%, 70.4%, 67.5%, 58.2% and 65.5%), overall 69.8% (was 67.6%; 69.5% to 71.5% across five
seeds), annualized retention 81.3%; 22,933 claims (was 23,097). `validate.py` runs 175 checks (was 171), all
passing on the default run and on seeds 7, 11, 23, 42 and 101; the test suite has 79 tests.

Seed 101, rebuilt after these changes, is inside every calibration band. Before them, it had missed one: its bodily
injury frequency came to 0.66 per 100 car-years against a floor of 0.70, with its bodily injury losses 0.89 times
the answer key's expected ones, which is claim luck (calibration moves expected and actual together). Across the
five seeds in [benchmarks.md](benchmarks.md) that frequency runs 0.72 to 0.79; the band is not widened.

## Follow-up checks (22 November 2026)

Independent checks of v1.1.6 (content hash `4a1f9ef22b9bc813`) reported four reproducible defects and one
statistical miss. Each defect reproduces and is **confirmed and fixed**; "before" figures are from v1.1.6 and
"after" from the default run after this change (content hash `6a360e75d7d87f3f`).

| Finding | Verdict | Before | After |
|---|---|---|---|
| Rental reimbursements paid in full before enough rental days could have passed | Confirmed and fixed | 868 of 4,095 paid rentals | 0 |
| Payments to named insureds after their death | Confirmed and fixed | 6 payments | Paid to the estate (11 payments) |
| Later household changes alter earlier telematics measurements and discounts | Confirmed and fixed | A move after the offer day changed the mileage scored before it | Each period is measured on the mileage driven in it |
| Renewal decided on a later named insured's age | Confirmed and fixed | The current named insured at the time of simulation | The named insured on the offer day |
| Mileage and use published only as their last values | Confirmed and fixed | `insured_vehicle` only, at the simulation's last state | Rated values on every exposure row; `insured_vehicle` as of the valuation date |
| A seed narrowly outside one calibration band | Agreed: statistical, not a defect | | See below |

**Rentals.** A rental feature closed, and was paid, after a delay drawn without regard to how long the car was
kept: in v1.1.6 a fifth of paid rentals were paid before enough days had passed since the loss for the rental to
cost that much at its daily limit (the lowest number of days its amount allows). The rental's length now
travels with the claim (`truth.py`), the feature closes after the car is returned plus the invoice, and its
payment is made only after the return (`claims.py`). `validate.py`: "a rental is paid in full only once enough
days have passed since the loss for it to cost that much at its daily limit".

**Estates.** When the named insured dies and the policy ends with them, a claim already open was still paid to
them by name. A payment due to someone who has died before the payment day now goes to "Estate of" them, as it
would in practice; the insured-name check reads through the prefix, and a new check requires the estate exactly
when the person had died.

**Telematics and later changes.** Confirmed as described. A renewal's telematics scores are calculated on its
offer day for the driving up to it, but the simulation reaches that step after it has applied the rest of the
expiring term's household changes. Since v1.1.6 a move redraws the cars' mileage, so a move between the offer
day and the renewal changed the mileage behind the score of the driving before it, and with it the discount;
a move inside a scoring period also applied its new mileage to the whole period. Each mileage change is now
recorded with its day (`Sim.mile_changes`), and a period is measured on the day-weighted mileage of the days in
it (`simulate._miles_then`); a unit test checks that a later change leaves an earlier period unchanged. Drivers
and garaging were already read as they were on the days scored.

**Renewal age.** The renewal decision used the age of the policy's named insured as the simulation then held
it, which could be a surviving spouse who took the policy over after the offer day. It now uses the named
insured on the offer day, from the dated history the claim and payment records already use.

**Mileage and use over time.** Mileage and use change with a move or a new main driver, but `insured_vehicle`
showed only their last values, from the end of the simulation (which runs past the valuation date for terms in
force). `exposure` now has `rated_annual_mileage` and `rated_primary_use`, the values each period was rated on,
and `exposure_truth` has `true_annual_mileage` for each period. `insured_vehicle`'s use, mileage and parking
(and `insured_vehicle_truth.true_annual_mileage`) are as of the valuation date or the car's removal: those of
its latest exposure row starting by then. `validate.py` checks they match.

**The calibration miss.** Every calibration band is a statistical check on one draw of the book: a different
seed has different claim luck, and `validate.py` reports a band missed on a full-size book as a failure so it is
not overlooked. Across the five seeds in [benchmarks.md](benchmarks.md) the closest to an edge are bodily injury frequency per 100 car-years (0.71 to 0.83 against a band from 0.70),
bodily injury severity relative to national (0.87 to 0.99 against 0.85 to 1.15) and incurred against the
answer key's expected losses (0.94 to 1.01 against 0.93 to 1.07); bodily injury, with a few hundred paid claims
a year, is the noisiest.
An independent seed just outside one band, with every integrity check passing, is within that spread; the bands
are not widened for it, and [benchmarks.md](benchmarks.md) gives the spread to judge such a miss by.

### What changed in the data

Rental and estate fixes change dates and payee names only; the telematics fix changes some scores and so some
telematics discounts; the renewal fix changes a few renewal decisions. Because the rental timing and the
mileage records change later random draws, every figure of the default run moves a little: loss ratios by
accident year 81.3%, 70.4%, 67.5%, 58.2% and 65.5% for 2022 to 2026 (were 77.9%, 77.7%, 68.8%, 59.7% and 66.3%),
overall 67.6% (was 69.1%; 67.6% to 70.5% across five seeds), annualized retention 81.3% (was 81.2%); 23,097
claims (was 22,845) and 103,928 reserve transactions (was 104,316). `validate.py` runs 171 checks (was 168), all
passing on the default run and on seeds 7, 11, 23 and 42; the test suite has 75 tests.

## Two further realism audits (22 November 2026)

Two more audits, independent runs of another AI assistant, both read the default run at content hash
`963889a73f229de8` (all 145 checks passing) and listed records that still contradict their business context,
modeling shortcuts and statutory gaps. The first had 17 findings (numbered 1 to 17 below), the second 23
(F1 to F23); six of the second's repeat the first's. Each is answered as above. "After" figures are from the
default run after this change (content hash `4a1f9ef22b9bc813`).

### First audit

| # | Finding | Verdict | After |
|---|---|---|---|
| 1 | Unpaid December 2026 agency statements keyed as if created in 2000 | Confirmed and fixed | A statement's key follows the month it is drawn up |
| 2 | Bound quotes numbered first within each day | Confirmed and fixed | Quotes are numbered in the order asked for, bound and lost mixed |
| 3 | Formula reserves for every coverage trended at bodily injury's rate | Confirmed and fixed | Each coverage's formula reserve follows its own severity trend |
| 4 | Several defense firms on one lawsuit | Confirmed and fixed | One defense firm, appraiser, bill reviewer, salvage auction and subrogation insurer per claim |
| 5 | Represented uninsured motorist claimants paid under a stranger's name | Confirmed and fixed | The first claimant is the policy's own injured person ("Insured" or "Insured and Attorney") |
| 6 | Underinsured motorist claims on 25/50 minimum UM limits | Confirmed and fixed | Underinsured motorist only above the 25/50 minimum (215 ILCS 5/143a-2(4)) |
| 7 | Fraud referrals after the claim closed | Confirmed and fixed | Referred while the claim is open |
| 8 | A surviving spouse rated at the deceased's age; cars written off still counted | Confirmed and fixed | Current named insured's age; the car count follows the cars on the policy |
| 9 | Weekend hires, appointments and write-offs; fixed holidays at weekends; agents quoting on holidays | Confirmed and fixed | Business days throughout; agencies closed on four major holidays |
| 10 | A crash's coverages independent of one another | Confirmed and fixed | A crash severity shared by collision, property damage, injury, medical, tow and rental days (Gaussian copula) |
| 11 | Competitors copy our planted pricing errors; a December 2026 quote cliff | First part fixed; second agreed, documented | Competitors price near the true risk, so under-priced segments convert more |
| 12 | Appraisal fees booked as A&O; appraisals on glass and stolen cars | Partly adopted | No appraisal on glass or unrecovered theft; outside appraisers stay A&O (see below) |
| 13 | Commutes and mileage unchanged by a move or a new driver; employment never changes | Mostly fixed | A move redraws commutes and mileage; a replacement car takes its new driver's; employment documented |
| 14 | Warm-up drops 2021 total-loss liability claims; validator's overall loss ratio counts 2021 claims | Second part fixed; first documented | The overall loss ratio counts accidents in the extract |
| 15 | New customers' extra claims ignore the daily calendar | Confirmed and fixed | They follow Chicago's daily crash pattern |
| 16 | Hypercars in the catalog; EV tagging | Partly adopted | Catalog weights corrected rather than a price cap (see below); electric models tagged `ev` |
| 17 | Vendor keys by type; yearly numbers starting in the thousands; daily index ends 2026-09-30; a cancelled bill with an unreversed draft | Fixed (one documented) | Vendor keys mixed; yearly numbers start near 1; cancelled bills net to zero; the index ending is documented |

**12. A&O or DCC.** Not adopted as proposed. Since Schedule P's 1998 split, adjusting and other expense
(A&O) includes adjusters' and appraisers' fees whether staff or independent, and defense and cost containment
(DCC) is defense, litigation and medical cost containment (NAIC SSAP No. 55). An outside appraiser's fee is
therefore A&O. What was wrong was where it was charged: glass claims and stolen cars never recovered, which no
appraiser inspects, now carry none.

**16. Expensive cars.** The owner decided against an eligibility cap on price: real books do insure the odd
exotic car, and a cap would make the catalog less realistic, not more. The problem was the catalog's weights:
models the Chicago crash data never names (early EV pilots, fuel-cell cars, a $450,000 Ford GT) carried
default sales priors far above their real sales. They now get small, price-damped priors (and fuel-cell and
pre-2011 electric cars a hundredth), so no car over $1 million is insured in the default run.

**11 (second part), 14 (first part), 17.3.** Documented in [limitations.md](limitations.md): quoting stops
with the policies the extract writes, so late December 2026 has fewer quotes; the warm-up keeps no accident on
a car written off before 2022; Chicago's daily index ends on 30 September 2026 and later days use the
average day-of-week pattern.

### Second audit

| # | Finding | Verdict | After |
|---|---|---|---|
| F1 | Driving records and SR-22s after the driver or policy had gone | Confirmed and fixed | Records and filings only while the driver is insured here |
| F2 | A deceased named insured left unmarked; several current named insureds | Confirmed and fixed | Marked deceased on the cancellation day; one current named insured per policy |
| F3 | = 1 | Fixed | |
| F4 | = 4 | Fixed | |
| F5 | = 5 | Fixed | |
| F6 | Reviews and open reserves after a final payment | Confirmed and fixed | A final payment settles the feature: no reserve or review after it until a reopening |
| F7 | Fraud referrals after closing, on routine glass claims, from outcomes | Confirmed and fixed | Referred while open; routine glass and catastrophe claims rarely; from what is known at report |
| F8 | Renewal offers for no car and $0 | Confirmed and fixed | A policy left with no car is not offered a renewal; every term has exposure rows |
| F9 | Lenders paid on retained salvage; a lessee paid on a leased total loss | Confirmed and fixed | Only a car owned outright can be kept as salvage; a leased car's fees and supplements go to the lessor |
| F10 | = 3 | Fixed | |
| F11 | = 10 | Fixed | |
| F12 | Young drivers discounted on comprehensive; credit tiers not monotone | Confirmed and fixed | Distortions only on the driver coverages; insurance-score relativities never rise with the score |
| F13 | Plug-in devices recording phone use; trips of zero with miles | Confirmed and fixed | Phone use blank for plug-in devices (the score reweights); any mileage takes a trip |
| F14 | Low opening case reserves; no year-end closing entries | Second part fixed; first agreed, documented | Each December 31 closes the income-statement accounts to surplus |
| F15 | December 2026 cliffs in renewals, bills and quotes | Agreed, documented | |
| F16 | Notices of cancellation after payment; paid-in-full notices; monthly refunds from one change; micro-bills | Confirmed and fixed | See below |
| F17 | Underwriting cancellations without 30 days' notice; deductibles on subrogation | First fixed; second partly | 30 days' notice in the first 60 days; rental and tow recovered with the collision |
| F18 | = 11; a spurious under-35 step in direct conversion | Confirmed and fixed | Lost quotes get the bound policies' channel mix by age |
| F19 | Good-student status at joining; producers who started after their policies; Preferred tier fixed | First two fixed; third documented | Good student as of the driver's last day insured; producers hired through 2026 and assigned only policies written after they started |
| F20 | Theft-wave Kias and Hyundais with immobilisers; equipment drawn at random; old leased replacements; new cars over MSRP; exotics | Fixed except the price cap | Equipment by make and model year; new leases on near-new cars; values that do not count new-car inflation twice |
| F21 | Spouses added at 16; parents under 18 at a birth; duplicate names; repeat claims within days | First three fixed; last documented | Adults join at 18; parents at least 18 at the birth; no duplicate full names in a household |
| F22 | No 2022 catastrophe; storm losses at any hour; no tows | Second and third fixed; first explained | Loss times in each storm's NOAA hours (`catastrophe.start_time`, `end_time`); tows on flood, fire and wind |
| F23 | Documentation wording | Confirmed and fixed | |

**F6.** A feature's "Final Payment" now ends its case reserve: reserve reviews stop the day before it, the
estimate before closing leaves out a later reopening's supplement, and on a day with both, the payment is
booked after the reviews.

**F12.** The planted class distortions (under-charging young drivers, over-charging the middle-aged) apply
only to the driver-rated coverages (bodily injury, property damage, uninsured motorist, medical payments,
collision); comprehensive, rental and towing keep their fitted relativities. The fitted insurance-score
relativities are made non-increasing in the score (pool-adjacent-violators, "No Hit" apart), as a filed tier
table would be.

**F14.** Opening case reserves stay as they are: the warm-up simulates only the opening terms' 2021 part, so
older injury claims are missing on 1 January 2022, as [limitations.md](limitations.md) already says. A full
run-off inventory would need several more simulated years.

**F16.** A notice of cancellation is dated on the business day it is mailed and sent only if the bill is still
unpaid that day. A paid-in-full household that pays a renewal late pays within the grace period, before a
notice would go. An endorsement re-spreads the balance still to bill evenly over the installments not yet
issued; a return larger than that balance is refunded at once in one payment, and a balance too small to split
(under $25 an installment) is billed on the next installment alone, so installment bills of a few cents all but
disappear (5 under $1 in the default run, where the whole balance left was under $1). An additional premium on a
paid-in-full policy is still billed whatever its size (291 under $1), as some insurers do; others waive amounts
that small.
`validate.py` checks that every billing notice of cancellation went while a bill was past due and unpaid.

**F17.** Illinois requires 30 days' notice for a cancellation other than for non-payment. An underwriting
cancellation now takes effect 36 to 60 days after inception, with its notice mailed at least 31 days before
(`config.UW_CANCEL_DAYS`, `UW_NOTICE_DAYS`); `validate.py` checks each. Subrogation: when the other driver's
insurer pays back the repair, it now pays back the rental and the tow in the same share. A recovery is recorded
as the company's own share; the insured's deductible recovered with it is passed on outside these tables, as
[limitations.md](limitations.md) notes.

**F19.** The tier (company) is set at inception and does not change; a real company would move some policies
at renewal. Documented.

**F20.** Equipment now follows the model year: automatic emergency braking from about 5% of 2014 models to
nearly all from 2023, immobilisers spreading through the 1990s to nearly all by 2015, two or three years
earlier for luxury cars and EVs, every Tesla from 2015; the theft-wave Kias and Hyundais have none. A
replacement taken on a new lease is at most a year old. Values: the used-car index now lifts a car's value only
by how far used prices ran ahead of the new-car prices its model year sold at, and only once it is a year old,
so a one-year-old car is worth about 87% of its base price in 2025 instead of the 115% cap. No price cap on
eligibility, as for item 16.

**F21.** Two claims on one car within days stay possible (a car can be hit while parked the week after a
crash); not changed.

**F22.** The 13 June 2022 storm brought 56 damaging-wind reports, 3 tornadoes and 1-inch hail to the seven
counties, with no property damage reported to NOAA there, below the catastrophe rule
(`scripts/build_catastrophe_events.py`), so 2022 has no catastrophe by the same rule that picks the others.
Each storm's hours are now taken from NOAA's report times; the script prints them.

### What changed in the data

Most of the changes move records rather than money, but four change amounts: injuries and medical payments now
happen more in severe crashes (with their expected cost held), rental and towing are recovered by subrogation
with the collision, vehicle values for cars under a few years old are lower (new-car price inflation no longer
counted twice), and towing pays on floods, fires and storms. The rating plan is refitted to the new experience.

On the default run: loss ratios by accident year 77.9%, 77.7%, 68.8%, 59.7% and 66.3% for 2022 to 2026 (were
82.2%, 77.3%, 66.3%, 67.3% and 66.1%), of which catastrophes 0.0%, 3.4%, 2.1%, 0.6% and 6.0%; overall 69.1% (was
72.1%); annualized retention 81.2% (was 81.6%); earned premium $212.0 million (was $214.3 million). 195,367
policy terms (was 197,003), 438,440 exposure rows (was 440,655), 22,845 claims (was 23,135), 40,062 features
(was 40,414), 61,032 claim payments (was 62,875), 104,316 reserve transactions (was 129,559: no reviews after a
final payment), 879,886 bills and 891,769 receipts (were 879,257 and 890,607), 118,642 quotes (was 119,541) and
168,899 renewal offers (was 170,522). Every record-level finding of both audits is at zero, and `validate.py`
checks each: 168 checks pass on the default run (was 145) and on seeds 7, 11, 23 and 42 (content hashes `bb25cdc450625b55`, `f4c04822589267d0`, `5f1eb50ea0399d2c`, `7c5f8b927c449729`). The test suite has 74 tests
(73 pass, and one needs `pyarrow`).

Three more defects turned up while checking the five seeds and were fixed: two cars 30 model years apart could
share a VIN (position 7 now tells the year code's cycles apart, as real VINs do); a fraud referral could fall
while a claim was closed, before a late feature reopened it (referrals now come before the claim first closes);
and a new spouse could share the named insured's first name, or a teen an older sibling's who had moved out
(a newcomer's name now differs from everyone's who has been on the policy, and a spouse's first name from the
named insured's).

## Dataset realism audit (20 November 2026)

The audit regenerated the default run at `03c2634` (content hash `7b4b15d1dcb53b95`) and a second full-size
seed (7), found the economics, coverage mix, risk relationships and keys credible, and listed records that
contradict their own business context although every check passed. All five record-level findings and the
validator defect reproduce exactly and are **confirmed and fixed**. "Before" figures are from the audited
commit and "after" from this change, on the default run (content hash `06932bb41e745579`) and seed 7
(`1addd020a2ad50c6`).

| # | Finding | Verdict | Before (default; seed 7) | After |
|---|---|---|---|---|
| A1 | Lienholders paid on total losses of cars owned outright | Confirmed and fixed | 1,176 of 1,547 lienholder payments ($6,603,284.68); 1,240 | 0; a lender is paid on every paid total loss of a financed or leased car and on no other (578 payments) |
| A2 | Non-payment cancellations with no unpaid installment behind them | Confirmed and fixed | 17 of 5,267; 15 of 5,395 | 0 of 5,250; 0 of 5,380 |
| A3 | Joint claimant-and-attorney payments before the attorney was retained | Confirmed and fixed | 20 payments ($251,604.23); 23 | 0; 0 |
| A4 | Claims and payments naming a named insured who joined the policy later | Confirmed and fixed | 2 claims and 1 payment; 1 claim | 0; 0 (and 95 more claims named a later named insured who was already a driver) |
| A5 | Final-balance checks received at weekends | Confirmed and fixed | 83; 80 | 0; 0 |
| A6 | A validator check compared a column with itself | Confirmed and fixed | Could not fail | Fails on a claim moved to another policy (unit test) |
| - | Effective-dated histories stored the caller's array, not a copy | Found while fixing A4; fixed | The opening named insured read as the final one | Each history keeps what was recorded |
| A7 | Case-reserve allocation and the rating plan know eventual outcomes | Agreed and changed | Reserve shares from eventual payments; plan fitted to the true costs | Shares from what is known each day; plan fitted to simulated experience with credibility |
| A8 | Tails and joint relationships need independent calibration | Agreed and changed | No benchmark sheet or seed spread | [benchmarks.md](benchmarks.md): sources and use of every benchmark, spread across five seeds, tail and reserve diagnostics |
| A9 | A separately labeled messy extract | Not adopted | | The clean baseline stays the only edition |
| A10 | `run_summary.json` lacks the source revision, versions and content hash | Confirmed and fixed | Seed, size, dates and counts only | Hashes, source revision, library versions and fingerprints; `validate.py` checks the hashes |

### A1. Lienholder payments ignored whether a loan existed

**What we found.** Confirmed: a total loss was split between a lienholder and the owner at random (45% of
settlements of $200 or more), whatever the car's ownership, and the lienholder was picked per payment.

**Fix.** The car's ownership at the loss (owned, financed or leased) now travels with the claim
(`simulate._simulate_rows` to `claims.Development`). A total loss on a financed car pays off the loan first:
the balance is an assumed share of the settlement, from 35% to 120% (`claims.LOAN_PAYOFF_SHARE`); above
100% the loan is worth more than the car, the lender takes the whole settlement and gap cover, not this
policy, pays the rest (20% of the default run's financed payoffs). A leased car's settlement all goes to the
leasing company, which owns it. The owner gets the balance; a car owned outright is paid to its owner only.
When the lender takes the whole settlement its payment is the final one. Each car has one lender or lessor
(`payments.details`). A car whose owner keeps the wreck after a total loss has had its loan or lease paid off
by the settlement, and is shown as owned from then on.

**Checks.** `validate.py`: "a lienholder or lessor is paid only on a total loss of a financed or leased car,
never more than the settlement and one lender per car; every closed, paid total loss of a financed or leased
car pays one". Seed 7 turned up a financed car whose settlement was $72.25, which the old $200 threshold
had paid to the owner alone; the lender is now paid first whatever the amount.

### A2. Non-payment cancellation without an unpaid bill

**What we found.** Confirmed, and the cause is as the audit describes: the simulation chooses the
installment a leaving household will not pay when the term begins, before the term's changes are known. In
15 of the 17 terms a car left the policy before that installment was issued (in 13 it was written off,
destroyed or stolen) and the return premium left nothing on it; the other 2 began with no car while a
replacement was awaited, and the installment was issued before the replacement's premium was added. Either
way no bill was sent.

**Fix.** Moving a cancellation later would mean simulating cover, claims and changes the term never had, so
the rule is applied where the bills are known (`billing.without_a_bill_to_miss`, called by `tables.build`):
a household that leaves when it has no bill to miss is recorded as canceling at its own request on the same
day. Its cancellation is then keyed by staff, its unpaid bills are canceled and its balance settled like any
other request. In the default run these are the same 17 terms; the remaining 5,250 non-payment
cancellations each follow a billed, unpaid installment by 21 to 28 days.

**Checks.** The validator's 98% tolerance is replaced by a record-level rule: "every cancellation for
non-payment follows an unpaid installment, billed and due three to four weeks before it".

### A3. Attorney payees before the attorney was retained

**Fix.** The payee of an injury payment is decided on its own date (`payments.details`): before the attorney
is retained it is the claimant alone, from that day jointly with the attorney, the same law firm every time.
A void is made out like the check it cancels; its reissue goes to whoever is paid on the reissue date. In
the default run 20 advances now go to the claimant alone; 853 joint payments remain.

**Checks.** "a claimant is paid jointly with an attorney only on or after the day the attorney was retained,
and always after it".

### A4. Current insured identity rewrote historical records

**What we found.** Confirmed, and the cause was deeper than the extraction step. `tables.build` used the
policy's final named insured for a loss with no driver and for payments to the insured. Switching to the
simulation's effective-dated history of named insureds did not fix it at first: `History.add` stored the
array it was given rather than a copy, and the opening record had been given the policies' live
named-insured array, which the simulation later changes when a named insured dies and the spouse takes
over. So "the named insured before any change" always read as the final one. The same history is read when
a renewal offer decides whether to offer telematics to a young named insured, so a change after the offer
date could in principle have leaked into it; in the default run no offer or enrollment changed (the
`renewal_offer`, `telematics_enrollment` and `exposure` files are byte-identical before and after).

**Fix.** `History.add` copies what it is given. A loss with no driver is recorded against the named insured
on the loss date, and a payment to the insured is made out to the named insured on the payment date.
`involved_driver_id` changed on 97 claims: the 2 the audit found, and 95 that named a later named insured
who was already a driver on the policy at the loss (so no check could see it).

**Checks.** "each claim's driver was on the policy on the loss date, and each payment to the insured names
someone on the policy on the payment date" (every claim, not only at-fault ones). A unit test changes the
caller's array after recording it.

### A5. Final-balance check receipts at weekends

**Fix.** A check paying a final balance is banked on a business day, like every other check
(`billing.build`). **Checks.** "check and bank-draft receipts, returned drafts and refunds are dated on
business days"; card, online and agency payments can be made any day.

### A6. A validator check compared a column with itself

**Fix.** The key checks are now one function, `validate.integrity_links`, and test agreement as well as
existence: a claim's policy, term, vehicle and model year against its exposure row; each exposure row's
policy against its term's and its vehicle's; each payment's and reserve change's claim against its
feature's. **Negative controls.** A new test (`test_checks_catch_a_corrupted_record`) makes one record wrong
for each new or repaired check (a claim moved to another policy, a payment filed under another claim, a
lender paid on a car owned outright or left unpaid on a financed one, a joint payment a day before the
attorney, a claim driver or insured payee who joined later, a non-payment cancellation without its unpaid
bill, a check banked on a Saturday) and asserts that the check fails (for most, that it is the only one).

### A7. Information in reserves and pricing

**Agreed and changed.** Both points were documented limitations; on review they were worth fixing.

*Case reserves.* `truth.reserve_caps` gave each injury claimant a static share of the accident's per-accident
limit computed from their eventual payments and true damages. It is gone. A feature now carries its contractual
per-person (or per-claim) limit, which stays exact, and the accident's per-accident room. The reserve history
(`claims._share_accident_limit`) applies the shared limit from what is known on each day: a reserve set during
the day (a new claimant's formula reserve, say) takes no more than the room left by the accident's payments to
date and the other claimants' reserves; at the end of each business day with news the adjuster rebalances, so
if paid to date plus the reserves wanted would exceed the room, the room left after payments is shared in
proportion to the current estimates, and when a settlement frees room the others get their full estimates back.
A change made to another claimant's reserve this way is a "Reserve Review" on that day. A new validator check
holds every accident, on every day with a payment or reserve change, to its per-accident limit; unit tests
cover a claimant arriving, a settlement freeing room, a weekend report, and random estimates.

The audit's acceptance test (reserve error by coverage and age, revision rates, runoff, spread across seeds)
is `scripts/reserve_diagnostics.py`; its results are in [benchmarks.md](benchmarks.md), section 4. It found
one real fault, now fixed: property formula reserves were well below the average claim, so collision,
comprehensive and property damage claims still on their opening reserve at a year-end went on to pay 1.5 to 2.2
times that reserve. Formula reserves for property coverages are now set near the average paid per claim opened
(glass separately), as carriers set average reserves; injury reserves still start low, by design.

*Rating plan.* The relativities were fitted directly to the true expected loss cost. They are now fitted to
the company's claims experience (`rating.experience`): three years of claims on the book as first written,
drawn as a compound Poisson-gamma sum around the true expected costs. Each level is credibility-weighted
(limited fluctuation: full credibility at 1,082 claims times one plus the squared coefficient of variation of
claim size) with a bureau complement, which is the relativity the true costs indicate off by a random 5%; the
base rates come from the whole book's experience. Sparse levels now lean on the bureau and well-populated ones
carry the company's own luck: for example the cheapest bodily injury territory is priced at 0.69 where 0.77 is
indicated, and a collision territory at 1.03 against 1.17. `relativities_indicated` in the answer key still says
what each level is worth. Filing lags are already in the data as the rate-change history and the market cycle
(the book starts under-priced and catches up), so they were not added again.

### A8. Tails and joint relationships

**Agreed and changed.** [benchmarks.md](benchmarks.md) is the benchmark sheet the audit asked for: every
figure the validator holds the data to, with source, year, geography, units and inclusion rules, band, and
whether it was used for tuning, checked, assumed or held out. `validate.py --json` writes every band's figure, and
`scripts/seed_spread.py` builds several seeds and reports each figure's mean and range and how many seeds land
inside its band (section 2), with tail and joint diagnostics computed from the tables (section 3). New sourced
comparisons, held out from tuning: CCC's total-loss share of appraisals and the age of total losses, and S&P
Global Mobility's average vehicle age. They show departures that are reported rather than tuned away: total
losses are more frequent here than CCC's 22% (about 27% of paid collision and comprehensive claims, glass apart,
on a narrower definition) and fall on older, cheaper cars; the average written-off car is worth about $10,500
against CCC's $13,400 to $13,700. Severity percentiles, the share of injury claimants paid the full limit and
the concentration of cost in the costliest risks have no US figure on matching terms and are reported without a
target. Policy-grouped and time-based holdouts are left to case studies.

### A9. A messy extract

**Not adopted.** The tables are clean by design and stay the only edition; the owner does not want
deliberately degraded data. [limitations.md](limitations.md) (section 6) suggests pairing the data with the
real portfolio in `real_data/` for cleaning exercises.

### A10. Provenance inside each generated dataset

**Fix.** `pipeline.generate` writes `run_summary.json` after the CSVs, with `content_hash` (every CSV, as
the generator prints it), `tables_hash` (the data tables) and `answer_key_hash`, `hash_method`, and under
`build` the source revision and whether the generator's files had uncommitted changes, the Python, NumPy and
pandas versions, a fingerprint of every table's columns and of each reference file. Nothing in it depends
on when or where the run happened. `validate.py` recomputes the hashes ("the CSV files are the ones the
generator wrote"), checking the answer key only when it is present, so a student's copy can be checked too.

### What changed in the data

Only who is paid, how a few records are labeled and a few dates. Every loss and premium amount, every
exposure row, claim feature, renewal offer and telematics record is as before; the loss ratio (67.4%),
frequencies, severities, premiums and retention are unchanged. Claim payments 61,678 → 60,542 and reserve
transactions 125,378 → 124,306 (fewer split settlements); bills 887,710 → 887,706 and receipts 896,571 →
896,585 (the 17 relabeled cancellations); 97 claims' `involved_driver_id`; payees of 1,547 lienholder,
20 attorney and some insured payments. `validate.py` runs 147 checks (was 140), all passing on both seeds;
the test suite has 67 tests (was 64).

### Follow-up changes asked for by the owner

After the fixes above, the owner asked for further realism changes, made in the same pull request:

- **Notices of cancellation.** Every non-payment cancellation now has a notice of cancellation mailed at least
  ten days before it (215 ILCS 5/143.15), including a missed bank draft, which is attempted and returned first.
  `validate.py` checks every one (5,009 in the default run, none without).
- **Vehicles back to 1981.** The catalog reaches model year 1981 (EPA data starts in 1984; earlier years carry
  1984's specifications back), and old cars thin out with a scrappage taper, so model year 1997 no longer piles
  up the cars that would be older.
- **Surnames.** Whether a wife keeps her surname depends on the household's group (Pew Research Center, 2023);
  children take their father's surname.
- **Identifiers.** Integer keys are the company's system counters (founded 2000; billing 2008, claims 2012,
  quoting 2014, correspondence 2016, telematics 2018), so they start far above 1 and have gaps.
- **Real catastrophes.** Ten storms from NOAA's Storm Events Database for the seven counties (2023 to 2026)
  replace the fictional events; their losses are simulated.
- **Claims open at the start.** A warm-up year (2021) is simulated, so the extract opens with claims, reserves
  and payments on earlier accidents, and the ledger's opening entry carries their reserves.
- **Records, not totals.** Derived and aggregated columns were removed; [schema_changes.md](schema_changes.md)
  lists them and how to rebuild each.
- **A7 and A8**, above.

The default run is now content hash `963889a73f229de8` (seed 7: `6718177c0b52ab2e`); 145 checks pass on both,
and on seeds 11, 23 and 42, with every calibration figure inside its band on all five. Every record-level
finding A1 to A5 stays at zero (the validator checks each). The test suite has 74 tests.

## Third review (18 November 2026)

The reviewer regenerated the default run at `9fe6062` (content hash `bfb1ac64b90c932b`), confirmed the four
fixes of the second review (renewal rating dates, conviction dates, reserves within limits, underinsured
motorist), and found two remaining problems of the same kind: decisions dated in the past that used
information from later. Both are confirmed and fixed. "Before" figures are from the reviewed commit and
"after" from this change, on the default run (seed 20250101, 43,368 policies, 1 January 2022 to 31
December 2026; content hash `4b5bca69599df49e`).

| # | Finding | Verdict | Before | After |
|---|---|---|---|---|
| F1 | Telematics scores attributed to a driver assigned to the car after the driving | Confirmed and fixed | 211 scores overlap another driver's exposure; 48 name a driver first assigned after the window | 0 and 0; 165 scoring periods split where the car's driver changed |
| F2 | Renewal decisions use the household, claims and premium as they stood after the offer date | Confirmed and fixed | Offer-date and inception-date inputs mixed; declined renewals left no record of their offer | Every input as at the offer date; 179,620 offers kept, declined ones included, in the new `renewal_offer` table |
| - | A score of a customer who left the program linked to a term that began before it | Found while checking F1; fixed | 4 scores | 0 |
| - | Opt-ins at a renewal that was not taken recorded as enrollments that ended the day they began | Found while fixing F2; fixed | 257 enrollments | 0 (the opt-in is on the renewal offer instead) |

### F1. Telematics uses a driver assigned after the driving occurred

**Finding.** A car's score was generated from, and published against, the car's primary driver as it stood
when the score was calculated, after the whole expiring term had been simulated. A car taken over by
another household driver after (or during) the scoring window was scored as the new driver's driving.

**What we found.** Confirmed: 211 of 56,491 scores overlap an exposure row of the same car rated to a
different driver, and 48 scores with windows starting in 2022 or later name a driver whose first exposure
on that car begins after the window ends (the reviewer's example, score 6564, was such a takeover). Two
smaller leaks of the same kind: the take-up of the program used the drivers on the policy at the renewal
date rather than on the offer date, and a driver's propensity used their current marital status. Cars sold
or written off between the scoring date and the renewal were not scored at all, although they were on the
policy that day.

**Fix.** The simulator now keeps effective-dated histories: each car's rated driver and garaging ZIP (from
the exposure rows, plus an explicit opening assignment for the days before the first simulated period),
each driver's marital status, each policy's named insured and homeowner status. Scoring reads them, not the
current state:

- **One score, one driver.** A scoring window in which the car's assigned driver changed is split at the
  change, and each part is scored as that driver's driving (their propensity and age at the time, the ZIP
  the car was kept in). A part shorter than the 45-day minimum earns no score. A window before the car's
  first exposure row uses the opening assignment.
- **The car's discount** for the next term is the average of the discounts its scored parts earned,
  weighted by the days each was monitored and rounded half up to a whole percent, or the 5% participation
  discount if no part was monitored long enough. Nearly all windows have one part, so for them nothing
  changes.
- **Who is scored.** Every monitored car on the policy on the scoring date, including one that leaves
  before the renewal (its score applies to no term).
- **Take-up** of the program uses the household on the offer date (as quoted, for new business).

**Checks.** `validate.py`: "each score is the driving of the driver assigned to the car on the days scored"
(against the exposure rows' rated driver, the reviewer's interval check, plus the opening assignment for
periods before a car's first row); "each enrolled car starts a term on the days-weighted discount its
scores for that term earned"; "a score's discount applies to a later term of the same policy". Tests in
`TelematicsAssignmentTest`: a spouse taking the car over after the window leaves the earlier score and its
driver unchanged; moving that takeover to any later date changes nothing, metrics included, with the same
draws; a change inside the window splits it, and a move alone (same driver) does not. The existing
membership checks still pass.

**Found along the way.** A customer who left the program earned no discount, and their last score was
marked with day `-1` for "applies to no term". Day `-1` is a real day, 31 December 2021, the start of some
opening terms, so 4 such scores were linked to that term. A sentinel that cannot be a day replaces it.

### F2. Renewal decisions use information from after the offer date

**Finding.** The renewal was described as decided with the offer in hand, but its premium, household and
"still has a car" test came from the policy as it stood at the end of the expiring term; claims counted if
reported before the effective date; only driving records were taken as at the offer date. The published
rating date was corrected for re-rated renewals, but the decision itself was not. Declined renewals left no
record of the offer.

**What we found.** Confirmed by source. The reviewer did not quantify it; a controlled counterfactual now
does. Holding every random draw fixed, evaluating each of the 174,487 renewals decided in the new default
run with the old information (the policy at the end of the expiring term, claims up to the effective
date) instead of the offer-date snapshot gives a different premium for 12,013, a different set of cars for
4,223 and a different claim count for 3,223, and changes 315 renew-or-leave decisions (263 that renew on
the offer-date information would have been lost, 52 the other way) and 16 company non-renewals. Few
decisions change because most late changes move the premium modestly, but the inputs a retention model
would be given were not those the decision used.

**Fix.** An explicit timeline. On the offer date, 30 to 45 days before the renewal:

1. **Underwriting review.** Drivers on the policy that day, with incidents known by then, dated in the
   three years before the renewal. A flagged policy may be non-renewed by the company (a notice, not an
   offer).
2. **Telematics.** Enrolled cars are scored (F1), and the program is offered to non-members.
3. **The offer.** The renewal premium is evaluated from the expiring term's exposure rows in force on the
   offer date (cars, rated drivers, address, homeowner status, limits and deductibles), rated for the new
   term at its rates, with the records known that day and the telematics discounts just earned. It is
   compared with what the same cars cost on the expiring term (like for like).
4. **The customer's decision**, on that offer: its premium change, tenure, the claims the customer
   reported since the previous offer and by this one, and the other renewal-model terms.

Nothing after the offer date changes these. Later events remain later events: a household change before
the effective date re-rates the pending renewal (a revised offer, as before), a cancellation before the
effective date ends the policy ("Canceled Before Renewal"), and a household with no car left has nothing to
renew. Decisions draw from a dedicated random stream, one pair of draws per policy per term, so a policy's
decision depends only on its own history up to the offer. Customers do not re-decide on a revised offer;
that is a stated simplification ([limitations.md](limitations.md)).

**New table `renewal_offer`**: one row per renewal evaluated, 179,620 in the default run: 162,374
renewed, 11,979 not renewed by the insured, 134 company non-renewals, 1,146 canceled before the renewal
date and 3,987 pending (taking effect after the valuation date). Each row has the offer date (the decision
date and snapshot date), the vehicles offered, the expiring and renewal premium for a full term, the
premium change, the telematics opt-in, the underwriting decision, the revised offer date (10,393 offers,
881 of them not renewed), the outcome and the renewal term. The snapshot is the expiring term's exposure
rows in force on the offer date, which `validate.py` checks row by row. The answer key's
`renewal_offer_truth` gives each offer's true acceptance probability. `customer_contact` now has a renewal
offer for every offer sent (not only those taken up), a "Notice of Non-Renewal" for company non-renewals,
and a revised offer for every revision.

**Final-rating corrections versus the decision timeline.** The second review's finding 1 corrected the
*final rating* of a renewal changed after its offer (its premium and `rating_date`), and that correction
stands: 9,512 renewal terms in the new run are re-rated after a household change. It did not touch *when
the renewal was decided*, which is what F2 fixes: the original offer and the decision on it now use only
what was known on the offer date, whatever the revision brings later.

**Checks.** `validate.py`: each offer is made during its expiring term and by the valuation date; each
covers the vehicles in force on its offer date at the premium they were then insured for; every renewal
term after a policy's first in the data is a renewed offer with the term's offer date and revised offer
date; every non-renewed term has one offer whose outcome is its non-renewal reason; "Canceled Before
Renewal" exactly when the expiring term was canceled after the offer; pending only after the valuation
date; no telematics offer or revision for a company non-renewal. Tests in `RenewalTimelineTest`: every
offer of a run, evaluated again at the end of the run with the whole later history present (later claims,
moves, cars, drivers and records, and the scrambled current state of the policy), gives the same premium,
probability and decision with the same draws; adding a claim reported the day after the offer, or records
known the day after, or later exposure rows changes nothing, while a claim reported on the offer date
itself counts; three at-fault accidents known on the offer date trigger the underwriting review, the same
known a day later do not. The existing rating-date checks and the revised-offer contacts are kept.

### What changed in the data

The order of random draws changed, so every table differs by sampling noise; every calibration band still
holds. Policy terms 205,616 → 205,742; exposure rows 460,536 → 460,831; claims 20,381 → 20,343; telematics
scores 56,491 → 59,553 (split windows and cars scored on their last scoring date) and enrollments 12,607 →
12,298 (no enrollment for an opt-in whose renewal was not taken); customer contacts 329,368 → 347,405
(renewal offers that were declined). Retention is unchanged in substance: annualized policy retention 83.3%
→ 83.4%, insured non-renewals 12,109 → 11,979, company non-renewals 121 → 134. The renewal rate falls with the
offered change, from about 95% for changes of 5% or less to 87.5% for 10% to 20% and 75% above 20%. The
overall loss ratio is 66.9% (was 68.3%), and the expected loss ratios plus catastrophes for 2022 to 2025
are 79.3%, 77.6%, 67.9% and 64.7% (were 79.1%, 77.1%, 67.9%, 64.8%).

### Tables, realism and follow-up work

The reviewer's assessment of the table structure and statistical realism (a credible teaching extract, not
an operational database; effective-dated exposure; a recognizable claims structure; missing billing, party
and status histories; national calibration that does not validate Chicago subgroups; immature 2026
losses) is **agreed**; the limits are in [limitations.md](limitations.md). Of the recommended follow-up
work, the offer and decision history is done (`renewal_offer`). Not done in this change, and listed as next
steps: a fixed matrix of seeds and sizes separating accounting invariants from stochastic tolerances;
rebuilding paid-plus-outstanding against limits at every historical transaction date (validated now at the
valuation date); further cross-table ownership checks; and subgroup frequency, severity and development
with uncertainty intervals. The reserve caps' use of eventual paid amounts and latent damages
(`autoins/truth.py`, `reserve_caps`) is a simplifying assumption, now stated in the limitations.

## First and second reviews (at `5232739` and `ccd1d9d`)

The first review was at commit `5232739` (30,000 policies, the old table names), the second at commit
`ccd1d9d` on `main` (51,391 policies). The second review's written report was never delivered, because its
session ended first, so its findings are reconstructed here from the checks it ran.

"Before" and "after" figures in this section are measured on the default run at the time (seed 20250101,
43,368 policies, 1 January 2022 to 31 December 2026), generated with the code before and after the fixes.
Each fix has a check of its own in `validate.py` or a test in `tests/`, so the problem cannot come back
unnoticed.

### Summary

| # | Finding | Verdict | Before | After |
|---|---|---|---|---|
| 1 | Renewals rated with changes made after their rating date | Confirmed and fixed (partly a dating artifact) | 1,738 rows at an address not yet in force; 34,493 rows whose car joined after the rating date | 0 and 0 |
| 2 | Conviction dates before 2022 moved to 1 January 2022 | Confirmed and fixed | 7,982 convictions dated after the day they became known; 210 SR-22 filings moved too | 0 |
| 3 | Case reserves above the coverage limit | Confirmed and fixed | 61 features and 9 accidents above a limit | 0 |
| 4 | Underinsured motorist ignores the at-fault insurer's per-accident limit | Confirmed and fixed | $45,000 paid instead of $70,000 in the reviewer's example | Correct, in claims and expected losses |
| 5 | Telematics scores before the driver joined the policy | Confirmed and fixed (mostly the same dating artifact as 1) | 6,741 score windows | 0 |
| 6 | Bound quotes carry the telematics discount, lost quotes never can | Confirmed and fixed | 6,233 of 23,315 bound quotes discounted, no lost quote | Both offered alike; new `quote.telematics_opt_in` |
| 7 | Real-data comparison scales expected losses down twice | Confirmed and fixed | Gini 0.247, top/bottom decile 5.22 | 0.251 and 5.97 |
| 8 | Release files leave out the documents the README links to | Confirmed and fixed | `README.md` only | `README.md`, `CHANGELOG.md` and `docs/` in every zip |
| 9 | Documentation claims more than the checks prove | Confirmed and fixed | Four statements | Reworded |
| 10 | Loss-ratio checks mix catastrophe and non-catastrophe losses | Found while checking finding 9; fixed | Actual (with catastrophes) against expected (without) | Like for like |
| - | `claim_expense_dimension` is not a real dimension | Already addressed | The table was removed when the schema was restructured | - |
| - | Party records, billing, quote versions, claim status history, payees | Not adopted; listed in limitations | - | - |
| - | Effective-dated driver and vehicle relationships; coverage records | Already present in another form | - | - |
| - | Circular calibration, quotes built around the bound book, no opening claim inventory, national benchmarks, Illinois scope | Agreed, already documented | - | - |

### Defects

#### 1. Renewals rated with changes made after their rating date

**Finding.** A renewal is rated 30 to 45 days before it takes effect, but the simulator applied the
household as it stood on the effective date. The reviewer found renewal rows rated at an address the
household moved to after the rating date, and cars added after it.

**What we found.** Two causes, one real and one a dating artifact:

- *Real:* a move, a car bought or sold, or a driver joining or leaving in the last weeks of a term
  reached the renewal without changing its rating date. Real policy systems re-rate the pending
  renewal when such a change is processed, and send a revised offer.
- *Artifact:* drivers and cars on policies already renewing on 1 January 2022 were all dated as added
  on the start of their first term in the data, after that term's rating date, although they had been on
  the policy for years. That accounted for 28,440 of the 34,493 flagged car rows and most of the 28,503
  flagged driver rows.

**Fix.**

- A renewal changed between its offer and its effective date is re-rated on the day of the change: its
  rating date moves to that day and a "Revised Renewal Offer" contact is sent: 9,727 of 179,382
  renewals (5.4%) are re-rated. `policy_term` gains `offer_date` (when the term was quoted) beside `rating_date` (when it
  was last rated), separating the original offer from the re-rating, as the reviewer suggested.
- Drivers and cars on policies renewing on the start date now join at the policy's inception, on being
  licensed, or when the car was bought (after its model year went on sale), whichever is later, and
  always before the first rating in the data. A rare one that joined later re-rates that renewal too.

**Check.** `validate.py`: "renewals and changes are rated with the car, driver and address on the
policy on the rating date" and "every term is offered, then rated, before it takes effect".

#### 2. Conviction dates before 2022 moved to 1 January 2022

**Finding.** `tables.py` clipped negative day numbers (dates before the start) to zero before writing
conviction dates, so convictions from before 2022 became 1 January 2022, after the day the
violation reached the driving record.

**What we found.** Confirmed: 7,982 convictions fell after their known date and 8,043 were dated 1
January 2022. The same clipping moved 210 SR-22 filing dates. (After the fix, 13 convictions fall on 1
January 2022 by chance.)

**Fix.** Dates before the start are written as they are. A conviction now always falls after the
violation and on or before the day it reaches the driving record.

**Check.** `validate.py`: "a conviction falls after the violation and on or before it reaches the
driving record"; "an SR-22 is filed before it ends, and only after the driver joined the policy". Test:
`test_conviction_and_sr22_dates_before_the_start_are_kept`.

#### 3. Case reserves above the coverage limit

**Finding.** Reserve estimates (and the $250 minimum reserve) had no limit cap, so paid plus case
reserve could exceed a per-person limit, a per-accident limit or a $100 towing limit.

**What we found.** Confirmed on the valuation date: 36 bodily injury, 4 medical payments, 3 rental,
17 towing and 1 underinsured motorist features, and 9 accidents above their per-accident limit.

**Fix.** Every claim feature now carries the most it could pay: its per-person or per-claim limit, the
car's value less the deductible for physical damage, and for injury coverages a share of the
per-accident limit that is never less than what that claimant is eventually paid (so claimants' caps
add up to no more than the per-accident limit). Reserve estimates, the minimum reserve and reopening
reserves are held within it. Expense reserves stay separate. Excess-of-limits exposure is not
modeled.

**Check.** `validate.py`: "paid loss plus case reserve stays within every per-person, per-accident and
per-claim limit". Test: `test_reserve_caps_stay_within_the_limits`.

#### 4. Underinsured motorist ignores the at-fault insurer's per-accident limit

**Finding.** When an underinsured at-fault driver injured several people, the simulator assumed their
insurer paid each up to its per-person limit, ignoring its per-accident limit. With three $40,000
injuries and an at-fault policy of 25/50, it assumed that insurer paid $75,000 although it can pay only
$50,000, so our underinsured motorist cover paid $25,000 too little.

**What we found.** Confirmed. The reviewer found no case in the default output; it needs several
injured occupants and an at-fault policy whose per-accident limit binds, which is rare.

**Fix.** The at-fault insurer's payments are shared under its per-accident limit before our benefit is
worked out, in the simulated claims and in the answer key's expected losses (the accident-level
adjustment for underinsured motorist now rises up to 1.035 where several claimants leave more to pay).
The reviewer's example now gives $70,000.

**Check.** Test: `test_underinsured_allows_for_the_other_insurers_per_accident_limit`.

#### 5. Telematics scores before the driver joined the policy

**Finding.** Some score windows started before the scored car's primary driver was on the policy.

**What we found.** Confirmed: 6,741 windows, all but two before 2022, mostly caused by the dating
artifact in finding 1. Two related problems: a policy already in the program on the start date could have
joined it before the policy was written, and a car's window could start before the car was added.

**Fix.** A window starts no earlier than the day the car and its primary driver were both on the policy,
and an enrollment from before the extract starts no earlier than the policy's inception.

**Check.** `validate.py`: "a policy joins the program after it was written, and a car is scored only
while it and its driver are on the policy".

#### 6. Bound quotes carry the telematics discount, lost quotes never can

**Finding.** A bound quote shows the premium the policy was written with, including the 5%
participation discount when the customer joined the program. Quotes that did not bind were priced
without the program, so a discounted quote was always a bound one.

**What we found.** Confirmed: 6,233 of 23,315 bound quotes were discounted and no lost quote was.

**Fix.** Every quote now offers the program. Prospects who did not bind opt in at the rate the
program's take-up model gives new business, and are quoted with the participation discount. A new
column, `quote.telematics_opt_in`, shows who said yes: 26.7% of bound quotes and 28.7% of the others
(62% of lost quotes come through the direct channel, where take-up is highest; within each channel the two
rates agree to within half a point).

**Check.** Test: `test_renewals_changed_after_the_offer_are_re_rated` (which also checks the quote
column).

#### 7. Real-data comparison scales expected losses down twice

**Finding.** `scripts/compare_real_data.py` divided each row's answer-key expected loss by the row's
full cover period and multiplied by its earned exposure.

**What we found.** Confirmed. The answer key's expected loss already covers only the earned part of
each row (inside the extract, up to any cancellation), so rows that started before 2022 were scaled
down a second time. Only the comparison's "true expected loss" line was affected: on the same data its
Gini on claim counts moves from 0.247 to 0.251, on cost from 0.362 to 0.366, and the top-to-bottom
decile frequency ratio from 5.22 to 5.97. `validate.py` was not affected (it already works on the earned
window).

**Fix.** The expected loss is summed as it is. `docs/real_data_comparison.md` is regenerated.

#### 8. Release files leave out the documents the README links to

**Finding.** The reviewer listed the release zip's contents and found `docs/limitations.md`,
`docs/schema_changes.md`, `docs/real_data_comparison.md` and `CHANGELOG.md` missing.

**What we found.** Confirmed: the zips carried `README.md`, whose links to those files were broken for
anyone with only the release.

**Fix.** Every release zip (data and answer key, CSV and SQLite) now carries `README.md`,
`CHANGELOG.md` and `docs/` at the paths the README links to, and the release notes point readers to
`docs/limitations.md`.

#### 9. Documentation claims more than the checks prove

**Finding.** The reviewer searched the limitations page for overstated claims.

**What we found and fixed.**

- "Income, insurance score, limits, payment plan and multi-policy status stay fixed for a policy's
  life" was wrong: liability limits can change at renewal. Corrected in the README and the limitations
  page.
- "The synthetic tables have none [of the errors of a real extract]: `validate.py` checks every record
  reconciles" overstated what passing the checks proves, as findings 1 to 5 showed. Reworded: the
  checks show their rules hold, not that no other inconsistency exists.
- "Internally consistent" became "checked for internal consistency".
- Frequency and severity are compared with the national table "approximately, on its published
  definitions", not "on its own definitions": the source does not publish how it counts claims with
  several payments.

#### 10. Loss-ratio checks mix catastrophe and non-catastrophe losses

This came up while checking finding 9, and may or may not be one of the second review's findings. The
answer key's expected losses leave out catastrophes (fictional, dated hail, wind and flood events),
but `validate.py` compared them with each year's actual losses including catastrophes, and with
industry loss ratios that include them. Both comparisons are now like for like: actual losses
excluding catastrophes against expected, and expected plus the year's catastrophe losses against
industry.

### Suggestions about the table structure

| Suggestion | Response |
|---|---|
| `claim_expense_dimension` is a compatibility summary, not a dimension | **Already addressed.** It was removed when the tables were restructured; expenses are on `claim_feature` and `claim_payment`. |
| Effective-dated policy-driver and driver-vehicle relationships | **Already present in another form.** `driver.added_date` and `removed_date` date each driver's time on the policy, and each `exposure` row names the rated driver of one car for one period. A person never appears on two policies here: drivers who leave a policy leave the company, so there is no cross-policy identity to keep. |
| Coverage records with identifiers | **Already present in another form.** Each `exposure` row is the coverage record for one car and period (every limit, deductible and option, with its premium), and a claim feature points to it through `claim.exposure_id` and `claim_feature.coverage_code`. A separate coverage table would hold the same facts in a longer layout. |
| Party records and roles (claimants, passengers, attorneys, repairers, payees) | **Not adopted.** A sizeable addition; listed in [limitations.md](limitations.md) (claimants are numbered within their claim only). |
| Billing accounts, invoices, installments and receipts | **Not adopted.** Listed in limitations; non-payment cancellations are present without the billing trail behind them. |
| Quote versions and underwriting decisions | **Partly adopted.** Renewals now show an offer and, when re-rated, a later rating date and a revised offer. New-business quote revisions, referrals and declines are listed in limitations. |
| Claim status and assignment history; payees and reversal links | **Not adopted.** Payments already record voids and reissues as transaction types; adjuster assignments, status history and payees are listed in limitations. |

### Observations about realism

The reviewer noted that the rating plan is fitted to the simulator's own expected losses, that quotes
are built around a book already generated, that claims open before 2022 are missing, that national
benchmarks do not validate Chicago subgroups or large-loss tails, and that the scope is Illinois personal
auto. **Agreed; all are already documented** in [limitations.md](limitations.md) (sections 2, 4 and 5).
The reviewer's size figures (122,684 car-years, $136.5 million earned premium, a 65.6% loss ratio) were
for the earlier 30,000-policy default; the current figures are in the README.
