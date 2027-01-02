// The player's save: heroes, levels, gear, stage progress and rewards. No drawing in here.
(function (g) {
  const D = g.DATA, S = g.STORY;
  // How tough enemies are across the whole game. Health sets how long fights last, damage how much each hit hurts.
  // The damage a team takes in a fight follows the two multiplied together: 0.6 x 0.39 is about a quarter.
  const DIFFICULTY = { hp: 0.6, dmg: 0.39 };
  const HARD = 2.1, CAP = [10, 20, 30, 40, 50];
  const HARD_SETS = ['knot', 'oil', 'pockets', 'gold', 'motley', 'mono'];

  const newHero = (lv = 1) => ({ lv, xp: 0, asc: 0, skill: [1, 1, 1], gear: D.SLOTS.map(() => 0) });
  const newSave = () => ({ v: 2, coin: 200, tome: 2, silk: 1, seal: 0, ...(S.GEM ? { gem: 0 } : {}), heroes: Object.fromEntries((D.START || [0, 1]).map((i) => [i, newHero()])), team: [...(D.START || [0, 1])], gear: [], next: 1, map: S.MAPV || 1, luck: {}, stars: {}, chests: {}, seen: {}, seed: (Math.random() * 2 ** 32) >>> 0 });

  // ---------- winning heroes over ----------
  // Some stages can bring a hero along (st.drops). The chance goes up with every win that does not, so nobody waits for ever. A hero you already have grows closer instead: up to 5 times.
  const BOND = { max: 5, stat: 0.03, chance: 25, step: 15, coin: 400, silk: 3, look: 3 }; // look: the copy that brings the outfit
  const chance = (sv, i) => Math.min(100, BOND.chance + BOND.step * ((sv.luck || {})[i] || 0));
  const from = (i) => LIST.find((s) => s.drops === i); // where a hero can be won over
  function drop(sv, st, rng, team) {
    if (st.drops === undefined) return null; const i = st.drops, was = chance(sv, i), got = rng.next() * 100 < was, out = { i, chance: was, got, fresh: false, bond: 0 }; sv.luck = sv.luck || {};
    if (!got) { sv.luck[i] = (sv.luck[i] || 0) + 1; out.next = chance(sv, i); return out; } sv.luck[i] = 0;
    if (!sv.heroes[i]) { bring(sv, i, team); out.fresh = true; } else if ((sv.heroes[i].bond || 0) < BOND.max) out.bond = sv.heroes[i].bond = (sv.heroes[i].bond || 0) + 1; else { out.full = true; sv.coin += BOND.coin; sv.silk += BOND.silk; }
    return out;
  }
  function bring(sv, i, team = sv.team) { const lv = Math.max(1, Math.max(...team.map((k) => sv.heroes[k].lv)) - 1); sv.heroes[i] = { ...newHero(lv), asc: CAP.findIndex((c) => c >= lv) }; if (sv.team.length < 3) sv.team.push(i); } // newcomers arrive close to the team's level
  // A chapter that has been given another stage in the middle: moves what an older save remembers to where it belongs now.
  function update(sv) {
    if (sv && S.GEM && sv.gem === undefined) { sv.gem = 0; for (const st of LIST) if (cleared(sv, st.id)) sv.gem += glow(st); } // somebody who was here before there were any gets what the stages would have paid
    if (sv) refit(sv); if (!sv || !S.MAPV || (sv.map || 1) >= S.MAPV) return sv; for (const [from, to] of S.MOVED) for (const box of [sv.stars, sv.seen]) for (const p of ['', 'h', 'b']) if (box[p + from] !== undefined) { box[p + to] = box[p + from]; delete box[p + from]; }
    sv.map = S.MAPV; sv.luck = sv.luck || {}; return sv;
  }

  // ---------- stages ----------
  const stages = () => S.CHAPTERS.flatMap((c) => c.stages.map((s, n) => ({ ...s, ch: c.id, n, g: (c.from === undefined ? (c.id - 1) * (S.PER || 10) : c.from) + n, dark: !!(s.dark || c.dark), id: c.id + '-' + (n + 1) })));
  const LIST = stages();
  const stage = (id) => LIST.find((s) => s.id === id) || drill(id) || floor(id) || tale(id);
  const key = (id, hard) => (hard ? 'h' : '') + id;
  const starsOf = (sv, id, hard) => sv.stars[key(id, hard)] || 0;
  const count = (bits) => (bits & 1) + ((bits >> 1) & 1) + ((bits >> 2) & 1);
  const cleared = (sv, id, hard) => (starsOf(sv, id, hard) & 1) === 1;
  const hardOpen = (sv, ch) => LIST.filter((s) => s.ch === ch).every((s) => cleared(sv, s.id));
  function open(sv, id, hard) {
    const i = LIST.findIndex((s) => s.id === id);
    if (hard && !hardOpen(sv, LIST[i].ch)) return false;
    return i === 0 || (hard && LIST[i].n === 0) || cleared(sv, LIST[i - 1].id, hard);
  }
  const current = (sv, hard) => LIST.find((s) => !cleared(sv, s.id, hard) && open(sv, s.id, hard)) || null;
  const chapterOpen = (sv, ch) => open(sv, LIST.find((s) => s.ch === ch).id);
  const chapterStars = (sv, ch, hard) => LIST.filter((s) => s.ch === ch).reduce((n, s) => n + count(starsOf(sv, s.id, hard)), 0);
  const factor = (st, hard) => st.k * (hard ? HARD : 1);
  const recommended = (st, hard, size = 3) => Math.round((size < (st.crew || 0) ? size / st.crew : 1) * (hard ? (st.ch === 1 ? 800 + st.n * 65 : 1750 + st.n * 80) : st.power) * Math.sqrt(DIFFICULTY.hp * DIFFICULTY.dmg) / 10) * 10;

  // ---------- heroes ----------
  const xpNeed = (lv) => 50 + 30 * lv;
  const cap = (h) => CAP[h.asc];
  const item = (sv, id) => sv.gear.find((x) => x.id === id);
  // A piece of gear is for one thing (main), and rarer ones bring extras. Luck comes in smaller helpings than the rest
  const mainOf = (it) => it.main || D.SLOTS[it.slot].stats[0], itemStat = (it, plus = it.plus) => Math.round((D.RARITY[it.rar].base + D.RARITY[it.rar].step * plus) * (mainOf(it) === 'luck' ? 0.55 : 1) * 10) / 10;
  const sums = (its) => { const t = { atk: 0, max: 0, def: 0, luck: 0, spirit: 0 }, n = {}; for (const it of its) { t[mainOf(it)] += itemStat(it); for (const [k, v] of it.extra || []) t[k] += v; n[it.set] = (n[it.set] || 0) + 1; } const sets = {}; for (const k in n) { const d = D.SETS[k], c = d ? Math.floor(n[k] / d.n) : 0; if (c) { sets[k] = d.n === 4 ? 1 : c; for (const q in d.stat || {}) t[q] += d.stat[q] * c; } } return { t, sets, n }; }; // everything somebody is wearing, added up
  const worn = (sv, h) => h.gear.map((id) => id && item(sv, id)).filter(Boolean);
  function stats(sv, i, h = sv.heroes[i]) {
    const d = D.HEROES[i], grow = (1 + 0.06 * (h.lv - 1)) * (1 + 0.1 * h.asc) * (1 + BOND.stat * (h.bond || 0)), out = {};
    const w = sums(worn(sv, h)), bonus = w.t; out.sets = w.sets; out.luck = Math.round((5 + bonus.luck) * 10) / 10; out.spirit = Math.round(bonus.spirit * 10) / 10;
    out.max = Math.round(d.max * grow * (1 + bonus.max / 100)); out.atk = Math.round(d.atk * grow * (1 + bonus.atk / 100));
    out.def = Math.round(d.def * (1 + 0.03 * (h.lv - 1)) * (1 + 0.05 * h.asc) * (1 + bonus.def / 100));
    out.power = Math.round((out.max * 0.7 + out.atk * 1.6 + out.def * 0.8) * (1 + 0.05 * (h.skill[0] + h.skill[1] + h.skill[2] - 3)) * (1 + 0.006 * bonus.luck + 0.003 * bonus.spirit) * 0.4);
    return out;
  }
  const teamPower = (sv, team = sv.team) => team.reduce((n, i) => n + stats(sv, i).power, 0);
const setsOf = (sv, i) => sums(worn(sv, sv.heroes[i])); // t: the totals, sets: which are complete (and how often), n: how many pieces of each
  const activeSets = (sv, team = sv.team) => [...new Set(team.flatMap((i) => Object.keys(setsOf(sv, i).sets)))];

  function gainXp(h, n) { // returns levels gained
    const from = h.lv; if (h.lv >= cap(h)) return 0;
    h.xp += n; while (h.lv < cap(h) && h.xp >= xpNeed(h.lv)) { h.xp -= xpNeed(h.lv); h.lv++; }
    if (h.lv >= cap(h)) h.xp = 0;
    return h.lv - from;
  }
  const TOME = 120;
  const canStudy = (sv, i) => sv.tome > 0 && sv.heroes[i].lv < cap(sv.heroes[i]);
  function study(sv, i) { if (!canStudy(sv, i)) return -1; sv.tome--; return gainXp(sv.heroes[i], TOME); }
  const ascCost = (h) => (h.asc >= CAP.length - 1 ? null : { seal: 1 + h.asc, coin: 400 * (h.asc + 1) });
  const canAscend = (sv, i) => { const h = sv.heroes[i], c = ascCost(h); return !!c && h.lv >= cap(h) && sv.seal >= c.seal && sv.coin >= c.coin; };
  function ascend(sv, i) { if (!canAscend(sv, i)) return false; const h = sv.heroes[i], c = ascCost(h); sv.seal -= c.seal; sv.coin -= c.coin; h.asc++; return true; }
  const SKILL_MAX = 6;
  const skillCost = (lv) => (lv >= SKILL_MAX ? null : { silk: lv, coin: 80 * lv });
  const canTrain = (sv, i, k) => { const c = skillCost(sv.heroes[i].skill[k]); return !!c && sv.silk >= c.silk && sv.coin >= c.coin; };
  function train(sv, i, k) { if (!canTrain(sv, i, k)) return false; const c = skillCost(sv.heroes[i].skill[k]); sv.silk -= c.silk; sv.coin -= c.coin; sv.heroes[i].skill[k]++; return true; }

  // ---------- gear ----------
  const PLUS_MAX = 10;
  const itemName = (it) => D.SETS[it.set].name + ' ' + D.SLOTS[it.slot].noun + (it.plus ? ' +' + it.plus : '');
  const wearer = (sv, id) => { const k = Object.keys(sv.heroes).find((i) => sv.heroes[i].gear.includes(id)); return k === undefined ? null : +k; };
  const plusCost = (it) => (it.plus >= PLUS_MAX ? null : 30 * (it.plus + 1) * (it.rar + 1));
  const canEnhance = (sv, it) => { const c = plusCost(it); return c !== null && sv.coin >= c; };
  // Every third plus, one of the extras grows. A piece without any gets its first one
  function grow(it, rng) { it.extra = it.extra || []; if (!Object.keys(D.EXTRA).length) return null; const roll = (k) => { const [a, b] = D.EXTRA[k]; return a + rng.int(b - a + 1); }; if (it.extra.length < 1) { const k = rng.pick(Object.keys(D.EXTRA).filter((x) => x !== mainOf(it))); it.extra.push([k, roll(k)]); return { k, fresh: true }; } const e = rng.pick(it.extra), n = roll(e[0]); e[1] += n; return { k: e[0], n }; }
  function enhance(sv, it) { if (!canEnhance(sv, it)) return false; sv.coin -= plusCost(it); it.plus++; return it.plus % 3 === 0 ? { grew: grow(it, new g.RNG((it.id * 7919 + it.plus * 104729) >>> 0)) } : { grew: null }; } // the same piece always grows in the same way, whenever it is done
  function finish9(it, rng) { const slot = D.SLOTS[it.slot]; if (!it.main && slot.stats.length > 1) it.main = rng.pick(slot.stats); it.extra = it.extra || []; const free = Object.keys(D.EXTRA).filter((k) => k !== mainOf(it)); while (it.extra.length < it.rar && free.length) { const k = free.splice(rng.int(free.length), 1)[0], [a, b] = D.EXTRA[k]; it.extra.push([k, a + rng.int(b - a + 1)]); } return it; } // what a piece is for, and one extra for every step in rarity
  function refit(sv) { // a save from before there were six sockets: everything that was found keeps its place, and gets its extras
    for (const h of Object.values(sv.heroes)) while (h.gear.length < D.SLOTS.length) h.gear.push(0); if (!sv.heroes || sv.fit >= 6) return; for (const it of sv.gear) if (!it.extra) { const rng = new g.RNG((it.id * 7919 + 13) >>> 0); finish9(it, rng); for (let p = 3; p <= it.plus; p += 3) grow(it, rng); } sv.fit = 6;
  }
  const worth = (it) => 25 * (it.rar + 1) ** 2 + Math.round(0.5 * 30 * (it.rar + 1) * it.plus * (it.plus + 1) / 2);
  function sell(sv, id) { const it = item(sv, id); if (!it || wearer(sv, id) !== null) return 0; sv.gear = sv.gear.filter((x) => x !== it); sv.coin += worth(it); return worth(it); }
  function equip(sv, i, id) { // taking a worn piece moves it over from the other hero
    const it = item(sv, id); if (!it) return; const w = wearer(sv, id); if (w !== null) sv.heroes[w].gear[it.slot] = 0; sv.heroes[i].gear[it.slot] = id;
  }
  const unequip = (sv, i, slot) => { sv.heroes[i].gear[slot] = 0; };
  // What a stat is worth to somebody. Healers care about spirit, everybody else about hitting things
  const cares = (i) => { const d = D.HEROES[i], heals = [...d.skills, d.ult].filter((x) => x.heal || x.healAll || x.shield).length; return { atk: 1.25, max: 0.9, def: 0.75, luck: 1.35, spirit: heals > 1 ? 0.9 : heals ? 0.45 : 0.05 }; };
  const EFFECT = { quilt: 4, bobbin: 9, thorn: 5, loose: 7, wick: 2, gold: 26, oil: 22, leech: 30, encore: 34, knock: 26, soup: 24, candle: 30, pick: 12, umbrella: 14, dye: 4, pockets: 28, knot: 20, mono: 24, motley: 18 };
  const value = (its, w) => { const { t, sets } = sums(its); let v = 0; for (const k in t) v += t[k] * w[k]; for (const k in sets) v += (EFFECT[k] || 0) * sets[k]; return v; };
  function equipBest(sv, i) { // the best that is free, sets included; it never strips another hero
    const w = cares(i), mine = D.SLOTS.map((_, slot) => sv.gear.filter((x) => x.slot === slot && [null, i].includes(wearer(sv, x.id)))), solo = (it) => { let v = itemStat(it) * w[mainOf(it)]; for (const [k, n] of it.extra || []) v += n * w[k]; return v; }, top = (list) => list.reduce((a, b) => (!a || solo(b) > solo(a) ? b : a), null), best = mine.map(top); let win = best.filter(Boolean), score = value(win, w);
    const force = (base, set, need, held) => { const c = base.map((x, slot) => (held.has(slot) ? null : { slot, it: top(mine[slot].filter((q) => q.set === set)) })).filter((x) => x && x.it).sort((a, b) => (solo(b.it) - (base[b.slot] ? solo(base[b.slot]) : 0)) - (solo(a.it) - (base[a.slot] ? solo(base[a.slot]) : 0))).slice(0, need); if (c.length < need) return null; const out = base.slice(); c.forEach((x) => { out[x.slot] = x.it; held.add(x.slot); }); return out; };
    const have = Object.keys(D.SETS).filter((k) => mine.flat().filter((x) => x.set === k).length >= 2), look = (o) => { if (!o) return; const v = value(o.filter(Boolean), w); if (v > score + 0.01) { score = v; win = o.filter(Boolean); } };
    for (const a of have) { const held = new Set(), one = force(best, a, D.SETS[a].n, held); look(one); if (one) for (const b of have) { const h2 = new Set(held), two = force(one, b, D.SETS[b].n, h2); look(two); if (two && D.SETS[a].n + D.SETS[b].n < 6) for (const c of have) look(force(two, c, D.SETS[c].n, new Set(h2))); } }
    sv.heroes[i].gear = D.SLOTS.map((_, slot) => { const it = win.find((x) => x.slot === slot); return it ? it.id : 0; });
  }
  const GEAR_ODDS = [[62, 32, 6, 0], [45, 38, 15, 2], [28, 42, 25, 5], [15, 40, 34, 11], [0, 34, 44, 22]];
  function makeItem(sv, rng, sets, luck) {
    const odds = GEAR_ODDS[luck]; let r = rng.next() * 100, rar = 0; while (r >= odds[rar]) r -= odds[rar++];
    const it = finish9({ id: sv.next++, slot: rng.int(D.SLOTS.length), set: rng.pick(sets), rar, plus: 0 }, rng); sv.gear.push(it); return it;
  }
  const stageSets = (st, hard) => (hard ? [HARD_SETS[st.n % 6], HARD_SETS[(st.n + 1) % 6]] : st.sets);

  // ---------- for testers: fills in every stage before this one, as if it had been won ----------
  function skipTo(sv, id) {
    for (const st of LIST) { if (st.id === id) return; if (cleared(sv, st.id)) continue; if (st.early) join(sv, st); if (st.drops !== undefined && !sv.heroes[st.drops]) bring(sv, st.drops); const b = battle(sv, st.id); b.over = 'win'; b.turn = st.turns; sv.seen['b' + st.id] = 1; finish(sv, st.id, false, b); }
  }

  // ---------- sunstones: crumbs of the sun that fell and set hard. The story, the tower and the calendar give them; jars cost them ----------
  const GLOW = { stage: 20, chapter: 100, drill: 20 }, lastOf = (st) => !LIST.some((x) => x.ch === st.ch && x.n > st.n);
  function glow(st) { return !S.GEM || !st.ch ? 0 : GLOW.stage + (lastOf(st) ? GLOW.chapter : 0); }

  // ---------- the tower: one floor after another, and every one of them pays once ----------
  const TOWER = S.TOWER || null, FLOORS = TOWER ? TOWER.bands.flatMap((b, n) => b.waves.map((w, i) => ({ band: b, lv: n * 5 + i + 1, waves: w, boss: i === 4 }))) : [];
  const floorPower = (n) => Math.round((1500 + 55 * (n - 1) + 0.55 * (n - 1) ** 2) / 10) * 10; // what is suggested: 1500 at the door
  function towerGives(n) { const k = n % 10, o = {}; o.coin = 300 + 40 * n; if (n % 5 === 0) { o.gem = n % 10 === 0 ? 200 : 100; o.gear = 1; o.seal = 1 + Math.floor(n / 20); } else if (k === 1 || k === 6) o.tome = 10 + Math.floor(n / 2); else if (k === 2 || k === 7) o.silk = 8 + Math.floor(n / 3); else if (k === 3 || k === 8) o.coin += 900 + 60 * n; else o.seal = 2 + Math.floor(n / 12); return o; }
  function floor(id) { const m = /^u:(\d+)$/.exec(id || ''), f = m && FLOORS[+m[1] - 1]; if (!f) return undefined; const b = f.band, n = f.lv; return { id, floor: n, lv: n, n, ch: 0, g: 20 + n, boss: f.boss, name: 'Floor ' + n, place: b.place, arena: b.arena, waves: f.waves, k: floorK(n) * (b.ease || 1) * (f.boss ? b.top || 1 : 1), power: floorPower(n) / Math.sqrt(DIFFICULTY.hp * DIFFICULTY.dmg), crew: 3, turns: 14, sets: b.sets, luck: n > 25 ? 4 : 3, gives: towerGives(n), ...b.rule, ...(b.only || {})[(n - 1) % 5 + 1] }; }
  const floorK = (n) => floorPower(n) * 0.0092; // enemies grow with what is suggested
  const climbed = (sv) => (sv.tower || {}).top || 0, towerOpen = (sv) => !!TOWER && cleared(sv, TOWER.after), bandOf = (n) => TOWER.bands[Math.floor((n - 1) / 5)];
  const floorOpen = (sv, n) => towerOpen(sv) && n === climbed(sv) + 1 && n <= FLOORS.length && (!bandOf(n).needs || cleared(sv, bandOf(n).needs));
  function finishFloor(sv, id, b, team = sv.team) {
    const st = floor(id), out = { win: b.over === 'win', xp: [], items: [], coin: 0, tome: 0, silk: 0, seal: 0, gem: 0 }; if (!out.win || !floorOpen(sv, st.lv)) { out.win = false; return out; }
    sv.tower = { ...(sv.tower || {}), top: st.lv }; const rng = new g.RNG(sv.seed); rng.next(); rng.next(); sv.seed = (rng.next() * 2 ** 32) >>> 0; if (st.gives.gear) out.items.push(makeItem(sv, rng, st.sets, st.luck));
    for (const k of ['coin', 'tome', 'silk', 'seal', 'gem']) { out[k] = st.gives[k] || 0; sv[k] = (sv[k] || 0) + out[k]; } const xp = 400 + 30 * st.lv; for (const i of team) { const before = sv.heroes[i].lv, up = gainXp(sv.heroes[i], xp); out.xp.push({ i, xp, from: before, to: before + up }); } return out;
  }

  // ---------- memories: six stages for every hero, played by that hero alone. At the end there is a copy of them ----------
  const TALES = S.TALES || {}, TALE = { gem: 20, last: 100, coin: 400, tome: 4, silk: 3 }, heroOf = (key9) => D.HEROES.findIndex((d) => d.id === key9);
  function tale(id) { const m = /^p:(\w+)-(\d)$/.exec(id || ''), T = m && TALES[m[1]], s = T && T.stages[+m[2] - 1]; if (!s) return undefined; const n = +m[2]; return { ...s, id, tale: m[1], i: heroOf(m[1]), n: n - 1, lv: n, ch: 0, g: T.lv, crew: 1, turns: 14, power: 1, sets: [], hero: T.lv + n - 1, last: n === T.stages.length }; }
  const told = (sv, key9) => ((sv.tales || {})[key9] || 0), taleOpen = (sv, key9) => !!TALES[key9] && (TALES[key9].own ? !!sv.heroes[heroOf(key9)] : cleared(sv, TALES[key9].after)), tellable = (sv, id) => { const s = tale(id); return !!s && taleOpen(sv, s.tale) && s.lv <= told(sv, s.tale) + 1; };
  function asThen(sv, st) { const lv = st.hero, then = { ...newHero(lv), asc: CAP.findIndex((c) => c >= lv), skill: [1, 1, 1].map(() => Math.min(SKILL_MAX, 1 + Math.floor(lv / 9))) }, own = sv.heroes[st.i], a = stats(sv, st.i, then), b = own ? stats(sv, st.i) : null; return b && b.power > a.power ? { h: own, s: b, own: true } : { h: then, s: a, own: false }; } // as strong as they were then, or as strong as yours is, if that is more
  function finishTale(sv, id, b) {
    const st = tale(id), out = { win: b.over === 'win', first: false, coin: 0, tome: 0, silk: 0, seal: 0, gem: 0, items: [], xp: [] }; if (!out.win) return out; out.first = st.lv > told(sv, st.tale); if (!out.first) return out;
    sv.tales = { ...(sv.tales || {}), [st.tale]: st.lv }; Object.assign(out, { coin: TALE.coin, tome: TALE.tome, silk: TALE.silk, gem: st.last ? TALE.last : TALE.gem }); for (const k of ['coin', 'tome', 'silk', 'gem']) sv[k] = (sv[k] || 0) + out[k]; if (st.last) out.copy = copy(sv, st.i); return out;
  }

  // ---------- Nim's jars. One a day is free. What is in them, and how likely, is in kept/tower.js, and the page shows the same numbers ----------
  const JARS = S.JARS || null, jarsOpen = (sv) => !!JARS && cleared(sv, JARS.after), freeJar = (sv, now) => jarsOpen(sv) && (sv.jars || {}).day !== dayOf(now);
  const eventOn = () => JARS && JARS.event && JARS.event.heroes.every((k) => heroOf(k) >= 0) ? JARS.event : null;
  const inJars = (sv) => D.HEROES.map((d, i) => i).filter((i) => !(eventOn() && eventOn().heroes.includes(D.HEROES[i].id)) && (sv.heroes[i] || (from(i) && cleared(sv, from(i).id)))); // only people you have met
  const jarOdds = () => { const o = { ...JARS.odds }, e = eventOn(); if (e) { o.event = e.odds; o.coin -= e.odds; } return o; };
  const jarCost = (sv, n, now) => (n === 1 && freeJar(sv, now) ? 0 : n === 10 ? JARS.ten : n * JARS.price);
  function openJars(sv, n, now) { // n: 1 or 10. Gives back what was in them, or nothing if there is not enough to pay with
    const cost = jarCost(sv, n, now); if (!jarsOpen(sv) || (n !== 1 && n !== 10) || (sv.gem || 0) < cost) return null; const J = sv.jars = sv.jars || { n: 0, dry: 0, far: 0 }, rng = new g.RNG(sv.seed), odds = jarOdds(), e = eventOn(), out = []; rng.next(); rng.next(); if (!cost) J.day = dayOf(now); else sv.gem -= cost;
    for (let q = 0; q < n; q++) {
      J.n++; let roll = rng.next() * 100, kind = Object.keys(odds).find((k) => (roll -= odds[k]) < 0) || 'coin'; if (e && (J.far || 0) + 1 >= e.sure) kind = 'event'; else if (J.dry + 1 >= JARS.sure && kind !== 'event') kind = 'hero'; const it = { kind };
      if (kind === 'event' || kind === 'hero') { const sure = e && kind === 'event' && (J.far || 0) + 1 >= e.sure && e.heroes.includes(J.wish), i = kind === 'event' ? heroOf(sure ? J.wish : rng.pick(e.heroes)) : rng.pick(inJars(sv)); J.dry = 0; if (kind === 'event') J.far = 0; else J.far = (J.far || 0) + 1; it.i = i; const had = { coin: sv.coin, silk: sv.silk }; it.copy = copy(sv, i); if (it.copy.full) { sv.coin = had.coin; sv.silk = had.silk; sv.gem += JARS.again; it.gem = JARS.again; } }
      else { J.dry++; J.far = (J.far || 0) + 1; if (kind === 'gear') { const sets = [...new Set(LIST.filter((s) => cleared(sv, s.id)).flatMap((s) => s.sets))]; it.item = makeItem(sv, rng, sets, 3); } else { it.n = JARS.gives[kind]; sv[kind] += it.n; } } out.push(it);
    }
    sv.seed = (rng.next() * 2 ** 32) >>> 0; return out;
  }

  // ---------- energy: what training costs. It comes back by itself, and a lost fight costs nothing ----------
  const ENERGY = { max: 60, every: 240000, run: 4 }; // one every four minutes: an empty bar is full again in four hours, and is fifteen fights
  function energy(sv, now = Date.now()) {
    const e = sv.energy = sv.energy || { v: ENERGY.max, at: now }; if (now < e.at) e.at = now; // somebody has turned the clock back
    if (e.v >= ENERGY.max) { e.at = now; return e.v; } const n = Math.floor((now - e.at) / ENERGY.every); if (n > 0) { e.v = Math.min(ENERGY.max, e.v + n); e.at = e.v >= ENERGY.max ? now : e.at + n * ENERGY.every; } return e.v;
  }
  const nextEnergy = (sv, now = Date.now()) => (energy(sv, now) >= ENERGY.max ? 0 : ENERGY.every - (now - sv.energy.at)); // how long until the next one
  function spend(sv, n, now = Date.now()) { if (energy(sv, now) < n) return false; sv.energy.v -= n; return true; }

  // ---------- one more copy of a hero, however it was come by ----------
  function copy(sv, i) { if (!sv.heroes[i]) { bring(sv, i); return { i, fresh: true }; } const h = sv.heroes[i]; if ((h.bond || 0) < BOND.max) { h.bond = (h.bond || 0) + 1; return { i, bond: h.bond }; } sv.coin += BOND.coin; sv.silk += BOND.silk; return { i, full: true }; }

  // ---------- the calendar: 28 days, and then it starts again. Missing a day only means that the card waits ----------
  const DAILY = [{ coin: 300 }, { tome: 3 }, { silk: 3 }, { gem: 50 }, { coin: 500 }, { tome: 4 }, { gem: 100, seal: 1, big: 1 }, { silk: 4 }, { coin: 600 }, { gem: 50 }, { energy: 40 }, { silk: 4 }, { coin: 700 }, { gem: 100, item: 2, big: 1 }, { tome: 6 }, { coin: 800 }, { gem: 50 }, { energy: 50 }, { tome: 6 }, { coin: 900 }, { gem: 100, seal: 2, big: 1 }, { silk: 6 }, { tome: 8 }, { gem: 50 }, { energy: 60 }, { silk: 7 }, { tome: 10 }, { copy: 1, gem: 100, big: 1 }];
  const dayOf = (now = Date.now()) => { const d = new Date(now), p = (n) => String(n).padStart(2, '0'); return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()); };
  const daily = (sv, now) => { const d = sv.daily || { n: 0, last: '' }, ready = dayOf(now) > d.last, n = d.n % DAILY.length; return { ready, at: n, got: !ready && !n && d.n ? DAILY.length : n }; }; // at: the next one to open, from 0. got: how many on this card are open
  function claimDaily(sv, pick, now) {
    const d = daily(sv, now); if (!d.ready) return null; const r = DAILY[d.at], out = { day: d.at + 1, ...r }; if (r.copy) { if (!sv.heroes[pick]) return null; out.hero = copy(sv, pick); }
    sv.daily = { n: ((sv.daily || {}).n || 0) + 1, last: dayOf(now) }; for (const k of ['coin', 'tome', 'silk', 'seal', 'gem']) if (r[k]) sv[k] = (sv[k] || 0) + r[k]; if (r.energy) { energy(sv, now); sv.energy.v += r.energy; }
    if (r.item !== undefined) { const rng = new g.RNG(sv.seed); sv.seed = (rng.next() * 2 ** 32) >>> 0; out.piece = makeItem(sv, rng, [...new Set(LIST.flatMap((s) => s.sets))], 2); out.piece.rar = Math.max(out.piece.rar, r.item); finish9(out.piece, rng); } return out;
  }

  // ---------- training: four schools, ten levels each ----------
  const DRILL = { luck: [0, 0, 1, 1, 2, 2, 2, 3, 3, 4], k: [2.9, 3.4, 4.1, 5.0, 6.0, 7.2, 8.8, 10.8, 13.2, 16], power: [200, 300, 380, 440, 520, 640, 780, 920, 1200, 1600], turns: 12, gives: { tome: [3, 4, 5, 6, 8, 10, 12, 14, 17, 20], silk: [2, 3, 4, 5, 6, 8, 10, 12, 14, 17], coin: [350, 500, 700, 950, 1250, 1600, 2000, 2450, 2950, 3500], seal: [1, 1, 1, 2, 2, 2, 3, 3, 4, 5] } };
  const SCHOOLS = S.SCHOOLS || [];
  function drill(id) { const m = /^t:(\w+)-(\d+)$/.exec(id || ''); if (!m) return undefined; const s = SCHOOLS.find((x) => x.id === m[1]), n = +m[2] - 1; if (!s || !s.waves[n]) return undefined; return { id, drill: s.id, lv: n + 1, n, ch: 0, g: n * 3, name: s.name + ' ' + (n + 1), place: s.place, arena: s.arena, waves: s.waves[n], k: DRILL.k[n], power: DRILL.power[n] / Math.sqrt(DIFFICULTY.hp * DIFFICULTY.dmg), crew: 3, turns: DRILL.turns, sets: s.sets ? s.sets[n] : [], luck: DRILL.luck[n], gives: { [s.gives]: s.gives === 'gear' ? 1 : DRILL.gives[s.gives][n] } }; }
  const reached = (sv, sid) => ((sv.drill || {})[sid] || {}).top || 0; // the highest level that has been won
  const schoolOpen = (sv, s) => cleared(sv, s.after);
  function drillOpen(sv, sid, lv) { const s = SCHOOLS.find((x) => x.id === sid); return schoolOpen(sv, s) && lv <= reached(sv, sid) + 1 && lv <= s.waves.length && (!s.needs || !s.needs[lv] || cleared(sv, s.needs[lv])); }
  const swift = (sv, sid, lv) => !!(((sv.drill || {})[sid] || {}).clean || {})[lv]; // won once without anybody falling: it can be finished at once from then on
  function finishDrill(sv, id, b, team = sv.team) { // b: the fight, or nothing for one that is only being repeated
    const st = drill(id), out = { win: !b || b.over === 'win', xp: [], coin: 0, tome: 0, silk: 0, seal: 0 }; if (!out.win || !spend(sv, ENERGY.run)) { out.win = false; return out; }
    const d = sv.drill = sv.drill || {}, me = d[st.drill] = d[st.drill] || { top: 0, clean: {} }; out.first = st.lv > me.top; if (S.GEM && d.day !== dayOf()) { d.day = dayOf(); out.gem = GLOW.drill; sv.gem = (sv.gem || 0) + out.gem; } /* the first one of the day */ me.top = Math.max(me.top, st.lv); if (b && !b.fallen) me.clean[st.lv] = 1;
    const rng9 = new g.RNG(sv.seed); rng9.next(); rng9.next(); sv.seed = (rng9.next() * 2 ** 32) >>> 0; out.items = []; if (st.gives.gear) for (let n = 0; n < (out.first ? 2 : 1); n++) out.items.push(makeItem(sv, rng9, st.sets, st.luck));
    for (const k in st.gives) if (k !== 'gear') out[k] = st.gives[k] * (out.first ? 2 : 1); out.coin += out.coin ? 0 : 40 * st.lv; for (const k of ['coin', 'tome', 'silk', 'seal']) sv[k] += out[k]; const xp = st.drill === 'school' ? 90 + 110 * st.lv : 40 + 26 * st.lv; // Night School is for levels: at the right strength, one fight is about one level for each of them
    for (const i of team) { const before = sv.heroes[i].lv, up = gainXp(sv.heroes[i], xp); out.xp.push({ i, xp, from: before, to: before + up }); } return out;
  }

  // ---------- playing a stage ----------
  const newcomers = (sv, st) => (st.joins === undefined ? [] : [].concat(st.joins)).filter((i) => !sv.heroes[i]); // who would join in this stage
  function join(sv, st, team = sv.team) { // newcomers arrive close to the team's level
    const fresh = newcomers(sv, st); if (!fresh.length) return false;
    for (const i of fresh) bring(sv, i, team); return true;
  }
  function battle(sv, id, hard, team = sv.team) {
    const st = stage(id); if (st.solo !== undefined) team = [st.solo]; /* somebody has to do this one on their own */ if (st.tale) { const a = asThen(sv, st); return new g.Battle({ team: [{ i: st.i, ...a.s, skill: a.h.skill, bond: a.h.bond || 0 }], waves: st.waves, scale: { hp: st.k * DIFFICULTY.hp, dmg: st.d * DIFFICULTY.dmg }, trap: !!st.trap, dark: !!st.dark, cards: st.cards, rng: new g.RNG(sv.seed) }); }
    const k = factor(st, hard), few = st.crew && team.length < st.crew ? S.FEW : { hp: 1, dmg: 1 }; // written for three, but not everybody has had the luck to find a third
    return new g.Battle({ team: team.map((i) => ({ i, ...stats(sv, i), skill: sv.heroes[i].skill, bond: sv.heroes[i].bond || 0 })), waves: st.waves, scale: { hp: k * 0.62 * DIFFICULTY.hp * few.hp, dmg: k * (st.d || 1) * DIFFICULTY.dmg * few.dmg }, trap: !!st.trap, beam: !!st.beam, bird: !!st.bird, mirrors: !!st.mirrors, tide: !!st.tide, deck: !!st.deck, air: st.air, palm: st.palm, rope: st.rope, deep: !!st.deep, dark: st.dark, ward: st.ward, rng: new g.RNG(sv.seed) });
  }
  function finish(sv, id, hard, b, team = sv.team) {
    const st = stage(id); if (st.solo !== undefined) team = [st.solo]; const rng = new g.RNG(sv.seed); rng.next(); rng.next(); const out = { win: b.over === 'win', turns: b.turn, xp: [], items: [], joined: null, coin: 0, tome: 0, silk: 0, seal: 0 };
    sv.seed = (rng.next() * 2 ** 32) >>> 0;
    if (!out.win) return out;
    const had = starsOf(sv, id, hard), got = 1 | (b.fallen ? 0 : 2) | (b.turn <= st.turns + (hard ? 2 : 0) ? 4 : 0), first = !(had & 1);
    out.first = first; out.got = got; out.fresh = got & ~had; sv.stars[key(id, hard)] = had | got;
    const m = hard ? 2 : 1, xp = Math.round((60 + 25 * st.g) * m * (first ? 1 : 0.6));
    out.coin = Math.round((90 + 18 * st.g) * m * (first ? 1.5 : 1)); out.tome = first ? 2 * m : rng.next() < 0.6 ? m : 0; out.silk = first ? 2 * m : rng.next() < 0.45 ? m : 0;
    out.seal = (st.boss || st.elite) ? (first ? 1 : rng.next() < 0.25 ? 1 : 0) : 0;
    if (first || rng.next() < 0.7) out.items.push(makeItem(sv, rng, stageSets(st, hard), hard ? 3 : st.g < 4 ? 0 : st.g < 10 ? 1 : 2));
    for (const c of ['coin', 'tome', 'silk', 'seal']) sv[c] += out[c]; if (first && !hard && S.GEM) { out.gem = glow(st); sv.gem = (sv.gem || 0) + out.gem; }
    for (const i of team) { const before = sv.heroes[i].lv; const up = gainXp(sv.heroes[i], xp); out.xp.push({ i, xp, from: before, to: before + up }); }
    for (const i of Object.keys(sv.heroes).map(Number)) if (!team.includes(i)) gainXp(sv.heroes[i], Math.round(xp / 2)); // those at home learn too
    const met = newcomers(sv, st); if (join(sv, st, team)) out.joined = met; out.drop = drop(sv, st, rng, team);
    return out;
  }

  // ---------- star chests ----------
  const CHESTS = [{ at: 10, coin: 300, silk: 3 }, { at: 20, coin: 600, silk: 4, seal: 1 }, { at: 30, coin: 1200, silk: 6, seal: 2 }];
  const chestKey = (ch, hard, n) => key(ch + 'c' + n, hard);
  const chestState = (sv, ch, hard, n) => (sv.chests[chestKey(ch, hard, n)] ? 'taken' : chapterStars(sv, ch, hard) >= CHESTS[n].at ? 'ready' : 'locked');
  function openChest(sv, ch, hard, n) { if (chestState(sv, ch, hard, n) !== 'ready') return null; const c = CHESTS[n], m = hard ? 2 : 1; sv.chests[chestKey(ch, hard, n)] = 1; for (const k of ['coin', 'silk', 'seal']) sv[k] += (c[k] || 0) * m; return c; }

  // Is there anything worth doing on this hero's page?
  const waiting = (sv, team = sv.team) => team.filter((i) => canAscend(sv, i)); // stuck at the cap with the means to go further
  const canImprove = (sv, i) => canStudy(sv, i) || canAscend(sv, i) || [0, 1, 2].some((k) => canTrain(sv, i, k)) || sv.heroes[i].gear.some((id, slot) => !id && sv.gear.some((x) => x.slot === slot && wearer(sv, x.id) === null));

  g.Game = { GEAR_ODDS, JARS, jarsOpen, freeJar, eventOn, inJars, jarOdds, jarCost, openJars, TALES, TALE, tale, told, taleOpen, tellable, asThen, finishTale, GLOW, glow, TOWER, FLOORS, floor, floorPower, towerGives, climbed, towerOpen, floorOpen, bandOf, finishFloor, ENERGY, energy, nextEnergy, spend, copy, DAILY, daily, claimDaily, DRILL, SCHOOLS, drill, reached, schoolOpen, drillOpen, swift, finishDrill, BOND, from, chance, bring, update, newcomers, skipTo, newSave, newHero, LIST, stage, starsOf, count, cleared, open, current, chapterOpen, hardOpen, chapterStars, recommended, stageSets, xpNeed, cap, stats, teamPower, setsOf, activeSets, sums, worn, mainOf, value, cares, refit, item, itemStat, itemName, canStudy, study, TOME, ascCost, canAscend, ascend, SKILL_MAX, skillCost, canTrain, train, PLUS_MAX, plusCost, canEnhance, enhance, worth, sell, equip, unequip, equipBest, wearer, join, battle, finish, waiting, CHESTS, chestState, openChest, canImprove };
})(typeof window !== 'undefined' ? window : globalThis);
