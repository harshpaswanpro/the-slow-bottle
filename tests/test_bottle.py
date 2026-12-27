import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
import yaml

from bottle.model import best, early, expected, plan, projects, run, table

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())
P = projects(C, 400, np.random.default_rng(4))


def one(days, ok, price=10, work=5):
    return {"days": np.array([days]), "price": np.full((1, 3, 4), float(price)), "chance": np.full((1, 3), 0.5), "ok": np.array([ok]), "work": np.full((1, 3), work)}


def test_a_project_worked_out_by_hand():
    p = one([[3, 3, 3, 3], [2, 2, 2, 30], [1, 1, 1, 1]], [False, True, False])
    day, spent, unused = run(C, p, plan(C, 1, 0))
    assert (day[0], spent[0], unused[0]) == (3 + 5 + 30 + 5, 80, 0)
    day, _, _ = run(C, p, plan(C, 1, 0b1000))        # the slow bottle comes on day 30, not on day 38
    assert day[0] == 30 + 5
    _, _, unused = run(C, one([[3] * 4] * 3, [True, False, False]), plan(C, 1, 255))
    assert unused[0] == 80


def test_the_average_cost_agrees_with_many_runs():
    p = {k: np.repeat(v[:1], 60000, 0) for k, v in P.items()}
    rng = np.random.default_rng(3)
    p["ok"] = rng.random((60000, 3)) < p["chance"]
    p["work"] = np.full((60000, 3), np.mean(C["work"]))
    e = plan(C, 60000, 0b10010110)
    day, _, unused = run(C, p, e)
    assert (C["day"] * day + unused).mean() == pytest.approx(expected(C, p, e)[0], rel=0.01)


def test_no_other_choice_is_cheaper_on_average():
    e = np.ones((400, 3, 4), bool)
    e[:, 1:] = best(C, P)
    low = expected(C, P, e)
    assert all((expected(C, P, plan(C, 400, k)) >= low - 1e-6).all() for k in range(256))


def test_results_have_the_expected_order():
    t = table({**C, "projects": 6000}, seed=9)
    assert t["all"]["days"] < t["best"]["days"] < t["slow"]["days"] < t["one"]["days"]
    assert t["one"]["unused"] == 0 < t["best"]["unused"] < t["slow"]["unused"] < t["all"]["unused"]
    assert t["best"]["total"] == min(r["total"] for r in t.values())


def test_when_a_day_is_dear_almost_everything_is_ordered():
    dear, cheap = (best({**C, "day": x}, P).mean() for x in (12, 1.5))
    assert dear > 0.8 and cheap < 0.35


def test_web_page_does_the_same_sums():
    js = "import{early,expected,best,run}from'./web/model.js';import{readFileSync}from'node:fs';const[c,L]=JSON.parse(readFileSync('/dev/stdin'));console.log(JSON.stringify(L.map((p,i)=>{const e=early(c,i*7%256),r=run(c,p,e);return[expected(c,p,e),expected(c,p,best(c,p)),r.days,r.unused]})))"
    n = 200
    L = [{k: P[k][i].tolist() for k in P} for i in range(n)]
    out = np.array(json.loads(subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT, input=json.dumps([C, L]), capture_output=True, text=True, check=True).stdout))
    p = {k: v[:n] for k, v in P.items()}
    e = np.concatenate([plan(C, 1, i * 7 % 256) for i in range(n)])
    day, _, unused = run(C, p, e)
    assert out[:, 0] == pytest.approx(expected(C, p, e))
    assert out[:, 1] == pytest.approx(expected(C, p, early(C, p, "best")))
    assert out[:, 2] == pytest.approx(day) and out[:, 3] == pytest.approx(unused)
