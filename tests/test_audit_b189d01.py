"""The fixes of the audit of b189d01:
1. Each car is drawn for the person who drives it: men and women, young and old, drive the makes, models and body styles
   (and cars as old) as they do in Chicago's crash records (reference/driver_vehicle_affinity.csv, driver_car_age.csv,
   refdata.VehicleSampler, population.draw_vehicles).
2. A replacement car often keeps the make, body style and electric drive of the car it replaces (population.loyal_traits,
   config.REPLACEMENT_LOYALTY).
3. A crash's hour follows its kind and who was driving (reference/crash_hour_by_driver.csv, Calendar.loss_hour).
4. Some at-fault crashes the police write up bring the driver a conviction, and no one is convicted of leaving the scene
   without one (population.crash_tickets, config.CRASH_TICKET).
5. Household facts: couples' ages and sexes, who is widowed or divorced, siblings' birth dates, license dates
   (population.draw_spouse, unmarried_status, clear_of_siblings, licence_office_day).
6. Checks and paper notices go with age, agency payments are posted on business days, and quotes come mostly in the days
   before the start (billing.CHECK_BY_AGE, config.PAPERLESS_BY_AGE, QUOTE_LEAD_DECAY_DAYS).
7. The people in the other cars have homes of their own, and some crashes damage two other cars (payments.claimant_homes,
   config.THIRD_CAR_P).
8. An underinsured motorist estimate closes in on the settlement only once the at-fault driver's insurer has tendered
   (claims._reserve_history).
9. The luck of the experience the plan is fitted to does not price the whole book off its target (rating.fit).

Run with:  python -m unittest discover -s tests"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import validate  # noqa: E402
from autoins import billing, claims, config as C  # noqa: E402
from autoins import payments, population, rating, refdata, simulate  # noqa: E402
from autoins.pipeline import generate  # noqa: E402

NO_DAY = claims.NO_DAY
REF = refdata.load(C.Config())
CAL = REF.cal


class DriverVehicleTest(unittest.TestCase):
    """refdata.VehicleSampler and population.draw_vehicles by driver (findings 1 and 2)."""

    @staticmethod
    def cars(driver, keep=None, n: int = 60_000, new: bool = False) -> pd.DataFrame:
        day = np.full(n, 1200)
        return population.draw_vehicles(REF, np.random.default_rng(5), np.arange(n), CAL.year_frac(day), np.ones(n),
                                        np.full(n, float(C.VEHICLE_DENSITY_REF)), age_scale=C.FLEET_AGE["scale"],
                                        age_shape=C.FLEET_AGE["shape"], bought_new=np.full(n, new), day=day,
                                        u_year=np.random.default_rng(6).random(n),
                                        driver=np.full(n, driver), keep=keep)

    def described(self, cars: pd.DataFrame) -> pd.DataFrame:
        return REF.models.iloc[cars.model_idx.to_numpy()]

    def test_groups_number_the_sexes_and_ages(self) -> None:
        got = refdata.driver_group(np.array([True, True, False, False]), np.array([16.0, 80.0, 24.9, 45.0]))
        self.assertEqual(got.tolist(), [0, 7, 9, 12])

    def test_men_drive_the_pickups_and_the_old_the_older_cars(self) -> None:
        men, women = self.cars(4), self.cars(12)                    # 45 to 54
        pick = lambda c: float((self.described(c).body_type == "Pickup").mean())
        self.assertGreater(pick(men), 4 * pick(women))
        self.assertGreater(pick(men), 0.08)
        self.assertGreater(float(women.model_year.mean()), float(self.cars(7).model_year.mean()))

    def test_the_reference_is_complete(self) -> None:
        fit = pd.read_csv(C.REFERENCE_DIR / "driver_vehicle_affinity.csv")
        cols = [f"{s}_{b}" for s in refdata.DRIVER_SEXES for b in refdata.DRIVER_BANDS]
        self.assertEqual(fit.columns.tolist(), ["make", "model", "body_type", "records", *cols])
        self.assertTrue(np.isfinite(fit[cols].to_numpy()).all() and (fit[cols].to_numpy() > 0).all())
        models = pd.MultiIndex.from_frame(REF.models[["make", "model"]].drop_duplicates())
        self.assertTrue(models.isin(pd.MultiIndex.from_frame(fit[["make", "model"]])).all())
        self.assertGreater(float(fit.loc[(fit.make == "Ford") & (fit.model == "F-150"), "M_45_54"].iloc[0]), 1.3)
        self.assertLess(float(fit.loc[(fit.make == "Ford") & (fit.model == "F-150"), "F_45_54"].iloc[0]), 0.5)

    def test_replacements_keep_what_they_are_loyal_to(self) -> None:
        n = 40_000
        old = int(np.flatnonzero((REF.models.make == "Honda") & (REF.models.model == "CR-V"))[0])
        for new, kind in ((True, "new"), (False, "used")):
            keep = population.loyal_traits(REF, np.random.default_rng(3), np.full(n, old), np.full(n, new))
            got = self.described(self.cars(refdata.ANY_DRIVER, keep=keep, n=n, new=new))
            free = self.described(self.cars(refdata.ANY_DRIVER, n=n, new=new))
            for trait, value in (("make", "Honda"), ("body_type", "SUV")):
                p = C.REPLACEMENT_LOYALTY["make" if trait == "make" else "body"][kind]
                base = float((free[trait] == value).mean())
                self.assertGreater(float((got[trait] == value).mean()), base + 0.6 * p * (1 - base), (kind, trait))


class CrashHourTest(unittest.TestCase):
    """Calendar.loss_hour by driver and crash (finding 3)."""

    def night(self, group: str, driver, drunk=False) -> float:
        n = 40_000
        u = (np.arange(n) + 0.5) / n
        h = CAL.loss_hour(group, np.arange(n) % 1800, np.random.default_rng(1).permutation(u), np.full(n, driver), np.full(n, drunk))
        return float(((h >= 21) | (h < 5)).mean())

    def test_single_car_crashes_and_the_young_are_out_at_night(self) -> None:
        self.assertGreater(self.night("crash_single", refdata.ANY_DRIVER), 1.6 * self.night("crash_at_fault", refdata.ANY_DRIVER))
        self.assertGreater(self.night("crash_single", 1), 2 * self.night("crash_single", 6))
        self.assertGreater(self.night("crash_at_fault", 1), 1.8 * self.night("crash_at_fault", 14))

    def test_a_crash_ending_in_a_dui_is_likelier_at_night(self) -> None:
        self.assertGreater(self.night("crash_at_fault", 2, True), 1.8 * self.night("crash_at_fault", 2))


class CrashTicketTest(unittest.TestCase):
    """population.crash_tickets (finding 4)."""

    def test_rate_kind_and_dates(self) -> None:
        n = 60_000
        day = np.arange(n) % 1500
        cause = np.where(np.arange(n) % 2 == 0, "AF_SV", "AF_MV")
        got = population.crash_tickets(np.random.default_rng(2), np.arange(n), day, cause, np.arange(n) % 4 < 2, CAL)
        self.assertTrue((got.drv % 4 < 2).all())                            # no report, no ticket
        p = C.CRASH_TICKET["cited"] * C.CRASH_TICKET["convicted"]
        self.assertAlmostEqual(len(got) / (n / 2), p, delta=0.01)
        np.testing.assert_array_equal(got.day.to_numpy(), day[got.drv.to_numpy()])
        self.assertTrue((got.known_day - got.day >= C.MVR_POSTING_LAG["min_days"]).all())
        single = got.drv.to_numpy() % 2 == 0
        major = got.kind.to_numpy() == "major"
        self.assertAlmostEqual(major[single].mean(), C.CRASH_TICKET_MAJOR_P["AF_SV"], delta=0.03)
        self.assertAlmostEqual(major[~single].mean(), C.CRASH_TICKET_MAJOR_P["AF_MV"], delta=0.03)
        self.assertTrue(got.description[major].isin(C.MAJOR_VIOLATIONS).all() and got.description[~major].isin(C.MINOR_VIOLATIONS).all())

    def test_mixes_are_shares_and_leaving_the_scene_needs_a_crash(self) -> None:
        for p in (C.MAJOR_VIOLATION_P, C.MINOR_VIOLATION_P, *C.CRASH_TICKET_MAJOR_MIX.values(), *C.CRASH_TICKET_MINOR_MIX.values()):
            self.assertAlmostEqual(sum(p), 1.0, places=9)
        at = C.MAJOR_VIOLATIONS.index("Leaving the scene")
        self.assertEqual(C.MAJOR_VIOLATION_P[at], 0.0)
        self.assertTrue(all(m[at] > 0 for m in C.CRASH_TICKET_MAJOR_MIX.values()))


class HouseholdTest(unittest.TestCase):
    """Couples, marital status, siblings and license dates (finding 5)."""

    def test_couples(self) -> None:
        n = 100_000
        r = np.random.default_rng(4)
        male, age = r.random(n) < 0.6, np.full(n, 50.0)
        sp_male, sp_age = population.draw_spouse(r, male, age, 92)
        self.assertAlmostEqual(float((sp_male == male).mean()), C.SAME_SEX_COUPLES, delta=0.002)
        o = sp_male != male
        gap = np.where(male, 1, -1)[o] * (age - sp_age)[o]
        self.assertAlmostEqual(float(gap.mean()), 2.2, delta=0.1)
        self.assertTrue(sp_age.min() >= 18 and sp_age.max() <= 92)

    def test_more_widows_than_widowers(self) -> None:
        u = (np.arange(20_000) + 0.5) / 20_000
        share = lambda age, male, what: float((population.unmarried_status(u, np.full(len(u), age), np.full(len(u), male)) == what).mean())
        self.assertAlmostEqual(share(70, False, "W"), 0.358, delta=0.002)
        self.assertAlmostEqual(share(70, True, "W"), 0.198, delta=0.002)
        self.assertGreater(share(40, False, "D"), share(40, True, "D"))
        self.assertLess(share(22, True, "D") + share(22, True, "W"), 0.01)

    def test_siblings_are_born_apart_or_twins(self) -> None:
        n = 20_000
        r = np.random.default_rng(6)
        first, second = 16 + r.random(n) * 9, 16 + r.random(n) * 9
        got = population.clear_of_siblings(np.random.default_rng(7), second, np.full(n, 25.0), np.arange(n), first)
        gap = np.abs(got - first)
        self.assertTrue(((gap == 0) | (gap >= C.SIBLING_MIN_GAP)).all())
        self.assertAlmostEqual(float((gap == 0).mean()), C.TWIN_P, delta=0.006)
        # nowhere to go: twins; and a child too young to drive is left alone
        got = population.clear_of_siblings(np.random.default_rng(7), [16.2, 15.0], np.array([16.4, 16.4]), [0, 1], [16.3, 15.1])
        self.assertEqual(got.tolist(), [16.3, 15.0])

    def test_no_license_on_a_sunday_or_a_holiday(self) -> None:
        day = np.arange(0, 1500)
        got = population.licence_office_day(CAL, day, day - 400)
        self.assertFalse(((CAL.weekday(got) == 6) | CAL.is_holiday(got)).any())
        self.assertTrue(((day - got >= 0) & (day - got <= 9)).all())
        self.assertLess(np.bincount(CAL.weekday(got)).max() / len(day), 0.20)          # (none piled on the Saturday)
        # never before the 16th birthday
        np.testing.assert_array_equal(population.licence_office_day(CAL, day, day), day)


class HabitsTest(unittest.TestCase):
    """Payments, notices and quotes (finding 6)."""

    def test_tables(self) -> None:
        self.assertEqual(len(billing.CHECK_AGE_KNOTS), len(billing.CHECK_BY_AGE))
        self.assertTrue((np.diff(billing.CHECK_BY_AGE) > 0).all() and (np.diff(C.PAPERLESS_BY_AGE) < 0).all())
        self.assertIn("Agency", billing.BANKED)

    def test_lead_falls_with_the_days(self) -> None:
        n = 60_000
        u = np.random.default_rng(8).random(n)
        lead = CAL.weighted_lead(np.full(n, 700), 0, 14, lambda d: np.ones(d.shape), u, 7.0)
        n_by = np.bincount(lead, minlength=15)
        self.assertAlmostEqual(n_by[7] / n_by[0], np.exp(-1), delta=0.03)
        flat = np.bincount(CAL.weighted_lead(np.full(n, 700), 0, 14, lambda d: np.ones(d.shape), u), minlength=15)
        self.assertLess(flat.max() / flat.min(), 1.15)


class OtherPartyTest(unittest.TestCase):
    """payments.claimant_homes and claimant_person (finding 7)."""

    def test_homes(self) -> None:
        z = REF.zips
        n = 20_000
        r = np.random.default_rng(9)
        miles = lambda a, b: 69 * np.hypot(z.lat.to_numpy()[a] - z.lat.to_numpy()[b], (z.lon.to_numpy()[a] - z.lon.to_numpy()[b]) * 0.745)
        city = int(np.flatnonzero(z.zip.astype(str) == "60647")[0])
        far = int(np.flatnonzero((z.region == "McHenry County").to_numpy())[0])
        got = {k: payments.claimant_homes(REF, np.full(n, k), r.random((n, 2))) for k in (city, far)}
        self.assertAlmostEqual(float((got[city] == city).mean()), C.CLAIMANT_HOME_SHARE[0], delta=0.01)
        d = miles(city, got[city])
        self.assertTrue(3.5 <= np.median(d) <= 6.0, np.median(d))
        self.assertGreater(np.median(miles(far, got[far])), 1.5 * np.median(d))
        self.assertEqual(len(payments.claimant_homes(REF, np.zeros(0, dtype=int), np.zeros((0, 2)))), 0)

    def test_the_second_cars_owner_is_someone_else(self) -> None:
        claim = np.array([1, 1, 1, 1, 2, 2])
        cvg = np.array(["PD", "PD", "BI", "BI", "PD", "PD"], dtype=object)
        who = payments.claimant_person(claim, cvg, np.array([1, 2, 2, 3, 1, 2]))
        self.assertEqual(who[0], who[2])                       # the other driver, hurt and with a damaged car
        self.assertEqual(len(set(who.tolist())), 5)            # the second owner is neither they nor their passenger


class TenderReserveTest(unittest.TestCase):
    """claims._reserve_history on underinsured motorist claims (finding 8)."""

    def spread(self, tender: int) -> float:
        """How far the last estimates before day 1,150 scatter about the $25,000 each claim settles for (on day 1,200,
        the $50,000 limit less the $25,000 the other insurer pays), as a standard deviation of logs."""
        n, opened, close = 400, 400, 1200
        f = pd.DataFrame(dict(fid=np.arange(n), occ=np.arange(n), cvg="UM", um_type="Underinsured", peril="NAF", day=390,
                              nominal=False, at_fault=False, supp=0.0, open_day=opened, close_day=close, paid=25_000.0,
                              attorney_day=NO_DAY, suit_day=NO_DAY, reopen_day=NO_DAY, final_close_day=close,
                              offset=25_000.0, cap=25_000.0, room=75_000.0, cap_gross=50_000.0, room_gross=100_000.0,
                              tender_day=tender))
        pays = pd.DataFrame(dict(fid=np.arange(n), kind="Loss", txn="Final Payment", day=close, amount=25_000.0))
        r = claims._reserve_history(f, pays, CAL, np.random.default_rng(7), np.random.default_rng(8))
        last = r[(r.day < 1150) & (r.outstanding > 0)].groupby("fid").outstanding.last()
        self.assertEqual(len(last), n)
        return float(np.log(last / 25_000.0).std())

    def test_an_estimate_does_not_close_in_on_the_settlement_before_the_tender(self) -> None:
        # (tendered on day 1,150, the last estimates before it are as rough as the first; tendered long before, they are close)
        self.assertGreater(self.spread(1150), 0.25)
        self.assertLess(self.spread(450), 0.15)


class RateLevelTest(unittest.TestCase):
    """The luck of the experience a plan is fitted to moves no book off its target loss ratio (rating.fit)."""

    @staticmethod
    def plan(scale: float) -> rating.Plan:
        class Fitted(Exception):
            pass

        def experience(*args):
            seen, claims = real(*args)
            return {cov: loss * scale for cov, loss in seen.items()}, claims

        def fit(*args):
            raise Fitted(real_fit(*args))

        cfg = replace(C.Config(), n_policies=1500, seed=5)
        ref = refdata.load(cfg)
        real, real_fit = rating.experience, rating.fit
        with mock.patch.object(rating, "experience", experience), mock.patch.object(rating, "fit", fit):
            try:
                simulate.run(cfg, ref, population.build(cfg, ref))
            except Fitted as done:
                return done.args[0]
        raise AssertionError("no plan was fitted")

    def test_a_lucky_experience_prices_the_book_the_same(self) -> None:
        plain, lucky = self.plan(1.0), self.plan(0.8)
        self.assertGreater(plain.base["BI"], 0)
        for cov, base in plain.base.items():
            if cov not in C.BUREAU_RATED:                      # (those lean on the bureau's level, which has no luck)
                self.assertAlmostEqual(lucky.base[cov] / base, 1.0, delta=0.01, msg=cov)


class AuditValidatorTest(unittest.TestCase):
    """End-to-end on a generated book, with a negative control for each check."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.cfg = replace(C.Config(), n_policies=4000, seed=23, out_dir=Path(cls.tmp.name))
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = generate(cls.cfg)
        cls.t = validate.rebuild(validate.load(cls.cfg.out_dir), cls.summary["start"], cls.summary["valuation"])
        cls.valuation = np.datetime64(cls.summary["valuation"])

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def run_checks(self, t: dict, strict: bool = True) -> list[str]:
        """The failed checks; `strict`: statistical misses count too, as at full size."""
        rep, out = validate.Report(calibrate=strict), io.StringIO()
        with contextlib.redirect_stdout(out):
            validate.integrity_audit_b189d01(rep, t, self.valuation)
        return [line.split("] ", 1)[1] for line in out.getvalue().splitlines() if "[FAIL]" in line]

    def tables(self, *names) -> dict:
        return {k: v.copy() if k in names else v for k, v in self.t.items()}

    def fails(self, t: dict, start: str) -> None:
        got = self.run_checks(t)
        self.assertTrue(any(f.startswith(start) for f in got), (start, got))

    def test_checks_pass(self) -> None:
        self.assertEqual(self.run_checks(self.t, strict=False), [])

    def test_drivers_and_cars_shuffled(self) -> None:
        t = self.tables("driver")                              # (as before the fix: a car's driver of either sex alike)
        d = t["driver"]
        d["gender"] = np.random.default_rng(1).permutation(d["gender"].to_numpy())
        self.fails(t, "men and women drive the models they do in Chicago")
        self.fails(t, "men drive pickups at least three times")
        t = self.tables("insured_vehicle")
        v = t["insured_vehicle"]
        m = v["replaces_insured_vehicle_id"].notna()
        v.loc[m, "vehicle_model_year_id"] = np.random.default_rng(1).permutation(v.loc[m, "vehicle_model_year_id"].to_numpy())
        self.fails(t, "a replacement car is the make of the one it replaces")

    def test_hours_and_tickets(self) -> None:
        t = self.tables("claim")
        c = t["claim"]
        c["loss_time"] = np.random.default_rng(1).permutation(c["loss_time"].to_numpy())
        self.fails(t, "single-car crashes happen at night")
        t = self.tables("driver_incident")
        i = t["driver_incident"]
        # (a driver still insured here long after the made-up conviction: the check excuses one who left before a report)
        d, e = self.t["driver"], self.t["exposure"]
        here = d.loc[d["removed_date"].isna() & (d["policy_id"].map(e.groupby("policy_id")["coverage_end_date"].max()) > "2025-06-30"), "driver_id"]
        row = i.index[(i["source"] == "Motor Vehicle Record") & i["driver_id"].isin(here)][0]
        i.loc[row, ["description", "incident_date"]] = ["Leaving the scene", "2023-02-03"]
        self.fails(t, "every conviction for leaving the scene")
        t = self.tables("driver_incident")
        t["driver_incident"] = t["driver_incident"][t["driver_incident"]["source"] != "Motor Vehicle Record"]
        self.fails(t, "an at-fault crash the police reported brings the driver a conviction")

    def test_households(self) -> None:
        t = self.tables("driver")
        d = t["driver"]
        mate = d["driver_role"] == "Spouse"
        d.loc[mate, "gender"] = np.random.default_rng(1).permutation(d.loc[mate, "gender"].to_numpy())
        self.fails(t, "husbands are about two years older")
        t = self.tables("driver")
        d = t["driver"]
        d.loc[d["marital_status"] == "W", "marital_status"] = "D"
        self.fails(t, "among unmarried drivers of 65 and over")
        t = self.tables("driver")
        d = t["driver"]
        kids = d[d["driver_role"] == "Child"]
        two = kids[kids.duplicated("policy_id", keep=False)].sort_values("policy_id").iloc[:2]
        self.assertEqual(two["policy_id"].nunique(), 1)
        d.loc[two.index, "date_of_birth"] = ["2004-03-01", "2004-07-15"]
        self.fails(t, "children of one household are twins or were born")
        t = self.tables("driver")
        t["driver"].loc[t["driver"].index[:100], "date_first_licensed"] = "2019-06-02"            # a Sunday
        self.fails(t, "driver's licenses are issued on days")

    def test_habits(self) -> None:
        t = self.tables("billing_receipt")
        r = t["billing_receipt"]
        r.loc[r.index[(r["payment_method"] == "Agency") & (r["receipt_type"] == "Payment")][0], "receipt_date"] = "2024-06-02"
        self.fails(t, "a payment made through an agency is posted on a business day")
        t = self.tables("billing_receipt")
        r = t["billing_receipt"]
        m = (r["payment_method"] != "EFT") & (r["receipt_type"] == "Payment")
        r.loc[m, "payment_method"] = np.random.default_rng(1).permutation(r.loc[m, "payment_method"].to_numpy())
        self.fails(t, "customers of 65 and over pay by check")
        t = self.tables("quote")
        q = t["quote"]
        back = np.random.default_rng(1).integers(0, 15, len(q))
        q["quote_date"] = (pd.to_datetime(q["proposed_effective_date"]) - pd.to_timedelta(back, unit="D")).dt.strftime("%Y-%m-%d")
        self.fails(t, "a quote's last version is given within three days")

    def test_other_parties(self) -> None:
        t = self.tables("claimant")
        f = t["claim_feature"].dropna(subset=["claimant_id"]).drop_duplicates("claimant_id").merge(
            t["claim"][["claim_id", "policy_id"]], on="claim_id").set_index("claimant_id")
        home = t["policy"].set_index("policy_id")["location_id"].map(t["location"].set_index("location_id")["zip_code"])
        t["claimant"]["zip_code"] = t["claimant"]["claimant_id"].map(f["policy_id"].map(home))    # (as before the fix)
        self.fails(t, "the people in the other car mostly live")
        t = self.tables("claim_feature")
        f = t["claim_feature"]
        second = f[(f["coverage_code"] == "PD") & (f["claimant_number"] == 2)]
        self.assertGreater(len(second), 5)
        f.loc[second.index[0], "paid_loss"] = 1_000_000.0
        self.fails(t, "property damage paid to all the owners in one accident")
        t = self.tables("claim_feature")
        t["claim_feature"] = t["claim_feature"].drop(second.index)
        self.fails(t, "about one crash in fifteen")


if __name__ == "__main__":
    unittest.main()
