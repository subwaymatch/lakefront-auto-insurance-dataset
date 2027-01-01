"""Regression tests for the realism audit of 030dd84 (docs/realism-audit-030dd84.md):

1. Roadside assistance: EVs never receive Fuel Delivery; Mobile App usage declines with age and grows 2022->2026.
2. Telematics: speeding and rapid acceleration decline past 75 (no 70->85 uptick), men 30-64 speed more than women,
   and owner-retained salvage cars generate no scores during their off-road salvage-certificate term.
3. Injury chronology & litigation: Final Payments never precede attorney_date or suit_date, no 1-day close-attorney
   pile-up on non-litigated represented BI/UM, co-claimant attorney correlation, UM->MED counsel propagation,
   stochastic periodic defense billing, and positive Expense reserves on active litigated features.
4. SIU: post-referral indemnity hold until SIU clearance; Vehicle Fire and Early Inception (<=30d) elevated signals.
5. Medical/injury/vendor coherence: pedestrian/cyclist (AF_PED) diagnoses exclude seat-belt/dashboard codes, hospital
   medical providers exist and fatal MED avoids chiropractors/PT, AF_SV separates PD fixed-object owners from BI
   passengers, third-party PD body shops route near claimant ZIP, and co-claimant BI shares plaintiff law firm.
6. Total-loss Tax & Fees and THEFT_TOTAL: Tax & Fees reconciles to min(totaled_acv, replacement_acv) * rate + $190;
   THEFT_TOTAL separates recovered repairable, recovered stripped total loss (with salvage), and unrecovered total loss
   with a 10-18 business-day valuation window.
7. Billing realism: smooth due-date curve (no diff_due==0 crater), 3-day mail floor on billed paper Checks, accrued
   late/NSF fees on Open invoices, post-death estate Checks, and no late fee on reinstated installments due during lapse.
8. Identifiers & GL: Illinois EV (EL), Class B truck (B), and passenger plates (no I/O/00000), unique VIN WMI per make,
   and strictly consecutive gl_journal journal_line_id within each journal_number.
9. Acquisition, mileage/use, demographics, leasing & parking: smooth pre-2022 added_date (no Oct 1-2 pile-up), Business
   use eligibility (age>=21, not Good Student) and higher mileage, Address Change preserves commuter share, mortality
   extends below 65 and divorce declines with age, leased cars are never Sold, EVs rarely street-park, and new-car
   leasing tilts toward EV/luxury/prime credit.
10. General ledger investment yield: smooth monthly 3-month Treasury yield curve across 2022-2026.

    python -m unittest tests.test_audit_030dd84
"""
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import validate  # noqa: E402
from autoins import (  # noqa: E402
    claim_files,
    claims,
    config as C,
    identifiers,
    ledger,
    payments,
    population,
    refdata,
    telematics,
    truth,
)
from autoins.pipeline import generate  # noqa: E402

REF = refdata.load(C.Config())
CAL = REF.cal


class RoadsideTests(unittest.TestCase):
    def test_ev_never_gets_fuel_delivery(self):
        n = 20_000
        dates = np.full(n, np.datetime64("2024-06-15"))
        u = np.random.default_rng(1).random(n)
        ev_srv = refdata.roadside_service(dates, u, electric=np.ones(n, dtype=bool))
        gas_srv = refdata.roadside_service(dates, u, electric=np.zeros(n, dtype=bool))
        self.assertEqual(int((ev_srv == "Fuel Delivery").sum()), 0)
        self.assertGreater((gas_srv == "Fuel Delivery").mean(), 0.03)
        self.assertGreater((ev_srv == "Tow").mean(), (gas_srv == "Tow").mean())

    def test_mobile_app_curve_by_age_and_year(self):
        # Younger drivers use Mobile App far more often than 70+, and usage rises 2022->2026.
        p_25 = np.interp(25, C.ROADSIDE_APP_AGE_KNOTS, C.ROADSIDE_APP_BY_AGE)
        p_75 = np.interp(75, C.ROADSIDE_APP_AGE_KNOTS, C.ROADSIDE_APP_BY_AGE)
        self.assertGreater(p_25 - p_75, 0.35)
        self.assertGreater(C.ROADSIDE_APP_PER_YEAR, 0.015)


class TelematicsTests(unittest.TestCase):
    def test_speeding_and_accel_decline_in_old_age_and_men_speed_more(self):
        n = 20_000
        run = lambda age, male: telematics.metrics(
            np.random.default_rng(2), np.ones(n), np.full(n, float(age)),
            np.full(n, 9000.0), np.full(n, 5000.0), np.full(n, 180), np.full(n, male),
        )
        m = {(a, s): run(a, s) for a in (22, 45, 58, 78, 86) for s in (True, False)}
        for s in (True, False):
            self.assertLess(m[78, s]["speeding_pct"].mean(), m[58, s]["speeding_pct"].mean())
            self.assertLessEqual(m[86, s]["speeding_pct"].mean(), m[78, s]["speeding_pct"].mean() + 0.05)
            self.assertLess(m[78, s]["rapid_accel_rate"].mean(), m[58, s]["rapid_accel_rate"].mean())
            self.assertLessEqual(m[86, s]["rapid_accel_rate"].mean(), m[78, s]["rapid_accel_rate"].mean() + 0.03)
        self.assertGreater(m[45, True]["speeding_pct"].mean() / m[45, False]["speeding_pct"].mean(), 1.20)


class InjuryAndLitigationTests(unittest.TestCase):
    def test_nonlit_negotiation_span_and_um_to_med_attorney_propagation(self):
        n = 4_000
        day = np.arange(n) % 800
        od = day + 3
        cd = day + 25  # fast-closing non-litigated BI features that previously clamped attorney_day to cd - 1
        df = pd.DataFrame(dict(
            occ=np.arange(n), cvg="BI", gross=15_000.0, paid=15_000.0,
            day=day, open_day=od, close_day=cd, litigated=False, denied=False,
        ))
        out = claims._injury_detail(df, CAL, np.random.default_rng(7))
        rep = out[out["attorney"]]
        self.assertGreater(len(rep), 500)
        self.assertEqual(int((rep["close_day"] - rep["attorney_day"] == 1).sum()), 0)
        self.assertTrue((rep["close_day"] - rep["attorney_day"] >= claims.ATTORNEY_TO_CLOSE_MIN).all())

        # UM -> MED propagation for the same listed person on the same crash
        pair = pd.DataFrame(dict(
            occ=np.repeat(np.arange(200), 2),
            cvg=["UM", "MED"] * 200,
            injured=[10, 10] * 200,
            gross=[25_000.0, 2_000.0] * 200,
            paid=[25_000.0, 2_000.0] * 200,
            day=np.repeat(np.arange(200), 2),
            open_day=np.repeat(np.arange(200) + 5, 2),
            close_day=np.repeat(np.arange(200) + 250, 2),
            litigated=[True, False] * 200,
        ))
        p_out = claims._injury_detail(pair, CAL, np.random.default_rng(8))
        um = p_out[p_out["cvg"] == "UM"].reset_index(drop=True)
        med = p_out[p_out["cvg"] == "MED"].reset_index(drop=True)
        elig = um["attorney"] & (um["attorney_day"] <= med["close_day"])
        self.assertGreater(int(elig.sum()), 100)
        self.assertTrue(med.loc[elig, "attorney"].all())
        self.assertTrue((med.loc[elig, "attorney_day"] == um.loc[elig, "attorney_day"]).all())

    def test_co_claimant_attorney_correlation(self):
        n_occ = 3_000
        occ = np.repeat(np.arange(n_occ), 2)
        day = np.repeat(np.arange(n_occ) % 600, 2)
        df = pd.DataFrame(dict(
            occ=occ, cvg="BI", gross=12_000.0, paid=12_000.0,
            day=day, open_day=day + 5, close_day=day + 200, litigated=False,
        ))
        out = claims._injury_detail(df, CAL, np.random.default_rng(9))
        a1 = out["attorney"].to_numpy()[0::2].astype(float)
        a2 = out["attorney"].to_numpy()[1::2].astype(float)
        corr = float(np.corrcoef(a1, a2)[0, 1])
        self.assertGreater(corr, 0.30)

    def test_stochastic_defense_billing_and_expense_reserve_floor(self):
        n = 200
        day = np.full(n, 100, dtype=np.int64)
        od = np.full(n, 105, dtype=np.int64)
        suit = np.full(n, 200, dtype=np.int64)
        # Half short suits (80d), half long suits (520d)
        dur = np.where(np.arange(n) < 100, 80, 520)
        cd = CAL.spread_business(suit + dur, np.random.default_rng(1).random(n))
        f = pd.DataFrame(dict(
            fid=np.arange(1, n + 1), occ=np.arange(n), cvg="BI", peril="AF_MV",
            total=False, retained=False, day=day, open_day=od, close_day=cd,
            gross=40_000.0, paid=30_000.0, expense=12_000.0, salvage=0.0, subro=0.0,
            litigated=True, attorney=True, attorney_day=day + 20, suit_day=suit,
            nominal=False, at_fault=True, denied=False, cap=100_000.0,
        ))
        pays, f2 = claims._schedule(f, np.random.default_rng(11), CAL)
        dcc = pays[pays["txn"] == "DCC Expense"]
        cnt = dcc.groupby("fid").size()
        self.assertGreater(cnt[cnt.index > 100].mean(), cnt[cnt.index <= 100].mean() * 1.8)
        self.assertLess((cnt == 3).mean(), 0.75)
        res = claims._reserve_history(f2, pays, CAL, np.random.default_rng(12))
        exp_non_close = res[(res["rtype"] == "Expense") & (res["txn"] != "Close")]
        self.assertTrue((exp_non_close["outstanding"] >= claims.MIN_EXPENSE_RESERVE).all())


class SiuAndMedicalTests(unittest.TestCase):
    def test_fire_and_early_inception_siu_elevation(self):
        n = 12_000
        peril = np.array(["AF_MV"] * 4_000 + ["FIRE"] * 4_000 + ["AF_MV"] * 4_000)
        early = np.array([False] * 8_000 + [True] * 4_000)
        occ = pd.DataFrame(dict(
            occ=np.arange(n), peril=peril, day=100, report_day=102, fault=100, excl=-1, early_inception=early,
        ))
        f = pd.DataFrame(dict(occ=np.arange(n), cvg="COLL", gross=5000.0, open_day=102, close_day=130, injury_type=""))
        out = claims._claim_detail(occ, f, np.random.default_rng(3), CAL)
        r_base = (out["siu_day"][:4000] > claims.NO_DAY).mean()
        r_fire = (out["siu_day"][4000:8000] > claims.NO_DAY).mean()
        r_early = (out["siu_day"][8000:] > claims.NO_DAY).mean()
        self.assertGreater(r_fire, 4.0 * r_base)
        self.assertGreater(r_early, 3.0 * r_base)

    def test_pedestrian_diagnoses_exclude_seatbelt_and_dashboard(self):
        n = 1_000
        f = pd.DataFrame(dict(
            cvg="BI",
            injury_type=np.random.default_rng(4).choice(claims.INJURY_TYPES, n, p=[0.4, 0.15, 0.25, 0.15, 0.05]),
        ))
        codes, parts = claim_files.diagnoses(C.Config(), f, np.arange(n), peril=np.full(n, "AF_PED"))
        self.assertFalse(pd.Series(codes).str.startswith(("S20.21", "S80.0")).any())
        lower_head = pd.Series(parts).isin(["Lower Leg", "Knee", "Ankle", "Hip", "Thigh", "Pelvis", "Head", "Face", "Shoulder"]).mean()
        whiplash = pd.Series(parts).isin(["Neck", "Lower Back"]).mean()
        self.assertGreater(lower_head, 3.0 * whiplash)

    def test_af_sv_separates_pd_and_bi_claimants(self):
        cid = np.array([1, 1, 2, 2])
        cvg = np.array(["PD", "BI", "PD", "BI"])
        clm = np.array([1, 1, 1, 1])
        peril = np.array(["AF_MV", "AF_MV", "AF_SV", "AF_SV"])
        who = payments.claimant_person(cid, cvg, clm, peril=peril)
        self.assertEqual(who[0], who[1])      # multi-vehicle: other driver owns car and is BI #1
        self.assertNotEqual(who[2], who[3])   # single-vehicle: fixed-object owner != injured passenger

    def test_vendor_directory_includes_hospitals(self):
        v = payments.vendors(C.Config(), REF)
        med = v[v["vendor_type"] == "Medical Provider"]
        hosp = med["name"].str.contains("Hospital|Medical Center|Emergency|Trauma", case=False, na=False)
        self.assertGreaterEqual(int(hosp.sum()), 25)


class TaxAndTheftTests(unittest.TestCase):
    def test_reconcile_tax_fees_caps_at_min_acv(self):
        dev = claims.Development(CAL, np.random.default_rng(1), np.random.default_rng(2))
        # Two replaced total losses: veh 0 upgrades ($20k -> $35k), veh 1 downgrades ($20k -> $12k)
        dev.occs = [pd.DataFrame(dict(occ=[10, 11], veh=[0, 1]))]
        dev.feats = [pd.DataFrame(dict(
            fid=[1, 2], occ=[10, 11], gross=[20_000.0, 20_000.0], tax_rate=[0.0725, 0.07],
            tax_shown_day=[150, 150], tax_fees=[1000.0, 1590.0], paid=[20_500.0, 21_090.0], cap=[20_500.0, 21_090.0],
        ))]
        dev.pays = [pd.DataFrame(dict(
            fid=[1, 2], day=[155, 155], kind=["Loss", "Loss"],
            txn=[claims.TAX_AND_FEES, claims.TAX_AND_FEES], amount=[1000.0, 1590.0],
        ))]
        dev.reserves = [pd.DataFrame(dict(
            fid=[1, 1, 2, 2], day=[150, 155, 150, 155], rtype=["Loss"] * 4,
            txn=["Reopen", "Payment", "Reopen", "Payment"],
            delta=[1000.0, -1000.0, 1590.0, -1590.0], outstanding=[1000.0, 0.0, 1590.0, 0.0],
        ))]
        dev.reconcile_tax_fees({0: 35_000.0, 1: 12_000.0})
        exp0 = round(20_000.0 * 0.0725 + C.TOTAL_LOSS_TAX["fees"], 2)  # capped at totaled ACV ($20k)
        exp1 = round(12_000.0 * 0.07 + C.TOTAL_LOSS_TAX["fees"], 2)    # capped at replacement ACV ($12k)
        self.assertAlmostEqual(dev.feats[0]["tax_fees"].iloc[0], exp0, places=2)
        self.assertAlmostEqual(dev.feats[0]["tax_fees"].iloc[1], exp1, places=2)
        self.assertAlmostEqual(dev.pays[0]["amount"].iloc[0], exp0, places=2)
        self.assertAlmostEqual(dev.pays[0]["amount"].iloc[1], exp1, places=2)
        self.assertEqual(dev.reserves[0].loc[dev.reserves[0]["day"] == 155, "outstanding"].tolist(), [0.0, 0.0])

    def test_theft_total_three_way_outcome_and_salvage(self):
        n = 20_000
        r = np.random.default_rng(5)
        u = r.random(n)
        gross, total = truth.comp_gross("THEFT_TOTAL", r.standard_normal(n), u, np.ones(n), np.zeros(n, dtype=bool), np.ones(n), np.full(n, 20_000.0))
        salv = truth.salvageable("THEFT_TOTAL", total, u)
        self.assertAlmostEqual((~total).mean(), 0.32, delta=0.02)
        self.assertAlmostEqual((total & salv).mean(), 0.08, delta=0.015)
        self.assertAlmostEqual((total & ~salv).mean(), 0.60, delta=0.02)

    def test_reconcile_tax_fees_inception_odometer_invariant_to_later_redraws(self):
        v = {
            "msrp": np.array([28_400.0]), "model_year": np.array([2009]),
            "condition": np.array([1.0]), "service_day": np.array([-4500]),
            "odo0": np.array([180_000.0]), "odo_at": np.array([180_000.0]),
            "odo_day": np.array([100]), "added_day": np.array([100]),
            "true_miles": np.array([12_000.0]),
        }
        val_at_add = truth.car_value(v, np.array([0]), np.array([100]), CAL)[0]
        # Simulate a later mileage redraw advancing odo_at/odo_day years later
        v["odo_at"] = np.array([245_000.0])
        v["odo_day"] = np.array([1200])
        v_init = {c: v[c] for c in truth.VALUE_COLUMNS}
        v_init["odo_at"] = v["odo0"]
        v_init["odo_day"] = v["added_day"]
        val_reconciled = truth.car_value(v_init, np.array([0]), v["added_day"], CAL)[0]
        self.assertAlmostEqual(float(val_reconciled), float(val_at_add), places=6)


class IdentifiersLedgerAndPopulationTests(unittest.TestCase):
    def test_illinois_plate_classes_and_exclusions(self):
        n = 4_000
        reg = np.arange(n) % 2000 - 500
        body = np.array(["Sedan"] * 2_000 + ["Pickup"] * 1_000 + ["SUV"] * 500 + ["Pickup"] * 500)
        fuel = np.array(["Gasoline"] * 3_000 + ["Electric"] * 1_000)
        plates = pd.Series(identifiers.license_plates(C.Config(), CAL, reg, body_type=body, fuel_type=fuel))
        self.assertTrue(plates.is_unique)
        self.assertFalse(plates.str.contains("[IO]", regex=True).any())
        self.assertTrue(plates[fuel == "Electric"].str.endswith(" EL").all())
        self.assertTrue(plates[(body == "Pickup") & (fuel != "Electric")].str.endswith("B").all())
        self.assertFalse(plates.str.contains(" 00000$", regex=True).any())

    def test_monthly_treasury_yield_curve(self):
        vals = [ledger.monthly_yield(y, m) for y in range(2022, 2027) for m in range(1, 13)]
        steps = np.abs(np.diff(vals))
        self.assertLessEqual(float(steps.max()), 0.01)
        self.assertGreater(ledger.monthly_yield(2022, 12) - ledger.monthly_yield(2022, 1), 0.02)

    def test_business_use_eligibility_and_mileage_plus_ev_parking_and_lease_tilt(self):
        n = 30_000
        r = np.random.default_rng(6)
        ages = r.integers(16, 70, n).astype(float)
        gs = (ages < 25) & (r.random(n) < 0.5)
        emp = ages >= 18
        comm = np.where(emp & (r.random(n) < 0.6), r.integers(3, 25, n), 0)
        mi, _, use = population.draw_mileage(r, comm, ages, emp, np.zeros(n, dtype=bool), np.zeros(n, dtype=bool), good_student=gs)
        self.assertEqual(int(((use == "Business") & ((ages < 21) | gs)).sum()), 0)
        self.assertGreater(mi[use == "Business"].mean(), mi[use == "Commute"].mean())

        # EV street parking
        ev_p = population.draw_parking(np.random.default_rng(7), np.full(n, 10_000.0), np.zeros(n, dtype=bool), electric=np.ones(n, dtype=bool))
        gas_p = population.draw_parking(np.random.default_rng(7), np.full(n, 10_000.0), np.zeros(n, dtype=bool), electric=np.zeros(n, dtype=bool))
        self.assertLess((ev_p == 0).mean(), 0.30 * (gas_p == 0).mean())

        # New-car lease tilt
        own_ev = population.draw_ownership(np.random.default_rng(8), np.zeros(n), new=np.ones(n, dtype=bool), segment=np.full(n, "ev"), score_z=np.full(n, 0.8), no_hit=np.zeros(n, dtype=bool))
        own_eco = population.draw_ownership(np.random.default_rng(8), np.zeros(n), new=np.ones(n, dtype=bool), segment=np.full(n, "economy"), score_z=np.full(n, -1.5), no_hit=np.zeros(n, dtype=bool))
        self.assertGreater((own_ev == "Leased").mean(), 4.0 * (own_eco == "Leased").mean())

        # Adult <65 mortality and age-declining divorce
        self.assertLessEqual(C.MORTALITY_AGE_KNOTS[0], 16)
        self.assertGreater(np.interp(40, C.MORTALITY_AGE_KNOTS, C.MORTALITY_RATE), 0.0)
        self.assertGreater(np.interp(30, C.DIVORCE_AGE_KNOTS, C.DIVORCE_AGE_FACTOR),
                           2.0 * np.interp(65, C.DIVORCE_AGE_KNOTS, C.DIVORCE_AGE_FACTOR))


class AuditValidator(unittest.TestCase):
    """End-to-end on a 4,000-policy generated book, with negative controls for every check in integrity_audit_030dd84."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.cfg = replace(C.Config(), n_policies=4000, seed=23, out_dir=Path(cls.tmp.name))
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = generate(cls.cfg)
        cls.t = validate.rebuild(validate.load(cls.cfg.out_dir), cls.summary["start"], cls.summary["valuation"])
        cls.truth = pd.read_csv(cls.cfg.out_dir / "answer_key" / "exposure_truth.csv")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def run_checks(self, t: dict, truth_df=None, strict: bool = True) -> list[str]:
        rep, out = validate.Report(calibrate=strict), io.StringIO()
        with contextlib.redirect_stdout(out):
            validate.integrity_audit_030dd84(
                rep, t, self.summary["valuation"], self.summary["start"],
                self.truth if truth_df is None else truth_df,
            )
        return [line.split("] ", 1)[1] for line in out.getvalue().splitlines() if "[FAIL]" in line]

    def tables(self, *names) -> dict:
        return {k: v.copy() if k in names else v for k, v in self.t.items()}

    def fails(self, t: dict, *starts: str, truth_df=None) -> None:
        got = self.run_checks(t, truth_df=truth_df)
        for start in starts:
            self.assertTrue(any(f.startswith(start) for f in got), (start, got))

    def test_all_integrity_checks_pass(self) -> None:
        self.assertEqual(self.run_checks(self.t, strict=False), [])

    def test_negative_controls_roadside_and_telematics(self) -> None:
        # EV Fuel Delivery + flat Mobile App
        t = self.tables("roadside_dispatch")
        rd = t["roadside_dispatch"]
        ev_cids = set(self.t["claim"].merge(self.t["vehicle_model_year"][["vehicle_model_year_id", "fuel_type"]], on="vehicle_model_year_id")
                      .query("fuel_type == 'Electric'")["claim_id"])
        ev_mask = rd["claim_id"].isin(ev_cids)
        if ev_mask.any():
            rd.loc[ev_mask, "service_type"] = "Fuel Delivery"
        rd["request_channel"] = "Mobile App"
        expected = ["roadside Mobile App usage declines steeply"]
        if ev_mask.any():
            expected.append("electric vehicles never receive roadside Fuel Delivery")
        self.fails(t, *expected)

        # Flat telematics speeding/accel + salvage-term overlap
        t = self.tables("telematics_score")
        ts = t["telematics_score"]
        ts["speeding_pct"] = 2.0
        ts["rapid_accelerations_per_100_miles"] = 0.5
        sal = (self.t["claim_feature"].query("owner_retained_salvage == 'Y'")
               .merge(self.t["claim"][["claim_id", "insured_vehicle_id", "loss_date"]], on="claim_id"))
        if len(sal):
            row = ts.iloc[:1].copy()
            row["insured_vehicle_id"] = sal["insured_vehicle_id"].iloc[0]
            row["period_start_date"] = sal["loss_date"].iloc[0]
            row["period_end_date"] = (pd.Timestamp(sal["loss_date"].iloc[0]) + pd.Timedelta(days=60)).strftime("%Y-%m-%d")
            t["telematics_score"] = pd.concat([ts, row], ignore_index=True)
            self.fails(t, "telematics speeding and rapid acceleration decline", "no telematics score period overlaps")
        else:
            self.fails(t, "telematics speeding and rapid acceleration decline")

    def test_negative_controls_injury_siu_and_medical(self) -> None:
        # Final Payment before attorney_date + 1-day gap + deterministic 3-bill defense + $0 open expense reserve
        t = self.tables("claim_feature", "claim_payment", "claim_reserve_transaction")
        f, p, r = t["claim_feature"], t["claim_payment"], t["claim_reserve_transaction"]
        bi_rep = f[(f["coverage_code"] == "BI") & f["attorney_date"].notna() & f["suit_date"].isna() & f["close_date"].notna()]
        f.loc[bi_rep.index, "attorney_date"] = (pd.to_datetime(bi_rep["close_date"]) - pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d")
        fin_mask = p["claim_feature_id"].isin(bi_rep["claim_feature_id"]) & (p["transaction_type"] == "Final Payment")
        p.loc[fin_mask, "payment_date"] = "2022-01-03"
        lit_fids = f.loc[f["suit_date"].notna(), "claim_feature_id"]
        if len(lit_fids):
            r.loc[r["claim_feature_id"].isin(lit_fids) & (r["reserve_type"] == "Expense") & (r["transaction_type"] != "Close"), "outstanding_reserve"] = 0.0
        self.fails(t, "no injury or medical feature issues a Final Payment", "non-litigated represented injury features do not pile up",
                   "active litigated features maintain positive Expense reserves")

        # Mid-SIU payment + zero Fire/Early SIU
        t = self.tables("siu_referral", "claim_payment")
        siu = t["siu_referral"]
        siu["closed_date"] = pd.Series(np.nan, index=siu.index, dtype=siu["closed_date"].dtype)   # (still a text column)
        # Drop SIU rows for FIRE claims so FIRE rate = 0
        fire_cids = set(self.t["claim"].loc[self.t["claim"]["cause_of_loss"] == "FIRE", "claim_id"])
        t["siu_referral"] = siu[~siu["claim_id"].isin(fire_cids)]
        self.fails(t, "no post-referral positive loss payment is issued while an SIU investigation is open",
                   "vehicle fire and early-inception (<=30d) claims carry elevated SIU referral rates")

        # Pedestrian seatbelt code + hospital stripped + co-claimant distinct firms + missing MED attorney
        t = self.tables("claim_feature", "vendor")
        f, v = t["claim_feature"], t["vendor"]
        ped_cids = set(self.t["claim"].loc[self.t["claim"]["cause_of_loss"] == "AF_PED", "claim_id"])
        f.loc[f["claim_id"].isin(ped_cids) & (f["coverage_code"] == "BI"), "diagnosis_code"] = "S20.211A"
        f.loc[f["claim_id"].isin(ped_cids) & (f["coverage_code"] == "BI"), "body_part"] = "Neck"
        v["vendor_name"] = "Plain Clinic"
        att_mask = (f["coverage_code"] == "BI") & f["attorney_vendor_id"].notna()
        f.loc[att_mask, "attorney_vendor_id"] = np.arange(1, int(att_mask.sum()) + 1)
        f.loc[f["coverage_code"] == "MED", "attorney_date"] = np.nan
        checks = ["vendor directory includes acute hospitals", "co-claimants on multi-claimant represented BI"]
        if (f["claim_id"].isin(ped_cids) & (f["coverage_code"] == "BI")).any():
            checks += ["pedestrian/cyclist (AF_PED) BI claims carry zero", "pedestrian/cyclist (AF_PED) BI injuries are predominantly"]
        self.fails(t, *checks)

    def test_counsel_is_matched_to_the_first_close_of_a_medical_file(self) -> None:
        """One person's medical payments and uninsured motorist files: counsel retained by the day the medical file first
        closed is on both; counsel retained later is not, even when the medical file reopens for one more bill."""
        label = "where the same listed driver has both MED and represented UM"
        for days, reopened, broken in ((-1, False, True), (-1, True, True), (5, False, False), (5, True, False)):
            t = self.tables("claim_feature", "claim_status_history")
            f, h = t["claim_feature"], t["claim_status_history"]
            med = f[(f["coverage_code"] == "MED") & f["injured_driver_id"].notna() & (f["feature_status"] == "Closed")
                    & f["reopen_date"].isna()].iloc[0]
            um = f.index[f["coverage_code"] == "UM"][0]
            first = pd.Timestamp(med["close_date"])
            f.loc[um, ["claim_id", "injured_driver_id"]] = [med["claim_id"], med["injured_driver_id"]]
            f.loc[um, "attorney_date"] = f"{first + pd.Timedelta(days=days):%Y-%m-%d}"
            f.loc[med.name, "attorney_date"] = None
            if reopened:
                again = h[(h["claim_feature_id"] == med["claim_feature_id"]) & (h["status"] == "Closed")].copy()
                again["status_date"] = f.loc[med.name, "close_date"] = f"{first + pd.Timedelta(days=60):%Y-%m-%d}"
                t["claim_status_history"] = pd.concat([h, again], ignore_index=True)
            with self.subTest(days=days, reopened=reopened):
                self.assertEqual(any(line.startswith(label) for line in self.run_checks(t)), broken)

    def test_negative_controls_tax_billing_plates_and_population(self) -> None:
        # Tax and Fees mismatch
        t = self.tables("claim_payment")
        p = t["claim_payment"]
        p.loc[p["transaction_type"] == "Tax and Fees", "amount"] = 200.0
        self.fails(t, "total-loss Tax and Fees on replaced vehicles")

        # Billing checks (fast check, post-death non-Check, lapse fee, due-date crater)
        t = self.tables("billing_invoice", "billing_receipt")
        inv, rec = t["billing_invoice"], t["billing_receipt"]
        inv.loc[inv["invoice_status"] == "Paid", "paid_date"] = (pd.to_datetime(inv.loc[inv["invoice_status"] == "Paid", "due_date"]) - pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d")
        chk_m = (rec["receipt_type"] == "Payment") & (rec["payment_method"] == "Check")
        rec.loc[chk_m, "receipt_date"] = rec.loc[chk_m, "invoice_id"].map(inv.set_index("invoice_id")["issue_date"])
        inv["late_fee"] = 0.0
        self.fails(t, "on-time non-EFT billing payments do not drop off",
                   "billed paper Check payments require at least 3 days",
                   "Open past-due (>5d) non-EFT invoices")

        # Plates, WMI collision, GL line gap
        t = self.tables("insured_vehicle", "vehicle_model_year", "gl_journal")
        t["insured_vehicle"]["license_plate"] = "IO 12345"
        t["vehicle_model_year"].iloc[0, t["vehicle_model_year"].columns.get_loc("vin_pattern")] = t["vehicle_model_year"]["vin_pattern"].iloc[-1]
        t["gl_journal"].iloc[0, t["gl_journal"].columns.get_loc("journal_line_id")] = 999_999
        self.fails(t, "Illinois plates match vehicle class", "every distinct vehicle make has its own unique 3-character VIN WMI",
                   "every gl_journal journal_number has strictly consecutive")

        # Population: ineligible Business, leased Sold, EV street parking, Oct 1-2 pile-up
        t = self.tables("exposure", "insured_vehicle")
        t["exposure"].iloc[0, t["exposure"].columns.get_loc("rated_primary_use")] = "Business"
        t["exposure"].iloc[0, t["exposure"].columns.get_loc("rated_driver_age")] = 18
        iv = t["insured_vehicle"]
        iv.loc[iv["ownership"] == "Leased", "removal_reason"] = "Sold"
        iv["parking"] = "Street"
        iv.loc[iv["added_date"] < "2022-01-01", "added_date"] = "2020-10-01"
        self.fails(t, "pre-2022 owned vehicles added after inception",
                   "Business-use exposure rows never belong to drivers under 21",
                   "leased vehicles are never removed with removal_reason == 'Sold'",
                   "electric vehicles park on the street far less often")


if __name__ == "__main__":
    unittest.main()
