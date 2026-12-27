# ⚖️ SecondLook

**An app store removed some good apps by mistake. Which appeals should reviewers read first?** SecondLook sets the order of an appeals queue: likely mistakes first, with places kept for whoever has waited longest.

**[▶ Try it live](https://secondlook-appeals.streamlit.app/)** · [![CI](https://github.com/ArunVijayNura/secondlook/actions/workflows/ci.yml/badge.svg)](https://github.com/ArunVijayNura/secondlook/actions/workflows/ci.yml)

![Today's reviews](docs/img/queue.png)

> The app store and its appeals are made up, so we know which removals were mistakes. No real store, developer or policy data is used.

## What I found

**Changing only the order cut the time good apps spent offline from 4.9 days to 2.1.** Same reviewers, same number of reviews.

60 simulated queues of 120 days, 100 reviews a day, with a policy update that doubles appeals for ten days:

| Who goes first | Days a good app stays offline | Longest wait | Developer income lost |
|---|--:|--:|--:|
| First come, first served | 4.9 | 10 days | $13.0M |
| Biggest developer | 4.9 (solo developers: 6.1) | 91 days | $0.13M |
| Most money at stake | 1.9 (solo developers: 2.4) | 91 days | $0.08M |
| Most likely mistake | **1.3** | 91 days | $3.6M |
| **SecondLook** | 2.1 | 25 days | $6.0M |

1. **The fastest rule forgets people.** Always picking the likeliest mistake left 6% of appeals waiting over 30 days, because the model thought they were weak cases. Models are wrong sometimes, and those people had no way to be heard.
2. **Keeping 30% of reviews for the longest wait fixes that.** It costs 0.8 days on the average.
3. **Fair has a price in money.** Putting income first saves far more of it. SecondLook ignores income on purpose, so solo developers and big teams wait the same time. That is a value choice, and the table shows what it costs.

![Speed or fairness](docs/img/trade.png)

## When this does not hold

- **Far too few reviewers:** no order fixes this. With 15% more appeals than reviews every day, 22% of appeals waited over 30 days under SecondLook. First come, first served had none, but good apps stayed offline for 13.8 days.
- **A weak model:** the gain shrinks. Good apps stay offline 3.4 days instead of 2.1.

## How it works

1. A model or a team gives each appeal a chance that the removal was a mistake.
2. 30% of today's reviews go to the oldest appeals, whatever their score.
3. The rest go to the likeliest mistakes. Developer size and income are never used.
4. **A person makes every decision.** SecondLook only sets the order, and shows why each appeal was picked.

## Try it

```bash
git clone https://github.com/ArunVijayNura/secondlook && cd secondlook
pip install -e ".[app,dev]"
streamlit run app/app.py
pytest                          # 18 tests
python -m secondlook.simulate   # rebuild the results table
```

With your own queue:

```python
import pandas as pd
from secondlook.queue import pick

waiting = pd.read_csv("appeals.csv")  # appeal, day, chance_wrong, daily_income
print(pick(waiting, slots=50))
```

## Product docs

- [PRD](docs/PRD.md): users, requirements, metrics, launch plan
- [Decisions and limits](docs/DECISIONS.md): choices, and what this does not prove

Related: [ClaimProof](https://github.com/ArunVijayNura/claimproof) (checks ad claims before they run).

MIT licence.
