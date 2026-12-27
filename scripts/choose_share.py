"""Pick the smallest reserved share where fewer than 1 in 1,000 appeals wait over 30 days, on queues used only for this."""

import numpy as np

from secondlook.simulate import compare

if __name__ == "__main__":
    t = compare(range(0, 30), {}, tuple(np.arange(0, 0.71, 0.05).round(2))).loc["Reserved share"]
    print(t[["mistake_days_offline", "over_30_days", "over_14_days", "longest"]].round(4).to_string())
    print("Chosen:", t.index[t["over_30_days"] < 0.001].min())
