"""Regression tests for the realism audit of 9ba45c4 (docs/realism-audit-9ba45c4.md):

1. A term already running when the extract opens carries only the non-payment risk of the installments it has left.
2. The other driver's car can be a total loss: paid to its owner or their insurer at once, never to a body shop, with
   its wreck sold when the owner was paid in full and the tax and fees of a replacement within the limit.
3. and 4. A medical review is billed before the settlement, and seldom on an injury claim no one pursued.
5. No employee is hired before the company was founded.
6. A payment held for a fraud review goes out some business days after the file is cleared.
7. and 8. Another insurer's demand is paid at once, and nothing is paid on an injury claim after its release.
9. Telematics scores thin out toward 100.
10. Customers' checks come back unpaid now and then.
11. A cancellation is confirmed to the customer once it is booked, not before.

    python -m unittest tests.test_audit_9ba45c4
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
from autoins import claims, config as C, refdata, simulate, telematics, truth  # noqa: E402
from autoins.pipeline import generate  # noqa: E402

CAL = refdata.load(C.Config()).cal


def damage_features(n: int, gross, paid=None, peril="AF_MV", cap=100_000.0, tax_rate=0.0725, third_tax=True) -> pd.DataFrame:
    gross = np.broadcast_to(np.asarray(gross, dtype=float), n).copy()
    return pd.DataFrame(dict(occ=np.arange(n), cvg="PD", peril=peril, day=900, gross=gross,
                             paid=gross if paid is None else np.broadcast_to(np.asarray(paid, dtype=float), n).copy(),
                             salvage=0.0, cap=cap, tax_rate=tax_rate, third_tax=third_tax))


class NonPaymentAtTheOpening(unittest.TestCase):
    def test_only_the_risk_still_ahead(self) -> None:
        p = np.array([0.20, 0.20, 0.20, 0.0])
        got = simulate._still_to_miss(p, np.array([1.0, 0.5, 0.0, 0.5]))
        np.testing.assert_allclose(got, [0.20, 0.10 / 0.90, 0.0, 0.0])
        # missing one of the installments past and, if not, one still ahead, adds up to the term's own chance
        gone = p[1] * 0.5
        self.assertAlmostEqual(gone + (1 - gone) * got[1], p[1])


class OtherDriversCar(unittest.TestCase):
    def test_chance_rises_with_the_damage(self) -> None:
        t = C.THIRD_PARTY_TOTAL_LOSS
        p = truth.third_party_total_loss_p(np.array([500.0, 5_000.0, t["mid"], t["most"] - 1, t["most"], 90_000.0]))
        self.assertTrue((np.diff(p) >= 0).all())
        self.assertLess(p[0], 0.01)
        self.assertAlmostEqual(p[2], 0.5)
        self.assertEqual((p[4], p[5]), (1.0, 1.0))

    def test_who_is_paid(self) -> None:
        n = 20_000
        f = claims._third_parties(damage_features(n, 60_000.0), CAL, np.random.default_rng(1))
        self.assertTrue(f.third_total.all())
        self.assertEqual(set(f.pd_payee), {"Claimant", "Other Insurer"})                 # never the body shop
        self.assertAlmostEqual((f.pd_payee == "Other Insurer").mean(), C.PD_PAYEE["Other Insurer"], delta=0.02)
        owner = f.pd_payee == "Claimant"
        share = f.salvage[owner] / f.gross[owner]
        self.assertTrue(share.between(C.SALVAGE_RANGE[0] - 1e-6, C.SALVAGE_RANGE[1] + 1e-6).all())
        self.assertTrue((f.salvage[~owner] == 0).all() and (f.third_buys[~owner] == -1).all())
        self.assertAlmostEqual((f.third_buys[owner] >= 0).mean(), C.TOTAL_LOSS_TAX["takeup"], delta=0.02)
        self.assertTrue(f.third_buys[owner & (f.third_buys >= 0)].between(1, C.TOTAL_LOSS_TAX["window_days"]).all())

    def test_repairs_fences_and_bicycles_are_not_write_offs(self) -> None:
        small = claims._third_parties(damage_features(5_000, 300.0), CAL, np.random.default_rng(2))
        self.assertLess(small.third_total.mean(), 0.01)
        for peril, payees in (("AF_SV", C.PD_PAYEE_SINGLE_VEHICLE), ("AF_PED", C.PD_PAYEE_BICYCLE)):
            f = claims._third_parties(damage_features(5_000, 60_000.0, peril=peril), CAL, np.random.default_rng(3))
            self.assertFalse(f.third_total.any())
            self.assertEqual(set(f.pd_payee), set(payees))

    def test_shared_fault_the_law_and_the_limit(self) -> None:
        half = claims._third_parties(damage_features(4_000, 60_000.0, paid=30_000.0), CAL, np.random.default_rng(4))
        self.assertTrue((half.salvage == 0).all())                       # the owner, paid in part, keeps the wreck
        self.assertTrue((half.third_buys >= 0).any())
        old = claims._third_parties(damage_features(4_000, 60_000.0, third_tax=False), CAL, np.random.default_rng(4))
        self.assertTrue((old.third_buys == -1).all())                    # a policy from before July 2022
        full = claims._third_parties(damage_features(4_000, 60_000.0, paid=25_000.0, cap=25_000.0), CAL, np.random.default_rng(4))
        self.assertTrue((full.third_buys == -1).all())                   # the limit is spent: no room for the tax


class ClaimRules(unittest.TestCase):
    def test_constants(self) -> None:
        self.assertEqual((claims.REOPEN_P["BI"], claims.REOPEN_P["UM"]), (0.0, 0.0))
        self.assertLess(claims.INJURY_REVIEW_P["never_pursued"], 0.2 * claims.INJURY_REVIEW_P["pursued"])
        self.assertLess(claims.REVIEW_BILLED_AT[1], 1.0)


class TelematicsScores(unittest.TestCase):
    def test_scores_thin_out_toward_100(self) -> None:
        # the same window driven ever more smoothly: speeding and night driving from heavy to none
        n = 4_000
        ease = np.linspace(4.0, 0.02, n)
        mt = dict(miles=np.full(n, 3_000.0), hard_brake_events=np.round(30 * ease), rapid_accel_events=np.round(15 * ease),
                  speeding_pct=2.5 * ease, night_pct=2.5 * ease, phone_minutes=2.5 * ease)
        s = telematics.score(mt, np.full(n, 180))
        self.assertTrue((np.diff(s) >= 0).all())                         # a better driver never scores lower
        self.assertLessEqual(np.diff(s).max(), 2)                        # and no score is jumped over by much
        self.assertEqual((s.min() >= 1, s.max() <= 100), (True, True))
        self.assertGreater(s.max(), telematics.SCORE_KNEE)


class AuditValidator(unittest.TestCase):
    """End-to-end on a 4,000-policy generated book, with a negative control for every check in integrity_audit_9ba45c4."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.cfg = replace(C.Config(), n_policies=4000, seed=23, out_dir=Path(cls.tmp.name))
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = generate(cls.cfg)
        cls.t = validate.rebuild(validate.load(cls.cfg.out_dir), cls.summary["start"], cls.summary["valuation"])

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def run_checks(self, t: dict, strict: bool = True) -> list[str]:
        rep, out = validate.Report(calibrate=strict), io.StringIO()
        with contextlib.redirect_stdout(out):
            validate.integrity_audit_9ba45c4(rep, t, self.summary["start"])
        return [line.split("] ", 1)[1] for line in out.getvalue().splitlines() if "[FAIL]" in line]

    def tables(self, *names) -> dict:
        return {k: v.copy() if k in names else v for k, v in self.t.items()}

    def fails(self, t: dict, *starts: str) -> None:
        got, clean = self.run_checks(t), self.run_checks(self.t)
        for start in starts:
            self.assertTrue(any(f.startswith(start) for f in got), (start, got))
            self.assertFalse(any(f.startswith(start) for f in clean), (start, clean))

    def test_all_integrity_checks_pass(self) -> None:
        self.assertEqual(self.run_checks(self.t, strict=False), [])

    def test_nonpayment_opening(self) -> None:
        t = self.tables("premium_transaction")
        x = t["premium_transaction"]
        m = (x["transaction_type"] == "Cancellation") & (x["change_reason"] == "Non-Payment") & (x["effective_date"] < "2023-04-01")
        x.loc[m, "effective_date"] = "2022-01-15"
        self.fails(t, "the extract opens on an ordinary quarter")

    def test_third_party_total_losses(self) -> None:
        t = self.tables("claim_feature")
        t["claim_feature"]["third_party_total_loss"] = "N"
        self.fails(t, "share of other drivers' cars paid for", "the company sells another driver's wreck",
                   "the other driver is reimbursed the sales tax")
        # a shop paid for a car written off
        t = self.tables("claim_payment")
        p, f = t["claim_payment"], self.t["claim_feature"]
        gone = f.loc[f["third_party_total_loss"] == "Y", "claim_feature_id"]
        shop = self.t["vendor"].query("vendor_type == 'Body Shop'")["vendor_id"].iloc[0]
        p.loc[p["claim_feature_id"].isin(gone) & (p["payment_type"] == "Loss"), "vendor_id"] = shop
        self.fails(t, "only another driver's car")
        # tax reimbursed under a policy from before the law
        t = self.tables("policy_term")
        t["policy_term"]["effective_date"] = "2022-06-30"
        self.fails(t, "the other driver is reimbursed the sales tax")

    def test_medical_reviews(self) -> None:
        t = self.tables("claim_payment")
        p, f = t["claim_payment"], self.t["claim_feature"]
        review = p["vendor_id"].isin(self.t["vendor"].query("vendor_type == 'Medical Review Service'")["vendor_id"])
        settled = p[p["transaction_type"] == "Final Payment"].groupby("claim_feature_id")["payment_date"].max()
        day = p["claim_feature_id"].map(settled)
        p.loc[review & day.notna(), "payment_date"] = day[review & day.notna()]
        self.fails(t, "a medical review is billed before the settlement")
        t = self.tables("claim_payment")
        unpaid = f[f["coverage_code"].isin(["BI", "UM"]) & (f["feature_status"] == "Closed") & (f["paid_loss"] == 0)]["claim_feature_id"]
        row = p[review].iloc[[0] * len(unpaid)].copy()
        row["claim_feature_id"] = unpaid.to_numpy()
        t["claim_payment"] = pd.concat([self.t["claim_payment"], row], ignore_index=True)
        self.fails(t, "few injury claims closed without payment")

    def test_staff_scores_checks_and_letters(self) -> None:
        t = self.tables("employee")
        t["employee"].iloc[0, t["employee"].columns.get_loc("hire_date")] = "1997-08-20"
        self.fails(t, "no employee was hired before")
        t = self.tables("telematics_score")
        s = t["telematics_score"]
        s.loc[s["driving_score"] >= 92, "driving_score"] = 100
        self.fails(t, "telematics scores thin out")
        t = self.tables("billing_receipt")
        r = t["billing_receipt"]
        t["billing_receipt"] = r[~((r["receipt_type"] == "Returned Payment") & (r["payment_method"] == "Check"))]
        self.fails(t, "share of customers' checks returned")
        t = self.tables("premium_transaction")
        x = t["premium_transaction"]
        t["premium_transaction"] = x[~((x["transaction_type"] == "Cancellation") & (x["change_reason"] == "Insured Request"))]
        self.fails(t, "no cancellation is confirmed to the customer")

    def test_cars_piled_up_at_the_catalogs_first_year(self) -> None:
        def verdicts(veh) -> list[str]:
            rep, out = validate.Report(calibrate=True), io.StringIO()
            with contextlib.redirect_stdout(out):
                validate.integrity_vehicles(rep, self.t["vehicle_model_year"], veh, self.t["exposure"], self.t["claim"])
            return [x for x in out.getvalue().splitlines() if "no pile-up of older cars" in x]
        self.assertIn("[ok]", verdicts(self.t["insured_vehicle"])[0])
        veh, catalog = self.t["insured_vehicle"].copy(), self.t["vehicle_model_year"]
        oldest = catalog.loc[catalog["model_year"] == catalog["model_year"].min(), "vehicle_model_year_id"].iloc[0]
        veh.iloc[:10, veh.columns.get_loc("vehicle_model_year_id")] = oldest
        self.assertIn("[FAIL]", verdicts(veh)[0])

    def test_held_split_and_late_payments(self) -> None:
        t = self.tables("claim_payment")
        p = t["claim_payment"]
        siu = self.t["siu_referral"].dropna(subset=["closed_date"]).drop_duplicates("claim_id").set_index("claim_id")["closed_date"]
        shut = p["claim_id"].map(siu)
        p.loc[(p["payment_type"] == "Loss") & shut.notna() & (p["payment_date"] >= shut), "payment_date"] = shut
        self.fails(t, "a payment held for a fraud review")
        # a second instalment to another insurer, and a supplement after a release
        pay, f = self.t["claim_payment"], self.t["claim_feature"]
        pd_ids = f.loc[f["coverage_code"] == "PD", "claim_feature_id"]
        bi_ids = f.loc[f["coverage_code"] == "BI", "claim_feature_id"]
        demand = pay[pay["claim_feature_id"].isin(pd_ids) & (pay["payee_type"] == "Other Insurer")].iloc[[0]]
        release = pay[pay["claim_feature_id"].isin(bi_ids) & (pay["transaction_type"] == "Final Payment")].iloc[[0]].assign(
            transaction_type="Supplemental Payment", payment_date="2026-12-31")
        t = dict(self.t, claim_payment=pd.concat([pay, demand, release], ignore_index=True))
        self.fails(t, "another insurer's property damage demand", "nothing more is paid on an injury claim")


if __name__ == "__main__":
    unittest.main()
