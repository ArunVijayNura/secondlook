"""SecondLook demo.  streamlit run app/app.py"""

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from secondlook.queue import RESERVED, RULES, pick, run  # noqa: E402
from secondlook.simulate import DAYS, SLOTS, make_appeals  # noqa: E402

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#c2c2c2"
st.set_page_config(page_title="SecondLook", page_icon="⚖️", layout="wide")
st.title("⚖️ SecondLook")
st.markdown("**An app store removed some good apps by mistake. Which appeals should reviewers read first?**")
st.caption("A made-up app store. The appeals are simulated, so we know which removals were mistakes.")
tab_queue, tab_score, tab_trade = st.tabs(["Today's reviews", "Compare the rules", "Speed or fairness"])


@st.cache_data(max_entries=20)
def waiting_on(seed: int, today: int) -> pd.DataFrame:
    df = make_appeals(seed)
    return df[(df["day"] <= today) & (run(df, SLOTS, DAYS, "SecondLook") >= today)]


def bars(values: pd.Series, title: str, text: list[str]) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=values,
            y=values.index,
            orientation="h",
            width=0.6,
            text=text,
            textposition="outside",
            cliponaxis=False,
            marker_color=[BLUE if r == "SecondLook" else GREY for r in values.index],
            hovertemplate="%{y}: %{x:.1f}<extra></extra>",
        )
    )
    return tidy(fig, title, 310).update_yaxes(autorange="reversed", showgrid=False).update_xaxes(range=[0, values.max() * 1.15])


def tidy(fig: go.Figure, title: str, height: int) -> go.Figure:
    fig.update_layout(title=title, height=height, plot_bgcolor="#ffffff", font_color="#191919", margin={"l": 10, "r": 20, "t": 50, "b": 10})
    fig.update_xaxes(gridcolor="#e7e7e7", zeroline=False)
    fig.update_yaxes(gridcolor="#e7e7e7", zeroline=False)
    return fig


with tab_queue:
    a, b, c = st.columns(3)
    today = a.slider("Day (a policy update hits on day 30)", 1, 60, 40)
    slots = b.slider("Reviews you can do today", 5, 200, 20, 5)
    share = c.slider("Kept for the longest wait", 0, 100, int(100 * RESERVED), 5, format="%d%%")
    with st.expander("Use your own data"):
        st.markdown(
            "One row per waiting appeal: `appeal, day, chance_wrong, daily_income`. **chance_wrong** is your model's or team's estimate, 0 to 1, "
            "that the removal was a mistake. **day** is when the appeal arrived."
        )
        up = st.file_uploader("Waiting appeals (CSV)", type="csv")
    pile = waiting_on(8, today)
    if up is not None:
        try:
            mine = pd.read_csv(up)
            pick(mine, 1)
            pile, today = mine, int(mine["day"].max())
        except Exception as err:  # an uploaded file can be wrong in many ways
            st.error(f"This data can't be used: {err} Showing the example instead.")
    chosen = pick(pile, slots, reserved=share / 100)
    st.subheader(f"{len(pile):,} waiting. Read these {len(chosen)} first.")
    st.dataframe(
        pd.DataFrame(
            {
                "Appeal": chosen["appeal"],
                "Why it was picked": chosen["why"],
                "Chance the removal was a mistake": 100 * chosen["chance_wrong"],
                "Days waiting": today - chosen["day"],
            }
        ),
        hide_index=True,
        width="stretch",
        column_config={"Chance the removal was a mistake": st.column_config.NumberColumn(format="%.0f%%")},
    )
    st.caption("Developer size and income are never used. A person makes every decision. This only sets the order.")

res = pd.read_csv(ROOT / "data" / "results.csv")
with tab_score:
    world = st.radio("Situation", list(res["world"].unique()), horizontal=True)
    r = res[res["world"] == world]
    rules = r[r["rule"].isin(RULES)].set_index("rule")
    x, y = st.columns(2)
    v = rules["mistake_days_offline"]
    x.plotly_chart(bars(v, "Average days a good app stays offline", [f"{n:.1f}" for n in v]), width="stretch")
    v = rules["longest"]
    y.plotly_chart(bars(v, "Longest anyone waits, in days", [f"{n:.0f}" for n in v]), width="stretch")
    st.dataframe(
        rules.round({"income_lost": -4})[["solo_mistake_days", "bigger_mistake_days", "over_14_days", "over_30_days", "income_lost"]]
        .mul([1, 1, 100, 100, 1])
        .reset_index()
        .set_axis(
            [
                "Rule",
                "Days offline: solo developers",
                "Days offline: bigger teams",
                "Wait over 14 days",
                "Wait over 30 days",
                "Developer income lost",
            ],
            axis=1,
        ),
        hide_index=True,
        width="stretch",
        column_config={
            "Days offline: solo developers": st.column_config.NumberColumn(format="%.1f"),
            "Days offline: bigger teams": st.column_config.NumberColumn(format="%.1f"),
            "Wait over 14 days": st.column_config.NumberColumn(format="%.0f%%"),
            "Wait over 30 days": st.column_config.NumberColumn(format="%.0f%%"),
            "Developer income lost": st.column_config.NumberColumn(format="dollar"),
        },
    )
    st.markdown(
        "60 simulated queues of 120 days, with 100 reviews a day. Good apps are the ones removed by mistake.\n\n"
        "- **No order fixes too few reviewers.** Pick that situation above: long waits come back under every fast rule.\n"
        "- **Putting money first saves far more income,** and solo developers wait longer for it. That is a choice for people, not a formula."
    )

with tab_trade:
    st.markdown("Every review kept for the longest wait is one not used on the likeliest mistake.")
    world2 = st.radio("Situation ", list(res["world"].unique()), horizontal=True)
    t = res[(res["world"] == world2) & (res["rule"] == "Reserved share")]
    fig = go.Figure(
        go.Scatter(
            x=t["longest"],
            y=t["mistake_days_offline"],
            mode="lines+markers+text",
            line={"color": GREY, "width": 2},
            marker={"size": 11, "color": [BLUE if abs(s - RESERVED) < 0.01 else GREY for s in t["reserved"]]},
            text=[f"{s:.0%}" for s in t["reserved"]],
            textposition="top right",
            cliponaxis=False,
            hovertemplate="%{text} kept: longest wait %{x:.0f} days, good apps offline %{y:.1f} days<extra></extra>",
        )
    )
    tidy(fig, "Share of reviews kept for the longest wait", 420)
    fig.update_xaxes(title="Longest wait, in days", rangemode="tozero")
    fig.update_yaxes(title="Days a good app stays offline", rangemode="tozero")
    st.plotly_chart(fig, width="stretch")
    st.caption(f"{RESERVED:.0%} is the smallest share that kept waits under 30 days in the usual situation (fewer than 1 in 1,000 went over).")
