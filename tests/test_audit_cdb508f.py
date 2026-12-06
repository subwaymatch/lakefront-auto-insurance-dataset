"""The fixes of the audit of cdb508f: every company is capitalized above Illinois' minimum, opening with at least
$5 million and topped up to $3 million at a quarter end (ledger.capital_needed, finding 1); general expenses are built
up from what drives them, counted as the company knew them at each month end (ledger.known_in_force,
ledger.general_expenses, finding 2); electric cars are each model year's U.S. sales share times Illinois' and the income
tilt is centred on the area's average household (refdata.anchor_ev_share, population.draw_vehicles, finding 3); a
split of fault is settled in round steps (truth.fault_share, finding 4); the first day's claims roster has the tenure
its job titles suggest (payments.employees, finding 5); and Illinois' theft prevention fee is booked with the premium
tax (finding 6). Rebuilding for them found a second replacement for cars written off together arriving within the
first one's period without re-rating it: it is now an endorsement of its own (simulate._simulate_rows), which the
validator checks of every endorsement. Checking more seeds found a formula injury reserve, at 2021's costs, set by
judgment as low as the nominal one: judgment now moves a table reserve at most a factor of e^0.75, a draw beyond it
folded back inside (claims._judged), and the attorney's-letter check spares a reserve held to what is left of the
per-accident limit; and a renewal issued before an earlier write-off was reported left off a destroyed car its offer,
made from the same books, still counted: it is now issued from those books (simulate._unbooked_changes).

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
from autoins import claims, ledger, payments, population, refdata, simulate, truth  # noqa: E402
from autoins.pipeline import generate  # noqa: E402

START = np.datetime64("2023-01-01")
DAY = lambda s: (pd.to_datetime(s).to_numpy().astype("M8[D]") - START).astype(np.int64)      # noqa: E731
MONTH_END = np.array([30, 58, 89])                                                          # January to March 2023
MONTH_OF = lambda d: ((START + np.asarray(d).astype("timedelta64[D]")).astype("M8[M]") - START.astype("M8[M]")).astype(np.int64)  # noqa: E731


class FaultStepsTest(unittest.TestCase):
    """truth.fault_share: one driver's fault, or a split settled in round steps (finding 4)."""

    def test_a_split_is_drawn_from_the_steps_in_their_weights(self) -> None:
        r = np.random.default_rng(4)
        for peril in ("AF_MV", "NAF"):
            spec = C.FAULT_SHARE[peril]
            got = truth.fault_share(peril, 200_000, r)
            self.assertAlmostEqual(float((got == spec["whole"]).mean()), spec["p_whole"], delta=0.005)
            split = got[got != spec["whole"]]
            self.assertEqual(set(np.unique(split)), set(spec["split"]))
            for step, w in spec["split"].items():
                self.assertAlmostEqual(float((split == step).mean()), w, delta=0.01, msg=(peril, step))
            self.assertFalse((got == 50).any())
            self.assertTrue((split % 5 == 0).all())
        self.assertTrue((truth.fault_share("AF_SV", 1000, r) == 100).all())

    def test_the_steps_keep_the_side_of_the_bar_and_the_old_means(self) -> None:
        at, notat = C.FAULT_SHARE["AF_MV"]["split"], C.FAULT_SHARE["NAF"]["split"]
        self.assertTrue(min(at) > 50 and max(notat) < 50)
        self.assertAlmostEqual(sum(at.values()), 1.0, places=12)
        self.assertAlmostEqual(sum(notat.values()), 1.0, places=12)
        mean = lambda d: sum(k * w for k, w in d.items())                                       # noqa: E731
        self.assertAlmostEqual(mean(at), 75.0, delta=1.0)       # the even spread over 51-99 it replaced
        self.assertAlmostEqual(mean(notat), 27.0, delta=2.0)    # and over 5-49

    def test_the_expected_loss_uses_the_same_points(self) -> None:
        share, weight = truth.FAULT_POINTS
        self.assertAlmostEqual(float(weight.sum()), 1.0, places=12)
        drawn = truth.fault_share("AF_MV", 400_000, np.random.default_rng(2)) / 100
        self.assertAlmostEqual(float((share * weight).sum()), drawn.mean(), delta=0.001)
        self.assertAlmostEqual(float((share ** 2 * weight).sum()), (drawn ** 2).mean(), delta=0.001)


class ElectricShareTest(unittest.TestCase):
    """refdata.anchor_ev_share and the income tilt of population.draw_vehicles (finding 3)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.ref = refdata.load(C.Config())

    def test_each_model_year_is_the_sales_share_times_illinois(self) -> None:
        m = self.ref.models
        ev = m.segment.eq("ev")
        share = m.popularity[ev].groupby(m.model_year[ev]).sum() / m.popularity.groupby(m.model_year).sum()
        for year, s in C.EV_NEW_SHARE.items():
            self.assertAlmostEqual(float(share[year]), s * C.EV_AREA_SHARE, places=9, msg=year)
        raw = pd.read_csv(C.REFERENCE_DIR / "vehicle_catalogue.csv")
        # the other models keep their weights, and model years before the table keep theirs
        np.testing.assert_array_equal(m.popularity[~ev].to_numpy(), raw.popularity[~ev].to_numpy())
        early = (m.model_year < min(C.EV_NEW_SHARE)).to_numpy()
        np.testing.assert_array_equal(m.popularity[early].to_numpy(), raw.popularity[early].to_numpy())

    def draw(self, inc_rel: float, n: int = 60_000) -> pd.DataFrame:
        day = np.full(n, 900)                                   # mid-2024: the 2024 or 2025 model year, bought new
        u = np.random.default_rng(1).random(n)
        return population.draw_vehicles(self.ref, np.random.default_rng(7), np.arange(n), self.ref.cal.year_frac(day),
                                        np.full(n, inc_rel), np.full(n, float(C.VEHICLE_DENSITY_REF)),
                                        age_scale=C.FLEET_AGE["scale"], age_shape=C.FLEET_AGE["shape"],
                                        bought_new=np.ones(n, dtype=bool), day=day, u_year=u)

    def test_the_area_average_household_is_not_tilted_toward_them(self) -> None:
        """At the area's average income the electric segment keeps its weight: its chance is its share of the model
        year's weights, the luxury and economy segments tilted as they are."""
        ir = C.EV_INCOME_NORM
        cars = self.draw(ir)
        s, segs = self.ref.vehicle_sampler, np.array(truth.SEGMENTS)
        aff = np.where(segs == "luxury", ir ** 1.3, np.where(segs == "economy", ir ** -0.5, 1.0))
        w = s.seg_total[cars.model_year.to_numpy() - s.first_year] * aff
        want = (w[:, segs == "ev"][:, 0] / w.sum(axis=1)).mean()
        self.assertAlmostEqual(float(cars.segment.eq("ev").mean()), float(want), delta=0.003)
        self.assertAlmostEqual(float(want), float(cars.model_year.map(lambda y: C.EV_NEW_SHARE[y] * C.EV_AREA_SHARE).mean()),
                               delta=0.006)

    def test_richer_households_buy_more_of_them(self) -> None:
        rich, poor = self.draw(2.0 * C.EV_INCOME_NORM), self.draw(0.5 * C.EV_INCOME_NORM)
        self.assertGreater(rich.segment.eq("ev").mean(), 2 * poor.segment.eq("ev").mean())


class OpeningRosterTest(unittest.TestCase):
    """payments.employees: the person at each desk on the first day had held it for a span that suits the job (finding
    5)."""

    def test_the_first_holders_tenure_follows_their_title(self) -> None:
        cfg = C.Config()
        ref = refdata.load(cfg)
        claims = pd.Series({1: 9_000, 2: 9_000, 3: 1_500, 4: 12_000, 5: 3_000, 6: 800})
        emp, _ = payments.employees(cfg, ref.cal, ref, claims)
        first = emp[emp.start <= 0]
        self.assertEqual(len(first), first.desk.nunique())                  # one person at each desk on the first day
        held = -first.start
        lo = first.title.map({k: v[0] for k, v in payments.OPENING_TENURE_DAYS.items()})
        hi = first.title.map({k: v[1] for k, v in payments.OPENING_TENURE_DAYS.items()})
        self.assertTrue(((held >= lo - 5) & (held <= hi)).all())           # (a start moved to the next business day)
        med = held.groupby(first.title).median()
        self.assertLess(med["Claims Adjuster"], med["Senior Claims Adjuster"])
        self.assertLess(held[first.title == "Claims Adjuster"].max(), 2_200 + 1)


class CapitalFloorTest(unittest.TestCase):
    """ledger.capital_needed: a company is topped up to the floor as well as to the leverage target (finding 1)."""

    def test_a_company_below_the_floor_is_brought_back_to_it(self) -> None:
        M = 1_000_000_00
        got = ledger.capital_needed([1 * M, 1 * M, 10.1 * M, 2 * M], [2 * M, 3.2 * M, 3 * M, -0.3 * M])
        # $2.0m of surplus on $1m of premium: $1.0m to the $3m floor; $3.2m: nothing; leverage alone as before; no
        # surplus: the floor
        self.assertEqual(got.tolist(), [100_000_000, 0, 110_000_000, 330_000_000])
        self.assertEqual(ledger.CAPITAL_FLOOR, 2 * ledger.STATUTORY_MINIMUM)
        self.assertGreater(ledger.OPENING_SURPLUS_MIN, ledger.CAPITAL_FLOOR)


def fixture() -> dict:
    """Two companies over January to March 2023: company 1 writes policy 1 (two cars, one with collision) on
    1 January, cancelled on 20 January by a cancellation booked on 10 February; company 2 renews policy 2 (one car with
    collision) on 15 January and adds a second car with comprehensive by an endorsement rated on 5 March; three quotes
    are asked for in January and one in March."""
    T = {}
    T["underwriting_company"] = pd.DataFrame({"company_id": [1, 2], "company_code": ["A", "B"]})
    T["policy_term"] = pd.DataFrame({"policy_term_id": [10, 20], "policy_id": [1, 2], "company_id": [1, 2],
                                     "business_type": ["New", "Renewal"], "effective_date": ["2023-01-01", "2023-01-15"],
                                     "expiration_date": ["2024-01-01", "2024-01-15"], "cancel_date": ["2023-01-20", None]})
    T["premium_transaction"] = pd.DataFrame({
        "policy_term_id": [10, 20, 10, 20], "transaction_type": ["New Business", "Renewal", "Cancellation", "Endorsement"],
        "effective_date": ["2023-01-01", "2023-01-15", "2023-01-20", "2023-03-01"],
        "processed_date": ["2022-12-20", "2022-12-01", "2023-02-10", "2023-03-05"]})
    T["exposure"] = pd.DataFrame({
        "policy_term_id": [10, 10, 20, 20, 20], "endorsement_number": [0, 0, 0, 1, 1],
        "rating_date": ["2022-12-20", "2022-12-20", "2022-12-01", "2023-03-05", "2023-03-05"],
        "coverage_start_date": ["2023-01-01", "2023-01-01", "2023-01-15", "2023-03-01", "2023-03-01"],
        "coverage_end_date": ["2023-01-20", "2023-01-20", "2023-03-01", "2024-01-15", "2024-01-15"],
        "collision_premium": [300.0, 0.0, 250.0, 250.0, 0.0], "comprehensive_premium": [0.0, 0.0, 0.0, 0.0, 90.0]})
    T["quote"] = pd.DataFrame({"quote_version": [1, 1, 2, 1, 1],
                               "quote_date": ["2023-01-03", "2023-01-09", "2023-01-10", "2023-01-30", "2023-03-02"]})
    return T


class UnbookedChangesTest(unittest.TestCase):
    """simulate._unbooked_changes: a renewal issued before an earlier write-off is reported is written from the books
    its offer saw. A car destroyed and reported before the books' day, its removal still waiting for that report, is on
    it (unseen), as on the offer; only one reported after the books' day, by the rating day, is left off."""

    def case(self, rate_day: int, reported: int):
        # policy 0, expiring term 5 from day 0 to 180: car 0 kept; car 1 written off before the term and reported late
        # (lost); car 2 destroyed on day 60 and reported on `reported`; car 3 its replacement from day 110. The term's
        # rows after its start wait for car 1's report (rated on day 200); its rows as issued were rated on day -40
        v = dict(pol=np.zeros(4, dtype=int), active=np.array([True, False, False, True]),
                 added_day=np.array([-400, -400, -300, 110]), removed_day=np.array([-1, -10, 60, -1]),
                 removal_reason=np.array([0, simulate.REMOVAL_REASONS.index("Total Loss"),
                                          simulate.REMOVAL_REASONS.index("Destroyed or Stolen"), 0]),
                 removal_known=np.array([-1, 200, reported, -1]))
        sim = type("Sim", (), {})()
        sim.st = type("St", (), {"v": v})()
        T = type("T", (), {"s": np.array([180]), "rate_day": np.array([rate_day])})()
        rows = pd.DataFrame(dict(
            term=5, pol=0, veh=[0, 1, 2, 0, 2, 0, 0, 3], s=[0, 0, 0, 0, 0, 60, 110, 110], x=[0, 0, 0, 60, 60, 110, 180, 180],
            rated_on=[-40, -40, -40, 200, 200, 200, 200, 200], gone_known=[-1, -1, -1, -1, reported, -1, -1, -1],
            issued=[True, True, True, False, False, False, False, False]))
        unbooked, unseen, _ = simulate._unbooked_changes(sim, T, np.array([0]), np.array([0, 3]), np.array([1]), rows,
                                                         np.array([5]))
        return list(unbooked), list(unseen)

    def test_a_car_reported_before_the_offer_stays_on_the_renewal_as_issued(self) -> None:
        # rated (and offered) on day 140, the books holding car 2 though it was reported on day 64: issued with it, and
        # without its replacement, as the offer was
        self.assertEqual(self.case(rate_day=140, reported=64), ([3], [2]))

    def test_a_car_reported_on_the_renewal_date_is_left_off(self) -> None:
        # rated on its first day (day 180), from the books of the day before: car 2, reported that day, is known gone
        self.assertEqual(self.case(rate_day=180, reported=180), ([3], []))


class TableJudgmentTest(unittest.TestCase):
    """claims._judged: a reserve set from a table amount is moved by judgment at most TABLE_JUDGMENT_MOST deviations."""

    def test_judgment_is_bounded(self) -> None:
        # within the bound a draw is used as it is; beyond it, folded back inside (3 to 2, -3.5 to -1.5)
        z = np.array([-3.5, -2.5, -1.0, 0.0, 1.0, 2.5, 3.0])
        got = claims._judged(np.full(len(z), 1000.0), z)
        np.testing.assert_allclose(got, 1000.0 * np.exp(claims.TABLE_JUDGMENT * np.array([-1.5, -2.5, -1.0, 0.0, 1.0, 2.5, 2.0])))
        most = np.exp(claims.TABLE_JUDGMENT * claims.TABLE_JUDGMENT_MOST)
        many = claims._judged(np.ones(1_000_000), np.random.default_rng(3).standard_normal(1_000_000) * 1.5)
        self.assertTrue((many <= most * (1 + 1e-12)).all() and (many >= (1 - 1e-12) / most).all())
        # no amount piles up on the bound
        self.assertLess(float(np.isclose(many, most).mean()), 1e-4)
        self.assertLess(float(np.isclose(many, 1 / most).mean()), 1e-4)

    def test_a_formula_injury_reserve_never_falls_to_the_nominal_one(self) -> None:
        # at the lowest costs (2021's injury severity index) the least judgment puts on the formula reserve is above the
        # most it puts on the nominal one, and above the validator's test for a nominal reserve
        low = min(C.SEVERITY_TREND["BI"].values())
        most = np.exp(claims.TABLE_JUDGMENT * claims.TABLE_JUDGMENT_MOST)
        self.assertGreater(claims.FORMULA_RESERVE["BI"] * low / most, claims.NOMINAL_RESERVE["BI"] * low * most)
        self.assertGreater(claims.FORMULA_RESERVE["BI"] * low / most - 25, validate.NOMINAL_INJURY_RESERVE_MOST)
        self.assertEqual(validate.INJURY_SEVERITY_INDEX, C.SEVERITY_TREND["BI"])
        self.assertEqual(validate.INJURY_TABLE_RESERVES, (claims.NOMINAL_RESERVE["BI"], claims.FORMULA_RESERVE["BI"]))
        self.assertAlmostEqual(validate.TABLE_JUDGMENT_LOG_MOST, claims.TABLE_JUDGMENT * claims.TABLE_JUDGMENT_MOST)


class ValidatorTest(unittest.TestCase):
    """validate.integrity_audit_cdb508f and the ledger's general expenses and fee on a generated book, and with the
    faults the audit found put back."""
    LABELS = dict(
        endorsement="an endorsement re-rates every car still on the policy",
        judgment="an injury reserve set from a table amount (the nominal reserve, or the formula one) is moved",
        fault="a crash's fault, when split, is settled in round steps",
        roster="the people at the claims desks on the first day had held them about as long as their job suggests",
        opening="every company opens with at least $5,000,000 of surplus",
        expenses="general expenses are built up each month from what drives them",
        taxes="premium taxes, licenses and fees are 0.5% of each month's premiums written")

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cfg = replace(C.Config(), n_policies=2500, seed=19, out_dir=Path(cls.tmp.name))
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = generate(cfg)
        cls.t = validate.rebuild(validate.load(cfg.out_dir), cls.summary["start"], cls.summary["valuation"])
        cls.valuation = np.datetime64(cls.summary["valuation"])

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def tables(self) -> dict:
        return {k: v.copy() for k, v in self.t.items()}

    def failed(self, t: dict) -> list[str]:
        rep, out = validate.Report(calibrate=False), io.StringIO()
        with contextlib.redirect_stdout(out):
            validate.integrity_audit_cdb508f(rep, t, self.valuation)
            validate.integrity_ledger_extension(rep, t, self.valuation)
        fails = [line.split("] ", 1)[1] for line in out.getvalue().splitlines() if "[FAIL]" in line]
        return [k for k, label in self.LABELS.items() if any(f.startswith(label) for f in fails)]

    def test_the_checks_pass(self) -> None:
        self.assertEqual(self.failed(self.t), [])

    def test_a_car_left_out_of_a_later_endorsement_fails(self) -> None:
        # the first replacement for two cars written off together, its row running on past the second's arrival
        t = self.tables()
        ex = t["exposure"]
        later = ex[ex["endorsement_number"] > 0].iloc[0]
        i = ex.index[(ex["policy_term_id"] == later["policy_term_id"])
                     & (ex["endorsement_number"] == later["endorsement_number"] - 1)][0]
        ex.loc[i, "coverage_end_date"] = str((pd.Timestamp(later["coverage_start_date"]) + pd.Timedelta(days=30)).date())
        self.assertIn("endorsement", self.failed(t))

    def test_an_injury_reserve_between_the_table_amounts_fails(self) -> None:
        # a lone injury feature opened halfway (on the log scale) between the nominal reserve's most and the formula's least
        t = self.tables()
        feat, res, clm = t["claim_feature"], t["claim_reserve_transaction"], t["claim"]
        bi = feat[feat["coverage_code"] == "BI"]
        alone = bi[bi.groupby("claim_id")["claim_feature_id"].transform("size") == 1].iloc[0]
        day = np.datetime64(clm.set_index("claim_id").loc[alone["claim_id"], "loss_date"], "D").astype(np.int64)
        anchors = np.array([np.datetime64(f"{y}-07-01") for y in validate.INJURY_SEVERITY_INDEX]).astype(np.int64)
        cost = float(np.interp(day, anchors, list(validate.INJURY_SEVERITY_INDEX.values())))
        nominal, formula = validate.INJURY_TABLE_RESERVES
        mid = round(np.sqrt(nominal * formula) * cost / 50) * 50
        i = res.index[(res["claim_feature_id"] == alone["claim_feature_id"]) & (res["reserve_type"] == "Loss")
                      & (res["transaction_type"] == "Initial Reserve")][0]
        res.loc[i, "outstanding_reserve"] = float(mid)
        self.assertIn("judgment", self.failed(t))

    def test_a_reserve_held_to_the_limit_left_is_not_taken_for_a_nominal_one(self) -> None:
        # a represented injury feature on an at-fault crash, open and unpaid three business days after the letter, its
        # reserve put down to the nominal level: the attorney's-letter check fails, unless the accident's per-accident
        # limit is all that reserve (what is left of it after the other claimants)
        t = self.tables()
        label = "an injury feature on an at-fault crash is raised off the nominal reserve"
        def fails(t):
            rep, out = validate.Report(calibrate=False), io.StringIO()
            with contextlib.redirect_stdout(out):
                validate.integrity_audit_v1119_claims(rep, t, self.valuation)
            return any(line.split("] ", 1)[1].startswith(label) for line in out.getvalue().splitlines() if "[FAIL]" in line)
        self.assertFalse(fails(t))
        feat, res, clm, pay = t["claim_feature"], t["claim_reserve_transaction"], t["claim"], t["claim_payment"]
        bi = feat[(feat["coverage_code"] == "BI") & feat["attorney_date"].notna() & feat["suit_date"].isna()
                  & (feat["attorney_date"] > feat["open_date"])]
        bi = bi[bi["claim_id"].map(clm.set_index("claim_id")["cause_of_loss"]).isin(["AF_MV", "AF_SV"])
                & bi["claim_id"].map(clm.set_index("claim_id")["denial_reason"]).isna()
                & (bi.groupby("claim_id")["claim_feature_id"].transform("size") == 1)]
        paid = pay[(pay["payment_type"] == "Loss") & (pay["amount"] > 0)].groupby("claim_feature_id")["payment_date"].min()
        late = pd.to_datetime(bi["attorney_date"]) + pd.Timedelta(days=60)
        f = bi[(bi["close_date"].isna() | (pd.to_datetime(bi["close_date"]) > late))
               & (bi["claim_feature_id"].map(paid).isna() | (pd.to_datetime(bi["claim_feature_id"].map(paid)) > late))].iloc[0]
        rows = (res["claim_feature_id"] == f["claim_feature_id"]) & (res["reserve_type"] == "Loss") \
            & (res["transaction_date"] <= str(late.loc[f.name].date())) & (res["transaction_type"] != "Payment")
        res.loc[rows, "outstanding_reserve"] = 3_000.0
        self.assertTrue(fails(t))
        ex = t["exposure"]
        ex.loc[ex["exposure_id"] == clm.set_index("claim_id").loc[f["claim_id"], "exposure_id"], "bi_limit"] = "3/3"
        self.assertFalse(fails(t))

    def test_an_odd_share_of_fault_fails(self) -> None:
        t = self.tables()
        clm = t["claim"]
        i = clm.index[clm["insured_fault_pct"].between(51, 99)][0]
        clm.loc[i, "insured_fault_pct"] = 63
        self.assertIn("fault", self.failed(t))

    def test_a_veteran_entry_level_adjuster_fails(self) -> None:
        t = self.tables()
        emp = t["employee"]
        gl = t["gl_journal"]
        start = pd.Timestamp(gl.loc[gl["journal_type"] == "Opening balances", "posting_date"].iloc[0]) + pd.Timedelta(days=1)
        i = emp.index[(emp["job_title"] == "Claims Adjuster") & (pd.to_datetime(emp["hire_date"]) < start)][0]
        emp.loc[i, "hire_date"] = str((start - pd.Timedelta(days=14 * 365)).date())
        self.assertIn("roster", self.failed(t))

    def test_general_expenses_as_a_share_of_premium_fail(self) -> None:
        t = self.tables()
        gl, acct = t["gl_journal"], t["gl_account"].set_index("account_number")
        earned = gl[gl["account_number"].isin([4000, 4010]) & (gl["journal_type"] != "Year-end closing")]
        ep = (earned["credit"] - earned["debit"]).groupby([earned["accounting_period"], earned["company_id"]]).sum()
        ge = (gl["journal_type"] == "General expenses") & (gl["account_number"] == 6200)
        key = pd.MultiIndex.from_arrays([gl.loc[ge, "accounting_period"], gl.loc[ge, "company_id"]])
        flat = (0.13 * ep.reindex(key).fillna(0.0)).round(2).to_numpy()
        diff = flat - gl.loc[ge, "debit"].to_numpy()
        gl.loc[ge, "debit"] = flat
        pay = (gl["journal_type"] == "General expenses") & (gl["account_number"] == 2300)
        gl.loc[pay, "credit"] = gl.loc[pay, "credit"].to_numpy() + diff
        self.assertEqual(acct.loc[6200, "account_name"], "General expenses")
        self.assertIn("expenses", self.failed(t))

    def test_the_fee_left_out_fails(self) -> None:
        t = self.tables()
        gl = t["gl_journal"]
        tax = (gl["journal_type"] == "Premium taxes") & (gl["account_number"] == 6210)
        payable = (gl["journal_type"] == "Premium taxes") & (gl["account_number"] == 2400)
        # the March 2024 accrual less its fee: about a twelfth of a dollar for each car with physical damage cover
        rows = tax & (gl["accounting_period"] == "2024-03")
        less = gl.loc[rows, "debit"] - 50.0
        gl.loc[rows, "debit"] = less
        gl.loc[payable & (gl["accounting_period"] == "2024-03"), "credit"] -= 50.0
        self.assertIn("taxes", self.failed(t))


if __name__ == "__main__":
    unittest.main()
