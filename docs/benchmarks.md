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
| Total-loss share; value and age of total losses | CCC Intelligent Solutions, Crash Course 2025 and 2026 | US | Paid first-party COLL+COMP (excl. glass) vs CCC all appraisals (22.1% in 2024, 22.8% in 2025; 45.3% on age 13+; 72% of TLs on age 7+; avg ACV $13,400–$13,700) | 2024–25 paid COLL+COMP (excl. glass) 19%–28%; age 13+ 34%–52%; monotonic rise by age band; other drivers' cars paid for on property damage claims 18%–27% | Tuned (`REPAIR_AGE_*`, `REPAIR_VALUE_*`, `TOTAL_LOSS_THRESHOLD_*`; `THIRD_PARTY_TOTAL_LOSS`) |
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
| mean true annual mileage | 9,827 | 9,763 to 9,863 | 9,000 to 11,500 | 5 of 5 |
| non-payment cancellations of renewals switched from paid in full to a monthly plan, against that plan's rate on terms already on it (those who paid in full are steadier payers, so below 1) | 0.39 | 0.24 to 0.57 | 0.10 to 2.00 | 5 of 5 |
| conversion of quotes offered to prospects with no prior insurance and a low score, against the rest's (underwriting declines do not empty its quotes not taken) | 0.94 | 0.88 to 0.99 | 0.40 to 1.40 | 5 of 5 |
| lae_ratio_2022 | 11.2% | 10.8% to 11.4% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2023 | 10.8% | 10.4% to 11.3% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2024 | 9.8% | 9.5% to 10.4% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2025 | 9.3% | 9.0% to 9.7% | 8.0% to 16.0% | 5 of 5 |
| lae_ratio_2026 | 8.9% | 8.6% to 9.5% | 8.0% to 16.0% | 5 of 5 |
| share of the cars bought while insured here during the extract that were bought new | 26.5% | 26.3% to 26.9% | 20.0% to 35.0% | 5 of 5 |
| lowest share of the two latest full model years | 5.6% | 5.4% to 5.7% | 4.0% to 7.0% | 5 of 5 |
| highest share of car-years in a year of one of its two latest full model years | 5.9% | 5.8% to 6.0% | 4.0% to 7.0% | 5 of 5 |
| lowest mean age of the cars in force | 9.30 | 9.26 to 9.32 | 8.90 to 9.80 | 5 of 5 |
| highest mean age of the cars in force in a year (year less model year) | 9.48 | 9.45 to 9.49 | 8.90 to 9.80 | 5 of 5 |
| lowest share of car-years ten or more model years old in a year | 43.5% | 43.4% to 43.6% | 41.0% to 48.0% | 5 of 5 |
| highest share of car-years ten or more model years old in a year | 44.5% | 44.4% to 44.6% | 41.0% to 48.0% | 5 of 5 |
| change in the share of car-years on a lease | -0.03 | -0.17 to 0.15 | -0.50 to 0.30 | 5 of 5 |
| share of the cars replacing a leased car bought new | 84.3% | 83.4% to 85.3% | 80.0% to 100.0% | 5 of 5 |
| share of the cars replacing a leased car that were leased | 46.0% | 45.4% to 46.4% | 40.0% to 70.0% | 5 of 5 |
| correlation of log trip length with log annual miles | 0.86 | 0.85 to 0.86 | 0.40 to 1.00 | 5 of 5 |
| 99th percentile of trips a day in a scored period | 5.06 | 5.01 to 5.11 | 2.00 to 8.00 | 5 of 5 |
| share of new policies' cars bought new | 3.4% | 3.3% to 3.5% | 1.0% to 8.0% | 5 of 5 |
| ev_in_force_2025 | 1.6% | 1.6% to 1.8% | 1.0% to 2.6% | 5 of 5 |
| ev_model_year_2026 | 5.5% | 5.1% to 5.9% | 2.0% to 8.0% | 5 of 5 |
| reinstated share of non-payment cancellations | 22.2% | 21.7% to 22.7% | 12.0% to 35.0% | 5 of 5 |
| coverage changes per 100 policy-years | 4.12 | 4.07 to 4.16 | 3.00 to 6.50 | 5 of 5 |
| median age at retirement | 64.00 | 64.00 to 64.00 | 58.00 to 69.00 | 5 of 5 |
| payment plan changes at renewal | 2.4% | 2.3% to 2.5% | 1.0% to 4.5% | 5 of 5 |
| company changes at renewal | 3.0% | 2.9% to 3.1% | 1.0% to 5.0% | 5 of 5 |
| score reordered at renewal | 28.2% | 28.0% to 28.4% | 15.0% to 45.0% | 5 of 5 |
| roadside assistance claims a year per 100 cars with towing and labor cover (assumed: about 8) | 7.88 | 7.83 to 7.94 | 6.50 to 9.50 | 5 of 5 |
| share of car-years without collision that carry uninsured motorist property damage (assumed: 35%) | 34.7% | 33.8% to 35.5% | 25.0% to 45.0% | 5 of 5 |
| share of policies that list an excluded driver (assumed: 2%) | 2.0% | 2.0% to 2.1% | 1.2% to 3.0% | 5 of 5 |
| share of policies mailed to another ZIP code than the garaging one | 2.9% | 2.8% to 3.0% | 1.5% to 4.5% | 5 of 5 |
| odometer miles per year of age | 8,086 | 8,066 to 8,114 | 6,000 to 11,000 | 5 of 5 |
| daily new-quote volume in the final 15 days vs the preceding 15 days (no extract-cutoff cliff) | 1.07 | 0.98 to 1.11 | 0.70 to 1.35 | 5 of 5 |
| 2024-2025 paid COLL/COMP (excl. glass) total-loss rate (CCC 2025 benchmark ~23% all appraisals) | 24.5% | 23.2% to 25.0% | 19.0% to 28.0% | 5 of 5 |
| 2024-2025 paid COLL/COMP (excl. glass) total-loss rate on vehicles aged 13+ (CCC 2025: 45.3%) | 42.8% | 41.6% to 43.6% | 34.0% to 52.0% | 5 of 5 |
| third-party total-loss share | 22.6% | 21.8% to 23.6% | 18.0% to 27.0% | 5 of 5 |
| returned check share | 0.6% | 0.6% to 0.7% | 0.2% to 1.5% | 5 of 5 |
| BI frequency per 100 car-years (tuning band) | 0.80 | 0.78 to 0.82 | 0.70 to 1.15 | 5 of 5 |
| BI average paid loss (tuning band) | 26,476 | 25,805 to 27,642 | 20,000 to 30,000 | 5 of 5 |
| PD frequency per 100 car-years (tuning band) | 2.92 | 2.85 to 2.98 | 2.40 to 3.40 | 5 of 5 |
| PD average paid loss (tuning band) | 6,803 | 6,684 to 6,949 | 5,800 to 7,400 | 5 of 5 |
| COLL frequency per 100 car-years (tuning band) | 5.39 | 5.29 to 5.45 | 4.00 to 6.20 | 5 of 5 |
| COLL average paid loss (tuning band) | 7,078 | 7,002 to 7,165 | 5,400 to 7,400 | 5 of 5 |
| COMP frequency per 100 car-years (tuning band) | 6.16 | 6.06 to 6.22 | 4.60 to 6.80 | 5 of 5 |
| COMP average paid loss (tuning band) | 3,036 | 2,985 to 3,112 | 2,200 to 3,400 | 5 of 5 |
| non-catastrophe incurred vs answer-key expected (all coverages) | 1.00 | 0.98 to 1.03 | 0.93 to 1.07 | 5 of 5 |
| BI frequency relative to national, like for like | 1.15 | 1.11 to 1.21 | 0.85 to 1.45 | 5 of 5 |
| BI severity relative to national, like for like | 0.96 | 0.92 to 0.98 | 0.85 to 1.15 | 5 of 5 |
| PD frequency relative to national, like for like | 1.19 | 1.15 to 1.20 | 0.85 to 1.45 | 5 of 5 |
| PD severity relative to national, like for like | 1.02 | 1.00 to 1.04 | 0.85 to 1.15 | 5 of 5 |
| COLL frequency relative to national, like for like | 1.33 | 1.30 to 1.36 | 0.85 to 1.45 | 5 of 5 |
| COLL severity relative to national, like for like | 0.98 | 0.96 to 1.01 | 0.85 to 1.15 | 5 of 5 |
| COMP frequency relative to national, like for like | 1.25 | 1.21 to 1.28 | 0.85 to 1.45 | 5 of 5 |
| COMP severity relative to national, like for like | 1.11 | 1.09 to 1.13 | 0.85 to 1.15 | 5 of 5 |
| liability premium per insured car-year relative to Illinois, 2022-2024 | 1.08 | 1.05 to 1.12 | 0.90 to 1.30 | 5 of 5 |
| collision premium per insured car-year relative to Illinois, 2022-2024 | 0.96 | 0.95 to 0.97 | 0.80 to 1.20 | 5 of 5 |
| comprehensive premium per insured car-year relative to Illinois, 2022-2024 | 0.97 | 0.94 to 1.01 | 0.75 to 1.20 | 5 of 5 |
| 2022 loss ratio excluding catastrophes relative to its expected | 1.01 | 0.94 to 1.07 | 0.85 to 1.15 | 5 of 5 |
| 2023 loss ratio excluding catastrophes relative to its expected | 1.01 | 0.99 to 1.04 | 0.85 to 1.15 | 5 of 5 |
| 2024 loss ratio excluding catastrophes relative to its expected | 1.01 | 0.92 to 1.07 | 0.85 to 1.15 | 5 of 5 |
| 2025 loss ratio excluding catastrophes relative to its expected | 1.00 | 0.96 to 1.07 | 0.85 to 1.15 | 5 of 5 |
| 2022 expected loss ratio (answer key) plus catastrophes vs industry | 80.4% | 80.0% to 81.2% | 74.0% to 85.0% | 5 of 5 |
| 2023 expected loss ratio (answer key) plus catastrophes vs industry | 77.7% | 76.6% to 78.5% | 68.0% to 80.0% | 5 of 5 |
| 2024 expected loss ratio (answer key) plus catastrophes vs industry | 67.0% | 66.1% to 68.0% | 59.0% to 70.0% | 5 of 5 |
| 2025 expected loss ratio (answer key) plus catastrophes vs industry | 63.7% | 63.1% to 64.4% | 55.0% to 67.0% | 5 of 5 |
| overall loss ratio | 70.7% | 69.8% to 73.6% | 62.0% to 76.0% | 5 of 5 |
| first month's exposure relative to the first year's average | 0.96 | 0.96 to 0.97 | 0.85 to 1.15 | 5 of 5 |
| share of drivers with no violation in 3 years | 87.8% | 87.6% to 88.0% | 78.0% to 90.0% | 5 of 5 |
| share of drivers with no at-fault accident in 3 years | 93.0% | 92.9% to 93.3% | 86.0% to 95.0% | 5 of 5 |
| annualized policy retention | 81.9% | 81.6% to 82.3% | 78.0% to 90.0% | 5 of 5 |
| new business expected loss ratio above renewals (points) | 8.28 | 6.98 to 8.99 | 5.00 to 16.00 | 5 of 5 |
| spread of expected loss ratio across agencies with 500+ car-years (90th less 10th percentile, points) | 15.09 | 14.18 to 16.77 | 6.00 to 25.00 | 5 of 5 |
| quotes in February to April relative to October to December | 1.19 | 1.18 to 1.20 | 1.08 to 1.40 | 5 of 5 |
| conversion after a rate increase relative to before it | 0.81 | 0.78 to 0.84 | 0.60 to 0.92 | 5 of 5 |
| terms with a claim end the policy more often than terms without (ratio) | 1.59 | 1.56 to 1.62 | 1.20 to 1.70 | 5 of 5 |
| share of non-renewals that are the company's decision | 4.6% | 4.4% to 4.8% | 3.0% to 15.0% | 5 of 5 |
| renewal rate of exclusive-agent customers above direct customers (points) | 4.45 | 4.00 to 5.12 | 1.00 to 8.00 | 5 of 5 |
| share of paid bodily injury settlements that are whole-dollar amounts | 87.3% | 85.9% to 89.1% | 75.0% to 95.0% | 5 of 5 |
| crashes on Thursdays and Fridays relative to Sundays and Mondays | 1.15 | 1.14 to 1.16 | 1.05 to 1.28 | 5 of 5 |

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
| total-loss share, paid collision and comprehensive claims (glass apart) | 22.7% | 22.2% to 23.4% | 22.1% (2024), 22.8% (2025) | CCC Crash Course, US: all appraised vehicle claims |
| total-loss share, the same with other drivers' cars | 22.7% | 22.3% to 23.0% | 22.1% (2024), 22.8% (2025) | CCC Crash Course, US: all appraised vehicle claims (tuned) |
| total-loss share, paid collision claims | 27.2% | 26.6% to 27.8% | - | no US figure for collision alone |
| total losses on cars 7+ model years old | 71.3% | 70.2% to 72.1% | 72% | CCC Crash Course, US, 2025 |
| average value of cars paid as total losses ($) | 12,945 | 12,810 to 13,176 | 13,400 to 13,700 | CCC Crash Course, US, 2024-25 (used in setting values) |
| closed liability and medical payments claims without payment | 42.0% | 41.2% to 42.8% | about 45% | WSJ analysis of NAIC filings, 2025 (tuned) |
| closed collision and comprehensive claims without payment | 16.0% | 15.8% to 16.1% | just under 25% | WSJ analysis of NAIC filings, 2025 (tuned) |
| closed collision claims without payment | 23.3% | 22.8% to 23.8% | - | (collision alone) |
| average age of insured cars in force, last full year (years) | 10.30 | 10.27 to 10.32 | 12.6 (2024), 12.8 (2025) | S&P Global Mobility, US light vehicles in operation |
| share of claim cost in the costliest 1% of risk rows with a claim | 19.3% | 18.9% to 20.0% | - | no US figure on these terms |
| coefficient of variation of claim cost per risk row with a claim | 2.54 | 2.51 to 2.62 | - | no US figure on these terms |
| bodily injury claimants paid the full per-person limit | 21.5% | 20.1% to 23.0% | - | no public US figure |
| bodily injury paid per claimant, median ($) | 17,961 | 17,500 to 19,000 | - | no public US figure |
| bodily injury paid per claimant, 90th percentile ($) | 54,646 | 51,452 to 63,727 | - | no public US figure |
| bodily injury paid per claimant, 99th percentile ($) | 130,905 | 116,725 to 155,700 | - | no public US figure |

What they show:

- **Total-loss decisions now track vehicle age and value closely.** After refining repair costs by vehicle age,
  actual cash value, and peril repair elasticity with a value-dependent total-loss threshold (audit of `f737a00`),
  paid collision and comprehensive claims (glass apart) in 2024–2025 are 24.7% total losses on the default build
  (24.5% on seed 101; 22.9% and 22.8% across all years), versus 22.1%–22.8% of CCC's appraisals (which also include
  third-party property damage and unpaid appraisals). Cars seven or more model
  years old make up 71.9% of 2024–2025 total losses on default (69.6% on seed 101; 71.8% all years on both) against
  CCC's 72%, cars 13+ years old total at 42.5% / 42.4% against CCC's 45.3%, and the average car written off is
  worth about $12,900 (CCC: $13,400 to $13,700).
- **Other drivers' cars are written off as often.** Until the audit of `9ba45c4` none were, and the share of all cars paid
  for, which is what CCC counts, was 16% on the default build. It is now 22.6%. CCC publishes no split for liability
  claims, so the other drivers' share is tuned to its figure for all claims.
- **The insured fleet is younger than all registered cars** (10.3 years against 12.6 to 12.8): the fleet is
  tuned to the cars in Chicago crashes, which are younger than the national stock, and insured cars are
  younger than registered ones, which include cars off the road.
- **Physical damage claims close without payment less often than the industry's** (about 16% of collision
  and comprehensive, against just under 25%; about 23% of collision alone). Comprehensive claims here are mostly glass,
  theft and hail, which are rarely denied. Liability and medical claims match (42% against about 45%).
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
| BI | 0-3 months | 945 | 1.33 (1.25-1.39) | 0.00 (0.00-0.00) | 0.00 (0.00-0.00) | 4.16 (3.88-4.69) | 14% (13%-15%) |
| BI | 3-12 months | 1,028 | 1.16 (1.14-1.19) | 0.00 (0.00-0.00) | 0.92 (0.87-0.97) | 1.92 (1.87-2.02) | 50% (49%-52%) |
| BI | 1-2 years | 273 | 1.16 (1.12-1.19) | 0.33 (0.00-0.62) | 1.12 (1.09-1.14) | 1.67 (1.62-1.72) | 86% (83%-87%) |
| BI | over 2 years | 44 | 1.15 (1.10-1.28) | 0.88 (0.83-0.91) | 1.10 (1.07-1.14) | 1.57 (1.41-1.71) | 95% (89%-100%) |
| BI | all ages | 2,290 | 1.19 (1.17-1.22) | 0.00 (0.00-0.00) | 0.71 (0.59-0.79) | 2.28 (2.15-2.35) | 40% (39%-41%) |
| PD | 0-3 months | 462 | 1.15 (1.11-1.20) | 0.00 (0.00-0.00) | 0.90 (0.88-0.92) | 2.33 (2.15-2.56) | 55% (52%-57%) |
| PD | 3-12 months | 7 | 0.98 (0.95-1.01) | 0.63 (0.21-0.80) | 0.94 (0.78-1.01) | 1.08 (1.01-1.16) | 88% (67%-100%) |
| PD | all ages | 468 | 1.15 (1.11-1.20) | 0.00 (0.00-0.00) | 0.91 (0.88-0.92) | 2.31 (2.12-2.54) | 55% (53%-58%) |
| UM | 0-3 months | 55 | 1.62 (1.16-2.08) | 0.03 (0.00-0.08) | 0.92 (0.69-1.25) | 4.53 (3.42-6.77) | 33% (24%-51%) |
| UM | 3-12 months | 72 | 1.23 (1.16-1.31) | 0.55 (0.28-0.68) | 1.15 (1.10-1.24) | 2.13 (1.78-2.39) | 78% (73%-87%) |
| UM | 1-2 years | 23 | 1.17 (1.01-1.25) | 0.86 (0.78-0.99) | 1.17 (1.13-1.23) | 1.70 (1.63-1.78) | 92% (86%-96%) |
| UM | over 2 years | 3 | 0.96 (0.69-1.08) | 0.85 (0.60-1.03) | 0.91 (0.69-1.08) | 1.23 (0.82-1.95) | 95% (75%-100%) |
| UM | all ages | 153 | 1.29 (1.24-1.38) | 0.11 (0.00-0.29) | 1.13 (1.09-1.22) | 2.56 (2.31-2.80) | 65% (59%-73%) |
| MED | 0-3 months | 91 | 1.19 (1.04-1.32) | 0.36 (0.25-0.55) | 1.00 (1.00-1.01) | 2.80 (2.09-3.99) | 68% (61%-72%) |
| MED | 3-12 months | 29 | 1.05 (0.97-1.14) | 0.65 (0.30-0.89) | 1.01 (1.00-1.03) | 1.44 (1.36-1.51) | 91% (85%-100%) |
| MED | all ages | 120 | 1.16 (1.04-1.23) | 0.38 (0.30-0.49) | 1.00 (1.00-1.00) | 2.41 (1.87-3.24) | 73% (69%-75%) |
| COLL | 0-3 months | 589 | 1.00 (0.95-1.04) | 0.00 (0.00-0.00) | 1.00 (0.99-1.00) | 2.19 (2.02-2.53) | 56% (53%-59%) |
| COLL | 3-12 months | 16 | 1.08 (1.01-1.14) | 0.54 (0.26-0.87) | 1.04 (1.00-1.10) | 1.54 (1.20-2.18) | 80% (70%-95%) |
| COLL | all ages | 606 | 1.00 (0.95-1.04) | 0.00 (0.00-0.00) | 1.00 (0.99-1.00) | 2.16 (2.01-2.44) | 57% (53%-60%) |
| COMP | 0-3 months | 286 | 1.21 (1.15-1.33) | 0.00 (0.00-0.01) | 0.85 (0.78-0.92) | 2.76 (2.46-3.02) | 49% (45%-54%) |
| COMP | 3-12 months | 7 | 0.83 (0.66-1.00) | 0.23 (0.12-0.37) | 0.57 (0.37-0.95) | 0.92 (0.74-1.22) | 61% (43%-80%) |
| COMP | all ages | 293 | 1.21 (1.15-1.33) | 0.00 (0.00-0.02) | 0.83 (0.76-0.92) | 2.75 (2.44-2.99) | 50% (46%-54%) |
| RENT | 0-3 months | 327 | 0.88 (0.85-0.90) | 0.42 (0.39-0.47) | 0.93 (0.89-0.95) | 1.47 (1.42-1.53) | 81% (79%-86%) |
| RENT | 3-12 months | 8 | 1.00 (0.91-1.07) | 0.87 (0.73-0.95) | 1.00 (0.96-1.05) | 1.11 (1.00-1.20) | 100% (100%-100%) |
| RENT | all ages | 335 | 0.88 (0.85-0.90) | 0.42 (0.40-0.47) | 0.93 (0.89-0.95) | 1.46 (1.41-1.52) | 82% (80%-86%) |
| TOW | 0-3 months | 192 | 0.84 (0.82-0.85) | 0.58 (0.56-0.62) | 0.98 (0.94-1.00) | 1.00 (1.00-1.00) | 95% (93%-97%) |
| TOW | all ages | 192 | 0.84 (0.82-0.85) | 0.58 (0.56-0.62) | 0.98 (0.94-1.00) | 1.00 (1.00-1.00) | 95% (93%-97%) |
| UMPD | 0-3 months | 2 | 1.21 (1.03-1.64) | 0.78 (0.06-1.14) | 0.96 (0.68-1.14) | 1.65 (1.03-3.31) | 81% (25%-100%) |
| UMPD | all ages | 2 | 1.21 (1.03-1.64) | 0.78 (0.06-1.14) | 0.96 (0.68-1.14) | 1.65 (1.03-3.31) | 81% (25%-100%) |

Reserve reviews raise the reserve about as often as they lower it, at every age. Property claims open at a
year-end later paid about what was reserved for them in aggregate (collision 1.00, comprehensive 1.21, property
damage 1.15): a total loss is reserved at its rated value until it is valued; rental reserves are a little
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
| BI | 0-3 months | 3,462 | 46% (45%-47%) | 54% (53%-55%) |
| BI | 3-12 months | 4,639 | 58% (58%-58%) | 42% (42%-42%) |
| BI | 1-2 years | 1,193 | 59% (57%-60%) | 41% (40%-43%) |
| BI | over 2 years | 198 | 60% (54%-66%) | 40% (34%-46%) |
| PD | 0-3 months | 2,892 | 47% (45%-49%) | 53% (51%-55%) |
| PD | 3-12 months | 62 | 53% (46%-61%) | 47% (39%-54%) |
| UM | 0-3 months | 108 | 51% (47%-54%) | 49% (46%-53%) |
| UM | 3-12 months | 318 | 54% (52%-56%) | 46% (44%-48%) |
| UM | 1-2 years | 99 | 58% (52%-63%) | 42% (37%-48%) |
| UM | over 2 years | 23 | 56% (46%-65%) | 44% (35%-54%) |
| MED | 0-3 months | 265 | 41% (37%-47%) | 59% (53%-63%) |
| MED | 3-12 months | 97 | 59% (58%-62%) | 41% (38%-42%) |
| COLL | 0-3 months | 3,965 | 67% (66%-68%) | 33% (32%-34%) |
| COLL | 3-12 months | 21 | 80% (70%-92%) | 20% (8%-30%) |
| COMP | 0-3 months | 1,711 | 69% (66%-71%) | 31% (29%-34%) |
| COMP | 3-12 months | 8 | 43% (14%-67%) | 57% (33%-86%) |
| RENT | 0-3 months | 2,225 | 37% (36%-38%) | 63% (62%-64%) |
| RENT | 3-12 months | 46 | 51% (46%-55%) | 49% (45%-54%) |
| UMPD | 0-3 months | 15 | 73% (64%-85%) | 27% (15%-36%) |

## 5. What is not benchmarked

Severity percentiles, limit-hit rates and the concentration of cost in the largest claims have no published US
figure on terms this data can match; section 3 reports them without a target. How variables depend on each other
(tenure and channel, age and mileage, value and total loss, claims and retention) is assumed in the generator and
reported, not validated, apart from the relationships in section 1. Model performance on held-out policies or later
years is left to the case studies: the data supports both splits (policy and date keys on every row).
