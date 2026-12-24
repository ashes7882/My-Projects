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
    constructor({ party, pack, row = 0, patches = [], temper = {}, rng }) {
      this.rng = rng; this.patches = new Set(patches); this.temper = temper; this.row = row;
      this.uid = 1; this.turn = 0; this.over = null; this.hand = []; this.ev = [];
      this.heroes = party.map((p, i) => ({
        side: 'hero', i, hp: p.hp, max: p.max, alive: p.hp > 0, shield: this.has('quilt') ? 14 : 0,
        charge: this.has('bobbin') ? 2 : 0, taunt: false,
      }));
      this.enemies = pack.map((k) => this.spawn(k));
      const boss = this.enemies.some((e) => D.ENEMIES[e.kind].boss);
      const trapped = this.has('wright') || (!boss && row > 0 && rng.next() < 0.5);
      this.trap = trapped ? { every: 3, left: 3, dmg: 20 + 2 * row } : null;
    }
    has(p) { return this.patches.has(p); }
    emit(t, o) { this.ev.push(Object.assign({ t }, o)); }
    flush() { const e = this.ev; this.ev = []; return e; }
    foes() { return this.enemies.filter((e) => e.alive); }
    team() { return this.heroes.filter((h) => h.alive); }

    spawn(kind) {
      const d = D.ENEMIES[kind];
      const hp = Math.round(d.hp * (d.boss ? 1 : 1 + 0.07 * this.row));
      return { side: 'enemy', uid: this.uid++, kind, hp, max: hp, shield: 0, bleed: 0, stun: false, power: 0,
        step: d.boss ? 0 : this.rng.int(d.moves.length), alive: true, intent: null, enraged: false };
    }

    // ---------- turn flow ----------
    start() { this.beginTurn(true); return this.flush(); }

    beginTurn(first) {
      this.turn++; this.actions = D.ACTIONS; this.played = []; this.freeMove = this.has('loose'); this.refunded = false;
      if (!first) for (const h of this.heroes) { h.shield = 0; h.taunt = false; }
      for (const e of this.foes()) this.plan(e);
      this.emit('turn', { n: this.turn });
      this.draw();
      this.checkOver(); // Double Knot can win the fight during the draw
    }

    plan(e) {
      const list = this.moveList(e);
      let m = list[e.step % list.length]; e.step++;
      if (m.k === 'summon' && this.foes().length >= 3) m = { name: list[0].name, k: 'atk', v: 40 };
      e.intent = { name: m.name, k: m.k, v: this.moveValue(e, m) };
      if (m.k === 'atk') e.intent.target = this.rng.pick(this.team()).i;
    }
    moveList(e) { const d = D.ENEMIES[e.kind]; return e.enraged ? d.enraged : d.moves; }
    moveValue(e, m) { // enemies in later rooms hit harder; the boss is already tuned for its room
      return (m.k === 'atk' || m.k === 'sweep') && !D.ENEMIES[e.kind].boss ? Math.round(m.v * (1 + 0.05 * this.row)) : m.v;
    }
    intentDamage(e) { return e.intent.v + e.power; }

    get handSize() { return D.HAND + (this.has('pockets') ? 1 : 0); }

    draw() {
      const kinds = [];
      for (const h of this.team()) kinds.push([h.i, 0], [h.i, 1]);
      let guard = 60;
      while (kinds.length && guard-- && this.hand.filter((c) => c.skill < 2).length < this.handSize) {
        const [hero, skill] = this.rng.pick(kinds);
        const c = { uid: this.uid++, hero, skill, rank: 1 };
        this.hand.push(c); this.emit('draw', { card: c.uid, snap: this.snap() });
        this.settle();
      }
      this.grantUlts();
    }
    snap() { return this.hand.map((c) => ({ ...c })); }

    // Merge any two identical neighbours until none are left.
    settle() {
      for (let i = 0; i < this.hand.length - 1;) {
        const a = this.hand[i], b = this.hand[i + 1];
        if (a.skill < 2 && a.hero === b.hero && a.skill === b.skill && a.rank === b.rank && a.rank < 3) {
          a.rank++; this.hand.splice(i + 1, 1);
          this.emit('merge', { card: a.uid, eaten: b.uid, rank: a.rank, snap: this.snap() });
          this.charge(a.hero, 1);
          if (this.has('knot') && this.foes().length) this.hurt(this.rng.pick(this.foes()), 7);
          i = 0;
        } else i++;
      }
    }
    charge(i, n) {
      const h = this.heroes[i];
      if (!h.alive) return;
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

    // ---------- player actions ----------
    canAct() { return !this.over && this.actions > 0; }
    move(from, to) {
      if (this.over || from === to || !this.hand[from] || to < 0 || to >= this.hand.length) return null;
      if (!this.freeMove && this.actions < 1) return null;
      if (this.freeMove) this.freeMove = false; else this.actions--;
      const [c] = this.hand.splice(from, 1); this.hand.splice(to, 0, c);
      this.emit('moved', { card: c.uid, snap: this.snap() });
      this.settle(); this.grantUlts(); this.checkOver();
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
      if (!c || !this.canAct()) return null;
      const h = this.heroes[c.hero];
      this.actions--; this.hand.splice(idx, 1);
      const weave = this.weaveWith(c.hero); this.played.push(c.hero);
      this.emit('play', { card: c.uid, hero: c.hero, skill: c.skill, rank: c.rank, snap: this.snap(), ...this.landsOn(c, targetUid) });
      if (weave) this.emit('weave', { kind: weave });
      if (weave === 'patchwork') {
        for (const a of this.team()) this.shield(a, 8);
        if (this.has('motley')) for (const a of this.team()) this.charge(a.i, 1);
      }
      const st = this.stats(c, weave);
      if (c.skill === 2) { h.charge = 0; this.emit('charge', { hero: c.hero, v: 0 }); }
      this.cast(st, h, targetUid);
      if (c.skill < 2) this.charge(c.hero, 1);
      if (weave === 'solid' && this.has('mono') && !this.refunded) { this.refunded = true; this.actions++; this.played = []; }
      this.settle(); this.grantUlts(); this.checkOver();
      return this.flush();
    }

    // Final numbers for a card. The screen shows these and cast() uses them.
    stats(c, weave) {
      const def = D.HEROES[c.hero], s = c.skill === 2 ? def.ult : def.skills[c.skill];
      let m = weave === 'solid' ? 1.5 : 1;
      if (c.skill < 2) m *= 1 + 0.3 * (this.temper[c.hero + '-' + c.skill] || 0);
      if (c.skill < 2 && c.rank === 3 && this.has('gold')) m *= 1.35;
      const v = (x, k = 1) => (x === undefined ? 0 : Math.round((Array.isArray(x) ? x[c.rank - 1] : x) * m * k));
      const all = s.target === 'enemies';
      const healsAll = !!s.heal && c.rank >= s.healAllFrom;
      return {
        name: s.name, icon: s.icon, all,
        dmg: v(s.dmg, (this.has('whet') ? 1.15 : 1) * (all && this.has('oil') ? 1.35 : 1)),
        bleed: v(s.bleed, this.has('dye') ? 1.6 : 1),
        selfShield: v(s.selfShield), shield: v(s.shield),
        heal: healsAll ? 0 : v(s.heal), healAll: healsAll ? v(s.heal) : v(s.healAll),
        taunt: !!s.tauntFrom && c.rank >= s.tauntFrom, stunAll: !!s.stunAll,
      };
    }

    weakest() { return this.team().sort((a, b) => a.hp / a.max - b.hp / b.max)[0]; }
    landsOn(c, targetUid) { // enemies (uids) and heroes (indexes) a card will touch
      const st = this.stats(c), foes = this.foes(), all = this.team().map((h) => h.i);
      const one = foes.find((e) => e.uid === targetUid) || foes[0];
      return {
        foes: st.all || st.stunAll ? foes.map((e) => e.uid) : st.dmg && one ? [one.uid] : [],
        allies: st.shield || st.healAll ? all : st.heal ? [this.weakest().i] : [],
      };
    }

    cast(st, h, targetUid) {
      if (st.dmg) {
        const foes = this.foes();
        for (const e of st.all ? foes : [foes.find((x) => x.uid === targetUid) || foes[0]]) {
          if (!e) continue;
          const crit = this.has('eye') && this.rng.next() < 0.2;
          this.hurt(e, crit ? Math.round(st.dmg * 1.6) : st.dmg, { crit });
          if (st.bleed && e.alive) { e.bleed += st.bleed; this.emit('status', { uid: e.uid, bleed: e.bleed }); }
        }
      }
      if (st.selfShield) this.shield(h, st.selfShield);
      if (st.taunt) { h.taunt = true; this.emit('taunt', { hero: h.i }); }
      if (st.shield) for (const a of this.team()) this.shield(a, st.shield);
      if (st.stunAll) for (const e of this.foes()) { e.stun = true; this.emit('stun', { uid: e.uid }); }
      if (st.heal) this.heal(this.weakest(), st.heal);
      if (st.healAll) for (const a of this.team()) this.heal(a, st.healAll);
    }

    // ---------- effects ----------
    ref(u) { return u.side === 'hero' ? { hero: u.i } : { uid: u.uid }; }
    shield(u, n) { u.shield += n; this.emit('shield', { ...this.ref(u), v: u.shield, n }); }
    heal(u, n) { const b = u.hp; u.hp = Math.min(u.max, u.hp + n); this.emit('heal', { ...this.ref(u), n: u.hp - b, hp: u.hp }); }
    hurt(u, n, o = {}) {
      if (!u.alive || n <= 0) return;
      const soak = o.pierce ? 0 : Math.min(u.shield, n);
      u.shield -= soak; u.hp = Math.max(0, u.hp - (n - soak));
      this.emit('hit', { ...this.ref(u), n: n - soak, soak, hp: u.hp, shield: u.shield, crit: !!o.crit, kind: o.kind || 'hit' });
      if (u.hp <= 0) this.down(u);
      else if (u.side === 'enemy' && D.ENEMIES[u.kind].boss && !u.enraged && u.hp <= u.max / 2) {
        u.enraged = true; u.step = 0; u.power += 4; this.emit('enrage', { uid: u.uid });
      }
    }
    down(u) {
      u.alive = false; this.emit('down', this.ref(u));
      if (u.side === 'hero') {
        this.hand = this.hand.filter((c) => c.hero !== u.i); u.charge = 0;
        this.emit('hand', { snap: this.snap() });
        for (const e of this.foes()) { // intents aimed at a fallen hero pick someone else
          if (e.intent && e.intent.target === u.i && this.team().length) e.intent.target = this.rng.pick(this.team()).i;
        }
      }
    }
    checkOver() {
      if (this.over) return true;
      if (!this.team().length) this.over = 'lose'; else if (!this.foes().length) this.over = 'win';
      if (this.over) this.emit('over', { result: this.over });
      return !!this.over;
    }

    // ---------- enemy phase ----------
    endTurn() {
      if (this.over) return null;
      this.emit('enemyphase', {});
      if (this.trap && --this.trap.left === 0) {
        this.trap.left = this.trap.every;
        this.emit('trap', {});
        for (const e of this.foes()) this.hurt(e, this.trap.dmg * (this.has('wright') ? 3 : 1), { kind: 'trap' });
        for (const h of this.team()) if (h.shield <= 0) this.hurt(h, this.trap.dmg, { kind: 'trap' });
        if (this.checkOver()) return this.flush();
      }
      for (const e of this.foes()) e.shield = 0;
      for (const e of this.foes()) {
        if (!e.alive) continue;
        if (e.stun) { e.stun = false; this.emit('skip', { uid: e.uid }); }
        else this.act(e);
        if (this.checkOver()) return this.flush();
      }
      for (const e of this.foes()) if (e.bleed > 0) {
        this.hurt(e, e.bleed, { pierce: true, kind: 'bleed' });
        e.bleed = Math.floor(e.bleed * 0.6); this.emit('status', { uid: e.uid, bleed: e.bleed });
      }
      if (!this.checkOver()) this.beginTurn(false);
      return this.flush();
    }

    act(e) {
      const m = e.intent, wall = this.team().find((h) => h.taunt);
      const aim = m.k === 'sweep' ? this.team() : m.k === 'atk' ? [wall || this.heroes[m.target]] : [];
      this.emit('act', { uid: e.uid, k: m.k, name: m.name, hits: aim.map((h) => ({ hero: h.i, blocked: h.shield >= this.intentDamage(e) })) });
      if (m.k === 'atk' || m.k === 'sweep') {
        for (const h of aim) {
          if (!h || !h.alive || !e.alive) continue;
          const thorn = this.has('thorn') && h.shield > 0;
          this.hurt(h, this.intentDamage(e));
          if (thorn) this.hurt(e, 7);
        }
      } else if (m.k === 'guard') this.shield(e, m.v);
      else if (m.k === 'rally') { for (const x of this.foes()) x.power += m.v; this.emit('rally', { v: m.v }); }
      else if (m.k === 'fray') {
        for (let n = 0; n < m.v; n++) {
          const best = this.hand.filter((c) => c.skill < 2 && c.rank > 1).sort((a, b) => b.rank - a.rank)[0];
          if (!best) break;
          best.rank--; this.emit('fray', { card: best.uid, snap: this.snap() });
        }
      } else if (m.k === 'summon') { const n = this.spawn('rat'); n.power = e.power; this.enemies.push(n); this.emit('spawn', { uid: n.uid }); }
    }
  }

  g.RNG = RNG; g.Battle = Battle;
})(typeof window !== 'undefined' ? window : globalThis);
