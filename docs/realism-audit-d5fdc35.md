# Lakefront auto insurance dataset realism audit

**Coding-agent handoff · December 25, 2026 · `main` at `d5fdc35` · follow-up to PR #43**

This audit rebuilt `main` at `d5fdc35` (the generator of PR #43; the commit itself only refreshes samples) and asked whether the parts of one claim, one driver's record and one account fit each other. It compared crashes, tickets, telematics, lawsuits, letters and refunds with Chicago's crash records, FBI arrest tables, NHTSA's roadside observations and Illinois' statutes and claim rules. The default build reproduced its recorded content hash (`e45aed2d166d90e3`).

The main finding is that **a hard crash was not hard on everyone**. When a car had to be towed from an at-fault crash, someone in the other car was paid for an injury 33% of the time, against 17% when it drove away. In Chicago's records an injury is four times as likely in a crash with a tow. Police reports ignored the tow altogether. Six more findings are of the same kind: each figure was right on average, but went with the wrong driver, day or account. All seven are fixed. Rebuilding then turned up two latent generator faults and two validator checks that a sound book can fail. Those are fixed too. [Audited commit][commit]

## Findings and acceptance criteria

| # | Finding | Evidence at `d5fdc35` (default; seed 101) | After fix (default; seed 101) |
| --- | --- | --- | --- |
| 1 | A hard crash is not hard on everyone | At-fault crashes between cars, car towed or not: bodily injury paid 32.7% and 17.0% / 30.6% and 17.5%; police report 70.9% and 67.1% / 71.1% and 68.4%. Only 56.7% / 52.1% of the cars written off were towed. | Bodily injury paid 38.9% and 15.9% / 34.8% and 14.0%; police report 83.5% and 59.4% / 83.2% and 59.6%. Of the cars written off, 65.7% / 67.5% were towed. |
| 2 | People are hurt at noon as often as at midnight | At-fault crashes between cars, 10 PM to 5 AM against the rest of the day: an injury paid 27.2% and 27.4% / 27.2% and 26.9%, a fracture or worse 6.9% and 9.0% / 8.8% and 8.5%. | An injury paid 36.4% and 27.5% / 37.4% and 24.7%, a fracture or worse 13.2% and 9.0% / 14.0% and 7.9%. |
| 3 | Convictions fit anybody | Of 948 / 946 DUIs, 59.3% / 61.1% are men's and 47.9% / 43.8% fall from Friday to Sunday. Drivers under 18 have the highest rate (7.6 / 10.8 a year per 1,000), and three times that of ages 21 to 34. Speeding is 46.3% / 47.3% of tickets under 25 and 47.0% / 46.9% from 65. | Of 961 / 961 DUIs, 66.5% / 66.9% are men's and 54.4% / 57.5% fall from Friday to Sunday. Drivers under 18 have 1.6 / 2.7 a year per 1,000, those of 25 to 34 2.6 / 2.7. Speeding is 50.2% / 51.3% of tickets under 25 and 35.0% / 35.5% from 65. |
| 4 | The old use the phone at the wheel | Drivers of 75 and over handle the phone for 2.35 / 2.33 minutes per 100 miles, those of 35 to 49 for 1.95 / 1.94. They drive late at night more too (2.53% / 2.53% against 2.10% / 2.10%). | 0.47 / 0.48 minutes from 75 and 2.42 / 2.34 at 35 to 49. Late at night 0.73% / 0.75% against 2.65% / 2.65%. |
| 5 | Nobody watches the two-year deadline | 3 of 254 / 1 of 228 injury suits are filed in the last six months before it. 42 / 52 paid bodily injury claims were settled after it with no suit, when the claimant had nothing left to bargain with, and 10 / 25 more are open past it. | 58 of 262 / 67 of 252. No claim is first settled after the deadline without a suit, or open past it. (5 / 2 closed a second time after it, once reopened.) |
| 6 | No one explains a delay | No letter goes out when a claim for the insured's own car is unresolved after 40 days, although Illinois requires one. | 1,656 / 1,628 letters, one for every claim that needs one. |
| 7 | Every refund is a check | 18,459 of 18,459 / 18,445 of 18,445, to card and bank draft customers alike. | Card 36.0% / 35.8%, bank account 19.4% / 19.7%, check 44.7% / 44.5%. |
| 8 | A renewal is written with a discount the company had not heard of (latent) | One renewal of a 3,000-policy test book was offered at $1,652.80, taken as offered and written at $1,521.75. | Written at $1,652.80. |
| 9 | A conviction counts in the premium and is missing from the record (latent, default seed) | A car was written off in a crash reported after its policy had ended. The other car was rated again that day with the driver's ticket, which `driver_incident` left out, because it posted after the policy's end. | The ticket is published: the company read it that day. |
| 10 | A check mistakes a customer's own cancellation for a lost car's (latent check, default seed) | A customer gave up a two-car policy the day after one car was wrecked, and the claim came in three months later. The check expected a renewal offer that was never due. | It leaves out cancellations processed before the loss was known. |
| 11 | A check mistakes a shared limit for a lawyer ignored (latent check, default seed) | An unpaid injury reserve fell under $5,000 because three claimants shared a $50,000 limit. The check read it as a cut made while the claimant had a lawyer. | It allows a cut that only gives way to the accident's limit. |

### 1. Let one crash have one severity

**Evidence.** The city's 33,632 crashes of two moving cars from January to June 2024 say who was towed and who was hurt. Someone in the other car was hurt in 25.5% of crashes whose car was towed and 6.3% of the others. For people in the car itself it was 31.4% and 5.5%. Behind those shares are correlations of 0.46 and 0.58. In the data the first was 0.31 on the default seed and 0.26 on seed 101. It is now 0.43 and 0.42. [Crashes][crashes] · [People][people] · [Vehicles][vehicles]

The injury figures here and in finding 2 count what a claim pays in the end, from the answer key. The tow figures in the table are for cars with towing cover, the only ones whose tow the claim files show. On payments made so far, as the validator counts them, injuries were paid after 26.3% of tows and 14.6% of other crashes in the default run. They are now paid after 31.3% and 13.5%.

**Implementation.**
- Each crash already had a hidden severity, which its costs follow by the strengths in `CRASH_SEVERITY_CORR`. The tow (0.45 to 0.75) and injuries (0.5 to 0.62) now follow it more closely, so that the two are tied as in the city's records. The tow's tie to the collision repair, and so to a total loss, rises with it.
- `selection_lift` keeps the average cost of each coverage before policy limits, and the chance of each part of a crash is as it was. The rating plan and the answer key's expected losses do not move.
- A police report is 20 points likelier after a tow and 30 after an injury (ASSUMED sizes), with the average as before. Illinois requires a report of an injury or of damage over $1,500. The simulation notes every car that needed a tow, not only those with towing cover.

### 2. Hurt people at night

**Evidence.** In Chicago's crashes of 2021 to 2025 between moving cars, someone was hurt in 22.3% of those from 10 PM to 5 AM and 14.2% of the rest. Someone was killed or badly hurt in 2.69% and 1.09%. For single-car crashes the figures are 23.6% and 17.3%, and 5.21% and 3.04%. In the data the hour did not know whether anyone was hurt.

**Implementation.** `INJURY_NIGHT_FACTOR` makes those hours likelier for a crash with an injury and likelier still for one with a fracture or worse, and a little less likely for the others, so all crashes together keep the city's hours (`Calendar.loss_hour`, `tables.worst_injury`).

### 3. Convict the drivers who do it

**Evidence.** Every conviction was drawn from one list of offenses. DUIs followed the general curve of violations, so 17-year-olds had the most.
- The FBI counted 5.3 arrests for driving under the influence per 1,000 people aged 21 to 24 in 2019, 2.4 for ages 18 to 20, 0.4 for ages 16 and 17 and 0.3 from 65. Men were 74% of those arrested. [FBI, table 38][fbi38] · [table 39, men][fbi39] · [table 40, women][fbi40] · [Census][census]
- In Chicago, 71% of the impaired drivers in crashes were men, and a Sunday had more than twice as many as a Tuesday (4,292 drivers).
- Chicago's police blamed excess speed on men of 16 to 20 1.7 times as often as on all drivers in crashes, and failure to yield on drivers past 75 1.2 times as often.

**Implementation.**
- `population.offense_weights` gives each of 16 groups (men and women in eight age bands) its own mix of offenses, from the new `reference/offense_by_driver.csv`. The average driver's mix is as it was.
- DUIs have their own curve by age and sex (`DUI_BY_AGE`, `DUI_BY_SEX`) and their own weekdays (`DUI_WEEKDAY`), at the same number a year. Those that follow a crash go with the driver and the crash's weekday too.
- `scripts/build_calendar_reference.py` builds the file from the city's records.

### 4. Let the old put the phone away

**Evidence.** Phone use and night driving in the telematics data followed the driver's crash propensity, which rises again past 70. NHTSA's observers saw 7.7% of drivers aged 16 to 24 handling a device in 2023, 2.8% of those 25 to 69 and 0.6% of those 70 or older. In a University of Michigan poll of 2025, 48% of drivers of 65 and over said they avoid driving at night. [NHTSA][nhtsa] · [Michigan poll][poll]

**Implementation.** `telematics.by_driver` gives phone use and night driving curves of their own by age and sex, night driving from the hours of Chicago's crashes. They still rise with the driver's hidden propensity, and the averages over all scores are as they were, so the discount costs the same.

### 5. Sue or settle before the deadline

**Evidence.** An Illinois injury suit "shall be commenced within 2 years next after the cause of action accrued" (735 ILCS 5/13-202). A claim not sued by then is worth nothing to its owner, so the last months bring suits and settlements. The data's suits all followed the claim's presentation by a few months. [Statute][limits]

**Implementation.** A quarter of suits (ASSUMED) now wait until shortly before the deadline, and a bodily injury claim with no suit that would have been paid after it is settled in the last months instead (`claims._injury_detail`). Uninsured motorist claims run on the policy's contract, so only their suits follow the statute. Amounts do not change.

### 6. Explain a delay

**Evidence.** Illinois' claim rules want a reasonable written explanation when a claim for damage to the insured's own car is unresolved more than 40 days after it was reported. The contact log had every other kind of letter, but not this one. [50 Ill. Adm. Code 919.80][rule]

**Implementation.** `tables.claim_delays` finds the claims that qualify, and the contact log gets a `Claim Delay Explanation`, a letter on the first business day after the 40 days. The rule's other letter, to a third party after 60 days, goes to someone who is not a customer and is not in the log.

### 7. Refund the card that paid

**Evidence.** Every refund was a check, even to households whose premium is drafted from a bank account each month. Guides to canceling with Progressive and other large insurers say that a refund goes back to the original method of payment. (These are secondary sources.) [MoneyGeek][moneygeek] · [Insurance.com][insurancecom]

**Implementation.** `billing.py` sends a refund to the bank account on the draft plan and to the card of a household that pays by card. Everyone else gets a check. So does a policy canceled for non-payment, whose last payment failed, and an estate.

### 8 to 11. Four faults the rebuilds turned up

- **A discount from the future** (`simulate._as_booked`, `evaluate_offers`). A household bought a home and insured it with the company after its renewal offer. The change was waiting on an earlier crash that had not been reported, so the books did not hold it yet. The renewal was issued from the books except for the multi-policy discount, which came from the live record. Both the renewal and the offer now take it from the books.
- **A ticket nobody could see** (`tables.build`). The record holds what the company learned while a driver was insured here. A row rated again after that, on the late report of a crash, uses the driving record of that day, so the record now holds what was read then, for violations dated by the driver's last day.
- **A cancellation of the customer's own** (`validate`). The check looks for policies that ended because their last car was lost, by the date alone. This one ended for another reason, on the same day.
- **A limit, not a cut** (`validate`). The check already allowed for a shared accident limit when a reserve is not raised. It now does so when one is lowered, and to the whole dollars in which the limit is shared.

## Build and regression evidence

Six full builds with the final code: the default seed, 101, 7, 11, 23 and 42, each of 43,368 policies to 31 December 2026. **All six pass all 482 validation checks, with no warning**, the calibration bands included. A second build of the default seed is identical in every file.

| | Default: before | Default: after | Seed 101: before | Seed 101: after |
|---|--:|--:|--:|--:|
| Policy terms | 196,767 | 196,716 | 197,132 | 196,876 |
| Drivers | 77,403 | 77,483 | 77,242 | 77,323 |
| Exposure rows | 452,486 | 453,505 | 451,138 | 451,308 |
| Claims | 30,160 | 30,350 | 30,131 | 30,273 |
| Claim features | 48,281 | 48,860 | 47,958 | 47,944 |
| Payments | 70,436 | 71,162 | 69,992 | 69,851 |
| Reserve transactions | 127,272 | 128,601 | 125,801 | 125,636 |
| Claimants | 8,969 | 9,150 | 8,746 | 8,676 |
| Driver incidents | 40,667 | 40,600 | 39,909 | 40,289 |
| Invoices | 848,598 | 852,021 | 857,864 | 852,997 |
| Customer contacts | 390,476 | 393,111 | 392,356 | 393,647 |
| General ledger lines | 8,144 | 8,165 | 8,126 | 8,143 |
| Claims staff | 40 | 40 | 38 | 38 |
| Overall loss ratio | 68.1% | 72.7% | 70.1% | 70.1% |
| Non-catastrophe losses against expected | 0.959 | 1.024 | 0.993 | 0.987 |
| Validation checks passed | 471 of 471 | 482 of 482 | 471 of 471 | 482 of 482 |
| Content hash | `e45aed2d166d90e3` | `947608e5031080fb` | `f5a7276a1940216c` | `0836a73957aa3020` |
| Operating-table hash | `f1782d4e3ce4fecb` | `7b27545964226b5c` | `3010e4b0c7317210` | `99686b4ed371e4f6` |
| Answer-key hash | `0d26fc5b1d6cbddc` | `070298bb9171efbc` | `7af685170e3bd33f` | `9910b423f109523d` |

The default run's loss ratio rose from 68.1% to 72.7%. Nearly all of that is claim luck. The expected loss ratio moved by 0.6 of a point at most in any year, and the default run went from 4% under its expected losses to 2% over them. About 0.3 of a point is real: bodily injury costs 1% to 2% more on average (see below).

The validator has 11 new checks, for findings 1 to 7. On `main`'s own builds (default and seed 101) all 11 fail and the other 471 pass, so they see what the audit found.

**Losses against expected.** Ties between the parts of a crash must not change what each part costs on average. Over the six builds, ultimate losses average 1.016 of the answer key's expected (standard error 0.006). A direct simulation of one 5,000-policy book, 310 years with the new ties and 327 with the old, gives (standard errors in brackets):

| Paid against expected, crash deaths apart | Old ties | New ties |
|---|--:|--:|
| Bodily injury | 1.001 (0.007) | 1.017 (0.008) |
| Property damage | 1.001 (0.004) | 1.003 (0.004) |
| Uninsured motorist | 0.991 (0.029) | 1.003 (0.029) |
| Medical payments | 0.972 (0.011) | 1.018 (0.012) |

Bodily injury costs 1% to 2% more than before, about 0.5% of all losses, and medical payments 4% to 5% more, 0.03% of all losses. The averages are kept before policy limits, and the limits now cut more off the largest bills. Claims for people killed in a crash add another 3% to 7% to uninsured motorist and medical payments. They were never part of the expected loss ([limitations.md](limitations.md)).

The unit suite passes: 523 tests, 21 of them new. `tests/test_audit_d5fdc35.py` tests each fix, and gives each new check a build with the fault put back, which it must catch. A renewal test's hand-made books (`tests/test_audit_v1118_renewals.py`) gained the multi-policy discount that the renewal now reads from them.

## What is still simpler than life

[limitations.md](limitations.md) lists these under "People and their cars", "Claims" and "Operations":

- The severity of a crash is not in the data. How strongly it ties the repair, the medical payments and the days in the shop together is ASSUMED.
- How much likelier the police are to write up a tow or an injury is ASSUMED.
- Tickets from stops with no crash are assumed to fit the driver as the errors in crashes do. Offenses other than DUI fall evenly over the week.
- Injuries are no worse for older people, though the city's records show it.
- The two-year limit is the same for a child, for whom the clock really stops until 18. The share of late suits is ASSUMED.
- One letter explains a delay. The reasons, later letters and those to third parties are not recorded.
- No card on file has expired, and no refund to a card or an account fails.

[commit]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/commit/d5fdc35
[crashes]: https://data.cityofchicago.org/Transportation/Traffic-Crashes-Crashes/85ca-t3if
[people]: https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d
[vehicles]: https://data.cityofchicago.org/Transportation/Traffic-Crashes-Vehicles/68nd-jvt3
[fbi38]: https://learninglink.oup.com/protected/files/content/file/1621790390873-1--Arrests-by-Age-2019.pdf
[fbi39]: https://ucr.fbi.gov/crime-in-the-u.s/2019/crime-in-the-u.s.-2019/tables/table-39/table-39.xls
[fbi40]: https://ucr.fbi.gov/crime-in-the-u.s/2019/crime-in-the-u.s.-2019/tables/table-40/table-40.xls
[census]: https://www2.census.gov/programs-surveys/popest/tables/2010-2019/national/asrh/nc-est2019-syasexn.xlsx
[nhtsa]: https://crashstats.nhtsa.dot.gov/Api/Public/ViewPublication/813660
[poll]: https://ihpi.umich.edu/sites/default/files/2025-11/0473_NPHA-Driving-report_FINAL-doi_11-24-2025%20%282%29.pdf
[limits]: https://law.onecle.com/illinois/735ilcs5/13-202.html
[rule]: https://www.law.cornell.edu/regulations/illinois/Ill-Admin-Code-tit-50-SS-919.80
[moneygeek]: https://www.moneygeek.com/insurance/auto/how-to-cancel-progressive-car-insurance/
[insurancecom]: https://www.insurance.com/auto-insurance/how-to-cancel-progressive-insurance/
