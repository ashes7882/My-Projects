// Battle rules. No drawing in here: every action returns a list of events for
// the screen to animate, so the same code runs in the browser and in tests.
(function (g) {
  const D = g.DATA;

  class RNG { // small seeded generator whose state can be saved
    constructor(s) { this.s = s >>> 0; }
    next() {
      this.s = (this.s + 0x6d2b79f5) >>> 0;
      let t = this.s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    }
    int(n) { return Math.floor(this.next() * n); }
    pick(a) { return a[this.int(a.length)]; }
    shuffle(a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = this.int(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  }

  class Battle {
    // team: [{ i, hp, max, atk, def, skill: [level, level, level] }]. waves: lists of enemy kinds, fought in order.
    // ward: somebody the heroes look after, who has lights instead of health. The fight is lost when the last one goes out.
    constructor({ team, waves, scale = { hp: 1, dmg: 1 }, trap = false, beam = false, bird = false, mirrors = false, tide = false, deck = false, air = 0, palm = 0, rope = 0, deep = false, dark = false, sets = [], ward = null, cards = 3, rng }) {
      this.cards = cards; // in a backstory, somebody may not have found out yet what they can do: 1 the first skill, 2 both, 3 the ultimate as well
      this.rng = rng; this.sets = new Set(sets); this.scale = scale; this.dark = dark; this.waves = waves; this.wave = 0;
      this.uid = 1; this.turn = 0; this.over = null; this.hand = []; this.ev = []; this.might = null; this.proof = 0; this.ban = null; this.mark = null; this.beam = beam ? -1 : null; this.bird = bird ? { held: 0 } : null; this.glare = mirrors ? { on: null } : null; this.tide = tide ? 2 : 0; this.deck = deck ? 0 : null; this.air = air ? { v: air, max: air, back: 4 } : null; this.palm = palm; this.rope = rope ? { who: null, saved: 0, goal: rope, tired: 0 } : null; this.deep = deep; this.call = null; this.shown = new Set(); this.wing = 0; this.folded = []; this.last = 0; this.fallen = 0; this.enemyPhase = false;
      this.heroes = D.HEROES.map((_, i) => { // heroes left at home stay in the list, marked out
        const p = team.find((t) => t.i === i);
        return p ? { side: 'hero', i, hp: p.max, max: p.max, atk: p.atk, def: p.def, skill: p.skill || [1, 1, 1], bond: p.bond || 0, alive: true, luck: p.luck || 0, spirit: p.spirit || 0, sets: p.sets || {}, shield: 0, charge: Math.min(D.ULT_COST - 1, (this.sets.has('bobbin') ? 2 : (p.sets || {}).bobbin || 0) + this.bonds(i, p.bond).reduce((n, x) => n + (x.start || 0), 0)), taunt: false, quick: 0, iced: false }
          : { side: 'hero', i, hp: 0, max: 1, atk: 0, def: 100, skill: [1, 1, 1], alive: false, out: true, shield: 0, charge: 0, taunt: false, bond: 0, quick: 0, iced: false };
      });
      this.size = team.length; this.growth = team.reduce((n, t) => n + t.atk, 0) / team.length / 100;
      this.ward = ward ? { side: 'ward', kind: ward, lights: D.WARDS[ward].lights, max: D.WARDS[ward].max, alive: true } : null;
      for (const h of this.team()) if (this.wears(h, 'quilt')) h.shield = Math.round(14 * this.wears(h, 'quilt') * h.def / 100);
      this.enemies = waves[0].map((k) => this.spawn(k));
      this.trap = trap ? { every: 3, left: 3, dmg: Math.round(20 * scale.dmg) } : null;
    }
    has(p) { return this.sets.has(p) || (!!this.heroes && this.heroes.some((h) => h.alive && h.sets && h.sets[p])); } // somebody in the team is wearing it
    wears(h, p) { return this.sets.has(p) ? 1 : (h.sets && h.sets[p]) || 0; } // how many times over this one is
    // ---------- what makes each hero different ----------
    bonds(i, n) { return (D.HEROES[i].bonds || []).slice(0, n || 0); } // every extra copy of a hero adds one
    kit(h, flag) { return h.alive && this.bonds(h.i, h.bond).some((x) => x.flag === flag); }
    passive(key) { const h = this.team().find((x) => (D.HEROES[x.i].passive || {}).key === key); return h ? { h, v: D.HEROES[h.i].passive.at[h.bond] } : null; } // and strengthens the passive
    spent(h, key, o) { this.emit('passive', { hero: h.i, key, name: D.HEROES[h.i].passive.name, ...o }); }
    emit(t, o) { this.ev.push(Object.assign({ t }, o)); }
    flush() { const e = this.ev; this.ev = []; return e; }
    foes() { return this.enemies.filter((e) => e.alive); }
    team() { return this.heroes.filter((h) => h.alive); }

    spawn(kind) {
      const d = D.ENEMIES[kind], hp = Math.round(d.hp * this.scale.hp);
      return { side: 'enemy', uid: this.uid++, kind, hp, max: hp, shield: d.crown ? Math.max(1, Math.round(d.crown * this.scale.dmg)) : 0, bleed: 0, weak: 0, dull: 0, lit: this.dark && this.has('wick') ? 2 : 0, stun: false, power: 0,
        crust: d.crust || 0, notes: 0, seeds: [], tie: 0, side8: 0, polite: false, step: d.lids ? this.uid % 2 : d.boss || d.elite || d.opens ? 0 : this.rng.int(d.moves.length), alive: true, intent: null, enraged: false, heard: 0 };
    }
    // In the dark, an enemy hides its plans and takes less damage until something lights it up.
    seen(e) { return !this.dark || e.lit > 0; }
    light(list) { if (!this.dark || !list.length) return; for (const e of list) e.lit = 2; this.emit('light', { uids: list.map((e) => e.uid) }); }
    typeOf(u) { if (u.side === 'hero') return D.HEROES[u.i].type; const d = D.ENEMIES[u.kind]; return d.cross ? d.cross[u.side8 || 0] : (u.enraged && d.angryType) || d.type; } // cross: somebody who changes sides every turn
    edge(from, to) { // how one type fares against another
      const a = this.typeOf(from), b = this.typeOf(to), two = from.side === 'hero' && (D.HEROES[from.i].passive || {}).key === 'edges'; if (two && ['star', 'moon'].some((k) => D.TYPES[k].beats === b)) return D.STRONG * (1 + D.HEROES[from.i].passive.at[from.bond || 0] / 100); if (two) return 1; // Iva has two sides, and shows whichever is better
      return D.TYPES[a].beats === b ? D.STRONG : D.TYPES[b].beats === a ? D.WEAK : 1;
    }

    // Mother Dusk's cubs stand in front of her: while one is there, she takes half damage. Once the sun breaks out of her, nobody can stand that close.
    brittle(e) { return e.stun && e.frozen && this.team().some((h) => this.kit(h, 'brittle')) ? 1.3 : 1; }
    open(e) { return !e.intent || e.intent.k !== 'shut'; } // a window has to be open to see who it is hitting
    soft(e) { return D.ENEMIES[e.kind].lids ? (this.open(e) ? 1.25 : 0.25) : e.crust ? 0.6 : D.ENEMIES[e.kind].packed && !e.enraged && this.foes().length > 1 ? 0.5 : 1; }

    // ---------- turn flow ----------
    start() { this.beginTurn(true); return this.flush(); }

    beginTurn(first) {
      this.enemyPhase = false; if (this.might && --this.might.turns <= 0) { this.might = null; this.emit('might', { v: 0 }); } if (this.proof) this.proof--;
      this.turn++; if (this.deck !== null) { this.deck = this.turn % 2 ? 1 : -1; this.emit('deck', { v: this.deck }); } for (const h of this.heroes) if (h.under) { h.under = false; this.emit('up', { hero: h.i }); } this.actions = D.ACTIONS; this.played = []; this.shown.clear(); this.freeMove = this.has('loose'); this.refunded = false;
      const keep = {}, winter = !first && this.team().some((h) => this.kit(h, 'winter')); if (!first) for (const h of this.heroes) { h.shield = winter && h.alive ? Math.floor(h.shield / 2) : 0; if (h.shield) keep[h.i] = h.shield; h.taunt = false; h.twiced = false; }
      if (!first) for (const e of this.foes()) if (D.ENEMIES[e.kind].cross && e.intent) { e.side8 = 1 - (e.side8 || 0); this.emit('cross', { uid: e.uid, type: this.typeOf(e) }); }
      if (!first) this.unfold(); this.sweepLight(); this.find(); for (const e of this.foes()) this.plan(e);
      this.emit('turn', { n: this.turn, keep });
      if (!first && this.ward && this.ward.alive && D.WARDS[this.ward.kind].burns) { this.emit('burns', {}); this.putOut(D.WARDS[this.ward.kind].burns); } // a fire has to be fed
      if (!first && this.ward) { const h = this.weakest(); if (h && h.hp < h.max) { this.emit('share', {}); this.heal(h, Math.round(this.ward.lights * (12 / this.ward.max) * 0.6 * this.growth)); } } // it shares what light it has
      if (!first) for (const h of this.team()) if (this.wears(h, 'soup') && h.hp < h.max) this.heal(h, Math.round(h.max * 0.07));
      if (!first) { const p = this.passive('hearth'), h = this.weakest(); if (p && h && h.hp < h.max) { this.spent(p.h, 'hearth', { who: h.i }); this.heal(h, Math.max(1, Math.round(p.h.max * p.v / 100))); } } // Bram looks after whoever needs it most
      this.draw(); this.lockUp(); this.pickPocket(); this.callOut(); this.topUp();
      this.checkOver(); // Double Knot can win the fight during the draw
    }

    // The light in the wall goes from mirror to mirror, and it always rests on somebody. Every card that hits a mirror throws it over to the other side: onto the strongest of them, or onto whoever hit it. At the end of the turn it burns whoever it is on. shade: a small fox has sat down in it, and on our side it is half as bad
    flip(h) { const was = this.glare.on, foe = this.foes().sort((a, b) => b.hp - a.hp)[0]; this.shine(!was || was.side === 'hero' ? foe || 'next' : h.alive ? h : this.team()[0]); }
    shine(u) { if (u === 'next') { this.glare.on = null; this.glare.next = 1; return; } if (!u || this.glare.on === u) return; this.glare.on = u; this.emit('glare', this.ref(u)); }
    find() { if (!this.glare) return; const g9 = this.glare, u = g9.on; if (u && u.alive) return; const ours = !g9.next && (!u || u.side === 'hero'); g9.next = 0; this.shine(ours ? this.team()[0] : this.foes().sort((a, b) => b.hp - a.hp)[0] || this.team()[0]); } // whoever it was on has gone
    get burn() { const u = this.glare && this.glare.on; return !u ? 0 : u.side === 'hero' ? Math.max(1, Math.round(21 * this.scale.dmg * (this.glare.shade ? 0.5 : 1))) : Math.max(1, Math.round(30 * this.growth)); }
    scorch() { this.find(); const u = this.glare && this.glare.on; if (!u) return; this.emit('scorch', this.ref(u)); this.hurt(u, this.burn, { kind: 'glare', pierce: u.side === 'enemy' }); }
    // Commander Rook: he has seen that one before. The same card, a second time in one turn, does nothing to him at all
    knows(c) { return c.skill < 2 && this.shown.has(c.hero * 2 + c.skill) && this.foes().some((e) => D.ENEMIES[e.kind].seen); }
    // An Oathbound rises again, once, if anybody is left standing when the turn ends.
    unfold() { for (const f of this.folded.splice(0)) { if (!this.foes().length || this.foes().length >= 3) continue; const n = this.spawn(f.kind); n.hp = Math.ceil(n.max / 2); n.up = true; this.enemies.push(n); this.emit('spawn', { uid: n.uid, up: true, from: f.uid }); } }
    // A wild falcon, on nobody's arm. At the end of every turn it comes down on whoever was hit last, unless somebody has it in a net.
    stoop() { if (!this.bird || this.bird.held || !this.foes().length) return; const e = this.foes().find((x) => x.uid === this.last) || this.foes().sort((x, y) => x.hp - y.hp)[0], ty = this.typeOf(e), k = D.TYPES.sun.beats === ty ? D.STRONG : D.TYPES[ty].beats === 'sun' ? D.WEAK : 1; this.emit('stoop', { uid: e.uid }); this.hurt(e, Math.max(1, Math.round(17 * this.growth * k * this.soft(e))), { kind: 'falcon', edge: k > 1 ? 1 : k < 1 ? -1 : 0 }); }
    // The light from the tower: it rests on one hero every turn, and moves along the line. Everybody goes for whoever it is on, and whoever it is on has nothing left to hide.
    sweepLight() { if (this.beam === null) return; const T = this.team().map((h) => h.i); if (!T.length) return; const next = T.find((i) => i > this.beam); this.beam = next === undefined ? T[0] : next; this.emit('beam', { hero: this.beam }); }
    nextLight() { const T = this.team().map((h) => h.i), n = T.find((i) => i > this.beam); return n === undefined ? T[0] : n; }
    perched() { const e = this.mark && this.enemies.find((x) => x.uid === this.mark.by); return !!e && !!D.ENEMIES[e.kind].perch; } // it is the falcon that is sitting on somebody, and not a hunter taking aim
    plan(e) {
      const list = this.moveList(e);
      let m = list[e.step % list.length]; e.step++; e.polite = !!D.ENEMIES[e.kind].manners && !e.stun; // after you
      if ((m.k === 'summon' && this.foes().length >= 3) || (m.k === 'net' && (!this.bird || this.bird.held))) { const a = D.ENEMIES[e.kind].moves.find((x) => x.k === 'atk'); m = { ...a, v: Math.round(a.v * 0.76) }; }
      if (m.per) m = { ...m, per: Math.round(m.per * this.scale.dmg) };
      e.intent = { name: m.name, k: m.k, v: this.moveValue(e, m) }; e.heard = 0; if (m.per) e.intent.per = m.per; if (m.echo) e.intent.echo = m.echo; // an echo grows with the hardest blow it takes before its turn
      const at = this.mark && this.heroes[this.mark.hero]; if (m.aimed && at && at.alive) { e.intent.target = at.i; e.intent.steady = e.intent.need = Math.max(1, Math.round(m.steady * this.growth)); return; } // hit him hard enough before he fires, and he misses
      if (m.dives && at && at.alive) { e.intent.target = at.i; e.intent.plain = e.intent.v; e.intent.v = Math.round(e.intent.v * m.dives); return; } // the spear goes where the falcon is
      if (m.film) e.intent.film = m.film; if (m.chill) e.intent.chill = m.chill; if (m.shards) { e.intent.each = this.moveValue(e, m); e.intent.shards = e.intent.of = m.shards; e.intent.v = e.intent.each * m.shards; } if (m.steady && !m.aimed) e.intent.steady = e.intent.need = Math.max(1, Math.round(m.steady * this.growth)); // a wind-up that can be knocked out of somebody
      if (m.self) e.intent.self = Math.max(1, Math.round(m.self * this.scale.dmg)); if (m.dim) e.intent.dim = m.dim; if (m.k === 'atk') e.intent.target = this.beam !== null && this.heroes[this.beam].alive ? this.beam : this.ward && (m.hunt || this.rng.next() < 0.3) ? 'ward' : this.mark && this.heroes[this.mark.hero].alive && D.ENEMIES[e.kind].bursts ? this.mark.hero : this.rng.pick(this.team()).i; // the hounds go where he is looking
    }
    moveList(e) { const d = D.ENEMIES[e.kind]; return e.enraged ? d.enraged : d.moves; }
    moveValue(e, m) { return m.k === 'numb' ? m.v : m.k === 'mend' ? Math.max(1, Math.round(m.v * this.scale.hp)) : ['atk', 'sweep', 'note', 'guard', 'rally'].includes(m.k) ? Math.max(1, Math.round(m.v * this.scale.dmg)) : m.v; }
    dims(e) { return Math.max(0, (e.intent.dim || 1) - (e.dull ? 1 : 0)); } // how many lights its move would put out; a beast that is looking at fireflies forgets one
    incoming(e, h, v = e.intent.v) { return Math.max(1, Math.round((v + ((e.intent || {}).per || 0) * this.shut + e.power) * this.edge(e, h) * (e.dull ? 0.75 : 1) * 200 / (100 + h.def) * (this.passive('thick') ? 1 - this.passive('thick').v / 100 : 1) * (this.passive('watch') && this.passive('watch').h !== h ? 1 - this.passive('watch').v / 100 : 1) * (this.might && this.team().some((x) => this.kit(x, 'temper')) ? 0.88 : 1) * (this.deck < 0 ? 1.33 : 1))); }

    get handSize() { return this.palm ? this.palm + (this.has('pockets') ? 1 : 0) : this.cards < 2 ? 3 : Math.max(D.HAND_MIN || 0, 1 + 2 * this.size) + (this.has('pockets') ? 1 : 0) - (this.deep ? this.wave : 0); } // deep: every wave is further down, and you can hold one card less

    draw() {
      const kinds = [];
      for (const h of this.team()) for (const k of [0, 1]) if (k < this.cards) kinds.push([h.i, k]);
      let guard = 60;
      while (kinds.length && guard-- && this.hand.filter((c) => c.skill < 2).length < this.handSize) {
        const [hero, skill] = this.rng.pick(kinds);
        const c = { uid: this.uid++, hero, skill, rank: 1 };
        this.hand.push(c); this.emit('draw', { card: c.uid, snap: this.snap() });
        this.settle();
      }
      this.grantUlts();
    }
    // Never actions without cards: while there are actions left, there are at least as many cards that can be played. Locked, forbidden and frozen ones do not count.
    topUp() {
      const ready = () => this.hand.filter((c) => !this.banned(c)).length, kinds = []; if (this.over || this.actions < 1 || ready() >= this.actions) return;
      for (const h of this.team()) for (const skill of [0, 1]) if (skill < this.cards && !this.banned({ hero: h.i, skill })) kinds.push([h.i, skill]);
      for (let guard = 40; kinds.length && guard && ready() < this.actions; guard--) { const [hero, skill] = this.rng.pick(kinds), c = { uid: this.uid++, hero, skill, rank: 1 }; this.hand.push(c); this.emit('draw', { card: c.uid, more: true, snap: this.snap() }); this.settle(); }
      this.grantUlts();
    }
    snap() { return this.hand.map((c) => ({ ...c })); }

    // Merge any two identical neighbours until none are left.
    settle() {
      for (let i = 0; i < this.hand.length - 1;) {
        const a = this.hand[i], b = this.hand[i + 1];
        if (a.skill < 2 && a.hero === b.hero && a.skill === b.skill && a.rank === b.rank && a.rank < 3) {
          const lock = a.locked || b.locked; a.locked = 0; a.rank++; this.hand.splice(i + 1, 1);
          this.emit('merge', { card: a.uid, eaten: b.uid, rank: a.rank, lock, snap: this.snap() });
          this.charge(a.hero, 1);
          if (this.has('knot') && this.foes().length) this.hurt(this.rng.pick(this.foes()), Math.round(7 * this.growth));
          i = 0;
        } else i++;
      }
    }
    charge(i, n) {
      const h = this.heroes[i];
      if (!h.alive || this.cards < 3) return;
      h.charge = Math.min(D.ULT_COST, h.charge + n); this.emit('charge', { hero: i, v: h.charge });
    }
    grantUlts() {
      for (const h of this.team()) {
        if (h.charge >= D.ULT_COST && !this.hand.some((c) => c.hero === h.i && c.skill === 2)) {
          const c = { uid: this.uid++, hero: h.i, skill: 2, rank: 1 };
          this.hand.push(c); this.emit('draw', { card: c.uid, ult: true, snap: this.snap() });
        }
      }
    }

    // ---------- Lark, Rowan and Marisol ----------
    mark9(e) { this.emit('status', { uid: e.uid, bleed: e.bleed, notes: e.notes, seeds: e.seeds.length, soon: e.seeds.length ? Math.min(...e.seeds.map((x) => x.in)) : 0, tie: e.tie }); }
    // Lark's notes: each of them sounds again when the turn ends, and then half of them have died away. times: how often they sound
    get tone() { const i = D.HEROES.findIndex((d) => (d.passive || {}).key === 'ringing'), h = this.heroes[i]; return !h || h.out ? 0 : Math.max(1, Math.round(h.atk * D.HEROES[i].passive.at[h.bond] / 100)); }
    ring(h, times = 1) { for (const e of this.foes()) { if (!e.notes || !e.alive) continue; const k = this.edge(h, e); this.emit('ring', { uid: e.uid, n: e.notes, times }); this.hurt(e, Math.max(1, Math.round(this.tone * e.notes * times * k * this.soft(e))), { kind: 'note', edge: k > 1 ? 1 : k < 1 ? -1 : 0 }); } }
    fade(h) { for (const e of this.foes()) if (e.notes) { e.notes = this.kit(h, 'echoes') ? e.notes - 1 : Math.floor(e.notes / 2); this.mark9(e); } }
    // Rowan's seeds: two turns in the ground, and then they flower. It hurts whoever they grew in, and everybody on our side feels better for it
    plant(e, v) { e.seeds.push({ v, in: 2 }); this.emit('plant', { uid: e.uid }); this.mark9(e); }
    grow(all) { // every seed a turn older; all: every one of them, now
      const i = D.HEROES.findIndex((d) => (d.passive || {}).key === 'flower'), h = this.heroes[i]; if (!h) return;
      for (const e of this.foes()) { if (!e.seeds.length || !e.alive) continue; for (const x of e.seeds) x.in = all ? 0 : x.in - 1; const ripe = e.seeds.filter((x) => x.in <= 0); e.seeds = e.seeds.filter((x) => x.in > 0); if (!ripe.length) { this.mark9(e); continue; } const k = this.edge(h, e), v = ripe.reduce((n, x) => n + x.v, 0); this.emit('flower', { uid: e.uid, n: ripe.length }); this.hurt(e, Math.max(1, Math.round(v * k * this.soft(e))), { kind: 'flower', edge: k > 1 ? 1 : k < 1 ? -1 : 0 }); if (e.alive) this.mark9(e); if (h.alive) { const n = Math.max(1, Math.round(h.atk * D.HEROES[i].passive.at[h.bond] / 100 * ripe.length)); this.spent(h, 'flower', { n }); for (const a of this.team()) if (a.hp < a.max) this.heal(a, n); } }
    }
    // Marisol's thread: whatever a card does to one of them, the others who are tied feel a part of it
    knot(list, turns) { const L = list.filter((e) => e && e.alive); if (L.length < 2) return; for (const e of L) e.tie = Math.max(e.tie, turns); this.emit('tie', { uids: L.map((e) => e.uid) }); for (const e of L) this.mark9(e); }
    get share() { return this.team().some((h) => this.kit(h, 'tight')) ? 0.6 : 0.4; }
    tug(h, from, n) { for (const x of this.foes()) { if (x === from || !(x.tie > 0) || !x.alive) continue; const k = this.edge(h, x); this.emit('tug', { from: from ? from.uid : 0, hero: from ? undefined : h.i, uid: x.uid }); this.hurt(x, Math.max(1, Math.round(n * k * this.soft(x))), { kind: 'thread', edge: k > 1 ? 1 : k < 1 ? -1 : 0 }); } }

    // ---------- chapter 5, the sea ----------
    // The tide: when your turn ends, it takes the two cards nearest to the water (on the left). Ultimates are too heavy for it.
    get wet() { return this.tide ? this.hand.filter((c) => c.skill < 2).slice(0, this.tide) : []; }
    ebb() { const W = this.wet; if (!W.length) return; this.hand = this.hand.filter((c) => !W.includes(c)); this.emit('tide', { cards: W.map((c) => c.uid), snap: this.snap() }); this.settle(); }
    // Ruan, as long as he is not on your side: he takes your best card, and plays it himself. Hit him hard enough before your turn ends, and he drops it. What he does with it depends on the card.
    pickPocket() {
      for (const e of this.foes()) { if (!e.intent || e.intent.k !== 'loot') continue; const d = D.ENEMIES[e.kind], L = this.hand.filter((c) => c.skill < 2 && !this.banned(c)); if (L.length < 4) { const m = d.moves.find((x) => x.k === 'atk'); e.intent = { name: m.name, k: 'atk', v: this.moveValue(e, m), target: this.rng.pick(this.team()).i }; continue; }
        const top = Math.max(...L.map((c) => c.rank)), c = this.rng.pick(L.filter((x) => x.rank === top)), s = D.HEROES[c.hero].skills[c.skill], k = s.heal || s.under ? 'mend' : s.shield ? 'guard' : s.target === 'enemies' ? 'sweep' : 'atk', v = d.uses[k][c.rank - 1]; this.hand = this.hand.filter((x) => x !== c); e.loot = c;
        e.intent = { name: s.name, k, v: this.moveValue(e, { k, v }), loot: c.rank }; if (k === 'atk') e.intent.target = this.rng.pick(this.team()).i; e.intent.steady = e.intent.need = Math.max(1, Math.round(d.grip * this.growth)); this.emit('loot', { uid: e.uid, card: c.uid, hero: c.hero, skill: c.skill, rank: c.rank, snap: this.snap() }); this.settle(); }
    }
    letGo(e) { const c = e.loot; if (!c) return; e.loot = null; if (!this.heroes[c.hero].alive) return; this.hand.push(c); this.emit('dropped', { uid: e.uid, card: c.uid, snap: this.snap() }); }
    // Ruan, once he is: he takes somebody under with him, and nothing can hit them until your next turn. On their own, they still feel half of it
    down9(n) { const room = n - this.team().filter((x) => x.under).length, L = this.team().filter((x) => !x.under).sort((a, b) => a.hp / a.max - b.hp / b.max); return L.slice(0, Math.max(0, room)); } // there is only so much room down there
    dive(h, n) { const L = this.down9(n); for (const a of L) { a.under = true; this.emit('under', { hero: a.i, by: h.i }); } return L; }

    // The Echoes: they say back whatever they heard last. Your last card of the turn is what they do when it ends, as strong as the card was.
    sayKind(c) { const s = c.skill === 2 ? D.HEROES[c.hero].ult : D.HEROES[c.hero].skills[c.skill]; return s.dmg ? (s.target === 'enemies' ? 'sweep' : 'atk') : s.heal || s.healAll || s.under ? 'mend' : 'guard'; }
    wouldSay(e, c) { const k = this.sayKind(c), r = c.skill === 2 ? 3 : c.rank; return { k, v: this.moveValue(e, { k, v: D.ENEMIES[e.kind].copies[k][r - 1] }) }; }
    repeat(c) { for (const e of this.foes()) { if (!D.ENEMIES[e.kind].copies) continue; const s = c.skill === 2 ? D.HEROES[c.hero].ult : D.HEROES[c.hero].skills[c.skill]; e.intent = { name: s.name, ...this.wouldSay(e, c), said: 1 }; if (e.intent.k === 'atk') e.intent.target = this.rng.pick(this.team()).i; this.emit('copy', { uid: e.uid, k: e.intent.k }); } }
    // Under water: every card costs a breath, and whoever you beat gives four back. With none left, a card hurts whoever plays it, but it never kills them
    breathe(h) { const a = this.air; if (!a) return; if (a.v > 0) { a.v--; return this.emit('air', { v: a.v, n: -1 }); } const n = Math.min(h.hp - 1, Math.max(1, Math.round(h.max * 0.08))); this.emit('choke', { hero: h.i }); if (n > 0) this.hurt(h, n, { kind: 'choke', pierce: true }); }
    gasp(n) { const a = this.air; if (!a || a.v >= a.max) return; const was = a.v; a.v = Math.min(a.max, a.v + n); this.emit('air', { v: a.v, n: a.v - was }); }

    // The bridge has been torn, and somebody has to hold the rope. Whoever does that cannot play cards. At the end of every turn people get across, and when all of them are over, the fight is won. From the second turn in a row it hurts.
    canHold(i) { const h = this.heroes[i]; return !!this.rope && !this.over && h.alive && this.rope.who !== i && !this.played.includes(i) && this.team().length > 1; }
    hold(i) { if (!this.canHold(i)) return null; this.rope.who = i; this.rope.tired = 0; this.emit('hold', { hero: i }); this.topUp(); return this.flush(); }
    pullOver() { const r = this.rope, h = r && r.who !== null && this.heroes[r.who]; if (!h || !h.alive) return; const n = Math.min(r.goal - r.saved, D.HEROES[h.i].id === 'bram' ? 6 : 4); r.saved += n; r.tired++; this.emit('across', { hero: h.i, n, v: r.saved }); if (r.saved >= r.goal) { this.done = true; return; } if (r.tired > 1) { const d = Math.min(h.hp - 1, Math.max(1, Math.round(h.max * 0.06 * (r.tired - 1)))); if (d > 0) this.hurt(h, d, { kind: 'rope', pierce: true }); } }
    // The three Choristers: one of them alone is only a noise. When all three hold their note until the end of your turn, it is a chord, and it hits everybody. Hit one of them hard enough, and the note breaks.
    chord(e) { const C = this.foes().filter((x) => D.ENEMIES[x.kind].choir); this.sung = (this.sung || 0) + 1; this.emit('note9', { uid: e.uid, n: this.sung }); if (C[C.length - 1] !== e) return; const all = this.sung >= 3; this.sung = 0; if (!all) return this.emit('chord', { broken: 1 }); this.emit('chord', { uids: C.map((x) => x.uid) }); for (const h of this.team()) this.hurt(h, this.incoming(e, h)); }
    // The Listener calls one of you by name, in a voice they know. That one cannot hurt it, until somebody else has played a card and shaken them awake.
    callOut() { const e = this.foes().find((x) => D.ENEMIES[x.kind].calls && !x.stun); if (!e) { this.call = null; return; } const T = this.team(); if (T.length < 2) { this.call = null; return; } const last = this.lastCall, L = T.filter((h) => h.i !== last), h = this.rng.pick(L.length ? L : T); this.call = this.lastCall = h.i; this.emit('called', { hero: h.i, uid: e.uid }); }
    asleep(h) { return this.call === h.i; }

    // ---------- player actions ----------
    canAct() { return !this.over && this.actions > 0; }
    banned(c) { return !!c.locked || (!!this.rope && this.rope.who === c.hero) || (!!this.ban && c.skill === this.ban.skill && c.hero === this.ban.hero) || this.heroes[c.hero].iced; } // forbidden, by order of the king; or frozen
    ice(h) { if (this.proof || h.iced || !h.alive || this.team().filter((x) => !x.iced).length < 2) return; h.iced = true; this.emit('iced', { hero: h.i }); } // never the last one who can still move
    // Mr Latch: at the start of every turn he locks the best card he can see. Every hit on him opens one, and so does merging it. locks: how many at a time
    get shut() { return this.hand.filter((c) => c.locked).length; }
    lockUp() { for (const e of this.foes()) { const d = D.ENEMIES[e.kind]; if (!d.locks || e.stun) continue; for (let n = 0; n < (e.enraged ? d.locks + 1 : d.locks); n++) { const open = this.hand.filter((c) => c.skill < 2 && !this.banned(c)); if (open.length < 3) break; const top = Math.max(...open.map((c) => c.rank)), c = this.rng.pick(open.filter((x) => x.rank === top)); c.locked = 1; this.emit('lock', { card: c.uid, uid: e.uid, snap: this.snap() }); } } } // he always leaves you a couple
    unlock(all) { for (const c of this.hand.filter((x) => x.locked).sort((a, b) => b.rank - a.rank)) { c.locked = 0; this.emit('unlock', { card: c.uid, snap: this.snap() }); if (!all) return; } }
    melt() { for (const h of this.heroes) if (h.iced) { h.iced = false; this.emit('melt', { hero: h.i }); } }
    move(from, to) {
      if (this.over || from === to || !this.hand[from] || to < 0 || to >= this.hand.length) return null;
      if (!this.freeMove && this.actions < 1) return null;
      if (this.freeMove) this.freeMove = false; else this.actions--;
      const [c] = this.hand.splice(from, 1); this.hand.splice(to, 0, c);
      this.emit('moved', { card: c.uid, snap: this.snap() });
      this.settle(); this.grantUlts(); this.checkOver(); this.topUp();
      return this.flush();
    }

    // What the third card of a turn would weave: 'solid', 'patchwork' or null.
    weaveWith(hero) {
      if (this.played.length !== 2) return null;
      const set = new Set([...this.played, hero]);
      return set.size === 1 ? 'solid' : set.size === 3 ? 'patchwork' : null;
    }

    play(idx, targetUid) {
      const c = this.hand[idx];
      if (!c || !this.canAct() || this.banned(c)) return null;
      const h = this.heroes[c.hero];
      this.actions--; this.hand.splice(idx, 1); const encore = c.skill < 2 && this.wears(h, 'encore') && this.rng.next() < 0.2;
      const weave = this.weaveWith(c.hero); this.played.push(c.hero);
      this.emit('play', { card: c.uid, hero: c.hero, skill: c.skill, rank: c.rank, snap: this.snap(), ...this.landsOn(c, targetUid) });
      if (encore) { this.actions++; this.emit('encore', { hero: c.hero }); } if (weave) this.emit('weave', { kind: weave });
      if (this.perched() && this.mark.hero === c.hero) { this.unmark(); this.emit('shaken', { hero: c.hero }); for (const e of this.foes()) if (e.intent && e.intent.plain) { e.intent.v = e.intent.plain; e.intent.plain = 0; } } // it does not like being moved about
      if (weave === 'patchwork') {
        for (const a of this.team()) this.shield(a, Math.round(8 * a.def / 100));
        if (this.has('motley')) for (const a of this.team()) this.charge(a.i, 1);
      }
      this.breathe(h); if (this.call !== null && this.call !== c.hero) { const w9 = this.call; this.call = null; this.emit('awake', { hero: w9, by: c.hero }); } const st = this.stats(c, weave), swag9 = h.swag; if (swag9) { h.swag = 0; this.emit('swag', { hero: h.i, v: 0 }); } const turned = this.glare && st.dmg && this.landsOn(c, targetUid).foes.some((id) => D.ENEMIES[this.enemies.find((x) => x.uid === id).kind].mirror);
      if (c.skill === 2) { h.charge = 0; this.emit('charge', { hero: c.hero, v: 0 }); }
      if (D.HEROES[c.hero].type === 'ember' || st.warm) this.light(this.foes()); // lamps and fire show everything
      if (st.warm) for (const e of this.foes()) if (e.crust) { e.crust--; this.emit('crust', { uid: e.uid, v: e.crust }); } // packed snow does not like it
      this.cast(st, h, targetUid); if (st.warm) this.melt();
      if (c.skill === 0 && !h.twiced && this.kit(h, 'twice') && this.foes().length) { h.twiced = true; const on = this.foes().find((e) => e.uid === targetUid) || this.foes()[0]; this.emit('extra', { hero: h.i, uid: on.uid }); this.cast({ ...st, dmg: Math.round(st.dmg / 2), pull: 0 }, h, on.uid); }
      if (st.dmg) this.shown.add(st.key); if (turned) this.flip(h); else this.find();
      if (st.again) this.actions += st.again; if (!this.over) this.repeat(c);
      if ((def9(h).passive || {}).key === 'quick' && h.quick < 5) { h.quick++; this.spent(h, 'quick', { n: h.quick * def9(h).passive.at[h.bond] }); }
      if (c.skill < 2) this.charge(c.hero, 1);
      if (weave === 'solid' && this.wears(h, 'mono') && !this.refunded) { this.refunded = true; this.actions++; this.played = []; }
      this.settle(); this.grantUlts(); this.checkOver(); this.topUp();
      return this.flush();
    }

    // Final numbers for a card. The screen shows these and cast() uses them.
    stats(c, weave) {
      const def = D.HEROES[c.hero], h = this.heroes[c.hero], more = this.bonds(c.hero, h.bond).filter((x) => x.on === c.skill), s = Object.assign({}, c.skill === 2 ? def.ult : def.skills[c.skill], ...more.map((x) => x.add));
      let m = (weave === 'solid' ? 1.5 : 1) * more.reduce((n, x) => n * (x.up || 1), 1); const P = def.passive || {}, own = P.at ? P.at[h.bond] / 100 : 0;
      if (h.swag) m *= 1 + h.swag / 100; const heat = P.key === 'quick' ? 1 + own * h.quick : P.key === 'brave' && this.team().some((x) => x.hp < x.max / 2) ? 1 + own : 1, atk = (h.atk / 100) * heat, dfn = h.def / 100;
      m *= 1 + 0.12 * (h.skill[c.skill] - 1);
      if (c.skill < 2 && c.rank === 3 && this.wears(h, 'gold')) m *= 1.4;
      const kind = 1 + (h.spirit || 0) / 100, v = (x, k = 1) => (x === undefined ? 0 : Math.round((Array.isArray(x) ? x[c.rank - 1] : x) * m * k));
      const all = s.target === 'enemies';
      const healsAll = !!s.heal && c.rank >= s.healAllFrom;
      return {
        name: s.name, icon: s.icon, all, key: c.skill < 2 ? c.hero * 2 + c.skill : -1 - c.hero,
        dmg: v(s.dmg, atk * (all && this.wears(h, 'oil') ? 1.35 : 1) * (this.might ? 1 + this.might.v / 100 : 1) * (this.beam === c.hero ? 1.25 : 1) * (this.deck > 0 ? 1.33 : 1)), tag: s.tag ? s.tag + (this.kit(h, 'blink') ? 1 : 0) : 0, tagv: v(s.tagv, atk),
        bleed: v(s.bleed, atk * (this.wears(h, 'dye') ? 1.6 : 1)),
        selfShield: v(s.selfShield, dfn * kind), shield: v(s.shield, dfn * kind), might: v(s.might), long: s.long || 0, proof: s.proof || 0, weaken: s.weaken || 0, dull: s.dull || 0, erase: !!s.erase, lift: s.lift ? s.lift[c.rank - 1] : 0, pierce: !!s.pierce || !!this.wears(h, 'pick'),
        heal: healsAll ? 0 : v(s.heal, atk * kind), healAll: healsAll ? v(s.heal, atk * kind) : v(s.healAll, atk * kind),
        chain: s.chain ? v(s.dmg, atk * s.chain) : 0, spark: s.spark && c.rank >= (c.skill < 2 && s.sparkFrom || 1) ? s.spark : 0, freeze: c.skill < 2 && !!s.freezeFrom && c.rank >= s.freezeFrom, cold: !!s.cold || !!s.freezeFrom, lights: !this.ward ? 0 : D.WARDS[this.ward.kind].holds && s.shield ? (c.skill === 2 ? 3 : c.rank) : D.WARDS[this.ward.kind].kindle ? (s.warm ? D.WARDS[this.ward.kind].kindle[c.skill === 2 ? 3 : c.rank - 1] : 0) : s.heal || s.healAll ? (c.skill === 2 ? 3 : c.rank) : 0, ward: this.ward ? this.ward.kind : '', steal: !!s.steal, pull: s.steal ? c.rank : 0, taunt: !!s.tauntFrom && c.rank >= s.tauntFrom, stunAll: !!s.stunAll,
        shatter: s.shatter || 0, leech: (s.leech || 0) + (s.dmg && this.wears(h, 'leech') ? 0.25 : 0), jumps: s.jumps || 1, wrap: s.wrap || 0, note: s.note ? (Array.isArray(s.note) ? s.note[c.rank - 1] : s.note) + (s.louder || 0) : 0, ring: s.ring || 0, seed: v(s.seed, atk), ripe: s.ripe || 0, bloom: !!s.bloom, tie: s.tie ? s.tie + (s.longer || 0) : 0, tug: v(s.tug, atk), lone: s.lone || 0, thaw: s.thaw && s.shield ? v(s.shield, dfn * s.thaw) : 0, again: s.again || 0, stunTop: !!s.stunTop, warm: !!s.warm, swag: s.swag ? s.swag[c.rank - 1] : 0, under: s.under ? s.under[c.rank - 1] : 0, dip: v(s.dip, atk * kind),
      };
    }

    weakest() { return this.team().sort((a, b) => a.hp / a.max - b.hp / b.max)[0]; }
    landsOn(c, targetUid) { // enemies (uids) and heroes (indexes) a card will touch
      const st = this.stats(c), foes = this.foes(), all = this.team().map((h) => h.i);
      const one = foes.find((e) => e.uid === targetUid) || foes[0];
      return {
        foes: st.all || st.stunAll ? foes.map((e) => e.uid) : st.dmg && one ? [one.uid] : [],
        allies: st.shield || st.healAll || st.might ? all : st.heal ? [this.weakest().i] : st.under ? (this.down9(st.under).length ? this.down9(st.under) : [this.weakest()]).map((x) => x.i) : [],
      };
    }

    cast(st, h, targetUid) {
      if (st.dmg) {
        const foes = this.foes(), was = foes.reduce((n, e) => n + e.hp, 0);
        for (const e of st.all ? foes : [foes.find((x) => x.uid === targetUid) || foes[0]]) {
          if (!e) continue; if (D.ENEMIES[e.kind].calls && this.asleep(h)) { this.emit('dreams', { uid: e.uid, hero: h.i }); continue; } if (D.ENEMIES[e.kind].seen && st.key >= 0 && this.shown.has(st.key)) { this.emit('known', { uid: e.uid }); continue; }
          if (st.steal && e.shield > 0) { const n = e.shield; e.shield = 0; this.emit('erase', { uid: e.uid }); this.uncrown(e, h); this.shield(h, n); }
          const tied = !st.all && e.tie > 0, alone = st.lone && foes.length < 2 ? st.lone : 1; this.last = e.uid; const key9 = D.ENEMIES[e.kind].locks, lucky = (this.sets.has('eye') ? 20 : 0) + (h.luck || 0), crit = lucky > 0 && this.rng.next() * 100 < lucky;
          const edge = this.edge(h, e), d = st.dmg * edge * (e.weak ? 1.3 : 1) * (this.seen(e) ? 1 : 0.7) * (crit ? 1.6 : 1) * this.soft(e) * this.brittle(e) * alone;
          this.hurt(e, Math.round(d), { crit, edge: edge > 1 ? 1 : edge < 1 ? -1 : 0, pierce: st.pierce });
          if (tied) this.tug(h, e, st.dmg * this.share); if (key9 && this.shut) this.unlock(!e.alive); if (e.alive && e.tag > 0) { const V = this.heroes.find((x) => D.HEROES[x.i].id === 'vera'), k = this.edge(V, e); this.emit('swoop', { uid: e.uid }); this.hurt(e, Math.max(1, Math.round(e.tagv * k * this.soft(e))), { kind: 'falcon', edge: k > 1 ? 1 : k < 1 ? -1 : 0 }); } // the falcon comes down as well
          if (this.wing && e.alive && !st.echoed) { st.echoed = 1; const k = this.edge({ side: 'hero', i: D.HEROES.findIndex((x) => x.id === 'vera') }, e); this.emit('swoop', { uid: e.uid, wild: 1 }); this.hurt(e, Math.max(1, Math.round(this.wing * k)), { kind: 'falcon', edge: k > 1 ? 1 : k < 1 ? -1 : 0 }); } // from now on it fights beside whoever plays a card
          if (st.tag && e.alive) { e.tag = Math.max(e.tag || 0, st.tag); e.tagv = Math.max(e.tagv || 0, st.tagv); this.emit('status', { uid: e.uid, bleed: e.bleed, tag: e.tag }); }
          if (st.pull && e.alive && e.piece > 0) { e.piece = Math.max(0, e.piece - st.pull); this.emit('piece', { uid: e.uid, v: e.piece, n: st.pull }); if (!e.piece) { e.hp = 0; this.emit('taken', { uid: e.uid }); this.down(e); } } // Nim has got her hand on it
          if (e.alive && !this.seen(e)) this.light([e]); else if (this.dark) e.lit = 2;
          if (st.erase && e.alive) { e.shield = 0; e.power = 0; this.emit('erase', { uid: e.uid }); }
          if (st.dull && e.alive) { e.dull = Math.max(e.dull, st.dull); this.emit('status', { uid: e.uid, bleed: e.bleed }); }
          if (st.weaken && e.alive) { e.weak = Math.max(e.weak, st.weaken); this.emit('status', { uid: e.uid, bleed: e.bleed }); }
          if (this.wears(h, 'knock') && e.alive && !e.stun && this.rng.next() < (D.ENEMIES[e.kind].boss ? 0.05 : 0.15)) { e.stun = true; this.emit('stun', { uid: e.uid }); }
          if (st.freeze && e.alive && !e.stun) { e.stun = true; e.frozen = true; this.emit('stun', { uid: e.uid, cold: true }); }
          for (let j = 0, from = e, been = [e]; st.chain && j < st.jumps; j++) { const next = this.foes().filter((x) => !been.includes(x)).sort((p, q) => p.hp + p.shield - q.hp - q.shield)[0]; if (next) { const k = this.edge(h, next); this.emit('chain', { hero: h.i, from: from.uid, uid: next.uid }); been.push(next); from = next; this.hurt(next, Math.round(st.chain * k * (next.weak ? 1.3 : 1) * this.soft(next)), { edge: k > 1 ? 1 : k < 1 ? -1 : 0 }); } } // the lightning jumps to whoever is nearest to falling
          if (st.note && e.alive) { e.notes += st.note; this.emit('note', { uid: e.uid, n: st.note }); this.mark9(e); } if (st.seed && e.alive) this.plant(e, st.seed);
          if (st.bleed && e.alive) { e.bleed += st.bleed; this.emit('status', { uid: e.uid, bleed: e.bleed }); }
        }
        if (st.tie) { const one = foes.find((x) => x.uid === targetUid) || foes[0]; this.knot(st.all ? this.foes() : [one, this.foes().filter((x) => x !== one).sort((p, q) => (p.tie > 0) - (q.tie > 0) || q.hp - p.hp)[0]], st.tie); } if (st.ring) this.ring(h, st.ring); if (st.bloom) this.grow(true);
        if (st.shatter) for (const e of this.foes()) if (e.bleed) { const n = Math.round(e.bleed * st.shatter); e.bleed = 0; this.emit('shatter', { uid: e.uid }); this.hurt(e, n, { pierce: true, kind: 'glass' }); if (e.alive) this.emit('status', { uid: e.uid, bleed: 0 }); } // every splinter in them breaks at once
        if (st.leech && h.alive) { const n = Math.round((was - foes.reduce((s, e) => s + e.hp, 0)) * st.leech); if (n > 0 && h.hp < h.max) this.heal(h, n); }
      }
      for (let n = 0, done = new Set(); n < st.lift; n++) { // raise the weakest cards in hand
        const low = this.hand.filter((k) => k.skill < 2 && k.rank < 3 && !done.has(k.uid)).sort((a, b) => a.rank - b.rank)[0];
        if (!low) break; low.rank++; done.add(low.uid); this.emit('lift', { card: low.uid, snap: this.snap() });
      }
      if (st.tug) this.tug(h, null, st.tug); if (st.ripe) this.grow();
      if (st.selfShield) this.shield(h, st.selfShield);
      if (st.might) { this.might = { v: Math.max(st.might, this.might ? this.might.v : 0), turns: Math.max(2 + st.long, this.might ? this.might.turns : 0) }; this.emit('might', { v: this.might.v }); }
      if (st.proof) this.proof = Math.max(this.proof, st.proof); // too warm to freeze
      if (st.taunt) { h.taunt = true; this.emit('taunt', { hero: h.i }); }
      if (st.shield) for (const a of this.team()) this.shield(a, st.shield); if (st.thaw) for (const a of this.team()) this.heal(a, st.thaw);
      if (st.stunTop) { const e = this.foes().sort((p, q) => q.hp - p.hp)[0]; if (e && !e.stun) { e.stun = true; this.emit('stun', { uid: e.uid }); } }
      if (st.stunAll) for (const e of this.foes()) { e.stun = true; e.frozen = !!st.cold; this.emit('stun', { uid: e.uid, cold: st.cold }); }
      if (st.spark) for (const a of this.team()) if (a !== h) this.charge(a.i, st.spark); // everybody else gets a jolt
      if (st.heal) { const w = this.weakest(); this.heal(w, st.heal); if (st.wrap) this.shield(w, Math.round(st.heal * st.wrap)); }
      if (st.healAll) for (const a of this.team()) { this.heal(a, st.healAll); if (st.wrap) this.shield(a, Math.round(st.healAll * st.wrap)); }
      if (st.under) { const L = this.dive(h, st.under); for (const a of L.length ? L : [this.weakest()]) if (st.dip && a.hp < a.max) this.heal(a, st.dip); } // if there is no room, it still does them good
      if (st.swag && h.alive) { h.swag = st.swag; this.emit('swag', { hero: h.i, v: h.swag }); } // what he has taken out of somebody goes into his next card
      if (st.lights) this.relight(st.lights);
    }
    relight(n) {
      const w = this.ward, d = D.WARDS[w.kind], more = Math.min(w.max - w.lights, n); if (!w.alive || more <= 0) return;
      w.lights += more; this.emit('ward', { v: w.lights, n: more }); if (d.goal) { if (w.lights === w.max) { this.done = true; this.emit('blaze', {}); } return; } // every one of them is lit: there is nothing left to fight about
      if (w.lights === w.max) { this.emit('blaze', {}); for (const e of this.foes()) this.hurt(e, Math.round(d.blaze * this.growth), { kind: 'blaze', pierce: true }); w.lights = d.after; this.emit('ward', { v: w.lights, n: 0 }); }
    }
    putOut(n) { // the first time, the last light will not go out
      const w = this.ward; if (!n || !w.alive) return this.emit('ward', { v: w.lights, n: 0, look: true }); const hold = w.lights <= n && !w.held; if (hold) { w.held = true; n = w.lights - 1; }
      w.lights = Math.max(0, w.lights - n); if (!w.lights) w.alive = false; this.emit('ward', { v: w.lights, n: -n, hold });
    }

    // ---------- effects ----------
    ref(u) { return u.side === 'hero' ? { hero: u.i } : { uid: u.uid }; }
    shield(u, n) { u.shield += n; this.emit('shield', { ...this.ref(u), v: u.shield, n }); }
    heal(u, n) { const b = u.hp; u.hp = Math.min(u.max, u.hp + n); this.emit('heal', { ...this.ref(u), n: u.hp - b, hp: u.hp }); }
    hurt(u, n, o = {}) {
      if (!u.alive || n <= 0) return; if (u.polite && !u.stun && !this.enemyPhase && !o.kind) { u.polite = false; return this.emit('polite', { uid: u.uid }); } // it steps aside for the first one
      if (u.side === 'hero' && u.under && this.enemyPhase) { if (this.team().length > 1) return this.emit('gone', { hero: u.i }); n = Math.ceil(n / 2); }
      let brolly = null, part = 0; if (u.side === 'hero' && this.enemyPhase && !o.kind) { brolly = this.team().find((x) => x !== u && this.wears(x, 'umbrella')); if (brolly) { part = Math.round(n * 0.2); n -= part; } }
      const soak = o.pierce ? 0 : Math.min(u.shield, n);
      u.shield -= soak; u.hp = Math.max(0, u.hp - (n - soak)); if (u.side === 'hero' && !u.hp && !u.candle && this.wears(u, 'candle')) { u.candle = true; u.hp = Math.max(1, Math.round(u.max * 0.3)); u.relit = 1; } const four = u.side === 'hero' && !u.hp && !u.dived && (D.HEROES[u.i].passive || {}).key === 'minutes'; if (four) { u.dived = true; u.hp = Math.max(1, Math.round(u.max * D.HEROES[u.i].passive.at[u.bond] / 100)); } const not = u.side === 'hero' && !u.hp && !this.saved && this.team().find((h) => this.kit(h, 'save')); if (not) { this.saved = true; u.hp = 1; } const held9 = u.side === 'hero' && !u.hp && !this.threaded && this.passive('thread'); if (held9) { this.threaded = true; u.hp = Math.max(1, Math.round(u.max * held9.v / 100)); }
      this.emit('hit', { ...this.ref(u), n: n - soak, soak, hp: u.hp, shield: u.shield, crit: !!o.crit, edge: o.edge || 0, kind: o.kind || 'hit' }); if (four) { this.spent(u, 'minutes', {}); u.under = true; this.emit('under', { hero: u.i, by: u.i, four: 1 }); } if (not) this.emit('held', { hero: u.i, by: not.i }); if (held9) { this.spent(held9.h, 'thread', { who: u.i }); this.emit('thread', { hero: u.i, by: held9.h.i }); } if (u.relit) { u.relit = 0; this.emit('candle', { hero: u.i }); } if (part) { this.emit('umbrella', { hero: brolly.i }); this.hurt(brolly, part, { kind: 'brolly' }); }
      if (soak && !u.shield && u.hp > 0) this.uncrown(u);
      if (u.hp > 0 && u.intent && u.intent.steady > 0 && !this.enemyPhase) { u.intent.steady = Math.max(0, u.intent.steady - n); this.emit('steady', { uid: u.uid, v: u.intent.steady, of: u.intent.need }); if (!u.intent.steady) { u.intent = { name: 'Missed', k: 'miss', v: 0 }; this.unmark(); this.emit('spoiled', { uid: u.uid, loot: !!u.loot }); this.letGo(u); } }
      if (u.side === 'enemy' && n > 0 && this.ward && D.ENEMIES[u.kind].hearths && u.enraged && !this.enemyPhase && !o.kind) this.relight(D.WARDS[this.ward.kind].chip);
      if (u.hp > 0 && u.intent && u.intent.shards > 0 && !this.enemyPhase && !o.kind) { u.intent.shards--; u.intent.v = u.intent.each * u.intent.shards; this.emit('shard', { uid: u.uid, v: u.intent.shards }); if (!u.intent.shards) { u.intent = { name: 'Nothing left', k: 'miss', v: 0 }; this.emit('spoiled', { uid: u.uid }); } } // every hit knocks one out of the ring
      if (u.hp > 0 && u.intent && u.intent.echo && !this.enemyPhase && !o.kind) { const say = Math.round(n * u.intent.echo); if (say > u.heard) { u.intent.v += say - u.heard; u.heard = say; this.emit('echo', { uid: u.uid, v: u.intent.v }); } }
      if (u.hp <= 0) this.down(u);
      else if (u.side === 'enemy' && D.ENEMIES[u.kind].boss && !u.enraged && u.hp <= u.max / 2) {
        u.enraged = true; u.step = 0; if (u.crust) { u.crust = 0; this.emit('crust', { uid: u.uid, v: 0 }); } if (D.ENEMIES[u.kind].piece) u.piece = D.ENEMIES[u.kind].piece; if (u.intent && u.intent.need) { u.intent = { name: 'Missed', k: 'miss', v: 0 }; this.unmark(); } u.power += Math.round(4 * this.scale.dmg); this.emit('enrage', { uid: u.uid }); if (D.ENEMIES[u.kind].wings) { this.wing = Math.round(D.ENEMIES[u.kind].wings * this.growth); this.emit('wing', {}); } if (D.ENEMIES[u.kind].hearths) { const w = D.ENEMIES[u.kind].hearths, d9 = D.WARDS[w]; this.ward = { side: 'ward', kind: w, lights: d9.lights, max: d9.max, alive: true }; u.hp = u.max; this.emit('hearths', { uid: u.uid, hp: u.hp }); } // she cannot be broken like that: every hearth in the valley has to be lit
      }
    }
    // A king without a crown cannot give orders. thief: the hero who has it now, if somebody stole it.
    uncrown(e, thief) {
      if (e.side !== 'enemy' || this.enemyPhase || !e.intent || e.intent.k !== 'ban') return;
      e.intent = { name: 'My Crown!', k: 'fetch', v: 0 }; this.emit('bare', { uid: e.uid, thief: thief ? thief.i : undefined });
    }
    unmark() { if (this.mark) { const hero = this.mark.hero; this.mark = null; this.emit('unmark', { hero }); } }
    down(u) {
      const d = u.side === 'enemy' ? D.ENEMIES[u.kind] : {}; u.alive = false; this.emit('down', { ...this.ref(u), yields: !!d.yields }); if (this.rope && u.side === 'hero' && this.rope.who !== null && (this.rope.who === u.i || this.team().length < 2)) { this.rope.who = null; this.emit('hold', { hero: null }); } /* the last one standing has to fight */ if (this.call === u.i && u.side === 'hero') this.call = null; if (u.side === 'enemy' && this.air) this.gasp(this.air.back); this.letGo(u); if (u.side === 'enemy' && this.ward && this.ward.alive && D.WARDS[this.ward.kind].fuel) { this.emit('fuel', { uid: u.uid }); this.relight(D.WARDS[this.ward.kind].fuel); } // there is always a branch or two in them
      if (u.side === 'enemy' && u.bleed && this.team().some((h) => this.kit(h, 'pass'))) { const next = this.foes().sort((p, q) => q.hp - p.hp)[0]; if (next) { next.bleed += u.bleed; this.emit('pass', { from: u.uid, uid: next.uid }); this.emit('status', { uid: next.uid, bleed: next.bleed }); } }
      if (u.side === 'enemy' && u.tag && this.team().some((h) => this.kit(h, 'onward'))) { const next = this.foes().filter((x) => !x.tag).sort((p, q) => q.hp - p.hp)[0]; if (next) { next.tag = Math.max(1, u.tag); next.tagv = u.tagv; this.emit('onward', { from: u.uid, uid: next.uid }); this.emit('status', { uid: next.uid, bleed: next.bleed, tag: next.tag }); } } // on to the next
      if (u.side === 'enemy' && u.seeds.length && this.team().some((h) => this.kit(h, 'roots'))) { const next = this.foes().sort((p, q) => q.hp - p.hp)[0]; if (next) { next.seeds.push(...u.seeds); u.seeds = []; this.emit('roots', { from: u.uid, uid: next.uid }); this.mark9(next); } } // what has been planted looks for somewhere else to grow
      if (d.bursts) { const next = this.foes().sort((p, q) => p.hp + p.shield - q.hp - q.shield)[0]; if (next) { this.emit('burst', { from: u.uid, uid: next.uid }); this.hurt(next, Math.round(d.bursts * this.growth), { kind: 'spark' }); } } // the spark in it gets out
      if (u.side === 'enemy' && this.bird && this.bird.held === u.uid) { this.bird.held = 0; this.emit('freed', { uid: u.uid }); } // out of the net
      if (d.locks) this.unlock(true); if (d.folds && !u.up) this.folded.push({ kind: u.kind, uid: u.uid });
      if (this.mark && (u.side === 'hero' ? u.i === this.mark.hero : u.uid === this.mark.by)) this.unmark();
      if (d.yields) for (const x of this.foes()) if (x.kind === d.minion) { x.hp = 0; x.alive = false; this.emit('down', this.ref(x)); } // without their king, the guards are only sticks
      if (u.side === 'hero') {
        this.fallen++; this.hand = this.hand.filter((c) => c.hero !== u.i); u.charge = 0;
        this.emit('hand', { snap: this.snap() });
        for (const e of this.foes()) { // intents aimed at a fallen hero pick someone else
          if (e.intent && e.intent.target === u.i && this.team().length) e.intent.target = this.rng.pick(this.team()).i;
        }
      }
    }
    checkOver() {
      if (this.over) return true;
      if (!this.team().length || (this.ward && !this.ward.alive)) this.over = 'lose'; else if (this.done) this.over = 'win'; else if (!this.foes().length) { if (this.wave < this.waves.length - 1) this.nextWave(); else this.over = 'win'; }
      if (this.over) this.emit('over', { result: this.over });
      return !!this.over;
    }

    nextWave() {
      this.folded = []; this.wave++; const fresh = this.waves[this.wave].map((k) => this.spawn(k)); this.enemies.push(...fresh);
      const again = !this.enemyPhase; if (again) { for (const e of fresh) this.plan(e); this.actions = D.ACTIONS; this.played = []; this.shown.clear(); } // a new wave is met with a full set of actions; in the enemy phase, the next turn sees to both
      this.emit('wave', { n: this.wave + 1, of: this.waves.length, uids: fresh.map((e) => e.uid), again }); if (this.air && this.wave === this.waves.length - 1) { this.gasp(this.air.max); this.emit('icewall', {}); } /* Neve keeps the water out of the last room */ if (again) this.draw(); this.lockUp(); if (again) { this.pickPocket(); this.callOut(); } if (this.deep) this.emit('deeper', { n: this.wave + 1, hand: this.handSize }); // and with a full hand
      if (again) this.topUp(); if (this.glare) { if (this.wave === this.waves.length - 1 && !this.glare.shade) { this.glare.shade = 1; this.emit('shade', {}); } this.find(); } if (this.ward && this.ward.alive && this.wave === this.waves.length - 1 && D.WARDS[this.ward.kind].grip) this.relight(D.WARDS[this.ward.kind].grip);
    }

    // ---------- enemy phase ----------
    endTurn() {
      if (this.over) return null;
      this.emit('enemyphase', {}); this.enemyPhase = true; if (this.ban) { this.ban = null; this.emit('unban', {}); } this.melt(); this.ebb(); this.sung = 0; const wave = this.wave; this.pullOver(); if (this.done && this.checkOver()) return this.flush(); // a new wave waits for the next turn
      { const p = this.passive('static'); if (p && this.foes().length) { const all = this.kit(p.h, 'static'), on = all ? this.foes() : [this.foes().sort((x, y) => x.hp - y.hp)[0]]; this.spent(p.h, 'static', { uids: on.map((e) => e.uid) }); for (const e of on) { const k = this.edge(p.h, e); this.hurt(e, Math.max(1, Math.round(p.h.atk * p.v / 100 * k * this.soft(e))), { kind: 'spark', edge: k > 1 ? 1 : k < 1 ? -1 : 0 }); } if (this.checkOver()) return this.flush(); } }
      { const p = this.passive('ringing'); if (p && this.wave === wave && this.foes().some((e) => e.notes)) { this.spent(p.h, 'ringing', {}); this.ring(p.h); if (this.checkOver()) return this.flush(); if (this.wave === wave) this.fade(p.h); } if (this.wave === wave && this.foes().some((e) => e.seeds.length)) { this.grow(); if (this.checkOver()) return this.flush(); } }
      this.stoop(); if (this.checkOver()) return this.flush(); if (this.wave === wave) this.scorch(); if (this.checkOver()) return this.flush();
      if (this.trap && --this.trap.left === 0) {
        this.trap.left = this.trap.every;
        this.emit('trap', {});
        for (const e of this.foes()) this.hurt(e, this.trap.dmg, { kind: 'trap' });
        for (const h of this.team()) if (h.shield <= 0) this.hurt(h, this.trap.dmg, { kind: 'trap' });
        if (this.checkOver()) return this.flush();
      }
      if (this.wave === wave) for (const e of this.foes()) e.shield = 0;
      for (const e of this.foes()) {
        if (!e.alive || this.wave !== wave) continue;
        if (e.stun) { e.stun = false; e.frozen = false; this.emit('skip', { uid: e.uid }); this.letGo(e); }
        else { this.act(e); e.loot = null; } // what he has played is gone
        if (this.checkOver()) return this.flush();
      }
      if (this.wave === wave) for (const e of this.foes()) { if (e.lit && --e.lit === 0) this.emit('dim', { uid: e.uid }); if (e.tag > 0) { e.tag--; this.emit('status', { uid: e.uid, bleed: e.bleed, tag: e.tag }); } if (e.tie > 0) { e.tie--; this.mark9(e); } if (e.weak || e.dull) { e.weak = Math.max(0, e.weak - 1); e.dull = Math.max(0, e.dull - 1); this.emit('status', { uid: e.uid, bleed: e.bleed }); } }
      if (this.wave === wave) for (const e of this.foes()) if (e.bleed > 0) {
        this.hurt(e, e.bleed, { pierce: true, kind: 'bleed' });
        e.bleed = Math.floor(e.bleed * (this.team().some((h) => this.kit(h, 'keen')) ? 0.8 : 0.6)); this.emit('status', { uid: e.uid, bleed: e.bleed });
      }
      if (!this.checkOver()) this.beginTurn(false);
      return this.flush();
    }

    act(e) {
      const m = e.intent, wall = this.team().find((h) => h.taunt), prey = !!this.ward && (m.k === 'sweep' || (m.k === 'atk' && m.target === 'ward'));
      const aim = m.k === 'sweep' ? this.team() : m.k === 'atk' && !prey ? [wall || this.heroes[m.target]] : [];
      this.emit('act', { uid: e.uid, k: m.k, name: m.name, film: m.film, ward: prey, hits: aim.map((h) => ({ hero: h.i, blocked: h.shield >= this.incoming(e, h) })) });
      if (m.k === 'atk' || m.k === 'sweep') {
        for (const h of aim) {
          if (!h || !h.alive || !e.alive) continue;
          const thorn = this.sets.has('thorn') ? h.shield > 0 : this.wears(h, 'thorn'), hp = h.hp;
          this.hurt(h, this.incoming(e, h), { edge: this.edge(e, h) > 1 ? 1 : 0 }); if (m.chill && h.alive && h.hp < hp && (m.k === 'atk' || h === aim.reduce((x, y) => (y.alive && y.charge > x.charge ? y : x), aim[0]))) this.ice(h); // a shield keeps the cold out
          if (thorn) this.hurt(e, Math.round(7 * thorn * this.growth), { kind: 'thorn' });
        }
        if (m.self && e.alive && e.hp > 1) this.hurt(e, Math.min(m.self, e.hp - 1), { kind: 'burn', pierce: true }); // it burns her too
        if ((m.need && m.target !== undefined) || m.plain !== undefined) this.unmark(); if (prey) this.putOut(this.dims(e));
      } else if (m.k === 'guard') this.shield(e, m.v); else if (m.k === 'mend') this.heal(e, m.v); else if (m.k === 'numb') { const h = this.weakest(), can = !this.proof && !h.iced && this.team().filter((x) => !x.iced).length > 1; this.emit('numb', { uid: e.uid, who: h.i, can }); this.heal(h, Math.round(h.max * m.v / 100)); if (can) { h.iced = true; this.emit('iced', { hero: h.i }); } } // it stops hurting. So does everything else
      else if (m.k === 'crust') { e.crust = Math.min(D.ENEMIES[e.kind].crust, e.crust + m.v); this.emit('crust', { uid: e.uid, v: e.crust, more: true }); }
      else if (m.k === 'ban') { // forbids the kind of card the player holds most of, until the end of the next turn
        const n = {}; for (const c of this.hand) if (c.skill < 2) { const k = c.hero * 2 + c.skill; n[k] = (n[k] || 0) + c.rank; }
        const top = Object.keys(n).sort((a, b) => n[b] - n[a] || a - b)[0], k = top === undefined ? this.team()[0].i * 2 : +top; this.ban = { hero: k >> 1, skill: k & 1 }; this.emit('ban', { uid: e.uid, who: this.ban.hero, skill: this.ban.skill });
      } else if (m.k === 'note') { this.chord(e);
      } else if (m.k === 'refuse') { this.emit('refuse', { uid: e.uid }); /* the falcon will not do it */
      } else if (m.k === 'net') { if (this.bird && !this.bird.held) { this.bird.held = e.uid; this.emit('netted', { uid: e.uid }); }
      } else if (m.k === 'mark') { // the weakest is the easiest shot, but he likes a challenge
        const h = this.rng.pick(this.team()); this.mark = { hero: h.i, by: e.uid }; this.emit('mark', { uid: e.uid, who: h.i });
      } else if (m.k === 'rally') { for (const x of this.foes()) x.power += m.v; this.emit('rally', { v: m.v }); }
      else if (m.k === 'fray') {
        for (let n = 0; n < m.v; n++) {
          const best = this.hand.filter((c) => c.skill < 2 && c.rank > 1).sort((a, b) => b.rank - a.rank)[0];
          if (!best) break;
          best.rank--; this.emit('fray', { card: best.uid, snap: this.snap() });
        }
      } else if (m.k === 'snuff') { for (const x of this.foes()) x.lit = 0; this.emit('snuff', {}); }
      else if (m.k === 'summon') { const n = this.spawn(D.ENEMIES[e.kind].minion || 'rat'); n.power = e.power; this.enemies.push(n); this.emit('spawn', { uid: n.uid }); }
    }
  }

  const def9 = (h) => D.HEROES[h.i];
  g.RNG = RNG; g.Battle = Battle;
})(typeof window !== 'undefined' ? window : globalThis);
