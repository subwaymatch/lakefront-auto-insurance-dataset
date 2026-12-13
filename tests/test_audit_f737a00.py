"""The fixes of the audit of f737a00:
1. Illinois' $4 motor vehicle insurance assessment (20 ILCS 4005/8.6) booked alongside the $1 theft-prevention fee
   (20 ILCS 4005/8(d)), $5.00 per earned physical-damage car-year, accrued monthly, trued up at year-end, and
   reconciled and paid by March 31 from point-in-time earned physical-damage exposure (ledger.earned_pd_car_years).
2. Quarterly Illinois privilege-tax estimated installments (Apr 15, Jun 15, Sep 15, Dec 15) and March 15 true-up
   with overpayment carryforward for companies clearing the $5,000 prior-year threshold (215 ILCS 5/409; Form PRT1;
   ledger.privilege_tax_payments).
3. Calendar-year direct pure loss ratio comparison by coverage line (Liability vs Physical Damage) tied to gl_journal
   and displayed beside Illinois statewide results and mid-sized Illinois peer carriers (validate.calendar_year_loss_ratios).
4. In-flight quotes arriving on or before valuation with post-cutoff proposed effective dates retained as Pending
   rather than dropped (population.shopper_day_weights, quotes.build).
5. Total-loss decisions refined by vehicle age, value and peril repair elasticity with a value-dependent threshold
   (config.REPAIR_AGE_*, config.TOTAL_LOSS_THRESHOLD_*, truth.total_loss_threshold, truth.collision, truth.comp_gross).
6. Dedicated 24/7 roadside_dispatch table recording assistance requests and vendor dispatches independently of
   claims-office business-day intake (payments.details, tables._roadside_dispatch).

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
from autoins import ledger, reinsurance, reserving, schema, truth  # noqa: E402
from autoins.refdata import Calendar  # noqa: E402
from autoins.pipeline import generate  # noqa: E402

START = np.datetime64("2022-01-01")


def _day(s) -> np.ndarray:
    return (pd.to_datetime(s).to_numpy().astype("M8[D]") - START).astype(np.int64)


class EarnedPdCarYearsTest(unittest.TestCase):
    """ledger.earned_pd_car_years and validate.earned_pd_car_years_as_of (finding 1)."""

    def _fixture(self) -> dict:
        """Two companies in 2023 (365 days):
        - Company 1, term 10: 2 PD cars from Jan 1 to Apr 1 (90 days), then 1 PD car removed via a total-loss
          endorsement leaving 0 PD cars Apr 1 to May 1 (30 days, zero-vehicle gap with no exposure row on Apr 1),
          then 1 replacement PD car May 1 to Jan 1 2024 (245 days), cancelled Dec 1 by a cancellation booked on
          Jan 10 2024 (unbooked as of Dec 31 2023, booked as of Mar 29 2024).
          As of 2023-12-31: (90*2 + 30*0 + 245*1) / 365 = 425 / 365.
          As of 2024-03-29: (90*2 + 30*0 + 214*1) / 365 = 394 / 365 (Dec 1 to Jan 1 = 31 days removed).
        - Company 2, term 20: 1 liability-only car + 1 PD car Jan 1 to Jan 1 2024 (365 days) -> 1.0000 car-year."""
        return {
            "underwriting_company": pd.DataFrame({"company_id": [1, 2], "company_code": ["A", "B"]}),
            "policy_term": pd.DataFrame({
                "policy_term_id": [10, 20], "policy_id": [1, 2], "company_id": [1, 2],
                "effective_date": ["2023-01-01", "2023-01-01"],
                "expiration_date": ["2024-01-01", "2024-01-01"],
            }),
            "premium_transaction": pd.DataFrame({
                "policy_term_id": [10, 10, 10, 10, 20],
                "transaction_type": ["New Business", "Endorsement", "Endorsement", "Cancellation", "New Business"],
                "effective_date": ["2023-01-01", "2023-04-01", "2023-05-01", "2023-12-01", "2023-01-01"],
                "processed_date": ["2022-12-20", "2023-04-05", "2023-05-03", "2024-01-10", "2022-12-20"],
            }),
            "exposure": pd.DataFrame({
                "policy_term_id": [10, 10, 10, 20, 20],
                "endorsement_number": [0, 0, 2, 0, 0],
                "rating_date": ["2022-12-20", "2022-12-20", "2023-05-03", "2022-12-20", "2022-12-20"],
                "coverage_start_date": ["2023-01-01", "2023-01-01", "2023-05-01", "2023-01-01", "2023-01-01"],
                "coverage_end_date": ["2023-04-01", "2023-04-01", "2023-12-01", "2024-01-01", "2024-01-01"],
                "collision_premium": [300.0, 0.0, 350.0, 0.0, 200.0],
                "comprehensive_premium": [0.0, 120.0, 0.0, 0.0, 0.0],
            }),
        }

    def test_point_in_time_and_zero_vehicle_gap(self) -> None:
        T = self._fixture()
        companies = np.array([1, 2])
        dec31 = int((np.datetime64("2023-12-31") - START).astype(int))
        mar29 = int((np.datetime64("2024-03-29") - START).astype(int))
        got_dec = ledger.earned_pd_car_years(T, _day, 2023, dec31, companies)
        got_mar = ledger.earned_pd_car_years(T, _day, 2023, mar29, companies)
        np.testing.assert_allclose(got_dec, [425.0 / 365.0, 1.0], atol=1e-12)
        np.testing.assert_allclose(got_mar, [394.0 / 365.0, 1.0], atol=1e-12)
        # validate.earned_pd_car_years_as_of agrees independently
        val_dec = validate.earned_pd_car_years_as_of(T, 2023, pd.Timestamp("2023-12-31"), [1, 2]).to_numpy()
        val_mar = validate.earned_pd_car_years_as_of(T, 2023, pd.Timestamp("2024-03-29"), [1, 2]).to_numpy()
        np.testing.assert_allclose(val_dec, got_dec, atol=1e-12)
        np.testing.assert_allclose(val_mar, got_mar, atol=1e-12)
        # Statutory fee constants: $1 theft prevention + $4 motor vehicle assessment = $5 combined
        self.assertEqual(ledger.THEFT_FEE_PER_CAR_YEAR, 1.00)
        self.assertEqual(ledger.MOTOR_VEHICLE_FEE_PER_CAR_YEAR, 4.00)
        self.assertEqual(ledger.THEFT_FEE_PER_CAR_YEAR + ledger.MOTOR_VEHICLE_FEE_PER_CAR_YEAR, 5.00)


class PrivilegeTaxInstallmentsTest(unittest.TestCase):
    """ledger.privilege_tax_payments: $5,000 threshold, quarterly installments, March true-up and carryforward (finding 2)."""

    def test_threshold_installments_and_overpayment_carryforward(self) -> None:
        # 2022-01-01 to 2024-12-31 (36 months)
        start = np.datetime64("2022-01-01")
        V = int((np.datetime64("2024-12-31") - start).astype(int))
        cal = Calendar(start=start, valuation_day=V, horizon=V + 1)
        months = np.arange(36)
        years = 2022 + months // 12
        month_of = lambda d: ((start + np.asarray(d).astype("timedelta64[D]")).astype("M8[M]") - start.astype("M8[M]")).astype(np.int64)

        # 3 companies:
        # Co 0: opening annual WP $600k -> prior tax $3,000 (< $5,000): annual-only in 2022 (actual $4,000),
        #       still < $5,000 in 2023 (actual $6,000), then >= $5,000 in 2024 (quarterly installments of $1,500)!
        # Co 1: opening annual WP $2.0M -> prior tax $10,000 (>= $5,000): growing ($12,000 in 2022, $14,000 in 2023, $16,000 in 2024)
        # Co 2: opening annual WP $2.0M -> prior tax $10,000 (>= $5,000): shrinking in 2022 ($6,000 -> $4,000 overpayment
        #       carried forward to offset 2023 Q1/Q2/Q3 installments of $1,500 each!), then $8,000 in 2023, $8,000 in 2024.
        priv = np.zeros((3, 37), dtype=np.int64)
        def set_year(co, y_idx, annual_dollars):
            cents = annual_dollars * 100
            q, r = divmod(cents, 12)
            for m in range(12):
                priv[co, 1 + y_idx * 12 + m] = q + (1 if m < r else 0)

        set_year(0, 0, 4_000);  set_year(0, 1, 6_000);  set_year(0, 2, 7_000)
        set_year(1, 0, 12_000); set_year(1, 1, 14_000); set_year(1, 2, 16_000)
        set_year(2, 0, 6_000);  set_year(2, 1, 8_000);  set_year(2, 2, 8_000)
        opening_annual = np.array([600_000_00, 2_000_000_00, 2_000_000_00], dtype=np.int64)

        paid = ledger.privilege_tax_payments(priv, opening_annual, years, cal, start, V, month_of)

        # Co 0: 2022 -> no quarterly payments; 2023-03 -> $4,000; 2023 -> no quarterly payments; 2024-03 -> $6,000;
        #       2024 -> 4 quarterly installments of $1,500 (Apr, Jun, Sep, Dec)
        self.assertEqual(paid[0, 1:13].sum(), 0)
        self.assertEqual(paid[0, 15], 4_000_00)                    # 2023-03
        self.assertEqual(paid[0, 16:25].sum(), 0)                  # rest of 2023
        self.assertEqual(paid[0, 27], 6_000_00)                    # 2024-03
        for m in (28, 30, 33, 36):                                 # 2024 Apr, Jun, Sep, Dec
            self.assertEqual(paid[0, m], 1_500_00, m)

        # Co 1: 2022 -> 4 x $2,500; 2023-03 true-up $2,000; 2023 -> 4 x $3,000; 2024-03 true-up $2,000; 2024 -> 4 x $3,500
        for m in (4, 6, 9, 12):
            self.assertEqual(paid[1, m], 2_500_00, m)
        self.assertEqual(paid[1, 15], 2_000_00)
        for m in (16, 18, 21, 24):
            self.assertEqual(paid[1, m], 3_000_00, m)
        self.assertEqual(paid[1, 27], 2_000_00)
        for m in (28, 30, 33, 36):
            self.assertEqual(paid[1, m], 3_500_00, m)

        # Co 2: 2022 -> 4 x $2,500 = $10,000 paid vs $6,000 actual -> $4,000 overpayment on 2023-03 (0 paid in Mar).
        #       2023 quarterly installments are 4 x $1,500: Apr $1,500 absorbed (carry $2,500), Jun $1,500 absorbed
        #       (carry $1,000), Sep $1,500 -> pays $500 (carry $0), Dec -> pays $1,500.
        #       2024-03 true-up: actual $8,000 - $6,000 credits = $2,000 paid!
        self.assertEqual(paid[2, 15], 0)
        self.assertEqual(paid[2, 16], 0)                           # 2023-04 absorbed by credit
        self.assertEqual(paid[2, 18], 0)                           # 2023-06 absorbed by credit
        self.assertEqual(paid[2, 21], 500_00)                      # 2023-09 $1,500 - $1,000 remaining credit
        self.assertEqual(paid[2, 24], 1_500_00)                    # 2023-12 full $1,500
        self.assertEqual(paid[2, 27], 2_000_00)                    # 2024-03 true-up ($8k - $6k)
        # Total cash paid by Co 2 through 2024-03 == $10,000 + $500 + $1,500 + $2,000 == $14,000 == 2022 ($6k) + 2023 ($8k)
        self.assertEqual(paid[2, :28].sum(), 14_000_00)


class TotalLossModelTest(unittest.TestCase):
    """Age, value and peril elasticity in total-loss decisions (finding 5)."""

    def test_total_loss_threshold_decreases_with_vehicle_value(self) -> None:
        acv = np.array([3_000.0, 8_000.0, 15_000.0, 25_000.0, 40_000.0])
        thr = truth.total_loss_threshold(acv)
        np.testing.assert_allclose(thr, C.TOTAL_LOSS_THRESHOLD_BY_VALUE)
        self.assertTrue((np.diff(thr) < 0).all())

    def test_collision_quadrature_matches_simulation_across_ages_and_values(self) -> None:
        n = 150_000
        rng = np.random.default_rng(123)
        tl_rates = []
        for acv_val, age_val in ((32_000.0, 2.0), (16_000.0, 8.0), (5_500.0, 15.0)):
            age_f = float(np.interp(age_val, C.REPAIR_AGE_KNOTS, C.REPAIR_AGE_FACTOR))
            val_f = float(np.clip((acv_val / C.REPAIR_VALUE_REF) ** C.REPAIR_VALUE_EXPONENT, *C.REPAIR_VALUE_RANGE))
            repair_f = age_f * val_f
            _, paid_sim, tot_sim = truth.collision(rng.standard_normal(n), 1.0, repair_f, 1.0, acv_val, 500.0)
            _, paid_q, tot_q = truth.collision(truth.ZG, 1.0, repair_f, 1.0, acv_val, 500.0)
            self.assertAlmostEqual(float(paid_sim.mean()), float(paid_q.mean()), delta=60.0)
            self.assertAlmostEqual(float(tot_sim.mean()), float(tot_q.mean()), delta=0.01)
            tl_rates.append(float(tot_q.mean()))
        # Total-loss probability rises steeply from new high-value car to old low-value car
        self.assertLess(tl_rates[0], tl_rates[1])
        self.assertLess(tl_rates[1], tl_rates[2])

    def test_older_lower_value_car_has_higher_total_loss_rate_but_lower_repair_cost(self) -> None:
        age_new = float(np.interp(2.0, C.REPAIR_AGE_KNOTS, C.REPAIR_AGE_FACTOR))
        age_old = float(np.interp(15.0, C.REPAIR_AGE_KNOTS, C.REPAIR_AGE_FACTOR))
        self.assertLess(age_old, age_new)
        # Non-glass comp perils have positive repair elasticity
        for peril in ("ANIMAL", "HAIL_CAT", "WIND_CAT", "WEATHER", "VANDALISM", "OTHER_COMP", "THEFT_PARTIAL"):
            self.assertIn(peril, C.COMP_REPAIR_EXPONENT)
            self.assertGreater(C.COMP_REPAIR_EXPONENT[peril], 0.0)
        self.assertNotIn("GLASS", C.COMP_REPAIR_EXPONENT)
        self.assertNotIn("THEFT_TOTAL", C.COMP_REPAIR_EXPONENT)


class AuditF737a00ValidatorTest(unittest.TestCase):
    """End-to-end checks on a 2,500-policy generated book (large enough that two companies clear $5,000/yr
    privilege tax and one stays below $5,000/yr), plus negative controls for all six audit findings."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.cfg = replace(C.Config(), n_policies=2500, seed=19, out_dir=Path(cls.tmp.name))
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = generate(cls.cfg)
        cls.raw = validate.load(cls.cfg.out_dir)
        cls.raw_cols = {name: list(df.columns) for name, df in cls.raw.items()}
        cls.start = np.datetime64(cls.summary["start"])
        cls.valuation = np.datetime64(cls.summary["valuation"])
        cls.t = validate.rebuild(cls.raw, cls.summary["start"], cls.summary["valuation"])

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def tables(self) -> dict:
        return {k: v.copy() for k, v in self.t.items()}

    def run_checks(self, t: dict) -> list[str]:
        rep, out = validate.Report(calibrate=False), io.StringIO()
        with contextlib.redirect_stdout(out):
            validate.integrity_ledger_extension(rep, t, self.valuation)
            validate.integrity_audit_f737a00(rep, t, self.valuation)
            validate.calendar_year_loss_ratios(rep, t, self.start, self.valuation)
        return [line.split("] ", 1)[1] for line in out.getvalue().splitlines() if "[FAIL]" in line]

    def test_all_audit_checks_and_schema_pass(self) -> None:
        self.assertEqual(schema.problems(self.raw_cols), [])
        self.assertIn("roadside_dispatch", self.raw_cols)
        self.assertEqual(self.run_checks(self.t), [])
        # Both Pending quotes and quarterly tax installments exist in this 2,500-policy book
        self.assertGreater((self.t["quote"]["quote_status"] == "Pending").sum(), 0)
        gl = self.t["gl_journal"]
        paid_months = set(gl.loc[gl["journal_type"] == "Premium taxes paid", "accounting_period"].str[5:7])
        self.assertTrue({"03", "04", "06", "09", "12"} <= paid_months)
        self.assertGreater(len(self.t["roadside_dispatch"]), 0)

    def test_negative_controls_for_all_findings(self) -> None:
        # 1. Omitting $4 motor vehicle fee in year-end accrual fails premium-tax check
        t = self.tables()
        gl = t["gl_journal"]
        m_dr = (gl["journal_type"] == "Premium taxes") & (gl["accounting_period"] == "2024-12") & (gl["account_number"] == 6210)
        m_cr = (gl["journal_type"] == "Premium taxes") & (gl["accounting_period"] == "2024-12") & (gl["account_number"] == 2400)
        gl.loc[m_dr, "debit"] = (gl.loc[m_dr, "debit"] - 200.0).clip(lower=0)
        gl.loc[m_cr, "credit"] = (gl.loc[m_cr, "credit"] - 200.0).clip(lower=0)
        fails = self.run_checks(t)
        self.assertTrue(any(f.startswith("premium taxes, licenses and fees") for f in fails), fails)

        # 2. Collapsing quarterly tax payments into March fails quarterly installment check
        t = self.tables()
        gl = t["gl_journal"]
        q_rows = (gl["journal_type"] == "Premium taxes paid") & gl["accounting_period"].str[5:7].isin(["04", "06", "09", "12"])
        gl.loc[q_rows, "accounting_period"] = gl.loc[q_rows, "accounting_period"].str[:4] + "-03"
        fails = self.run_checks(t)
        self.assertTrue(any(f.startswith("companies clearing $5,000 prior-year privilege tax") for f in fails), fails)

        # 3. Breaking calendar-year GL tie-out fails calendar-year loss ratio tie check
        t = self.tables()
        gl = t["gl_journal"]
        lp = (gl["journal_type"] == "Claim payments") & (gl["accounting_period"] == "2024-06") & (gl["account_number"] == 5000)
        gl.loc[lp, "debit"] += 25.0
        fails = self.run_checks(t)
        self.assertTrue(any(f.startswith("calendar-year direct earned premium and incurred losses") for f in fails), fails)

        # 4. Marking a Pending quote Not Taken fails in-flight quote cutoff check
        t = self.tables()
        q = t["quote"]
        pi = q.index[q["quote_status"] == "Pending"][0]
        q.loc[pi, "quote_status"] = "Not Taken"
        fails = self.run_checks(t)
        self.assertTrue(any(f.startswith("in-flight quotes at the valuation cutoff") for f in fails), fails)

        # 6a. Dropping a vendor-paid ROADSIDE dispatch row fails reconciliation check
        t = self.tables()
        rd = t["roadside_dispatch"]
        pay = t["claim_payment"]
        paid_rd = pay[(pay["payment_type"] == "Loss") & (pay["payee_type"] == "Vendor")
                      & pay["claim_id"].isin(rd["claim_id"])]["claim_id"].iloc[0]
        t["roadside_dispatch"] = rd[rd["claim_id"] != paid_rd].reset_index(drop=True)
        fails = self.run_checks(t)
        self.assertTrue(any(f.startswith("every vendor-paid ROADSIDE claim has a matching roadside_dispatch") for f in fails), fails)

        # 6b. Dispatch timestamp preceding request timestamp fails timestamp order check
        t = self.tables()
        rd = t["roadside_dispatch"]
        rd.loc[0, "dispatch_timestamp"] = "2020-01-01 00:00"
        fails = self.run_checks(t)
        self.assertTrue(any(f.startswith("roadside dispatch timestamps are YYYY-MM-DD HH:MM") for f in fails), fails)

        # 6c. Wrong vendor type on roadside_dispatch fails table check
        t = self.tables()
        non_tow = t["vendor"].loc[t["vendor"]["vendor_type"] != "Towing Company", "vendor_id"].iloc[0]
        t["roadside_dispatch"].loc[0, "vendor_id"] = non_tow
        fails = self.run_checks(t)
        self.assertTrue(any(f.startswith("roadside_dispatch has unique dispatch_id") for f in fails), fails)

    def test_fee_and_installments_are_point_in_time(self) -> None:
        """Rebuilding the ledger at 2024-06-30 from only records dated by then reproduces every 2022-01..2024-06
        tax accrual, year-end PD exposure true-up, March fee filing, and quarterly privilege-tax installment."""
        cut = "2024-06-30"
        t = validate.load(self.cfg.out_dir)
        tx = t["premium_transaction"]
        dated = {
            "premium_transaction": np.maximum(tx["effective_date"], tx["processed_date"]),
            "exposure": t["exposure"]["rating_date"], "claim": t["claim"]["report_date"],
            "claim_feature": t["claim_feature"]["open_date"], "claim_payment": t["claim_payment"]["payment_date"],
            "claim_reserve_transaction": t["claim_reserve_transaction"]["transaction_date"],
            "billing_invoice": t["billing_invoice"]["issue_date"], "billing_receipt": t["billing_receipt"]["receipt_date"],
            "catastrophe": t["catastrophe"]["event_date"], "claim_status_history": t["claim_status_history"]["status_date"],
            "employee": t["employee"]["hire_date"], "quote": t["quote"]["quote_date"],
        }
        then = {**t, **{name: t[name][(when <= cut).to_numpy()].reset_index(drop=True) for name, when in dated.items()}}
        then["billing_invoice"] = then["billing_invoice"].assign(
            write_off_date=lambda d: d["write_off_date"].where(d["write_off_date"] <= cut))
        then["employee"] = then["employee"].assign(
            termination_date=lambda d: d["termination_date"].where(d["termination_date"] <= cut))
        day = int((np.datetime64(cut) - self.start).astype(int))
        cal = Calendar(start=self.start, valuation_day=day, horizon=day + 1)
        cfg = replace(self.cfg, valuation=cut)
        then.update(reserving.build(cfg, cal, then))
        then.update(reinsurance.build(cfg, cal, then))
        then.update(ledger.build(cfg, cal, then))
        full = t["gl_journal"]
        a = full[full["accounting_period"] <= "2024-06"].drop(columns=["journal_line_id"]).sort_values(
            ["journal_number", "account_number"]).reset_index(drop=True)
        b = then["gl_journal"].drop(columns=["journal_line_id"]).sort_values(
            ["journal_number", "account_number"]).reset_index(drop=True)
        self.assertEqual(len(a), len(b))
        np.testing.assert_allclose(a["debit"], b["debit"], atol=0.0051)
        np.testing.assert_allclose(a["credit"], b["credit"], atol=0.0051)


class LatentFixesTest(unittest.TestCase):
    """Regression tests for latent edge cases surfaced during full multi-seed rebuilds."""

    def test_scheduled_at_renewal_leaves_written_off_vehicle_ownership_intact(self) -> None:
        from types import SimpleNamespace
        from autoins import simulate

        start = np.datetime64("2022-01-01")
        cal = Calendar(start=start, valuation_day=1825, horizon=1826, used_car=np.ones(1827))
        loss_day = int((np.datetime64("2023-06-24") - start).astype(int))
        loan_end = int((np.datetime64("2023-07-24") - start).astype(int))
        offer_day = int((np.datetime64("2023-08-21") - start).astype(int))
        report_day = int((np.datetime64("2023-09-12") - start).astype(int))
        renewal_day = int((np.datetime64("2023-09-26") - start).astype(int))

        # Car 0: written off while financed (loan_end between loss and offer_day), reported after offer_day
        # Car 1: still active on the policy, same loan_end <= offer_day
        f = lambda a, b, dtype=None: np.array([a, b], dtype=dtype)
        v = {
            "active": f(False, True), "pol": f(0, 1), "salvage_title": f(False, False),
            "ownership": f("Financed", "Financed", object), "loan_end": f(loan_end, loan_end),
            "has_gap": f(True, True), "lease_until": f(-1, -1), "lease_end": f(truth.LEASE_RUNNING, truth.LEASE_RUNNING),
            "model_year": f(2019, 2019), "has_coll": f(True, True), "has_comp": f(True, True),
            "coll_ded_opt": f(2, 2), "comp_ded_opt": f(2, 2), "msrp": f(25_000.0, 25_000.0),
            "condition": f(1.0, 1.0), "service_day": f(-900, -900), "odo_at": f(40_000.0, 40_000.0),
            "odo_day": f(0, 0), "true_miles": f(10_000.0, 10_000.0), "loan_start": f(-900, -900),
            "loan_months": f(48, 48), "buy_months": f(0, 0), "loan_amount": f(20_000.0, 20_000.0),
            "loan_apr": f(0.06, 0.06), "loan_balloon": f(0.0, 0.0), "buy_apr": f(0.0, 0.0),
            "removal_reason": f(simulate.REMOVAL_REASONS.index("Total Loss"), 0),
            "removed_day": f(loss_day + 1, -1), "removal_known": f(report_day, -1),
        }
        sim = SimpleNamespace(st=SimpleNamespace(v=v), ref=SimpleNamespace(cal=cal))
        simulate._scheduled_at_renewal(sim, np.array([True, True]), np.array([renewal_day, renewal_day]),
                                       np.array([offer_day, offer_day]))
        self.assertEqual(v["ownership"].tolist(), ["Financed", "Owned"])
        self.assertEqual(v["has_gap"].tolist(), [True, False])


if __name__ == "__main__":
    unittest.main()
