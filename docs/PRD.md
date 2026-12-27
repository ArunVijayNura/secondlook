# PRD: SecondLook

## Problem

App stores remove harmful apps at scale, so some good apps get removed too. An appeal is how those developers get back online. When appeals arrive faster than people can read them, the order of the queue decides who loses a day of income and who loses a month.

## Users

| User | What they need |
|---|---|
| **Developer removed by mistake** | To be back online quickly, whatever their size |
| **Appeals reviewer** | A clear list for today, and why each case is on it |
| **Policy operations lead** | Early warning when no order can keep up |

*These are starting assumptions. The first step for a real version is to sit with reviewers for a day and talk to ten developers who appealed.*

## Requirements

| # | Requirement | Priority |
|---|---|---|
| 1 | A person decides every appeal. The score only sets the order | Must |
| 2 | Show why each appeal was picked | Must |
| 3 | Keep places for the longest wait, whatever the score | Must |
| 4 | Never use developer size or income | Must |
| 5 | Handle a sudden jump after a policy update | Must |
| 6 | Warn when appeals outrun reviews for a week | Next |
| 7 | Tell developers how long the wait is likely to be | Next |
| 8 | A fast lane for harm to users, run by a separate team | Later |

## Metrics

- **North star:** days that apps removed by mistake stay offline.
- **Input:** reviews done per day; share of appeals decided within 14 days.
- **Guardrails:** longest wait under 30 days; same wait for solo developers and big teams; harmful apps put back by mistake must not rise.

## Launch plan

1. **Replay old queues** where the final decision is known.
2. **Test the score first.** Compare it with reviewers' decisions by language, country and developer size.
3. **One policy area**, with half the queue in the old order.
4. **Stop rule:** if one group's wait grows by more than two days, go back to first come, first served.
