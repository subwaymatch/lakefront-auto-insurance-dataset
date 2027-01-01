# Lakefront auto insurance dataset realism audit

**Coding-agent handoff · January 1, 2027 · `main` at `9ba45c4` · follow-up to PR #45**

This audit rebuilt `main` at `9ba45c4` (the samples refresh after PR #45) for the default seed (`20250101`) and seed `101`. Both builds matched the content hashes the last audit recorded (`73bca2455acfa3cd` and `aaf1f009d2be8315`), and the default passed all 516 validation checks. It then looked for things a claims, billing or underwriting manager would not believe, mostly by following single records across tables.

It found **eleven problems**, all fixed. The largest is that no other driver's car was ever a total loss, so body shops were paid up to $100,000 to repair one. The rest are about when things happen and who is paid. Rebuilding seed 23 then turned up two rare faults already on `main`, fixed too ([below](#two-rare-faults-seed-23-turned-up)).

## Findings

| # | Finding | Before (default; seed 101) | After (default; seed 101) |
| --- | --- | --- | --- |
| 1 | Non-payment cancellations spike as the extract opens | First quarter of 2022 against the mean of the next four: 581 against 270; 615 against 264 | 274 against 263; 302 against 278 |
| 2 | Other drivers' cars are never written off | Written off: 0 of 5,109; 0 of 5,091 cars paid for. Body-shop payments of $20,000 or more: 57; 58. Largest: $100,000; $73,490 | 21.8%; 21.8% written off (1,127 of 5,160; 1,112 of 5,109). Body-shop payments of $20,000 or more: 12; 4. Largest: $28,758; $20,000 |
| 3 | Medical reviews are billed the day the claim closes, after the settlement they inform | Billed on the closing day: bodily injury 99.0%; 98.6%. Uninsured motorist 96.8%; 97.8%. Medical payments 95.5%; 95.4% | Bodily injury 0.1%; 0.1%. Uninsured motorist and medical payments 0%; 0% |
| 4 | Injury claims no one pursued carry a paid medical review | 69.3%; 70.1% of bodily injury features closed unpaid | 14.4%; 13.0% |
| 5 | The first claims manager was hired before the company was founded (January 1, 2000) | August 20, 1997; July 14, 1998 | January 3, 2000 on both |
| 6 | Payments held for a fraud review go out the day it closes | 85.6% of 285; 84.3% of 248 | 0 of 239; 0 of 275 (median wait 6; 7 days) |
| 7 | Another insurer's property damage demand is paid in installments | 464; 492 demands paid in parts | 0; 0 |
| 8 | Injury claims are paid again after the claimant has signed a release | Supplemental payments: 66; 73 | 0; 0 |
| 9 | Telematics scores pile up at 100 | Scores of 100: 3,899; 3,857. Of 99: 479; 543 | Of 100: 467; 440. Of 99: 570; 554 |
| 10 | Only bank drafts are ever returned unpaid, never checks | Returned checks: 0; 0 (drafts 7,525; 7,348) | 468; 467 (0.7% of checks) |
| 11 | Customers get a letter confirming a cancellation the company has not booked yet | 9 of 9; 6 of 6 cancellations waiting to be booked on the valuation date | 0 of 4; 0 of 5 |

"Cars paid for" are property damage features on crashes with another car (`AF_MV`) with a loss payment.

### 1. Terms already running when the extract opens

**Evidence.** Non-payment cancellations in the first quarter of 2022 were about twice those of any later quarter. A term that began in, say, August 2021 drew its chance of cancellation for the whole term, and the missed installment was then chosen from those left after January 1. All of the term's risk landed on its last few months.

**Fix.** `simulate._still_to_miss` gives such a term only the risk still ahead of it: with chance *p* over the term and share *a* of that risk still to come, *pa* / (1 − *p*(1 − *a*)). Terms that begin inside the extract are unchanged.

### 2. The other driver's car can be a total loss

**Evidence.** `total_loss` covered the insured's own car only, and no property damage feature had salvage or tax and fees. CCC reports that 22.1% of all claims it valued in 2024 and 22.8% in 2025 were total losses [CCC][ccc]. Illinois has required insurers to reimburse third-party claimants' sales tax on a replacement since policies issued or renewed on July 1, 2022 [215 ILCS 5/154.9][il_tax].

**Fix.**
- `claims._third_parties` decides who each property damage claim pays and whether the car was written off. The data has no value for that car, so the chance rises with the amount owed at 2024's costs: even at $13,000 and certain from $30,000 (`THIRD_PARTY_TOTAL_LOSS`, TUNED to CCC's share).
- A car written off is paid for in one payment, to its owner or to the insurer that has paid them, never to a body shop.
- Where the owner was paid for the whole car, the company sells the wreck. An owner who buys a replacement within 30 days is reimbursed the tax and fees, in the share of the car paid for and only while the limit has room.
- `claim_feature.third_party_total_loss` is new. It is `Y` only once the company has paid, so an open feature does not give its outcome away.
- The answer key's expected property damage cost includes the salvage and the tax (`truth.expected`).

Counting own and other drivers' cars together, as CCC does, 22.6% of the cars paid for are now total losses on the default build and 22.5% on seed 101. They were 16.2% and 16.1%.

What is left for repairs averages $4,593; $4,533, against the $4,730 CCC gives for 2024.

### 3 and 4. Medical reviews

**Evidence.** Nearly every medical review was billed on the day its feature closed, often after the settlement. About 70% of injury features closed without payment had one, including claims that were never pursued and so had no medical bills to review.

**Fix.** A review is billed between 35% and 95% of the way from the feature's opening to its settlement, and never after the day before it, unless no business day falls in between (`REVIEW_BILLED_AT`, ASSUMED). It is drawn on 70% of claims pursued without a suit and 8% of those never pursued (`INJURY_REVIEW_P`, ASSUMED). Adjustment expenses fall by about 0.2 points of premium as a result.

### 5. Staff older than the company

**Fix.** `payments.employees` starts nobody before `config.FOUNDED`.

### 6. Payments held for a fraud review

**Evidence.** PR #45 stopped payments during a review by closing the review on the day of the first payment, so the two nearly always shared a date.

**Fix.** The file is cleared 1 to 7 business days before the payment goes out (`SIU_RELEASE_BUSINESS_DAYS`, ASSUMED). A payment due just after the valuation date would have left its file shown as open, though a later extract would show it cleared earlier. `claims.develop` now passes on the day such a payment is due, so a file reads the same in both.

### 7 and 8. Payments in parts, and after a release

**Fix.** Another insurer's demand is for what it has already paid, so it is paid in one payment and not reopened. Injury features no longer reopen for a supplement (`REOPEN_P`), since an injury claim is settled against a signed release.

### 9. Telematics scores

**Evidence.** The score was cut off at 100, so about one window in fifteen had a perfect score, eight times as many as scored 99.

**Fix.** Above 80 (`SCORE_KNEE`, ASSUMED) each further point is harder to earn, and 100 is reached only by the smoothest drivers. Order is kept. The discount is at its maximum from 95, so fewer drivers now earn it.

### 10. Returned checks

**Fix.** About 0.6% of checks paid on time come back (`RETURNED_CHECK_P`, ASSUMED: half the rate of drafts), with the $25 fee and a `Returned Payment Notice`. The household then writes another.

### 11. Letters ahead of the books

**Evidence.** Found while tracing a bank draft taken the day after a customer died. The company had not yet acted on the death, so the draft was right. The confirmation letter, already sent, was not.

**Fix.** `tables._communications` sends the confirmation when the cancellation is booked. One not booked by the valuation date has none yet.

## Two rare faults seed 23 turned up

- **A $15.92 settlement.** A struck cyclist's damage came to less than the $25 minimum payment, and was paid. No one now claims another party's property damage of less than that (`truth.simulate`).
- **A check that read the wrong close date.** A medical payments claim was settled on December 11, 2025; the customer hired a lawyer for the uninsured motorist claim on December 30; and the medical claim reopened in February for one more bill. The check on lawyers shared between the two claims compared the lawyer's date with the second close. It now uses the first, as the generator does.

## Looked at and left alone

Weekend contacts (all automated emails), the number of bills due on the 1st of the month, settlements at the policy limit, replacement delays, the endorsement mix, medical payments limits, fleet mix, names, licensing, retention, severity trends, quotes, rental days, the salvage ratio, commissions and the ledger.

## Validation

Six seeds were built with the final code: the default, 101, 7, 11, 23 and 42, each with 43,368 policies to December 31, 2026. All six pass all 530 checks (516 before) with no warnings, every calibration band included. A second default build is byte-identical. Across the five seeds of `scripts/seed_spread.py`, all 85 bands hold on every seed.

| | Default: before | Default: after | Seed 101: before | Seed 101: after |
|---|--:|--:|--:|--:|
| Policy terms | 196,594 | 198,072 | 196,719 | 197,727 |
| Drivers | 77,405 | 77,477 | 77,257 | 77,261 |
| Insured vehicles | 108,823 | 109,203 | 108,668 | 109,283 |
| Exposure rows | 454,655 | 457,603 | 450,905 | 455,857 |
| Claims | 30,581 | 30,631 | 30,216 | 30,667 |
| Claim features | 49,160 | 49,061 | 48,233 | 49,173 |
| Payments | 72,554 | 70,791 | 70,497 | 70,458 |
| Reserve transactions | 130,737 | 130,053 | 127,117 | 129,848 |
| Claimants | 9,058 | 9,109 | 8,913 | 9,107 |
| Driver incidents | 40,707 | 40,885 | 40,187 | 40,408 |
| Invoices | 850,998 | 859,682 | 847,267 | 855,603 |
| Receipts | 865,180 | 875,384 | 860,814 | 871,344 |
| Customer contacts | 393,969 | 396,954 | 392,718 | 396,943 |
| General ledger lines | 8,148 | 8,173 | 8,107 | 8,128 |
| Claims staff | 40 | 40 | 38 | 38 |
| SIU referrals | 382 | 341 | 345 | 383 |
| Roadside dispatches | 5,802 | 5,914 | 5,922 | 5,905 |
| Vendors | 715 | 715 | 715 | 715 |
| Overall loss ratio | 69.0% | 69.8% | 71.1% | 71.1% |
| Non-catastrophe losses against expected | 0.974 | 0.988 | 1.004 | 1.007 |
| Checks passed, with this audit's validator | 518 of 530 | 530 of 530 | 518 of 530 | 530 of 530 |
| Content hash | `73bca2455acfa3cd` | `dc1f35a1ce362d70` | `aaf1f009d2be8315` | `68468054a757ae7c` |
| Operating-table hash | `624208ab4ff3a69f` | `e44ddab35b7488b1` | `32f786de5bb8c28f` | `540dac66fa9e9d24` |
| Answer-key hash | `41ea9525707690cd` | `11e39230b4978bde` | `2f8f558ddc70c521` | `d91b0a9bd89fa014` |

| Seed | Content hash | Operating-table hash | Answer-key hash | Loss ratio | Non-cat. against expected | Checks |
|---|---|---|---|--:|--:|---|
| `20250101` (default) | `dc1f35a1ce362d70` | `e44ddab35b7488b1` | `11e39230b4978bde` | 69.8% | 0.988 | 530 of 530 |
| `101` | `68468054a757ae7c` | `540dac66fa9e9d24` | `d91b0a9bd89fa014` | 71.1% | 1.007 | 530 of 530 |
| `7` | `7a16047b00638550` | `b9ce6ea8f1f56056` | `4ea48ae9da851ba2` | 69.9% | 0.985 | 530 of 530 |
| `11` | `b3e0856a63e1d1e6` | `55088d216e76f631` | `287682d536967741` | 73.6% | 1.025 | 530 of 530 |
| `23` | `f8768efc57072ff7` | `d11e8ee87f02173d` | `d1b9c8731c105a97` | 69.9% | 0.995 | 530 of 530 |
| `42` | `571755dc6e56878b` | `7d4a6b2e75bb8d0e` | `23220cb53afcad30` | 70.4% | 0.996 | 530 of 530 |

Run on the two builds of `main` at `9ba45c4`, the new validator fails the same 12 of its 14 new checks on each and nothing else. The other two (who buys a wreck, and the other driver's tax and fees) have nothing to test there, as `main` has neither.

Existing checks that changed:

- Five on tax, fees and settlement assumed the insured's car. They now leave property damage features to the new checks, and the property damage limit counts the other driver's tax and fees.
- The notice of cancellation sent the day a payment comes back is checked for bank drafts only. A returned check follows the calendar of any unpaid bill.
- "Post-death receipts are settled by estate check" now skips a cancellation the company has not yet booked. It could fail on a sound book.
- "No pile-up of older cars at the catalog's first model year" now counts cars, not car-years. The default build has the same seven 1981 cars as before. Two of their households now stay longer, which was enough to fail the old limit (17 car-years against 16). Setting older cars to 1981 rather than redrawing them would leave 15 to 19 on three seeds, and the new limit (11.5 to 12.7 there) catches all three.

One test from PR #45 (`test_negative_controls_injury_siu_and_medical`) failed wherever `pyarrow` is installed, which the release workflow does before it runs the tests. It is fixed, so it no longer stops a release.

The unit tests pass with the release workflow's `pyarrow` 26.0.1: 559 run, one of them skipped. Sixteen are new: 14 in `tests/test_audit_9ba45c4.py`, with negative controls for the new checks, and one for each of the two rare faults. The website's typecheck, tests and build pass with the refreshed samples, and `scripts/data_dictionary.py` finds a description for every table and column.

## What is still simpler than life

[limitations.md](limitations.md) has these in full:

- The other driver's car has no recorded value, no valuation day and no lender, and is not transferred to the Total Loss and Theft Unit. Rental and loss of use are inside the amount paid.
- CCC's share covers all claims. It publishes no split for liability claims, so 22% is the best available target, not a measured one.
- An owner paid for part of a car keeps the wreck, and another insurer's demand is taken as net of the wreck it sold.
- No injury claim is ever reopened, though a few are in practice.
- The shares and delays marked ASSUMED above have no published source.

[ccc]: https://www.cccis.com/reports/crash-course-2026
[il_tax]: https://ilga.gov/legislation/ilcs/documents/021500050K154.9.htm
