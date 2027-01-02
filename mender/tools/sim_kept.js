// Plays Daybreak Thieves' stages with simulated players. Usage: node tools/sim_kept.js [fights] [stage]
for (const f of ['data', 'kept/data', 'kept/story', 'kept/tower', 'kept/tales', 'kept/tales-lastday', 'battle', 'auto', 'game']) require('../js/' + f + '.js');
const { DATA: D, Game: G, Auto, RNG } = globalThis, assert = require('assert'), N = +process.argv[2] || 1000;
const crew = process.argv[4] && process.argv[4].split(',').map(Number); // and who goes, and how many extra copies they have: node tools/sim_kept.js 300 2-4 0,2,3 5
const only = process.argv[3]; // one stage only: node tools/sim_kept.js 300 2-3
for (const st of G.LIST.filter((x) => !only || x.id === only)) for (const how of ['careful', 'random']) {
  let win = 0, turns = 0, hp = 0, three = 0, lit = 0, full = 0; const steals = [];
  for (let s = 1; s <= N; s++) {
    const sv = G.newSave(); sv.seed = s * 7919; for (const was of G.LIST.slice(0, G.LIST.indexOf(st))) { if (was.early) G.join(sv, was); const w = G.battle(sv, was.id); w.over = 'win'; w.turn = was.turns; G.finish(sv, was.id, false, w); } if (st.early) G.join(sv, st); if (crew) { for (const i of crew) if (!sv.heroes[i]) G.bring(sv, i); sv.team = [...crew]; } if (process.argv[5]) for (const i of sv.team) sv.heroes[i].bond = +process.argv[5]; if (s === 1 && how === 'careful') console.log(st.id, 'team power', G.teamPower(sv), 'suggested', G.recommended(st)); const b = G.battle(sv, st.id), r = new RNG(s); b.start(); let stole = 0;
    while (!b.over) {
      const a = how === 'random' ? (() => { const may = b.hand.map((c, i) => i).filter((i) => !b.banned(b.hand[i])); return b.actions && may.length ? { play: r.pick(may), target: r.pick(b.foes()).uid } : { end: true }; })() : Auto.choose(b); const ev = Auto.act(b, a); assert(ev, 'refused'); stole += ev.filter((e) => e.t === 'erase').length; full += ev.filter((e) => e.t === 'blaze').length;
      if (!b.over && b.actions < 1 && !b.freeMove) b.endTurn(); assert(b.turn < 120, 'endless'); for (const u of [...b.heroes, ...b.enemies]) assert(u.hp >= 0 && u.shield >= 0 && Number.isInteger(u.hp));
    }
    if (b.over === 'win') { win++; if (b.ward) lit += b.ward.lights; turns += b.turn; hp += b.team().reduce((n, h) => n + h.hp / h.max, 0) / sv.team.length; if (b.turn <= st.turns) three++; } steals.push(stole);
  }
  console.log(st.id, how.padEnd(8), 'wins', (100 * win / N).toFixed(0) + '%', 'turns', (turns / win).toFixed(1), 'health left', (100 * hp / win).toFixed(0) + '%', '3 stars', (100 * three / N).toFixed(0) + '%', 'shields stolen', (steals.reduce((a, b) => a + b) / N).toFixed(1), st.ward ? 'lights left ' + (lit / win).toFixed(1) + ', all twelve lit ' + (full / N).toFixed(1) + ' times' : '');
}
