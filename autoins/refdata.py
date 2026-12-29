"""Reference data and the simulation calendar."""
from __future__ import annotations

import zlib
from dataclasses import dataclass, field
from functools import lru_cache
from statistics import NormalDist

import numpy as np
import pandas as pd

from . import config as C


# Driver groups by sex and age band, the columns of the reference files on who drives what and when they crash
DRIVER_SEXES, DRIVER_BANDS = "MF", ("16_20", "21_24", "25_34", "35_44", "45_54", "55_64", "65_74", "75_plus")
ANY_DRIVER = -1                                      # all drivers together


def stream(seed: int, name: str) -> np.random.Generator:
    """An independent, named random stream. The same (seed, name) always gives the same numbers,
    so changing one part of the generator does not reshuffle the others."""
    return np.random.default_rng([seed, zlib.crc32(name.encode())])


_M64 = (1 << 64) - 1


def _mix64(z: np.ndarray) -> np.ndarray:
    """SplitMix64's finaliser on uint64 arrays (they wrap on overflow, as the hash needs)."""
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


def keyed(seed: int, name: str, *keys) -> np.ndarray:
    """Uniform numbers in [0, 1), one for each row of `keys` (integer arrays of one length, or scalars): a hash of
    (seed, name, the row's keys). Unlike a stream, where each draw depends on how many were taken before it, a
    keyed draw belongs to the thing it is drawn for: the same event gets the same number however many other events
    there are, so adding a later event leaves the earlier ones as they were."""
    rows = np.broadcast_arrays(*[np.asarray(k, dtype=np.int64) for k in keys])
    h0 = (seed * 0x9E3779B97F4A7C15 + (zlib.crc32(name.encode()) << 17)) & _M64
    with np.errstate(over="ignore"):            # (scalar keys warn on the wrap-around arrays make silently)
        h = _mix64(np.full(rows[0].shape, h0, dtype=np.uint64))
        for k in rows:
            h = _mix64(h + np.uint64(0x9E3779B97F4A7C15) + np.ascontiguousarray(k).view(np.uint64))
    return (h >> np.uint64(11)).astype(np.float64) * 2.0 ** -53


def normal_grid(k: int) -> np.ndarray:
    """k standard-normal quantile midpoints, used for deterministic expected-value integration."""
    nd = NormalDist()
    return np.array([nd.inv_cdf((i + 0.5) / k) for i in range(k)])


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> np.datetime64:
    """The n-th (or, for n = -1, the last) given weekday (0 = Monday) of a month."""
    first = np.datetime64(f"{year}-{month:02d}-01")
    if n > 0:
        return first + ((weekday - (first.astype(int) + 3) % 7) % 7 + 7 * (n - 1)).astype("timedelta64[D]")
    last = (np.datetime64(f"{year + (month == 12)}-{month % 12 + 1:02d}-01") - np.timedelta64(1, "D"))
    return last - (((last.astype(int) + 3) % 7 - weekday) % 7).astype("timedelta64[D]")


def holidays(first_year: int = 1980, last_year: int = 2040) -> np.ndarray:
    """US federal holidays as observed (a Saturday holiday on the Friday, a Sunday one on the Monday), plus the
    day after Thanksgiving. Banks and courts are closed on them, and so, in this dataset, are the company's
    offices: a business day is a weekday that is not one of these."""
    out = []
    for y in range(first_year, last_year + 1):
        fixed = [f"{y}-01-01", f"{y}-07-04", f"{y}-11-11", f"{y}-12-25"] + ([f"{y}-06-19"] if y >= 2021 else [])
        for d in map(np.datetime64, fixed):
            wd = (d.astype(int) + 3) % 7
            out.append(d - np.timedelta64(1, "D") if wd == 5 else d + np.timedelta64(1, "D") if wd == 6 else d)
        thanksgiving = _nth_weekday(y, 11, 3, 4)
        out += [_nth_weekday(y, 1, 0, 3), _nth_weekday(y, 2, 0, 3), _nth_weekday(y, 5, 0, -1), _nth_weekday(y, 9, 0, 1),
                _nth_weekday(y, 10, 0, 2), thanksgiving, thanksgiving + np.timedelta64(1, "D")]
    return np.unique(np.array(out, dtype="M8[D]"))


HOLIDAYS = holidays()


def closed_days(first_year: int = 1980, last_year: int = 2040) -> tuple[np.ndarray, np.ndarray]:
    """(holidays on their own dates when they fall at a weekend, the four days offices are closed and agents do
    not quote: New Year's Day, Independence Day, Thanksgiving and Christmas)."""
    actual, major = [], []
    for y in range(first_year, last_year + 1):
        fixed = [f"{y}-01-01", f"{y}-07-04", f"{y}-11-11", f"{y}-12-25"] + ([f"{y}-06-19"] if y >= 2021 else [])
        actual += list(map(np.datetime64, fixed))
        major += [np.datetime64(f"{y}-01-01"), np.datetime64(f"{y}-07-04"), _nth_weekday(y, 11, 3, 4), np.datetime64(f"{y}-12-25")]
    return np.array(actual, dtype="M8[D]"), np.array(major, dtype="M8[D]")


ACTUAL_HOLIDAYS, MAJOR_HOLIDAYS = closed_days()


def day_weight(cal: "Calendar", day, w) -> np.ndarray:
    """Weight of each day given w = (..., 3) weights for a weekday, a Saturday, and a Sunday or holiday, or
    (..., 4) with a fourth for the four major holidays (closed_days)."""
    wd, hol = cal.weekday(day), cal.is_holiday(day)
    w = np.asarray(w, dtype=float)
    out = np.where(hol | (wd == 6), w[..., 2], np.where(wd == 5, w[..., 1], w[..., 0]))
    if w.shape[-1] > 3:
        out = np.where(np.isin(cal.date(day).astype("M8[D]"), MAJOR_HOLIDAYS), w[..., 3], out)
    return out


def completed_years(start, day, birth_day) -> np.ndarray:
    """Whole years completed between `birth_day` and `day` (day numbers from `start`), as an age is counted: it goes
    up on the birthday's calendar date, and a 29 February birthday is reached on 1 March in a common year. Also
    years licensed, from the license date."""
    d = start + np.asarray(day).astype("timedelta64[D]")
    b = start + np.asarray(birth_day).astype("timedelta64[D]")
    year = lambda x: x.astype("M8[Y]").astype(np.int64)
    # (month, day of month) as one number, to tell whether the anniversary has come this year
    md = lambda x: (x.astype("M8[M]").astype(np.int64) % 12) * 32 + (x.astype("M8[D]") - x.astype("M8[M]")).astype(np.int64)
    return (year(d) - year(b) - (md(d) < md(b))).astype(np.int64)


def completed_months(start, day, since) -> np.ndarray:
    """Whole calendar months completed between `since` and `day` (day numbers from `start`), counted as completed_years
    counts years: a month is completed on the same day of the month, or, when that month is shorter, on the 1st of the
    month after (31 January is a month old on 1 March; 29 February 2024 twelve months old on 1 March 2025). An event
    falls in "the n months preceding" a day when fewer than n months are completed from it to that day."""
    d = start + np.asarray(day).astype("timedelta64[D]")
    b = start + np.asarray(since).astype("timedelta64[D]")
    month = lambda x: x.astype("M8[M]").astype(np.int64)
    dom = lambda x: (x.astype("M8[D]") - x.astype("M8[M]")).astype(np.int64)
    return (month(d) - month(b) - (dom(d) < dom(b))).astype(np.int64)


@dataclass
class Calendar:
    """Day 0 is the start date. Arrays are indexed by day number."""
    start: np.datetime64
    valuation_day: int                 # last day known to the extract
    horizon: int                       # valuation_day + 1
    year: np.ndarray = field(repr=False, default=None)
    month: np.ndarray = field(repr=False, default=None)
    cum: dict = field(repr=False, default_factory=dict)        # cumulative frequency intensity by group
    sev_trend: dict = field(repr=False, default_factory=dict)  # daily severity index by coverage group
    used_car: np.ndarray = field(repr=False, default=None)
    rental_days: dict = field(repr=False, default_factory=dict)  # how long repairs and rentals take, 2024 = 1, by kind
    rate_level: np.ndarray = field(repr=False, default=None)
    market_level: np.ndarray = field(repr=False, default=None)   # the market's rate level, same indexing
    hours: dict = field(repr=False, default_factory=dict)      # group -> [weekday, hour] share of losses
    driver_hours: dict = field(repr=False, default_factory=dict)   # kind of crash -> [driver group, hour] tilt

    def date(self, day) -> np.ndarray:
        return self.start + np.asarray(day).astype("timedelta64[D]")

    def age(self, day, birth_day) -> np.ndarray:
        """Whole years completed on `day` since `birth_day` (completed_years)."""
        return completed_years(self.start, day, birth_day)

    def months_since(self, day, since) -> np.ndarray:
        """Whole calendar months completed on `day` since `since` (completed_months)."""
        return completed_months(self.start, day, since)

    # ---- the working calendar. Day numbers may be negative (before the start) or beyond the horizon.
    def weekday(self, day) -> np.ndarray:
        """0 = Monday ... 6 = Sunday."""
        return (self.date(day).astype("M8[D]").astype(np.int64) + 3) % 7

    def is_business(self, day) -> np.ndarray:
        """A weekday that is not a holiday: the days offices, banks and courts work."""
        return np.is_busday(self.date(day).astype("M8[D]"), holidays=HOLIDAYS)

    def is_holiday(self, day) -> np.ndarray:
        """A holiday as observed, or on its own date when that falls at a weekend (a Saturday New Year's Day is
        no ordinary Saturday). Business days count only the observed one (the weekend is closed anyway)."""
        d = self.date(day).astype("M8[D]")
        return np.isin(d, HOLIDAYS) | np.isin(d, ACTUAL_HOLIDAYS)

    def _roll(self, day, how: str) -> np.ndarray:
        d = np.busday_offset(self.date(day).astype("M8[D]"), 0, roll=how, holidays=HOLIDAYS)
        return (d - self.start.astype("M8[D]")).astype(np.int64)

    def next_business(self, day) -> np.ndarray:
        """The day itself if it is a business day, else the next one."""
        return self._roll(day, "forward")

    def prev_business(self, day) -> np.ndarray:
        return self._roll(day, "backward")

    def _offset(self, day, k) -> np.ndarray:
        """The k-th business day after `day` (before it, for negative k); k = 0 on a business day is the day."""
        d = self.date(day).astype("M8[D]")
        k = np.broadcast_to(np.asarray(k), d.shape)
        out = np.where(k >= 0, np.busday_offset(d, np.maximum(k, 0), roll="forward", holidays=HOLIDAYS),
                       np.busday_offset(d, np.minimum(k + 1, 0), roll="backward", holidays=HOLIDAYS))
        return (out - self.start.astype("M8[D]")).astype(np.int64)

    def dealers_open(self, day) -> np.ndarray:
        """Whether car dealers are open: not on a Sunday (625 ILCS 5/5-106) nor on the four major holidays."""
        return (self.weekday(day) != 6) & ~np.isin(self.date(day).astype("M8[D]"), MAJOR_HOLIDAYS)

    def next_dealer_day(self, day) -> np.ndarray:
        """The day itself if dealers are open, else the next one they are."""
        return self._dealer_day(day, 1)

    def last_dealer_day(self, day) -> np.ndarray:
        """The day itself if dealers are open, else the last one before it that they were."""
        return self._dealer_day(day, -1)

    def shopping_day(self, day, earliest, u) -> np.ndarray:
        """The day a car needed by about `day` is bought: one of the seven days around it, not before `earliest`, as
        likely as cars are bought on such a day (config.HOUSEHOLD_CALENDAR's `buy`: Saturdays most, days dealers are shut
        hardly ever). u is uniform."""
        spec = C.HOUSEHOLD_CALENDAR["buy"]
        cand = np.asarray(day, dtype=np.int64)[:, None] + np.arange(-3, 4)
        w = np.where(self.dealers_open(cand), np.asarray(spec["week"])[self.weekday(cand)], spec["closed"])
        cum = np.cumsum(np.where(cand >= np.asarray(earliest)[:, None], w, 0.0), axis=1)
        return cand[np.arange(len(cand)), (np.asarray(u)[:, None] * cum[:, -1:] >= cum).sum(axis=1).clip(0, 6)]

    def _dealer_day(self, day, step: int) -> np.ndarray:
        day = np.asarray(day, dtype=np.int64)
        for _ in range(3):                  # (a Sunday and a holiday beside it at the most)
            day = np.where(self.dealers_open(day), day, day + step)
        return day

    def spread_business(self, day, u) -> np.ndarray:
        """Work that falls due on a weekend or a holiday is done over the following business days, not all on
        the first: a business day stays; any other day moves to one of the next five (u is uniform)."""
        day = np.asarray(day)
        return np.where(self.is_business(day), day, self._offset(day, np.floor(np.asarray(u) * 5).astype(int)))

    def business_between(self, day, lo, hi, u=None) -> np.ndarray:
        """A business day for something due on `day` that must fall in [lo, hi]. A business day stays. Otherwise,
        with u (uniform), one of the two business days before it or the three after it that lie in [lo, hi],
        each as likely; without u, the last business day before it, else the next one. If [lo, hi] holds none
        of them the day stays as it is."""
        day, lo, hi = np.asarray(day), np.asarray(lo), np.asarray(hi)
        if u is None:
            back, fwd = self.prev_business(day), self.next_business(day)
            return np.where(back >= lo, back, np.where(fwd <= hi, fwd, day))
        cand = np.stack([self._offset(day, k) for k in (-2, -1, 0, 1, 2)], axis=1)      # -1 is the last one before
        ok = (cand >= lo[..., None]) & (cand <= hi[..., None])
        n_ok = ok.sum(axis=1)
        pick = np.minimum(np.floor(np.asarray(u) * n_ok).astype(int), np.maximum(n_ok - 1, 0))
        rank = np.cumsum(ok, axis=1) - 1
        col = np.argmax(ok & (rank == pick[:, None]), axis=1)
        chosen = cand[np.arange(len(day)), col]
        return np.where(self.is_business(day) | (n_ok == 0), day, chosen)

    def intake_day(self, day, u, p_weekend=(0.40, 0.50), p_second=0.35) -> np.ndarray:
        """When something that happened on `day` reaches the company: weekend and holiday notices are partly
        held over (shares for Saturdays, and for Sundays and holidays; u is uniform), most to the next business
        day and the rest to the one after."""
        day, u = np.asarray(day), np.asarray(u)
        wd, hol = self.weekday(day), self.is_holiday(day)
        hold = np.where((wd == 6) | hol, p_weekend[1], np.where(wd == 5, p_weekend[0], 0.0))
        return np.where(u < hold, self._offset(day, (u < hold * p_second).astype(int)), day)

    def weighted_lead(self, day, lo: int, hi: int, weight, u, decay: float = np.inf) -> np.ndarray:
        """A lead time in [lo, hi] days before `day`, drawn with probability proportional to weight(candidate
        day) (a function of day numbers), and falling with the lead as exp(-lead / decay). u is uniform. If every
        candidate has zero weight the lead is lo."""
        day = np.asarray(day)
        leads = np.arange(lo, hi + 1)
        w = weight(day[:, None] - leads[None, :]) * np.exp(-(leads - lo) / decay)
        cum = np.cumsum(w, axis=1)
        pick = (np.asarray(u)[:, None] * cum[:, -1:] > cum).sum(axis=1).clip(0, len(leads) - 1)
        return leads[np.where(cum[:, -1] > 0, pick, 0)]

    def loss_hour(self, group: str, day, u, driver=ANY_DRIVER, drunk=False, hurt=0) -> np.ndarray:
        """Hour of day (0-23) of losses on the given days, from the group's hour profile for that weekday; a crash's
        also goes with who was driving (`driver`: driver_group, or ANY_DRIVER), and with whether they were convicted of
        driving under the influence (`drunk`: likelier at night, config.DUI_NIGHT_FACTOR), and with whether it hurt
        anyone (`hurt`: 0 no one, 1 someone, 2 a fracture or worse; likelier at night too, config.INJURY_NIGHT_FACTOR)."""
        share = self.hours[group][self.weekday(day)]
        if group in self.driver_hours:
            share = share * self.driver_hours[group][np.broadcast_to(driver, len(share))]
        hour = np.arange(24)
        late = np.where((hour >= 21) | (hour < 5), C.DUI_NIGHT_FACTOR, 1.0)
        share = np.where(np.broadcast_to(drunk, len(share))[:, None], share * late, share)
        if group in C.INJURY_NIGHT_FACTOR:
            f = np.array(C.INJURY_NIGHT_FACTOR[group])[np.broadcast_to(hurt, len(share))]
            share = np.where((hour >= 22) | (hour < 5), share * f[:, None], share)
        cum = np.cumsum(share, axis=1)
        return (np.asarray(u)[:, None] * cum[:, -1:] > cum).sum(axis=1).clip(0, 23)

    def day_of(self, months, dom) -> np.ndarray:
        """Day number of (start month + months, day-of-month dom). Day numbers before the start are negative.

        dom is the policy's anniversary day. In a month too short for it the date falls on the month's
        last day, and the next anniversary returns to dom: a policy written on 31 August with six-month
        terms renews on 28 (or 29) February and again on 31 August, so anniversaries never drift."""
        m = self.start.astype("M8[M]") + np.asarray(months).astype("timedelta64[M]")
        first = m.astype("M8[D]")
        d = np.minimum(np.asarray(dom), self.days_in_month(months))
        return ((first + (d - 1).astype("timedelta64[D]")) - self.start).astype(int)

    def days_in_month(self, months) -> np.ndarray:
        """Number of days in the month (start month + months)."""
        m = self.start.astype("M8[M]") + np.asarray(months).astype("timedelta64[M]")
        return ((m + np.timedelta64(1, "M")).astype("M8[D]") - m.astype("M8[D]")).astype(int)

    def rate_level_at(self, day) -> np.ndarray:
        """Filed rate level for policies effective on `day` (days before the start use the opening level)."""
        return self.rate_level[np.clip(np.asarray(day), 0, len(self.rate_level) - 1)]

    def year_frac(self, day) -> np.ndarray:
        return self.start.astype("M8[Y]").astype(int) + 1970 + np.asarray(day) / 365.25

    def exposure(self, group: str, s, x) -> np.ndarray:
        """Intensity-weighted years of exposure between day s (inclusive) and day x (exclusive)."""
        c = self.cum[group]
        return c[np.clip(x, 0, self.horizon)] - c[np.clip(s, 0, self.horizon)]

    def sample_days(self, group: str, s, x, rng) -> np.ndarray:
        c = self.cum[group]
        lo, hi = c[np.clip(s, 0, self.horizon)], c[np.clip(x, 0, self.horizon)]
        u = lo + rng.random(len(lo)) * (hi - lo)
        return np.clip(np.searchsorted(c, u, side="right") - 1, s, np.maximum(x - 1, s))


def _midyear_interp(cal: Calendar, table: dict[int, float], days: np.ndarray) -> np.ndarray:
    yrs = sorted(table)
    anchors = [(np.datetime64(f"{y}-07-01") - cal.start).astype(int) for y in yrs]
    return np.interp(days, anchors, [table[y] for y in yrs])


def dst_change(dates) -> np.ndarray:
    """Chicago's clock changes (US rule since 2007): +1 on the day clocks spring forward (second Sunday of March: at
    2:00 they read 3:00, so no time from 2:00 to 2:59 exists that day), -1 on the day they fall back (first Sunday of
    November: at 2:00 they read 1:00 again), 0 on other days."""
    d = np.asarray(dates).astype("M8[D]")
    month = d.astype("M8[M]").astype(np.int64) % 12 + 1
    dom = (d - d.astype("M8[M]").astype("M8[D]")).astype(np.int64) + 1
    sunday = (d.astype(np.int64) + 3) % 7 == 6
    return np.where(sunday & (month == 3) & (dom >= 8) & (dom <= 14), 1,
                    np.where(sunday & (month == 11) & (dom <= 7), -1, 0))


def local_clock(dates, minutes) -> np.ndarray:
    """What Chicago's clocks read `minutes` of elapsed time after midnight starting each of `dates`' days (minutes
    under a day past one; integer arrays): an hour later from 2:00 on a spring-forward day, an hour earlier from 2:00
    on a fall-back day (an elapsed time past 2:00 CDT reads 1:00 to 1:59 CST again)."""
    m = np.asarray(minutes, dtype=np.int64)
    return m + 60 * dst_change(dates) * (m >= 120)


# ------------------------------------------------------------------------------------------- the weather
_WEATHER: pd.DataFrame | None = None
WEATHER_COLUMNS = ("tmax_f", "tmin_f", "prcp_in", "snow_in", "gust_mph")


def weather() -> pd.DataFrame:
    """Chicago's daily weather at O'Hare (reference/weather_daily.csv, built by scripts/build_weather_reference.py),
    indexed by date: observed by NOAA, or Open-Meteo's estimate and forecast for days NOAA has not yet published
    (column `source`)."""
    global _WEATHER
    if _WEATHER is None:
        _WEATHER = pd.read_csv(C.REFERENCE_DIR / "weather_daily.csv", parse_dates=["date"]).set_index("date")
    return _WEATHER


def _whole_years(w: pd.DataFrame) -> pd.DataFrame:
    """The rows of the file's whole calendar years (the file opens with the December before the warm-up)."""
    n = w.groupby(w.index.year).size()
    full = [y for y, k in n.items() if k == pd.Timestamp(f"{y}-12-31").dayofyear]
    return w[w.index.year.isin(full)]


def weather_on(dates) -> dict[str, np.ndarray]:
    """The weather on each of the given dates (numpy datetime64), as arrays: WEATHER_COLUMNS and the thunder and hail
    flags. A date the file does not cover takes its calendar month's average over the file, with no thunder or hail."""
    w = weather()
    d = np.asarray(dates).astype("M8[D]")
    got = w.reindex(pd.DatetimeIndex(d))
    miss = got.tmax_f.isna().to_numpy()
    month = d.astype("M8[M]").astype(np.int64) % 12 + 1
    clim = w[list(WEATHER_COLUMNS)].groupby(w.index.month).mean()
    out = {}
    for col in WEATHER_COLUMNS:
        v = got[col].to_numpy(dtype=float)
        out[col] = np.where(miss, clim[col].reindex(month).to_numpy(), v)
    for col in ("thunder", "hail"):
        out[col] = (got[col] == "Y").to_numpy()
    return out


def roadside_calls(tmin_f) -> tuple[np.ndarray, np.ndarray]:
    """A day's roadside calls for a battery and for anything else, relative to a mild day's total (config.ROADSIDE_COLD):
    each kind's mild-day share times (1 + its per-degree rise x degrees F of the day's low below freezing)."""
    rc = C.ROADSIDE_COLD
    cold = np.maximum(0.0, rc["freezing_f"] - np.asarray(tmin_f, dtype=float))
    p_battery = C.ROADSIDE_SERVICE_P[C.ROADSIDE_SERVICE_TYPES.index("Jump-Start")]
    return p_battery * (1 + rc["battery_per_degree"] * cold), (1 - p_battery) * (1 + rc["other_per_degree"] * cold)


def _roadside_intensity(dates: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Roadside calls for a battery and for anything else on each day, relative to the average day's calls of the
    weather file's whole years (roadside_calls): their sum is the day's calls."""
    base = _whole_years(weather())
    norm = float(np.add(*roadside_calls(base.tmin_f.to_numpy())).mean())
    battery, other = roadside_calls(weather_on(dates)["tmin_f"])
    return battery / norm, other / norm


def roadside_service(dates, u, electric=None) -> np.ndarray:
    """What each roadside call on the given dates is for (config.ROADSIDE_SERVICE_TYPES), from uniform draws u: a
    battery more often the colder the day at O'Hare (config.ROADSIDE_COLD); the other services keep their mild-day
    proportions among themselves (config.ROADSIDE_SERVICE_P). Battery-electric vehicles (`electric`) never request
    fuel delivery: its share goes to towing (a depleted traction battery needs a flatbed tow)."""
    battery, other = roadside_calls(weather_on(dates)["tmin_f"])
    p_battery = battery / (battery + other)
    types = np.array(C.ROADSIDE_SERVICE_TYPES)
    jump = C.ROADSIDE_SERVICE_TYPES.index("Jump-Start")
    rest = np.delete(np.arange(len(types)), jump)
    weights = np.array(C.ROADSIDE_SERVICE_P, dtype=float)
    cum_rest = np.cumsum(weights[rest])
    u = np.asarray(u, dtype=float)
    u_rest = (u - p_battery) / (1 - p_battery)
    pick = rest[np.minimum(np.searchsorted(cum_rest / cum_rest[-1], u_rest, side="right"), len(rest) - 1)]
    if electric is not None:
        ev = np.asarray(electric, dtype=bool)
        if ev.any():
            ev_w = weights.copy()
            tow, fuel = C.ROADSIDE_SERVICE_TYPES.index("Tow"), C.ROADSIDE_SERVICE_TYPES.index("Fuel Delivery")
            ev_w[tow] += ev_w[fuel]
            ev_w[fuel] = 0.0
            ev_cum = np.cumsum(ev_w[rest])
            ev_pick = rest[np.minimum(np.searchsorted(ev_cum / ev_cum[-1], u_rest, side="right"), len(rest) - 1)]
            pick = np.where(ev, ev_pick, pick)
    return types[np.where(u < p_battery, jump, pick)]


def _storm_weight(wx: dict) -> np.ndarray:
    """How much of its month's hail, wind and falling-object damage a day draws (config.WEATHER_DAY)."""
    p = C.WEATHER_DAY
    return (p["base"] + p["thunder"] * wx["thunder"] + p["hail"] * wx["hail"]
            + p["per_10mph"] * np.maximum(0.0, wx["gust_mph"] - p["gust_from"]) / 10.0)


def _rain_weight(wx: dict) -> np.ndarray:
    """How much of its month's water damage a day draws (config.FLOOD_DAY)."""
    p = C.FLOOD_DAY
    return p["base"] + p["per_inch"] * np.clip(wx["prcp_in"] - p["from_in"], 0.0, p["cap_in"])


def _month_normalized(weight, dates: np.ndarray) -> np.ndarray:
    """A daily weight (a function of weather_on's arrays) on the given dates, divided by its average over the days of
    the same calendar month in the weather file's whole years: each month keeps its long-run level, a stormy one more."""
    base = _whole_years(weather())
    wb = weight(weather_on(base.index.to_numpy()))
    norm = pd.Series(wb).groupby(base.index.month.to_numpy()).mean()
    month = np.asarray(dates).astype("M8[M]").astype(np.int64) % 12 + 1
    return weight(weather_on(dates)) / norm.reindex(month).to_numpy()


def _weather_effect(kind: str, dates: np.ndarray) -> np.ndarray:
    """exp(the fitted weather terms) for crashes or thefts on the given dates (config.DAILY_WEATHER_EFFECT)."""
    wx, caps, b = weather_on(dates), C.DAILY_WEATHER_CAPS, C.DAILY_WEATHER_EFFECT[kind]
    snow = wx["snow_in"]
    x = (b["snow_in"] * np.minimum(snow, caps["snow_in"]) + b["snow_day"] * (snow >= 0.1)
         + b["rain_in"] * np.minimum(np.where(snow >= 0.1, 0.0, wx["prcp_in"]), caps["rain_in"])
         + b["cold_10f"] * np.maximum(0.0, 20.0 - wx["tmin_f"]) / 10.0)
    return np.exp(x)


def _daily_index(cal: Calendar, dates: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each simulated day's crash and vehicle-theft intensity relative to the average day of its month, from
    Chicago's daily counts (reference/daily_index.csv, built by scripts/build_calendar_reference.py): weekdays,
    holidays and bad-weather days as they really fell. A day the file does not cover takes the file's average
    for its weekday, scaled down on a holiday as the file's holidays are, and up or down for that day's weather at
    O'Hare by the effects fitted on the days the file covers (config.DAILY_WEATHER_EFFECT, divided by their average
    there, so the uncovered days are as high on average as the weekday's)."""
    idx = pd.read_csv(C.REFERENCE_DIR / "daily_index.csv", parse_dates=["date"]).set_index("date")
    wd_file = idx.index.dayofweek.to_numpy()
    hol_file = np.isin(idx.index.to_numpy().astype("M8[D]"), HOLIDAYS)
    wd = (dates.astype("M8[D]").astype(np.int64) + 3) % 7
    hol = np.isin(dates.astype("M8[D]"), HOLIDAYS)
    out = []
    for col, kind in (("crash_index", "crash"), ("theft_index", "theft")):
        x = idx[col].to_numpy()
        by_wd = np.array([x[(wd_file == k) & ~hol_file].mean() for k in range(7)])
        holiday = x[hol_file].mean() / by_wd[wd_file[hol_file]].mean()
        known = idx[col].reindex(pd.DatetimeIndex(dates)).to_numpy()
        wx = _weather_effect(kind, dates) / _weather_effect(kind, idx.index.to_numpy()).mean()
        out.append(np.where(np.isnan(known), by_wd[wd] * np.where(hol, holiday, 1.0) * wx, known))
    return out[0], out[1]


# Time of day of losses the Chicago files do not cover (ASSUMED shapes): share by hour, the same every weekday.
def _bumps(*peaks) -> np.ndarray:
    h = np.arange(24)
    w = sum(a * np.exp(-0.5 * (np.minimum(np.abs(h - m), 24 - np.abs(h - m)) / sd) ** 2) for m, sd, a in peaks) + 0.004
    return w / w.sum()


HOUR_SHAPES = {
    "glass": _bumps((9, 3.0, 0.8), (16, 3.5, 1.0)),          # driving hours
    "animal": _bumps((6, 1.8, 0.8), (19, 2.5, 1.0)),         # dawn and dusk
    "weather": _bumps((17, 4.0, 1.0)),                       # afternoon and evening storms
    "night": _bumps((1, 3.5, 1.0), (21, 3.0, 0.6)),          # vandalism and fire: late evening and night
    "day": _bumps((13, 5.0, 1.0)),
}


def _pedestrian_intensity(cal: Calendar) -> np.ndarray:
    """Each day's intensity of crashes that strike a person on foot or on a bicycle (config.PEDESTRIAN): by month (a
    day's worth of it), by weekday and by year, on top of the trend all crashes follow."""
    P = C.PEDESTRIAN
    days_in = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
    month, week = np.asarray(P["month"]) / days_in, np.asarray(P["weekday"], dtype=float)
    month = month / np.average(month, weights=days_in)
    d = np.arange(cal.horizon)
    return month[cal.month - 1] * (week / week.mean())[cal.weekday(d)] * C.year_series(P["year"], cal.year) \
        * C.year_series(C.FREQ_TREND_CRASH, cal.year)


def _hour_profiles() -> dict:
    """Share of losses by hour for each weekday: crashes, by kind, and vehicle thefts from Chicago's records
    (reference/hour_of_day.csv), the rest from HOUR_SHAPES."""
    h = pd.read_csv(C.REFERENCE_DIR / "hour_of_day.csv")
    out = {g: d.pivot(index="weekday", columns="hour", values="share").reindex(index=range(7), columns=range(24)).fillna(0).to_numpy()
           for g, d in h.groupby("group")}
    out.update({k: np.tile(v, (7, 1)) for k, v in HOUR_SHAPES.items()})
    return out


def _household_intensity(kind: str, dates: np.ndarray) -> np.ndarray:
    """How much likelier than on the average day a change of `kind` is in a household's life on each date
    (config.HOUSEHOLD_CALENDAR): its month's share of the year, spread over the month's days by their weekday and
    whether they are its first or last. A year's days average 1, so a yearly rate stays the rate."""
    spec = C.HOUSEHOLD_CALENDAR[kind]
    dates = np.asarray(dates).astype("M8[D]")
    months = np.unique(dates.astype("M8[M]"))
    days = np.concatenate([np.arange(m.astype("M8[D]"), (m + np.timedelta64(1, "M")).astype("M8[D]")) for m in months])      # whole months
    wd, mth = (days.astype(np.int64) + 3) % 7, days.astype("M8[M]")
    w = np.asarray(spec["week"], dtype=float)[wd]
    w = np.where(days == mth.astype("M8[D]"), w * spec.get("first", 1.0), w)
    ends = (mth + np.timedelta64(1, "M")).astype("M8[D]") - np.timedelta64(1, "D")
    w = np.where(days == ends, w * spec.get("last", 1.0), w)
    if "closed" in spec:
        w = np.where(np.isin(days, MAJOR_HOLIDAYS), spec["closed"], w)
    if "holiday" in spec:
        w = np.where(np.isin(days, HOLIDAYS) | np.isin(days, ACTUAL_HOLIDAYS), spec["holiday"], w)
    month = np.asarray(spec["month"], dtype=float)
    level = 12 * month / month.sum() * (365.25 / 12)                       # the month's days' worth of the average day
    by = np.searchsorted(months, mth)
    share = w / np.bincount(by, w)[by]
    out = share * level[mth.astype(np.int64) % 12]
    return out[np.searchsorted(days, dates)]


def _hour_by_driver() -> dict:
    """Kind of crash -> (driver group, hour) -> how much more or less often the group crashes in that hour than all
    drivers do (reference/crash_hour_by_driver.csv), with a last row of ones for ANY_DRIVER."""
    t = pd.read_csv(C.REFERENCE_DIR / "crash_hour_by_driver.csv")
    cols = [f"{s}_{b}" for s in DRIVER_SEXES for b in DRIVER_BANDS]
    return {g: np.vstack([d.assign(cell=d.sex + "_" + d.age_band).pivot(index="cell", columns="hour", values="lift").loc[cols].to_numpy(),
                          np.ones(24)]) for g, d in t.groupby("group")}


@lru_cache(maxsize=1)
def offense_lifts() -> dict:
    """Offense -> how much more or less often each driver group commits it than all drivers do
    (reference/offense_by_driver.csv), with a last entry of one for ANY_DRIVER."""
    t = pd.read_csv(C.REFERENCE_DIR / "offense_by_driver.csv")
    cols = [f"{s}_{b}" for s in DRIVER_SEXES for b in DRIVER_BANDS]
    return {o: np.r_[d.assign(cell=d.sex + "_" + d.age_band).set_index("cell").lift.loc[cols].to_numpy(), 1.0] for o, d in t.groupby("offense")}


def driver_group(male, age) -> np.ndarray:
    """The column of reference/driver_vehicle_affinity.csv (sex and age band) each driver belongs to, 0 to 15."""
    first = [int(b.split("_")[0]) for b in DRIVER_BANDS]
    band = np.searchsorted(first, np.asarray(age, dtype=float), side="right") - 1
    return np.where(np.asarray(male, dtype=bool), 0, len(first)) + np.maximum(band, 0)


@dataclass
class VehicleSampler:
    """Draws catalogue rows (make, model and model year) for vehicles of given model years: among the models sold that
    year in proportion to their popularity, times how much more or less often the car's driver, a woman or a man of
    their age, drives that model than drivers do on average (reference/driver_vehicle_affinity.csv), times the
    household's tilt towards each segment."""
    first_year: int
    last_year: int
    seg_total: np.ndarray        # (model year, segment) -> total popularity, all drivers
    order: np.ndarray            # catalogue rows sorted by model year
    start: np.ndarray            # position in `order` of each model year's first row (and the end of the last)
    weight: np.ndarray           # (driver group, position in `order`) -> weight; the last row is all drivers' (ANY_DRIVER)
    segment: np.ndarray          # each position's segment
    traits: dict                 # each position's make, body type and whether it is electric, as codes
    car_age: np.ndarray          # how old each driver group's cars are, relative to all drivers' (ANY_DRIVER: 1)

    @classmethod
    def build(cls, models: pd.DataFrame, segments: list[str], fit: np.ndarray, car_age: np.ndarray) -> "VehicleSampler":
        y0, y1 = int(models.model_year.min()), int(models.model_year.max())
        seg = models.segment.map({s: i for i, s in enumerate(segments)}).to_numpy()
        assert not np.isnan(seg.astype(float)).any(), "catalogue has a segment the simulation does not know"
        year, pop = models.model_year.to_numpy() - y0, models.popularity.to_numpy()
        order = np.argsort(year, kind="stable")
        total = np.bincount(year * len(segments) + seg, weights=pop, minlength=(y1 - y0 + 1) * len(segments))
        weight = np.vstack([(pop[:, None] * fit).T, pop])[:, order]
        return cls(y0, y1, total.reshape(-1, len(segments)), order, np.searchsorted(year[order], np.arange(y1 - y0 + 2)), weight,
                   seg[order], {k: v[order] for k, v in vehicle_traits(models).items()}, np.append(car_age, 1.0))

    def draw(self, year_index, group, tilt, u, keep: dict = None) -> np.ndarray:
        """A catalogue row for each car, for uniform draws u: `year_index` its model year (from first_year), `group`
        its driver's (driver_group), `tilt` (car, segment) its household's. `keep` limits a car to rows sharing a
        trait: {trait: code wanted, or -1 for any}, each dropped if no model of that year has it with those before."""
        year_index, group, u = np.asarray(year_index), np.asarray(group), np.asarray(u)
        out = np.empty(len(year_index), dtype=np.int64)
        for y in np.unique(year_index):
            at = np.flatnonzero(year_index == y)
            here = slice(self.start[y], self.start[y + 1])
            w = self.weight[group[at], here] * tilt[at][:, self.segment[here]]
            for trait, want in (keep or {}).items():
                kept = w * (self.traits[trait][here][None, :] == np.asarray(want)[at][:, None])
                w = np.where((kept.sum(axis=1) > 0)[:, None], kept, w)
            cum = np.cumsum(w, axis=1)
            out[at] = self.order[self.start[y] + np.minimum((u[at][:, None] * cum[:, -1:] >= cum).sum(axis=1), w.shape[1] - 1)]
        return out


def vehicle_traits(models: pd.DataFrame) -> dict:
    """What a household returning to the market may keep of its last car (config.REPLACEMENT_LOYALTY), as codes by
    catalogue row: whether it is electric (1, else 0), its make and its body type."""
    return dict(electric=models.segment.eq("ev").to_numpy().astype(int), make=pd.factorize(models.make, sort=True)[0],
                body=pd.factorize(models.body_type, sort=True)[0])


def _driver_fit(models: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """(catalogue row, driver group) -> how much more or less often the group drives the model than all drivers do, and
    how old each group's cars are relative to all drivers' (both by scripts/build_driver_vehicle_reference.py)."""
    cols = [f"{s}_{b}" for s in DRIVER_SEXES for b in DRIVER_BANDS]
    aff = pd.read_csv(C.REFERENCE_DIR / "driver_vehicle_affinity.csv").set_index(["make", "model"])[cols]
    fit = aff.reindex(pd.MultiIndex.from_frame(models[["make", "model"]])).to_numpy(dtype=float)
    assert not np.isnan(fit).any(), "driver_vehicle_affinity.csv lacks a catalogue model (rebuild it)"
    age = pd.read_csv(C.REFERENCE_DIR / "driver_car_age.csv")
    assert list(age.sex + "_" + age.age_band) == cols
    return fit, age.relative_age.to_numpy(dtype=float) * np.tile(C.CAR_AGE_BAND_ADJUST, len(DRIVER_SEXES))


@dataclass
class Reference:
    zips: pd.DataFrame
    models: pd.DataFrame
    cal: Calendar
    names: object = None                       # names.NameSampler
    vehicle_sampler: VehicleSampler | None = None


def anchor_ev_share(models: pd.DataFrame) -> pd.DataFrame:
    """The catalogue with each model year's electric models scaled to config.EV_NEW_SHARE x EV_AREA_SHARE of its
    popularity (the other models' weights unchanged); model years not in EV_NEW_SHARE as they are."""
    models = models.copy()
    ev = models.segment.eq("ev").to_numpy()
    pop = models.popularity.to_numpy(dtype=float).copy()
    year = models.model_year.to_numpy()
    for y, share in C.EV_NEW_SHARE.items():
        at = year == y
        e, o = pop[at & ev].sum(), pop[at & ~ev].sum()
        if e > 0 and o > 0:
            target = share * C.EV_AREA_SHARE
            pop[at & ev] *= target / (1 - target) * o / e
    models["popularity"] = pop
    return models


def load(cfg: C.Config) -> Reference:
    zips = pd.read_csv(C.REFERENCE_DIR / "zip_reference.csv", dtype={"zip": str})
    models = anchor_ev_share(pd.read_csv(C.REFERENCE_DIR / "vehicle_catalogue.csv"))
    season = pd.read_csv(C.REFERENCE_DIR / "month_seasonality.csv").set_index("month")
    yearly = pd.read_csv(C.REFERENCE_DIR / "year_indices.csv").set_index("year")

    start = np.datetime64(cfg.start)
    vday = int((np.datetime64(cfg.valuation) - start).astype(int))
    cal = Calendar(start=start, valuation_day=vday, horizon=vday + 1)
    days = np.arange(cal.horizon)
    dates = cal.date(days)
    cal.year = dates.astype("M8[Y]").astype(int) + 1970
    cal.month = dates.astype("M8[M]").astype(int) % 12 + 1
    mi = cal.month - 1

    theft_year = dict(zip(yearly.index, yearly.theft_index_2021_base ** C.THEFT_YEAR_DAMPING))
    day_crash, day_theft = _daily_index(cal, dates)
    crash = season.crash_seasonality.to_numpy()[mi] * C.year_series(C.FREQ_TREND_CRASH, cal.year) * day_crash
    theft = season.theft_seasonality.to_numpy()[mi] * C.year_series(theft_year, cal.year) * day_theft
    cal.hours, cal.driver_hours = _hour_profiles(), _hour_by_driver()
    rs_battery, rs_other = _roadside_intensity(dates)
    daily = {
        "crash": crash,
        "theft": theft,
        "theft_kh": theft * C.year_series(C.KIA_HYUNDAI_THEFT, cal.year),
        "theft_kh_attempt": theft * (1 + C.KIA_HYUNDAI_ATTEMPT_SHARE * (C.year_series(C.KIA_HYUNDAI_THEFT, cal.year) - 1)),
        "animal": np.array(C.ANIMAL_SEASONALITY)[mi],
        # hail, wind and water damage outside the catastrophes on the days storms and heavy rain came through, at the
        # month's level; roadside calls with the cold (config.WEATHER_DAY, FLOOD_DAY, ROADSIDE_COLD)
        "weather": np.array(C.WEATHER_SEASONALITY)[mi] * _month_normalized(_storm_weight, dates),
        "flood": np.array(C.WEATHER_SEASONALITY)[mi] * _month_normalized(_rain_weight, dates),
        "roadside": rs_battery + rs_other,
        # the same calls' share for a battery (what a call costs depends on what it is for: truth.expected_roadside)
        "roadside_battery": rs_battery,
        "glass": np.array(C.GLASS_SEASONALITY)[mi],
        "flat": np.ones(cal.horizon),
        # a person on foot or on a bicycle struck: its own season, week and trend (config.PEDESTRIAN), and converters
        # stolen: the wave by year, on the days cars are stolen (config.CONVERTER)
        "crash_pedestrian": _pedestrian_intensity(cal),
        "theft_converter": season.theft_seasonality.to_numpy()[mi] * C.year_series(C.CONVERTER["year"], cal.year) * day_theft,
        **{k: _household_intensity(k, dates) for k in C.HOUSEHOLD_CALENDAR},
    }
    cal.cum = {g: np.concatenate([[0.0], np.cumsum(d)]) / 365.25 for g, d in daily.items()}
    alldays = np.arange(cal.horizon + 1)
    cal.sev_trend = {k: _midyear_interp(cal, t, alldays) for k, t in C.SEVERITY_TREND.items()}
    cal.used_car = _midyear_interp(cal, C.USED_CAR_VALUE_INDEX, alldays)
    cal.rental_days = {k: _midyear_interp(cal, table, alldays) for k, table in C.RENTAL_DAYS_INDEX.items()}
    level = np.ones(cal.horizon + 400)
    for d, chg in C.RATE_CHANGES:
        level[max((np.datetime64(d) - start).astype(int), 0):] *= 1 + chg
    cal.rate_level = level
    # the market's level: each calendar year's change spread evenly over its days, equal to the company's on the
    # reference date
    origin = np.datetime64("2021-01-01")
    span = np.arange((start - origin).astype(int) + len(level) + 1)
    yr = (origin + span.astype("timedelta64[D]")).astype("M8[Y]").astype(int) + 1970
    cum = np.concatenate([[0.0], np.cumsum(np.log1p(C.year_series(C.MARKET_RATE_CHANGE, yr)) / 365.25)])
    ref_day = (np.datetime64(C.MARKET_REFERENCE_DATE) - origin).astype(int)
    off = (start - origin).astype(int)
    cal.market_level = np.exp(cum[off:off + len(level)] - cum[ref_day])

    from .names import NameSampler
    from .truth import SEGMENTS
    return Reference(zips=zips, models=models, cal=cal, names=NameSampler.load(),
                     vehicle_sampler=VehicleSampler.build(models, SEGMENTS, *_driver_fit(models)))
