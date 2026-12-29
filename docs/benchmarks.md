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
| Tax and fees on a total loss | 215 ILCS 5/154.9; 50 Ill. Adm. Code 919.80 | Illinois | Sales tax (capped at the lesser of the totaled vehicle's value and the replacement vehicle's inception value) and $190 title/transfer fees reimbursed when the insured replaces the car within 30 days of settlement | a rule the validator checks (upgrade diff <= $1.00; base/min(old,new) 0.94 to 1.15) | Anchored rule (`reconcile_tax_fees`); tax rates and fees assumed |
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
| Short-term cash investment yield | Federal Reserve Bank of St. Louis (`FRED TB3MS`, 3-month Treasury bill secondary market rate, monthly 2022-2026) | US | Annualized monthly yield on opening cash (`TB3MS × 85%` invested-cash share) | smooth monthly path (max month-to-month step <= 1.00 point; Jan 2022 -> Dec 2022 rise >= 2.0 points) | Anchored (`ledger.TREASURY_3M_MONTHLY`; 85% invested share assumed) |
| Illinois license plates and unique VIN WMIs | Illinois Secretary of State registration series (`EL`, Class B truck `B`, passenger excluding `I`/`O` and `00000`); 49 CFR 565 | Illinois; US | EV `EL` suffix, non-EV pickup `B` suffix, excluded letters/zeros; distinct 3-char VIN WMI per make | 100% class match, 0 invalid characters/zeros, 0 make WMI collisions | Anchored rules (`identifiers.license_plates`, `tables._vehicle_codes`) |
| Total-theft recovery & valuation lifecycle | 50 Ill. Adm. Code 919.80 (30-day unrecovered theft wait); NICB recovery rates | Illinois; US | Desk valuation 10 to 18 business days on unrecovered total thefts; recovered repairable thefts close without 30-day wait (median <= 32 days); stripped recovered total thefts yield salvage | rules the validator checks | Anchored rule; recovery shares assumed (`truth.comp_gross`, `THEFT_VALUATION_BUSINESS_DAYS`) |
| Electric-vehicle roadside service & digital channel | EV drivetrain constraints (no fuel delivery); industry digital roadside shift | US | EV `Fuel Delivery` count; `Mobile App` share under 35 vs 70+ and 2022 -> 2026 | 0 EV fuel deliveries; `<35` at least 2.0x `70+` and 2026 > 2022 | Anchored rule (EV); assumed curves (`ROADSIDE_APP_*`) |
| Telematics speeding & acceleration by age and sex; salvage silence | IIHS / AAA senior driving behavior; 625 ILCS 5/3-117.1 (salvage vehicles off-road until rebuilt) | US; Illinois | `speeding_pct` and `rapid_accelerations_per_100_miles` (`50-64` vs `75+`, men vs women `30-64`); salvage-term score overlaps | monotone decline past 65, men > women, 0 salvage-term overlaps | Assumed curves (`SPEEDING_BY_AGE`, `ACCEL_BY_AGE`); anchored rule (salvage) |
| Pedestrian/cyclist ICD-10-CM trauma & hospital routing | ICD-10-CM trauma coding (bumper/ground-strike trauma vs occupant seat-belt/dashboard contusions) | US | `AF_PED` seat-belt/dashboard codes (`S20.21*`, `S80.0*`), lower-extremity/head vs whiplash share, hospital directory and fatal `MED` routing | 0 seat-belt/dashboard codes, >= 60% lower/head (>= 2.5x whiplash), >= 25 hospitals and 0 fatal chiro/PT | Anchored coding rules (`PEDESTRIAN_DIAGNOSES`, `payments.py`) |
| Adult mortality (<65), age-declining divorce & new-car leasing | CDC NCHS mortality tables (ages 16+); US Census ACS divorce by age; Experian State of the Automotive Finance Market | US; Illinois | Deaths under 65 vs 65-74; divorce `<45` vs `60+`; new-car lease share EV/luxury vs economy & prime vs subprime | `<65` deaths >= 0.5x 65-74, `<45` divorce >= 2.0x `60+`, EV/luxury >= 1.5x economy and prime >= 2.5x subprime | Anchored (CDC/ACS/Experian); shapes assumed (`MORTALITY_*`, `DIVORCE_AGE_*`, `LEASE_*`) |


## 2. How much the validator's figures move between seeds

| figure | mean | range | band | seeds inside |
|---|--:|--:|--:|--:|
| share of quotes revised before the customer decided | 28.7% | 28.5% to 28.8% | 26.0% to 33.0% | 5 of 5 |
| share of quotes declined by underwriting | 4.5% | 4.4% to 4.7% | 2.5% to 6.0% | 5 of 5 |
| licensed before 17 | 31.6% | 31.5% to 31.8% | 22.0% to 45.0% | 5 of 5 |
| licensed at 21 or later | 19.7% | 19.5% to 19.9% | 8.0% to 30.0% | 5 of 5 |
| mean true annual mileage | 9,828 | 9,771 to 9,866 | 9,000 to 11,500 | 5 of 5 |
| non-payment cancellations of renewals switched from paid in full to a monthly plan, against that plan's rate on terms already on it (those who paid in full are steadier payers, so below 1) | 0.42 | 0.21 to 0.52 | 0.10 to 2.00 | 5 of 5 |
| conversion of quotes offered to prospects with no prior insurance and a low score, against the rest's (underwriting declines do not empty its quotes not taken) | 0.92 | 0.88 to 0.96 | 0.40 to 1.40 | 5 of 5 |
| lae_ratio_2022 | 11.6% | 11.4% to 11.8% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2023 | 11.2% | 10.6% to 11.6% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2024 | 10.3% | 10.0% to 10.7% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2025 | 9.7% | 9.0% to 10.5% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2026 | 9.4% | 9.1% to 9.9% | 8.0% to 16.0% | 5 of 5 |
| share of the cars bought while insured here during the extract that were bought new | 26.6% | 26.3% to 27.0% | 20.0% to 35.0% | 5 of 5 |
| lowest share of the two latest full model years | 5.5% | 5.3% to 5.6% | 4.0% to 7.0% | 5 of 5 |
| highest share of car-years in a year of one of its two latest full model years | 5.9% | 5.9% to 6.0% | 4.0% to 7.0% | 5 of 5 |
| lowest mean age of the cars in force | 9.29 | 9.26 to 9.32 | 8.90 to 9.80 | 5 of 5 |
| highest mean age of the cars in force in a year (year less model year) | 9.46 | 9.44 to 9.48 | 8.90 to 9.80 | 5 of 5 |
| lowest share of car-years ten or more model years old in a year | 43.5% | 43.2% to 43.7% | 41.0% to 48.0% | 5 of 5 |
| highest share of car-years ten or more model years old in a year | 44.5% | 44.4% to 44.6% | 41.0% to 48.0% | 5 of 5 |
| change in the share of car-years on a lease | -0.06 | -0.19 to 0.04 | -0.50 to 0.30 | 5 of 5 |
| share of the cars replacing a leased car bought new | 84.1% | 83.6% to 85.1% | 80.0% to 100.0% | 5 of 5 |
| share of the cars replacing a leased car that were leased | 45.9% | 45.0% to 47.3% | 40.0% to 70.0% | 5 of 5 |
| correlation of log trip length with log annual miles | 0.85 | 0.85 to 0.86 | 0.40 to 1.00 | 5 of 5 |
| 99th percentile of trips a day in a scored period | 5.09 | 5.02 to 5.12 | 2.00 to 8.00 | 5 of 5 |
| share of new policies' cars bought new | 3.4% | 3.3% to 3.5% | 1.0% to 8.0% | 5 of 5 |
| ev_in_force_2025 | 1.7% | 1.6% to 1.8% | 1.0% to 2.6% | 5 of 5 |
| ev_model_year_2026 | 5.8% | 5.4% to 6.1% | 2.0% to 8.0% | 5 of 5 |
| reinstated share of non-payment cancellations | 21.4% | 21.0% to 21.9% | 12.0% to 35.0% | 5 of 5 |
| coverage changes per 100 policy-years | 4.15 | 4.08 to 4.21 | 3.00 to 6.50 | 5 of 5 |
| median age at retirement | 64.00 | 64.00 to 64.00 | 58.00 to 69.00 | 5 of 5 |
| payment plan changes at renewal | 2.4% | 2.3% to 2.4% | 1.0% to 4.5% | 5 of 5 |
| company changes at renewal | 3.0% | 2.9% to 3.1% | 1.0% to 5.0% | 5 of 5 |
| score reordered at renewal | 28.2% | 28.1% to 28.4% | 15.0% to 45.0% | 5 of 5 |
| roadside assistance claims a year per 100 cars with towing and labor cover (assumed: about 8) | 7.89 | 7.78 to 8.02 | 6.50 to 9.50 | 5 of 5 |
| share of car-years without collision that carry uninsured motorist property damage (assumed: 35%) | 34.4% | 33.6% to 35.2% | 25.0% to 45.0% | 5 of 5 |
| share of policies that list an excluded driver (assumed: 2%) | 2.0% | 2.0% to 2.1% | 1.2% to 3.0% | 5 of 5 |
| share of policies mailed to another ZIP code than the garaging one | 2.9% | 2.8% to 3.0% | 1.5% to 4.5% | 5 of 5 |
| odometer miles per year of age | 8,081 | 8,069 to 8,099 | 6,000 to 11,000 | 5 of 5 |
| daily new-quote volume in the final 15 days vs the preceding 15 days (no extract-cutoff cliff) | 1.07 | 0.98 to 1.15 | 0.70 to 1.35 | 5 of 5 |
| 2024-2025 paid COLL/COMP (excl. glass) total-loss rate (CCC 2025 benchmark ~23% all appraisals) | 24.6% | 23.8% to 25.5% | 19.0% to 28.0% | 5 of 5 |
| 2024-2025 paid COLL/COMP (excl. glass) total-loss rate on vehicles aged 13+ (CCC 2025: 45.3%) | 43.3% | 41.9% to 45.1% | 34.0% to 52.0% | 5 of 5 |
| BI frequency per 100 car-years (tuning band) | 0.78 | 0.73 to 0.81 | 0.70 to 1.15 | 5 of 5 |
| BI average paid loss (tuning band) | 25,744 | 24,914 to 26,630 | 20,000 to 30,000 | 5 of 5 |
| PD frequency per 100 car-years (tuning band) | 2.90 | 2.83 to 2.95 | 2.40 to 3.40 | 5 of 5 |
| PD average paid loss (tuning band) | 6,628 | 6,468 to 6,782 | 5,800 to 7,400 | 5 of 5 |
| COLL frequency per 100 car-years (tuning band) | 5.36 | 5.24 to 5.51 | 4.00 to 6.20 | 5 of 5 |
| COLL average paid loss (tuning band) | 7,045 | 6,872 to 7,137 | 5,400 to 7,400 | 5 of 5 |
| COMP frequency per 100 car-years (tuning band) | 6.16 | 6.03 to 6.22 | 4.60 to 6.80 | 5 of 5 |
| COMP average paid loss (tuning band) | 2,994 | 2,941 to 3,063 | 2,200 to 3,400 | 5 of 5 |
| non-catastrophe incurred vs answer-key expected (all coverages) | 0.98 | 0.97 to 0.98 | 0.93 to 1.07 | 5 of 5 |
| BI frequency relative to national, like for like | 1.11 | 1.04 to 1.17 | 0.85 to 1.45 | 5 of 5 |
| BI severity relative to national, like for like | 0.97 | 0.92 to 0.99 | 0.85 to 1.15 | 5 of 5 |
| PD frequency relative to national, like for like | 1.18 | 1.15 to 1.21 | 0.85 to 1.45 | 5 of 5 |
| PD severity relative to national, like for like | 1.01 | 0.98 to 1.02 | 0.85 to 1.15 | 5 of 5 |
| COLL frequency relative to national, like for like | 1.31 | 1.27 to 1.38 | 0.85 to 1.45 | 5 of 5 |
| COLL severity relative to national, like for like | 0.98 | 0.95 to 1.01 | 0.85 to 1.15 | 5 of 5 |
| COMP frequency relative to national, like for like | 1.25 | 1.18 to 1.29 | 0.85 to 1.45 | 5 of 5 |
| COMP severity relative to national, like for like | 1.06 | 1.02 to 1.09 | 0.85 to 1.15 | 5 of 5 |
| liability premium per insured car-year relative to Illinois, 2022-2024 | 1.11 | 1.09 to 1.14 | 0.90 to 1.30 | 5 of 5 |
| collision premium per insured car-year relative to Illinois, 2022-2024 | 0.94 | 0.90 to 0.96 | 0.80 to 1.20 | 5 of 5 |
| comprehensive premium per insured car-year relative to Illinois, 2022-2024 | 0.97 | 0.95 to 0.99 | 0.75 to 1.20 | 5 of 5 |
| 2022 loss ratio excluding catastrophes relative to its expected | 1.00 | 0.97 to 1.02 | 0.85 to 1.15 | 5 of 5 |
| 2023 loss ratio excluding catastrophes relative to its expected | 0.97 | 0.95 to 1.01 | 0.85 to 1.15 | 5 of 5 |
| 2024 loss ratio excluding catastrophes relative to its expected | 1.02 | 0.98 to 1.09 | 0.85 to 1.15 | 5 of 5 |
| 2025 loss ratio excluding catastrophes relative to its expected | 0.98 | 0.94 to 1.03 | 0.85 to 1.15 | 5 of 5 |
| 2022 expected loss ratio (answer key) plus catastrophes vs industry | 80.5% | 80.3% to 80.9% | 74.0% to 85.0% | 5 of 5 |
| 2023 expected loss ratio (answer key) plus catastrophes vs industry | 77.5% | 77.0% to 77.9% | 68.0% to 80.0% | 5 of 5 |
| 2024 expected loss ratio (answer key) plus catastrophes vs industry | 67.1% | 66.8% to 67.4% | 59.0% to 70.0% | 5 of 5 |
| 2025 expected loss ratio (answer key) plus catastrophes vs industry | 63.8% | 63.4% to 64.3% | 55.0% to 67.0% | 5 of 5 |
| overall loss ratio | 69.2% | 68.6% to 70.2% | 62.0% to 76.0% | 5 of 5 |
| first month's exposure relative to the first year's average | 0.97 | 0.97 to 0.97 | 0.85 to 1.15 | 5 of 5 |
| share of drivers with no violation in 3 years | 87.8% | 87.6% to 88.0% | 78.0% to 90.0% | 5 of 5 |
| share of drivers with no at-fault accident in 3 years | 93.0% | 92.9% to 93.3% | 86.0% to 95.0% | 5 of 5 |
| annualized policy retention | 81.7% | 81.5% to 82.0% | 78.0% to 90.0% | 5 of 5 |
| new business expected loss ratio above renewals (points) | 8.13 | 7.64 to 8.50 | 5.00 to 16.00 | 5 of 5 |
| spread of expected loss ratio across agencies with 500+ car-years (90th less 10th percentile, points) | 14.85 | 13.51 to 16.41 | 6.00 to 25.00 | 5 of 5 |
| quotes in February to April relative to October to December | 1.18 | 1.17 to 1.19 | 1.08 to 1.40 | 5 of 5 |
| conversion after a rate increase relative to before it | 0.80 | 0.78 to 0.84 | 0.60 to 0.92 | 5 of 5 |
| terms with a claim end the policy more often than terms without (ratio) | 1.59 | 1.56 to 1.61 | 1.20 to 1.70 | 5 of 5 |
| share of non-renewals that are the company's decision | 4.7% | 4.5% to 5.1% | 3.0% to 15.0% | 5 of 5 |
| renewal rate of exclusive-agent customers above direct customers (points) | 4.24 | 3.76 to 4.93 | 1.00 to 8.00 | 5 of 5 |
| share of paid bodily injury settlements that are whole-dollar amounts | 87.7% | 86.7% to 88.6% | 75.0% to 95.0% | 5 of 5 |
| crashes on Thursdays and Fridays relative to Sundays and Mondays | 1.13 | 1.08 to 1.17 | 1.05 to 1.28 | 5 of 5 |

Every integrity check passes on every seed, and every calibration band holds on all five. Comprehensive severity, which
went past the top of its band on one seed before the audit of `d79ee54`, runs from 1.02 to 1.09 times national here. It
moves by about 0.04 between seeds, so a sound build can still pass 1.15 now and then. The overall loss ratio runs from
68.6% to 70.2% (mean 69.2%), and each full accident year lands between 0.94 and 1.09 times its expected loss ratio, which
is claim luck of the size the bands allow for. The calibration figures that matter most for analysis are the
frequencies, severities and loss ratios;
their spread across seeds is claim luck and the draw of the book at this size, and it is the yardstick for any
difference a case study finds between segments of one build.

## 3. Tail and joint diagnostics

| figure | mean | range | published | source |
|---|--:|--:|--:|--:|
| total-loss share, paid collision and comprehensive claims (glass apart) | 22.5% | 22.0% to 23.0% | 22.1% (2024), 22.8% (2025) | CCC Crash Course, US: all appraised vehicle claims |
| total-loss share, paid collision claims | 26.7% | 26.2% to 27.9% | - | no US figure for collision alone |
| total losses on cars 7+ model years old | 72.2% | 70.7% to 74.7% | 72% | CCC Crash Course, US, 2025 |
| average value of cars paid as total losses ($) | 12,815 | 12,409 to 13,101 | 13,400 to 13,700 | CCC Crash Course, US, 2024-25 (used in setting values) |
| closed liability and medical payments claims without payment | 42.5% | 41.9% to 43.1% | about 45% | WSJ analysis of NAIC filings, 2025 (tuned) |
| closed collision and comprehensive claims without payment | 15.9% | 15.7% to 16.4% | just under 25% | WSJ analysis of NAIC filings, 2025 (tuned) |
| closed collision claims without payment | 23.2% | 22.6% to 23.4% | - | (collision alone) |
| average age of insured cars in force, last full year (years) | 10.30 | 10.27 to 10.32 | 12.6 (2024), 12.8 (2025) | S&P Global Mobility, US light vehicles in operation |
| share of claim cost in the costliest 1% of risk rows with a claim | 18.9% | 17.9% to 20.2% | - | no US figure on these terms |
| coefficient of variation of claim cost per risk row with a claim | 2.50 | 2.37 to 2.66 | - | no US figure on these terms |
| bodily injury claimants paid the full per-person limit | 20.9% | 18.8% to 23.0% | - | no public US figure |
| bodily injury paid per claimant, median ($) | 17,325 | 16,500 to 17,875 | - | no public US figure |
| bodily injury paid per claimant, 90th percentile ($) | 51,711 | 50,000 to 55,950 | - | no public US figure |
| bodily injury paid per claimant, 99th percentile ($) | 122,475 | 100,000 to 158,650 | - | no public US figure |

What they show:

- **Total-loss decisions now track vehicle age and value closely.** After refining repair costs by vehicle age,
  actual cash value, and peril repair elasticity with a value-dependent total-loss threshold (audit of `f737a00`),
  paid collision and comprehensive claims (glass apart) in 2024–2025 are 24.5% total losses on the default build
  (24.1% on seed 101; 22.2%–22.3% across all years), versus 22.1%–22.8% of CCC's appraisals (which also include
  third-party property damage and unpaid appraisals, which are more often repairable). Cars seven or more model
  years old make up 68.7% of 2024–2025 total losses on default (71.2% on seed 101; 71.3%–71.8% all years) against
  CCC's 72%, cars 13+ years old total at 41.9% / 43.6% against CCC's 45.3%, and the average car written off is
  worth about $12,800 (CCC: $13,400 to $13,700).
- **The insured fleet is younger than all registered cars** (10.3 years against 12.6 to 12.8): the fleet is
  tuned to the cars in Chicago crashes, which are younger than the national stock, and insured cars are
  younger than registered ones, which include cars off the road.
- **Physical damage claims close without payment less often than the industry's** (about 16% of collision
  and comprehensive, against just under 25%; about 23% of collision alone). Comprehensive claims here are mostly glass,
  theft and hail, which are rarely denied. Liability and medical claims match (43% against about 45%).
- **The tail is thinner than a real book's.** The costliest 1% of risk rows with a claim carry about 19% of
  claim cost, and the coefficient of variation of cost per row is about 2.5. The Spanish portfolio in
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
| BI | 0-3 months | 942 | 1.36 (1.19-1.46) | 0.00 (0.00-0.00) | 0.00 (0.00-0.00) | 4.10 (3.14-4.69) | 14% (10%-18%) |
| BI | 3-12 months | 994 | 1.15 (1.11-1.18) | 0.00 (0.00-0.00) | 0.87 (0.81-0.92) | 1.89 (1.84-1.93) | 48% (47%-50%) |
| BI | 1-2 years | 265 | 1.14 (1.08-1.16) | 0.09 (0.00-0.46) | 1.11 (1.06-1.14) | 1.69 (1.63-1.75) | 83% (80%-87%) |
| BI | over 2 years | 45 | 1.12 (1.07-1.18) | 0.64 (0.00-0.89) | 1.09 (1.05-1.16) | 1.49 (1.37-1.60) | 92% (81%-98%) |
| BI | all ages | 2,245 | 1.19 (1.17-1.22) | 0.00 (0.00-0.00) | 0.54 (0.25-0.74) | 2.28 (2.18-2.32) | 39% (37%-40%) |
| PD | 0-3 months | 461 | 1.14 (1.11-1.23) | 0.00 (0.00-0.00) | 0.88 (0.85-0.91) | 2.36 (2.04-2.58) | 53% (51%-56%) |
| PD | 3-12 months | 11 | 0.99 (0.95-1.05) | 0.60 (0.44-0.83) | 0.98 (0.96-1.01) | 1.16 (1.04-1.26) | 90% (78%-100%) |
| PD | 1-2 years | 1 | 0.72 (0.72-0.72) | 0.72 (0.72-0.72) | 0.72 (0.72-0.72) | 0.72 (0.72-0.72) | 100% (100%-100%) |
| PD | all ages | 472 | 1.14 (1.10-1.23) | 0.00 (0.00-0.00) | 0.89 (0.86-0.92) | 2.32 (2.03-2.55) | 54% (52%-57%) |
| UM | 0-3 months | 59 | 1.62 (1.00-2.14) | 0.02 (0.00-0.06) | 0.95 (0.75-1.45) | 4.88 (2.96-5.96) | 38% (33%-44%) |
| UM | 3-12 months | 73 | 1.18 (1.13-1.23) | 0.58 (0.41-0.77) | 1.19 (1.08-1.27) | 2.20 (1.98-2.56) | 78% (71%-84%) |
| UM | 1-2 years | 26 | 1.10 (0.94-1.24) | 0.84 (0.71-0.96) | 1.11 (1.00-1.24) | 1.69 (1.50-1.90) | 95% (91%-100%) |
| UM | over 2 years | 7 | 1.27 (0.97-1.46) | 0.99 (0.92-1.02) | 1.25 (1.15-1.46) | 1.62 (1.23-2.04) | 94% (82%-100%) |
| UM | all ages | 165 | 1.26 (1.08-1.37) | 0.18 (0.11-0.26) | 1.12 (1.05-1.21) | 2.81 (2.19-3.49) | 67% (63%-71%) |
| MED | 0-3 months | 88 | 1.21 (1.14-1.28) | 0.34 (0.28-0.38) | 1.01 (1.00-1.03) | 2.91 (2.61-3.08) | 68% (60%-76%) |
| MED | 3-12 months | 23 | 1.04 (0.94-1.13) | 0.59 (0.46-0.75) | 1.01 (0.99-1.04) | 1.42 (1.24-1.65) | 87% (79%-96%) |
| MED | all ages | 111 | 1.18 (1.09-1.25) | 0.39 (0.33-0.50) | 1.00 (1.00-1.01) | 2.44 (2.14-2.74) | 72% (66%-79%) |
| COLL | 0-3 months | 554 | 0.99 (0.95-1.02) | 0.00 (0.00-0.00) | 1.00 (1.00-1.00) | 2.14 (1.88-2.44) | 57% (55%-59%) |
| COLL | 3-12 months | 16 | 1.05 (1.02-1.08) | 0.50 (0.34-0.78) | 0.97 (0.83-1.09) | 1.44 (1.12-2.32) | 80% (62%-90%) |
| COLL | all ages | 571 | 0.99 (0.95-1.02) | 0.00 (0.00-0.00) | 1.00 (1.00-1.00) | 2.13 (1.87-2.42) | 57% (55%-60%) |
| COMP | 0-3 months | 273 | 1.20 (1.14-1.26) | 0.00 (0.00-0.00) | 0.87 (0.82-0.95) | 2.57 (2.39-2.66) | 52% (50%-54%) |
| COMP | 3-12 months | 6 | 0.86 (0.64-1.23) | 0.35 (0.21-0.66) | 0.77 (0.52-1.01) | 1.07 (0.98-1.26) | 74% (57%-100%) |
| COMP | 1-2 years | 1 | 0.82 (0.82-0.82) | 0.82 (0.82-0.82) | 0.82 (0.82-0.82) | 0.82 (0.82-0.82) | 100% (100%-100%) |
| COMP | all ages | 279 | 1.20 (1.14-1.26) | 0.00 (0.00-0.00) | 0.86 (0.83-0.90) | 2.53 (2.39-2.66) | 52% (51%-54%) |
| RENT | 0-3 months | 319 | 0.88 (0.86-0.93) | 0.41 (0.38-0.44) | 0.93 (0.91-0.95) | 1.45 (1.38-1.60) | 82% (81%-83%) |
| RENT | 3-12 months | 5 | 1.01 (0.98-1.08) | 0.95 (0.82-1.00) | 1.01 (0.98-1.05) | 1.07 (1.00-1.23) | 100% (100%-100%) |
| RENT | all ages | 324 | 0.88 (0.86-0.93) | 0.41 (0.38-0.44) | 0.94 (0.92-0.96) | 1.45 (1.36-1.60) | 82% (82%-83%) |
| TOW | 0-3 months | 185 | 0.84 (0.82-0.87) | 0.58 (0.53-0.63) | 0.97 (0.92-1.00) | 1.00 (1.00-1.00) | 96% (94%-98%) |
| TOW | all ages | 185 | 0.84 (0.82-0.87) | 0.58 (0.53-0.63) | 0.97 (0.92-1.00) | 1.00 (1.00-1.00) | 96% (94%-98%) |
| UMPD | 0-3 months | 2 | 1.32 (0.12-2.91) | 0.72 (0.12-1.14) | 1.19 (0.12-2.27) | 1.65 (0.12-3.94) | 60% (0%-100%) |
| UMPD | all ages | 2 | 1.32 (0.12-2.91) | 0.72 (0.12-1.14) | 1.19 (0.12-2.27) | 1.65 (0.12-3.94) | 60% (0%-100%) |

Reserve reviews raise the reserve about as often as they lower it, at every age. Property claims open at a
year-end later paid about what was reserved for them in aggregate (collision 0.99, comprehensive 1.20, property
damage 1.14): a total loss is reserved at its rated value until it is valued; rental reserves are a little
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
| BI | 0-3 months | 3,417 | 45% (43%-46%) | 55% (54%-57%) |
| BI | 3-12 months | 4,512 | 57% (56%-58%) | 43% (42%-44%) |
| BI | 1-2 years | 1,145 | 59% (58%-62%) | 41% (38%-42%) |
| BI | over 2 years | 222 | 59% (56%-61%) | 41% (39%-44%) |
| PD | 0-3 months | 2,841 | 46% (45%-48%) | 54% (52%-55%) |
| PD | 3-12 months | 70 | 47% (39%-57%) | 53% (43%-61%) |
| UM | 0-3 months | 111 | 54% (50%-59%) | 46% (41%-50%) |
| UM | 3-12 months | 336 | 55% (52%-59%) | 45% (41%-48%) |
| UM | 1-2 years | 115 | 59% (54%-62%) | 41% (38%-46%) |
| UM | over 2 years | 31 | 66% (55%-79%) | 34% (21%-45%) |
| MED | 0-3 months | 257 | 43% (39%-48%) | 57% (52%-61%) |
| MED | 3-12 months | 95 | 60% (56%-62%) | 40% (38%-44%) |
| MED | 1-2 years | 1 | 0% (0%-0%) | 100% (100%-100%) |
| COLL | 0-3 months | 3,856 | 67% (66%-68%) | 33% (32%-34%) |
| COLL | 3-12 months | 23 | 76% (71%-83%) | 24% (17%-29%) |
| COMP | 0-3 months | 1,704 | 70% (68%-73%) | 30% (27%-32%) |
| COMP | 3-12 months | 9 | 53% (14%-78%) | 47% (22%-86%) |
| RENT | 0-3 months | 2,207 | 37% (36%-38%) | 63% (62%-64%) |
| RENT | 3-12 months | 48 | 52% (47%-56%) | 48% (44%-53%) |
| UMPD | 0-3 months | 14 | 74% (50%-87%) | 26% (13%-50%) |

## 5. What is not benchmarked

Severity percentiles, limit-hit rates and the concentration of cost in the largest claims have no published US
figure on terms this data can match; section 3 reports them without a target. How variables depend on each other
(tenure and channel, age and mileage, value and total loss, claims and retention) is assumed in the generator and
reported, not validated, apart from the relationships in section 1. Model performance on held-out policies or later
years is left to the case studies: the data supports both splits (policy and date keys on every row).
