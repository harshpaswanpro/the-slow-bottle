# The slow bottle

> **A lab has three recipes to try and does not know which one works. Which chemicals should it order today?** Not all, and not only those for the first recipe. Ordering the few bottles that are worth it cut a project from 68 to 55 days, and lost ₹16,000 on bottles nobody opened. Ordering everything took 51 days and lost ₹42,000.

**[Plan three projects](https://harshpaswanpro.github.io/the-slow-bottle/)**

[![A chemistry lab with purple trees behind the window and a rack of coloured bottles](assets/lab.jpg)](https://harshpaswanpro.github.io/the-slow-bottle/)

**You run a small chemistry project.** Click the bottles that should not wait. Then the days go by, bottles arrive, and the lab tries one route after the other.

## Why I made it

[Scimplify in Bengaluru develops chemical processes in its labs and then moves them to partner factories](https://techcrunch.com/2026/10/14/scimplify-raises-25m-to-challenge-chinas-grip-on-critical-materials-with-ai/). Speed matters there, and I wondered how much of a project is spent waiting for one bottle. I do not know how they order chemicals, and nothing here describes their work.

## What it found

20,000 simulated projects for each plan. A project has three possible routes with four special chemicals each.

![Days and lost money for four ways to order](assets/plans.png)

| Plan for routes 2 and 3 | Days until a route works | Lost on bottles nobody opened |
|---|---|---|
| Order when the route starts | 68 | ₹0 |
| Order all slow bottles on day one | 57 | ₹20,000 |
| Order everything on day one | 51 | ₹42,000 |
| **Order only what is worth it** | **55** | ₹16,000 |

- **One slow bottle decides.** A route starts when its last chemical is there. Ordering a second bottle early does nothing if the first still takes 40 days.
- **A simple rule gets most of it.** Ordering everything that takes more than two weeks needs fewer than two extra bottles for each project and saves 11 days.
- **The price of a day decides the rest.** I used ₹3,000. At ₹12,000 a day, nearly every bottle should be ordered on day one.

## How it works

- `src/bottle/model.py` makes the projects, tries all 256 ways to order the eight spare bottles and takes the one with the lowest average cost. It knows the chances, delivery days and prices, but not which route will work.
- `web/` runs three of these projects. A test checks that the page and Python get the same days and costs.

```
pip install -e ".[dev]"
python -m bottle     # writes reports/, assets/plans.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

All chances, prices and delivery days are made up. If all three routes fail, I add 45 days for a new idea. Real labs share bottles between projects, keep stock and can pay for faster delivery. The first real step would be to list the last 50 orders with their delivery days, and to mark which ones a project was waiting for.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
