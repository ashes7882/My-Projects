// Picks a sensible action. Used by the Auto button and by the balance simulator.
(function (g) {
  const D = g.DATA;
  function choose(b) {
    if (b.rope && !b.played.length) { const T = b.team(), worth = (h) => b.hand.filter((c) => c.hero === h.i).reduce((n, c) => n + (c.skill === 2 ? 9 : c.rank * c.rank), 0) + (b.rope.who === h.i ? b.rope.tired * 3 : 0) - (D.HEROES[h.i].id === 'bram' ? 2 : 0) + (h.hp < h.max * 0.35 ? 6 : 0), best = T.slice().sort((x, y) => worth(x) - worth(y))[0]; if (best && b.rope.who !== best.i && b.canHold(best.i) && (b.rope.who === null || b.rope.tired > 0)) return { hold: best.i }; }
    const foes = b.foes(), team = b.team();
    let coming = 0;
    for (const e of foes) if (!e.stun && e.intent) coming += !b.seen(e) ? 22 * b.scale.dmg /* cannot see it coming */ : e.intent.k === 'atk' ? (e.intent.target === 'ward' ? 0 : b.incoming(e, b.heroes[e.intent.target])) : e.intent.k === 'sweep' ? team.reduce((n, h) => n + b.incoming(e, h), 0) : 0;
    const shields = team.reduce((n, h) => n + h.shield, 0), missing = team.reduce((n, h) => n + h.max - h.hp, 0), low = Math.min(...team.map((h) => h.hp / h.max));
    const w = b.ward, worth = w ? (D.WARDS[w.kind].goal ? (w.lights < 5 ? 14 : 5) : w.lights < 5 ? 17 : 9) * b.growth : 0, hunts = (e) => (w && !e.stun && e.intent && (e.intent.target === 'ward' || e.intent.k === 'sweep') ? b.dims(e) : 0);
    const trapSoon = b.trap && b.trap.left === 1;
    const nice = (e) => e.polite && !e.stun, opener = (d) => (b.actions > 1 ? 17 * b.growth - d * 0.2 : 1); // somebody who steps aside for the first hit: use a small one
    const aim = (c, s) => { // the enemy this card does best against, leaning to ones it can finish
      let top = foes[0], best = -1;
      for (const e of foes) { const d = s.dmg * b.edge(b.heroes[c.hero], e) * (e.weak ? 1.3 : 1) * (b.seen(e) ? 1 : 0.7) * b.soft(e), v = nice(e) ? opener(d) : Math.min(d, e.hp + e.shield) + (d >= e.hp + e.shield ? 25 * b.growth + hunts(e) * worth : 0) - e.hp * 0.03; if (v > best) { best = v; top = e; } }
      return [top, best];
    };
    const score = (c) => {
      const s = b.stats(c); let v = 0, t = null; if (b.banned(c)) return [-1e9, null]; const dozes = b.call === c.hero && foes.some((e) => D.ENEMIES[e.kind].calls); if (dozes) return [s.dmg && foes.length < 2 ? -50 : 1, foes[0]]; /* somebody else has to wake them first */
      if (s.dmg) { if (s.all) v += foes.reduce((n, e) => n + (nice(e) ? (b.actions > 1 ? 10 * b.growth : 0) : Math.min(e.hp + e.shield, s.dmg * b.edge(b.heroes[c.hero], e) * b.soft(e))), 0); else { const [e, d] = aim(c, s), king = s.steal && foes.find((x) => x.shield && x.intent && x.intent.k === 'ban'); t = king || e; v += king ? d * 0.7 + 14 * b.growth : d; } }
      if (s.dmg) { const T = s.all ? foes : [t]; v += T.reduce((n, e) => n + (e && e.tag > 0 ? Math.min(e.hp, e.tagv) : 0), 0); if (s.tag) v += T.reduce((n, e) => n + (e && !(e.tag > 0) && e.hp > s.dmg ? s.tagv * (b.actions + 1.2) * 0.8 : 0), 0); } if (b.perched() && b.mark.hero === c.hero) v += foes.reduce((n, e) => n + (e.intent && e.intent.plain && !e.stun ? b.incoming(e, b.heroes[c.hero]) * 0.44 : 0), 0) + 6 * b.growth;
      if (s.dmg && b.shut) { const L = foes.find((x) => D.ENEMIES[x.kind].locks); if (L && (s.all || foes.length === 1 || t === L)) v += 8 * b.growth; else if (L && !s.all) { t = L; v += 5 * b.growth; } } // a hit on him opens a lock
      if (b.glare && s.dmg) { const T = s.all ? foes : [t]; if (T.some((e) => e && D.ENEMIES[e.kind].mirror)) { const ours = !b.glare.on || b.glare.on.side === 'hero'; v += (ours ? 1 : -1) * (30 * b.growth + 15 * b.scale.dmg) * (b.actions > 1 ? 0.45 : 1); } } // throw the light over to them, and then leave it there
      if (s.dmg && b.knows(c)) { const see = foes.filter((e) => D.ENEMIES[e.kind].seen); if (foes.length === see.length) v = 0; } if (s.dmg && b.wing) v += b.wing;
      if (s.shatter) v += foes.reduce((n, e) => n + Math.min(e.hp, e.bleed * s.shatter), 0); v += s.bleed * (s.all ? foes.length : 1) * 1.8 + (s.weaken && b.actions > 1 ? 8 * b.growth : 0);
      const hidden = foes.filter((e) => !b.seen(e)).length; if (hidden && b.actions > 1) v += (D.HEROES[c.hero].type === 'ember' || s.warm ? 7 * hidden : s.dmg ? 5 : 0) * b.growth;
      if (s.dull) v += coming * 0.12 + (w ? foes.filter((e) => hunts(e) && !e.dull).length * worth : 0); if (s.lights) v += Math.min(w.max - w.lights, s.lights) * worth + (w.lights + s.lights >= w.max ? (D.WARDS[w.kind].goal ? 500 : foes.length * 24 * b.growth) : 0); if (s.lift) v += Math.min(s.lift, b.hand.filter((k) => k.skill < 2 && k.rank < 3).length - 1) * 11 * b.growth;
      { const sharp = foes.find((x) => x.intent && x.intent.steady > 0 && !x.stun); if (sharp && s.dmg) { const d = s.dmg * b.edge(b.heroes[c.hero], sharp) * (sharp.weak ? 1.3 : 1), stop = (sharp.intent.loot && sharp.intent.k === 'guard' ? sharp.intent.v * 0.7 : sharp.intent.k === 'mend' ? Math.min(sharp.intent.v, sharp.max - sharp.hp + 20) * 1.1 : sharp.intent.target === undefined ? team.reduce((n, h) => n + b.incoming(sharp, h), 0) : b.incoming(sharp, b.heroes[sharp.intent.target])) * 0.9, gain = Math.min(1, d / sharp.intent.steady) * stop; if (s.all) v += gain; else if (d * b.actions * 0.9 >= sharp.intent.steady || t === sharp) { t = sharp; v = Math.min(d, sharp.hp + sharp.shield) + gain; } } } // spoil his aim
      if (s.dmg) { const ring = foes.find((x) => x.intent && x.intent.shards > 0 && !x.stun); if (ring && (s.all || t === ring || foes.length === 1)) v += team.reduce((n, h) => n + b.incoming(ring, h, ring.intent.each), 0) * 0.8 * (s.chain && foes.length > 1 ? 1 : 1); }
      if (s.swag && b.actions > 1) v += s.swag / 100 * 20 * b.growth; if (s.dmg && b.heroes[c.hero].swag) v += 1; // the card after it is the strong one
      if (s.under) { const L = b.down9(s.under), hit = (h) => foes.reduce((n, e) => n + (e.stun || !e.intent ? 0 : e.intent.k === 'sweep' || (e.intent.k === 'atk' && e.intent.target === h.i) ? b.incoming(e, h) : 0), 0); v += L.reduce((n, h) => n + hit(h) * (team.length > 1 ? 0.9 : 0.45) * (hit(h) >= h.hp + h.shield ? 1.8 : 1) + Math.min(s.dip, h.max - h.hp) * 0.8, L.length ? 0 : Math.min(s.dip, b.weakest().max - b.weakest().hp) * 0.8); }
      if (s.dmg && b.air) v += (s.all ? foes : [t]).filter((e) => e && e.hp + e.shield <= s.dmg * b.edge(b.heroes[c.hero], e)).length * (b.air.max - b.air.v) * 1.6 * b.growth; if (b.air && b.air.v < 1) v -= b.heroes[c.hero].max * 0.08 * (b.heroes[c.hero].hp < b.heroes[c.hero].max * 0.3 ? 1.6 : 0.8); // out of breath
      { const back = b.actions < 2 && foes.filter((e) => D.ENEMIES[e.kind].copies && !e.stun && !(s.dmg && (s.all || e === t) && e.hp + e.shield <= s.dmg * b.edge(b.heroes[c.hero], e))); if (back && back.length) for (const e of back) { const w9 = b.wouldSay(e, c); v -= w9.k === 'atk' ? b.incoming(e, b.weakest(), w9.v) * 0.9 : w9.k === 'sweep' ? team.reduce((n, h) => n + b.incoming(e, h, w9.v), 0) * 0.9 : w9.k === 'mend' ? Math.min(w9.v, e.max - e.hp) * 0.6 : w9.v * 0.5; } } // the last word of the turn: they will say it back
      if (b.tide && b.wet.includes(c)) v += (c.rank * 7 - 4) * b.growth; // before the sea has it
      if (s.pull) { const sunny = foes.find((x) => x.piece > 0); if (sunny) { t = sunny; v += Math.min(1, s.pull / sunny.piece) * Math.min(sunny.hp, 90 * b.growth); } }
      if (s.steal && t) v += t.shield * 1.4; if (s.erase) v += foes.reduce((n, e) => n + e.shield * 0.5 + e.power * 2, 0);
      if (s.might) v += b.might ? 0 : s.might * 0.8 * b.growth * (b.actions / 3 + 0.5);
      v += Math.min(s.shield * team.length + s.selfShield, Math.max(0, coming - shields)) * 0.9;
      if (trapSoon && s.shield && !shields) v += 20 * b.growth;
      v += Math.min(missing, s.heal + s.healAll * team.length) * (low < 0.5 ? 1.5 : 0.8);
      if (s.note) v += b.tone * s.note * 1.6 * (s.all ? foes.length : 1); if (s.ring) v += foes.reduce((n, e) => n + Math.min(e.hp, b.tone * (e.notes + s.note) * s.ring * b.edge(b.heroes[c.hero], e)), 0); if (s.seed && !s.bloom) v += t && t.hp > s.dmg * 2 + s.seed * 0.4 ? s.seed * 0.9 : 0; if (s.bloom) v += foes.reduce((n, e) => n + Math.min(e.hp, s.seed + e.seeds.reduce((m, x) => m + x.v, 0)), 0); if (s.ripe) v += foes.reduce((n, e) => n + e.seeds.reduce((m, x) => m + Math.min(e.hp, x.v) * (x.in < 2 ? 0.7 : 0.3), 0), 0); if (s.dmg && !s.all && t && t.tie > 0) v += foes.filter((e) => e !== t && e.tie > 0).length * s.dmg * b.share * 0.9; if (s.tie && !s.all && foes.length > 1) v += t && t.tie > 0 ? 2 * b.growth : s.dmg * 0.4 * b.actions; if (s.lone && foes.length < 2) v += s.dmg * (s.lone - 1); if (s.tug) v += foes.filter((e) => e.tie > 0 || s.tie).length * s.tug * 0.9;
      if (s.stunAll) v += coming * 0.8; if (s.freeze && t && !t.stun && t.intent) v += (t.intent.k === 'atk' && t.intent.target !== 'ward' ? b.incoming(t, b.heroes[t.intent.target]) : t.intent.k === 'sweep' ? team.reduce((n, h) => n + b.incoming(t, h), 0) : 0) * 0.8;
      if (s.chain && foes.length > 1) v += s.chain * 0.9; if (s.spark) v += team.filter((h) => h.i !== c.hero && h.charge < D.ULT_COST).length * s.spark * 6 * b.growth;
      if (s.warm) v += foes.filter((e) => e.crust).length * 16 * b.growth; if (s.warm) v += b.heroes.filter((h) => h.iced).reduce((n, h) => n + b.hand.filter((k) => k.hero === h.i).length, 0) * (b.actions > 1 ? 9 : 0) * b.growth; if (s.thaw) v += Math.min(missing, s.thaw * team.length) * 0.8; if (s.wrap) v += Math.min(Math.max(0, coming - shields), (s.heal + s.healAll * team.length) * s.wrap) * 0.8; if (s.again) v += 20 * b.growth; if (s.stunTop) v += coming * 0.5;
      if (b.weaveWith(c.hero)) v *= 1.3;
      return [v - (c.skill < 2 && c.rank === 1 ? 3 : 0), t];
    };
    let best = 0, bs = -1e9, target = foes[0]; b.hand.forEach((c, i) => { const [v, t] = score(c); if (v > bs) { bs = v; best = i; target = t || foes[0]; } });
    if (b.freeMove || (b.actions === 3 && bs < 26 * b.growth)) {
      for (let i = 0; i < b.hand.length; i++) for (let j = i + 2; j < b.hand.length; j++) {
        const x = b.hand[i], y = b.hand[j];
        if (x.skill < 2 && x.rank < 3 && x.hero === y.hero && x.skill === y.skill && x.rank === y.rank) return { move: [j, i + 1] };
      }
    }
    if (b.actions < 1 || !b.hand.length || bs <= -1e9 || (b.air && b.air.v < 1 && bs < 0)) return { end: true };
    return { play: best, target: target.uid };
  }
  const act = (b, a) => (a.hold !== undefined ? b.hold(a.hold) : a.move ? b.move(...a.move) : a.end ? b.endTurn() : b.play(a.play, a.target));
  g.Auto = { choose, act };
})(typeof window !== 'undefined' ? window : globalThis);
