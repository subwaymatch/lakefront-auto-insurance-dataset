"""The fixes of the audit of d79ee54:
1. A storm reaches a household's address, and then each car kept there: one often damages two of its cars, at one time and
   mostly in one call (truth.Static.storms and catastrophe_hits, claims.same_storm, config.STORM_CAR_P).
2. Household life has a calendar: moves, weddings, deaths, cars bought and sold, and changes of cover fall in the months
   and on the days such things happen; no dealer sells a car on a Sunday (config.HOUSEHOLD_CALENDAR, Calendar.dealers_open).
3. A lender or lessor sets terms for the cover on its car (population.contract_deductible, lease_asks_limits).
4. Which cars' parts are stolen, and when, follows the catalytic converter thefts (truth.converter_factor, config.CONVERTER).
5. Some at-fault crashes strike a person on foot or on a bicycle (cause of loss AF_PED, config.PEDESTRIAN).
6. Repairs and rentals take as long as the published length of rental has them, year by year (config.RENTAL_DAYS_INDEX).
7. A car loan's rate follows the market's on the day it was made (population.loan_apr, config.LOAN_APR_AVERAGE).
8. The claims manager's desk is never empty (payments.employees), and a car whose loss the company has not heard of is
   re-rated like any other when the policy's other car goes (simulate._cut_at_removal).

Run with:  python -m unittest discover -s tests"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import validate  # noqa: E402
from autoins import claims, config as C  # noqa: E402
from autoins import ledger, payments, population, refdata, simulate, truth  # noqa: E402
from autoins.pipeline import generate  # noqa: E402

REF = refdata.load(C.Config())
CAL = REF.cal


def day(date: str) -> int:
    return int((np.datetime64(date) - CAL.start).astype(int))


class StormTest(unittest.TestCase):
    """truth.Static.storms and catastrophe_hits, claims.same_storm and first_notice (finding 1)."""

    @staticmethod
    def static(n: int, hit: float = 0.12) -> truth.Static:
        return truth.Static(pop=None, v={}, p={"zi": np.zeros(n, dtype=int)}, zt={}, u_veh=None, u_drv=None, u_w=None,
                            cat_p=np.full((len(C.CAT_EVENTS), 1), hit), seed=5)

    def test_storms_come_as_often_as_each_car_is_hit(self) -> None:
        st = self.static(60_000)
        for peril in truth.STORM_PERILS:
            first, days = st.storms(peril, CAL)
            self.assertEqual(len(first), 60_001)
            years = CAL.exposure(truth.PERIL_GROUP[peril], np.zeros(1, dtype=int), np.full(1, CAL.horizon))[0]
            want = C.BASE_RATE[peril] * years                     # hits a car: storms times the chance each hits it
            self.assertAlmostEqual(len(days) / 60_000 * C.STORM_CAR_P[peril] / want, 1.0, delta=0.05, msg=peril)
            self.assertTrue((np.diff(days)[np.diff(np.repeat(np.arange(60_000), np.diff(first))) == 0] >= 0).all())
            self.assertIs(st.storms(peril, CAL), st.storms(peril, CAL))              # one draw for all of a policy's cars

    def test_a_catastrophe_reaches_an_address_not_a_car(self) -> None:
        st, n = self.static(100_000), 100_000
        pol = np.repeat(np.arange(n), 2)                                   # two cars each
        reached, each = st.catastrophe_hits(0, pol, np.zeros(2 * n, dtype=int))
        self.assertTrue((reached[::2] == reached[1::2]).all())
        self.assertAlmostEqual(float((reached * each).mean()), 0.12, delta=0.004)
        self.assertFalse(np.array_equal(reached, st.catastrophe_hits(1, pol, np.zeros(2 * n, dtype=int))[0]))

    def test_one_storm_is_one_call(self) -> None:
        lead = claims.same_storm([1, 1, 1, 2, 2, 1], [10, 10, 10, 10, 10, 11],
                                 ["HAIL_CAT", "HAIL_CAT", "GLASS", "GLASS", "GLASS", "HAIL_CAT"])
        self.assertEqual(lead.tolist(), [0, 0, 2, 3, 4, 5])
        n = 20_000
        occ = pd.DataFrame(dict(pol=np.repeat(np.arange(n), 2), day=700, peril="HAIL_CAT"))
        got = claims.first_notice(CAL, occ, np.random.default_rng(1)).reshape(n, 2)
        self.assertGreater(float((got[:, 0] == got[:, 1]).mean()), claims.SAME_CALL_P)
        self.assertTrue((got >= 700).all())


class CalendarTest(unittest.TestCase):
    """refdata._household_intensity and the days dealers are open (finding 2)."""

    DAYS = np.arange("2023-01-01", "2024-01-01", dtype="M8[D]")

    def test_a_years_days_average_one(self) -> None:
        for kind in C.HOUSEHOLD_CALENDAR:
            self.assertAlmostEqual(float(refdata._household_intensity(kind, self.DAYS).mean()), 1.0, delta=0.005, msg=kind)

    def test_the_shape(self) -> None:
        w = {k: pd.Series(refdata._household_intensity(k, self.DAYS), index=pd.DatetimeIndex(self.DAYS)) for k in C.HOUSEHOLD_CALENDAR}
        move, buy, court = w["move"], w["buy"], w["court"]
        by = move.groupby(move.index.month).sum() / move.sum()
        self.assertAlmostEqual(float(by[[6, 7, 8]].sum()), 0.310, delta=0.002)            # Census, SIPP 2009, the Midwest
        self.assertAlmostEqual(float(by[[12, 1, 2]].sum()), 0.201, delta=0.002)
        self.assertGreater(move["2023-08-01"], 2 * move["2023-08-02"])                     # leases turn over on the 1st
        week = buy.groupby(buy.index.dayofweek).mean()
        self.assertEqual(int(week.idxmax()), 5)
        self.assertLess(week[6], 0.12 * week[5])
        self.assertLess(buy["2023-07-04"], 0.2 * buy["2023-07-05"])
        self.assertEqual(float(court[court.index.dayofweek >= 5].sum()), 0.0)

    def test_dealers_are_shut_on_sundays_and_the_major_holidays(self) -> None:
        shut = [day(d) for d in ("2024-06-02", "2024-07-04", "2024-11-28", "2024-12-25", "2024-01-01")]
        self.assertFalse(CAL.dealers_open(np.array(shut)).any())
        self.assertTrue(CAL.dealers_open(np.array([day("2024-06-01"), day("2024-11-29")])).all())
        self.assertEqual(CAL.next_dealer_day(np.array(shut)).tolist(), [day(d) for d in (
            "2024-06-03", "2024-07-05", "2024-11-29", "2024-12-26", "2024-01-02")])
        self.assertEqual(CAL.last_dealer_day(np.array([day("2024-06-02")])).tolist(), [day("2024-06-01")])
        self.assertTrue((validate.dealers_shut(CAL.date(np.arange(1500))) == ~CAL.dealers_open(np.arange(1500))).all())

    def test_a_loan_begins_on_a_day_dealers_are_open(self) -> None:
        sunday, saturday, monday = day("2024-06-02"), day("2024-06-01"), day("2024-06-03")
        got = population.dealer_day(CAL, np.full(4, sunday), [0, sunday, sunday, 0], [sunday, monday, sunday, monday])
        # the Saturday; if the car was not on sale by then the Monday; neither, the day itself
        self.assertEqual(got.tolist(), [saturday, monday, sunday, saturday])

    def test_shopping_day(self) -> None:
        n = 50_000
        want = np.random.default_rng(1).integers(500, 1200, n)
        got = CAL.shopping_day(want, want - 1, np.random.default_rng(2).random(n))
        self.assertTrue(((got >= want - 1) & (got <= want + 3)).all())
        share = np.bincount(CAL.weekday(got), minlength=7) / n
        self.assertEqual(int(share.argmax()), 5)
        self.assertLess(share[6], 0.04)


class ContractTest(unittest.TestCase):
    """What a lender or lessor asks of the cover (finding 3)."""

    def test_deductible(self) -> None:
        top = len(C.COLL_DEDUCTIBLES) - 1
        got = population.contract_deductible(np.full(3, top), np.array(["Owned", "Financed", "Leased"]))
        self.assertEqual(np.array(C.COLL_DEDUCTIBLES)[got].tolist(), [2000, 1000, 1000])
        self.assertEqual(population.contract_deductible(np.array([0]), np.array(["Leased"])).tolist(), [0])

    def test_limits(self) -> None:
        make = REF.models.make.to_numpy()
        car = np.array([np.flatnonzero(make == m)[0] for m in ("Honda", "Toyota", "Lexus", "Honda")])
        got = population.lease_asks_limits(REF, car, np.array(["Leased", "Leased", "Leased", "Financed"]))
        self.assertEqual(got.tolist(), [True, False, False, False])
        self.assertEqual(C.BI_LIMITS[population.LEASE_LIMITS], (100_000, 300_000))

    def test_the_validator_holds_the_same_terms(self) -> None:
        self.assertEqual(validate.LENDER_MAX_DEDUCTIBLE, C.LENDER_MAX_DEDUCTIBLE)
        self.assertEqual(tuple(validate.LESSORS_AT_STATE_MINIMUM), C.LESSORS_AT_STATE_MINIMUM)
        self.assertEqual(validate.LESSOR_LIMITS, [f"{a // 1000}/{b // 1000}" for a, b in C.BI_LIMITS if a >= C.LESSOR_MIN_LIMITS[0]])


class ConverterTest(unittest.TestCase):
    """truth.converter_factor and the wave's years (finding 4)."""

    def test_by_car(self) -> None:
        f, m = truth.converter_factor(REF.models), REF.models
        prius = (m.make == "Toyota") & (m.model == "Prius")
        self.assertEqual(float(f[(m.fuel_type == "Electric").to_numpy()].max()), 0.0)
        old, new = f[(prius & m.model_year.between(2004, 2009)).to_numpy()], f[(prius & (m.model_year >= 2016)).to_numpy()]
        self.assertGreater(old.min(), 8 * new.max())
        gas = f[((m.fuel_type == "Gasoline") & (m.body_type == "Sedan") & (m.segment == "mainstream")).to_numpy()]
        self.assertGreater(old.min(), 20 * gas.max())

    def test_by_year(self) -> None:
        group = lambda y: float(CAL.exposure("theft_converter", np.array([day(f"{y}-01-01")]), np.array([day(f"{y + 1}-01-01")]))[0])
        self.assertGreater(group(2022), 1.5 * group(2023))
        self.assertGreater(group(2022), 3 * group(2024))
        self.assertGreater(group(2024), group(2025))


class WalkerTest(unittest.TestCase):
    """Crashes that strike a person on foot or on a bicycle (finding 5)."""

    def test_when_and_where(self) -> None:
        days = np.arange(day("2024-01-01"), day("2025-01-01"))
        w = pd.Series(np.diff(CAL.cum["crash_pedestrian"])[days], index=pd.DatetimeIndex(CAL.date(days)))
        by = w.groupby(w.index.month).mean()
        self.assertGreater(by[[8, 9, 10]].mean(), 1.6 * by[[1, 2]].mean())
        self.assertGreater(w[w.index.dayofweek < 5].mean(), 1.2 * w[w.index.dayofweek == 6].mean())
        z = REF.zips.reset_index(drop=True)
        walk = population.build(replace(C.Config(), n_policies=300), REF).zip_truth["walk_factor"].to_numpy()
        self.assertEqual(int(np.argmax(walk) in np.flatnonzero(z.population_density_sqmi >= 12_000)), 1)
        self.assertTrue((walk >= C.PEDESTRIAN["range"][0]).all() and (walk <= C.PEDESTRIAN["range"][1]).all())

    def test_the_tables_that_list_causes_have_it(self) -> None:
        for table in (C.BASE_RATE, C.COLL_PERIL_SEV, C.P_FILE_COLL, C.TOW_P, C.FAULT_SHARE, C.PERIL_DESCRIPTION, C.P_INJURY_NOT_PURSUED,
                      C.CRASH_TICKET_MAJOR_P, C.CRASH_TICKET_MINOR_MIX, C.CRASH_TICKET_MAJOR_MIX, claims.REPORT_LAG_MEAN, claims.POLICE_REPORT_P):
            self.assertIn("AF_PED", table)
        self.assertIn("AF_PED", C.OFF_ROAD_PERILS)
        self.assertEqual(sorted(validate.OFF_ROAD_CAUSES), sorted(C.OFF_ROAD_PERILS))
        self.assertAlmostEqual(C.FAULT_SHARE["AF_PED"]["p_whole"] + (1 - C.FAULT_SHARE["AF_PED"]["p_whole"])
                               * sum(C.FAULT_SHARE["AF_PED"]["split"].values()), 1.0)

    def test_drivers_are_ticketed_for_failing_to_yield(self) -> None:
        n = 40_000
        got = population.crash_tickets(np.random.default_rng(2), np.arange(n), np.arange(n) % 1500, np.full(n, "AF_PED"), np.ones(n, dtype=bool), CAL)
        minor = got.description[got.kind == "minor"].value_counts(normalize=True)
        self.assertEqual(minor.index[0], C.MINOR_VIOLATIONS[int(np.argmax(C.CRASH_TICKET_MINOR_MIX["AF_PED"]))])
        self.assertGreater(minor.iloc[0], 0.6)

    def test_simulated_losses_match_the_expected(self) -> None:
        cfg = replace(C.Config(), n_policies=2500)
        ref = refdata.load(cfg)
        pop = population.build(cfg, ref)
        st = truth.Static.build(pop, ref, cfg.seed)
        V = np.flatnonzero(st.v["active"])
        s, x = np.zeros(len(V), dtype=int), np.full(len(V), 365)
        old, C.BASE_RATE["AF_PED"] = C.BASE_RATE["AF_PED"], 0.25                  # (often enough to measure)
        try:
            ctx = truth.context(st, ref.cal, V, s, x)
            n = float((ctx["rate"]["AF_PED"] * ctx["expo"]["AF_PED"]).sum())
            occ, feat = truth.simulate(ctx, st, ref.cal, np.random.default_rng(1), 0, *(np.random.default_rng(k) for k in (2, 3, 4)))[:2]
        finally:
            C.BASE_RATE["AF_PED"] = old
        ped = occ[occ.peril == "AF_PED"]
        self.assertAlmostEqual(len(ped) / n, 1.0, delta=0.15)
        self.assertTrue(ped.at_fault.all() and (ped.fault > 50).all())
        f = feat[feat.occ.isin(ped.occ)]
        self.assertFalse(f.cvg.isin(["UM", "UMPD", "MED"]).any())
        pd_, bi = f[f.cvg == "PD"], f[f.cvg == "BI"]
        self.assertLess(float(pd_.gross.median()), 0.25 * float(feat[(feat.cvg == "PD") & feat.occ.isin(occ.occ[occ.peril == "AF_MV"])].gross.median()))
        self.assertGreater(bi.occ.nunique() / len(ped), 0.75)


class RentalDaysTest(unittest.TestCase):
    """config.RENTAL_DAYS and RENTAL_DAYS_INDEX (finding 6)."""

    @staticmethod
    def mean(kind: str) -> float:
        d = C.RENTAL_DAYS[kind]
        return float(np.ceil(d["median"] * np.exp(d["sigma"] * np.random.default_rng(1).standard_normal(200_000))).mean())

    def test_as_long_as_published(self) -> None:
        for quarter, days in (("2022-11-15", 16.8), ("2023-11-15", 15.7), ("2024-11-15", 14.7), ("2025-11-15", 14.6)):
            level = CAL.rental_days["repair"][day(quarter)]
            self.assertAlmostEqual(level * self.mean("repair") / days, 1.0, delta=0.09, msg=quarter)
        for quarter, days in (("2022-11-15", 18.2), ("2023-11-15", 16.3), ("2024-11-15", 14.8), ("2025-11-15", 14.2)):
            level = CAL.rental_days["total"][day(quarter)]                     # (national; Illinois about 0.89 to 0.95 of it)
            self.assertTrue(0.85 <= level * self.mean("total") / days <= 1.05, (quarter, level * self.mean("total")))

    def test_the_expected_bill_follows(self) -> None:
        option = np.zeros(2, dtype=int)
        bill = truth.rental_mean(option, CAL, np.array([day("2022-07-01"), day("2025-07-01")]))
        self.assertTrue((bill[0] > 1.02 * bill[1]).all())
        self.assertTrue((bill <= C.RENTAL_OPTIONS[0][1]).all())


class LoanRateTest(unittest.TestCase):
    """population.loan_apr (finding 7)."""

    def test_follows_the_market(self) -> None:
        rate = lambda date, new, score=0.0: float(population.loan_apr(CAL, np.array([day(date)]), np.array([new]), np.array([score]), np.zeros(1))[0])
        for kind, new in (("new", True), ("used", False)):
            for y in (2021, 2023, 2025):
                self.assertAlmostEqual(rate(f"{y}-07-02", new), C.LOAN_APR["norm"] * C.LOAN_APR_AVERAGE[kind][y], places=3)
        self.assertGreater(rate("2023-07-02", True), rate("2021-07-02", True) + 0.02)
        self.assertGreater(rate("2023-07-02", False, -1.0), rate("2023-07-02", False, 1.0) + 0.04)
        n = 100_000
        z = np.random.default_rng(3).standard_normal((2, n))
        got = population.loan_apr(CAL, np.full(n, day("2024-07-01")), np.ones(n, dtype=bool), z[0], z[1])
        self.assertAlmostEqual(float(got.mean()), C.LOAN_APR_AVERAGE["new"][2024], delta=0.006)
        self.assertTrue((got >= C.LOAN_APR["low"]).all() and (got <= C.LOAN_APR["high"]).all())


class DeskAndRemovalTest(unittest.TestCase):
    """The claims manager's desk, and the removal of one of two cars (finding 8)."""

    def test_there_is_always_a_claims_manager(self) -> None:
        load = pd.Series({office: 600.0 for office, _, _ in C.BRANCHES})
        days = np.arange(CAL.valuation_day + 1)
        changed = 0
        for seed in range(40):
            emp, desks = payments.employees(replace(C.Config(), seed=seed), CAL, REF, load)
            roster = payments.Roster(emp, desks)
            holder = roster.holder(np.full(len(days), roster.manager), days)
            self.assertTrue((holder >= 0).all(), seed)
            changed += len(np.unique(holder)) - 1
        self.assertGreater(changed, 3)

    def test_a_car_not_known_to_be_lost_is_rated_again(self) -> None:
        # two cars of one policy: the first lost on day 50 in a claim the company will not hear of by the valuation date
        # (day 100), the second on day 60, reported on day 65: the first's row ends when the second leaves
        T = SimpleNamespace(s=np.zeros(1, dtype=int), x_pol=np.array([180]), e=np.array([180]), rate_from=np.array([-10 ** 9]))
        occ = pd.DataFrame(dict(occ=[0, 1], vrow=[0, 1], day=[50, 60], pol=[0, 0]))
        feat = pd.DataFrame(dict(occ=[0, 1], cvg=["COLL", "COMP"]))
        V, vp = np.array([7, 8]), np.zeros(2, dtype=int)
        run = lambda known: simulate._cut_at_removal(T, V, vp, np.full(2, 180), np.array([180]), np.ones(2, dtype=bool), occ, feat,
                                                     np.array([50, 60]), np.array([1, 1]), np.array(known), 100)
        events = run([130, 65])[5]
        self.assertEqual(events[["pol", "day", "target"]].to_numpy().tolist(), [[0, 61, 8]])
        self.assertEqual(run([130, 65])[4].tolist(), [61, 61])
        # both known: the first to go ends the period, on its own day
        self.assertEqual(run([55, 65])[5]["day"].tolist(), [51])


class AuditValidatorTest(unittest.TestCase):
    """End-to-end on a generated book, with a negative control for each check."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.cfg = replace(C.Config(), n_policies=4000, seed=23, out_dir=Path(cls.tmp.name))
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = generate(cls.cfg)
        cls.t = validate.rebuild(validate.load(cls.cfg.out_dir), cls.summary["start"], cls.summary["valuation"])
        cls.truth = pd.read_csv(cls.cfg.out_dir / "answer_key" / "insured_vehicle_truth.csv")
        cls.valuation = np.datetime64(cls.summary["valuation"])

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def run_checks(self, t: dict, strict: bool = True, vtruth=None) -> list[str]:
        """The failed checks; `strict`: statistical misses count too, as at full size."""
        rep, out = validate.Report(calibrate=strict), io.StringIO()
        with contextlib.redirect_stdout(out):
            validate.integrity_audit_d79ee54(rep, t, self.valuation, self.truth if vtruth is None else vtruth)
        return [line.split("] ", 1)[1] for line in out.getvalue().splitlines() if "[FAIL]" in line]

    def tables(self, *names) -> dict:
        return {k: v.copy() if k in names else v for k, v in self.t.items()}

    def fails(self, t: dict, *starts: str, vtruth=None) -> None:
        got = self.run_checks(t, vtruth=vtruth)
        for start in starts:
            self.assertTrue(any(f.startswith(start) for f in got), (start, got))

    def test_checks_pass(self) -> None:
        self.assertEqual(self.run_checks(self.t, strict=False), [])

    def test_storms_that_hit_one_car(self) -> None:
        t = self.tables("claim")
        c = t["claim"]
        again = c["cause_of_loss"].isin(validate.STORM_CAUSES) & c.duplicated(["policy_id", "loss_date", "cause_of_loss"])
        self.assertGreater(int(again.sum()), 3)
        t["claim"] = c[~again]
        self.fails(t, "a storm that damages a car of a household")
        t = self.tables("claim")
        t["claim"].loc[again, "loss_time"] = "03:07"
        t["claim"].loc[again, "report_date"] = "2026-12-30"
        self.fails(t, "cars a storm damaged at one address", "a household usually reports")

    def test_life_without_a_calendar(self) -> None:
        t = self.tables("exposure", "insured_vehicle")
        r = np.random.default_rng(1)
        for table, col in (("exposure", "coverage_start_date"), ("insured_vehicle", "added_date")):
            d = pd.to_datetime(t[table][col])
            late = (d > "2022-01-08").to_numpy()
            moved = d + pd.to_timedelta(r.integers(-180, 180, len(d)), unit="D")
            t[table][col] = t[table][col].where(~late, moved.clip("2022-01-08", "2026-12-30").dt.strftime("%Y-%m-%d"))
        self.fails(t, "households move more in summer", "few cars are bought on a day dealers are shut", "no car leased while its household")
        t = self.tables("exposure")
        e = t["exposure"]
        wed = e["change_reason"].fillna("").str.contains("Spouse Added")
        e.loc[wed, "coverage_start_date"] = "2024-01-17"
        self.fails(t, "spouses are added most from June to October")

    def test_cover_a_contract_does_not_allow(self) -> None:
        t = self.tables("exposure")
        e, own = t["exposure"], t["insured_vehicle"].set_index("insured_vehicle_id")["ownership"]
        car = e["insured_vehicle_id"].map(own)
        e.loc[e.index[(car == "Financed") & (e["collision_premium"] > 0)][0], "collision_deductible"] = 2000
        self.fails(t, "a financed or leased car's collision deductible")
        make = t["insured_vehicle"].merge(t["vehicle_model_year"], on="vehicle_model_year_id").set_index("insured_vehicle_id")["make"]
        other = ~e["insured_vehicle_id"].map(make).isin(validate.LESSORS_AT_STATE_MINIMUM)
        e.loc[e.index[(car == "Leased") & other][0], "bi_limit"] = "50/100"
        self.fails(t, "a leased car is insured for bodily injury limits")

    def test_parts_stolen_from_any_car(self) -> None:
        t = self.tables("claim")
        c, e = t["claim"], t["exposure"]
        covered = e.loc[e["comprehensive_premium"] > 0, "insured_vehicle_id"].unique()
        info = t["insured_vehicle"].merge(t["vehicle_model_year"], on="vehicle_model_year_id")
        gas = info.loc[~info["fuel_type"].str.contains("Hybrid") & info["insured_vehicle_id"].isin(covered), "insured_vehicle_id"].to_numpy()
        m = c["cause_of_loss"] == "THEFT_PARTIAL"
        c.loc[m, "insured_vehicle_id"] = np.random.default_rng(1).choice(gas, int(m.sum()))
        self.fails(t, "parts are stolen from hybrids")

    def test_no_one_on_foot(self) -> None:
        t = self.tables("claim")
        ped = t["claim"]["cause_of_loss"] == validate.WALKER_CAUSE
        self.assertGreater(int(ped.sum()), 1)
        t["claim"] = t["claim"][~ped]
        self.fails(t, "one or two at-fault crashes in a hundred", "most crashes that strike a person", "city households strike walkers")
        t = self.tables("claim")
        t["claim"].loc[ped, "at_fault"] = "N"
        self.fails(t, "such a crash is the insured's fault at least in part")

    def test_rentals_and_rates_that_never_change(self) -> None:
        t = self.tables("claim_feature")
        f = t["claim_feature"]
        rent = (f["coverage_code"] == "RENT") & (f["paid_loss"] > 0)
        f.loc[rent, "paid_loss"] = 500.0
        self.fails(t, "rental bills were higher in 2022 and 2023")
        k = self.truth.copy()
        k["loan_apr_pct"] = k["loan_apr_pct"].where(k["loan_apr_pct"].isna(), 8.0)
        k["loan_start_date"] = k["loan_start_date"].where(k["loan_start_date"].isna() | (k.index % 7 > 0), "2024-06-02")
        self.fails(self.t, "car loans made in 2023 and 2024 cost", "a car loan is made on a day dealers are open", vtruth=k)


class PremiumTaxCheckTest(unittest.TestCase):
    """The validator rounds a tax as the ledger does (finding 12)."""

    def test_half_cents_go_the_same_way(self) -> None:
        cents = np.arange(100, 40_000_000, 200, dtype=np.int64)              # 0.5% of each ends in half a cent
        booked = np.round(ledger.PREMIUM_TAX_RATE * cents).astype(np.int64)
        self.assertTrue((np.round(validate.in_cents(ledger.PREMIUM_TAX_RATE, cents) * 100) == booked).all())
        on_dollars = np.round((ledger.PREMIUM_TAX_RATE * (cents / 100)).round(2) * 100)
        self.assertGreater(int((on_dollars != booked).sum()), 0)             # what the check did before


if __name__ == "__main__":
    unittest.main()
