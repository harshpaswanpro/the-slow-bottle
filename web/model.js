// The same sums as in src/bottle/model.py, for one project. A test checks that both agree.
const max = L => Math.max(0, ...L)
export const early = (c, k) => Array.from({ length: c.routes }, (_, r) => Array.from({ length: c.bottles }, (_, b) => !r || !!(k >> ((r - 1) * c.bottles + b) & 1)))
const there = (d, e, day) => Math.max(day, max(d.filter((_, b) => e[b])), day + max(d.filter((_, b) => !e[b])))
const sum = (p, e) => p.reduce((t, x, b) => t + (e[b] ? x : 0), 0)
// average cost of a plan in thousand rupees, from what is known on day one
export function expected(c, p, e) {
  let day = 0, reach = 1, days = 0, lost = 0
  for (let r = 0; r < c.routes; r++) { day = there(p.days[r], e[r], day) + (c.work[0] + c.work[1]) / 2; lost += (1 - reach) * sum(p.price[r], e[r]); days += reach * p.chance[r] * day; reach *= 1 - p.chance[r] }
  return c.day * (days + reach * (day + c.redo)) + lost
}
export function best(c, p) { let low = Infinity, pick = 0; for (let k = 0; k < 1 << (c.routes - 1) * c.bottles; k++) { const v = expected(c, p, early(c, k)); if (v < low - 1e-9) { low = v; pick = k } } return early(c, pick) }
// what really happens: for each route the start and end of the lab work, and the arrival of each bottle
export function run(c, p, e) {
  let day = 0, unused = 0, done = false; const routes = []
  for (let r = 0; r < c.routes; r++) {
    if (done) { unused += sum(p.price[r], e[r]); routes.push({ skip: true, arrive: p.days[r].map((d, b) => e[r][b] ? d : Infinity) }); continue }
    const start = there(p.days[r], e[r], day), arrive = p.days[r].map((d, b) => e[r][b] ? d : day + d), end = start + p.work[r]
    routes.push({ start, end, arrive, ok: p.ok[r] }); day = end; done = p.ok[r]
  }
  return { days: day + (done ? 0 : c.redo), unused, routes }
}
