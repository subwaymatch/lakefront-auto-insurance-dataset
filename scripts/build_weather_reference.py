#!/usr/bin/env python3
"""Build reference/weather_daily.csv: Chicago's daily weather, observed at O'Hare, for the simulated years.

    python scripts/build_weather_reference.py              # download (or reuse the cache), then write the file
    python scripts/build_weather_reference.py --refresh    # download again: replaces forecast days with observations

Sources (public, no key needed):

* Observed: NOAA National Centers for Environmental Information, Global Historical Climatology Network - Daily
  (GHCN-Daily), station USW00094846, Chicago O'Hare International Airport, through the Access Data Service
  (https://www.ncei.noaa.gov/access/services/data/v1, dataset daily-summaries), public domain. Daily maximum and
  minimum temperature (TMAX, TMIN, degrees F), precipitation (PRCP, inches), snowfall (SNOW, inches), the fastest
  5-second wind gust (WSF5, mph) and the weather-type flags for thunder (WT03) and hail (WT05).
* After NOAA's last observation: Open-Meteo's forecast API (https://open-meteo.com, CC BY 4.0) at O'Hare's
  coordinates, which returns its model's estimate for recent days (`past_days`) and its forecast for the days ahead.
  These days are marked `model` (already past on the day the file was built, not yet in NOAA's archive) or
  `forecast` (after the day the file was built). Open-Meteo has no thunder or hail flags: a day with a wind gust of
  THUNDER_GUST_MPH or more is flagged as thundery there.

The file runs from FIRST_DAY to LAST_DAY (the warm-up year to the default valuation date). Rebuild it with
--refresh once NOAA has published the remaining days, and the forecast rows become observed ones; the generator
reads only this file, so generating data never needs the network.

Columns: date, tmax_f, tmin_f, prcp_in, snow_in, gust_mph, thunder (Y/N), hail (Y/N), source.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

STATION = "USW00094846"                         # Chicago O'Hare International Airport
LAT, LON = 41.9786, -87.9048
FIRST_DAY, LAST_DAY = "2020-12-01", "2026-12-31"
NOAA_URL = "https://www.ncei.noaa.gov/access/services/data/v1"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
THUNDER_GUST_MPH = 45.0                         # a model day this gusty is counted as a thunderstorm day
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CACHE = ROOT / "reference" / "_cache" / "weather"


def fetch(url: str, dest: Path, tries: int = 4) -> None:
    last = None
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "lakefront-dataset-build"})
            dest.write_bytes(urllib.request.urlopen(req, timeout=120).read())
            return
        except OSError as e:          # network hiccup: try again
            last = e
    raise RuntimeError(f"could not download {url}: {last}")


def download(cache: Path, refresh: bool) -> None:
    cache.mkdir(parents=True, exist_ok=True)
    noaa = cache / f"noaa_{STATION}.csv"
    if refresh or not noaa.exists():
        q = dict(dataset="daily-summaries", stations=STATION, startDate=FIRST_DAY, endDate=LAST_DAY,
                 dataTypes="TMAX,TMIN,PRCP,SNOW,WSF5,WT03,WT05", units="standard", format="csv")
        fetch(f"{NOAA_URL}?{urllib.parse.urlencode(q)}", noaa)
    om = cache / "open_meteo.json"
    if refresh or not om.exists():
        q = dict(latitude=LAT, longitude=LON, timezone="America/Chicago", temperature_unit="fahrenheit",
                 precipitation_unit="inch", wind_speed_unit="mph", past_days=60, forecast_days=16,
                 daily="temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum,wind_gusts_10m_max")
        fetch(f"{OPEN_METEO_URL}?{urllib.parse.urlencode(q)}", om)
        meta = {"fetched_on": dt.date.today().isoformat()}
        (cache / "open_meteo_fetched.json").write_text(json.dumps(meta))


def observed(cache: Path) -> pd.DataFrame:
    d = pd.read_csv(cache / f"noaa_{STATION}.csv", parse_dates=["DATE"])
    flag = lambda col: np.where(d[col].notna(), "Y", "N") if col in d else "N"     # a weather type is listed or not
    out = pd.DataFrame({"date": d.DATE, "tmax_f": d.TMAX, "tmin_f": d.TMIN, "prcp_in": d.PRCP, "snow_in": d.SNOW,
                        "gust_mph": d.WSF5, "thunder": flag("WT03"), "hail": flag("WT05"), "source": "observed"})
    # a missing gust (a sensor outage, two days in five years) takes the median gust of its calendar month
    med = out.groupby(out.date.dt.month).gust_mph.transform("median")
    out["gust_mph"] = out.gust_mph.fillna(med)
    return out.dropna(subset=["tmax_f", "tmin_f", "prcp_in"])


def modelled(cache: Path, after: pd.Timestamp) -> pd.DataFrame:
    j = json.loads((cache / "open_meteo.json").read_text())["daily"]
    fetched = pd.Timestamp(json.loads((cache / "open_meteo_fetched.json").read_text())["fetched_on"])
    d = pd.DataFrame({"date": pd.to_datetime(j["time"]), "tmax_f": j["temperature_2m_max"], "tmin_f": j["temperature_2m_min"],
                      "prcp_in": j["precipitation_sum"], "snow_in": j["snowfall_sum"], "gust_mph": j["wind_gusts_10m_max"]})
    d = d[(d.date > after) & (d.date <= pd.Timestamp(LAST_DAY))].copy()
    d["thunder"] = np.where(d.gust_mph >= THUNDER_GUST_MPH, "Y", "N")
    d["hail"] = "N"
    d["source"] = np.where(d.date <= fetched, "model", "forecast")
    return d


def weather_terms(w: pd.DataFrame, caps: dict) -> pd.DataFrame:
    """The weather terms of the daily crash and theft model (config.DAILY_WEATHER_EFFECT): snowfall in inches up
    to a cap, whether any snow fell, rain (precipitation on a day without snow) up to a cap, and the cold below
    20F at the day's low, in tens of degrees."""
    snow = w.snow_in.to_numpy()
    return pd.DataFrame({"snow_in": np.minimum(snow, caps["snow_in"]), "snow_day": (snow >= 0.1).astype(float),
                         "rain_in": np.minimum(np.where(snow >= 0.1, 0.0, w.prcp_in.to_numpy()), caps["rain_in"]),
                         "cold_10f": np.maximum(0.0, 20.0 - w.tmin_f.to_numpy()) / 10.0}, index=w.index)


def fit_daily_effects(w: pd.DataFrame) -> None:
    """Fit how Chicago's daily crash and vehicle-theft counts (reference/daily_index.csv) move with the weather on
    the days both files cover: log(index) on weekday, holiday and the weather terms. The generator uses the weather
    terms only where the city's file ends (refdata._daily_index); print them for autoins/config.py."""
    import sys
    sys.path.insert(0, str(ROOT))
    from autoins.config import DAILY_WEATHER_CAPS
    from autoins.refdata import HOLIDAYS
    idx = pd.read_csv(ROOT / "reference" / "daily_index.csv", parse_dates=["date"]).set_index("date")
    d = idx.join(w.set_index("date"), how="inner")
    wd = pd.get_dummies(d.index.dayofweek, prefix="wd").astype(float).set_index(d.index)
    hol = pd.Series(np.isin(d.index.to_numpy().astype("M8[D]"), HOLIDAYS).astype(float), index=d.index, name="holiday")
    terms = weather_terms(d, DAILY_WEATHER_CAPS)
    X = pd.concat([wd, hol, terms], axis=1)
    print(f"daily weather effects, fitted on {len(d):,} days ({d.index.min().date()} to {d.index.max().date()}):")
    for col in ("crash_index", "theft_index"):
        y = np.log(d[col].to_numpy())
        b = np.linalg.lstsq(X.to_numpy(), y, rcond=None)[0]
        base = np.linalg.lstsq(X.iloc[:, :8].to_numpy(), y, rcond=None)[0]
        r2 = lambda pred: 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
        coef = {k: round(float(v), 3) for k, v in zip(terms.columns, b[-len(terms.columns):])}
        print(f"  {col.split('_')[0]}: {coef}  (R^2 {r2(X.iloc[:, :8].to_numpy() @ base):.3f} on weekday and "
              f"holiday, {r2(X.to_numpy() @ b):.3f} with the weather)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    ap.add_argument("--out", type=Path, default=ROOT / "reference" / "weather_daily.csv")
    ap.add_argument("--refresh", action="store_true", help="download again even if the cache has the files")
    a = ap.parse_args()
    download(a.cache, a.refresh)
    obs = observed(a.cache)
    rest = modelled(a.cache, obs.date.max())
    w = pd.concat([obs, rest], ignore_index=True).sort_values("date")
    days = pd.date_range(FIRST_DAY, LAST_DAY)
    missing = days.difference(pd.DatetimeIndex(w.date))
    if len(missing):
        raise SystemExit(f"{len(missing)} days have no weather (first {missing[0].date()}): rebuild later with --refresh")
    w["tmax_f"] = w.tmax_f.round().astype(int)
    w["tmin_f"] = w.tmin_f.round().astype(int)
    w["prcp_in"] = w.prcp_in.round(2)
    w["snow_in"] = w.snow_in.round(1)
    w["gust_mph"] = w.gust_mph.round(1)
    w.to_csv(a.out, index=False, lineterminator="\n", date_format="%Y-%m-%d")
    src = w.source.value_counts().to_dict()
    print(f"{a.out.name}: {len(w):,} days, {w.date.min().date()} to {w.date.max().date()}; {src}")
    if "forecast" in src or "model" in src:
        last_obs = w.loc[w.source == "observed", "date"].max().date()
        print(f"  observed to {last_obs}; rebuild with --refresh once NOAA publishes the rest")
    fit_daily_effects(w[w.source == "observed"].reset_index(drop=True))


if __name__ == "__main__":
    main()
