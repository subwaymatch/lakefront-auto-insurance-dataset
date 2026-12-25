#!/usr/bin/env python3
"""Build the calendar reference files from City of Chicago crash records and vehicle-theft counts.

    python scripts/fetch_public_data.py --only calendar
    python scripts/fetch_public_data.py --only drivers
    python scripts/build_calendar_reference.py

Writes four small files the generator reads, so the simulated calendar has real days and hours in it:

  reference/daily_index.csv   one row per day: that day's count of crashes, and of vehicle thefts, relative to
                              the average day of its month. Weekends, holidays, snow days and quiet days are
                              all in it. Monthly seasonality and the year-to-year trend stay where they were
                              (reference/month_seasonality.csv, reference/year_indices.csv): dividing by the
                              month's average takes them out of this file.
  reference/hour_of_day.csv   share by hour, for each day of the week (0 = Monday), of vehicle thefts and of five
                              kinds of crash, used for the time of day of a loss: `crash`, between moving cars;
                              `crash_at_fault`, those from the side of the driver who caused one, which adds the
                              parked cars drivers hit; `crash_single`, one car into a fixed object or overturned;
                              `crash_parked`, from the side of the parked car's owner; and `crash_pedestrian`, a
                              person on foot or on a bicycle struck (2021-2025).
  reference/crash_hour_by_driver.csv
                              for the first three kinds, how much more or less often a driver of each sex and age
                              band crashes in each hour than all drivers do: the young crash late at night, above
                              all on their own, and the old in the middle of the day.

  reference/offense_by_driver.csv
                              how much more or less often than all drivers each sex and age band does what a ticket is
                              written for: each offense's share of the driving errors the police named in 2021-2025, and
                              `dui`, the share of drivers in crashes found impaired by alcohol or drugs.

The hours of a driver's crash are those of drivers whose sex and age the police recorded, who stayed or were found.

The last days of each download are dropped: reports for them are still arriving.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from build_driver_vehicle_reference import AGE_FROM, AGE_TO, YEARS, cells

INCOMPLETE_DAYS = 21          # police reports are filed for some weeks after the event
SINGLE = ["FIXED OBJECT", "OVERTURNED", "OTHER NONCOLLISION", "OTHER OBJECT"]
MULTI = ["REAR END", "SIDESWIPE SAME DIRECTION", "SIDESWIPE OPPOSITE DIRECTION", "TURNING", "ANGLE", "HEAD ON", "REAR TO FRONT",
         "REAR TO SIDE", "REAR TO REAR"]
PARKED = "PARKED MOTOR VEHICLE"
SHRINK = 25                   # drivers' worth of all drivers' pattern each driver group's hour starts with
# the police's word for what the driver did -> the offense a ticket would name
OFFENSE = {"TOO FAST FOR CONDITIONS": "speeding", "DISREGARDED CONTROL DEVICES": "signal", "IMPROPER TURN": "lane",
           "IMPROPER LANE CHANGE": "lane", "IMPROPER PASSING": "lane", "WRONG WAY/SIDE": "lane", "FOLLOWED TOO CLOSELY": "following",
           "TEXTING": "phone", "CELL PHONE USE OTHER THAN TEXTING": "phone", "FAILED TO YIELD": "yield"}
IMPAIRED = ["IMPAIRED - ALCOHOL", "IMPAIRED - DRUGS", "IMPAIRED - ALCOHOL AND DRUGS", "HAD BEEN DRINKING"]


def daily(path: Path) -> pd.Series:
    d = pd.read_csv(path)
    s = pd.Series(d["n"].to_numpy(), index=pd.to_datetime(d["day"]).dt.normalize())
    s = s.reindex(pd.date_range(s.index.min(), s.index.max()), fill_value=0)
    s = s.iloc[:-INCOMPLETE_DAYS]
    whole = s.groupby(s.index.to_period("M")).transform("size") == s.index.days_in_month     # whole months only
    s = s[whole]
    return (s / s.groupby(s.index.to_period("M")).transform("mean")).round(4)


def hourly(d: pd.DataFrame) -> pd.DataFrame:
    """Share by hour within each weekday, from counts `n` by weekday and hour."""
    d = d.assign(share=(d["n"] / d.groupby("weekday")["n"].transform("sum")).round(5))
    return d[["weekday", "hour", "share"]].sort_values(["weekday", "hour"])


def theft_hours(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path)
    return hourly(d.assign(weekday=(d["dow"] + 6) % 7))      # the source's 0 is Sunday


def pedestrian_hours(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path)
    return hourly(d.assign(weekday=(d["dow"] + 5) % 7))      # the source's 1 is Sunday


def crash_drivers(cache: Path) -> pd.DataFrame:
    """Drivers in crashes of each kind (a crash can be of two), with the crash's weekday and hour, the driver's group
    (their column in the driver files) and a weight: a crash between moving cars has one driver at fault, so each of
    its drivers counts for their share of one among the at-fault. `crash_parked` has one row for each parked car hit,
    whether or not the driver was found."""
    out, parked = [], []
    for y in YEARS:
        c = pd.read_csv(cache / f"chi_crashes_{y}.csv", parse_dates=["crash_date"])
        v = pd.read_csv(cache / f"chi_crash_cars_{y}.csv", usecols=["crash_record_id"])
        p = pd.read_csv(cache / f"chi_crash_drivers_{y}.csv", usecols=["crash_record_id", "sex", "age"], dtype={"sex": str})
        cars = v.groupby("crash_record_id").size().reindex(c.crash_record_id).fillna(0).to_numpy()
        c["kind"] = np.select([c.first_crash_type.isin(SINGLE) & (cars <= 1), c.first_crash_type.isin(MULTI), c.first_crash_type == PARKED],
                              ["crash_single", "crash", "crash_parked"], "")
        p = p[p.sex.isin(["M", "F"]) & p.age.between(AGE_FROM[0], AGE_TO)]
        out.append(p.merge(c[c.kind != ""], on="crash_record_id"))
        parked.append(c[c.kind == "crash_parked"])
    d, parked = pd.concat(out, ignore_index=True), pd.concat(parked, ignore_index=True)
    for x in (d, parked):
        x["weekday"], x["hour"] = x.crash_date.dt.dayofweek, x.crash_date.dt.hour
    d["cell"] = np.where(d.sex == "M", 0, len(AGE_FROM)) + np.searchsorted(AGE_FROM, d.age.to_numpy(), side="right") - 1
    d["n"] = 1.0
    fault = d[d.kind.isin(["crash", "crash_parked"])].copy()
    fault["n"] = 1 / fault.groupby("crash_record_id").n.transform("sum")
    return pd.concat([d[d.kind != "crash_parked"], fault.assign(kind="crash_at_fault"), parked.assign(cell=-1, n=1.0)],
                     ignore_index=True)[["kind", "weekday", "hour", "cell", "n"]]


def hour_by_driver(d: pd.DataFrame) -> pd.DataFrame:
    """For each kind of crash, driver group and hour: the group's share of its crashes in that hour over all drivers'."""
    rows = []
    for kind, g in d[d.kind != "crash_parked"].groupby("kind"):
        t = g.pivot_table(index="cell", columns="hour", values="n", aggfunc="sum", fill_value=0).reindex(index=range(len(cells())), columns=range(24), fill_value=0)
        share = t.sum(axis=0) / t.to_numpy().sum()
        expected = np.outer(t.sum(axis=1), share)
        lift = (t + SHRINK * share) / (expected + SHRINK * share.to_numpy()[None, :])
        rows += [dict(group=kind, sex=cells()[i][0], age_band=cells()[i][2:], hour=h, lift=round(lift.at[i, h], 3)) for i in t.index for h in range(24)]
    return pd.DataFrame(rows)


def offense_by_driver(cache: Path) -> pd.DataFrame:
    """For each offense and driver group: the offense's share of the group's named driving errors over its share of all
    drivers'; for `dui`, the group's share of drivers impaired over all drivers'. Each starts with SHRINK expected cases'
    worth of all drivers' pattern."""
    def counts(name: str) -> pd.DataFrame:
        d = pd.read_csv(cache / f"chi_{name}_by_driver.csv", dtype={"sex": str})
        d = d[d.sex.isin(["M", "F"]) & d.age.between(AGE_FROM[0], AGE_TO)]
        return d.assign(cell=np.where(d.sex == "M", 0, len(AGE_FROM)) + np.searchsorted(AGE_FROM, d.age.to_numpy(), side="right") - 1)
    act, state = counts("driver_action"), counts("physical_condition")
    act = act.assign(offense=act.driver_action.map(OFFENSE)).dropna(subset=["offense"])
    state = state.assign(offense=np.where(state.physical_condition.isin(IMPAIRED), "dui", "sober"))
    rows = []
    for d, names in ((act, list(dict.fromkeys(OFFENSE.values()))), (state, ["dui"])):
        t = d.pivot_table(index="cell", columns="offense", values="n", aggfunc="sum", fill_value=0).reindex(range(len(cells())), fill_value=0)
        share = t.sum(axis=0) / t.to_numpy().sum()
        for o in names:
            expected = t.sum(axis=1) * share[o]
            rows += [dict(offense=o, sex=cells()[i][0], age_band=cells()[i][2:], lift=round((t.at[i, o] + SHRINK) / (expected[i] + SHRINK), 3))
                     for i in t.index]
    return pd.DataFrame(rows)


def impaired_by_weekday(cache: Path) -> pd.Series:
    """Share of crash drivers found impaired by weekday (0 = Monday) over all days' (config.DUI_WEEKDAY)."""
    d = pd.read_csv(cache / "chi_physical_condition_by_weekday.csv")
    d = d.assign(weekday=(d.dow + 6) % 7, bad=d.physical_condition.isin(IMPAIRED))          # the source's 0 is Sunday
    n = d[d.bad].groupby("weekday").n.sum()
    return (n / n.mean()).round(2)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache", type=Path, default=Path("reference/_cache"))
    ap.add_argument("--out", type=Path, default=Path("reference"))
    a = ap.parse_args()
    idx = pd.DataFrame({"crash_index": daily(a.cache / "chi_crashes_by_day.csv"),
                        "theft_index": daily(a.cache / "chi_theft_by_day.csv")}).dropna()
    idx.index.name = "date"
    idx.to_csv(a.out / "daily_index.csv", lineterminator="\n", date_format="%Y-%m-%d")
    drivers = crash_drivers(a.cache)
    kinds = [hourly(g.groupby(["weekday", "hour"]).n.sum().reset_index()).assign(group=k) for k, g in drivers.groupby("kind")]
    hours = pd.concat([*kinds, pedestrian_hours(a.cache / "chi_pedestrian_crashes_by_weekday_hour.csv").assign(group="crash_pedestrian"),
                       theft_hours(a.cache / "chi_theft_by_weekday_hour.csv").assign(group="theft")])
    hours[["group", "weekday", "hour", "share"]].to_csv(a.out / "hour_of_day.csv", index=False, lineterminator="\n")
    hour_by_driver(drivers).to_csv(a.out / "crash_hour_by_driver.csv", index=False, lineterminator="\n")
    offense_by_driver(a.cache).to_csv(a.out / "offense_by_driver.csv", index=False, lineterminator="\n")
    print("impaired drivers by weekday, against the average day: " + ", ".join(map(str, impaired_by_weekday(a.cache))))
    night = drivers.assign(night=(drivers.hour >= 21) | (drivers.hour < 5))
    print("crashes from 9 PM to 5 AM, by kind: " + ", ".join(
        f"{k} {np.average(g.night, weights=g.n):.1%} of {g.n.sum():,.0f}" for k, g in night.groupby("kind")))
    wd = idx.groupby(idx.index.dayofweek).mean().round(3)
    print(f"daily_index.csv: {len(idx):,} days, {idx.index.min().date()} to {idx.index.max().date()}")
    print("average index by weekday (0 = Monday):\n" + wd.to_string())
    print(f"crash index: 1st percentile {idx.crash_index.quantile(.01):.2f}, 99th {idx.crash_index.quantile(.99):.2f}, "
          f"highest {idx.crash_index.max():.2f} on {idx.crash_index.idxmax().date()}")


if __name__ == "__main__":
    main()
