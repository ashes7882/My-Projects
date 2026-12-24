// Plays many runs with simple bots to check the rules and the difficulty.
// Usage: node tools/sim.js [runs]
require('../js/data.js'); require('../js/battle.js'); require('../js/run.js');
const { DATA: D, Run, RNG } = globalThis;
const assert = require('assert');
const N = +process.argv[2] || 1000;

function check(b) {
  for (const u of [...b.heroes, ...b.enemies]) assert(Number.isInteger(u.hp) && u.hp >= 0 && u.hp <= u.max && u.shield >= 0, JSON.stringify(u));
  assert(b.actions >= 0);
  for (let i = 0; i + 1 < b.hand.length; i++) { const x = b.hand[i], y = b.hand[i + 1];
    if (!b.over) assert(!(x.skill < 2 && x.hero === y.hero && x.skill === y.skill && x.rank === y.rank && x.rank < 3), 'unmerged pair'); }
  for (const c of b.hand) assert(b.heroes[c.hero].alive, 'card of a fallen hero');
}
const bots = {
  random(b, r) { // plays any card
    b.play(r.int(b.hand.length), r.pick(b.foes()).uid);
  },
  sensible(b, r) { // focuses the weakest enemy, blocks and heals when it matters, merges when cheap
    const foes = b.foes().slice().sort((x, y) => x.hp - y.hp);
    let incoming = 0;
    for (const e of foes) if (!e.stun) incoming += e.intent.k === 'atk' ? b.intentDamage(e) : e.intent.k === 'sweep' ? b.intentDamage(e) * b.team().length : 0;
    const shields = b.team().reduce((n, h) => n + h.shield, 0);
    const missing = b.team().reduce((n, h) => n + h.max - h.hp, 0);
    const low = Math.min(...b.team().map((h) => h.hp / h.max));
    const trapSoon = b.trap && b.trap.left === 1;
    const score = (c) => {
      const h = D.HEROES[c.hero], s = c.skill === 2 ? h.ult : h.skills[c.skill];
      const at = (x) => (Array.isArray(x) ? x[c.rank - 1] : x || 0);
      let v = at(s.dmg) * (s.target === 'enemies' ? foes.length : 1) + at(s.bleed) * 1.8;
      v += Math.min(at(s.shield) * b.team().length + at(s.selfShield), Math.max(0, incoming - shields)) * 0.9;
      if (trapSoon && s.shield && !shields) v += 20;
      v += Math.min(missing, at(s.heal) * (c.rank === 3 ? 3 : 1) + at(s.healAll) * 3) * (low < 0.5 ? 1.5 : 0.8);
      if (s.stunAll) v += incoming * 0.8;
      if (b.weaveWith(c.hero)) v *= 1.3;
      return v - (c.skill < 2 && c.rank === 1 ? 3 : 0);
    };
    let best = 0, bs = -1; b.hand.forEach((c, i) => { const v = score(c); if (v > bs) { bs = v; best = i; } });
    if (b.freeMove || (b.actions === 3 && bs < 26)) {
      for (let i = 0; i < b.hand.length; i++) for (let j = i + 2; j < b.hand.length; j++) {
        const x = b.hand[i], y = b.hand[j];
        if (x.skill < 2 && x.rank < 3 && x.hero === y.hero && x.skill === y.skill && x.rank === y.rank) return b.move(j, i + 1);
      }
    }
    b.play(best, foes[0].uid);
  },
};
function runOnce(seed, bot) {
  const run = Run.newRun(seed), r = new RNG(seed + 7); let turns = 0, fights = 0;
  for (let guard = 0; guard < 60; guard++) {
    JSON.parse(JSON.stringify(run));
    if (run.stage === 'map') Run.enter(run, r.pick(Run.choices(run)));
    else if (run.stage === 'battle') {
      const b = Run.makeBattle(run); b.start(); check(b); fights++;
      while (!b.over) {
        while (!b.over && b.actions > 0 && b.hand.length) { bot(b, r); check(b); }
        if (!b.over) b.endTurn(); check(b);
        assert(b.turn < 200, 'endless fight');
      }
      turns += b.turn; Run.finishBattle(run, b);
    } else if (run.stage === 'reward') { Run.take(run, r.pick(run.offer)); run.stage = 'map'; }
    else if (run.stage === 'rest') { Run.healAll(run, 0.35); run.stage = 'map'; }
    else if (run.stage === 'shop') { const o = run.shop.find((x) => x.price <= run.thread); if (o) { run.thread -= o.price; Run.take(run, o); } run.stage = 'map'; }
    else if (run.stage === 'event') { if (Run.chooseEvent(run, r.int(D.EVENTS[run.event].options.length)) === null) Run.chooseEvent(run, 2); }
    else return { won: run.stage === 'won', row: run.row, turns, fights };
  }
  throw new Error('run never ended');
}
for (const name of Object.keys(bots)) {
  const out = []; for (let i = 0; i < N; i++) out.push(runOnce(i * 7919 + 13, bots[name]));
  const died = Array(Run.ROWS).fill(0); out.filter((o) => !o.won).forEach((o) => died[o.row]++);
  const avg = (f) => (out.reduce((n, o) => n + f(o), 0) / N).toFixed(1);
  console.log(name.padEnd(9), 'wins', (out.filter((o) => o.won).length / N * 100).toFixed(1) + '%', '| avg turns', avg((o) => o.turns), '| avg fights', avg((o) => o.fights), '| deaths by room', died.join(' '));
}
