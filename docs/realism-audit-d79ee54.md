# Lakefront auto insurance dataset realism audit

**Coding-agent handoff · December 23, 2026 · `main` at `d79ee54` · follow-up to PR #42**

This audit rebuilt `main` at `d79ee54` (the generator of PR #42; the commit itself only refreshes samples) and asked whether events in the data happen together, and when, as they do in life. It compared storms, moves, weddings, car purchases, loan terms, parts thefts, crashes and rentals with Chicago's crash records, Census and CDC tables, Enterprise's rental reports, Experian's loan rates and State Farm's and HLDI's theft counts. The default build reproduced its recorded content hash (`f35a5d08733316f0`).

The main finding is that **a storm hit single cars, not households**. When hail or wind damaged one of a household's cars, another car parked at the same address was damaged 0.7% of the time, about what chance gives. Six more findings are of the same kind: a rate was right for the year, but the day, the car or the contract behind it was ignored. All seven are fixed. Rebuilding several seeds then turned up three latent generator faults and two validator checks that a sound book can fail. Those are fixed too. [Audited commit][commit]

## Findings and acceptance criteria

| # | Finding | Evidence at `d79ee54` (default; seed 101) | After fix (default; seed 101) |
| --- | --- | --- | --- |
| 1 | A storm damages one car and spares the one beside it | When a storm damages a car of a household with two or more insured against it, another is damaged 0.7% / 0.7% of the time (1.0% / 1.1% in a catastrophe). | 27.1% / 26.4% (29.9% / 29.8% in a catastrophe). All of one address's cars share the storm's hour; 85% / 85% are reported on one day. |
| 2 | Household events ignore the calendar | Moves: June to August 25.1% / 25.3%, December to February 24.8% / 24.3%, Friday to Sunday 42.8% / 42.5%. Cars bought when dealers are shut 15.0% / 15.3%, on Saturdays 14.4% / 14.3%. Spouses added June to October 42.5% / 43.0%. | Moves 31.1% / 31.6%, 20.5% / 20.0% and 53.4% / 53.5%. Purchases 2.2% / 2.1% and 24.8% / 24.9%. Spouses 47.5% / 48.9%. |
| 3 | Lenders and lessors ask nothing of the cover | 10,281 of 109,193 / 10,066 of 109,630 rows of financed or leased cars have a collision deductible over $1,000. 5,044 of 13,246 / 4,930 of 13,312 rows of leased cars (Toyota and Lexus apart) are insured below 100/300. | None of either on both seeds. |
| 4 | Thieves of parts take from any car | Hybrids from before 2016 lose parts 9.7 / 10.1 times a year per 1,000 cars, the rest 8.4 / 8.6. Such thefts do not follow the catalytic converter wave. | 16.0 against 7.5 / 18.9 against 7.7. |
| 5 | No insured ever hits a person on foot or on a bicycle | 0 of 6,913 / 0 of 6,746 at-fault crashes. | 72 of 6,905 (1.0%) / 75 of 6,769 (1.1%). 92% / 99% bring an injury claim. City cars 1.05 / 0.68 a year per 1,000, suburban ones 0.20 / 0.34. |
| 6 | Repairs and rentals take no longer in 2022 than in 2025 | An average rental costs $522 / $521 in 2022 and 2023, and $537 / $522 in 2024 and 2025. | $562 against $511 / $545 against $511. |
| 7 | Car loan rates fall while the market's rise | Loans of 2021 and 2022 average 7.9% / 8.0% on newer cars and 10.0% / 10.1% on used ones; those of 2023 and 2024 7.2% / 7.1% and 9.7% / 9.7%. 15.1% / 14.9% of loans start on a day dealers are shut. | Newer 6.4% then 7.7% / 6.5% then 7.7%; used 8.6% then 10.8% / 8.7% then 10.8%. 0.2% / 0.1% on such a day. |
| 8 | A payment can find nobody to approve it (latent, default seed) | An interim build stopped: a $100,000 payment fell on the claims manager's last working day before a weekend, and the successor started on the Monday after. | The successor starts on the predecessor's last working day. |
| 9 | A car already lost keeps a multi-car discount (latent, seed 11) | One renewal of an interim build was not re-rated when a second car left, because the first car's own loss had not been reported. | Every car on the policy when another leaves is re-rated from that day. |
| 10 | Two cars lost in one storm confuse the household's spare car (latent, default seed) | One renewal taken as offered was written at another premium, because the replacement joined later as the main car. | The replacement becomes the main car on the day it joins, and the mileage behind the offer stays as it was. |
| 11 | A validator band is above the published figure (latent check, seed 11) | Adjustment expenses had to be at least 9% of premium in every year. An interim build came to just under 9.0% in 2026. | The floor is 8%, below the 8.7% of 2024 in the US and near Illinois' 7.9%. |
| 12 | A validator check adds up half cents (latent check, seed 11) | It failed on premium taxes payable: five months and payments rounded a cent the other way than the ledger, and 3.0 cents missed a tolerance of 3. | It rounds on cents, as the ledger does. Every month and payment now matches to the cent on all six builds. |

### 1. Let a storm reach an address

**Evidence.** Each car's storm losses were drawn on their own. In the ten catastrophes and the ordinary storms of five years, a storm reached a household with two or more covered cars 1,530 times and damaged another of its cars 11 times. The claims of one storm at one address had different hours. An agent who has taken hail calls would see at once that something was missing.

**Implementation.**
- A storm (`HAIL_CAT`, `WIND_CAT`, `FLOOD_CAT`, `WEATHER`, `FLOOD`) now reaches the household's address first. Each car kept outside there is then damaged with the chance in `STORM_CAR_P` (ASSUMED: 30% to 60%). A car in a garage is damaged less often, as before.
- The chance of reaching an address is what leaves each car's own frequency as it was, so the rating plan and the answer key's expected losses do not move (`truth.simulate`, `truth.catastrophe_hits`).
- Each car has its own claim, with the storm's date and hour. A household usually reports them in one call.

### 2. Put household events on the calendar

**Evidence.** Moves, weddings, deaths, car purchases and departures fell evenly on every day of the year. A quarter of all moves came in winter. 15.0% of cars were bought on a Sunday or a major holiday, although Illinois dealers may not sell on a Sunday (625 ILCS 5/5-106). [Statute][sunday] · [WILL on the law][will]

**Implementation.** `HOUSEHOLD_CALENDAR` gives each kind of event a weight by month, by day of the week and, for moves, on the first and last of the month. The yearly rates do not change.
- **Moves** follow the Census count of Midwestern movers by season (20%, 23%, 31% and 26% from winter to fall). [Census][moves]
- **Marriages** follow the months of US weddings, and **deaths** the months of US deaths. The spouse joins on an office day after the wedding. [NCHS, marriages][marriages] · [CDC, deaths][deaths] · [The Knot][knot]
- **Purchases** follow monthly sales of new cars and used-car dealers, and dealers' opening days. The few cars bought on a closed day are private sales, paid for in cash. A replacement for a written-off car goes through the same calendar. [FRED][fred]
- Days of the week, and when grown children leave, are ASSUMED.

### 3. Write the cover the contract asks for

**Evidence.** One row in ten of a financed or leased car had a $2,000 collision deductible. Loan and lease contracts commonly cap it at $1,000. Two in five rows of leased cars had limits below 100/300, which most lessors ask for. [State Farm][lease-sf] · [Progressive][lease-pg] · [ValuePenguin][lease-vp]

**Implementation.** `population.contract_deductible` holds the deductible to $1,000 while the loan or lease runs, at the first quote and in every later change of cover. `population.lease_asks_limits` and `simulate._lease_floor` hold a policy with a leased car to 100/300 or more. The limits rise when a leased car joins, and customers' own changes never go below the floor. Toyota's lessor, which also leases Lexus, asks for the state minimum and is the exception. Financed cars have no floor on limits.

### 4. Steal converters from the cars that have the good ones

**Evidence.** The rate of parts thefts (`THEFT_PARTIAL`) ignored the car. In life the thefts of 2020 to 2023 were largely of catalytic converters. HLDI found claims on 2004-09 Priuses rising from 1.4 to 58.1 per 1,000 insured years from 2016 to 2020. State Farm paid 1,985 such claims in Illinois in 2021, 3,880 in 2022 and 540 in the first half of 2024. [IIHS and HLDI][hldi] · [State Farm][sf] · [WGLT][wglt]

**Implementation.** `CONVERTER` makes a fifth of parts thefts the theft of a converter (ASSUMED share) and gives each car a factor: the 2004-09 Prius most, then other older hybrids, newer hybrids, pickups and vans, with none for electric cars. The yearly path follows State Farm's Illinois counts. The answer key's expected losses carry the same factor, and the rating plan has no factor for it. The mean of the fleet is unchanged.

### 5. Let the insured hit a pedestrian

**Evidence.** The data had crashes with cars, with fixed objects and with animals, but none with a person. In 2021 to 2025, 23,402 of the 549,110 crashes on Chicago's streets struck a pedestrian or cyclist (4.3%). In DuPage County it was 1.6% in 2023. [Crashes][crashes] · [People][people] · [IDOT, Cook][idot-cook] · [IDOT, DuPage][idot-dupage]

**Implementation.**
- A new cause of loss, `AF_PED`, with the insured at fault. `PEDESTRIAN` sets how often it happens: more where people live close together, and 1.0% to 1.1% of at-fault crashes overall. That is less than the police counts, because drivers fled two in five of the city's and some were the walker's own doing.
- Months, weekdays, hours and the rise since 2021 come from the city's records (`reference/hour_of_day.csv`, `crash_pedestrian`).
- Nearly all bring a police report and an injury claim, with worse injuries than in other crashes (size ASSUMED). There is no other driver and no other car. A damaged bicycle is a small property damage claim paid to its owner. Fault is split more often, and the ticket is usually for failing to yield.
- The injury claims are offset by a slightly lower chance of one in crashes between cars (`P_BI_GIVEN_AF_MV`, 0.252 from 0.26), so bodily injury frequency stays where it was tuned.
- The validator, the answer key, the rating plan and the site's dictionary know the new code. No column changes.

### 6. Let repairs follow the shops

**Evidence.** Repairs took the same time in every year. Enterprise's average rental for a collision in Illinois ran from 11.5 days in the second quarter of 2021 to 16.8 at the end of 2022, and back to 14.6 at the end of 2025, as shops waited for parts and people. [Q3 2022][ent22] · [Q4 2023][ent23] · [Q4 2025][ent25] · [Insurance Agents][ent24] · [Repairer Driven News][rdn]

**Implementation.** `RENTAL_DAYS` is re-based on the 2024 level (about 15 days for a repair, 14 after a total loss) and `RENTAL_DAYS_INDEX` moves it by year. The same days keep the car off the road in the claim simulation and set the expected rental cost.

### 7. Lend at the market's rate

**Evidence.** A loan's rate depended on the car and the borrower but not on the day. Loans of 2023 and 2024, when Experian's averages stood near 7% for new cars and 11.5% for used ones, were cheaper than those of 2021, when new cars were financed at about 4%. 15.1% of loans began on a day dealers are shut. [Experian][experian] · [FRED][fred]

**Implementation.** `LOAN_APR_AVERAGE` has the market's average by year for new and used cars. `population.loan_apr` spreads borrowers around it by insurance score. `population.dealer_day` moves a loan's first day to one on which dealers are open, the Saturday before if it can, and never before the model year went on sale.

### 8 to 12. Five faults the rebuilds turned up

- **No manager on a Friday** (`payments.employees`). A claims manager's last working day before a weekend left a gap until the successor's first day. No earlier build had a payment above a supervisor's authority on such a day. The successor now overlaps by that day.
- **A forgotten re-rating** (`simulate._cut_at_removal`). When one car leaves, the others are re-rated from the next day. A car with a loss of its own that the company did not know of yet was skipped, and kept a discount for two cars.
- **The spare car** (`simulate._refresh_usage`, `_promote_spares`). Storms can now destroy both of a household's cars. A replacement for the spare could then take over as the main car, and the change reached back to the renewal offer.
- **A band above the evidence** (`validate`, adjustment expenses). The industry's ratio fell to 8.7% in 2024 and Illinois' to 7.9%, but the band began at 9%. It now begins at 8%.
- **Half cents** (`validate`, premium taxes). The ledger rounds the 0.5% privilege tax on cents, half to even. The validator rounded the same product on dollars, where the binary fraction sends some half cents the other way. The amounts in the ledger were right.

## Build and regression evidence

Six full builds with the final code: the default seed, 101, 7, 11, 23 and 42, each of 43,368 policies to 31 December 2026. **All six pass all 471 validation checks, with no warning**, the calibration bands included. A second default build is byte-identical in all its files.

| | Default: before | Default: after | Seed 101: before | Seed 101: after |
|---|--:|--:|--:|--:|
| Policy terms | 197,683 | 196,767 | 197,895 | 197,132 |
| Drivers | 77,427 | 77,403 | 77,306 | 77,242 |
| Exposure rows | 454,720 | 452,486 | 452,949 | 451,138 |
| Claims | 30,288 | 30,160 | 30,264 | 30,131 |
| Claim features | 48,336 | 48,281 | 48,257 | 47,958 |
| Payments | 70,790 | 70,436 | 70,191 | 69,992 |
| Reserve transactions | 127,183 | 127,272 | 126,465 | 125,801 |
| Claimants | 8,916 | 8,969 | 8,725 | 8,746 |
| Driver incidents | 40,917 | 40,667 | 39,977 | 39,909 |
| Invoices | 851,162 | 848,598 | 860,901 | 857,864 |
| General ledger lines | 8,137 | 8,144 | 8,144 | 8,126 |
| Claims staff | 37 | 40 | 38 | 38 |
| Overall loss ratio | 69.5% | 68.1% | 70.9% | 70.1% |
| Non-catastrophe losses against expected | 0.979 | 0.959 | 1.010 | 0.993 |
| Validation checks passed | 454 of 454 | 471 of 471 | 454 of 454 | 471 of 471 |
| Content hash | `f35a5d08733316f0` | `e45aed2d166d90e3` | `599f3059884b50d7` | `f5a7276a1940216c` |
| Operating-table hash | `804f5141cf66fb49` | `f1782d4e3ce4fecb` | `e2fd4ed77d478c76` | `3010e4b0c7317210` |
| Answer-key hash | `d4497a192978930f` | `0d26fc5b1d6cbddc` | `c202a87eb2762acc` | `7af685170e3bd33f` |

The new checks do find the old faults: 16 of the 17 fail on the builds from before the fixes, on both seeds. The other one guards the new cause of loss.

**Losses against expected.** Over the six builds, losses booked to date average 0.98 of the answer key's expected. That is not an error in the expected loss. Bodily injury is what falls short (0.95), and on the answer key's ultimate losses it comes to 0.995: the case reserves on open injury claims are set too low on average, as they were before ([limitations.md](limitations.md)). A direct simulation of 13,800 crashes with a pedestrian or cyclist paid 1.007 of their expected loss (standard error 0.015).

**Tests.** 502 unit tests pass, 30 of them new. Four existing test modules changed: three for behaviour that changed on purpose, and `test_audit_v1118_ledger` now uses seed 27, because seed 13's small build no longer had the case it looks for.

## What is still simpler than life

[limitations.md](limitations.md) lists these under "People and their cars" and "Claims":

- How likely a storm is to damage a second car at an address is ASSUMED. No insurer publishes it.
- A crash that is wholly the walker's fault, or that happens with an excluded driver at the wheel, is not in the data. The data does not say whether the person was on foot or on a bicycle, except where the bicycle itself is claimed, and does not date the deaths among them.
- What was stolen in a parts theft is not recorded, and the converters' share is ASSUMED.
- The lessor's rule goes by the car's make, because the data's lenders and lessors are fictional.
- The wedding day itself is not recorded, only the day the spouse joined the policy.
- Repair and rental times are one curve for all shops, makes and sizes of damage.
- Quotes do not follow the household's calendar.

[commit]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/commit/d79ee54
[sunday]: https://ilga.gov/legislation/ilcs/documents/062500050K5-106.htm
[will]: https://will.illinois.edu/news/story/illinois-red-light-on-sunday-car-sales
[moves]: https://www.census.gov/content/dam/Census/library/working-papers/2011/demo/2009-Seasonality.pdf
[marriages]: https://www.cdc.gov/nchs/data/nvsr/nvsr57/nvsr57_19.pdf
[deaths]: https://data.cdc.gov/resource/bxq8-mugm.json
[knot]: https://www.theknot.com/content/best-season-for-wedding
[fred]: https://fred.stlouisfed.org
[lease-sf]: https://www.statefarm.com/simple-insights/auto-and-vehicles/insurance-for-leased-car
[lease-pg]: https://www.progressive.com/answers/car-lease-insurance/
[lease-vp]: https://www.valuepenguin.com/auto-insurance/leased-car
[hldi]: https://www.iihs.org/news/detail/catalytic-converters-make-2004-09-toyota-prius-unlikely-theft-target
[sf]: https://newsroom.statefarm.com/state-farm-sees-74-percent-drop-in-catalytic-converter-thefts/
[wglt]: https://www.wglt.org/local-news/2024-09-13/state-farm-sees-a-74-drop-in-catalytic-converter-thefts
[crashes]: https://data.cityofchicago.org/Transportation/Traffic-Crashes-Crashes/85ca-t3if
[people]: https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d
[idot-cook]: https://apps.dot.illinois.gov/eplan/desenv/crash/county%20summaries/Year%202023/Cook%202023.pdf
[idot-dupage]: https://apps.dot.illinois.gov/eplan/desenv/crash/county%20summaries/Year%202023/DuPage%202023.pdf
[ent22]: https://www.enterprise.com/content/dam/ent-brand/LOB/ReplacementResources/Enterprise%20LOR%20Q3%202022_USA_FINAL.pdf
[ent23]: https://www.enterprise.ca/content/dam/ent-brand/LOB/ReplacementResources/24_ENT_RLD_M05544_LOR%20Q4%202023_USA.pdf
[ent24]: https://www.iamagazine.com/iamagazine/wp-content/uploads/sites/40/2024/04/Enterprise.rental.times_.pdf
[ent25]: https://www.enterprise.com/content/dam/ent-brand/LOB/ReplacementResources/q4-2025/26_ENT_N02925_RLD_LOR_Q4_2025_USA_V2.pdf
[rdn]: https://www.repairerdrivennews.com/2025/05/01/overall-length-of-rental-down-to-16-7-days-collision-industry-may-have-found-new-normal/
[experian]: https://www.experian.com/blogs/ask-experian/auto-loan-rates-financing/
