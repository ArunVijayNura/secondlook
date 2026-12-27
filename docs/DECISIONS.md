# Decisions and limits

## Decisions

**Order, not verdict.** The model never approves or rejects an appeal. A wrong score costs someone a few days, not their app.

**30% kept for the longest wait.** The smallest share, in steps of 5%, where fewer than 1 in 1,000 appeals waited over 30 days. Chosen on 30 queues, then scored on 60 others. The [script](../scripts/choose_share.py) is in the repo.

**Income is left out.** Including it saves far more developer income in this simulation. It also puts solo developers behind companies. I chose equal waits, and I show the cost so that others can choose differently.

**Compare with the fastest rule, not only the slowest.** SecondLook is slower on average than always picking the likeliest mistake: 2.1 days against 1.3. What it buys is that nobody is forgotten.

## How it was tested

- 60 simulated queues in three situations: usual, a weak model, and far too few reviewers. Every rule saw the same appeals and did the same number of reviews.
- About 29% of removals were mistakes. 80% of appeals came from solo developers, 17% from studios and 3% from large companies.
- All results: [results.csv](../data/results.csv).

## What this does not prove

- **Every number about the store is my assumption,** including how many removals are mistakes and what developers earn. These are not estimates for any real app store.
- **The income column depends on a few very large apps.** Change how much they earn and it moves a lot.
- 19% of appeals waited over 14 days under SecondLook, against none for first come, first served. Developers whose removal was correct wait longer.
- Appeals still open at the end count as waiting until day 120, so the longest waits are really even longer.
- Mistakes are equally likely for every kind of developer here. If a real score is unfair to one group, this order would repeat it.
- Every review takes the same time, and reviewers are always right. Neither is true.
