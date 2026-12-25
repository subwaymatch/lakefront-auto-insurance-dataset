"""Regression tests for the realism audit of d5fdc35 (docs/realism-audit-d5fdc35.md):

1. A hard crash is hard on everyone: the tow, the injury, the total loss and the police report go together, at the same
   average cost.
2. A crash that hurt someone comes at night more often (config.INJURY_NIGHT_FACTOR).
3. Convictions fit the driver and the day (reference/offense_by_driver.csv, config.DUI_BY_AGE, DUI_WEEKDAY).
4. Phone use and late-night driving fall with age in the telematics data.
5. A bodily injury claim is settled or sued within two years (735 ILCS 5/13-202).
6. A letter explains a first-party damage claim's delay after 40 days (50 Ill. Adm. Code 919.80(b)(2)).
7. A refund goes back the way the premium was paid.

    python -m unittest tests.test_audit_d5fdc35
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
from autoins import claims, config as C, population, refdata, tables, telematics, truth  # noqa: E402
from autoins.pipeline import generate  # noqa: E402

CAL = refdata.load(C.Config()).cal


class Severity(unittest.TestCase):
    def test_tow_and_injury_follow_the_citys_crashes(self):
        rho = C.CRASH_SEVERITY_CORR
        self.assertAlmostEqual(rho["TOW"] * rho["INJURY"], 0.464, delta=0.03)       # someone in the other car
        self.assertTrue(0.45 <= rho["TOW"] * rho["MED"] <= 0.58)                    # someone in the towed car
        self.assertTrue(all(0 <= v < 1 for v in rho.values()))

    def test_selection_keeps_the_average_injury_cost(self):
        """Injuries picked from the harder crashes, with costs that rise with the severity, cost what they did on average."""
        r = np.random.default_rng(1)
        n, p, sigma = 600_000, 0.25, C.BI_SEV["sigma"]
        rho = C.CRASH_SEVERITY_CORR
        z = r.standard_normal(n)
        hit = truth.normal_cdf(-truth.correlated(z, rho["INJURY"], r)) < p
        cost = np.exp(sigma * truth.correlated(z, rho["INJURY_SEV"], r))[hit] / truth.selection_lift(p, rho["INJURY"] * rho["INJURY_SEV"], sigma)[0]
        self.assertAlmostEqual(hit.mean(), p, delta=0.003)
        self.assertAlmostEqual(cost.mean() / np.exp(sigma ** 2 / 2), 1.0, delta=0.03)

    def test_police_report_goes_with_the_tow_at_the_same_average(self):
        n = 40_000
        r = np.random.default_rng(2)
        towed = r.random(n) < C.TOW_P["AF_MV"]
        occ = pd.DataFrame(dict(occ=np.arange(n), peril="AF_MV", towed=towed, day=100, report_day=101, fault=100, excl=-1))
        f = pd.DataFrame(dict(occ=np.arange(n), cvg="PD", gross=1000.0, open_day=101, close_day=130, injury_type=""))
        got = claims._claim_detail(occ, f, np.random.default_rng(3), CAL).police_report.to_numpy()
        self.assertAlmostEqual(got.mean(), claims.POLICE_REPORT_P["AF_MV"], delta=0.01)
        self.assertAlmostEqual(got[towed].mean() - got[~towed].mean(), claims.POLICE_REPORT_TOWED, delta=0.02)


class Night(unittest.TestCase):
    def test_injury_crashes_come_later(self):
        n = 40_000
        day, u = np.arange(n) % 1800, np.random.default_rng(1).permutation((np.arange(n) + 0.5) / n)
        night = lambda g, h: np.isin(CAL.loss_hour(g, day, u, hurt=np.full(n, h)), [22, 23, 0, 1, 2, 3, 4]).mean()
        for g in C.INJURY_NIGHT_FACTOR:
            none, some, worst = (night(g, h) for h in (0, 1, 2))
            self.assertLess(none, some)
            self.assertLess(some, worst)
        self.assertEqual(night("theft", 0), night("theft", 2))

    def test_worst_injury_counts_only_real_harm(self):
        clm = pd.DataFrame(dict(claim_id=[1, 2, 3, 4]))
        f = pd.DataFrame(dict(claim_id=[1, 2, 2, 3], cvg=["BI", "MED", "BI", "BI"], gross=[0.0, 900.0, 9000.0, 500.0],
                              injury_type=["Soft Tissue", "Soft Tissue", "Fracture", "Laceration"]))
        self.assertEqual(tables.worst_injury(clm, f).tolist(), [0, 2, 1, 0])


class Convictions(unittest.TestCase):
    @staticmethod
    def drivers(n, male, age):
        return pd.DataFrame(dict(drv=np.arange(n), latent=np.ones(n), male=np.full(n, male), age=np.full(n, float(age))))

    def counts(self, male, age, n=120_000):
        t0 = np.zeros(n, dtype=np.int64)
        return population.violations(self.drivers(n, male, age), t0, t0 + 1461, np.random.default_rng(5), CAL)

    def test_dui_by_sex_age_and_weekday(self):
        men30, women30, men70, men17 = (self.counts(*x) for x in ((True, 30), (False, 30), (True, 70), (True, 17)))
        n = lambda v: int((v.description == "DUI").sum())
        self.assertAlmostEqual(n(men30) / n(women30), C.DUI_BY_SEX[0] / C.DUI_BY_SEX[1], delta=0.5)
        self.assertLess(n(men70), 0.25 * n(men30))
        self.assertLess(n(men17), 0.25 * n(men30))
        d = pd.concat([men30, women30])
        share = d[d.description == "DUI"].day.map(lambda x: CAL.weekday(np.array([x]))[0]).value_counts(normalize=True)
        self.assertAlmostEqual(share[[4, 5, 6]].sum(), sum(C.DUI_WEEKDAY[4:]) / 7, delta=0.03)
        self.assertTrue(d.day.between(0, 1460).all())

    def test_what_a_ticket_is_for_goes_with_age(self):
        young, old = self.counts(True, 18), self.counts(True, 78)
        part = lambda v, w: v.description[v.kind == "minor"].str.startswith(w).mean()
        self.assertGreater(part(young, "Speeding"), 1.3 * part(old, "Speeding"))
        self.assertGreater(part(old, "Failure to yield"), 1.3 * part(young, "Failure to yield"))

    def test_the_average_driver_keeps_the_mix(self):
        """Without a driver's group the offenses keep their shares, and the reference file averages about one."""
        w = population.offense_weights(C.MINOR_VIOLATIONS, C.MINOR_VIOLATION_P, np.full(3, refdata.ANY_DRIVER))
        np.testing.assert_allclose(w, np.tile(C.MINOR_VIOLATION_P, (3, 1)))
        for offense, lift in refdata.offense_lifts().items():
            self.assertEqual(len(lift), 17)
            self.assertTrue(0.8 < lift[:16].mean() < 1.2, offense)
        self.assertAlmostEqual(np.mean(C.DUI_WEEKDAY), 1.0, delta=0.01)
        self.assertEqual(set(C.OFFENSE_OF.values()), set(refdata.offense_lifts()))

    def test_crash_dui_goes_with_the_driver_and_the_day(self):
        n = 60_000
        day = np.arange(n) % 1400
        def duis(group):
            got = population.crash_tickets(np.random.default_rng(6), np.arange(n), day, np.full(n, "AF_SV"), np.ones(n), CAL, np.full(n, group))
            return got[got.description == "DUI"]
        man30, woman70 = duis(int(refdata.driver_group(True, 30))), duis(int(refdata.driver_group(False, 70)))
        self.assertGreater(len(man30), 2 * len(woman70))
        self.assertGreater((CAL.weekday(man30.day.to_numpy()) >= 4).mean(), 0.5)


class Telematics(unittest.TestCase):
    def test_phone_and_night_fall_with_age(self):
        n = 20_000
        run = lambda age, male: telematics.metrics(np.random.default_rng(1), np.ones(n), np.full(n, float(age)), np.full(n, 9000.0),
                                                   np.full(n, 5000.0), np.full(n, 180), np.full(n, male))
        m = {(a, s): run(a, s) for a in (20, 45, 75) for s in (True, False)}
        for s in (True, False):
            for k in ("phone_minutes", "night_pct"):
                self.assertGreater(m[20, s][k].mean(), m[45, s][k].mean())
                self.assertLess(m[75, s][k].mean(), 0.6 * m[45, s][k].mean())
        self.assertGreater(m[45, True]["night_pct"].mean(), m[45, False]["night_pct"].mean())
        self.assertGreater(m[45, False]["phone_minutes"].mean(), m[45, True]["phone_minutes"].mean())


class Deadline(unittest.TestCase):
    @staticmethod
    def features(n, litigated, close):
        return pd.DataFrame(dict(occ=np.arange(n), cvg="BI", gross=20_000.0, paid=20_000.0, day=np.arange(n) % 900, open_day=np.arange(n) % 900 + 20,
                                 close_day=np.arange(n) % 900 + close, litigated=litigated))

    def test_unsued_claims_settle_in_time(self):
        f = claims._injury_detail(self.features(3000, False, 900), CAL, np.random.default_rng(1))
        self.assertTrue((f.close_day - f.day <= claims.SUIT_LIMIT_DAYS).all() and (f.close_day >= f.open_day).all())
        early = claims._injury_detail(self.features(3000, False, 300), CAL, np.random.default_rng(1))
        self.assertTrue((early.close_day - early.day == 300).all())

    def test_some_suits_come_just_before_the_deadline(self):
        f = claims._injury_detail(self.features(8000, True, 300), CAL, np.random.default_rng(1))
        lag = (f.suit_day - f.day).to_numpy()
        self.assertTrue((lag <= claims.SUIT_LIMIT_DAYS).all() and (f.close_day > f.suit_day).all())
        self.assertAlmostEqual((lag > claims.SUIT_LIMIT_DAYS - claims.DEADLINE_MOST_DAYS - 5).mean(), claims.DEADLINE_SUIT_P, delta=0.06)


class DelayLetters(unittest.TestCase):
    def test_who_gets_a_letter(self):
        c = pd.DataFrame(dict(claim_id=[1, 2, 3, 4, 5], pol=[10, 20, 30, 40, 50], report_day=[100, 100, 100, 100, CAL.valuation_day - 20]))
        f = pd.DataFrame(dict(claim_id=[1, 2, 3, 4, 4, 5], cvg=["COLL", "COLL", "COMP", "PD", "COLL", "COLL"], open_day=[100] * 5 + [CAL.valuation_day - 20],
                              close_day=[200, 120, 200, 300, 300, CAL.valuation_day + 90],
                              paid_day=[190, 118, 110, claims.NO_DAY, claims.NO_DAY, claims.NO_DAY]))
        got = tables.claim_delays(CAL, c, f)
        self.assertEqual(got.pol.tolist(), [10, 40])      # one settled, one already paid in part, one not yet 40 days old
        self.assertTrue((got.day.to_numpy() == CAL.next_business(np.array([141, 141]))).all())
        self.assertEqual(C.DELAY_LETTER_DAYS, 40)


class AuditValidator(unittest.TestCase):
    """End-to-end on a generated book, with a negative control for each check."""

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
        """The failed checks; `strict`: statistical misses count too, as at full size."""
        rep, out = validate.Report(calibrate=strict), io.StringIO()
        with contextlib.redirect_stdout(out):
            validate.integrity_audit_d5fdc35(rep, t, self.summary["valuation"], self.summary["start"])
        return [line.split("] ", 1)[1] for line in out.getvalue().splitlines() if "[FAIL]" in line]

    def tables(self, *names) -> dict:
        return {k: v.copy() if k in names else v for k, v in self.t.items()}

    def fails(self, t: dict, *starts: str) -> None:
        got = self.run_checks(t)
        for start in starts:
            self.assertTrue(any(f.startswith(start) for f in got), (start, got))

    def test_checks_pass(self) -> None:
        self.assertEqual(self.run_checks(self.t, strict=False), [])

    def test_crashes_whose_parts_ignore_each_other(self) -> None:
        r = np.random.default_rng(1)
        t = self.tables("claim", "claim_feature")
        f = t["claim_feature"]
        tow = (f["coverage_code"] == "TOW").to_numpy()
        crash = t["claim"].loc[t["claim"]["cause_of_loss"] == "AF_MV", "claim_id"].to_numpy()
        mine = tow & f["claim_id"].isin(crash).to_numpy()
        f.loc[mine, "claim_id"] = r.choice(crash, int(mine.sum()), replace=False)
        self.fails(t, "an at-fault crash whose car is towed", "a car written off in an at-fault crash", "the police write up a crash")
        t = self.tables("claim")
        t["claim"]["loss_time"] = r.permutation(t["claim"]["loss_time"].to_numpy())
        t["claim"].loc[t["claim"]["claim_id"].isin(f.loc[f["coverage_code"].isin(["BI", "UM", "MED"]), "claim_id"]), "loss_time"] = "12:00"
        self.fails(t, "crashes in which someone is hurt")

    def test_convictions_that_fit_nobody(self) -> None:
        t = self.tables("driver_incident")
        i = t["driver_incident"]
        i.loc[i["description"] == "DUI", "incident_date"] = "2024-01-16"
        i.loc[i["incident_type"] == "Minor Violation", "description"] = np.random.default_rng(1).permutation(
            i.loc[i["incident_type"] == "Minor Violation", "description"].to_numpy())
        self.fails(t, "most DUI convictions", "speeding is a larger part")

    def test_telematics_blind_to_age(self) -> None:
        t = self.tables("telematics_score")
        s = t["telematics_score"]
        s["phone_use_minutes_per_100_miles"], s["night_driving_pct"] = 2.0, 2.0
        self.fails(t, "older drivers in the telematics program")

    def test_injury_claims_past_the_deadline(self) -> None:
        t = self.tables("claim_payment", "claim_feature")
        f, p = t["claim_feature"], t["claim_payment"]
        unsued = f.loc[(f["coverage_code"] == "BI") & f["suit_date"].isna(), "claim_feature_id"]
        first = p.index[p["claim_feature_id"].isin(unsued) & (p["transaction_type"] == "Final Payment")][0]
        p.loc[first, "payment_date"] = "2026-12-30"
        claim = f.loc[f["claim_feature_id"] == p.loc[first, "claim_feature_id"], "claim_id"].iloc[0]
        t["claim"] = t["claim"].assign(loss_date=t["claim"]["loss_date"].where(t["claim"]["claim_id"] != claim, "2024-01-02"))
        self.fails(t, "a bodily injury claim is settled within two years")
        t = self.tables("claim_feature")
        f = t["claim_feature"]
        sued = f["suit_date"].notna()
        day = f["claim_id"].map(t["claim"].set_index("claim_id")["loss_date"])
        f.loc[sued, "suit_date"] = (pd.to_datetime(day[sued]) + pd.Timedelta(days=200)).dt.strftime("%Y-%m-%d")
        self.fails(t, "some injury suits are filed in the last six months")

    def test_a_delay_left_unexplained(self) -> None:
        t = self.tables("customer_contact")
        c = t["customer_contact"]
        letters = c.index[c["purpose"] == "Claim Delay Explanation"]
        self.assertGreater(len(letters), 20)
        t["customer_contact"] = c.drop(letters[0])
        self.fails(t, "an insured whose claim for their own car")
        t = self.tables("customer_contact")
        t["customer_contact"].loc[letters[0], "contact_method"] = "Email"
        self.fails(t, "an insured whose claim for their own car")

    def test_a_record_read_after_the_driver_left(self) -> None:
        """A conviction posted after a driver's last insured day is published only if a row of theirs was rated again later."""
        label = "violations and prior-carrier losses reach the insurer"

        def failed(t) -> bool:
            rep, out = validate.Report(calibrate=False), io.StringIO()
            with contextlib.redirect_stdout(out):
                validate.integrity_people(rep, t["policy"], t["policy_term"], t["driver"], t["driver_incident"], t["exposure"])
            return any("[FAIL] " + label in line for line in out.getvalue().splitlines())
        self.assertFalse(failed(self.t))
        t = self.tables("driver_incident", "exposure")
        term = t["policy_term"]
        gone = term[term["cancel_date"].notna() & (term["cancel_date"] < "2026-06-01")]
        e = t["exposure"][t["exposure"]["policy_term_id"].isin(gone["policy_term_id"])].iloc[0]
        end = gone.set_index("policy_term_id")["cancel_date"][e["policy_term_id"]]
        posted, rated = ((pd.Timestamp(end) + pd.Timedelta(days=k)).strftime("%Y-%m-%d") for k in (30, 40))
        i = t["driver_incident"]
        k = i.index[i["source"] == "Motor Vehicle Record"][0]
        i.loc[k, ["driver_id", "incident_date", "known_date"]] = [e["driver_id"], end, posted]
        self.assertTrue(failed(t))
        t["exposure"].loc[e.name, "rating_date"] = rated
        self.assertFalse(failed(t))
        i.loc[k, "incident_date"] = posted                       # what a driver did after leaving is never published
        self.assertTrue(failed(t))

    def test_refunds(self) -> None:
        rec, term = self.t["billing_receipt"], self.t["policy_term"].set_index("policy_term_id")
        back = rec[rec["receipt_type"] == "Refund"]
        plan, reason = (back["policy_term_id"].map(term[c]) for c in ("payment_plan", "cancel_reason"))
        checks = reason.isin(["Non-Payment", "Insured Deceased"])
        self.assertTrue((back.loc[checks, "payment_method"] == "Check").all() and checks.any())
        eft = plan.str.contains("EFT")
        self.assertTrue((back.loc[eft & ~checks, "payment_method"] == "EFT").all())
        self.assertFalse((back.loc[~eft, "payment_method"] == "EFT").any())
        t = self.tables("billing_receipt")
        t["billing_receipt"].loc[back.index, "payment_method"] = "Check"
        self.fails(t, "a refund goes to the card")
        t = self.tables("billing_receipt")
        t["billing_receipt"].loc[back.index[~eft][:1], "payment_method"] = "EFT"
        self.fails(t, "a refund goes to the card")


if __name__ == "__main__":
    unittest.main()
