// A run: the map, rewards, shops, events and saving. Plain data, so it can be stored as JSON.
(function (g) {
  const D = g.DATA;
  const ROWS = 7; // six rooms, then the boss

  function newRun(seed) {
    const rng = new g.RNG(seed);
    const run = { v: 1, seed, stage: 'map', row: -1, col: 0, thread: 0, patches: [], temper: {}, fights: 0,
      party: D.HEROES.map((h) => ({ hp: h.max, max: h.max })), map: makeMap(rng) };
    run.rng = rng.s;
    return run;
  }

  function makeMap(rng) {
    const kinds = [
      ['fight', 'fight'],
      ['fight', 'event', 'fight'],
      ['fight', 'elite', 'shop'],
      ['event', 'fight', 'rest'],
      ['elite', 'fight', 'fight'],
      ['rest', 'shop', 'rest'],
      ['boss'],
    ];
    const map = kinds.map((row, r) => (r === ROWS - 1 ? row : rng.shuffle(row)).map((kind) => ({ kind, to: [] })));
    for (let r = 0; r < ROWS - 1; r++) {
      const a = map[r], b = map[r + 1];
      a.forEach((n, i) => {
        const near = a.length === 1 ? 0 : Math.round((i / (a.length - 1)) * (b.length - 1));
        n.to = [near];
        if (b.length > 1) {
          const side = near + (rng.next() < 0.5 ? -1 : 1);
          n.to.push(side >= 0 && side < b.length ? side : near === 0 ? 1 : near - 1);
        }
        n.to = [...new Set(n.to)].sort();
      });
      b.forEach((_, j) => { // every room can be reached
        if (!a.some((n) => n.to.includes(j))) {
          const i = b.length === 1 ? 0 : Math.round((j / (b.length - 1)) * (a.length - 1));
          a[i].to.push(j); a[i].to.sort();
        }
      });
    }
    return map;
  }

  const withRng = (run, f) => { const r = new g.RNG(run.rng); const out = f(r); run.rng = r.s; return out; };
  const choices = (run) => (run.row < 0 ? run.map[0].map((_, i) => i) : run.map[run.row][run.col].to);
  const node = (run) => run.map[run.row][run.col];

  function enter(run, col) {
    run.row++; run.col = col;
    const k = node(run).kind;
    run.stage = k === 'fight' || k === 'elite' || k === 'boss' ? 'battle' : k;
    if (k === 'event') run.event = withRng(run, (r) => r.int(D.EVENTS.length));
    if (k === 'shop') run.shop = offers(run, 3).map((o) => ({ ...o, price: isRare(o) ? 60 : 40 }));
  }

  // The generator is copied, so reloading mid-fight replays the same fight.
  function makeBattle(run) {
    const rng = new g.RNG(run.rng ^ 0x9e3779b9);
    const k = node(run).kind;
    const pool = k === 'fight' ? (run.row < 2 ? 'easy' : run.row < 4 ? 'mid' : 'late') : k;
    return new g.Battle({ party: run.party, pack: rng.pick(D.PACKS[pool]), row: run.row, patches: run.patches, temper: run.temper, rng });
  }

  function finishBattle(run, b) {
    run.fights++;
    if (b.over === 'lose') { run.stage = 'lost'; return; }
    b.heroes.forEach((h, i) => { // the fallen get back up, badly hurt
      const p = run.party[i]; p.hp = h.alive ? h.hp : Math.round(p.max * 0.25);
    });
    if (run.patches.includes('kit')) healAll(run, 0.1);
    const k = node(run).kind;
    if (k === 'boss') { run.stage = 'won'; return; }
    run.gained = k === 'elite' ? 45 : withRng(run, (r) => 20 + r.int(9));
    run.thread += run.gained;
    run.offer = offers(run, 3, k === 'elite'); run.stage = 'reward';
  }

  const isRare = (o) => o.patch && !!D.PATCHES[o.patch].rare;
  function offers(run, n, rareFirst) {
    return withRng(run, (r) => {
      const left = r.shuffle(Object.keys(D.PATCHES).filter((p) => !run.patches.includes(p)));
      const rare = left.filter((p) => D.PATCHES[p].rare), common = left.filter((p) => !D.PATCHES[p].rare);
      const out = [];
      if (rareFirst && rare.length) out.push({ patch: rare.shift() });
      while (out.length < n) {
        const roll = r.next();
        if (roll < 0.3 || (!common.length && !rare.length)) {
          const key = r.int(3) + '-' + r.int(2);
          if (!out.some((o) => o.temper === key)) out.push({ temper: key });
        } else if ((roll < 0.4 && rare.length) || !common.length) out.push({ patch: rare.shift() });
        else out.push({ patch: common.shift() });
      }
      return out;
    });
  }
  function describe(o) {
    if (o.patch) return { ...D.PATCHES[o.patch], kind: 'Patch' };
    const [h, s] = o.temper.split('-').map(Number), hero = D.HEROES[h];
    return { name: 'Temper: ' + hero.skills[s].name, text: hero.name + "'s " + hero.skills[s].name + ' is 30% stronger.', kind: 'Temper', hero: h };
  }
  function take(run, o) {
    if (o.temper) { run.temper[o.temper] = (run.temper[o.temper] || 0) + 1; return; }
    if (run.patches.includes(o.patch)) return;
    run.patches.push(o.patch);
    if (o.patch === 'wool') for (const p of run.party) { const n = Math.round(p.max * 0.15); p.max += n; p.hp += n; }
  }
  const healAll = (run, f) => { for (const p of run.party) p.hp = Math.min(p.max, p.hp + Math.round(p.max * f)); };
  const hurtAll = (run, f) => { for (const p of run.party) p.hp = Math.max(1, p.hp - Math.round(p.max * f)); };

  function chooseEvent(run, i) { // returns a line describing what happened
    const opt = D.EVENTS[run.event].options[i], d = opt.do, said = [];
    if (opt.cost) { if (run.thread < opt.cost) return null; run.thread -= opt.cost; said.push('You lost ' + opt.cost + ' thread.'); }
    if (d.hurt) { hurtAll(run, d.hurt); said.push('Everyone lost health.'); }
    if (d.heal) { healAll(run, d.heal); said.push('Everyone feels better.'); }
    if (d.thread) { run.thread += d.thread; said.push('You gained ' + d.thread + ' thread.'); }
    if (d.gamble) {
      if (withRng(run, (r) => r.next() < 0.5)) { healAll(run, 0.4); said.push('Warm water rises. Everyone heals.'); }
      else { hurtAll(run, 0.12); said.push('It was not water. Everyone is hurt.'); }
    }
    const give = d.give ? { patch: d.give } : null;
    if (give && run.patches.includes(d.give)) { run.thread += 30; said.push('You already have it, so you sold it for 30 thread.'); }
    else if (give) { take(run, give); said.push('You gained ' + describe(give).name + '.'); }
    if (d.patch) {
      const o = offers(run, 1, d.patch === 'rare')[0];
      take(run, o); said.push('You gained ' + describe(o).name + '. ' + describe(o).text);
    }
    run.stage = 'map';
    return said.join(' ') || 'You leave it be.';
  }

  g.Run = { ROWS, newRun, choices, node, enter, makeBattle, finishBattle, offers, describe, take, isRare, healAll, chooseEvent, withRng };
})(typeof window !== 'undefined' ? window : globalThis);
