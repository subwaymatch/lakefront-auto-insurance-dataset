# Lakefront auto insurance dataset realism audit

**Coding-agent handoff · December 18, 2026 · `main` at `4920d6b891379dd6073de0a3d571e1406d53456b` · follow-up to PR #39**

This audit rebuilt `main` at `4920d6b` and compared it with the real weather in Chicago and with where claim vendors actually work. The weather data is NOAA's daily record at O'Hare. The roadside anchors are AAA's reports of cold snaps. The vendor check uses Illinois' rule on out-of-state lawyers. The default build reproduced its recorded content hash (`1dcc2c3fc3f630a9`) and passed all 431 dataset checks.

The audit found five realism gaps. Four of them have the same cause: the generator never reads the weather. Catastrophes are real storms, and crash and theft days follow Chicago police counts, which carry snow days. Nothing else does. Roadside calls are flat all year, hail and flood claims fall on calm, dry days, and the calendar loses its real days after 30 September 2026. The fifth gap is vendor geography: law firms, appraisers and salvage yards are placed in other states. All five are fixed. The fixes add a sixth item: a committed weather reference file built from NOAA, with Open-Meteo's estimate and forecast for the days NOAA has not yet published. Rebuilding five seeds after these changes turned up three latent faults, rare enough to pass the default build: a reserve review on a Sunday, a kept wreck's cover removed before the company could know the owner kept it, and a renewal offered with no car. They are fixed too (findings 7 to 9).

A case-study readiness review of the same release came in the same day (answered item by item in [review_response.md](review_response.md)). It confirmed the vendor and roadside findings independently and added four more, all fixed (11 to 14): every roadside service paid the same, which also produced a false Benford's-law signal; the good-student finding pointed the wrong way in the actual data; the Kia/Hyundai theft wave was too thin to see; and the quota share's terms never changed. Rebuilding six seeds after all the fixes turned up two more latent generator faults (10 and 15). It also found three validator checks that fail on a correct book (16 to 18). They are fixed too. [Audited commit][commit]

## Findings and acceptance criteria

| # | Finding | Evidence at `4920d6b` (default; seed 101) | After fix (default; seed 101) |
| --- | --- | --- | --- |
| 1 | Law firms, appraisers and salvage auctions are out of state or have no place in the area | No represented injury feature's plaintiff firm had a place in the seven counties (1,361 / 1,313); 790 / 855 of them were out of state. Every appraisal fee went to an appraiser with no place in the area (15,371 / 14,776), 10,510 / 7,363 out of state. 280 of 652 / 302 of 618 defense payments went out of state. Every salvage sale went to a yard outside the area (2,633 / 2,657): Indianapolis and Springfield / Des Moines, Springfield and an unplaced Chicago yard. | Every firm is in a seven-county ZIP code. All represented features (1,358 / 1,337), appraisal fees (15,358 / 15,161), defense payments (628 / 639) and salvage sales (2,710 / 2,666) go to local vendors. 91 / 97 law firms are downtown. |
| 2 | Weather reference: the generator reads no temperature, rain, snow or wind | Only the ten NOAA storms and the city's daily counts through 30 September 2026 carry real days. | `reference/weather_daily.csv` covers 2,222 days, 1 December 2020 to 31 December 2026: 2,197 observed at O'Hare (NOAA GHCN-Daily, through 6 December 2026), 12 Open-Meteo estimates and 13 forecast days, each tagged in `source`. |
| 3 | Roadside calls are flat across the year, and the service mix ignores the cold | December to February ran 1.00 / 0.96 times as many calls a day as June to August. Jump-starts were 17.6% / 16.7% of calls on days with a low of 10F or less, and 17.4% / 18.8% on days of 40F or more. | Winter runs 1.36 / 1.33 times summer. Jump-starts are 47.1% / 49.1% on cold days and 17.1% / 17.8% on mild ones. The yearly rate and the roadside band (7.81 / 7.96 a year per 100 cars) are unchanged. |
| 4 | Hail, wind and flood claims outside catastrophes ignore the day's weather | From April to September, 20.8% / 20.3% of non-catastrophe `WEATHER` claims fell on the 22% of days with thunder, hail or a 45 mph gust. 5.6% / 4.5% of `FLOOD` claims fell on the 6% of days with half an inch of rain, and 69% / 69% on days with no rain at O'Hare. | 63.7% / 64.8% of `WEATHER` claims fall on stormy days, 62.1% / 52.3% of `FLOOD` claims on rainy days, and 27% / 33% on dry ones. The monthly levels are kept. |
| 5 | Crash and theft days after 30 September 2026 ignore the weather | After the city's file ends, every day takes its weekday's average. The city's own counts show +8.5% crashes on days with half an inch of rain, +16% on snow days of 2 inches or more, and −19% thefts on snow days. | Those days take the effect of the day's weather, fitted on 2,099 days of city counts (crash R² 0.269 → 0.304, theft 0.060 → 0.096). Q4 2026 was mild at O'Hare, so the change is small this year: crash intensity on its three heavy-rain days goes from 1.04 to 1.11 times other days. |
| 6 | A loss time falls in the hour skipped when clocks spring forward, and roadside lags ignore clock changes | Claim `23-0007393` was reported at 02:45 on 12 March 2023, a time that never existed in Chicago. Roadside request and dispatch times were clock readings plus a lag, with no rule for daylight saving time. | 0 loss times and 0 roadside timestamps fall in the skipped hour. Roadside lags are elapsed minutes across both clock changes. |
| 7 | A reserve review on a Sunday (latent, found on seed 11) | Feature 293611 of claim 185940 (bodily injury, opened Saturday 23 July 2022, paid in full Monday 25 July) had a precautionary reserve review on Sunday 24 July, failing the business-day check. | The review moves to the next business day, the payment's, where none is held. No weekend review on any of the six builds. |
| 8 | A kept wreck loses its physical damage cover before the company could know the owner kept it (latent, found on seed 23) | `owner_retained_salvage` stays `N` until the car is valued, but the policy side acted on the claim's report. 37 of 174 / 33 of 159 owner-retained wrecks lost the cover before their `total_loss_date`: 35 / 26 renewals were rated without it, and 2 / 7 endorsements were booked early. | The company learns the owner kept the car the day it values it. 0 / 0 removals before `total_loss_date`, checked by a new validator check. |
| 9 | A renewal offered with no car on the policy (latent, found on seed 42) | Policy 346056 lost one car on 30 October 2026, with a replacement due 12 December, and its last car on 18 November. Its renewal was offered on 11 December for no car, and the term was cancelled for non-payment on 18 December. | A household left with no car whose replacement comes after the renewal could be offered cancels then, unless its term ends before the offer. No offer for no car on any of the six builds. |
| 10 | A renewal voided after its policy ended has no cancellation on the books (latent, found on the default seed) | Policy 126887's term was cancelled back to 12 December 2026 once the claim on its last car was reported on 21 December. Its renewal of 17 December was voided, but the void was keyed from the renewal's own date, so its cancellation was processed after the valuation date. The extract held a renewal with a `cancel_date` and no cancellation in `premium_transaction`. | The void is keyed with the expiring term's cancellation, the same day by the same hand. Every voided renewal on the six builds has its cancellation on the books. |
| 11 | A roadside call pays the same whatever it was for (case-study review 2.2) | Every service averaged $95.60 to $96.60 / $95.33 to $95.99, with 77% to 83% / 74% to 79% of each paid exactly $100. 7,162 / 6,991 towing payments of exactly $100 put a leading 1 on 35.2% / 35.0% of claim payments, against Benford's 30.1%. | A tow averages $95.49 / $95.60, 77% / 76% at the $100 limit. A jump-start averages $71 / $71, a flat tire $76 / $75, a lockout $82 / $83 (29% / 28% at the limit) and fuel delivery $72 / $73. There are 4,832 / 4,730 payments of $100, and 31.9% / 32.0% of payments lead with 1 (28.9% / 29.2% without `TOW`). |
| 12 | The good-student finding points the wrong way in the actual data, on a segment too small to show it (case-study review 1.1) | Only a child on a parent's policy could earn the discount: 1,289 / 1,218 car-years, 12% of under-25 car-years. Good students ran an actual loss ratio of 62.3% / 93.0%, against 70.4% / 70.2%. The indicated relativity was 0.936 / 0.833, and 0.996 and 0.953 on seeds 11 and 23. On seed 101 the 10% discount was too small, not too large. | Any driver under 25 in full-time school with B grades qualifies, about half of students: 2,297 / 2,213 car-years, 22% of under-25 car-years. In the truth, good students have 11% fewer at-fault crashes (was 20%). The indicated relativity is 0.958 / 0.934, and 0.934 to 0.991 on all six seeds: the filed 10% is more than the risk justifies on every seed. |
| 13 | The Kia/Hyundai theft wave is too thin to see (case-study review 1.2) | The exposed cars (about 3% of comprehensive car-years) had 9, 9, 4, 3 and 2 / 4, 16, 5, 4 and 0 whole-vehicle thefts from 2022 to 2026: 21% and 15% / 9% and 25% of all thefts in 2022 and 2023. Their attempted thefts ran at other cars' rate. | 18, 40, 11, 5 and 3 / 14, 25, 10, 6 and 3 thefts: 35% and 50% / 22% and 38% of all thefts in 2022 and 2023 (Chicago: 41% and over half). The peak is 2023 on all six seeds, and attempted thefts run 2 to 6 times other cars' rate from 2022 to 2024. |
| 14 | The quota share's terms never change (case-study review 2.4) | All five quota share treaties cede 25% with a 25% ceding commission. | The cession is 30%, 30%, 25%, 25% and 20% from 2022 to 2026, and the commission 28.0%, 26.0%, 24.5%, 26.5% and 27.5%, set at each renewal. |
| 15 | A driver killed in a crash leaves the policy before the claim's first notice (latent, found on the default seed) | Two named insureds killed in crashes (policies 146546 and 201725) had their `Insured Deceased` cancellations processed before the claims' report dates. The family's call, which is the claim's first notice, was dated from the crash and the delay drawn for it. The driver's leaving was capped at the car's removal and the term's end, so it could come first. | The call is dated the day the driver leaves, at least the day after the crash. The existing check (a destroyed car or a killed driver is taken off no earlier than first notice) passes on every build. |
| 16 | The validator flags a correct transfer then non-renewal (latent check, default seed) | Policy 62710 was moved to another company at its review on 19 March 2025, when its driver's record held only a 2023 DUI. An at-fault accident on 14 April (known 23 April) completed a review rule, and the offer of 6 May non-renewed it. On a policy in force five years the offer names the incident that gives the statutory ground, the DUI, so the check took the decision as known at the review. | The check asks whether the driver's at-fault accidents and major violations known on the review day already met a rule. It passes on all six builds, and a new negative control still fails a non-renewal resting on a record known at the review. |
| 17 | The validator misses a voided renewal whose last car left without a claim (latent check, seed 7) | Policy 185002's car was written off on 15 April 2024, reported on 5 June. Its other car was destroyed without a claim on 19 April, and the company was told that day. The term was cancelled back to 19 April once the claim was reported, and the renewal of 10 May voided. The check only matched a cancellation dated the day a written-off car left. | It also matches a cancellation processed the day a write-off in the term was reported, dated back before that day. It passes on all six builds. |
| 18 | A quarter-end reserve check fails by chance (latent check, seed 101) | Among injury features open at a quarter's end, the share on the nominal reserve never paid reached 95.1% at the end of 2023 on seed 101 (58 of 61), over the 95% bound. Across the 19 builds of this audit the worst quarter ran from 81% to 95.1%, on about 60 features a quarter. | The bound applies to each year's four quarter ends together (about 250 features). The worst year runs 78% to 85% on the six builds. A reserve that told the outcome would still fail in every year, and a quarter with either outcome missing still fails on its own. |

### 1. Place law firms, appraisers and salvage auctions where the work is

**Evidence.** `autoins/payments.py` placed only body shops, glass vendors, towing companies and medical providers in the area's ZIP codes. Every other vendor drew a city from a Midwest list (Columbus, Indianapolis, Milwaukee, Des Moines, St. Louis, Springfield, or Chicago without a ZIP) and was picked by size alone. The default build therefore had these patterns:

- **Plaintiff firms.** 790 of 1,361 represented injury features (58%) were represented by a firm in Iowa, Indiana, Missouri, Ohio or Wisconsin, and 192 (14%) by a firm in Springfield. The other 379 were with a Chicago firm that had no ZIP. Representation in an Illinois court is by Illinois-licensed lawyers. Under Ill. S. Ct. R. 707, an out-of-state lawyer appears only in a given proceeding, after filing a statement, paying a fee and associating with an Illinois attorney. Personal injury firms that take Chicago-area auto cases are overwhelmingly local. [Rule 707][r707] · [ARDC guidance][ardc707]
- **Independent appraisers.** Field appraisals were paid to appraisers in Milwaukee (7,457), Indianapolis (1,532), St. Louis (1,076), Des Moines (445) and Chicago (4,861, no ZIP). A field appraiser inspects the car where it is.
- **Defense counsel.** 280 of 652 defense payments (43%) went to firms out of state.
- **Salvage.** 1,850 of 2,633 salvage sales went to an "Indianapolis" yard, and the rest to two Springfield yards. Wrecks go to a nearby auction yard.

**Implementation.**
- `VENDOR_TYPES` now gives each type a reach: `local` (body shop, glass, towing, medical provider), `area` (independent appraiser, defense and plaintiff law firms, salvage auction) or `national` (rental company, medical review service, lienholder, other insurer).
- Area firms are placed in seven-county ZIP codes by population. Law firms go downtown with probability `DOWNTOWN_SHARE` (plaintiff 55%, defense 80%; ASSUMED). `DOWNTOWN` lists the Loop, River North, Streeterville and the West Loop.
- `_pick_vendor` picks area firms by size times `exp(-distance / AREA_REACH_MILES)`: plaintiff firms 15 miles, appraisers 12, salvage yards 25. Defense counsel is picked by size alone, since the insurer chooses panel counsel. A claimant in Woodstock (60098) is therefore represented by a nearer firm, though often still one downtown.
- National organizations keep a head-office city.
- `validate.integrity_audit_4920d6b` checks that every area vendor has a seven-county ZIP. It also checks that every represented feature, appraisal fee, defense payment and salvage sale uses one.

### 2. Add a daily weather reference

**Evidence.** The generator read no weather. Catastrophes are ten real NOAA Storm Events, and crash and theft days follow the city's daily counts, which reflect snow days indirectly. Nothing else knew whether a day was cold, wet or stormy.

**Implementation.**
- Added `scripts/build_weather_reference.py`. It downloads the daily record at Chicago O'Hare (station `USW00094846`) from NOAA's GHCN-Daily service: `TMAX`, `TMIN`, `PRCP`, `SNOW`, `WSF5`, and the thunder (`WT03`) and hail (`WT05`) flags. It writes `reference/weather_daily.csv`, one row per day from 1 December 2020 to 31 December 2026. [GHCN-Daily][ghcnd]
- NOAA publishes with a lag of about two weeks. Days after its last observation (6 December 2026) come from Open-Meteo's model estimate for past days (`source = model`) and its forecast for future days (`source = forecast`). Thunder is assumed when the forecast gust reaches 45 mph. [Open-Meteo][openmeteo]
- Downloads are cached under `reference/_cache/weather` (gitignored), and the generator reads only the committed CSV. Builds stay offline and byte-reproducible.
- Once NOAA publishes the rest of December, run `python scripts/build_weather_reference.py --refresh` to replace the model and forecast rows with observations. The script also refits and prints finding 5's coefficients for `autoins/config.py`.
- `refdata.weather_on(dates)` falls back to the calendar month's average for any day outside the file.
- The validator checks that the file covers every day from the first loss to the valuation date, and that each day is `observed`, `model` or `forecast`.

### 3. Make roadside calls follow the cold

**Evidence.** At `4920d6b`, roadside calls (cause `ROADSIDE`, 22% of all claims) had the same rate every day of the year (`ROADSIDE` config: "No season is modeled"). The dispatched service type was drawn from fixed shares (Tow 52%, Jump-Start 18%), so a −15F morning had the same jump-start share as a mild June day. Motor clubs report the opposite:

- **AAA Mid-Atlantic.** On a frigid Monday it answered nearly 3,200 calls against about 1,325 on a normal Monday (2.4 times). 55% of them were battery calls, against about 25%. [CBS Philadelphia][aaa-ma]
- **AAA Michigan.** Calls for help rose 157% in a deep freeze. [CBS Detroit][aaa-mi]
- **AAA Northeast.** Connecticut calls rose about half over a cold week, 37% of them for batteries. [NBC Connecticut][aaa-ct]
- **Battery strength.** A battery loses a third or more of its strength at freezing and about half at 0F. [AAA South Jersey][aaa-sj] · [NBC Washington][aaa-dc]

**Implementation.**
- `ROADSIDE_COLD` in `autoins/config.py`: a day's battery calls are a mild day's 18% share times `1 + 0.151 × degrees below 32F` of the day's low. The other calls are 82% times `1 + 0.00755 × degrees below 32F`. At a low of −10F this gives 2.4 times a mild day's calls, 55% of them for batteries, matching the Mid-Atlantic figures.
- `refdata._roadside_intensity` turns this into a daily intensity normalized to mean 1 over the whole years of the weather file. The yearly rate (`ROADSIDE.rate`) and the 6.5–9.5 band are unchanged. January runs 1.35 times the average day and summer about 0.91. The coldest days reach about 2.2 times: 23 January 2026, 14–15 January 2024 and 23 December 2022.
- `truth.PERIL_GROUP` maps `ROADSIDE` to its own `roadside` group in the loss calendar. Simulation, the rating fit and the answer key's expected losses all use the same intensity.
- `tables._roadside_dispatch` draws the service type from the day's low: a jump-start with the cold-adjusted battery probability, otherwise Tow, Flat Tire, Lockout or Fuel Delivery in their mild-day proportions. `ROADSIDE_SERVICE_TYPES` and `ROADSIDE_SERVICE_P` move to `autoins/config.py`.
- The validator checks that December–February runs at least 1.15 times June–August per day. It also checks that jump-starts are at least 35% of calls on days with a low of 10F or less, and at most 25% on days of 40F or more.

### 4. Put weather and flood claims on stormy and rainy days

**Evidence.** Non-catastrophe hail, wind and falling-object claims (`WEATHER`) and water damage (`FLOOD`) followed a fixed monthly curve (`WEATHER_SEASONALITY`), so any day of a month was as likely as any other. From April to September, 20.8% of `WEATHER` claims fell on stormy days at O'Hare, about the 22% that chance gives. 5.6% of `FLOOD` claims fell on days of half an inch of rain or more, and 69% on days with no rain at all.

**Implementation.**
- `WEATHER_DAY` (ASSUMED) weights a day 0.25. It adds 1 for thunder, 2 for hail, and 1 for each 10 mph of the strongest gust above 40 mph.
- `FLOOD_DAY` (ASSUMED) weights a day 0.05 plus 3 for each inch of rain above half an inch, capped at 3 inches.
- `refdata._month_normalized` divides each day's weight by its calendar month's average over the whole years in the file. Each month keeps the level `WEATHER_SEASONALITY` gives it, while a stormy June has more claims than a calm one.
- `FLOOD` gets its own `flood` group in `truth.PERIL_GROUP`.
- Dry days at O'Hare keep some flood weight. Flash floods are local, so a dry day at the airport can still flood an underpass elsewhere in the seven counties.
- The validator checks that, from April to September, stormy days carry at least twice their share of `WEATHER` claims. It also checks that rainy days carry at least 40% of `FLOOD` claims.

### 5. Carry the weather into crash and theft days after the city's file ends

**Evidence.** `reference/daily_index.csv` holds the city's daily crash and theft counts relative to their month's average. It ends on 30 September 2026, because police reports for the latest weeks are still arriving. After that, `refdata._daily_index` gave each day its weekday's average, so the last quarter of 2026 had no rainy, snowy or cold days. The city's counts show real effects, measured against the O'Hare file over 2021 to September 2026:

| Day type | Days | Crashes vs other days | Thefts vs other days |
| --- | ---: | ---: | ---: |
| Half an inch of rain or more, no snow | 117 | +8.5% | +0.8% |
| 2 inches of snow or more | 29 | +16.2% | −19.1% |
| A low of 0F or below | 26 | −5.1% | −10.8% |

**Implementation.**
- `scripts/build_weather_reference.py` fits the log of each day's index on weekday, holiday and weather terms: inches of snow (capped at 6), a snow day, inches of rain on a day without snow (capped at 2), and tens of degrees of the low below 20F. The fit covers the 2,099 days that both files hold.
- The fitted coefficients (`DAILY_WEATHER_EFFECT`, TUNED) are committed in `autoins/config.py`:
  - Crash: +4.0% per inch of snow, +1.4% on a snow day, +7.2% per inch of rain.
  - Theft: −7.0% per inch of snow, +3.5% on a snow day, −4.5% per 10F of cold.
- For days after the city's file, `refdata._daily_index` multiplies the weekday average by the day's effect, divided by its average over the covered days. The level is unchanged.
- Q4 2026 was mild and fairly dry at O'Hare: three days with half an inch of rain (1 October, 15 October, 6 December) and 0.9 inches of snow in Open-Meteo's estimate for mid-December, with none in the forecast. The weather-adjusted crash intensity on those three days goes from 1.04 to 1.11 times other days, after removing the weekday pattern. Snow and deep cold would move these days more.
- To bring October to December 2026 in from the city's real counts, rerun `scripts/build_calendar_reference.py` once the reports are complete.

### 6. Respect Chicago's clock changes

**Evidence.**
- **Skipped hour.** Loss times are clock readings drawn from Chicago's hour-of-day profile. On the second Sunday of March the hour from 2:00 to 2:59 does not exist, yet claim `23-0007393` (`NAF`) has `loss_time = 02:45` on 12 March 2023.
- **Roadside lags.** Roadside `request_timestamp` and `dispatch_timestamp` were the loss time plus a lag in minutes, with no adjustment for daylight saving time. A call at 1:55 on a spring-forward night with a 10-minute lag would read 2:05.

**Implementation.**
- `refdata.dst_change(dates)` returns +1 on spring-forward days, −1 on fall-back days and 0 otherwise. `refdata.local_clock(dates, minutes)` converts elapsed minutes since midnight to the clock reading.
- `tables._loss_times` moves a 2:xx loss on a spring-forward day to 3:xx.
- `tables._roadside_dispatch` adds the request and dispatch lags as elapsed time and converts them back to clock readings.
- `validate._elapsed_minutes` recovers elapsed lags from clock readings. It is exact in spring. In autumn it takes the shortest reading of the repeated 1:00–1:59 hour.
- The roadside timestamp check from the `f737a00` audit now uses elapsed lags. A new check finds no loss time or timestamp in the skipped hour.

### 7 to 9. Latent faults found on the five-seed spread

Validating seeds 7, 11, 23 and 42 after findings 1 to 6 (`scripts/seed_spread.py`) failed three record-level checks, one seed each. Each fault was already in the code at `4920d6b`; the changed claims draws only brought a case to light.

- **7. A Sunday review.** `claims._presentation` draws the review that cuts a precautionary injury reserve between the day after the feature opens and the day before it is paid. A feature opened on a Saturday and paid on the Monday leaves only the Sunday, and `cal.business_between` keeps a day it cannot move into the window. The review now rolls to the next business day. That is the payment's day, where the review is not held, because the payment settles the feature.
- **8. A salvage title known too soon.** `simulate._simulate_rows` marked a kept wreck known to the company from the claim's first notice. The claim side, since the `v1.1.19` audit, shows the owner keeping the wreck only once the company has valued the car (`total_loss_date`, 3 to 10 business days after the feature opens), because the choice is made at the settlement. The policy side now follows the claim: the cover comes off at the first renewal rated on or after the valuation day, a renewal rated between the offer and the renewal date is revised that day, and one already in force is adjusted back to its start that day. `integrity_audit_v1112` reads `total_loss_date` in place of `report_date`. A new check in `integrity_audit_4920d6b` requires every `Physical Damage Removed (Salvage Title)` endorsement to follow the valuation of an owner-retained total loss on the policy. The dictionary (`owner_retained_salvage`, `written_premium`, `change_reason`) and `docs/limitations.md` say so.
- **9. An offer for no car.** A household left with no car cancels the policy the day the last car goes, unless a replacement arrives before the renewal can be offered (45 days ahead) or no offer is to be made. The second exception took any term due to end early, a non-payment cancellation say, as making no offer, even when the cancellation came after the offer. Now only a term ending by the earliest offer day counts.

### 10. A voided renewal keyed with its expiring term's cancellation

Found on the default seed after findings 1 to 9. A policy whose last car is written off is cancelled from the day after, once the claim is reported. If its renewal has already been written, the renewal is voided too, cancelled from its first day. `tables._transactions` keyed each cancellation from its own term's dates. The renewal's void could therefore be processed weeks after the expiring term's cancellation, and for policy 126887 that put it after the valuation date. The renewal of 17 December 2026 showed a `cancel_date` in `policy_term` but had no cancellation in the ledger. The void is now keyed together with the expiring term's cancellation, as one clerk would process both on the same day.

### 11. A roadside call costs what its service does

**Evidence.** Every roadside call drew its cost from the towing distribution, whatever the dispatch record said it was for. A jump-start, a lockout and a tow each averaged about $96, and about four in five of each were paid the full $100 limit. The service on `roadside_dispatch` was drawn separately, in `tables`, after the cost was settled. State Farm puts a jump-start or a flat-tire change without coverage at $50 to $100, a lockout at $50 to $150, and fuel delivery at about $50 to $70 plus the fuel. A tow normally costs more than those. [State Farm][sf-roadside] · [CostHelper][costhelper]

The flat $100 payments also skewed Benford's law. 35% of claim payments led with a 1 against Benford's 30.1%, a false positive for any audit exercise. Without the `TOW` coverage, 28.8% did.

**Implementation.**
- `truth.simulate` draws the service with the call (`refdata.roadside_service`): a jump-start with the day's cold-adjusted battery share, otherwise the mild-day mix. `tables._roadside_dispatch` copies it to `roadside_dispatch.service_type`, so the record and the payment agree.
- `truth.roadside_cost` prices a tow from `TOW_COST` (median $135, ASSUMED). The other services come from `ROADSIDE_SERVICE_COST` (lognormal medians $70 to $85, anchored on State Farm's ranges, never under $50), and every call is paid up to the $100 limit.
- `truth.expected_roadside` uses the window's share of battery calls (`roadside_battery_share`), so the answer key's expected cost follows the cold as the calls do. Rating uses the year's average.
- New check 7 in `integrity_audit_4920d6b`: tows pay more on average than every other service, most tows are paid the full limit, and fewer than a quarter of other calls are. A negative control that pays every dispatched call $100 fails it.
- The 4,800 payments of exactly $100 that remain are tows at the limit, a spike any book with a limit has. The README's "What to tell students before an assignment" says to test Benford's law by coverage or without `TOW`.

### 12. A good-student finding that shows in the data

**Evidence.** The README's planted finding says the 10% good-student discount is more than the risk justifies. Only a child on a parent's policy could earn it, with B grades 40% of the time. The segment was 1,289 car-years in the default run, and its actual loss ratio pointed the other way (62.3% against 70.4%; 71.6% against 85.3% under 20). The fitted relativity moved with the seed: 0.936 on the default, but 0.833 on seed 101, where the discount was too small rather than too large. The truth's effect, 20% fewer at-fault crashes, was larger than the filed discount, so the finding depended on which drivers held it.

**Implementation.**
- `population` and `simulate` give B grades to any driver (`GOOD_STUDENT_GRADES_P` = 0.50, loosely anchored on the national high-school GPA of about 3.1). The discount still needs full-time school and an age under 25 (`truth.good_student`), so a young named insured or spouse in college can earn it, as real plans allow. [NCES via Education Week][nces-gpa]
- `GOOD_STUDENT_FACTOR` = 0.89 (ASSUMED: about 11% fewer at-fault crashes). The filed 10% is then more than the risk justifies, by about 3 to 9 points on every seed.
- Good students are now 22% of under-25 car-years. The finding is a few points of loss ratio on about 2,300 car-years, so the README now says where to see it: in `relativities_indicated`, and in the answer key's expected loss ratio within an age band. Claim luck on a segment this size moves one run's actual loss ratio by more than the gap.

### 13. A Kia/Hyundai theft wave the size of Chicago's

**Evidence.** The multiplier on the exposed cars (2011 to 2021 Kias and Hyundais without an immobilizer) was stylised at 4 to 6. That gave single-digit thefts a year, and the peak year moved from seed to seed. Attempted thefts were not touched, though a failed attempt (a broken column or window) is a claim too. The city's lawsuit says these cars were 41% of 2022's thefts while they were 7% of its vehicles, and over half of 2023's. Thefts of them fell once the software update spread. [WTTW][wttw-kh] · [CBS Chicago][cbs-kh] · [CBS Chicago][cbs-kh2]

**Implementation.**
- `KIA_HYUNDAI_THEFT` is 1.6, 10, 16, 7, 4 and 2.5 from 2021 to 2026, anchored on those shares. The exposed cars are about 3% of the book's comprehensive car-years (the seven counties, not the city).
- `KIA_HYUNDAI_PERILS` applies the wave to whole-vehicle theft, and to attempted theft (`THEFT_PARTIAL`) through a `theft_kh_attempt` calendar group. That group carries 30% of the wave's excess (`KIA_HYUNDAI_ATTEMPT_SHARE`, ASSUMED). With the full multiplier on attempts, comprehensive severity fell out of its national band (1.18 against 0.85 to 1.15).
- Simulation, the rating fit and the answer key use the same groups.
- The exposed cars now take 35% and 50% of the default run's whole-vehicle thefts in 2022 and 2023. The peak is 2023 on all six seeds.

### 14. Quota share terms that change at renewal

**Evidence.** All five quota share treaties ceded 25% with a 25% commission, which read as a placeholder.

**Implementation.** `reinsurance.QUOTA_SHARE_TERMS` sets each treaty year's cession and commission (ASSUMED): 30% in 2022 and 2023, 25% in 2024 and 2025 and 20% in 2026, as the non-standard company's surplus grows. The commission is 28.0%, 26.0%, 24.5%, 26.5% and 27.5%: cut at the renewals after personal auto's poor 2022 and 2023, as reinsurers did, and restored as results recover. `qs_terms(year)` feeds the treaty table, ceded premium and commission, recoveries, ceded case and bulk reserves, and the net held. A claim's share is its accident year's treaty.

### 15. A crash death's first notice

Found on the default seed while validating finding 14. When a crash kills a driver, the family's call is the claim's first notice, and the driver leaves the policy then. The call was dated the day after the crash plus the delay drawn for it. The leaving day was the same, but capped at the car's removal and at the term's end. When the cap applied, the `Insured Deceased` cancellation was processed before the claim was reported (policies 146546 and 201725). The call is now dated the day the driver leaves, at least the day after the crash (`simulate`). The fault was in the code at `4920d6b`; the changed draws only brought a case to light.

### 16 to 18. Validator checks that fail on a correct book

The six-seed rebuild after findings 10 to 15 failed three checks, one seed each. On each failing case the generator was right and the check too narrow, so the checks were fixed, not the data.

- **16. A transfer, then a non-renewal (`integrity_audit_v1119_policies`, check 4).** A policy the pre-renewal review moves to another company must not then be non-renewed on a record the company knew at the review. The check read the known date of the incident the offer names. On a policy in force five years, that is the incident giving the statutory ground (215 ILCS 5/143.19.1), which can be older than the incident that completed the rule. Policy 62710's DUI was known in 2023, but the at-fault accident that, with it, met "an at-fault accident and a major violation in three years" came after the review. The check now counts the driver's at-fault accidents and major violations known on the review day, and fails only when they already met a rule. `tests/test_audit_v1119_policies.py` adds a negative control (a record complete before the notice fails) and the 62710 case (completed after it passes).
- **17. A voided renewal after a car left without a claim (`integrity_audit_v1112`).** Every renewal cancelled from its first day must belong to a term cancelled back to the day after its last car was written off, with the claim reported after the renewal date. Policy 185002 lost its last car without a claim on 19 April 2024, four days after a write-off reported only on 5 June. Its term was cancelled back to 19 April on 5 June, so no write-off fell on the cancellation day. The check now also takes a term whose cancellation was processed the day a write-off in it was reported, dated back before that day.
- **18. The quarter-end reserve purity (`integrity_audit_v1118_reserves`).** Among injury features on at-fault crashes open at a quarter's end, neither side of the nominal-reserve split may be 95% one outcome. A quarter's nominal side holds about 60 features, so the worst of 19 quarters ranged from 81% to 95.1% across this audit's 19 builds; seed 101 crossed the bound at the end of 2023 (58 of 61 never paid). Across all its quarters that seed's nominal side is 79% unpaid, against 74% to 77% on the others. The bound now applies to each year's four quarter ends together, about 250 features. A quarter with either outcome missing still fails on its own, and the detail still reports the worst single quarter.

## Build and regression evidence

Built with Python 3.13, NumPy 2.5.3 and pandas 3.0.5 over January 1, 2022 through December 31, 2026. Two default builds from the final tree produced byte-identical output. The "after" columns are the final tree, with every finding above fixed.

| Measure | Default seed `20250101`, before | Default, after | Seed `101`, before | Seed `101`, after |
| --- | ---: | ---: | ---: | ---: |
| Policies | 43,368 | 43,368 | 43,368 | 43,368 |
| Policy terms | 197,908 | 196,863 | 197,485 | 197,650 |
| Exposure rows | 456,290 | 454,467 | 453,774 | 454,983 |
| Claims including roadside | 30,400 | 30,484 | 30,166 | 30,340 |
| Roadside calls / with a dispatch record | 6,902 / 6,071 | 6,738 / 5,886 | 6,806 / 5,985 | 6,851 / 5,967 |
| Claim features | 48,200 | 48,548 | 47,702 | 48,229 |
| Claim payments | 70,287 | 70,951 | 69,441 | 70,418 |
| Reserve transactions | 126,950 | 128,476 | 125,622 | 127,164 |
| Billing invoices | 856,262 | 850,998 | 854,730 | 860,673 |
| GL journal lines | 8,159 | 8,138 | 8,154 | 8,119 |
| Claims staff | 37 | 40 | 38 | 38 |
| Overall accident-year loss ratio | 70.3% | 70.9% | 70.4% | 69.0% |
| Non-catastrophe incurred against expected | 1.000 | 1.005 | 0.999 | 0.999 |
| Content hash | `1dcc2c3fc3f630a9` | `7f011f7bf5138135` | `bb46deb4c46fe0fa` | `41207358b938e26e` |
| Operating-table hash | `289d3bae304f7558` | `9fad773c6d8a5e45` | `ac57e08ac931eeec` | `12e44b16121231e6` |
| Answer-key hash | `4690ed8548b37520` | `7486e645beac5890` | `ca9f5fd3eadf15d6` | `08d5917c142423e0` |
| Validator | 431 passed, 0 warnings | 438 passed, 0 warnings | 431 passed, 0 warnings | 438 passed, 0 warnings |

Seeds 7, 11, 23 and 42, built from the final tree, also pass all 438 checks with no warnings (content hashes `216f884fcc7890a5`, `5d1b71890ae17ba4`, `cf99e197c7ba4d22` and `bff79d950b6cfbcf`). Their figures are in [benchmarks.md](benchmarks.md), section 2.

The unit test run finished with 446 passed, 2 skipped and 0 failed. Four existing tests needed a fix:

- `test_uninsured_and_underinsured_motorist_are_told_apart` required every underinsured feature to show the other insurer's payment. Since the a43648e audit, that payment stays blank until the other insurer tenders, and the reshuffled small test build has one such feature still awaiting tender at the valuation date. The test now checks the documented rule: blank only while the tender is still to come, with no loss paid and the feature open.
- `WriteOffChronologyTest` needs a small book that holds both a write-off reported before the renewal and one reported after it. Its seed (19) no longer had both. Of seeds 19 to 29 only 28 does, and the fixture now uses it.
- `PairedRenewalTest` expected a kept wreck to lose its cover from the claim's report. Under finding 8 the company learns of it on the day it values the car, and the test now expects that day.
- `LedgerExtensionTest` assumed a 25% cession and a 25% commission in every year. It now takes each year's terms from the treaty (finding 14).

`tests/test_audit_4920d6b.py` (20 tests) covers the clock-change helpers and the validator's recovery of elapsed lags, the weather file and its sources, and the AAA anchors (2.2–2.6 times the calls and 50–60% batteries at −10F). It also tests mean-1 normalization of the roadside, storm and rain intensities, area and national vendor placement, the Woodstock distance check against size-only picks, and the review's fixes: roadside pay by service and the season's share of battery calls in the expected cost, good grades for any young student, the Kia/Hyundai wave reaching attempts with its peak in 2023, and the quota share's yearly terms. Five negative controls must fail the validator: a Des Moines plaintiff firm, a weather file missing 4 July 2024, a salvage-title endorsement with no kept wreck, every dispatched roadside call paid $100, and a loss at 02:30 on 9 March 2025. `tests/test_audit_v1119_policies.py` adds two tests for finding 16: a transfer and then a non-renewal on a record the company knew at the review fails, and one on an incident learned after the review passes.

Other headline figures move within noise. The accident-year expected loss ratios for 2022–2026 move by 0.0–0.4 points. Roadside claims from 2022 on went from 6,862 to 6,700; the roadside intensity averages 0.96–1.04 by year, so that shift is sampling noise. The overall loss ratio moves from 70.3% to 70.9% on the default and from 70.4% to 69.0% on seed 101; across five seeds it runs from 69.1% to 74.4%, the highest (seed 23) with non-catastrophe losses 1.047 times expected, inside the validator's band. The tables of [benchmarks.md](benchmarks.md) sections 2 to 4 are regenerated from these builds.

[commit]: https://github.com/subwaymatch/lakefront-auto-insurance-dataset/commit/4920d6b891379dd6073de0a3d571e1406d53456b
[r707]: https://www.illinoiscourts.gov/rules/supreme-court-rules?a=vii
[ardc707]: https://registration.iardc.org/attyreg/Registration/Registration_Department/FAQs/registration/regdept/rule707.aspx
[ghcnd]: https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily
[openmeteo]: https://open-meteo.com/en/docs
[aaa-ma]: https://www.cbsnews.com/philadelphia/news/aaa-mid-atlantic-reports-nearly-3200-roadside-assistance-requests-on-monday
[aaa-mi]: https://www.cbsnews.com/detroit/news/aaa-michigan-calls-for-help-up-157-amid-deep-freeze/
[aaa-ct]: https://www.nbcconnecticut.com/news/local/aaa-battery-issues-increased-with-cold-weather-spell-in-connecticut/3695111/?amp=1
[aaa-sj]: https://southjersey.aaa.com/digital-publication/winters-number-one-vehicle-failure-the-battery
[aaa-dc]: https://www.nbcwashington.com/local/dc-wtop-extreme-cold-takes-a-toll-on-cars/41195/?amp=1
[sf-roadside]: https://www.statefarm.com/simple-insights/auto-and-vehicles/how-roadside-assistance-coverage-may-save-you-money
[costhelper]: https://cars.costhelper.com/emergency-road-service-assistance-cost.html
[nces-gpa]: https://www.edweek.org/teaching-learning/12th-graders-took-harder-courses-and-got-higher-gpas-but-test-scores-fell-what-gives/2022/03
[wttw-kh]: https://news.wttw.com/node/45251
[cbs-kh]: https://www.cbsnews.com/chicago/news/chicago-vehicle-thefts-dropping-thieves-kia-hyundai
[cbs-kh2]: https://www.cbsnews.com/chicago/news/kia-hyundai-theft-data
