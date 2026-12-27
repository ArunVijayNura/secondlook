"""A queue of appeals, a fixed number of reviews a day, and different ways to choose who goes next."""

from __future__ import annotations

import numpy as np
import pandas as pd

COLUMNS = ["appeal", "day", "chance_wrong", "daily_income"]
RULES = ("First come, first served", "Biggest developer first", "Most money at stake first", "Most likely mistake first", "SecondLook")
RESERVED = 0.30  # share kept for the longest wait. Picked by scripts/choose_share.py, on queues not used for scoring.


def score(df: pd.DataFrame, rule: str) -> np.ndarray:
    """Higher goes first."""
    if rule == "First come, first served":
        return -df["day"].to_numpy(dtype=float)
    if rule == "Biggest developer first":
        return df["daily_income"].to_numpy(dtype=float)
    if rule == "Most money at stake first":
        return (df["chance_wrong"] * df["daily_income"]).to_numpy(dtype=float)
    if rule in ("Most likely mistake first", "SecondLook"):
        return df["chance_wrong"].to_numpy(dtype=float)
    raise ValueError(f"Unknown rule: {rule}")


def check(df: pd.DataFrame) -> None:
    if missing := [c for c in COLUMNS if c not in df]:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    if df["appeal"].duplicated().any():
        raise ValueError("Each appeal must appear once.")
    if not df["chance_wrong"].between(0, 1).all():
        raise ValueError("chance_wrong must be between 0 and 1.")
    if (df["daily_income"] < 0).any():
        raise ValueError("daily_income can't be negative.")


def pick(waiting: pd.DataFrame, slots: int, rule: str = "SecondLook", reserved: float = RESERVED) -> pd.DataFrame:
    """Today's reviews. SecondLook keeps some places for the longest wait and gives the rest to likely mistakes."""
    check(waiting)
    i, why = _pick(waiting["day"].to_numpy(), score(waiting, rule), slots, reserved if rule == "SecondLook" else 0.0)
    return waiting.iloc[i].assign(why=np.where(why, "Waited longest", "Likely mistake" if rule == "SecondLook" else rule))


def _pick(day: np.ndarray, value: np.ndarray, slots: int, reserved: float) -> tuple[np.ndarray, np.ndarray]:
    slots = min(slots, len(day))
    keep = int(round(slots * reserved))
    oldest = np.lexsort((-value, day))[:keep]
    rest = np.setdiff1d(np.arange(len(day)), oldest, assume_unique=True)
    best = rest[np.lexsort((day[rest], -value[rest]))[: slots - keep]]
    return np.concatenate([oldest, best]), np.r_[np.ones(keep, bool), np.zeros(len(best), bool)]


def run(df: pd.DataFrame, slots: int, days: int, rule: str, reserved: float = RESERVED) -> np.ndarray:
    """Day each appeal is reviewed. Appeals still waiting at the end get `days`."""
    day, value = df["day"].to_numpy(), score(df, rule)
    reserved = reserved if rule == "SecondLook" else 0.0
    done, waiting = np.full(len(df), days), np.array([], dtype=int)
    for today in range(days):
        waiting = np.concatenate([waiting, np.flatnonzero(day == today)])
        chosen, _ = _pick(day[waiting], value[waiting], slots, reserved)
        done[waiting[chosen]] = today
        waiting = np.delete(waiting, chosen)
    return done
