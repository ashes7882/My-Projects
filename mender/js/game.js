// The player's save: heroes, levels, gear, stage progress and rewards. No drawing in here.
(function (g) {
  const D = g.DATA, S = g.STORY;
  // How tough enemies are across the whole game. Health sets how long fights last, damage how much each hit hurts.
  // The damage a team takes in a fight follows the two multiplied together: 0.6 x 0.39 is about a quarter.
  const DIFFICULTY = { hp: 0.6, dmg: 0.39 };
  const HARD = 2.1, CAP = [10, 20, 30, 40, 50];
  const HARD_SETS = ['knot', 'oil', 'pockets', 'gold', 'motley', 'mono'];

  const newHero = (lv = 1) => ({ lv, xp: 0, asc: 0, skill: [1, 1, 1], gear: [0, 0, 0] });
  const newSave = () => ({ v: 2, coin: 200, tome: 2, silk: 1, seal: 0, heroes: Object.fromEntries((D.START || [0, 1]).map((i) => [i, newHero()])), team: [...(D.START || [0, 1])], gear: [], next: 1, map: S.MAPV || 1, luck: {}, stars: {}, chests: {}, seen: {}, seed: (Math.random() * 2 ** 32) >>> 0 });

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
    if (!sv || !S.MAPV || (sv.map || 1) >= S.MAPV) return sv; for (const [from, to] of S.MOVED) for (const box of [sv.stars, sv.seen]) for (const p of ['', 'h', 'b']) if (box[p + from] !== undefined) { box[p + to] = box[p + from]; delete box[p + from]; }
    sv.map = S.MAPV; sv.luck = sv.luck || {}; return sv;
  }

  // ---------- stages ----------
  const stages = () => S.CHAPTERS.flatMap((c) => c.stages.map((s, n) => ({ ...s, ch: c.id, n, g: (c.from === undefined ? (c.id - 1) * (S.PER || 10) : c.from) + n, dark: !!(s.dark || c.dark), id: c.id + '-' + (n + 1) })));
  const LIST = stages();
  const stage = (id) => LIST.find((s) => s.id === id);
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
  const itemStat = (it) => Math.round((D.RARITY[it.rar].base + D.RARITY[it.rar].step * it.plus) * 10) / 10;
  function stats(sv, i, h = sv.heroes[i]) {
    const d = D.HEROES[i], grow = (1 + 0.06 * (h.lv - 1)) * (1 + 0.1 * h.asc) * (1 + BOND.stat * (h.bond || 0)), out = {};
    const bonus = { atk: 0, max: 0, def: 0 };
    h.gear.forEach((id, n) => { const it = id && item(sv, id); if (it) bonus[D.SLOTS[n].stat] += itemStat(it); });
    out.max = Math.round(d.max * grow * (1 + bonus.max / 100)); out.atk = Math.round(d.atk * grow * (1 + bonus.atk / 100));
    out.def = Math.round(d.def * (1 + 0.03 * (h.lv - 1)) * (1 + 0.05 * h.asc) * (1 + bonus.def / 100));
    out.power = Math.round((out.max * 0.7 + out.atk * 1.6 + out.def * 0.8) * (1 + 0.05 * (h.skill[0] + h.skill[1] + h.skill[2] - 3)) * 0.4);
    return out;
  }
  const teamPower = (sv, team = sv.team) => team.reduce((n, i) => n + stats(sv, i).power, 0);
  function setOf(sv, i) { // the set a hero has completed, if any
    const its = sv.heroes[i].gear.map((id) => item(sv, id)); return its.every(Boolean) && its.every((x) => x.set === its[0].set) ? its[0].set : null;
  }
  const activeSets = (sv, team = sv.team) => [...new Set(team.map((i) => setOf(sv, i)).filter(Boolean))];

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
  function enhance(sv, it) { if (!canEnhance(sv, it)) return false; sv.coin -= plusCost(it); it.plus++; return true; }
  const worth = (it) => 25 * (it.rar + 1) ** 2 + Math.round(0.5 * 30 * (it.rar + 1) * it.plus * (it.plus + 1) / 2);
  function sell(sv, id) { const it = item(sv, id); if (!it || wearer(sv, id) !== null) return 0; sv.gear = sv.gear.filter((x) => x !== it); sv.coin += worth(it); return worth(it); }
  function equip(sv, i, id) { // taking a worn piece moves it over from the other hero
    const it = item(sv, id); if (!it) return; const w = wearer(sv, id); if (w !== null) sv.heroes[w].gear[it.slot] = 0; sv.heroes[i].gear[it.slot] = id;
  }
  const unequip = (sv, i, slot) => { sv.heroes[i].gear[slot] = 0; };
  function equipBest(sv, i) { // best spare piece per slot; never strips another hero
    D.SLOTS.forEach((_, slot) => { const free = sv.gear.filter((x) => x.slot === slot && [null, i].includes(wearer(sv, x.id))).sort((a, b) => itemStat(b) - itemStat(a))[0]; if (free) equip(sv, i, free.id); });
  }
  function makeItem(sv, rng, sets, luck) {
    const odds = [[62, 32, 6, 0], [45, 38, 15, 2], [28, 42, 25, 5], [15, 40, 34, 11]][luck]; let r = rng.next() * 100, rar = 0; while (r >= odds[rar]) r -= odds[rar++];
    const it = { id: sv.next++, slot: rng.int(3), set: rng.pick(sets), rar, plus: 0 }; sv.gear.push(it); return it;
  }
  const stageSets = (st, hard) => (hard ? [HARD_SETS[st.n % 6], HARD_SETS[(st.n + 1) % 6]] : st.sets);

  // ---------- for testers: fills in every stage before this one, as if it had been won ----------
  function skipTo(sv, id) {
    for (const st of LIST) { if (st.id === id) return; if (cleared(sv, st.id)) continue; if (st.early) join(sv, st); if (st.drops !== undefined && !sv.heroes[st.drops]) bring(sv, st.drops); const b = battle(sv, st.id); b.over = 'win'; b.turn = st.turns; sv.seen['b' + st.id] = 1; finish(sv, st.id, false, b); }
  }

  // ---------- playing a stage ----------
  const newcomers = (sv, st) => (st.joins === undefined ? [] : [].concat(st.joins)).filter((i) => !sv.heroes[i]); // who would join in this stage
  function join(sv, st, team = sv.team) { // newcomers arrive close to the team's level
    const fresh = newcomers(sv, st); if (!fresh.length) return false;
    for (const i of fresh) bring(sv, i, team); return true;
  }
  function battle(sv, id, hard, team = sv.team) {
    const st = stage(id), k = factor(st, hard), few = st.crew && team.length < st.crew ? S.FEW : { hp: 1, dmg: 1 }; // written for three, but not everybody has had the luck to find a third
    return new g.Battle({ team: team.map((i) => ({ i, ...stats(sv, i), skill: sv.heroes[i].skill, bond: sv.heroes[i].bond || 0 })), waves: st.waves, scale: { hp: k * 0.62 * DIFFICULTY.hp * few.hp, dmg: k * DIFFICULTY.dmg * few.dmg }, trap: !!st.trap, beam: !!st.beam, bird: !!st.bird, dark: st.dark, ward: st.ward, sets: activeSets(sv, team), rng: new g.RNG(sv.seed) });
  }
  function finish(sv, id, hard, b, team = sv.team) {
    const st = stage(id), rng = new g.RNG(sv.seed); rng.next(); rng.next(); const out = { win: b.over === 'win', turns: b.turn, xp: [], items: [], joined: null, coin: 0, tome: 0, silk: 0, seal: 0 };
    sv.seed = (rng.next() * 2 ** 32) >>> 0;
    if (!out.win) return out;
    const had = starsOf(sv, id, hard), got = 1 | (b.fallen ? 0 : 2) | (b.turn <= st.turns + (hard ? 2 : 0) ? 4 : 0), first = !(had & 1);
    out.first = first; out.got = got; out.fresh = got & ~had; sv.stars[key(id, hard)] = had | got;
    const m = hard ? 2 : 1, xp = Math.round((60 + 25 * st.g) * m * (first ? 1 : 0.6));
    out.coin = Math.round((90 + 18 * st.g) * m * (first ? 1.5 : 1)); out.tome = first ? 2 * m : rng.next() < 0.6 ? m : 0; out.silk = first ? 2 * m : rng.next() < 0.45 ? m : 0;
    out.seal = (st.boss || st.elite) ? (first ? 1 : rng.next() < 0.25 ? 1 : 0) : 0;
    if (first || rng.next() < 0.7) out.items.push(makeItem(sv, rng, stageSets(st, hard), hard ? 3 : st.g < 4 ? 0 : st.g < 10 ? 1 : 2));
    for (const c of ['coin', 'tome', 'silk', 'seal']) sv[c] += out[c];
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

  g.Game = { BOND, from, chance, bring, update, newcomers, skipTo, newSave, newHero, LIST, stage, starsOf, count, cleared, open, current, chapterOpen, hardOpen, chapterStars, recommended, stageSets, xpNeed, cap, stats, teamPower, setOf, activeSets, item, itemStat, itemName, canStudy, study, TOME, ascCost, canAscend, ascend, SKILL_MAX, skillCost, canTrain, train, PLUS_MAX, plusCost, canEnhance, enhance, worth, sell, equip, unequip, equipBest, wearer, join, battle, finish, waiting, CHESTS, chestState, openChest, canImprove };
})(typeof window !== 'undefined' ? window : globalThis);
