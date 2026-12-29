"""The general ledger: what the subledgers add up to, month by month.

Three small tables, built from the published tables alone (the bulk reserve and reinsurance tables of
reserving.py and reinsurance.py among them), so every figure can be rebuilt by a reader:

* gl_account: the chart of accounts.
* gl_journal: one balanced journal entry for each month, underwriting company and kind of activity, summarising
  that month's rows of a subledger. The activities, the subledger behind each and the accounts they move:

  ======================================  =============================  ==============================================================================
  journal                                 subledger                      entry
  ======================================  =============================  ==============================================================================
  Premiums written                        premium_transaction            Dr premiums receivable, Cr premiums written
  Change in unearned premium              premium_transaction            Dr change in unearned premium, Cr unearned premium
  Premium cash receipts                   billing_receipt, _invoice      Dr cash, Cr premiums receivable, Cr fees
  Premiums written off                    billing_invoice                Dr premiums written off, Cr premiums receivable
  Commission expense                      premium_transaction            Dr commission expense, Cr commissions payable
  Commissions paid                        agency_statement               Dr commissions payable, Cr cash
  Claim payments                          claim_payment                  Dr losses paid and adjustment expenses paid, Cr cash
  Claim recoveries                        claim_payment                  Dr cash, Cr salvage and subrogation recoveries
  Case reserve changes                    claim_reserve_transaction      Dr change in case reserves, Cr case reserves
  Bulk reserve changes                    ibnr_estimate                  Dr change in bulk loss reserves, Cr bulk loss reserves
  Reinsurance premiums ceded              reinsurance_cession            Dr premiums ceded, Cr ceding commission, Cr reinsurance payable
  Reinsurance recoveries                  reinsurance_recovery           Dr recoverable on paid losses, Cr recoveries on paid losses
  Ceded reserve changes                   reinsurance_cession            Dr recoverable on unpaid losses, Cr change in that recoverable
  Reinsurance settlements                 reinsurance_cession            Dr reinsurance payable, Cr recoverable on paid losses, Cr cash
  General expenses                        (a ratio to earned premium)    Dr general expenses, Cr general expenses payable
  General expenses paid                   (the month before's accrual)   Dr general expenses payable, Cr cash
  Claims staff expenses                   employee                       Dr claims staff salaries and benefits, Cr cash
  Premium taxes                           (a rate on premiums written)   Dr premium taxes, Cr premium taxes payable
  Premium taxes paid                      (the year before's accrual)    Dr premium taxes payable, Cr cash
  Investment income                       (a yield on the cash balance)  Dr cash, Cr investment income
  Capital contribution                    (a quarter end's balances)     Dr cash, Cr paid in surplus; the parent: Dr investments in affiliates, Cr cash
  Change in carrying value of affiliates  (the affiliates' surplus)      Dr investments in affiliates, Cr unrealized gains on affiliates
  ======================================  =============================  ==============================================================================

* agency_statement: the commission each agency earned in a month and the day it was paid: the subledger behind
  commissions payable.

How the entries are dated. A premium transaction is booked on its accounting date, the later of its effective
and processed dates (an endorsement keyed in November for a change from December is December's premium; one keyed
late is booked when it is keyed; a renewal is processed on its effective date). Each transaction is earned evenly
from its effective date to the end of its term, so unearned premium at a month end is what remains to be earned of
everything booked by then. Cash moves on
the receipt or payment date, a reserve change on its transaction date, a write-off on its write-off date. A
month's commission is paid to the agency in the middle of the next month.

The books open on the day before the extract begins with one entry: the premiums receivable, unearned premium
and commissions payable that the policies in force bring with them, the case reserves on the claims then open
(claim payments and reserve changes before the start belong to earlier years), cash, and the surplus that
balances them; the parent (PARENT_COMPANY) also holds its investment in the two companies it owns, their opening
surplus. Cash and surplus on that day are ASSUMED (config.OPENING_SURPLUS_SHARE, and
config.PARENT_OPENING_SURPLUS_SHARE for the parent); everything else follows from the tables. Acquisition costs are expensed as written. Fees are income when collected. Premiums receivable is one
account: premium written and not yet collected, whether billed or not, less premium paid ahead and refunds on
their way.

Beyond the subledgers the ledger carries what turns them into an income statement, each from a stated rule
(the constants below) or from a small table of its own:

* General expenses (every underwriting expense but commission, premium tax and fees: the salaries of underwriting,
  billing, sales and administration, rent, systems, advertising) are built up each month from what drives them
  (GENERAL_EXPENSE): the group's overhead, servicing for the policies in force, the new business written, the quotes
  asked for, and a small share of earned premium; accrued in the month and paid in the middle of the next.
* The claims department's salaries and benefits are adjusting and other expenses, as the annual statement reports
  them: each person in employee at the annual cost of their job title (CLAIMS_STAFF_COST, CLAIMS_STAFF_LOAD,
  CLAIMS_WAGE_LEVEL) for the days of the month they were employed, shared between the companies by the claim
  features each had open in the month (claim_status_history), and paid in the month.
* Premium taxes are Illinois' privilege tax (PREMIUM_TAX_RATE of each month's premiums written) and its two
  physical-damage vehicle assessments: the $1 theft-prevention fee (THEFT_FEE_PER_CAR_YEAR, 20 ILCS 4005/8(d)) and
  the $4 motor vehicle insurance assessment (MOTOR_VEHICLE_FEE_PER_CAR_YEAR, 20 ILCS 4005/8.6), $5.00 per earned
  physical-damage car-year in all. Physical-damage assessments are accrued monthly from physical-damage cars in force
  at month end, trued up at each full year-end to earned physical-damage car-years as then known, and reconciled and
  paid in full by 31 March of the next year. Companies whose prior-year privilege tax cleared $5,000 pay quarterly
  estimated installments (April, June, September and December) with a March 15 true-up; smaller books pay annually on
  15 March.
* Investment income is each month's opening balance of cash and short-term investments at the year's
  INVESTMENT_YIELD, received in cash at the month end (a balance below zero earns nothing).
* The bulk loss reserve (claims incurred but not reported, and development on known claims) is ibnr_estimate's
  figure at each month end; the month's change is the entry.
* Reinsurance follows reinsurance_cession and reinsurance_recovery: premium ceded as it is earned, less ceding
  commission, is owed to the reinsurers; their share of paid losses is recoverable when the loss is paid and
  their share of the case and bulk reserves is a recoverable on unpaid losses; each month's balance is settled
  in cash on the cession's settlement date.
* Capital. Lakefront Mutual, the parent, pays capital into a company it owns when a quarter end finds that company
  writing more than CAPITAL_THRESHOLD times its surplus in net premium over the latest twelve months, or holding less
  surplus than CAPITAL_FLOOR: enough to bring it back to CAPITAL_TARGET and the floor, rounded up to CAPITAL_UNIT,
  paid in cash early in the next month, as far as the surplus the parent can spare and its cash allow. Each decision
  reads only the ledger's balances at that quarter end. The company credits paid in surplus (3010); the parent debits
  its investments in affiliates (1400), which it carries at the affiliates' surplus at each month end, as statutory
  accounting values an insurance subsidiary: the month's
  change other than capital paid in is an unrealized gain or loss in its surplus (3020). A contribution so leaves
  the parent's surplus as it was, and the group's surplus is the parent's.

The books open without accrued expenses, taxes, a bulk reserve or reinsurance balances: the extract holds
nothing to work them out from, and they are taken as settled (ASSUMED). There are still no bonds or stocks
(all money is in one account), no federal income tax, no dividends and no reserve for unpaid adjustment
expenses beyond the case reserves: the claims department's cost of settling the claims open at a month end is
expensed as it is paid, not reserved for.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C

# (number, name, type, normal balance, statement line)
ACCOUNTS = [
    (1000, "Cash and short-term investments", "Asset", "Debit", "Balance sheet"),
    (1200, "Premiums receivable", "Asset", "Debit", "Balance sheet"),
    (1300, "Reinsurance recoverable on paid losses", "Asset", "Debit", "Balance sheet"),
    (1310, "Reinsurance recoverable on unpaid losses", "Asset", "Debit", "Balance sheet"),
    (1400, "Investments in affiliates", "Asset", "Debit", "Balance sheet"),
    (2100, "Unearned premium reserve", "Liability", "Credit", "Balance sheet"),
    (2200, "Commissions payable", "Liability", "Credit", "Balance sheet"),
    (2300, "General expenses payable", "Liability", "Credit", "Balance sheet"),
    (2400, "Premium taxes payable", "Liability", "Credit", "Balance sheet"),
    (2500, "Case loss reserves", "Liability", "Credit", "Balance sheet"),
    (2510, "Case loss adjustment expense reserves", "Liability", "Credit", "Balance sheet"),
    (2520, "Bulk loss reserves (incurred but not reported)", "Liability", "Credit", "Balance sheet"),
    (2600, "Reinsurance balances payable", "Liability", "Credit", "Balance sheet"),
    (3000, "Policyholders' surplus", "Equity", "Credit", "Balance sheet"),
    (3010, "Gross paid in and contributed surplus", "Equity", "Credit", "Balance sheet"),
    (3020, "Unrealized gains and losses on affiliates", "Equity", "Credit", "Balance sheet"),
    (4000, "Premiums written", "Revenue", "Credit", "Income statement"),
    (4010, "Change in unearned premium", "Revenue", "Debit", "Income statement"),
    (4020, "Premiums ceded to reinsurers", "Revenue", "Debit", "Income statement"),
    (4200, "Installment, late and returned-payment fees", "Revenue", "Credit", "Income statement"),
    (4300, "Investment income", "Revenue", "Credit", "Income statement"),
    (5000, "Losses paid", "Expense", "Debit", "Income statement"),
    (5010, "Salvage recoveries", "Expense", "Credit", "Income statement"),
    (5020, "Subrogation recoveries", "Expense", "Credit", "Income statement"),
    (5100, "Defense and cost containment expenses paid", "Expense", "Debit", "Income statement"),
    (5110, "Adjusting and other expenses paid", "Expense", "Debit", "Income statement"),
    (5120, "Claims staff salaries and benefits", "Expense", "Debit", "Income statement"),
    (5200, "Change in case loss reserves", "Expense", "Debit", "Income statement"),
    (5210, "Change in case loss adjustment expense reserves", "Expense", "Debit", "Income statement"),
    (5220, "Change in bulk loss reserves", "Expense", "Debit", "Income statement"),
    (5300, "Reinsurance recoveries on paid losses", "Expense", "Credit", "Income statement"),
    (5310, "Change in reinsurance recoverable on unpaid losses", "Expense", "Credit", "Income statement"),
    (6100, "Commission expense", "Expense", "Debit", "Income statement"),
    (6110, "Ceding commission", "Expense", "Credit", "Income statement"),
    (6200, "General expenses", "Expense", "Debit", "Income statement"),
    (6210, "Premium taxes, licenses and fees", "Expense", "Debit", "Income statement"),
    (6300, "Premiums written off", "Expense", "Debit", "Income statement"),
]
NORMAL = {a[0]: a[3] for a in ACCOUNTS}
# journal -> (code, subledger). Lines are (account, sign): +1 posts a positive amount to the account's debit side.
JOURNALS = {
    "Opening balances": ("OB", "premium_transaction, billing_receipt"),
    "Premiums written": ("PW", "premium_transaction"),
    "Change in unearned premium": ("UP", "premium_transaction"),
    "Premium cash receipts": ("CR", "billing_receipt"),
    "Premiums written off": ("WO", "billing_invoice"),
    "Commission expense": ("CE", "premium_transaction"),
    "Commissions paid": ("CP", "agency_statement"),
    "Claim payments": ("LP", "claim_payment"),
    "Claim recoveries": ("LR", "claim_payment"),
    "Case reserve changes": ("RS", "claim_reserve_transaction"),
    "Bulk reserve changes": ("IB", "ibnr_estimate"),
    "Reinsurance premiums ceded": ("RP", "reinsurance_cession"),
    "Reinsurance recoveries": ("RR", "reinsurance_recovery"),
    "Ceded reserve changes": ("RC", "reinsurance_cession"),
    "Reinsurance settlements": ("RX", "reinsurance_cession"),
    "General expenses": ("GE", "gl_journal"),
    "General expenses paid": ("GP", "gl_journal"),
    "Claims staff expenses": ("CS", "employee"),
    "Premium taxes": ("PT", "gl_journal"),
    "Premium taxes paid": ("TP", "gl_journal"),
    "Investment income": ("II", "gl_journal"),
    "Capital contribution": ("CC", "gl_journal"),
    "Change in carrying value of affiliates": ("AV", "gl_journal"),
    "Year-end closing": ("CL", "gl_journal"),
}
COMMISSION_PAY_DAY = 15            # a month's commission is paid on this day of the next month (or the next business day)
# General expenses: every underwriting expense but commission, premium tax and licenses and fees (the salaries of
# underwriting, billing, sales and administration, rent, systems, advertising). They are built up from what drives each
# kind (ASSUMED unit costs), not taken as a share of premium, so they follow the book's size, its new business and pay
# rather than its rates: from 2022 to 2026 premium per car rose about 40%, pay about 17% and the policies in force about
# 10%. Each month a company bears
#   fixed          the group's overhead a year (officers, finance, actuarial, legal, rent, core systems), a twelfth of it
#                  shared between the companies by the month's earned premium;
#   policy         a year's servicing for each policy in force on the month's last day (billing, statements, customer
#                  service, policy systems), a twelfth of it;
#   new_policy     each new-business policy booked in the month (underwriting, onboarding, marketing and agency
#                  support);
#   quote          each quote asked for in the month, bound or not (driving record, claims history and credit reports,
#                  rating), shared between the companies by the month's new business (by earned premium in a month
#                  with none);
#   premium_share  of its earned premium: what follows premium (rating bureau and advisory fees, card processing).
# The first three are at the year's pay level (CLAIMS_WAGE_LEVEL). The unit costs are set so that 2022 comes to 13% of
# earned premium, the flat share general expenses were once booked at, which with commission near 7% and the premium
# tax put the underwriting expense ratio near 21%, about where private passenger auto insurers ran (roughly a fifth to a
# quarter of premium, less for direct writers). The claims department is not in it: its cost is an adjustment expense
# (CLAIMS_STAFF_COST below), as the annual statement reports it, which with the claim files' own expenses brings
# adjustment expenses to about a ninth of premium.
GENERAL_EXPENSE = dict(fixed=1_000_000.0, policy=85.0, new_policy=250.0, quote=14.0, premium_share=0.015)
EXPENSE_PAY_DAY = 15               # a month's general expenses are paid on this day of the next month, or the next
                                   # business day (ASSUMED, as commissions are)
# Illinois' privilege tax on insurers: 0.5% of net taxable premium written, direct premiums less return premiums
# (ANCHORED: 215 ILCS 5/409, the rate since 1998 for business other than health). Any insurer whose prior-year
# privilege tax was $5,000 or more pays quarterly estimated installments on 15 April, 15 June, 15 September and
# 15 December of the tax year (each a quarter of the prior year's tax, less any overpayment credit carried forward),
# with an annual return and true-up on 15 March of the following year (ANCHORED: 215 ILCS 5/409; IDOI Form PRT1).
# Insurers below $5,000 pay the full year on 15 March. The fire marshal tax (fire lines only) and the Department's
# filing fees are left out.
PREMIUM_TAX_RATE = 0.005
PRIVILEGE_TAX_INSTALLMENT_THRESHOLD = 5_000        # dollars of prior-year privilege tax (215 ILCS 5/409)
PRIVILEGE_TAX_INSTALLMENTS = ((4, 15), (6, 15), (9, 15), (12, 15))
PREMIUM_TAX_DUE = (3, 15)          # annual privilege-tax return and true-up (or the next business day)
# Illinois physical-damage vehicle assessments (ANCHORED: IDOI Motor Vehicle Insurance Fee form): each insurer writing
# private passenger auto pays $1 per earned physical-damage car-year into the Vehicle Hijacking and Motor Vehicle
# Theft Prevention and Insurance Verification Trust Fund (20 ILCS 4005/8(d)) and $4 per earned physical-damage
# car-year under the Motor Vehicle Insurance Assessment (20 ILCS 4005/8.6), $5.00 in all, due on or before 1 April
# of the following year (paid on or before 31 March: MV_FEE_DUE). Booked with premium taxes in 6210 / 2400: estimated
# monthly at a twelfth of the combined $5 fee per physical-damage car in force at month end (known_in_force), trued up
# at each full year-end to exact earned physical-damage car-years as then known (earned_pd_car_years), and reconciled
# and paid in full when filed in March of the following year.
THEFT_FEE_PER_CAR_YEAR = 1.00
MOTOR_VEHICLE_FEE_PER_CAR_YEAR = 4.00
MV_FEE_DUE = (3, 31)               # due on or before 1 April (paid on the previous business day if weekend/holiday)
# Monthly yield on cash and short-term investments (ANCHORED: Federal Reserve H.15 / FRED series TB3MS, 3-Month
# Treasury Bill Secondary Market Rate, discount basis, monthly averages Jan 2022 - Nov 2026 and Dec 2026 daily mean,
# scaled by CASH_INVESTED_SHARE = 0.85 because operating cash kept in checking for daily claims/expense disbursements
# earns near zero; ASSUMED share). Eliminates the artificial Jan-1 annual staircase while tracking the 2022 Fed rate
# hike cycle (0.15% Jan 2022 -> 4.25% Dec 2022), the 2023-2024 peak (~5.3%), and the 2025-2026 easing/rebound.
CASH_INVESTED_SHARE = 0.85
TREASURY_3M_MONTHLY = {
    2022: (0.0015, 0.0033, 0.0044, 0.0076, 0.0098, 0.0149, 0.0223, 0.0263, 0.0313, 0.0372, 0.0415, 0.0425),
    2023: (0.0454, 0.0465, 0.0469, 0.0492, 0.0514, 0.0516, 0.0525, 0.0530, 0.0532, 0.0534, 0.0527, 0.0524),
    2024: (0.0522, 0.0524, 0.0524, 0.0524, 0.0525, 0.0524, 0.0520, 0.0505, 0.0472, 0.0451, 0.0442, 0.0427),
    2025: (0.0421, 0.0422, 0.0420, 0.0421, 0.0425, 0.0423, 0.0425, 0.0412, 0.0392, 0.0382, 0.0378, 0.0359),
    2026: (0.0358, 0.0360, 0.0361, 0.0361, 0.0360, 0.0366, 0.0373, 0.0372, 0.0394, 0.0405, 0.0412, 0.0429),
}
INVESTMENT_YIELD = {y: round(float(np.mean(m)) * CASH_INVESTED_SHARE, 4) for y, m in TREASURY_3M_MONTHLY.items()}


def monthly_yield(year: int, month: int) -> float:
    """Annualized investment yield on cash and short-term investments for calendar (year, month 1..12)."""
    if year in TREASURY_3M_MONTHLY:
        return round(TREASURY_3M_MONTHLY[year][month - 1] * CASH_INVESTED_SHARE, 6)
    first, last = min(TREASURY_3M_MONTHLY), max(TREASURY_3M_MONTHLY)
    base = TREASURY_3M_MONTHLY[first][0] if year < first else TREASURY_3M_MONTHLY[last][-1]
    return round(base * CASH_INVESTED_SHARE, 6)

# ---- the claims department (employee): its salaries and benefits are adjusting and other expenses, booked each month
# for the days each person was employed and paid in the month (ASSUMED: payroll and benefits are paid as they accrue).
# Annual wages by job title (ANCHORED: BLS Occupational Employment and Wage Statistics, May 2023, for claims adjusters,
# examiners and investigators, SOC 13-1031: a mean of $79,540 in the Chicago-Naperville-Elgin metropolitan area,
# against $75,770 nationally, whose 25th and 90th percentiles were $58,770 and $105,440; and for managers, all other,
# SOC 11-9199, $146,600 in the Chicago area). An adjuster, with $10,000 of payment authority, is paid at the
# occupation's 25th percentile, a senior adjuster and an SIU investigator at the Chicago mean, a supervisor at the
# 90th percentile (the percentiles scaled by the Chicago mean over the national one) and the claims manager at the
# Chicago mean for managers, all other (ASSUMED). A job title not listed is paid as an adjuster.
CLAIMS_STAFF_COST = {"Claims Adjuster": 61_700, "Senior Claims Adjuster": 79_540, "SIU Investigator": 79_540,
                     "Claims Supervisor": 110_700, "Claims Manager": 146_600}
# Benefits and the employer's payroll taxes on top of an annual salary (ANCHORED: BLS's Employer Costs for Employee
# Compensation, December 2023, put private industry's compensation at $43.11 an hour worked, of which wages were $30.33
# and paid leave $3.26; an annual salary already pays the leave, so the rest is 28% on top of it. ASSUMED: a little
# more, for the somewhat richer benefits of insurance employers).
CLAIMS_STAFF_LOAD = 1.30
# Each calendar year's pay against May 2023's (ASSUMED: raises of about 4% each January, near the rise in private
# industry wages and salaries in the Employment Cost Index in these years).
CLAIMS_WAGE_LEVEL = {2022: 0.96, 2023: 1.00, 2024: 1.04, 2025: 1.08, 2026: 1.12}

# ---- capital. Lakefront Mutual, the mutual at the head of the group, owns the two stock companies, Lakefront Preferred
# and Prairie Path (ASSUMED), and pays in capital when a quarter end finds one of them writing more than
# CAPITAL_THRESHOLD dollars of net premium (written less ceded, over the latest twelve months) for each dollar of
# surplus: enough to bring it back to CAPITAL_TARGET, rounded up to CAPITAL_UNIT, paid in cash on the CAPITAL_PAY_DAY of
# the next month, or the next business day. ANCHORED: the NAIC's IRIS ratio of net premiums written to surplus, whose
# usual range is up to 300%; the target of 250% leaves room for a year's growth (ASSUMED). The parent pays only out of
# the surplus its own premium does not need at the target, and only from the cash it holds. It carries the companies
# it owns at their surplus at each month end, never below zero (ANCHORED: the statutory equity method for insurance
# subsidiaries, SSAP No. 97), so a contribution moves its cash into its investment in them and leaves its surplus.
PARENT_COMPANY = "LFM"             # company_code of the parent
CAPITAL_THRESHOLD = 3.0
CAPITAL_TARGET = 2.5
CAPITAL_UNIT = 100_000             # dollars
# Illinois requires a company writing vehicle liability to hold paid-up capital of $1,000,000 and surplus of at least
# $500,000 besides (ANCHORED: 215 ILCS 5/13, Class 2 clause (b)), so its surplus as regards policyholders can never fall
# below $1,500,000 (STATUTORY_MINIMUM). The parent also pays capital into a company whose surplus a quarter end finds
# below CAPITAL_FLOOR, twice that, enough to bring it back to the floor (ASSUMED: a regulator expects a cushion well
# above the minimum; Illinois' smallest auto writers held $11 million to $24 million of surplus at the end of 2025,
# NAIC IRIS ratios). And each company opens with at least OPENING_SURPLUS_MIN (config.OPENING_SURPLUS_SHARE).
STATUTORY_MINIMUM = 1_500_000      # dollars
CAPITAL_FLOOR = 3_000_000          # dollars
OPENING_SURPLUS_MIN = 5_000_000    # dollars
CAPITAL_PAY_DAY = 10               # ASSUMED: within about ten days of the quarter end
NO_END = np.iinfo(np.int64).max // 4   # a day number after any date


def _cents(x) -> np.ndarray:
    return np.round(np.asarray(x, dtype=float) * 100).astype(np.int64)


def company_index(T: dict, policy_term_id) -> np.ndarray:
    """The underwriting company of each policy term, as an index into the companies in id order. A policy can move
    between the companies at a renewal (policy_term.company_id; policy.company_id is only its latest term's), so
    everything is booked to the company of the term it belongs to: a premium transaction, a bill or a receipt its
    term's; a claim, its payments and its reserves the term the loss happened in."""
    companies = np.sort(T["underwriting_company"].company_id.to_numpy())
    term = T["policy_term"]
    of = pd.Series(term.company_id.to_numpy(), index=term.policy_term_id.to_numpy())
    return np.searchsorted(companies, of.reindex(np.asarray(policy_term_id)).to_numpy())


def accounting_day(effective, processed) -> np.ndarray:
    """The day a premium transaction is booked: the later of its effective and processed days."""
    return np.maximum(effective, processed)


def unearned(amount, effective, expiration, booked, as_of: int) -> np.ndarray:
    """What is left to earn at the end of day `as_of` of each transaction booked by then (in the amount's units):
    a transaction earns evenly from its effective day to the term's expiration day."""
    left = np.clip((expiration - np.maximum(as_of + 1, effective)) / np.maximum(expiration - effective, 1), 0, 1)
    return np.round(amount * left * (booked <= as_of)).astype(np.int64)


def allocate(total: int, weights) -> np.ndarray:
    """`total` cents split in proportion to the weights, to the cent: each part rounded down, and the cents left
    over given one each to the largest remainders (the first of equals). Negative weights count as zero."""
    w = np.maximum(np.asarray(weights, dtype=float), 0.0)
    out = np.zeros(len(w), dtype=np.int64)
    if total == 0 or w.sum() <= 0:
        return out
    exact = total * w / w.sum()
    out = np.floor(exact).astype(np.int64)
    extra = np.argsort(-(exact - out), kind="stable")[:int(total - out.sum())]
    out[extra] += 1
    return out


def claims_staff_cost(employee: pd.DataFrame, day, first: np.ndarray, last: np.ndarray, month_days: np.ndarray,
                      years: np.ndarray) -> np.ndarray:
    """[month]: what the claims department cost in each month, in cents: each person's annual wage for their job title
    (CLAIMS_STAFF_COST) at the year's pay level (CLAIMS_WAGE_LEVEL), with benefits (CLAIMS_STAFF_LOAD), a twelfth of it
    for a whole month, prorated for the days of the month they were employed: from the hire date to the day before
    the termination date (from which they hold no files). first and last are each month's first and last days in the
    extract (the last month ends on the valuation day), as day numbers (day converts dates to them), month_days the
    days of each calendar month and years its calendar year. Only the employment dates up to each month's last day
    matter, so a later termination or hire changes no month already booked."""
    hired = day(employee.hire_date)
    gone = employee.termination_date.notna().to_numpy()
    left = np.where(gone, day(employee.termination_date.where(gone, "2200-01-01")) - 1, NO_END)
    annual = employee.job_title.map(CLAIMS_STAFF_COST).fillna(CLAIMS_STAFF_COST["Claims Adjuster"]).to_numpy(dtype=float)
    level = C.year_series(CLAIMS_WAGE_LEVEL, years)
    out = np.zeros(len(first), dtype=np.int64)
    for m in range(len(first)):
        days = np.maximum(np.minimum(left, last[m]) - np.maximum(hired, first[m]) + 1, 0)
        out[m] = int(round((annual * days).sum() * CLAIMS_STAFF_LOAD * level[m] / 12 / month_days[m] * 100))
    return out


def capital_needed(net_written, surplus) -> np.ndarray:
    """What each company needs paid in at a quarter end, in cents, from its net premium written over the latest twelve
    months and its surplus at the quarter end (both in cents): nothing while it writes no more than CAPITAL_THRESHOLD
    times its surplus (and has surplus) and its surplus is at least CAPITAL_FLOOR; otherwise what brings it to
    CAPITAL_TARGET times and to the floor, rounded up to CAPITAL_UNIT."""
    net_written, surplus = np.asarray(net_written, dtype=float), np.asarray(surplus, dtype=float)
    floor = CAPITAL_FLOOR * 100
    short = (surplus <= 0) | (net_written > CAPITAL_THRESHOLD * surplus) | (surplus < floor)
    gap, unit = np.maximum(np.maximum(net_written, 0) / CAPITAL_TARGET, floor) - surplus, CAPITAL_UNIT * 100
    return np.where(short & (gap > 0), np.ceil(gap / unit - 1e-9) * unit, 0).astype(np.int64)


def capital_given(need: np.ndarray, spare: float, cash: float) -> np.ndarray:
    """What the parent pays each company, in cents, against their needs: all of them while they fit in the surplus it
    can spare (its surplus beyond what its own premium needs at CAPITAL_TARGET) and the cash it holds, rounded down to
    CAPITAL_UNIT; otherwise that much shared in proportion to the needs, each share rounded down to CAPITAL_UNIT."""
    unit = CAPITAL_UNIT * 100
    can = max(np.floor(min(spare, cash) / unit) * unit, 0)
    need = np.asarray(need, dtype=np.int64)
    if need.sum() <= can:
        return need
    return (np.floor(need * (can / need.sum()) / unit) * unit).astype(np.int64)


def known_in_force(T: dict, day, when: np.ndarray, companies: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Policies, and cars with physical damage cover (collision or comprehensive), in force at the end of each of the
    days `when` as the company knew it that day, by company [company, day]. A term is in force from its effective day,
    once its new business or renewal is booked, to its expiration, unless the latest cancellation or reinstatement of
    it booked by then is a cancellation already in effect; a cancellation or endorsement booked later, though dated
    earlier, is not known yet. Its cars are those of its latest endorsement rated and in effect by then (exposure: each
    endorsement re-rates every car still on the term, which validate.py checks)."""
    tx = T["premium_transaction"]
    kind, term_id = tx.transaction_type.to_numpy(), tx.policy_term_id.to_numpy()
    eff = day(tx.effective_date)
    booked = accounting_day(eff, day(tx.processed_date))
    start = np.isin(kind, ["New Business", "Renewal"])
    expiry = day(T["policy_term"].set_index("policy_term_id").expiration_date.reindex(term_id[start]))
    terms = pd.DataFrame(dict(term=term_id[start], c=company_index(T, term_id[start]), eff=eff[start], booked=booked[start],
                              exp=expiry)).drop_duplicates("term")
    stops = np.isin(kind, ["Cancellation", "Reinstatement"])
    cx = pd.DataFrame(dict(term=term_id[stops], eff=eff[stops], booked=booked[stops], cancel=kind[stops] == "Cancellation",
                           order=np.flatnonzero(stops))).sort_values(["booked", "order"], kind="stable")
    ex = T["exposure"]
    cars = pd.DataFrame(dict(term=ex.policy_term_id.to_numpy(), e=ex.endorsement_number.to_numpy(),
                             rated=day(ex.rating_date), start=day(ex.coverage_start_date),
                             damage=(ex.collision_premium.to_numpy() > 0) | (ex.comprehensive_premium.to_numpy() > 0)))
    nc = len(companies)
    policies, damaged = np.zeros((nc, len(when)), dtype=np.int64), np.zeros((nc, len(when)), dtype=np.int64)
    for k, d in enumerate(when):
        latest = cx[cx.booked <= d].drop_duplicates("term", keep="last")
        off = latest.term[latest.cancel & (latest.eff <= d)]
        on = terms[(terms.booked <= d) & (terms.eff <= d) & (terms.exp > d) & ~terms.term.isin(off)]
        policies[:, k] = np.bincount(on.c, minlength=nc)
        known = cars[(cars.rated <= d) & (cars.start <= d) & cars.term.isin(on.term)]
        last = known.groupby("term").e.transform("max")
        n = known[(known.e == last) & known.damage].groupby("term").size()
        damaged[:, k] = np.bincount(on.set_index("term").c.reindex(n.index), weights=n.to_numpy(), minlength=nc).astype(np.int64)
    return policies, damaged


def earned_pd_car_years(T: dict, day, year: int, as_of: int, companies: np.ndarray) -> np.ndarray:
    """Earned physical-damage car-years in calendar `year` by underwriting company, as known on day `as_of`.

    Strictly point-in-time (zero hindsight): reads only New Business, Renewal, Cancellation and Reinstatement
    transactions booked by `as_of` and exposure endorsements rated by `as_of`, reconstructing each endorsement's
    span from the next known endorsement's coverage_start_date (never from a future-truncated coverage_end_date).
    Divides earned physical-damage car-days in `year` by the calendar year's actual days (365 or 366)."""
    nc = len(companies)
    y0 = int(day(np.array([f"{year}-01-01"]))[0])
    y1 = int(day(np.array([f"{year + 1}-01-01"]))[0])
    year_days = y1 - y0
    tx = T["premium_transaction"]
    kind, term_id = tx.transaction_type.to_numpy(), tx.policy_term_id.to_numpy()
    eff = day(tx.effective_date)
    booked = accounting_day(eff, day(tx.processed_date))
    start_m = np.isin(kind, ["New Business", "Renewal"]) & (booked <= as_of)
    if not start_m.any():
        return np.zeros(nc, dtype=float)
    expiry = day(T["policy_term"].set_index("policy_term_id").expiration_date.reindex(term_id[start_m]))
    terms = pd.DataFrame(dict(term=term_id[start_m], c=company_index(T, term_id[start_m]), eff=eff[start_m],
                              exp=expiry)).drop_duplicates("term")
    stops = np.isin(kind, ["Cancellation", "Reinstatement"]) & (booked <= as_of)
    if stops.any():
        cx = pd.DataFrame(dict(term=term_id[stops], eff=eff[stops], booked=booked[stops],
                               cancel=kind[stops] == "Cancellation", order=np.flatnonzero(stops))) \
            .sort_values(["booked", "order"], kind="stable").drop_duplicates("term", keep="last")
        cancel_eff = pd.Series(cx.eff.to_numpy(), index=cx.term.to_numpy())[cx.cancel.to_numpy()]
        end = np.minimum(terms.exp.to_numpy(), cancel_eff.reindex(terms.term).fillna(NO_END).to_numpy().astype(np.int64))
    else:
        end = terms.exp.to_numpy()
    terms = terms.assign(end=end)
    terms = terms[(terms.eff < y1) & (terms.end > y0)]
    if len(terms) == 0:
        return np.zeros(nc, dtype=float)
    ex = T["exposure"]
    keep = (day(ex.rating_date) <= as_of) & ex.policy_term_id.isin(terms.term).to_numpy()
    if not keep.any():
        return np.zeros(nc, dtype=float)
    rows = pd.DataFrame(dict(
        term=ex.policy_term_id.to_numpy()[keep], e=ex.endorsement_number.to_numpy()[keep],
        start=day(ex.coverage_start_date)[keep],
        pd_car=((ex.collision_premium.to_numpy()[keep] > 0) | (ex.comprehensive_premium.to_numpy()[keep] > 0)).astype(np.int64),
    ))
    grp = rows.groupby(["term", "e"], as_index=False, sort=True).agg(start=("start", "min"), pd_cars=("pd_car", "sum"))
    # Include Endorsement transactions booked by as_of that left zero vehicles on the term (no exposure row on that
    # effective date, e.g. a single-car total-loss removal before a replacement arrives): they end the prior span then.
    end_tx = (kind == "Endorsement") & (booked <= as_of) & np.isin(term_id, terms.term.to_numpy())
    if end_tx.any():
        tx_ev = pd.DataFrame(dict(term=term_id[end_tx], start=eff[end_tx])).drop_duplicates()
        have = pd.MultiIndex.from_frame(grp[["term", "start"]])
        gaps = tx_ev[~pd.MultiIndex.from_frame(tx_ev).isin(have)]
        if len(gaps):
            grp = pd.concat([grp[["term", "start", "pd_cars"]], gaps.assign(pd_cars=0)], ignore_index=True)
            grp = grp.sort_values(["term", "start", "pd_cars"], kind="stable").reset_index(drop=True)
    t_idx = terms.set_index("term")
    g_term = grp.term.to_numpy()
    g_start = grp.start.to_numpy()
    g_eff = t_idx.eff.reindex(g_term).to_numpy()
    g_end = t_idx.end.reindex(g_term).to_numpy()
    g_c = t_idx.c.reindex(g_term).to_numpy()
    same_next = np.r_[g_term[:-1] == g_term[1:], False]
    next_start = np.where(same_next, np.r_[g_start[1:], 0], g_end)
    span_start = np.maximum(g_start, g_eff)
    span_end = np.minimum(next_start, g_end)
    overlap = np.maximum(0, np.minimum(span_end, y1) - np.maximum(span_start, y0))
    return np.bincount(g_c, weights=overlap * grp.pd_cars.to_numpy(), minlength=nc) / year_days


def privilege_tax_payments(priv_tax: np.ndarray, opening_annual: np.ndarray, years: np.ndarray,
                           cal, start: np.datetime64, V: int, month_of) -> np.ndarray:
    """Cash payments of Illinois' 0.5% privilege tax by [company, month_col] (cents), following 215 ILCS 5/409 and
    IDOI Form PRT1.

    A company whose prior-year privilege tax cleared PRIVILEGE_TAX_INSTALLMENT_THRESHOLD ($5,000) pays four quarterly
    estimated installments on PRIVILEGE_TAX_INSTALLMENTS (Apr 15, Jun 15, Sep 15, Dec 15, or next business day),
    allocated to sum to the prior-year tax to the cent, followed by an annual return and true-up on PREMIUM_TAX_DUE
    (Mar 15 of the following year, or next business day). Companies below $5,000 pay annually on Mar 15. Any
    overpayment at the annual return carries forward as a credit reducing subsequent installments and returns."""
    nc, n_cols = priv_tax.shape
    paid = np.zeros((nc, n_cols), dtype=np.int64)
    threshold = PRIVILEGE_TAX_INSTALLMENT_THRESHOLD * 100
    prior_priv = np.round(PREMIUM_TAX_RATE * np.asarray(opening_annual, dtype=float)).astype(np.int64)
    credit_carry = np.zeros(nc, dtype=np.int64)
    for y in np.unique(years):
        yi = int(y)
        credits_y = np.zeros(nc, dtype=np.int64)
        for c in range(nc):
            if prior_priv[c] >= threshold:
                q_plan = allocate(int(prior_priv[c]), np.ones(len(PRIVILEGE_TAX_INSTALLMENTS)))
                for q_idx, (mo, dy) in enumerate(PRIVILEGE_TAX_INSTALLMENTS):
                    pay_q = int(cal.next_business(int((np.datetime64(f"{yi}-{mo:02d}-{dy:02d}") - start).astype(int))))
                    if 0 <= pay_q <= V:
                        amt = int(q_plan[q_idx])
                        apply = min(int(credit_carry[c]), amt)
                        credit_carry[c] -= apply
                        paid[c, int(month_of(pay_q)) + 1] += amt - apply
                        credits_y[c] += amt
        actual_y = priv_tax[:, 1:][:, years == y].sum(axis=1)
        pay_ret = int(cal.next_business(int((np.datetime64(f"{yi + 1}-{PREMIUM_TAX_DUE[0]:02d}-{PREMIUM_TAX_DUE[1]:02d}") - start).astype(int))))
        if 0 <= pay_ret <= V:
            k_ret = int(month_of(pay_ret)) + 1
            for c in range(nc):
                rem = int(actual_y[c]) - int(credits_y[c])
                if rem > 0:
                    apply = min(int(credit_carry[c]), rem)
                    credit_carry[c] -= apply
                    paid[c, k_ret] += rem - apply
                else:
                    credit_carry[c] += -rem
        prior_priv = actual_y
    return paid


def general_expenses(T: dict, day, earned: np.ndarray, policies: np.ndarray, month_end: np.ndarray, month_of,
                     years: np.ndarray, companies: np.ndarray) -> np.ndarray:
    """Each month's general expenses by company, in cents [company, month] (GENERAL_EXPENSE): overhead shared by earned
    premium, servicing for the policies in force at the month end (`policies`, known_in_force), the new business booked
    in the month, the quotes asked for in it shared by that new business, and a share of earned premium. Overhead and
    the costs per policy are at the year's pay level (CLAIMS_WAGE_LEVEL)."""
    G, nc, n_months = GENERAL_EXPENSE, len(companies), len(month_end)
    level = C.year_series(CLAIMS_WAGE_LEVEL, years)
    tx = T["premium_transaction"]
    new = tx[tx.transaction_type.to_numpy() == "New Business"]
    m = month_of(accounting_day(day(new.effective_date), day(new.processed_date)))
    c = company_index(T, new.policy_term_id)
    nb = np.zeros((nc, n_months))
    keep = (m >= 0) & (m < n_months)
    np.add.at(nb, (c[keep], m[keep]), 1)
    q = T["quote"]
    q = q[q.quote_version.to_numpy() == 1]
    qm = month_of(day(q.quote_date))
    quotes = np.bincount(qm[(qm >= 0) & (qm < n_months)], minlength=n_months).astype(float)
    e = np.maximum(earned.astype(float), 0)
    share = lambda w: np.where(w.sum(0) > 0, w / np.where(w.sum(0) > 0, w.sum(0), 1), 1 / nc)       # by column
    dollars = (G["fixed"] / 12 * level * share(e) + (G["policy"] / 12 * policies + G["new_policy"] * nb) * level
               + G["quote"] * quotes * share(np.where(nb.sum(0) > 0, nb, e)) + G["premium_share"] * earned / 100)
    return np.round(dollars * 100).astype(np.int64)


def features_open(T: dict, day, first: np.ndarray, last: np.ndarray, nc: int) -> np.ndarray:
    """[company, month]: the claim features open at some time in each month (between its first and last days), from
    claim_status_history: a feature is open from each `Open` or `Reopened` row to its next row (a `Closed` one), so
    one opened or closed during the month counts. A feature is its claim's company's: the company of the policy term
    the loss happened in. A month reads only rows dated by its last day: a later close or reopening changes nothing."""
    h = T["claim_status_history"]
    out = np.zeros((nc, len(first)), dtype=np.int64)
    if len(h) == 0:
        return out
    h = h.assign(d=day(h.status_date)).sort_values(["claim_feature_id", "d", "status_id"], kind="stable")
    fid, d = h.claim_feature_id.to_numpy(), h.d.to_numpy()
    last_row = np.r_[fid[1:] != fid[:-1], True]
    until = np.where(last_row, NO_END, np.r_[d[1:], 0])                 # open until the feature's next row
    clm = T["claim"]
    of_claim = pd.Series(company_index(T, clm.policy_term_id), index=clm.claim_id.to_numpy())
    co = of_claim.reindex(h.claim_id.to_numpy()).to_numpy()
    keep = h.status.isin(["Open", "Reopened"]).to_numpy() & ~pd.isna(co)
    fid, since, until, co = fid[keep], d[keep], until[keep], co[keep].astype(np.int64)
    for m in range(len(first)):
        on = (since <= last[m]) & (until >= first[m])
        f = pd.DataFrame({"f": fid[on], "c": co[on]}).drop_duplicates("f")     # (closed and reopened in the month: once)
        out[:, m] = np.bincount(f.c.to_numpy(), minlength=nc)[:nc]
    return out


def build(cfg: C.Config, cal, T: dict) -> dict:
    """Returns {"gl_account", "gl_journal", "agency_statement"} from the published tables T."""
    start = cal.start.astype("M8[D]")
    V = cal.valuation_day
    day = lambda s: (pd.to_datetime(s).to_numpy().astype("M8[D]") - start).astype(np.int64)
    month0 = start.astype("M8[M]")
    first_of = lambda m: int(((month0 + np.timedelta64(int(m), "M")).astype("M8[D]") - start).astype(int))   # day number
    month_of = lambda d: ((start + np.asarray(d).astype("timedelta64[D]")).astype("M8[M]") - month0).astype(np.int64)
    n_months = int(month_of(V)) + 1
    month_end = np.array([min(first_of(m + 1) - 1, V) for m in range(n_months)])

    pol = T["policy"]
    companies = np.sort(T["underwriting_company"].company_id.to_numpy())
    # everything is booked to the company of the policy term it belongs to (a policy can move company at a renewal)
    ci = lambda policy_term_id: company_index(T, policy_term_id)
    nc = len(companies)

    def by_month(m, c, cents) -> np.ndarray:
        """(company, month) totals of cents for rows dated in the extract; month -1 collects everything earlier."""
        keep = m < n_months
        out = np.zeros((nc, n_months + 1), dtype=np.int64)
        np.add.at(out, (c[keep], np.maximum(m[keep], -1) + 1), cents[keep])
        return out

    # ---- premium: written, unearned, commission
    tx = T["premium_transaction"]
    eff, booked = day(tx.effective_date), accounting_day(day(tx.effective_date), day(tx.processed_date))
    exp = day(T["policy_term"].set_index("policy_term_id").expiration_date.reindex(tx.policy_term_id))
    tc, tm = ci(tx.policy_term_id), month_of(booked)
    wp, com = _cents(tx.written_premium), _cents(tx.commission_amount)
    written, commission = by_month(tm, tc, wp), by_month(tm, tc, com)
    upr = np.zeros((nc, n_months + 1), dtype=np.int64)          # column 0: the day before the extract begins
    for k, d in enumerate(np.r_[-1, month_end]):
        np.add.at(upr[:, k], tc, unearned(wp, eff, exp, booked, int(d)))

    # ---- billing: cash, split into premium and fees through the bill each receipt pays
    rec, inv = T["billing_receipt"], T["billing_invoice"]
    bill_premium = pd.Series(_cents(inv.premium_amount), index=inv.invoice_id.to_numpy())
    amount = _cents(rec.amount)
    kind = rec.receipt_type.to_numpy()
    billed = pd.to_numeric(rec.invoice_id, errors="coerce").fillna(-1).astype(np.int64).to_numpy()     # blank on refunds
    on_bill = bill_premium.reindex(billed).fillna(0).to_numpy().astype(np.int64)
    prem_part = np.where(kind == "Refund", amount, np.where(kind == "Returned Payment", -on_bill, on_bill))
    rc, rm = ci(rec.policy_term_id), month_of(day(rec.receipt_date))
    cash_in, collected = by_month(rm, rc, amount), by_month(rm, rc, prem_part)
    wo = inv[inv.write_off_date.notna() & ~inv.write_off_date.astype(str).isin(["", "nan", "None", "<NA>"])]
    written_off = by_month(month_of(day(wo.write_off_date)), ci(wo.policy_term_id), _cents(wo.amount_due))

    # ---- commission statements: each agency's month, paid in the middle of the next month
    agency_of = pd.Series(pol.agency_id.to_numpy(), index=pol.policy_id.to_numpy()).reindex(tx.policy_id).to_numpy()
    ag = T["agency"]
    agent = ag.agency_id[ag.channel != "Direct"].to_numpy()
    s = pd.DataFrame(dict(agency_id=agency_of, m=tm, wp=wp, com=com))
    s = s[np.isin(s.agency_id, agent) & (s.m >= -1) & (s.m < n_months)]
    s = s.groupby(["m", "agency_id"], as_index=False)[["wp", "com"]].sum()
    s = s[(s.wp != 0) | (s.com != 0)].reset_index(drop=True)
    pay = cal.next_business(np.array([first_of(m + 1) + COMMISSION_PAY_DAY - 1 for m in s.m.to_numpy()], dtype=np.int64))
    paid = pay <= V
    D = lambda d: pd.Series(cal.date(np.asarray(d))).dt.strftime("%Y-%m-%d").to_numpy()
    period = lambda m: np.array([str(month0 + np.timedelta64(int(k), "M")) for k in np.asarray(m)])
    statement = pd.DataFrame({
        "statement_id": np.arange(1, len(s) + 1), "agency_id": s.agency_id.to_numpy(), "statement_month": period(s.m),
        "written_premium": s.wp.to_numpy() / 100, "commission_amount": s.com.to_numpy() / 100,
        "payment_date": pd.array(np.where(paid, D(pay), None), dtype="object"),
        "payment_method": pd.array(np.where(paid, "EFT", None), dtype="object")})
    # the ledger pays each company's share of a month's commission when the statements are paid
    com_paid = np.zeros_like(commission)
    for m in range(-1, n_months - 1):
        pay_m = cal.next_business(first_of(m + 1) + COMMISSION_PAY_DAY - 1)
        if pay_m <= V:
            com_paid[:, int(month_of(pay_m)) + 1] += _agents_commission(tc, tm, com, agency_of, agent, m, nc)

    # ---- claims: payments, recoveries, case reserves
    clm_term = pd.Series(T["claim"].policy_term_id.to_numpy(), index=T["claim"].claim_id.to_numpy())
    cp = T["claim_payment"]
    pc_, pm = ci(clm_term.reindex(cp.claim_id).to_numpy()), month_of(day(cp.payment_date))
    amt, ptype, ttype = _cents(cp.amount), cp.payment_type.to_numpy(), cp.transaction_type.to_numpy()
    pick = lambda mask: by_month(pm[mask], pc_[mask], amt[mask])
    loss, dcc = pick(ptype == "Loss"), pick((ptype == "Expense") & (ttype == "DCC Expense"))
    ao = pick((ptype == "Expense") & (ttype != "DCC Expense"))
    salvage, subro = -pick(ptype == "Salvage Recovery"), -pick(ptype == "Subrogation Recovery")
    rs = T["claim_reserve_transaction"]
    rc_, rsm = ci(clm_term.reindex(rs.claim_id).to_numpy()), month_of(day(rs.transaction_date))
    chg, rtype = _cents(rs.change_amount), rs.reserve_type.to_numpy()
    res_loss, res_exp = by_month(rsm[rtype == "Loss"], rc_[rtype == "Loss"], chg[rtype == "Loss"]), \
        by_month(rsm[rtype != "Loss"], rc_[rtype != "Loss"], chg[rtype != "Loss"])

    # ---- the journal
    lines = []

    def post(name, c, k, entries):
        """One journal for company index c in month column k (0 = opening). entries: (account, cents), positive
        meaning a debit; lines of zero are left out and an entry with no lines is not written."""
        entries = [(a, int(v)) for a, v in entries if v != 0]
        if entries:
            lines.extend((name, c, k, a, max(v, 0), max(-v, 0)) for a, v in entries)

    # opening balances, the day before the extract begins: what the policies in force bring, cash and surplus
    term_months = pd.Series(pol.term_months.to_numpy(), index=pol.policy_id.to_numpy()).reindex(tx.policy_id).to_numpy()
    opening = tx.transaction_type.isin(["New Business", "Renewal"]).to_numpy() & (tm < 0)
    annual = np.bincount(tc[opening], (wp * 12 / term_months)[opening], nc)
    codes = T["underwriting_company"].set_index("company_id").company_code.reindex(companies).to_numpy()
    parent = int(np.flatnonzero(codes == PARENT_COMPANY)[0]) if (codes == PARENT_COMPANY).any() else -1
    share = np.where(np.arange(nc) == parent, C.PARENT_OPENING_SURPLUS_SHARE, C.OPENING_SURPLUS_SHARE)
    own = np.array([max(int(round(share[c] * annual[c] / 100, -5)), OPENING_SURPLUS_MIN) * 100 for c in range(nc)], dtype=np.int64)
    # the parent's investment in the companies it owns: their surplus on the day the books open (it carries them at
    # their surplus throughout: see "Change in carrying value of affiliates" below)
    owned = np.zeros(nc, dtype=np.int64)
    if parent >= 0:
        owned[parent] = own.sum() - own[parent]
    for c in range(nc):
        receivable = written[c, 0] - collected[c, 0] - written_off[c, 0]
        payable = _agents_commission(tc, tm, com, agency_of, agent, -1, nc)[c]
        surplus = own[c] + owned[c]
        reserved = res_loss[c, 0] + res_exp[c, 0]          # case reserves on the claims open when the extract begins
        cash = surplus - owned[c] - receivable + upr[c, 0] + payable + reserved
        post("Opening balances", c, 0, [(1000, cash), (1200, receivable), (1400, owned[c]), (2100, -upr[c, 0]),
                                        (2200, -payable), (2500, -res_loss[c, 0]), (2510, -res_exp[c, 0]), (3000, -surplus)])
        for k in range(1, n_months + 1):
            d_upr = upr[c, k] - upr[c, k - 1]
            fees = cash_in[c, k] - collected[c, k]
            post("Premiums written", c, k, [(1200, written[c, k]), (4000, -written[c, k])])
            post("Change in unearned premium", c, k, [(4010, d_upr), (2100, -d_upr)])
            post("Premium cash receipts", c, k, [(1000, cash_in[c, k]), (1200, -collected[c, k]), (4200, -fees)])
            post("Premiums written off", c, k, [(6300, written_off[c, k]), (1200, -written_off[c, k])])
            post("Commission expense", c, k, [(6100, commission[c, k]), (2200, -commission[c, k])])
            post("Commissions paid", c, k, [(2200, com_paid[c, k]), (1000, -com_paid[c, k])])
            paid_out = loss[c, k] + dcc[c, k] + ao[c, k]
            post("Claim payments", c, k, [(5000, loss[c, k]), (5100, dcc[c, k]), (5110, ao[c, k]), (1000, -paid_out)])
            back = salvage[c, k] + subro[c, k]
            post("Claim recoveries", c, k, [(1000, back), (5010, -salvage[c, k]), (5020, -subro[c, k])])
            post("Case reserve changes", c, k, [(5200, res_loss[c, k]), (2500, -res_loss[c, k]),
                                                (5210, res_exp[c, k]), (2510, -res_exp[c, k])])

    # ---- beyond the subledgers (see the module docstring): the bulk reserve and reinsurance from their tables,
    # general expenses and premium taxes from the premium booked, investment income from the cash balance
    month_index = pd.Series(np.arange(n_months), index=period(np.arange(n_months)))
    in_month = lambda t: month_index.reindex(t.accounting_period).to_numpy().astype(np.int64)
    in_grid = lambda t: np.searchsorted(companies, t.company_id.to_numpy())
    est, ces, rcv = T["ibnr_estimate"], T["reinsurance_cession"], T["reinsurance_recovery"]
    bulk = by_month(in_month(est), in_grid(est), _cents(est.ibnr_estimate))
    cm, cc = in_month(ces), in_grid(ces)
    due = _cents(ces.ceded_premium) - _cents(ces.ceding_commission)
    ceded, ceding = by_month(cm, cc, _cents(ces.ceded_premium)), by_month(cm, cc, _cents(ces.ceding_commission))
    ceded_reserves = by_month(cm, cc, _cents(ces.ceded_case_reserve) + _cents(ces.ceded_ibnr))
    rv_m, got = month_of(day(rcv.recovery_date)), _cents(rcv.recovery_amount)
    recovered = by_month(rv_m, in_grid(rcv), got)
    # a month's reinsurance account is settled on its cession's settlement date: what is owed to the reinsurers less
    # the recoveries on the losses paid in that month
    of_account = pd.Series(got).groupby([period(rv_m), rcv.company_id.to_numpy(), rcv.treaty_id.to_numpy()]).sum()
    of_account = of_account.reindex(pd.MultiIndex.from_arrays([ces.accounting_period, ces.company_id, ces.treaty_id])) \
        .fillna(0).to_numpy().astype(np.int64)
    done = ces.settlement_date.notna().to_numpy()
    sm = month_of(day(ces.settlement_date[done]))
    settled_due, settled_got = by_month(sm, cc[done], due[done]), by_month(sm, cc[done], of_account[done])
    earned = written[:, 1:] - np.diff(upr, axis=1)                          # [company, month]
    years = (month0 + np.arange(n_months)).astype("M8[Y]").astype(int) + 1970                # each month's calendar year
    policies, damaged = known_in_force(T, day, month_end, companies)
    expense = np.c_[np.zeros(nc, dtype=np.int64), general_expenses(T, day, earned, policies, month_end, month_of, years, companies)]
    priv_tax = np.round(PREMIUM_TAX_RATE * written).astype(np.int64)
    priv_tax[:, 0] = 0
    mv_rate_cents = (THEFT_FEE_PER_CAR_YEAR + MOTOR_VEHICLE_FEE_PER_CAR_YEAR) * 100
    mv_fee = np.zeros_like(priv_tax)
    mv_fee[:, 1:] = np.round(mv_rate_cents / 12 * damaged).astype(np.int64)   # monthly estimate: 1/12 of $5 per PD car
    expense_paid = np.zeros_like(expense)
    for m in range(n_months - 1):                                            # a month's expenses, paid in the next
        pay_m = cal.next_business(first_of(m + 1) + EXPENSE_PAY_DAY - 1)
        if pay_m <= V:
            expense_paid[:, int(month_of(pay_m)) + 1] += expense[:, m + 1]
    # privilege tax: quarterly estimated installments when prior-year tax >= $5,000, with March 15 true-up
    tax_paid = privilege_tax_payments(priv_tax, annual, years, cal, start, V, month_of)
    # physical-damage assessments ($1 theft + $4 motor vehicle): true up at each full year-end to earned PD car-years
    # as then known, and reconcile and pay in full on or before March 31 of the following year
    year_complete = {int(p_[:4]): k + 1 for k, p_ in enumerate(period(np.arange(n_months)))
                     if p_.endswith("-12") and first_of(k + 1) - 1 <= V}
    for y in np.unique(years):
        yi = int(y)
        if yi not in year_complete:
            continue
        k_dec = year_complete[yi]
        est_y = mv_fee[:, 1:][:, years == y].sum(axis=1)
        dec31_fee = np.round(mv_rate_cents * earned_pd_car_years(T, day, yi, int(month_end[k_dec - 1]), companies)).astype(np.int64)
        mv_fee[:, k_dec] += dec31_fee - est_y
        pay_fee = int(cal.prev_business(int((np.datetime64(f"{yi + 1}-{MV_FEE_DUE[0]:02d}-{MV_FEE_DUE[1]:02d}") - start).astype(int))))
        if 0 <= pay_fee <= V:
            k_pay = int(month_of(pay_fee)) + 1
            filed_fee = np.round(mv_rate_cents * earned_pd_car_years(T, day, yi, pay_fee, companies)).astype(np.int64)
            mv_fee[:, k_pay] += filed_fee - dec31_fee
            tax_paid[:, k_pay] += filed_fee
    tax = priv_tax + mv_fee
    # the claims department: each month's salaries and benefits, shared between the companies by the claim features
    # each had open in the month (evenly in a month with none open), and paid in the month
    first = np.maximum([first_of(m) for m in range(n_months)], 0)
    month_days = np.array([first_of(m + 1) - first_of(m) for m in range(n_months)])
    staff_cost = claims_staff_cost(T["employee"], day, first, month_end, month_days, years) \
        if "employee" in T else np.zeros(n_months, dtype=np.int64)
    workload = features_open(T, day, first, month_end, nc) if "claim_status_history" in T else np.zeros((nc, n_months))
    staff = np.zeros((nc, n_months + 1), dtype=np.int64)
    for m in range(n_months):
        staff[:, m + 1] = allocate(int(staff_cost[m]), workload[:, m] if workload[:, m].sum() > 0 else np.ones(nc))
    for c in range(nc):
        for k in range(1, n_months + 1):
            post("Claims staff expenses", c, k, [(5120, staff[c, k]), (1000, -staff[c, k])])
            d_bulk, d_ceded = bulk[c, k] - bulk[c, k - 1], ceded_reserves[c, k] - ceded_reserves[c, k - 1]
            owed = ceded[c, k] - ceding[c, k]
            post("Bulk reserve changes", c, k, [(5220, d_bulk), (2520, -d_bulk)])
            post("Reinsurance premiums ceded", c, k, [(4020, ceded[c, k]), (6110, -ceding[c, k]), (2600, -owed)])
            post("Reinsurance recoveries", c, k, [(1300, recovered[c, k]), (5300, -recovered[c, k])])
            post("Ceded reserve changes", c, k, [(1310, d_ceded), (5310, -d_ceded)])
            post("Reinsurance settlements", c, k, [(2600, settled_due[c, k]), (1300, -settled_got[c, k]),
                                                   (1000, settled_got[c, k] - settled_due[c, k])])
            post("General expenses", c, k, [(6200, expense[c, k]), (2300, -expense[c, k])])
            post("General expenses paid", c, k, [(2300, expense_paid[c, k]), (1000, -expense_paid[c, k])])
            post("Premium taxes", c, k, [(6210, tax[c, k]), (2400, -tax[c, k])])
            post("Premium taxes paid", c, k, [(2400, tax_paid[c, k]), (1000, -tax_paid[c, k])])
    # investment income, the parent's carrying value of the companies it owns and capital contributions, last and month
    # by month, as each depends on the others: a month's investment income is its opening balance of cash (everything
    # posted to account 1000 before the month, capital paid in or out included) at the year's yield for the days of
    # the month; at each month end the parent carries each company it owns at that company's surplus (never below
    # zero); a quarter end's contributions are decided on the balances at its end and paid in the month after
    cash, surplus, net_written = (np.zeros((nc, n_months + 1), dtype=np.int64) for _ in range(3))
    equity = [a[0] for a in ACCOUNTS if a[2] in ("Equity", "Revenue", "Expense")]
    for _, c, k, a, dr, cr in lines:
        cash[c, k] += (dr - cr) * (a == 1000)
        surplus[c, k] += (cr - dr) * (a in equity)
        net_written[c, k] += (cr - dr) * (a in (4000, 4020))               # premium written less premium ceded
    month_of_year = (month0 + np.arange(n_months)).astype(int) % 12 + 1
    yields = np.array([monthly_yield(int(y), int(mo)) for y, mo in zip(years, month_of_year)], dtype=float)
    days = month_end - first + 1
    paid_in = np.zeros((nc, n_months + 1), dtype=np.int64)    # capital received in each period (the parent's: paid out)
    revalued = np.zeros(n_months + 1, dtype=np.int64)          # the change in the parent's carrying value of its companies
    balance, held = cash[:, 0].copy(), surplus[:, 0].copy()   # cash and surplus at the end of each period in turn
    owns = np.arange(nc) != parent
    carrying = int(np.maximum(held[owns], 0).sum()) if parent >= 0 else 0
    for k in range(1, n_months + 1):
        for c in range(nc):
            income = int(round(max(int(balance[c]), 0) * yields[k - 1] * days[k - 1] / 365))
            post("Investment income", c, k, [(1000, income), (4300, -income)])
            balance[c] += cash[c, k] + income + paid_in[c, k]
            held[c] += surplus[c, k] + income + (paid_in[c, k] if c != parent else 0)
        if parent >= 0:
            worth = int(np.maximum(held[owns], 0).sum())
            revalued[k] = worth - carrying - paid_in[owns, k].sum()       # their results, not the capital paid in
            held[parent] += revalued[k]
            carrying = worth
        m = k - 1
        if parent < 0 or month_of_year[m] % 3 or month_end[m] < first_of(m + 1) - 1:
            continue                                                     # not a quarter's last day
        pay = int(cal.next_business(first_of(m + 1) + CAPITAL_PAY_DAY - 1))
        if pay > V:
            continue                                                     # paid after the extract ends
        twelve = net_written[:, max(1, k - 11):k + 1].sum(axis=1) * 12 / min(k, 12)     # at an annual rate in the first year
        need = np.where(owns, capital_needed(twelve, held), 0)
        given = capital_given(need, held[parent] - max(twelve[parent], 0) / CAPITAL_TARGET, balance[parent])
        paid_in[:, int(month_of(pay)) + 1] += given
        paid_in[parent, int(month_of(pay)) + 1] -= given.sum()
    for c in range(nc):
        for k in range(1, n_months + 1):
            if c == parent:
                post("Capital contribution", c, k, [(1400, -paid_in[c, k]), (1000, paid_in[c, k])])
                post("Change in carrying value of affiliates", c, k, [(1400, revalued[k]), (3020, -revalued[k])])
            else:
                post("Capital contribution", c, k, [(1000, paid_in[c, k]), (3010, -paid_in[c, k])])

    # each 31 December the year's income statement accounts are closed to surplus (a year not ended by the valuation
    # date is left open, even when the valuation falls in December: its last period runs only to the valuation date):
    # after closing they stand at zero, and surplus has moved by the year's net income
    income = [a[0] for a in ACCOUNTS if a[4] == "Income statement"]
    j = pd.DataFrame(lines, columns=["journal", "c", "k", "account", "debit", "credit"])
    act = j[(j.k > 0) & j.account.isin(income)]
    year_end = {p_[:4]: k + 1 for k, p_ in enumerate(period(np.arange(n_months)))
                if p_.endswith("-12") and first_of(k + 1) - 1 <= V}
    net = (act.debit - act.credit).groupby([act.c.to_numpy(), period(act.k.to_numpy() - 1).astype("U4"), act.account.to_numpy()]).sum()
    for (c, y), g in net.groupby(level=[0, 1]):
        if y in year_end:
            post("Year-end closing", c, year_end[y], [(a, -v) for (_, _, a), v in g.items()] + [(3000, g.sum())])
    j = pd.DataFrame(lines, columns=["journal", "c", "k", "account", "debit", "credit"])
    order = {name: i for i, name in enumerate(JOURNALS)}
    j["o"] = j.journal.map(order)
    j = j.sort_values(["k", "c", "o"], kind="stable").reset_index(drop=True)
    post_day = np.where(j.k.to_numpy() == 0, -1, month_end[np.maximum(j.k.to_numpy() - 1, 0)])
    code = T["underwriting_company"].set_index("company_id").company_code.reindex(companies[j.c.to_numpy()]).to_numpy()
    per = period(j.k.to_numpy() - 1)
    journal = pd.DataFrame({
        "journal_line_id": np.arange(1, len(j) + 1),
        "journal_number": [f"JE-{p}-{k}-{JOURNALS[n][0]}" for p, k, n in zip(per, code, j.journal)],
        "accounting_period": per, "posting_date": D(post_day), "company_id": companies[j.c.to_numpy()],
        "journal_type": j.journal.to_numpy(), "source_table": j.journal.map(lambda n: JOURNALS[n][1]).to_numpy(),
        "account_number": j.account.to_numpy(), "debit": j.debit.to_numpy() / 100, "credit": j.credit.to_numpy() / 100})
    accounts = pd.DataFrame(ACCOUNTS, columns=["account_number", "account_name", "account_type", "normal_balance", "financial_statement"])
    return {"gl_account": accounts, "gl_journal": journal, "agency_statement": statement}


def _agents_commission(tc, tm, com, agency_of, agent, m: int, nc: int) -> np.ndarray:
    """Each company's commission booked in month m on agents' business (direct business earns none). tc, tm, com
    and agency_of are each premium transaction's company index, booking month, commission and agency."""
    k = (tm == m) & np.isin(agency_of, agent)
    return np.bincount(tc[k], com[k], nc).astype(np.int64)
