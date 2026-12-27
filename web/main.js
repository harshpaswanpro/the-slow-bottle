import { play } from './case.js'
import { kind, lab } from './scene.js'
import { best, early, expected, run } from './model.js'
import D from './data.json'
const C = D.config, T = D.plans, L = D.projects, N = x => Math.round(x), K = x => `₹${N(x)},000`, few = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight']
const none = early(C, 0), all = early(C, 255), top = L.map(p => best(C, p)), id = r => i => r.intersectObjects(i.hits, false)[0]?.object.userData.id ?? null
const slow = p => early(C, 0).map((q, r) => q.map((x, b) => x || p.days[r][b] > C.slow)), done = (i, e) => { const q = run(C, L[i], e); return { p: L[i], e, run: q, day: Math.max(...q.routes.filter(w => !w.skip).map(w => w.end)), end: true, go: false, pick: false } }
let G = null
play({
  repo: 'the-slow-bottle', world: lab, look: { exposure: .82, bloom: .16, threshold: 1.3, vignette: .35 }, env: .6, bakeAt: [0, 4, 7], first: { p: L[2], e: top[2], run: null, day: 0, pick: false, over: null }, replay: 'Play again', free: .35,
  views: { intro: t => t ? [[.1, 6.4, 23], [.1, -1.6, 0], 52] : [[-4.4, 5.4, 14.6], [-2.3, 3.4, 0], 50], play: t => t ? [[0, 6.2, 22.4], [0, -.75, 0], 52] : [[1.3, 4.9, 14.6], [1.5, 1.75, 0], 50], story: t => t ? [[.1, 6, 22.6], [.1, -.8, 0], 52] : [[2.6, 5.2, 14.8], [4.6, 3.3, 0], 50] },
  click: (api, r) => { const p = id(r)(api.W); if (p) G?.tap(p) }, hover: (api, r) => { const p = G ? id(r)(api.W) : null, ok = p && p[0] > 0 ? p : null; api.set({ over: ok }); return ok },
  game(api) {
    let i = 0, e, p; const ok = [], extra = () => { let n = 0, m = 0; for (const r of [1, 2]) e[r].forEach((x, b) => { if (x) { n++; m += p.price[r][b] } }); return [n, m] }
    const show = () => { const [n, m] = extra(); api.dials([['Extra bottles today', n, ' of 8', n / 8], ['Money for them', m ? K(m) : '₹0', '', m / 160], ['A day of waiting', `₹${C.day},000`, '']]); api.set({ e: e.map(q => [...q]) }) }
    const ask = () => { p = L[i]; e = early(C, 0); api.dots(3, i, ok); api.set({ p, e, run: null, day: 0, go: false, end: false, pick: true, over: null }); show(); api.say(`Project ${i + 1} of 3. What do you order early?`, 'Route 1 is ordered already. Click bottles for routes 2 and 3 that should not wait. You may never open them.'); api.acts([['Start the project', go, 'go']], false); G = { tap: q => { if (!q[0]) return; e[q[0]][q[1]] = !e[q[0]][q[1]]; api.snd.tone([e[q[0]][q[1]] ? 700 : 420], 'triangle', .1, .08, .2); show() } } }
    const go = () => { G = null; const q = run(C, p, e); api.say('The days go by', 'Bottles arrive, and the lab tries one route after the other.'); api.acts([]); api.set({ run: q, day: 0, go: true, end: false, pick: false, over: null, done: () => { if (api.mode === 'play') judge(q) } }) }
    const judge = q => {
      const b = top[i], mine = expected(C, p, e), low = expected(C, p, b), good = mine - low <= 8, want = []; for (const r of [1, 2]) b[r].forEach((x, k) => x && want.push(`${p.days[r][k]}-day bottle of route ${r + 1}`)); const w = q.routes.findIndex(x => x.ok), m = extra()[0]
      ok.push(good); api.dots(3, i, ok); api.snd[good ? 'good' : 'bad'](); api.dials([['Days needed', N(q.days), ''], ['Never opened', q.unused ? K(q.unused) : '₹0', '', null, q.unused > 25], ['Your plan, on average', K(mine), ''], ['Best plan, on average', K(low), '']])
      api.say(good ? mine - low < .5 ? 'That was the best plan' : 'Very close to the best plan' : m > want.length ? 'You ordered more than you needed' : m < want.length ? 'You ordered too little' : 'Other bottles were worth more', `Route ${w + 1} worked. Best to order early: the ${want.join(', the ')}. ${w === 0 ? 'Nobody opened it this time, but it was still a good bet: the wait would have cost far more.' : p.days[1][0] === 40 ? 'It costs only ₹4,000 and nothing else in route 2 is slow.' : 'All of them hold up a whole route, and none is very dear.'}`)
      api.acts([[i < 2 ? 'Next project' : 'See how it went', () => { if (++i < 3) ask(); else end() }, 'go']])
    }
    const end = () => { const g = ok.filter(Boolean).length; api.dots(0, 0, []); api.dials([['One route at a time', N(T.one.days), ' days', T.one.days / 80, true], ['Everything on day one', N(T.all.days), ' days', T.all.days / 80], ['Only what is worth it', N(T.best.days), ' days', T.best.days / 80]]); api.say(`${g} of 3 good plans`, `Averages of ${C.projects.toLocaleString('en-US')} projects. Ordering everything is the fastest, but ${K(T.all.unused)} of bottles for each project are never opened.`); api.acts([['See the answer', api.story, 'go'], ['Play again', api.again]]) }
    ask()
  },
  steps: [
    [`${N(T.one.days)} days`, 'if you order for one route at a time', 'Nothing is wasted, but after each failure the team waits again. Often it waits for one bottle, while the other three stand on the shelf.', { ...done(0, none), day: 45, end: false }],
    [`${N(T.all.days)} days`, 'if you order everything on day one', `That saves ${N(T.one.days) - N(T.all.days)} days. But ${K(T.all.unused)} of bottles for each project are never opened, because an earlier route worked.`, done(1, all)],
    [`${N(T.slow.days)} days`, 'if you order only the slow bottles early', `Fewer than two extra bottles for each project save ${N(T.one.days) - N(T.slow.days)} days. ${K(T.slow.unused)} are still lost, because some slow bottles are very dear.`, { p: L[0], e: slow(L[0]), run: null, day: 0, end: false, go: false, pick: false }],
    [`${N(T.best.days)} days`, 'if you order only what is worth it', `Count the days a bottle saves, the chance that you need it and its price. Only ${K(T.best.unused)} are lost, not ${T.all.unused.toFixed(0)},000.`, { p: L[0], e: top[0], run: null, day: 0, end: false, go: false, pick: false }],
    ['₹12,000 a day', 'and you should order nearly everything', 'I counted ₹3,000 for a day of waiting. If the customer is in a hurry, a day costs more and the answer changes. So the first question is not about bottles. It is: what does a day cost us?', done(2, top[2])]]
})
