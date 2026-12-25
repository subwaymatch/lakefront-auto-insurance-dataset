# Benchmarks: what the data is compared with, and how far to trust each comparison

Every figure the generator is held to or compared with, where it comes from, what it counts, and whether the
generator was tuned to it or it was held out. Then how much each figure moves from seed to seed, a few tail and
joint diagnostics, and how the case reserves ran off. The figures in sections 2 to 4 are from five builds at the
default size (43,368 policies ever written; seeds 20250101, 7, 11, 23 and 42) and can be reproduced with:

```bash
python scripts/seed_spread.py --work /tmp/seeds --markdown
python scripts/reserve_diagnostics.py /tmp/seeds/seed_* --markdown
```

**Tuned** means a generator parameter was chosen so the book lands on the figure, so agreement is by
construction and is not evidence of realism. **Checked** means the figure was not used to set any parameter;
agreement is (weak) evidence. **Diagnostic** means there is no band: the figure is reported, with an outside
value where one is published on comparable terms. **Assumed** means the band is a judgment with no single
published source. None of the sources is a Chicago or a single-carrier figure, and the book is one metropolitan
area, so even a checked figure only says the data is in a plausible range.

## 1. The benchmark sheet

| Figure | Source, year | Geography | Units and inclusion rules | Band (validate.py) | Use |
|---|---|---|---|---|---|
| Claim frequency and severity: bodily injury, property damage, collision, comprehensive | Triple-I, "Private Passenger Auto Insurance Losses, 2015-2024" (source: ISO, a Verisk business); 2022-2024 | US, less Massachusetts, most no-fault states (BI) and Michigan and New Jersey (PD) | Paid claims per 100 earned car-years and paid per claim, calendar year, all limits combined. BI and PD severity include loss adjustment expense; collision and comprehensive at a $500 deductible, comprehensive without wind and water and with glass. Salvage and subrogation taken off physical damage (an ASSUMED reading: the table does not say). Counting rules (per claimant or per accident) unpublished | Tuning bands on the whole book; like for like, frequency 0.85 to 1.45 and severity 0.85 to 1.15 times national | Tuned (peril rates, severity medians and trend) |
| Loss ratio by accident year | APCIA (2022) and S&P Global (2023-2025), US private auto; Illinois Department of Insurance market share reports | US and Illinois | Incurred losses without LAE over earned premium, direct; catastrophes included. Compared with the answer key's expected loss ratio plus the year's catastrophes, so claim luck is left out | About 5 points either side of the US and Illinois figures | Tuned (target loss ratio, rate changes) |
| Calendar-year direct pure loss ratio by line | Illinois Department of Insurance Property & Casualty Market Share Reports (2022-2025) | Illinois statewide and mid-sized Illinois peer carriers | Statutory calendar-year direct incurred losses (paid net of recoveries + change in case and bulk reserves, excl. LAE) over direct earned premium, split into Liability and Physical Damage and tied to `gl_journal` | Exact `$0.00` tie-out to `gl_journal`; 2023→2025 improvement `>= 4pt` (Illinois: 12.7pt; a sound book ranges from 6 to 16 by seed; peer ranges displayed without forcing Lakefront to match statewide average) | Checked / diagnostic (`validate.calendar_year_loss_ratios`) |
| Actual against expected loss ratio by accident year | The answer key | This book | Actual incurred loss ratio without catastrophes over its expected one | 0.85 to 1.15 | Checked (consistency of the simulation, not realism) |
| Average premium per insured car-year: liability, collision, comprehensive | NAIC Auto Insurance Database, average premium supplement, 2024 edition; 2022-2024 | Illinois | Written premium per written car-year of each coverage | 0.90 to 1.30 (liability), 0.80 to 1.20 (collision), 0.75 to 1.20 (comprehensive) | Checked: premiums follow from the losses and the target loss ratio, not from these |
| Collision and comprehensive take-up | NAIC Auto Insurance Database, 2023 | Illinois | Cars with the coverage per liability car-year: 82.6% and 87.5% | ±4 points | Tuned (`FULL_COVERAGE`, `P_COMP_ONLY`) |
| Annualized policy retention | none | - | Ended terms lost to cancellation or non-renewal, annualized | 78% to 90% | Assumed |
| Drivers with no violation, no at-fault accident in 3 years | none | - | Share of drivers on the policy | 78% to 90%; 86% to 95% | Assumed |
| New business expected loss ratio above renewals | Wu and Lin, CAS E-Forum, Winter 2009 (13 points across 25 books) | US | Expected (answer key) loss ratio, points | 5 to 16 | Tuned (new-customer effect) |
| Terms with a claim lost more often than terms without | Lledó and Pavía, real portfolio (1.45 times; docs/real_data_comparison.md) | Spain | Policies lost per year, ratio | 1.20 to 1.70 | Tuned (claim effect on renewal) |
| Crashes on Thursdays and Fridays against Sundays and Mondays | City of Chicago Traffic Crashes (about 1.16) | Chicago | Crash claims by weekday | 1.05 to 1.28 | Tuned (loss days are drawn from the real crash days) |
| Quotes in February to April against October to December; conversion after a rate increase; company share of non-renewals; renewal of exclusive-agent customers above direct; agency spread of expected loss ratio; whole-dollar injury settlements; first month's exposure | none | - | See validate.py | See section 2 | Assumed |
| Claims closed without payment | Wall Street Journal analysis of insurer filings with the NAIC, 2025 | US | Share of closed claims: about 45% of liability and medical, just under 25% of collision and comprehensive | none | Tuned, then diagnostic (section 3) |
| Total-loss share; value and age of total losses | CCC Intelligent Solutions, Crash Course 2025 and 2026 | US | Paid first-party COLL+COMP (excl. glass) vs CCC all appraisals (22.1% in 2024, 22.8% in 2025; 45.3% on age 13+; 72% of TLs on age 7+; avg ACV $13,400–$13,700) | 2024–25 paid COLL+COMP (excl. glass) 19%–28%; age 13+ 34%–52%; monotonic rise by age band | Tuned (`REPAIR_AGE_*`, `REPAIR_VALUE_*`, `TOTAL_LOSS_THRESHOLD_*`) |
| Average age of cars | S&P Global Mobility: 12.6 years (2024), 12.8 (2025) | US light vehicles in operation | Registered vehicles, not insured ones | none | Held out (section 3); the fleet is tuned to Chicago crash records instead |
| Vehicle ages in force | City of Chicago Traffic Crashes - Vehicles, 2021-2025 | Chicago | Personal vehicles in crashes: mean age 8.9 to 9.8 years, 41% to 48% ten or more years old | none | Tuned (`FLEET_AGE`) |
| Roadside calls in the cold | AAA Mid-Atlantic (about 3,200 calls on a frigid Monday against 1,325, 55% for batteries against about 25%); AAA Michigan (+157% in a deep freeze); AAA Northeast, Connecticut (+50% in a cold week, 37% batteries) | US Mid-Atlantic, Michigan, Connecticut | Calls a day relative to a mild day; battery share of dispatched calls | December to February at least 1.15 times June to August a day; jump-starts at least 35% of calls on days with a low of 10F or less, at most 25% on days of 40F or more | Anchored (`ROADSIDE_COLD`: 2.4 times the calls, 55% batteries, at -10F) |
| What a roadside call costs | State Farm, out-of-pocket ranges for a call without coverage: a jump-start or a flat tire $50 to $100, a lockout $50 to $150, fuel delivery about $50 to $70 plus the fuel | US | Paid per dispatched call by service, within the $100 towing and labor limit | tows paid more on average than every other service; more than half of tows and under a quarter of other calls paid the full limit | Anchored (`ROADSIDE_SERVICE_COST`; a tow is `TOW_COST`) |
| The Kia/Hyundai theft wave | City of Chicago's suit against the makers (41% of 2022's thefts from 7% of the city's vehicles; over half of 2023's); CBS Chicago (2024's about half 2023's); HLDI Bulletin 38(28) (about twice other makes' whole-car theft rate in 2021) | Chicago; US | Exposed cars' whole-car thefts per 1,000 comprehensive car-years against other cars' | none | Anchored (`KIA_HYUNDAI_THEFT`; attempts at 30% of the excess, assumed) |
| Good students | NCES High School Transcript Study, 2019 (the average graduate's GPA is 3.11, a B) | US | Good-student share of under-25 car-years | none | Anchored loosely (`GOOD_STUDENT_GRADES_P`) |
| Storm and water claims on stormy and rainy days | NOAA GHCN-Daily, Chicago O'Hare (thunder, hail, gusts, rain) | O'Hare | Share of April to September `WEATHER` claims on stormy days; share of `FLOOD` claims on days of half an inch of rain or more | at least twice the stormy days' share; at least 40% | Assumed (`WEATHER_DAY`, `FLOOD_DAY`) |
| Crash and theft days after the city's counts end | City of Chicago crash and theft counts against NOAA O'Hare weather, 2021 to September 2026 (2,099 days) | Chicago | Log of the day's index on weekday, holiday, snow, rain and cold | none | Tuned (`DAILY_WEATHER_EFFECT`; crash R² 0.269 to 0.304, theft 0.060 to 0.096) |
| Where law firms, appraisers and salvage auctions are | Illinois Supreme Court Rule 707 (an out-of-state lawyer appears only in a given proceeding, with Illinois counsel) | Seven counties | Vendor ZIP codes | every such vendor in a seven-county ZIP code | Anchored rule (`AREA_REACH_MILES`, `DOWNTOWN_SHARE` assumed) |
| Two cars of a household in one storm | none | - | Storms that damage a car of a household with two or more covered cars: share damaging another there | 15% to 45% | Assumed (`STORM_CAR_P`) |
| When households move and marry | Census Bureau, SIPP 2009 (Midwestern movers: 20.1% in winter, 23.1%, 31.0%, 25.8%); CDC, marriages by month | US Midwest; US | Address changes in June to August and in December to February; spouses added in June to October | see validate.py | Anchored (`HOUSEHOLD_CALENDAR`; days of the week assumed) |
| When cars are bought | 625 ILCS 5/5-106 (no dealer sales on Sunday); BEA and Census monthly sales, by FRED | Illinois; US | Cars bought, and loans begun, on a Sunday or major holiday | at most 4%; at most 1% | Anchored rule; Saturday's share assumed |
| Deductibles and limits under a loan or lease | State Farm, Progressive, ValuePenguin (deductible of $1,000 at most; 100/300 on most leases) | US | Rows of financed or leased cars over the first, of leased ones under the second (Toyota and Lexus apart) | none | Anchored rule (`LENDER_MAX_DEDUCTIBLE`, `LESSOR_MIN_LIMITS`) |
| Loan rates | Experian, State of the Automotive Finance Market, 2020 to 2026; Federal Reserve G.19, by FRED, before | US | Average rate of loans begun in 2023 and 2024 less 2021 and 2022: newer cars; used cars | 0.6 to 3.2 points; 1.2 to 3.6 points | Anchored (`LOAN_APR_AVERAGE`) |
| Catalytic converter thefts | HLDI, claims on 2004-09 Priuses, 2016 to 2020; State Farm, Illinois claims by year, 2021 to 2024 | US; Illinois | Parts thefts per 1,000 covered cars, hybrids of before 2016 against other cars | more than 1.5 times | Anchored by car and year; converters' share of parts thefts assumed (`CONVERTER`) |
| Pedestrians and cyclists struck | City of Chicago Traffic Crashes, 2021 to 2025 (4.3% of crashes); IDOT county summaries, 2023 (Cook 3.3%, DuPage 1.6%) | Chicago; two counties | Share of at-fault crashes, which leaves out hit-and-runs and the walker's own fault | about 0.5% to 2.5% | Tuned (`PEDESTRIAN`) |
| Length of a rental | Enterprise, Length of Rental reports, Q2 2021 to Q4 2025 (Illinois: 11.5 days in Q2 2021, 16.8 in Q4 2022, 14.6 in Q4 2025) | Illinois; US | Average rental bill of 2022 and 2023 against 2024 and 2025 | higher | Anchored (`RENTAL_DAYS`, `RENTAL_DAYS_INDEX`) |
| Towing, injury and police reports in one crash | City of Chicago Traffic Crashes, January to June 2024 (33,632 crashes of two moving cars: someone in the other car hurt in 25.5% of those with a tow, 6.3% of the rest) | Chicago | At-fault crashes between cars with towing cover: injury paid after a tow against without one; written-off and repaired cars towed; police reports after a tow less without one | 2 to 5 times; at least 62% and at most 45%; at least 8 points | Tow and injury anchored (`CRASH_SEVERITY_CORR`); the rest assumed |
| Injuries by time of day | City of Chicago Traffic Crashes, 2021 to 2025 (someone hurt in 22.3% of crashes between moving cars from 10 PM to 5 AM, 14.2% of the rest) | Chicago | Odds that a crash with an injury paid came at night against the others' | 1.10 to 2.6 | Anchored (`INJURY_NIGHT_FACTOR`) |
| Who is convicted of what | FBI, Crime in the United States 2019, tables 38 to 40 (men 74% of arrests for driving under the influence); City of Chicago Traffic Crashes - People, 2021 to 2025 | US; Chicago | DUIs: men's share; Friday to Sunday; speeding's share of tickets under 25 against 65 and over | 62% to 80%; 50% to 65%; at least 1.3 times | Anchored (`DUI_BY_AGE`, `DUI_WEEKDAY`, `reference/offense_by_driver.csv`) |
| Phone use and night driving by age | NHTSA, Driver Electronic Device Use in 2023 (7.7% of drivers of 16 to 24 handling a device, 2.8% of 25 to 69, 0.6% of 70 and over); hours of Chicago's crashes | US; Chicago | Telematics scores of drivers of 65 and over against 35 to 49 | at most 0.65 and 0.75 times | Anchored by age; the spread within an age assumed (`telematics.by_driver`) |
| Injury suits and settlements before the deadline | 735 ILCS 5/13-202 (two years) | Illinois | Bodily injury claims first settled after two years with no suit; suits filed in the last six months | none; 5% to 45% | Anchored rule; the share of late suits assumed (`DEADLINE_SUIT_P`) |
| Letters that explain a delay | 50 Ill. Adm. Code 919.80(b)(2) (40 days) | Illinois | Claims for the insured's own car unresolved after 40 days with a letter | a rule the validator checks | Anchored rule (`DELAY_LETTER_DAYS`) |
| Claim report lags | CAS Loss Simulation Model Working Party (one insurer, 1996-2005) | US | Bodily injury report lags | none | Tuned |
| Attorney involvement | Insurance Research Council, 2026 | US | 57% of BI claimants in 2022 | none | Tuned |
| Miles driven per vehicle | FHWA Highway Statistics, Table VM-1: 11,026 miles in 2023, 10,812 in 2024 | US light-duty vehicles | True miles per car-year (answer key); a metropolitan book runs below the nation | 9,000 to 11,500 | Anchored |
| Age when first licensed | FHWA Highway Statistics, Table DL-20: 26%, 44% and 60% of 16-, 17- and 18-year-olds hold a license | US | Drivers 25 and over first licensed before 17; at 21 or later | 22% to 45%; 8% to 30% | Anchored (the adult tail is assumed) |
| Tax and fees on a total loss | 215 ILCS 5/154.9; 50 Ill. Adm. Code 919.80 | Illinois | Sales tax and title and transfer fees reimbursed when the insured replaces the car within 30 days of the settlement | a rule the validator checks | Anchored rule; the tax rates and fees are assumed |
| Unclaimed property | 765 ILCS 1026/15-201, 15-403, 15-501, 15-603 | Illinois | A check outstanding three years by June 30 is reported and remitted before November 1; notice to an owner of $50 or more 60 days to a year before | a rule the validator checks | Anchored |
| Premium tax and motor vehicle assessments | 215 ILCS 5/409 (Form PRT1); 20 ILCS 4005/8(d) and 8.6 | Illinois | 0.5% privilege tax (quarterly installments Apr/Jun/Sep/Dec + Mar 15 true-up when prior-year tax >= $5,000) plus $1 theft prevention fee and $4 motor vehicle insurance assessment per earned physical-damage car-year, reconciled to earned PD exposure and paid by Mar 31 | rules the validator checks | Anchored |
| Adjustment expenses | Texas Department of Insurance, Insurance Expense Exhibit compilations, 2022-2024 (about 74% of US premium); NAIC profitability report, 2024 | US and Illinois | Loss adjustment expense over earned premium, private passenger auto: 10.2%, 9.7%, 8.7% (Illinois 7.9% in 2024) | 8% to 16% a calendar year (the floor lies below the published 8.7% and near Illinois' 7.9%) | Tuned (`payments.CASELOAD`, the claims department's size; its pay is anchored to BLS OEWS 2023, Chicago) |
| Net premium written to surplus | NAIC IRIS ratio 2 (unusual at 300% or more); regional groups 0.6x to 1.2x in 2025 | US | Each company's latest twelve months of net premium written over its surplus | at most 3.0 at a quarter end once the contributions it calls for are paid | Anchored rule (`ledger.CAPITAL_THRESHOLD`) |
| New cars among cars bought | Cox Automotive, 2024 retail sales: 13.1 million new, 37.4 million used | US | Cars bought during a policy with delivery miles | 20% to 35% | Tuned (`NEW_PURCHASE`) |
| Latest model years in force | S&P Global Mobility vehicles in operation (each recent model year about 5%) | US | Share of cars in force of each of the two latest full model years | 4% to 7% | Tuned (`FLEET_AGE`) |
| Cars replacing a returned lease | S&P Global Mobility lease loyalty; Experian, State of the Automotive Finance Market | US | Replacements of handed-back leases: bought new, leased | 80% to 100%; 40% to 70% | Assumed (`LEASE_RETURN_REPLACEMENT`) |
| Trip length and miles driven | FHWA National Household Travel Survey 2017 | US | Correlation of log trip length with log annualized miles; 99th percentile of trips a day | 0.40 to 1.00; 2 to 8 | Anchored level, assumed shape (`telematics.TRIP_LENGTH`) |
| Written premium on the effective date | Statutory accounting, SSAP No. 53 | US | A renewal is written, booked and first billed on the day it takes effect | a rule the validator checks | Anchored rule |
| Notice of a transfer between the group's companies | 215 ILCS 5/143.11b; Illinois Department of Insurance review checklist, 2025 | Illinois | At least 60 days before the renewal date | a rule the validator checks | Anchored rule |

## 2. How much the validator's figures move between seeds

| figure | mean | range | band | seeds inside |
|---|--:|--:|--:|--:|
| share of quotes revised before the customer decided | 28.7% | 28.5% to 28.8% | 26.0% to 33.0% | 5 of 5 |
| share of quotes declined by underwriting | 4.5% | 4.4% to 4.7% | 2.5% to 6.0% | 5 of 5 |
| licensed before 17 | 31.6% | 31.5% to 31.8% | 22.0% to 45.0% | 5 of 5 |
| licensed at 21 or later | 19.7% | 19.5% to 19.9% | 8.0% to 30.0% | 5 of 5 |
| mean true annual mileage | 9,662 | 9,590 to 9,698 | 9,000 to 11,500 | 5 of 5 |
| non-payment cancellations of renewals switched from paid in full to a monthly plan, against that plan's rate on terms already on it (those who paid in full are steadier payers, so below 1) | 0.42 | 0.12 to 0.58 | 0.10 to 2.00 | 5 of 5 |
| conversion of quotes offered to prospects with no prior insurance and a low score, against the rest's (underwriting declines do not empty its quotes not taken) | 0.94 | 0.88 to 0.98 | 0.40 to 1.40 | 5 of 5 |
| lae_ratio_2022 | 11.5% | 11.3% to 11.6% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2023 | 11.3% | 10.8% to 11.7% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2024 | 10.1% | 9.8% to 10.6% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2025 | 9.6% | 9.1% to 9.9% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2026 | 9.5% | 8.9% to 9.9% | 8.0% to 16.0% | 5 of 5 |
| share of the cars bought while insured here during the extract that were bought new | 26.5% | 26.2% to 26.8% | 20.0% to 35.0% | 5 of 5 |
| lowest share of the two latest full model years | 5.6% | 5.4% to 5.7% | 4.0% to 7.0% | 5 of 5 |
| highest share of car-years in a year of one of its two latest full model years | 5.8% | 5.8% to 5.9% | 4.0% to 7.0% | 5 of 5 |
| lowest mean age of the cars in force | 9.31 | 9.28 to 9.34 | 8.90 to 9.80 | 5 of 5 |
| highest mean age of the cars in force in a year (year less model year) | 9.47 | 9.43 to 9.50 | 8.90 to 9.80 | 5 of 5 |
| lowest share of car-years ten or more model years old in a year | 43.5% | 43.2% to 43.8% | 41.0% to 48.0% | 5 of 5 |
| highest share of car-years ten or more model years old in a year | 44.5% | 44.3% to 44.6% | 41.0% to 48.0% | 5 of 5 |
| change in the share of car-years on a lease | -0.14 | -0.36 to -0.07 | -0.50 to 0.30 | 5 of 5 |
| share of the cars replacing a leased car bought new | 84.2% | 83.5% to 85.2% | 80.0% to 100.0% | 5 of 5 |
| share of the cars replacing a leased car that were leased | 45.5% | 43.8% to 46.9% | 40.0% to 70.0% | 5 of 5 |
| correlation of log trip length with log annual miles | 0.85 | 0.85 to 0.85 | 0.40 to 1.00 | 5 of 5 |
| 99th percentile of trips a day in a scored period | 5.02 | 4.99 to 5.04 | 2.00 to 8.00 | 5 of 5 |
| share of new policies' cars bought new | 3.4% | 3.3% to 3.5% | 1.0% to 8.0% | 5 of 5 |
| ev_in_force_2025 | 1.6% | 1.5% to 1.7% | 1.0% to 2.6% | 5 of 5 |
| ev_model_year_2026 | 5.2% | 4.6% to 5.8% | 2.0% to 8.0% | 5 of 5 |
| reinstated share of non-payment cancellations | 21.5% | 20.5% to 22.3% | 12.0% to 35.0% | 5 of 5 |
| coverage changes per 100 policy-years | 4.15 | 4.11 to 4.21 | 3.00 to 6.50 | 5 of 5 |
| median age at retirement | 64.00 | 64.00 to 64.00 | 58.00 to 69.00 | 5 of 5 |
| payment plan changes at renewal | 2.4% | 2.4% to 2.5% | 1.0% to 4.5% | 5 of 5 |
| company changes at renewal | 3.0% | 2.9% to 3.0% | 1.0% to 5.0% | 5 of 5 |
| score reordered at renewal | 28.1% | 28.0% to 28.3% | 15.0% to 45.0% | 5 of 5 |
| roadside assistance claims a year per 100 cars with towing and labor cover (assumed: about 8) | 7.90 | 7.77 to 8.03 | 6.50 to 9.50 | 5 of 5 |
| share of car-years without collision that carry uninsured motorist property damage (assumed: 35%) | 34.7% | 34.2% to 35.5% | 25.0% to 45.0% | 5 of 5 |
| share of policies that list an excluded driver (assumed: 2%) | 2.0% | 2.0% to 2.1% | 1.2% to 3.0% | 5 of 5 |
| share of policies mailed to another ZIP code than the garaging one | 2.9% | 2.8% to 3.0% | 1.5% to 4.5% | 5 of 5 |
| odometer miles per year of age | 8,066 | 8,043 to 8,082 | 6,000 to 11,000 | 5 of 5 |
| daily new-quote volume in the final 15 days vs the preceding 15 days (no extract-cutoff cliff) | 1.06 | 0.99 to 1.12 | 0.70 to 1.35 | 5 of 5 |
| 2024-2025 paid COLL/COMP (excl. glass) total-loss rate (CCC 2025 benchmark ~23% all appraisals) | 24.1% | 23.4% to 24.5% | 19.0% to 28.0% | 5 of 5 |
| 2024-2025 paid COLL/COMP (excl. glass) total-loss rate on vehicles aged 13+ (CCC 2025: 45.3%) | 42.3% | 40.0% to 43.3% | 34.0% to 52.0% | 5 of 5 |
| BI frequency per 100 car-years (tuning band) | 0.78 | 0.75 to 0.82 | 0.70 to 1.15 | 5 of 5 |
| BI average paid loss (tuning band) | 26,292 | 25,639 to 26,690 | 20,000 to 30,000 | 5 of 5 |
| PD frequency per 100 car-years (tuning band) | 2.92 | 2.88 to 2.97 | 2.40 to 3.40 | 5 of 5 |
| PD average paid loss (tuning band) | 6,780 | 6,551 to 6,986 | 5,800 to 7,400 | 5 of 5 |
| COLL frequency per 100 car-years (tuning band) | 5.35 | 5.31 to 5.41 | 4.00 to 6.20 | 5 of 5 |
| COLL average paid loss (tuning band) | 7,161 | 7,026 to 7,247 | 5,400 to 7,400 | 5 of 5 |
| COMP frequency per 100 car-years (tuning band) | 6.13 | 6.05 to 6.22 | 4.60 to 6.80 | 5 of 5 |
| COMP average paid loss (tuning band) | 2,985 | 2,943 to 3,041 | 2,200 to 3,400 | 5 of 5 |
| non-catastrophe incurred vs answer-key expected (all coverages) | 1.00 | 0.99 to 1.02 | 0.93 to 1.07 | 5 of 5 |
| BI frequency relative to national, like for like | 1.11 | 1.02 to 1.17 | 0.85 to 1.45 | 5 of 5 |
| BI severity relative to national, like for like | 1.00 | 0.98 to 1.02 | 0.85 to 1.15 | 5 of 5 |
| PD frequency relative to national, like for like | 1.18 | 1.17 to 1.21 | 0.85 to 1.45 | 5 of 5 |
| PD severity relative to national, like for like | 1.04 | 1.00 to 1.07 | 0.85 to 1.15 | 5 of 5 |
| COLL frequency relative to national, like for like | 1.31 | 1.27 to 1.35 | 0.85 to 1.45 | 5 of 5 |
| COLL severity relative to national, like for like | 0.98 | 0.96 to 0.99 | 0.85 to 1.15 | 5 of 5 |
| COMP frequency relative to national, like for like | 1.24 | 1.19 to 1.31 | 0.85 to 1.45 | 5 of 5 |
| COMP severity relative to national, like for like | 1.05 | 1.02 to 1.11 | 0.85 to 1.15 | 5 of 5 |
| liability premium per insured car-year relative to Illinois, 2022-2024 | 1.10 | 1.08 to 1.12 | 0.90 to 1.30 | 5 of 5 |
| collision premium per insured car-year relative to Illinois, 2022-2024 | 0.94 | 0.93 to 0.96 | 0.80 to 1.20 | 5 of 5 |
| comprehensive premium per insured car-year relative to Illinois, 2022-2024 | 0.97 | 0.95 to 1.00 | 0.75 to 1.20 | 5 of 5 |
| 2022 loss ratio excluding catastrophes relative to its expected | 1.03 | 0.99 to 1.08 | 0.85 to 1.15 | 5 of 5 |
| 2023 loss ratio excluding catastrophes relative to its expected | 1.00 | 0.96 to 1.02 | 0.85 to 1.15 | 5 of 5 |
| 2024 loss ratio excluding catastrophes relative to its expected | 1.02 | 1.00 to 1.06 | 0.85 to 1.15 | 5 of 5 |
| 2025 loss ratio excluding catastrophes relative to its expected | 0.99 | 0.94 to 1.05 | 0.85 to 1.15 | 5 of 5 |
| 2022 expected loss ratio (answer key) plus catastrophes vs industry | 80.3% | 79.7% to 80.7% | 74.0% to 85.0% | 5 of 5 |
| 2023 expected loss ratio (answer key) plus catastrophes vs industry | 77.0% | 76.5% to 77.4% | 68.0% to 80.0% | 5 of 5 |
| 2024 expected loss ratio (answer key) plus catastrophes vs industry | 66.8% | 66.2% to 67.4% | 59.0% to 70.0% | 5 of 5 |
| 2025 expected loss ratio (answer key) plus catastrophes vs industry | 63.7% | 63.5% to 64.0% | 55.0% to 67.0% | 5 of 5 |
| overall loss ratio | 71.0% | 69.7% to 72.7% | 62.0% to 76.0% | 5 of 5 |
| first month's exposure relative to the first year's average | 0.97 | 0.97 to 0.97 | 0.85 to 1.15 | 5 of 5 |
| share of drivers with no violation in 3 years | 87.8% | 87.6% to 88.0% | 78.0% to 90.0% | 5 of 5 |
| share of drivers with no at-fault accident in 3 years | 93.0% | 92.9% to 93.3% | 86.0% to 95.0% | 5 of 5 |
| annualized policy retention | 81.8% | 81.7% to 82.1% | 78.0% to 90.0% | 5 of 5 |
| new business expected loss ratio above renewals (points) | 8.34 | 7.91 to 8.92 | 5.00 to 16.00 | 5 of 5 |
| spread of expected loss ratio across agencies with 500+ car-years (90th less 10th percentile, points) | 14.33 | 13.06 to 15.81 | 6.00 to 25.00 | 5 of 5 |
| quotes in February to April relative to October to December | 1.19 | 1.18 to 1.20 | 1.08 to 1.40 | 5 of 5 |
| conversion after a rate increase relative to before it | 0.81 | 0.78 to 0.84 | 0.60 to 0.92 | 5 of 5 |
| terms with a claim end the policy more often than terms without (ratio) | 1.59 | 1.57 to 1.63 | 1.20 to 1.70 | 5 of 5 |
| share of non-renewals that are the company's decision | 4.7% | 4.4% to 5.0% | 3.0% to 15.0% | 5 of 5 |
| renewal rate of exclusive-agent customers above direct customers (points) | 4.22 | 3.72 to 4.88 | 1.00 to 8.00 | 5 of 5 |
| share of paid bodily injury settlements that are whole-dollar amounts | 86.6% | 85.7% to 87.6% | 75.0% to 95.0% | 5 of 5 |
| crashes on Thursdays and Fridays relative to Sundays and Mondays | 1.16 | 1.13 to 1.19 | 1.05 to 1.28 | 5 of 5 |

Every integrity check passes on every seed, and every calibration band holds on all five. Comprehensive severity, which
went past the top of its band on one seed before the audit of `d79ee54`, runs from 1.02 to 1.11 times national here. It
moves by about 0.04 between seeds, so a sound build can still pass 1.15 now and then. The overall loss ratio runs from
69.7% to 72.7% (mean 71.0%), and each full accident year lands between 0.94 and 1.08 times its expected loss ratio, which
is claim luck of the size the bands allow for. The calibration figures that matter most for analysis are the
frequencies, severities and loss ratios;
their spread across seeds is claim luck and the draw of the book at this size, and it is the yardstick for any
difference a case study finds between segments of one build.

## 3. Tail and joint diagnostics

| figure | mean | range | published | source |
|---|--:|--:|--:|--:|
| total-loss share, paid collision and comprehensive claims (glass apart) | 22.3% | 21.8% to 22.9% | 22.1% (2024), 22.8% (2025) | CCC Crash Course, US: all appraised vehicle claims |
| total-loss share, paid collision claims | 26.9% | 26.2% to 27.4% | - | no US figure for collision alone |
| total losses on cars 7+ model years old | 71.2% | 70.4% to 72.4% | 72% | CCC Crash Course, US, 2025 |
| average value of cars paid as total losses ($) | 13,153 | 12,832 to 13,351 | 13,400 to 13,700 | CCC Crash Course, US, 2024-25 (used in setting values) |
| closed liability and medical payments claims without payment | 42.2% | 41.7% to 42.7% | about 45% | WSJ analysis of NAIC filings, 2025 (tuned) |
| closed collision and comprehensive claims without payment | 16.0% | 15.7% to 16.5% | just under 25% | WSJ analysis of NAIC filings, 2025 (tuned) |
| closed collision claims without payment | 23.3% | 22.8% to 23.7% | - | (collision alone) |
| average age of insured cars in force, last full year (years) | 10.31 | 10.28 to 10.37 | 12.6 (2024), 12.8 (2025) | S&P Global Mobility, US light vehicles in operation |
| share of claim cost in the costliest 1% of risk rows with a claim | 19.6% | 19.1% to 20.0% | - | no US figure on these terms |
| coefficient of variation of claim cost per risk row with a claim | 2.59 | 2.53 to 2.66 | - | no US figure on these terms |
| bodily injury claimants paid the full per-person limit | 21.5% | 20.2% to 23.9% | - | no public US figure |
| bodily injury paid per claimant, median ($) | 18,058 | 17,000 to 19,289 | - | no public US figure |
| bodily injury paid per claimant, 90th percentile ($) | 55,704 | 50,000 to 60,000 | - | no public US figure |
| bodily injury paid per claimant, 99th percentile ($) | 124,500 | 109,050 to 152,675 | - | no public US figure |

What they show:

- **Total-loss decisions now track vehicle age and value closely.** After refining repair costs by vehicle age,
  actual cash value, and peril repair elasticity with a value-dependent total-loss threshold (audit of `f737a00`),
  paid collision and comprehensive claims (glass apart) in 2024–2025 are 23.4% total losses on the default build
  (22.8% on seed 101; 21.6%–21.8% across all years), versus 22.1%–22.8% of CCC's appraisals (which also include
  third-party property damage and unpaid appraisals, which are more often repairable). Cars seven or more model
  years old make up 67.2% of 2024–2025 total losses on default (71.0% on seed 101; 70.8%–72.0% all years) against
  CCC's 72%, cars 13+ years old total at 40.0% / 38.9% against CCC's 45.3%, and the average car written off is
  worth about $13,000 (CCC: $13,400 to $13,700).
- **The insured fleet is younger than all registered cars** (10.3 years against 12.6 to 12.8): the fleet is
  tuned to the cars in Chicago crashes, which are younger than the national stock, and insured cars are
  younger than registered ones, which include cars off the road.
- **Physical damage claims close without payment less often than the industry's** (about 16% of collision
  and comprehensive, against just under 25%; about 23% of collision alone). Comprehensive claims here are mostly glass,
  theft and hail, which are rarely denied. Liability and medical claims match (42% against about 45%).
- **The tail is thinner than a real book's.** The costliest 1% of risk rows with a claim carry about 20% of
  claim cost, and the coefficient of variation of cost per row is about 2.6. The Spanish portfolio in
  docs/real_data_comparison.md gives 24% and 4.4, but its limits and products differ, so it is not a target.
  One in five paid injury claimants is paid the full per-person limit, which reflects the many 25/50 policies
  in a Chicago book; there is no published US rate to compare with.

## 4. How the case reserves ran off

At each year-end from December 2021 to December 2025, every loss feature with a case reserve is followed to its
ultimate paid loss in the answer key. "Later paid / reserve" sums over the features (above 1.00, the reserves
were short); the percentiles are of single features; "within 2x" is the share whose later payments fell
between half and double their reserve. Ranges are across the five seeds.

| coverage | age | features | later paid / reserve | 10th pct | median | 90th pct | within 2x |
|---|---|--:|--:|--:|--:|--:|--:|
| BI | 0-3 months | 921 | 1.34 (1.18-1.48) | 0.00 (0.00-0.00) | 0.00 (0.00-0.00) | 4.15 (3.75-4.70) | 13% (13%-14%) |
| BI | 3-12 months | 992 | 1.14 (1.09-1.20) | 0.00 (0.00-0.00) | 0.87 (0.75-0.95) | 1.91 (1.87-2.01) | 48% (45%-51%) |
| BI | 1-2 years | 257 | 1.15 (1.11-1.19) | 0.00 (0.00-0.00) | 1.08 (1.06-1.11) | 1.67 (1.56-1.82) | 84% (82%-86%) |
| BI | over 2 years | 46 | 1.13 (1.10-1.15) | 0.66 (0.00-0.98) | 1.10 (1.08-1.15) | 1.46 (1.43-1.53) | 91% (88%-95%) |
| BI | all ages | 2,217 | 1.19 (1.16-1.21) | 0.00 (0.00-0.00) | 0.59 (0.43-0.71) | 2.29 (2.20-2.36) | 39% (37%-40%) |
| PD | 0-3 months | 441 | 1.17 (1.10-1.21) | 0.00 (0.00-0.00) | 0.91 (0.88-0.93) | 2.31 (2.15-2.50) | 55% (53%-57%) |
| PD | 3-12 months | 15 | 0.97 (0.90-1.02) | 0.58 (0.40-0.88) | 0.92 (0.83-1.00) | 1.20 (1.08-1.35) | 91% (82%-100%) |
| PD | all ages | 456 | 1.17 (1.10-1.21) | 0.00 (0.00-0.00) | 0.91 (0.88-0.94) | 2.26 (2.07-2.49) | 56% (54%-59%) |
| UM | 0-3 months | 52 | 2.03 (1.57-2.38) | 0.07 (0.00-0.14) | 1.11 (0.83-1.41) | 4.36 (3.64-5.68) | 36% (25%-45%) |
| UM | 3-12 months | 71 | 1.18 (1.12-1.24) | 0.57 (0.20-0.82) | 1.18 (1.13-1.25) | 2.09 (1.88-2.32) | 79% (73%-83%) |
| UM | 1-2 years | 24 | 1.23 (1.13-1.41) | 0.85 (0.77-0.98) | 1.23 (1.13-1.31) | 1.83 (1.68-2.00) | 93% (88%-96%) |
| UM | over 2 years | 5 | 1.30 (1.01-1.90) | 1.10 (0.72-1.74) | 1.33 (1.09-2.06) | 1.62 (1.31-2.38) | 86% (50%-100%) |
| UM | all ages | 153 | 1.35 (1.26-1.49) | 0.24 (0.19-0.36) | 1.18 (1.10-1.24) | 2.67 (2.35-3.17) | 67% (63%-70%) |
| MED | 0-3 months | 84 | 1.19 (1.13-1.29) | 0.32 (0.17-0.43) | 1.01 (1.00-1.02) | 2.37 (1.78-2.80) | 68% (64%-70%) |
| MED | 3-12 months | 26 | 1.12 (1.02-1.18) | 0.72 (0.56-0.90) | 1.07 (1.00-1.17) | 1.63 (1.43-1.80) | 89% (84%-92%) |
| MED | all ages | 110 | 1.17 (1.13-1.25) | 0.37 (0.24-0.48) | 1.01 (1.00-1.05) | 2.22 (1.70-2.67) | 73% (70%-75%) |
| COLL | 0-3 months | 561 | 1.00 (0.99-1.04) | 0.00 (0.00-0.00) | 0.98 (0.94-1.00) | 2.33 (2.17-2.39) | 55% (53%-58%) |
| COLL | 3-12 months | 16 | 1.04 (0.98-1.08) | 0.60 (0.45-0.78) | 1.04 (1.00-1.09) | 1.30 (1.11-1.35) | 90% (88%-94%) |
| COLL | 1-2 years | 2 | 1.12 (1.00-1.23) | 1.02 (1.00-1.04) | 1.11 (1.00-1.21) | 1.19 (1.00-1.38) | 100% (100%-100%) |
| COLL | all ages | 578 | 1.00 (0.99-1.04) | 0.00 (0.00-0.00) | 0.98 (0.95-1.00) | 2.29 (2.12-2.36) | 56% (54%-58%) |
| COMP | 0-3 months | 282 | 1.08 (0.96-1.19) | 0.00 (0.00-0.00) | 0.80 (0.70-0.95) | 2.40 (1.94-2.77) | 49% (45%-53%) |
| COMP | 3-12 months | 6 | 0.97 (0.36-1.48) | 0.33 (0.20-0.50) | 0.76 (0.36-1.04) | 1.20 (0.52-1.63) | 68% (50%-80%) |
| COMP | 1-2 years | 1 | 0.62 (0.62-0.62) | 0.62 (0.62-0.62) | 0.62 (0.62-0.62) | 0.62 (0.62-0.62) | 100% (100%-100%) |
| COMP | all ages | 288 | 1.08 (0.96-1.19) | 0.00 (0.00-0.00) | 0.81 (0.73-0.95) | 2.36 (1.93-2.69) | 50% (46%-53%) |
| RENT | 0-3 months | 333 | 0.91 (0.89-0.95) | 0.43 (0.40-0.48) | 0.94 (0.92-0.96) | 1.48 (1.41-1.53) | 82% (78%-86%) |
| RENT | 3-12 months | 7 | 1.00 (0.97-1.03) | 0.87 (0.70-0.99) | 1.00 (0.98-1.03) | 1.13 (1.08-1.16) | 100% (100%-100%) |
| RENT | all ages | 340 | 0.91 (0.89-0.95) | 0.43 (0.40-0.49) | 0.95 (0.93-0.96) | 1.47 (1.40-1.53) | 82% (79%-86%) |
| TOW | 0-3 months | 187 | 0.83 (0.82-0.86) | 0.57 (0.54-0.60) | 0.94 (0.92-0.98) | 1.00 (1.00-1.00) | 96% (95%-97%) |
| TOW | all ages | 187 | 0.83 (0.82-0.86) | 0.57 (0.54-0.60) | 0.94 (0.92-0.98) | 1.00 (1.00-1.00) | 96% (95%-97%) |
| UMPD | 0-3 months | 2 | 0.69 (0.00-1.19) | 0.47 (0.00-1.19) | 0.77 (0.00-1.19) | 0.78 (0.00-1.19) | 56% (0%-100%) |
| UMPD | all ages | 2 | 0.69 (0.00-1.19) | 0.47 (0.00-1.19) | 0.77 (0.00-1.19) | 0.78 (0.00-1.19) | 56% (0%-100%) |

Reserve reviews raise the reserve about as often as they lower it, at every age. Property claims open at a
year-end later paid about what was reserved for them in aggregate (collision 1.00, comprehensive 1.08, property
damage 1.17): a total loss is reserved at its rated value until it is valued; rental reserves are a little
redundant. Young injury reserves are short, by design: early injury
estimates average about 86% of ultimate and many injury claimants present or grow later, so bodily injury
incurred develops upward as in industry triangles. Individual features scatter widely (most claims either
close for nothing or settle well away from the reserve), which is what case reserves look like. They are,
though, the generator's draws around the eventual outcome rather than an adjuster's reading of a file, so their
errors are better behaved than real ones: no reserve is ever set far off for a reason a later fact reveals.

Reserve reviews, by age at the review: the share raising and the share lowering the reserve (a cell with
fewer than 20 reviews is noise).

| coverage | age | reviews | up | down |
|---|---|--:|--:|--:|
| BI | 0-3 months | 3,377 | 46% (43%-48%) | 54% (52%-57%) |
| BI | 3-12 months | 4,551 | 56% (55%-57%) | 44% (43%-45%) |
| BI | 1-2 years | 1,132 | 58% (57%-59%) | 42% (41%-43%) |
| BI | over 2 years | 221 | 60% (56%-63%) | 40% (37%-44%) |
| PD | 0-3 months | 2,820 | 46% (45%-48%) | 54% (52%-55%) |
| PD | 3-12 months | 69 | 50% (44%-55%) | 50% (45%-56%) |
| UM | 0-3 months | 112 | 45% (39%-50%) | 55% (50%-61%) |
| UM | 3-12 months | 319 | 56% (53%-59%) | 44% (41%-47%) |
| UM | 1-2 years | 112 | 60% (54%-62%) | 40% (38%-46%) |
| UM | over 2 years | 29 | 64% (45%-81%) | 36% (19%-55%) |
| MED | 0-3 months | 267 | 46% (43%-50%) | 54% (50%-57%) |
| MED | 3-12 months | 107 | 61% (58%-65%) | 39% (35%-42%) |
| MED | 1-2 years | 1 | 75% (0%-100%) | 25% (0%-100%) |
| COLL | 0-3 months | 3,890 | 67% (67%-68%) | 33% (32%-33%) |
| COLL | 3-12 months | 21 | 67% (57%-85%) | 33% (15%-43%) |
| COMP | 0-3 months | 1,748 | 67% (66%-68%) | 33% (32%-34%) |
| COMP | 3-12 months | 9 | 52% (25%-100%) | 48% (0%-75%) |
| RENT | 0-3 months | 2,256 | 36% (36%-37%) | 64% (63%-64%) |
| RENT | 3-12 months | 56 | 52% (42%-64%) | 48% (36%-58%) |
| UMPD | 0-3 months | 15 | 80% (55%-100%) | 20% (0%-45%) |

## 5. What is not benchmarked

Severity percentiles, limit-hit rates and the concentration of cost in the largest claims have no published US
figure on terms this data can match; section 3 reports them without a target. How variables depend on each other
(tenure and channel, age and mileage, value and total loss, claims and retention) is assumed in the generator and
reported, not validated, apart from the relationships in section 1. Model performance on held-out policies or later
years is left to the case studies: the data supports both splits (policy and date keys on every row).
