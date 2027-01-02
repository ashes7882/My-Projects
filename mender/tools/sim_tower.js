// How the floors of the tower go for a team of exactly the suggested power. node tools/sim_tower.js [fights] [first floor] [last floor] [power, against the suggested one]
for (const f of ['data', 'kept/data', 'kept/story', 'kept/tower', 'kept/tales', 'battle', 'auto', 'game']) require('../js/' + f + '.js');
const { DATA: D, Game: G, Auto } = globalThis, N = +process.argv[2] || 24, A = +process.argv[3] || 1, Z = +process.argv[4] || G.FLOORS.length, M = +process.argv[5] || 1, TEAMS = [[0, 2, 3], [0, 6, 4], [1, 2, 6], [5, 3, 4], [0, 1, 5], [4, 2, 5]];
function party(ids, want) { // levels first, and whatever is missing as gear would give it
  const at = (lv) => { const sv = G.newSave(); for (const i of ids) if (!sv.heroes[i]) G.bring(sv, i); sv.team = [...ids]; for (const h of Object.values(sv.heroes)) { h.lv = lv; h.asc = Math.min(4, Math.max(0, Math.ceil(lv / 10) - 1)); h.skill = [1, 1, 1].map(() => Math.min(6, 1 + Math.floor(lv / 9))); } return sv; };
  let lv = 1; while (lv < 50 && G.teamPower(at(lv + 1)) <= want) lv++; const sv = at(lv), more = want / G.teamPower(sv); return { sv, team: ids.map((i) => { const s = G.stats(sv, i); return { i, ...s, max: Math.round(s.max * more), atk: Math.round(s.atk * more), def: Math.round(s.def * (1 + (more - 1) * 0.6)), skill: sv.heroes[i].skill, bond: 0 }; }) };
}
if (require.main === module) for (let n = A; n <= Z; n++) {
  const st = G.floor('u:' + n), want = G.recommended(st) * M; let w = 0, t = 0, hp = 0; for (let s = 1; s <= N; s++) { const p = party(TEAMS[s % TEAMS.length], want), b = G.battle(p.sv, st.id); const k = G.battle(p.sv, st.id); void k; const f = new Battle({ team: p.team, waves: st.waves, scale: b.scale, trap: !!st.trap, beam: !!st.beam, mirrors: !!st.mirrors, dark: st.dark, rng: new RNG(s * 7919 + n) }); f.start(); let m = 0; while (!f.over && f.turn < 60 && m++ < 900) { Auto.act(f, Auto.choose(f)); if (!f.over && f.actions < 1 && !f.freeMove) f.endTurn(); } if (f.over === 'win') { w++; t += f.turn; hp += f.team().reduce((a, h) => a + h.hp / h.max, 0) / 3; } }
  console.log(String(n).padStart(2) + ' ' + st.waves.map((x) => x.join('+')).join(' | ').padEnd(64) + ' power ' + Math.round(want) + ' k ' + st.k.toFixed(1) + '  wins ' + Math.round(100 * w / N) + '% in ' + (t / Math.max(1, w)).toFixed(1) + ' turns, ' + Math.round(100 * hp / Math.max(1, w)) + '% health');
}
module.exports = { party, TEAMS };
