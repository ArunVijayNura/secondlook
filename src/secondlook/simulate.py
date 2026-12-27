"""Made-up app removals and appeals, where we know which removals were mistakes.   python -m secondlook.simulate"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from secondlook.queue import RULES, run

DAYS, SLOTS = 120, 100
SIZES = {"Solo developer": (0.80, 20), "Studio": (0.17, 400), "Large company": (0.03, 15000)}  # share of appeals, typical income a day
WORLDS = {
    "Usual": {},
    "Weak model": {"model_error": 2.5},
    "Far too few reviewers": {"arrivals": 115},
}


def make_appeals(seed: int, arrivals: float = 95, model_error: float = 0.8) -> pd.DataFrame:
    """A policy update on day 30 doubles appeals for ten days."""
    rng = np.random.default_rng(seed)
    rate = np.full(DAYS, float(arrivals))
    rate[30:40] *= 2
    day = np.repeat(np.arange(DAYS), rng.poisson(rate))
    n = len(day)
    size = rng.choice(list(SIZES), n, p=[s for s, _ in SIZES.values()])
    income = np.array([SIZES[s][1] for s in size]) * np.exp(rng.normal(0, 0.8, n))
    truth = rng.beta(1.2, 3.0, n)
    guess = 1 / (1 + np.exp(-(np.log(truth / (1 - truth)) + rng.normal(0, model_error, n))))
    return pd.DataFrame(
        {
            "appeal": np.arange(n),
            "day": day,
            "size": size,
            "chance_wrong": guess,
            "daily_income": income.round(2),
            "was_mistake": rng.random(n) < truth,
        }
    )


def measure(df: pd.DataFrame, done: np.ndarray) -> dict:
    wait = done - df["day"].to_numpy()
    wrong, solo = df["was_mistake"].to_numpy(), (df["size"] == "Solo developer").to_numpy()
    return {
        "mistake_days_offline": wait[wrong].mean(),
        "solo_mistake_days": wait[wrong & solo].mean(),
        "bigger_mistake_days": wait[wrong & ~solo].mean(),
        "income_lost": (wait * df["daily_income"])[wrong].sum(),
        "over_14_days": (wait > 14).mean(),
        "over_30_days": (wait > 30).mean(),
        "mistakes_over_30": (wait[wrong] > 30).mean(),
        "longest": wait.max(),
    }


def one(args: tuple[int, dict, tuple[float, ...]]) -> list[dict]:
    seed, world, shares = args
    df = make_appeals(seed, **world)
    rows = [{"seed": seed, "rule": r, "reserved": np.nan, **measure(df, run(df, SLOTS, DAYS, r))} for r in RULES]
    return rows + [{"seed": seed, "rule": "Reserved share", "reserved": s, **measure(df, run(df, SLOTS, DAYS, "SecondLook", s))} for s in shares]


def compare(seeds: range, world: dict, shares: tuple[float, ...] = ()) -> pd.DataFrame:
    with ProcessPoolExecutor(4) as pool:
        r = pd.DataFrame([x for rows in pool.map(one, [(s, world, shares) for s in seeds]) for x in rows])
    return r.groupby(["rule", "reserved"], dropna=False, sort=False).mean().drop(columns="seed")


if __name__ == "__main__":
    out = pd.concat({w: compare(range(1000, 1060), kw, tuple(np.arange(0, 1.01, 0.1).round(1))) for w, kw in WORLDS.items()}, names=["world"])
    out.round(4).to_csv(Path(__file__).resolve().parents[2] / "data" / "results.csv")
    print(out.round(2).to_string())
