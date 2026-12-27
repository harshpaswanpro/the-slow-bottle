"""A lab project with three possible routes, and four ways to order the chemicals."""

import numpy as np


def projects(c, n, rng):
    """Delivery days, prices, chance and truth for each route, and the lab days."""
    kinds = list(c["kinds"].values())
    k = rng.choice(len(kinds), (n, c["routes"], c["bottles"]), p=[q["share"] for q in kinds])
    lo = lambda key, i: np.array([q[key][i] for q in kinds])[k]
    days = rng.integers(lo("days", 0), lo("days", 1) + 1)
    price = np.rint(np.exp(rng.uniform(np.log(lo("price", 0)), np.log(lo("price", 1)))))
    chance = np.stack([rng.uniform(*w, n) for w in c["works"]], 1)
    return {"days": days, "price": price, "chance": chance, "ok": rng.random((n, c["routes"])) < chance, "work": rng.integers(c["work"][0], c["work"][1] + 1, (n, c["routes"]))}


def early(c, p, name):
    """True for each bottle that is ordered on day one. The first route is always ordered on day one."""
    d = p["days"]
    e = np.zeros(d.shape, bool)
    if name == "all":
        e[:] = True
    elif name == "slow":
        e = d > c["slow"]
    elif name == "best":
        e[:, 1:] = best(c, p)
    e[:, 0] = True
    return e


def expected(c, p, e):
    """Average cost of a plan in thousand rupees: waiting days and bottles nobody opens. Uses only what is known on day one."""
    d, x = p["days"], p["chance"]
    day, reach, days, lost = 0, 1, 0, 0
    for r in range(c["routes"]):
        there = np.maximum((d[:, r] * e[:, r]).max(1), day + (d[:, r] * ~e[:, r]).max(1))
        day = np.maximum(day, there) + np.mean(c["work"])
        lost = lost + (1 - reach) * (p["price"][:, r] * e[:, r]).sum(1)
        days = days + reach * x[:, r] * day
        reach = reach * (1 - x[:, r])
    return c["day"] * (days + reach * (day + c["redo"])) + lost


def best(c, p):
    """Try every choice of early bottles for the spare routes: 2 ** 8 = 256 for each project."""
    n, m = len(p["days"]), (c["routes"] - 1) * c["bottles"]
    low, pick = np.full(n, np.inf), np.zeros(n, int)
    for k in range(2**m):
        v = expected(c, p, plan(c, n, k))
        better = v < low - 1e-9
        low, pick = np.where(better, v, low), np.where(better, k, pick)
    return ((pick[:, None] >> np.arange(m)) & 1).astype(bool).reshape(n, c["routes"] - 1, c["bottles"])


def plan(c, n, k):
    """Choice number k, the same for n projects."""
    m = (c["routes"] - 1) * c["bottles"]
    e = np.ones((n, c["routes"], c["bottles"]), bool)
    e[:, 1:] = ((k >> np.arange(m)) & 1).astype(bool).reshape(c["routes"] - 1, c["bottles"])
    return e


def run(c, p, e):
    """Days until a route works, money spent on chemicals and money spent on bottles nobody opened."""
    d, n = p["days"], len(p["days"])
    day, spent, unused, done = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n, bool)
    for r in range(d.shape[1]):
        go = ~done
        there = np.maximum(np.where(e[:, r], d[:, r], 0).max(1), day + np.where(e[:, r], 0, d[:, r]).max(1))
        day = np.where(go, np.maximum(day, there) + p["work"][:, r], day)
        spent += np.where(go, p["price"][:, r].sum(1), (p["price"][:, r] * e[:, r]).sum(1))
        unused += np.where(go, 0, (p["price"][:, r] * e[:, r]).sum(1))
        done |= p["ok"][:, r]
    return day + np.where(done, 0, c["redo"]), spent, unused


def table(c, seed=2):
    p = projects(c, c["projects"], np.random.default_rng(seed))
    out = {}
    for name in c["plans"]:
        e = early(c, p, name)
        day, spent, unused = run(c, p, e)
        out[name] = {"days": day.mean(), "late": 100 * (day > 90).mean(), "spent": spent.mean(), "unused": unused.mean(), "total": (spent + c["day"] * day).mean(), "early": e[:, 1:].sum((1, 2)).mean()}
    return out
