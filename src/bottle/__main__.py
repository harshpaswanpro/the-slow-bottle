"""python -m bottle : writes reports/, assets/plans.png and web/data.json"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml

from .model import projects, table

ROOT = Path(__file__).resolve().parents[2]
GAME = [957, 18782, 14508]    # three projects for the web page: route two works, route one works, route three works


def main() -> None:
    c = yaml.safe_load((ROOT / "config.yml").read_text())
    t = {k: {a: round(float(b), 1) for a, b in v.items()} for k, v in table(c).items()}
    for k, q in c["plans"].items():
        print(f"{q['name']:62}", t[k])
    day = {str(x): {k: {a: round(float(b), 1) for a, b in v.items()} for k, v in table({**c, "day": x}).items()} for x in (1.5, 3, 6, 12)}
    (ROOT / "reports/results.json").write_text(json.dumps({"plans": t, "cost_of_a_day": day}, indent=1))
    p = projects(c, 30000, np.random.default_rng(11))
    game = [{"days": p["days"][i].tolist(), "price": p["price"][i].astype(int).tolist(), "chance": p["chance"][i].round(2).tolist(), "ok": p["ok"][i].tolist(), "work": p["work"][i].tolist()} for i in GAME]
    (ROOT / "web/data.json").write_text(json.dumps({"config": c, "plans": t, "projects": game}))
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.9), width_ratios=[1.15, 1])
    text = {"one": "One route at a time", "all": "Everything on day one", "slow": "All slow bottles on day one", "best": "Only what is worth it"}
    names = ["one", "slow", "all", "best"]
    for x, k, unit, title in ((a, "days", " days", "Days until a route works"), (b, "unused", ",000", "Money for bottles nobody opened, ₹")):
        v = [t[n][k] for n in names]
        x.barh(range(4), v, color=["#7a4fb3" if n == "best" else "#ddd3e6" for n in names], height=0.6)
        for i, q in enumerate(v):
            x.text(q + max(v) * 0.02, i, f"{q:.0f}{unit}" if q else "0", va="center", fontsize=11)
        x.set(xlim=(0, max(v) * 1.22), xticks=[])
        x.set_yticks(range(4), [text[n] for n in names] if x is a else [""] * 4)
        x.invert_yaxis()
        x.set_title(title, loc="left", fontsize=11.5)
        x.spines[["top", "right", "bottom", "left"]].set_visible(False)
        x.tick_params(left=False, labelsize=11)
    fig.tight_layout(w_pad=2)
    fig.savefig(ROOT / "assets/plans.png", dpi=130)


if __name__ == "__main__":
    main()
