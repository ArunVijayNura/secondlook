import numpy as np
import pandas as pd
import pytest

from secondlook.queue import RULES, check, pick, run, score
from secondlook.simulate import SLOTS, WORLDS, make_appeals, measure

Q = pd.DataFrame({"appeal": [1, 2, 3, 4], "day": [0, 1, 2, 3], "chance_wrong": [0.1, 0.9, 0.5, 0.6], "daily_income": [10.0, 5.0, 9000.0, 20.0]})


def first(rule):
    return pick(Q, 1, rule, 0)["appeal"].item()


def test_each_rule_picks_what_its_name_says():
    assert [first(r) for r in RULES] == [1, 3, 3, 2, 2]


def test_reserved_places_go_to_the_longest_wait():
    out = pick(Q, 2, reserved=0.5)
    assert list(out["appeal"]) == [1, 2] and list(out["why"]) == ["Waited longest", "Likely mistake"]


def test_never_picks_twice_or_more_than_waiting():
    assert sorted(pick(Q, 99, reserved=0.5)["appeal"]) == [1, 2, 3, 4]
    assert pick(Q, 0).empty


def test_income_never_changes_secondlook():
    richer = Q.assign(daily_income=Q["daily_income"].iloc[::-1].to_numpy())
    assert list(pick(Q, 3)["appeal"]) == list(pick(richer, 3)["appeal"])


@pytest.mark.parametrize("rule", RULES)
def test_reviews_never_pass_capacity_or_happen_before_the_appeal(rule):
    df = make_appeals(3)
    done = run(df, SLOTS, 120, rule)
    assert (done >= df["day"]).all()
    assert np.bincount(done, minlength=121)[:120].max() <= SLOTS


def test_no_rule_changes_how_many_reviews_get_done():
    df = make_appeals(4)
    assert len({(run(df, SLOTS, 120, r) < 120).sum() for r in RULES}) == 1


def test_all_reserved_is_first_come_first_served():
    df = make_appeals(5)
    a = measure(df, run(df, SLOTS, 120, "SecondLook", 1.0))
    b = measure(df, run(df, SLOTS, 120, RULES[0]))
    assert a["longest"] == b["longest"]


def test_likely_mistakes_wait_less_and_nobody_is_forgotten():
    df = make_appeals(6)
    old, ours, greedy = (measure(df, run(df, SLOTS, 120, r)) for r in (RULES[0], "SecondLook", "Most likely mistake first"))
    assert ours["mistake_days_offline"] < old["mistake_days_offline"]
    assert ours["longest"] <= 30 < greedy["longest"]


def test_simulation_is_repeatable_and_the_estimate_is_useful():
    a = make_appeals(7)
    assert a.equals(make_appeals(7))
    assert a.loc[a["was_mistake"], "chance_wrong"].mean() > a.loc[~a["was_mistake"], "chance_wrong"].mean() + 0.1
    assert len(make_appeals(7, **WORLDS["Far too few reviewers"])) > len(a)


@pytest.mark.parametrize(
    "bad, message",
    [
        (Q.drop(columns="day"), "day"),
        (Q.assign(chance_wrong=2.0), "between 0 and 1"),
        (Q.assign(appeal=1), "appear once"),
        (Q.assign(daily_income=-1.0), "negative"),
    ],
)
def test_bad_data_gets_a_plain_message(bad, message):
    with pytest.raises(ValueError, match=message):
        check(bad)


def test_unknown_rule():
    with pytest.raises(ValueError, match="Unknown rule"):
        score(Q, "Coin toss")
