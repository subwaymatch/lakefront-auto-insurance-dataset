#!/usr/bin/env python3
"""Build reference/driver_vehicle_affinity.csv and reference/driver_car_age.csv: who drives which car.

    python scripts/fetch_public_data.py --only drivers
    python scripts/build_driver_vehicle_reference.py

Source: City of Chicago Data Portal, Traffic Crashes - People joined to Traffic Crashes - Vehicles on the vehicle, 2021
to 2025: the sex and age of the driver of every car in private use (not carrying passengers for hire) in a reported crash, with its make, model and model
year (matched to reference/vehicle_catalogue.csv by build_vehicle_catalogue.CrashMatcher, as the catalogue's own
popularity is). Crash-involved drivers stand in for the drivers of the cars on the road: like the catalogue's
popularity, they over-represent those who crash or drive more, but how the cars of women and men, or of the young and
the old, differ is measured within each group.

driver_vehicle_affinity.csv has one row per catalogue make and model and one column per sex and age band (M_16_20 ...
F_75_plus): how much more (above 1) or less often that group drives the model than all drivers of cars of the same model
years do. A model's own records decide it where there are many; with few, it leans on its make's cars of that body type,
and those on all cars of that body type (K records' worth of each parent), so a model the records never name takes its
make's and body's pattern. `records` is the number of drivers matched to the model.

driver_car_age.csv gives the mean age of the cars each group drives, relative to all drivers' (`relative_age`).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from build_vehicle_catalogue import PERSONAL_USES, CrashMatcher, crash_records

REPO = Path(__file__).resolve().parent.parent
YEARS = range(2021, 2026)
AGE_FROM = [16, 21, 25, 35, 45, 55, 65, 75]          # the first age of each band; the last is open
AGE_TO = 95                                          # older ages in the records are mostly typing errors
PRIVATE_USES = PERSONAL_USES - {"RIDESHARE SERVICE"}   # (rideshare drivers are mostly men, in the cars that work suits)
K = {"model": 150, "make_body": 150, "body": 500}    # records' worth of the parent's pattern each level starts with


def band_labels() -> list[str]:
    return [f"{a}_{b - 1}" for a, b in zip(AGE_FROM, AGE_FROM[1:])] + [f"{AGE_FROM[-1]}_plus"]


def cells() -> list[str]:
    return [f"{s}_{b}" for s in "MF" for b in band_labels()]


def driver_vehicles(cache: Path) -> pd.DataFrame:
    """One row per driver of a personal car in a crash, with the driver's sex and age and the car as recorded."""
    out = []
    for y in YEARS:
        p = pd.read_csv(cache / f"chi_crash_drivers_{y}.csv", usecols=["vehicle_id", "sex", "age"], dtype={"sex": str})
        v = pd.read_csv(cache / f"chi_crash_cars_{y}.csv",
                        usecols=["vehicle_id", "make", "model", "vehicle_year", "vehicle_use"], dtype={"make": str, "model": str, "vehicle_use": str})
        p = p[p.sex.isin(["M", "F"]) & p.age.between(AGE_FROM[0], AGE_TO)].drop_duplicates("vehicle_id")
        out.append(p.merge(v[v.vehicle_use.isin(PRIVATE_USES)].drop_duplicates("vehicle_id"), on="vehicle_id").assign(crash_year=y))
    d = pd.concat(out, ignore_index=True)
    band = np.searchsorted(AGE_FROM, d.age.to_numpy(), side="right") - 1
    d["cell"] = np.where(d.sex == "M", 0, len(AGE_FROM)) + band
    return d


def lifts(d: pd.DataFrame, cat: pd.DataFrame) -> pd.DataFrame:
    """Each model's drivers by group over what the group's cars of the same model years would give it if everyone chose
    alike, shrunk towards its make and body type (see the module's docstring)."""
    n_cells = len(cells())
    recs = crash_records(d, cat)
    g = recs.groupby(["make", "model", "vehicle_year", "cell"], dropna=False).agg(n=("cell", "size"), makes=("makes", "first")).reset_index()
    matcher = CrashMatcher(cat)
    key, body = cat.model_key.to_numpy(), cat.body_type.to_numpy()
    year_of = cat.model_year.to_numpy()
    y0 = year_of.min()
    model_n = np.zeros((key.max() + 1, year_of.max() - y0 + 1, n_cells))         # model, model year, driver group
    for r in g.itertuples(index=False):
        found = matcher.find(r.make, r.model, r.vehicle_year, r.makes)
        for i in found or []:
            model_n[key[i], year_of[i] - y0, r.cell] += r.n / len(found)
    by_year = model_n.sum(axis=0)                                                  # model year, driver group
    observed = model_n.sum(axis=1)
    p_model = model_n.sum(axis=2) / np.maximum(by_year.sum(axis=1), 1)[None, :]     # the model's share of its model years
    expected = p_model @ by_year

    models = cat.groupby("model_key").agg(make=("make", "first"), model=("model", "first"), body_type=("body_type", "first")).reset_index()
    k = models.model_key.to_numpy()
    O, E = observed[k], expected[k]

    def pooled(group: pd.Series, parent: np.ndarray, weight: float) -> np.ndarray:
        code, _ = pd.factorize(group)
        o, e = (np.stack([np.bincount(code, x[:, c]) for c in range(n_cells)], axis=1) for x in (O, E))
        # K records' worth of the parent's pattern, spread over the driver groups as this group's own records are
        # expected (and one record's worth as all records are, so no group is empty)
        first = np.array([np.flatnonzero(code == i)[0] for i in range(code.max() + 1)])
        base = (e + E.sum(axis=0) / E.sum()) / (e.sum(axis=1, keepdims=True) + 1)
        return ((o + weight * base * parent[first]) / (e + weight * base))[code]

    b = pooled(models.body_type, np.ones((len(models), n_cells)), K["body"])
    mb = pooled(models.make + "|" + models.body_type, b, K["make_body"])
    m = pooled(models.model_key.astype(str), mb, K["model"])
    out = models[["make", "model", "body_type"]].copy()
    out["records"] = np.round(O.sum(axis=1)).astype(int)
    out[cells()] = np.round(m, 3)
    return out


def car_age(d: pd.DataFrame) -> pd.DataFrame:
    a = (d.crash_year + 0.5 - d.vehicle_year).clip(lower=0)
    ok = a.between(0, 40)
    g = a[ok].groupby(d.cell[ok]).agg(["size", "mean"])
    out = pd.DataFrame(dict(sex=[c[0] for c in cells()], age_band=[c[2:] for c in cells()], records=g["size"].to_numpy(),
                            mean_car_age=g["mean"].round(2).to_numpy(), relative_age=(g["mean"] / a[ok].mean()).round(3).to_numpy()))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache", type=Path, default=REPO / "reference/_cache")
    ap.add_argument("--out", type=Path, default=REPO / "reference")
    a = ap.parse_args()
    cat = pd.read_csv(REPO / "reference/vehicle_catalogue.csv")
    d = driver_vehicles(a.cache)
    aff = lifts(d, cat)
    aff.to_csv(a.out / "driver_vehicle_affinity.csv", index=False)
    age = car_age(d)
    age.to_csv(a.out / "driver_car_age.csv", index=False)
    print(f"{len(d):,} drivers of personal cars; {aff.records.sum():,} matched to {(aff.records > 0).sum():,} of {len(aff):,} models")
    print(age.to_string(index=False))


if __name__ == "__main__":
    main()
