// Plays the whole campaign with simulated players, checking the rules and the difficulty curve.
// Usage: node tools/sim.js [players] [hard]
for (const f of ['data', 'story', 'battle', 'auto', 'game']) require('../js/' + f + '.js');
const { DATA: D, Game: G, Auto, RNG } = globalThis, assert = require('assert');
const N = +process.argv[2] || 150, HARD = process.argv[3] === 'hard';

function check(b) {
  for (const u of [...b.heroes, ...b.enemies]) assert(Number.isInteger(u.hp) && u.hp >= 0 && u.hp <= u.max && Number.isInteger(u.shield) && u.shield >= 0, JSON.stringify(u));
  assert(b.actions >= 0); for (const c of b.hand) assert(b.heroes[c.hero].alive, 'card of a missing hero');
  if (!b.over) { assert(b.foes().length, 'no enemies left'); assert(b.foes().every((e) => e.intent), 'enemy with no plan'); }
}
function fight(b, random, r) {
  b.start(); check(b);
  while (!b.over) {
    const a = random ? (b.actions && b.hand.length ? { play: r.int(b.hand.length), target: r.pick(b.foes()).uid } : { end: true }) : Auto.choose(b);
    assert(Auto.act(b, a) !== null, 'refused action'); check(b); if (!b.over && b.actions < 1 && !b.freeMove) { b.endTurn(); check(b); } assert(b.turn < 150, 'endless');
  }
  return b;
}
function spend(sv) { // a player who upgrades the team, but not cleverly
  for (const i of Object.keys(sv.heroes).map(Number)) {
    G.equipBest(sv, i); G.ascend(sv, i);
  }
  for (let n = 0; n < 40; n++) {
    const t = [...sv.team].sort((a, b) => sv.heroes[a].lv - sv.heroes[b].lv); let did = false;
    if (G.study(sv, t[0]) >= 0) did = true; for (const i of t) { if (G.ascend(sv, i)) did = true; for (const k of [0, 1, 2]) if (sv.coin > 300 && G.train(sv, i, k)) did = true; }
    for (const i of t) for (const id of sv.heroes[i].gear) { const it = id && G.item(sv, id); if (it && it.plus < 5 && sv.coin > 250 + G.plusCost(it) && G.enhance(sv, it)) did = true; }
    if (!did) break;
  }
}
const rows = {}; const note = (id, o) => (rows[id] = rows[id] || []).push(o);
for (let p = 0; p < N; p++) {
  const sv = G.newSave(); sv.seed = p * 7919 + 11; const r = new RNG(p + 5);
  for (const hard of HARD ? [false, true] : [false]) for (const st of G.LIST) {
    if (sv.heroes[4]) sv.team = [[0, 1, 2], [1, 2, 4], [0, 3, 4]][p % 3]; // different players, different teams
    let tries = 0, farm = 0, first = null; const pow = G.teamPower(sv), lv = Math.max(...sv.team.map((i) => sv.heroes[i].lv));
    const rnd = fight(G.battle(sv, st.id, hard), true, r).over === 'win';
    while (!G.cleared(sv, st.id, hard)) {
      const b = fight(G.battle(sv, st.id, hard)); tries++; if (first === null) first = b.over === 'win';
      const res = G.finish(sv, st.id, hard, b); if (res.win) { note((hard ? 'h' : '') + st.id, { first, tries, farm, turns: b.turn, pow, lv, rnd, stars: G.count(res.got) }); }
      else { const back = G.LIST[Math.max(0, st.g - 1)]; const h2 = hard && st.n > 0; const f = fight(G.battle(sv, back.id, h2)); G.finish(sv, back.id, h2, f); farm++; } // go back and train
      spend(sv); JSON.parse(JSON.stringify(sv)); assert(tries < 80, 'stuck at ' + st.id + (hard ? ' hard' : ''));
    }
  }
}
const pc = (a, f) => Math.round(a.filter(f).length / a.length * 100) + '%', avg = (a, f) => a.reduce((n, o) => n + f(o), 0) / a.length;
console.log('stage  first try  random wins  tries  turns  goal  3 stars  level  power  suggested');
for (const [id, a] of Object.entries(rows)) { const st = G.stage(id.replace('h', '')); console.log(id.padEnd(6), pc(a, (o) => o.first).padStart(8), pc(a, (o) => o.rnd).padStart(11), avg(a, (o) => o.tries).toFixed(1).padStart(8), avg(a, (o) => o.turns).toFixed(1).padStart(6), String(st.turns + (id[0] === 'h' ? 2 : 0)).padStart(5), pc(a, (o) => o.stars === 3).padStart(8), avg(a, (o) => o.lv).toFixed(1).padStart(6), avg(a, (o) => o.pow).toFixed(0).padStart(6), String(G.recommended(st, id[0] === 'h')).padStart(9)); }
