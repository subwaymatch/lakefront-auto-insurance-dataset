"""The fixes of the audit of 4920d6b:
1. Law firms, field appraisers and salvage yards work in the seven counties (payments.VENDOR_TYPES reach "area",
   DOWNTOWN_SHARE, AREA_REACH_MILES), where they had head offices in Columbus, Des Moines, Milwaukee and St. Louis.
2. Chicago's daily weather at O'Hare (reference/weather_daily.csv, scripts/build_weather_reference.py): NOAA
   observations, and Open-Meteo's estimate and forecast for the days NOAA has not published, marked as such.
3. Roadside calls and their service mix follow the cold (config.ROADSIDE_COLD, refdata.roadside_calls).
4. Hail, wind and water damage outside the catastrophes on the days storms and heavy rain came through
   (config.WEATHER_DAY, FLOOD_DAY, refdata._month_normalized).
5. Crash and theft days after the city's file ends move with the weather (config.DAILY_WEATHER_EFFECT).
6. No loss or dispatch time in the hour the clocks skip in spring, and dispatch lags kept in elapsed time across
   both clock changes (refdata.dst_change, local_clock; validate._elapsed_minutes).
Latent faults the five-seed spread turned up:
7. A precautionary injury reserve review never falls at a weekend: a feature opened on a Saturday and paid on the
   Monday has no business day between, and its review went to the Sunday (claims._presentation).
8. A car its owner kept after a total loss loses its physical damage cover once the company has valued it (the
   claim's total_loss_date, when owner_retained_salvage shows), not on the claim's report (simulate._simulate_rows).
9. A household that lost its last car, a replacement for an earlier one still to come after the renewal could be
   offered, cancels then even if its term was to end later for non-payment: no renewal offer for no car.
10. A renewal voided because its policy was cancelled before it took effect has the cancellation on the books by
   the voiding (tables._transactions keys it with the expiring term's).
The case-study review of the 4920d6b release:
11. A roadside call costs what its service does (config.ROADSIDE_SERVICE_COST): a tow is usually paid the full
   towing limit and a jump-start, flat tire, lockout or fuel delivery less; the service is drawn with the call
   (refdata.roadside_service), and the expected cost follows the window's share of cold-day battery calls
   (truth.expected_roadside).
12. Any driver under 25 in full-time school with B grades earns the good-student discount, not only a child on a
   parent's policy, at about half of students (config.GOOD_STUDENT_GRADES_P).
13. The Kia/Hyundai theft wave is anchored on Chicago's and HLDI's figures and reaches attempted thefts too
   (config.KIA_HYUNDAI_THEFT, KIA_HYUNDAI_PERILS).
14. The quota share's cession and commission change as the treaty renews (reinsurance.QUOTA_SHARE_TERMS).

Run with:  python -m unittest discover -s tests"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import validate  # noqa: E402
from autoins import config as C  # noqa: E402
from autoins import claims, payments, refdata, reinsurance, truth  # noqa: E402
from autoins.pipeline import generate  # noqa: E402


def _d(*s) -> np.ndarray:
    return np.array(s, dtype="M8[D]")


class ClockChangeTest(unittest.TestCase):
    """refdata.dst_change and local_clock, and the validator's own reading of elapsed time (finding 6)."""

    def test_days_the_clocks_change(self) -> None:
        got = refdata.dst_change(_d("2024-03-10", "2024-11-03", "2024-03-17", "2025-03-09", "2025-11-02", "2026-03-08",
                                    "2026-11-01", "2026-03-01"))
        self.assertEqual(got.tolist(), [1, -1, 0, 1, -1, 1, -1, 0])
        dates = pd.Series(["2024-03-10", "2024-11-03", "2024-03-17"])
        self.assertEqual(validate._dst_change(dates).tolist(), [1, -1, 0])

    def test_local_clock_skips_and_repeats_an_hour(self) -> None:
        spring, fall, plain = _d("2026-03-08"), _d("2026-11-01"), _d("2026-06-07")
        self.assertEqual(refdata.local_clock(spring, [100, 125, 1379]).tolist(), [100, 185, 1439])
        self.assertEqual(refdata.local_clock(fall, [100, 130, 1499]).tolist(), [100, 70, 1439])
        self.assertEqual(refdata.local_clock(plain, [125]).tolist(), [125])

    def test_validator_recovers_elapsed_lags_across_the_change(self) -> None:
        r = np.random.default_rng(7)
        for day in ("2026-03-08", "2026-11-01"):
            start = r.integers(60, 120, 400)                       # 1:00 to 1:59, before the change
            lag = r.integers(1, 71, 400)
            clock = refdata.local_clock(_d(day), start + lag)
            a = pd.to_datetime(pd.Series([f"{day} {m // 60:02d}:{m % 60:02d}" for m in start]))
            b = pd.Series(pd.Timestamp(day) + pd.to_timedelta(clock, unit="min"))
            got = validate._elapsed_minutes(a, b).to_numpy()
            if day == "2026-03-08":                                # spring: every reading is unambiguous
                self.assertTrue((got == lag).all(), day)
                self.assertFalse((b.dt.hour == 2).any())
            else:                                                  # fall: 1:00 to 1:59 comes twice; the shortest
                self.assertTrue(((got == lag) | (got == lag - 60)).all() and (got >= 0).all(), day)
                past = ((b.dt.hour >= 2) | (b < a)).to_numpy()     # readings only the second hour explains
                self.assertTrue((got[past] == lag[past]).all(), day)


class WeatherFileTest(unittest.TestCase):
    """reference/weather_daily.csv (finding 2)."""

    def test_covers_the_simulated_years_with_marked_sources(self) -> None:
        w = refdata.weather()
        days = pd.date_range(C.WARM_UP_FROM, "2026-12-31")
        self.assertTrue(days.isin(w.index).all())
        self.assertTrue(w["source"].isin(["observed", "model", "forecast"]).all())
        self.assertGreater((w["source"] == "observed").mean(), 0.95)
        self.assertTrue((w["tmax_f"] >= w["tmin_f"]).all())
        # the cold snaps the roadside model is anchored on are in it as observed
        self.assertLessEqual(int(w.loc["2024-01-15", "tmin_f"]), -5)
        self.assertEqual(w.loc["2024-01-15", "source"], "observed")

    def test_a_day_outside_the_file_takes_its_month_average(self) -> None:
        wx = refdata.weather_on(_d("2031-07-15", "2023-07-15"))
        july = refdata.weather()
        july = july[july.index.month == 7]
        self.assertAlmostEqual(wx["tmax_f"][0], july["tmax_f"].mean())
        self.assertFalse(wx["thunder"][0])
        self.assertEqual(wx["tmax_f"][1], refdata.weather().loc["2023-07-15", "tmax_f"])


class WeatherIntensityTest(unittest.TestCase):
    """The weather-driven loss calendars (findings 3 to 5)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.base = refdata._whole_years(refdata.weather())
        cls.dates = cls.base.index.to_numpy().astype("M8[D]")

    def test_roadside_calls_on_a_deep_freeze_match_the_aaa_anchors(self) -> None:
        battery, other = refdata.roadside_calls(np.array([-10.0, 40.0]))
        total = battery + other
        self.assertAlmostEqual(total[1], 1.0)                                  # a mild day is the reference
        self.assertAlmostEqual(battery[1] / total[1], 0.18)
        self.assertTrue(2.2 <= total[0] <= 2.6, total[0])                     # AAA Mid-Atlantic: 2.4 times
        self.assertTrue(0.50 <= battery[0] / total[0] <= 0.60, battery[0] / total[0])   # 55% batteries

    def test_roadside_intensity_averages_one_and_peaks_in_winter(self) -> None:
        x = np.add(*refdata._roadside_intensity(self.dates))
        self.assertAlmostEqual(float(x.mean()), 1.0, places=9)
        by_month = pd.Series(x).groupby(self.base.index.month.to_numpy()).mean()
        self.assertGreater(by_month[[12, 1, 2]].mean() / by_month[[6, 7, 8]].mean(), 1.2)
        self.assertEqual(truth.PERIL_GROUP["ROADSIDE"], "roadside")

    def test_storm_and_rain_weights_keep_each_months_level(self) -> None:
        for weight in (refdata._storm_weight, refdata._rain_weight):
            x = refdata._month_normalized(weight, self.dates)
            by_month = pd.Series(x).groupby(self.base.index.month.to_numpy()).mean()
            self.assertTrue(np.allclose(by_month.to_numpy(), 1.0), weight.__name__)
        self.assertEqual(truth.PERIL_GROUP["FLOOD"], "flood")
        self.assertEqual(truth.PERIL_GROUP["WEATHER"], "weather")

    def test_storm_and_rain_days_draw_the_claims(self) -> None:
        wx = refdata.weather_on(self.dates)
        summer = self.base.index.month.isin([6, 7, 8])
        storm = refdata._month_normalized(refdata._storm_weight, self.dates)
        rain = refdata._month_normalized(refdata._rain_weight, self.dates)
        stormy = wx["thunder"] | wx["hail"] | (wx["gust_mph"] >= 45)
        self.assertGreater(storm[summer & stormy].sum() / storm[summer].sum(), 0.5)
        wet = wx["prcp_in"] >= 0.5
        self.assertGreater(rain[summer & wet].sum() / rain[summer].sum(), 0.6)
        # a day dry at O'Hare still draws some (a storm can flood one suburb and miss the airport), but much less
        self.assertLess(rain[summer & (wx["prcp_in"] == 0)].mean(), 1 / 3)

    def test_crash_days_after_the_city_file_move_with_the_weather(self) -> None:
        idx = pd.read_csv(C.REFERENCE_DIR / "daily_index.csv", parse_dates=["date"]).set_index("date")
        last = idx.index.max()
        cal = refdata.Calendar(start=np.datetime64("2026-01-01"), valuation_day=364, horizon=365)
        dates = cal.date(np.arange(365))
        crash, theft = refdata._daily_index(cal, dates)
        known = pd.DatetimeIndex(dates) <= last
        self.assertTrue(np.allclose(crash[known], idx["crash_index"].reindex(pd.DatetimeIndex(dates[known])).to_numpy()))
        # a heavy-rain day after the file ends gets more crashes than its weekday average; snow fewer thefts
        self.assertGreater(float(refdata._weather_effect("crash", _d("2026-10-01"))[0]), 1.05)
        snowy = refdata.weather_on(_d("2024-01-12"))["snow_in"][0]
        self.assertGreater(snowy, 3)
        self.assertLess(float(refdata._weather_effect("theft", _d("2024-01-12"))[0]), 1.0)


class VendorPlacementTest(unittest.TestCase):
    """Law firms, field appraisers and salvage yards in the seven counties (finding 1)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = C.Config()
        cls.ref = refdata.load(cls.cfg)
        cls.v = payments.vendors(cls.cfg, cls.ref)

    def test_area_firms_have_a_zip_in_the_area_and_national_ones_do_not(self) -> None:
        reach = {k: r for k, (_, r, _, _) in payments.VENDOR_TYPES.items()}
        for vtype, rows in self.v.groupby("vendor_type"):
            if reach.get(vtype) in ("local", "area"):
                self.assertTrue((rows.zi >= 0).all() and (rows.state == "IL").all(), vtype)
            elif vtype in reach:
                self.assertTrue((rows.zi < 0).all(), vtype)
        law = self.v[self.v.vendor_type.isin(["Plaintiff Law Firm", "Defense Law Firm"])]
        downtown = law.zip.isin(payments.DOWNTOWN)
        self.assertTrue(0.45 <= downtown.mean() <= 0.75, downtown.mean())
        self.assertGreater(downtown[law.vendor_type == "Defense Law Firm"].mean(),
                           downtown[law.vendor_type == "Plaintiff Law Firm"].mean())

    def test_a_suburban_claimant_retains_a_nearer_firm_than_size_alone_would_give(self) -> None:
        z = self.ref.zips
        far = int(np.flatnonzero(z.zip.to_numpy() == "60098")[0])          # Woodstock, McHenry County
        lat, lon = z.lat.to_numpy(), z.lon.to_numpy()
        miles = lambda zi: 69 * np.hypot(lat[far] - lat[zi], (lon[far] - lon[zi]) * 0.745)
        picks = payments._pick_vendor(self.v, "Plaintiff Law Firm", np.full(4000, far), self.ref, np.random.default_rng(3))
        firms = self.v.set_index("vendor")
        near = miles(firms.loc[picks, "zi"].to_numpy())
        law = self.v[self.v.vendor_type == "Plaintiff Law Firm"]
        by_size = np.average(miles(law.zi.to_numpy()), weights=law["size"].to_numpy())
        self.assertLess(near.mean(), by_size - 8)      # distance matters...
        self.assertGreater((near > 40).mean(), 0.1)    # ...but downtown firms still take a share of far suburbs


class PresentationReviewTest(unittest.TestCase):
    """claims._presentation: the review that cuts a precautionary injury reserve falls on a business day."""

    def test_a_weekend_opening_paid_on_the_monday_has_no_sunday_review(self) -> None:
        cal = refdata.Calendar(start=np.datetime64("2022-01-01"), valuation_day=1000, horizon=1001)
        sat = int((np.datetime64("2022-07-23") - cal.start).astype(int))       # a Saturday
        n = 400
        f = pd.DataFrame(dict(nominal=np.ones(n, dtype=bool), open_day=np.full(n, sat), cvg="BI", at_fault=True,
                              paid=np.full(n, 5_000.0), notice=np.full(n, sat)))
        settled = np.full(n, sat + 2, dtype=np.int64)                         # the Monday's final payment
        start, end, change, cut, raised = claims._presentation(f, settled, cal, np.random.default_rng(3), settled.copy())
        self.assertTrue(cut.any())
        self.assertTrue(cal.is_business(change).all())
        # (the review goes to the payment's day, which settles the feature: no review is held between)
        self.assertTrue((change[cut] >= settled[cut]).all())
        # a weekday opening keeps its drawn day inside the window, as before
        mon = sat + 2
        f2 = f.assign(open_day=mon, notice=mon)
        settled2 = np.full(n, mon + 40, dtype=np.int64)
        _, _, change2, cut2, _ = claims._presentation(f2, settled2, cal, np.random.default_rng(3), settled2.copy())
        self.assertTrue(cal.is_business(change2).all())
        self.assertTrue(((change2 > mon) & (change2 < settled2)).all())


class CaseStudyReviewTest(unittest.TestCase):
    """The case-study review's findings fixed in the generator (11 to 14)."""

    def test_roadside_pay_depends_on_the_service(self) -> None:
        z = np.random.default_rng(1).standard_normal(20_000)
        paid = {k: np.minimum(truth.roadside_cost(np.full(len(z), k), z), C.TOWING_LIMIT) for k in C.ROADSIDE_SERVICE_TYPES}
        self.assertGreater((paid["Tow"] >= C.TOWING_LIMIT).mean(), 0.7)
        for k in C.ROADSIDE_SERVICE_COST:
            self.assertLess(paid[k].mean(), paid["Tow"].mean() - 10, k)
            self.assertLess((paid[k] >= C.TOWING_LIMIT).mean(), 0.35, k)
            self.assertGreaterEqual(paid[k].min(), C.ROADSIDE_SERVICE_COST[k]["least"], k)
        # the averages the expected cost uses are the paid means at the mild-day mix
        self.assertAlmostEqual(truth.ROADSIDE_PAID_BATTERY, paid["Jump-Start"].mean(), delta=1.0)
        self.assertLess(truth.ROADSIDE_PAID_BATTERY, truth.ROADSIDE_PAID_OTHER)

    def test_service_follows_the_cold_and_the_expected_cost_with_it(self) -> None:
        u = np.random.default_rng(2).random(20_000)
        cold = refdata.roadside_service(np.full(len(u), np.datetime64("2024-01-15")), u)     # a low near -18F
        mild = refdata.roadside_service(np.full(len(u), np.datetime64("2024-06-15")), u)
        self.assertGreater((cold == "Jump-Start").mean(), 0.45)
        self.assertAlmostEqual((mild == "Jump-Start").mean(), 0.18, delta=0.02)
        rest = mild[mild != "Jump-Start"]
        self.assertAlmostEqual((rest == "Tow").mean(), 0.52 / 0.82, delta=0.02)
        cal = refdata.load(C.Config()).cal
        jan, jul = int((np.datetime64("2024-01-01") - cal.start).astype(int)), int((np.datetime64("2024-07-01") - cal.start).astype(int))
        winter, summer = truth.roadside_battery_share(cal, np.array([jan]), np.array([jan + 31])), \
            truth.roadside_battery_share(cal, np.array([jul]), np.array([jul + 31]))
        self.assertGreater(float(winter[0]), float(summer[0]) + 0.05)

    def test_good_student_is_open_to_any_young_student(self) -> None:
        cal = refdata.Calendar(start=np.datetime64("2022-01-01"), valuation_day=1000, horizon=1001)
        dob = np.array([-20 * 365, -20 * 365, -40 * 365])
        school_end = dob + int(22.5 * 365.25)
        got = truth.good_student(np.array([True, False, True]), school_end, dob, 100, cal)
        self.assertEqual(got.tolist(), [True, False, False])
        self.assertGreaterEqual(C.GOOD_STUDENT_GRADES_P, 0.5)

    def test_kia_hyundai_wave_reaches_attempts_and_peaks_in_2023(self) -> None:
        self.assertEqual(C.KIA_HYUNDAI_PERILS, {"THEFT_TOTAL": "theft_kh", "THEFT_PARTIAL": "theft_kh_attempt"})
        self.assertTrue(0 < C.KIA_HYUNDAI_ATTEMPT_SHARE < 1)
        k = C.KIA_HYUNDAI_THEFT
        self.assertEqual(max(k, key=k.get), 2023)
        # Chicago: 41% of 2022's thefts from 7% of the vehicles, over half of 2023's: 9 times and more other cars' rate
        self.assertGreater(k[2022] / C.ANTI_THEFT_FACTOR, 9)
        self.assertGreater(k[2023] / C.ANTI_THEFT_FACTOR, 14)

    def test_quota_share_terms_change_at_renewal(self) -> None:
        ces, com = reinsurance.qs_terms(np.array([2021, 2022, 2024, 2026, 2027]))
        self.assertEqual(ces.tolist(), [0.30, 0.30, 0.25, 0.20, 0.20])
        self.assertGreater(len(set(com.tolist())), 2)
        self.assertTrue(((com > 0.2) & (com < 0.3)).all())


class AuditValidatorTest(unittest.TestCase):
    """End-to-end on a generated book, with a negative control for each deterministic check."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.cfg = replace(C.Config(), n_policies=2500, seed=23, out_dir=Path(cls.tmp.name))
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = generate(cls.cfg)
        cls.t = validate.rebuild(validate.load(cls.cfg.out_dir), cls.summary["start"], cls.summary["valuation"])
        cls.valuation = np.datetime64(cls.summary["valuation"])

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def run_checks(self, t: dict, weather_file: Path = validate.WEATHER_FILE) -> list[str]:
        rep, out = validate.Report(calibrate=True), io.StringIO()       # (statistical misses count, as at full size)
        with contextlib.redirect_stdout(out):
            validate.integrity_audit_4920d6b(rep, t, self.valuation, weather_file)
            validate.integrity_audit_f737a00(rep, t, self.valuation)
        return [line.split("] ", 1)[1] for line in out.getvalue().splitlines() if "[FAIL]" in line]

    def tables(self) -> dict:
        return {k: v.copy() for k, v in self.t.items()}

    def test_checks_pass(self) -> None:
        self.assertEqual(self.run_checks(self.t), [])

    def test_negative_controls(self) -> None:
        # 1. a plaintiffs' firm with an office in Des Moines
        t = self.tables()
        v = t["vendor"]
        i = v.index[v["vendor_type"] == "Plaintiff Law Firm"][0]
        v.loc[i, ["city", "state", "zip_code"]] = ["Des Moines", "IA", np.nan]
        self.assertTrue(any(f.startswith("law firms, independent appraisers and salvage auctions") for f in self.run_checks(t)))
        # 2. a weather file with a day missing
        with tempfile.TemporaryDirectory() as d:
            w = pd.read_csv(validate.WEATHER_FILE)
            w = w[w["date"] != "2024-07-04"]
            path = Path(d) / "weather_daily.csv"
            w.to_csv(path, index=False)
            self.assertTrue(any(f.startswith("the weather file covers every day") for f in self.run_checks(self.t, path)))
        # 3. (check 6 of the module) a salvage-title endorsement on a policy with no owner-retained total loss valued
        t = self.tables()
        led, feat, clm = t["premium_transaction"], t["claim_feature"], t["claim"]
        kept = clm.loc[clm["claim_id"].isin(feat.loc[feat["owner_retained_salvage"] == "Y", "claim_id"]), "policy_id"]
        row = led[(led["transaction_type"] == "Endorsement") & ~led["policy_id"].isin(kept)].iloc[[0]].copy()
        row[["transaction_id", "change_reason"]] = [led["transaction_id"].max() + 1, "Physical Damage Removed (Salvage Title)"]
        t["premium_transaction"] = pd.concat([led, row], ignore_index=True)
        self.assertTrue(any(f.startswith("a car's physical damage cover is removed for a salvage title") for f in self.run_checks(t)))
        # 4. (check 7) every dispatched roadside call paid the full limit, whatever it was for (as before the review's fix)
        t = self.tables()
        pay, rd = t["claim_payment"], t["roadside_dispatch"]
        on = pay["claim_id"].isin(rd["claim_id"]) & (pay["payment_type"] == "Loss") & (pay["amount"] > 0)
        pay.loc[on, "amount"] = 100.0
        self.assertTrue(any(f.startswith("a roadside call pays by what it was for") for f in self.run_checks(t)))
        # 5. a loss in the skipped hour
        t = self.tables()
        c = t["claim"]
        c.loc[c.index[0], ["loss_date", "loss_time"]] = ["2025-03-09", "02:30"]
        self.assertTrue(any(f.startswith("no loss time or roadside timestamp falls between 2:00") for f in self.run_checks(t)))


if __name__ == "__main__":
    unittest.main()
