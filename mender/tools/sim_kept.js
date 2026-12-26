// Plays Daybreak Thieves' stages with simulated players. Usage: node tools/sim_kept.js [fights]
for (const f of ['data', 'kept/data', 'kept/story', 'battle', 'auto', 'game']) require('../js/' + f + '.js');
const { DATA: D, Game: G, Auto, RNG } = globalThis, assert = require('assert'), N = +process.argv[2] || 1000;
for (const st of G.LIST) for (const how of ['careful', 'random']) {
  let win = 0, turns = 0, hp = 0, three = 0; const steals = [];
  for (let s = 1; s <= N; s++) {
    const sv = G.newSave(); sv.seed = s * 7919; const b = G.battle(sv, st.id), r = new RNG(s); b.start(); let stole = 0;
    while (!b.over) {
      const a = how === 'random' ? (b.actions && b.hand.length ? { play: r.int(b.hand.length), target: r.pick(b.foes()).uid } : { end: true }) : Auto.choose(b); const ev = Auto.act(b, a); assert(ev, 'refused'); stole += ev.filter((e) => e.t === 'erase').length;
      if (!b.over && b.actions < 1 && !b.freeMove) b.endTurn(); assert(b.turn < 120, 'endless'); for (const u of [...b.heroes, ...b.enemies]) assert(u.hp >= 0 && u.shield >= 0 && Number.isInteger(u.hp));
    }
    if (b.over === 'win') { win++; turns += b.turn; hp += b.team().reduce((n, h) => n + h.hp / h.max, 0) / sv.team.length; if (b.turn <= st.turns) three++; } steals.push(stole);
  }
  console.log(st.id, how.padEnd(8), 'wins', (100 * win / N).toFixed(0) + '%', 'turns', (turns / win).toFixed(1), 'health left', (100 * hp / win).toFixed(0) + '%', '3 stars', (100 * three / N).toFixed(0) + '%', 'shields stolen', (steals.reduce((a, b) => a + b) / N).toFixed(1));
}
