# Lakefront auto insurance dataset realism audit

**Coding-agent handoff · December 22, 2026 · `main` at `b189d01` · follow-up to PR #41**

This audit rebuilt `main` at `b189d01` and asked whether the people in the data behave like people: who drives which car, what they buy next, when they crash, whom they marry, how they pay, and where the driver they hit lives. The main source is the City of Chicago's crash records for 2021 to 2025, which give the sex, age and car of about 590,000 drivers of privately used cars. Census tables, Pew, Cox Automotive, CarMax, S&P Global Mobility, NHTSA and the Atlanta Fed cover the rest. The default build reproduced its recorded content hash (`7f011f7bf5138135`).

The main finding is that **a car had nothing to do with its driver**. Men and women, young and old, drove the same makes, models and body styles. In the city's records men are six times as likely as women to drive an F-150, and women twice as likely to drive a Buick Encore or a Honda HR-V. Six more findings are of the same kind: each part of the data was plausible alone, but the link between two of them was missing. All seven are fixed. Rebuilding the seeds afterwards turned up two latent generator faults and two validator checks that a sound book can fail. Those are fixed too. [Audited commit][commit]

## Findings and acceptance criteria

| # | Finding | Evidence at `b189d01` (default; seed 101) | After fix (default; seed 101) |
| --- | --- | --- | --- |
| 1 | A car's make, model, body style and age ignore who drives it | Men's share of a model's drivers does not follow Chicago's (correlation −0.04 / 0.05 over 268 / 259 models). Pickups are 7.6% of men's cars and 7.6% of women's, against 9.3% and 1.7% in the city. F-150 drivers are 52% / 50% men. | Correlation 0.96 / 0.96, slope 0.93 / 0.95. Pickups are 11.9% / 11.9% of men's cars and 2.3% / 2.2% of women's. F-150 drivers are 85% / 85% men, CR-V drivers 39% / 40%. SUVs are 41% of men's cars and 53% of women's. Men under 21 drive cars 12% / 13% older than average. |
| 2 | A replacement car forgets the one it replaced | 7.3% / 7.3% are the same make, 34.9% / 35.1% the same body style. 5.2% / 5.6% of electric cars are replaced by another. | 26.0% / 25.9% the same make, 60.4% / 60.2% the same body style, 49.6% / 48.2% electric after electric. |
| 3 | Every kind of crash, and every driver, keeps the same hours | 17.1% / 17.3% of single-car crashes and 17.7% / 18.4% of crashes between cars fall between 9 PM and 5 AM. For single-car crashes it is 15.7% / 15.8% under 30 and 17.2% / 19.1% from 55. | 28.3% / 26.1% of single-car crashes and 11.9% / 12.1% of crashes between cars. Single-car: 42.4% / 34.4% under 30, 15.0% / 17.6% from 55. |
| 4 | No crash brings a ticket, and leaving the scene needs no crash | None of 4,739 / 4,562 police-reported at-fault crashes has a conviction on its day. 177 / 185 convictions for leaving the scene have no accident. | 13.4% / 13.8% bring a conviction. All 47 / 35 convictions for leaving the scene are dated the day of an at-fault crash. Violations in all: 26,441 / 26,039 (26,311 / 26,781 before). |
| 5 | Household facts that do not look like households | Couples' mean age gap 0.0 years; 2.9% / 2.9% of couples of one sex; widowed among the unmarried of 65 and over: women 26.4% / 26.8%, men 28.0% / 27.1%; 270 / 278 pairs of siblings born 1 to 269 days apart; 14.4% / 14.1% of licenses issued on a Sunday; 0.3% of other adults share the policyholder's surname. | Husbands 2.2 / 2.2 years older; 1.4% / 1.2% of one sex; women 44.5% / 46.0%, men 28.7% / 30.2%; no such siblings, 61 / 50 pairs of twins; under 0.1% on a Sunday; 25% / 26%. |
| 6 | Paying and paper habits ignore age, agencies take payments when closed, and quotes ignore the start date | Checks among undrafted payments: 16.8% / 17.0% under 45, 17.5% / 16.6% from 65. Renewal offers on paper: 37% / 37% and 38% / 38%. 8,476 of 27,006 / 7,757 of 24,841 agency payments on days agencies are closed. Quotes within 3 days of the start 23%, 11 or more days ahead 32%. | Checks 9.2% / 9.5% and 30.1% / 29.9%. Paper 21% / 21% and 54% / 54%; email rises from 61% of offers in 2022 to 70% / 71% in 2026. No agency payment on a closed day. Quotes 44% and 14%. |
| 7 | The other driver lives where the insured does, and no crash damages two other cars | 90.6% / 90.6% of the people in the other car have the insured car's ZIP code (the rest are on a second claim). 0 of 5,248 / 5,198 property damage accidents damage two cars. | 13.3% / 12.7% share the ZIP code (Chicago: 14.7%); the median is 7 miles, one in ten beyond 25. 330 of 5,145 / 332 of 5,032 accidents (6.4% / 6.6%) damage two cars (Chicago: 6.5%). |
| 8 | An underinsured motorist reserve closes in on the settlement before the other insurer tenders (latent, seed 101) | One row in an interim build of seed 101 stood at the net limit the claim was later paid. | An estimate no longer firms up before the tender. |
| 9 | Chance sets the price level of the whole book (latent, default seed) | An interim default build ran 3 points above the industry path in every year: 82.7%, 76.4%, 67.3% and 65.2% expected for 2022 to 2025. | 80.2%, 74.0%, 65.2% and 63.2%. Expected loss over premium is 67.5% to 68.5% on the six seeds. |
| 10 | A validator check fails on a sound book (latent check, default seed) | The calendar-year loss ratio had to improve 8 points from 2023 to 2025. Sound builds ran from 6.3 to 15.8. | The floor is 4 points, which passes on all six builds. |
| 11 | Another validator check fails on a coincidence (latent check, seed 42) | No reserve before the tender could stand at the net limit. One of 91 did: a $50,000 estimate, on a claim that settled for $41,050. | A book with 50 or more such rows may have one. All six builds pass. |

### 1. Match the cars to who drives them

**Evidence.** `population.draw_vehicles` chose each car from the household's income, the ZIP code's density and a car age. It never looked at who would drive it. Over the models with 60 or more drivers in the book, men's share of a model's drivers had no relation to their share in Chicago's crash records (correlation −0.04 / 0.05). Real streets differ sharply: men are about six and a half times as likely as women to drive a Silverado, an F-150 or a Ram 1500, and half as likely to drive a Buick Encore, Honda HR-V or Chevrolet Trax. The young drive older cars than the middle-aged, and men older ones than women. An analyst who crossed sex, age and vehicle found nothing, which no real book would show.

**Implementation.**
- `scripts/build_driver_vehicle_reference.py` joins the city's Traffic Crashes - People and - Vehicles files for 2021 to 2025: about 590,000 drivers of privately used cars, with sex, age, make, model and model year. Taxis, police cars, delivery vans and rideshare cars are left out. Records are matched to the catalog by the code that already measured the catalog's popularity (`build_vehicle_catalogue.CrashMatcher`). [People][chi-people] · [Vehicles][chi-vehicles]
- `reference/driver_vehicle_affinity.csv` says how much likelier than all drivers each of 16 groups (men and women in eight age bands) is to drive each of the catalog's 1,209 models, among cars of the same model years. A model with few records leans on its make's cars of that body style, and those on the body style as a whole. `reference/driver_car_age.csv` has the age of each group's cars against everyone's.
- `refdata.VehicleSampler` multiplies a model's weight by its driver's affinity, and the car's age by the group's. Every car is now drawn for the person who will drive it: at the start of a policy, when a car is added, when a driver joins and when a car is replaced.
- `CAR_AGE_BAND_ADJUST` corrects the age tilt for what a household's income already does (TUNED), so that each age band's cars come out as old as the city's.
- The validator compares each common model's ratio of men to women with the reference (correlation and slope), and men's share of pickups with women's.

### 2. Let a replacement keep the make and body style

**Evidence.** A replacement car was drawn as if the household had never owned one. It was the same make 7.3% of the time, about what chance gives, and the same body style 35%. One electric car in twenty was followed by another. Cox Automotive found 18% of used-car buyers and 34% of new-car buyers bought the make they were replacing. CarMax puts it at one trade-in in five. S&P Global Mobility found 51.6% of households returning to market in 2024 bought a make already in the garage, a broader measure. [Cox Automotive][cox] · [CarMax][carmax] · [Wards on CarMax][wards] · [S&P via Kelley Blue Book][kbb]

**Implementation.** `population.loyal_traits` decides what a buyer will not give up: an electric drivetrain, the make, the body style, each with its own chance for a new and for a used car (`REPLACEMENT_LOYALTY`, TUNED to those shares). The sampler then draws only among cars that fit. Everyone else chooses as before and sometimes lands on the same make by chance.

### 3. Give each kind of crash its own hours

**Evidence.** One hourly profile served every crash. 17.1% of single-car crashes and 17.7% of crashes between cars fell between 9 PM and 5 AM, and drivers under 30 were out at night no more than those over 55. In the city's records 31% of single-car crashes fall in those hours, against 15% of crashes between cars that name an at-fault driver, and the young crash at night far more often than the old.

**Implementation.** `scripts/build_calendar_reference.py` now writes a weekday-by-hour profile for each kind of crash (`reference/hour_of_day.csv`: between cars, at fault, single car, struck while parked) and an hourly tilt for the driver's sex and age (`reference/crash_hour_by_driver.csv`). `refdata.Calendar.loss_hour` combines them. A crash that ended in a DUI conviction is three times likelier between 9 PM and 5 AM: NHTSA finds drivers in fatal crashes about three times as often impaired at night as by day. [NHTSA][nhtsa]

### 4. Let crashes bring tickets

**Evidence.** Violations and claims were drawn apart, so no conviction was ever dated the day of a crash, even one the police wrote up. Every conviction for leaving the scene of an accident (177 / 185) had no accident.

**Implementation.**
- `CRASH_TICKET`: when the police report an at-fault crash, the driver is cited 32% of the time, the share a New Jersey study found among drivers with a contributing action. Half of the citations become a conviction (ASSUMED), because Illinois courts often give a first offender supervision, which is not a conviction. [New Jersey study][nj] · [Court supervision][supervision]
- The offense follows the driver actions Chicago's police recorded for that kind of crash (`CRASH_TICKET_MINOR_MIX`). The major share and mix are ASSUMED.
- "Leaving the scene" comes only from a crash. Accidents on a prior carrier's record can carry a ticket as well.
- The rates of violations from ordinary stops were lowered to make room, so the total stays close to what it was.

### 5. Make households look like households

**Evidence.**
- **Couples.** Husbands and wives were the same age on average, with as many wives three or more years older as husbands (19.5% each). Pew finds husbands 2.2 years older, 40% of them by three years or more and 10% of wives. 2.9% of couples were of one sex, against 1.3% of married couples in 2023. [Pew, ages][pew-age] · [Pew, same-sex couples][pew-same]
- **Widows.** Among unmarried drivers of 65 and over, 26.4% of women and 28.0% of men were widowed. In the Census tables for the seven counties, women that age are far more often widowed than men.
- **Children.** 270 / 278 pairs of siblings were born 1 to 269 days apart, which is not possible.
- **Licenses.** One first license in seven was issued on a Sunday, when the state's offices are closed.
- **Other adults.** 0.3% of other adults on a policy shared the policyholder's surname, so there were almost no parents, siblings or grown children.

**Implementation.** `population.draw_spouse` (age gap and sex), `unmarried_status` (never married, divorced or widowed by sex and age, from ACS table B12002 for the seven counties), `space_siblings` and `clear_of_siblings` (nine or ten months apart at least, or twins), `licence_office_day` (a closed day moves to another day of the week before) and `OTHER_ADULT_FAMILY_P` (30% of other adults on an unmarried person's policy are family, ASSUMED). Mortality now differs by sex (`MORTALITY_BY_SEX`, giving life expectancies at 65 that match the CDC's within a month or so), so widows also outnumber widowers among policies that change during the extract. [CDC life expectancy][nchs]

### 6. Let habits go with age, and offices keep hours

**Evidence.** The way customers paid had nothing to do with age: checks were 16.8% of undrafted payments under 45 and 17.5% at 65 and over. So was the choice of paper. 8,476 of 27,006 agency payments (31%) were posted on days agencies are closed. Quotes were spread evenly from 0 to 14 days before cover was to start, though most people shop when they need it.

**Implementation.** `CHECK_BY_AGE` makes checks commoner among older customers, after the Atlanta Fed's survey of consumer payments. `PAPERLESS_BY_AGE` does the same for paper, with two points more households going paperless each year. No public figure for insurers was found, so both of those are ASSUMED. Payments through an agency and checks post on business days. A quote's lead time falls off with `QUOTE_LEAD_DECAY_DAYS` (ASSUMED). [Atlanta Fed][atlanta]

### 7. Give the other driver a home of their own, and some crashes a third car

**Evidence.** Claimants took the insured car's ZIP code: 90.6% of the people in the other car lived where the insured did. The rest were people on a second claim. No accident ever damaged two other cars, though 6.5% of Chicago's crashes between moving cars involve three or more.

**Implementation.**
- `payments.claimant_homes` draws how far away the other driver lives from the distances between the homes of the two drivers in Chicago's crashes of 2023 and 2024 (`CLAIMANT_HOME_MILES`: 14.7% in the same ZIP code, half within 4.6 miles, one in ten beyond 16.8). The distance is stretched where people live farther apart (ASSUMED). It then picks a ZIP code of the seven counties at that distance, by population. A second person hurt in the crash usually shares the first one's ZIP code.
- `THIRD_CAR_P`: a second damaged car adds a second `PD` feature with `claimant_number` 2 and an owner of its own. Both cars share the policy's property damage limit for the accident. The rating plan and the answer key's expected losses count the third car.

### 8. Four faults the rebuilds turned up

- **An underinsured motorist reserve that knew the tender** (`claims._reserve_history`, seed 101 of an interim build). One estimate reached the policy's limit net of the other insurer's payment before that insurer had tendered it. An underinsured estimate now starts to firm up only once the tender is in.
- **A price level set by luck** (`rating.fit`). The plan's base rates come from three simulated years of claims, so chance decided whether the whole book was priced high or low, in every year of the extract. Over ten seeds that experience runs 0.965 to 1.010 times its true cost (0.986 to 1.021 on the code at `b189d01`), with no bias either way. The default seed of an interim build drew 0.967, and its expected loss ratios came out 3 points above the industry path that `TARGET_LOSS_RATIO` is tuned to. Coverages are still priced against each other on the experience. All of them are now balanced together so that the plan meets its target.
- **A validator check that fails by chance** (`validate.calendar_year_loss_ratios`). It asked the calendar-year loss ratio to improve by at least 8 points from 2023 to 2025. In a book this size a year's actual loss ratio lands about 3 points either side of its expected one (32 years over eight builds), so a two-year change moves by about 4. The improvement averaged 10 points and ran from 6.3 to 15.8. The floor is now 4 points (`HARDENING_POINTS`). Illinois improved 12.7. The bands on each year's expected loss ratio, which hold the level, are unchanged.
- **A second check that fails by chance** (`validate`, the underinsured motorist reserve check). It allowed no reserve to stand at the policy's limit less the other insurer's payment before the tender. Estimates are rounded to $50, so one row in about 700 lands there by coincidence: 1 of 720 over the six builds, on seed 42. A book with 50 or more rows before the tender may now have one. The leak this check was written for put six features there in two books, and would still fail it. `TenderReserveTest` tests the reserve itself, whatever the book.

## Build and regression evidence

Built with Python 3.13, NumPy 2.5.3 and pandas 3.0.5 over January 1, 2022 through December 31, 2026. Two default builds from the final tree produced byte-identical output. The "after" columns are the final tree, with every finding above fixed.

| Measure | Default seed `20250101`, before | Default, after | Seed `101`, before | Seed `101`, after |
| --- | ---: | ---: | ---: | ---: |
| Policies | 43,368 | 43,368 | 43,368 | 43,368 |
| Policy terms | 196,863 | 197,683 | 197,650 | 197,895 |
| Drivers | 77,520 | 77,427 | 77,453 | 77,306 |
| Exposure rows | 454,467 | 454,720 | 454,983 | 452,949 |
| Claims including roadside | 30,484 | 30,288 | 30,340 | 30,264 |
| Claim features | 48,548 | 48,336 | 48,229 | 48,257 |
| Claim payments | 70,951 | 70,790 | 70,418 | 70,191 |
| Reserve transactions | 128,476 | 127,183 | 127,164 | 126,465 |
| Claimants | 8,676 | 8,916 | 8,615 | 8,725 |
| Driver incidents | 40,817 | 40,917 | 41,031 | 39,977 |
| Billing invoices | 850,998 | 851,162 | 860,673 | 860,901 |
| GL journal lines | 8,138 | 8,137 | 8,119 | 8,144 |
| Claims staff | 40 | 37 | 38 | 38 |
| Overall accident-year loss ratio | 70.9% | 69.5% | 69.0% | 70.9% |
| Non-catastrophe incurred against expected | 1.005 | 0.979 | 0.999 | 1.010 |
| Content hash | `7f011f7bf5138135` | `f35a5d08733316f0` | `41207358b938e26e` | `599f3059884b50d7` |
| Operating-table hash | `9fad773c6d8a5e45` | `804f5141cf66fb49` | `12e44b16121231e6` | `e2fd4ed77d478c76` |
| Answer-key hash | `7486e645beac5890` | `d4497a192978930f` | `08d5917c142423e0` | `c202a87eb2762acc` |
| Validator | 438 passed, 0 warnings | 454 passed, 0 warnings | 438 passed, 0 warnings | 454 passed, 0 warnings |

The "before" validator counts are those recorded in [realism-audit-4920d6b.md](realism-audit-4920d6b.md) for the same content hashes. Seeds 7, 23 and 42 pass all 454 checks too. Seed 11 passes 453 and misses one calibration band by 0.01: comprehensive severity is 1.16 times national, where the band ends at 1.15. The six seeds average 1.07 and the five measured before this audit averaged 1.07 as well, so nothing here moved it. The band stays as it is, and a sound build will go past it now and then.

The unit tests for this audit are `tests/test_audit_b189d01.py` (24 tests, with negative controls for the validator's new checks). The whole suite finished with 471 passed, 1 skipped (it needs `pyarrow`) and 0 failed. These existing tests changed:

- `test_generator`: the check that tells uninsured from underinsured claims now reads two of the test books, because one book holds only one or two underinsured claims and the only one was still pending. The retained-wreck fixture asks for a renewal that was taken as offered, since a renewal the customer changes is rated on the renewal date by a documented rule, and for one early enough to leave room for a late report. Two seeds were added to its list, as such a renewal turns up in about one small book in ten.
- `test_audit_v1118_ledger`: the corrupted capital contribution goes to a company that received one in the test book, not always to company 3.
- `test_audit_v1118_renewals`: payments through an agency leave its check of late payments in full, as they now wait for the next business day.
- `test_audit_a43648e`, `test_audit_v1117` and `test_audit_v1118_transfers`: their hand-made policies now carry the named insured's age, which paperless billing depends on.

What moves besides the findings: property damage costs about 5% more per car-year (the second damaged car), which the rates include. Every draw that depends on a driver or a car is reshuffled, so single policies and claims differ from the last build's even where nothing about them was wrong. The tables of [benchmarks.md](benchmarks.md) sections 2 to 4 are regenerated from these builds.

## What is still simpler than life

[limitations.md](limitations.md) lists these under "People and their cars":

- Drivers in crashes stand in for all drivers, and the driver of a car may not be its owner. The city stands in for the suburbs.
- Luxury cars run a little above the city's share among middle-aged drivers, because income tilts the choice as well.
- Pickups are commoner here than in the city, for men (11.9% against 9.3%) and women (2.3% against 1.7%) alike. They were before this audit, too: the book reaches into the suburbs, where pickups are commoner (`config.py`).
- Loyalty does not vary by brand.
- Which share of citations ends in a conviction, how many crash tickets are for major offenses, how paperless billing goes with age, how far apart suburban drivers live, and how early people shop are ASSUMED. No public figure on the same terms was found.
- A claim still has no place of loss, and a crash never damages more than two other cars.

[commit]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/commit/b189d01
[chi-people]: https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d
[chi-vehicles]: https://data.cityofchicago.org/Transportation/Traffic-Crashes-Vehicles/68nd-jvt3
[cox]: https://www.coxautoinc.com/wp-content/uploads/2017/08/15-q4-178-re-purchaserWhitePaper-v8.pdf
[carmax]: https://carmax.com/articles/car-brands-with-most-loyal-owners-2024
[wards]: https://www.wardsauto.com/dealers/carmax-study-ranks-levels-automotive-loyalty
[kbb]: https://www.kbb.com/car-news/tesla-has-the-most-loyal-owners-study-finds
[nhtsa]: https://crashstats.nhtsa.dot.gov/Api/Public/Publication/813450
[nj]: https://pubmed.ncbi.nlm.nih.gov/24398139/
[supervision]: https://www.cookcountycourtil.gov/division/traffic-section/court-supervision
[pew-age]: https://www.pewresearch.org/short-reads/2024/08/15/a-growing-share-of-us-husbands-and-wives-are-roughly-the-same-age/
[pew-same]: https://www.pewresearch.org/social-trends/2025/06/12/rising-number-of-u-s-households-are-headed-by-married-same-sex-couples/
[nchs]: https://www.cdc.gov/nchs/products/databriefs/db548.htm
[atlanta]: https://www.atlantafed.org/research-and-data/publications/policy-hub-macroblog/2026/10/08/surveying-consumers-use-of-personal-checks
