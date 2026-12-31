// The wiki: what every gear set does, how gear works, and the rules of a fight. The numbers come out of the game's own data, so that the pages cannot fall behind it.
(function (g) {
  const D = g.DATA, G = g.Game, S = g.STORY, A = g.Art, K = g.Kit, P = g.Screens, { h, btn, show, snd } = K; if (!S.SAVE) return;
  const names = (a) => (a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]), STAT = { atk: 'attack', max: 'health', def: 'defence', luck: 'luck', spirit: 'spirit' };
  let tab = 'sets', from = null;

  // Where a set turns up. Stages that are still ahead are not named, only counted
  function places(sv, k) {
    const story = G.LIST.filter((st) => st.sets.includes(k)), hard = S.HARD === false ? [] : G.LIST.filter((st) => G.stageSets(st, true).includes(k)), lost = G.SCHOOLS.filter((s) => s.sets).flatMap((s) => s.sets.map((l, n) => ({ s, lv: n + 1, in: l.includes(k) })).filter((x) => x.in));
    return { story: story.filter((st) => G.open(sv, st.id)), later: story.filter((st) => !G.open(sv, st.id)).length, hard, lost: lost.map((x) => ({ ...x, open: G.schoolOpen(sv, x.s) && G.drillOpen(sv, x.s.id, x.lv) })) };
  }
  const MORE = { // what the short line on a piece of gear leaves out
    quilt: 'The shield is stronger the more defence they have.', bobbin: 'An ultimate needs ' + D.ULT_COST + '.', thorn: 'This goes straight back to whoever threw the punch, and it grows as the story goes on.', loose: 'It counts for the whole team, whoever wears it. More pieces add nothing.', wick: 'It counts for the whole team, whoever wears it. More pieces add nothing.',
    gold: 'Merge two cards of rank 2 to get one.', oil: 'Any card that says all enemies.', encore: 'Not for ultimates.', soup: 'The first turn does not count.', candle: 'After that, they can fall like anybody else.', umbrella: 'Only while they are standing.', dye: 'Splinters are what Iva leaves behind. Nobody else needs this set.',
    pockets: 'It counts for the whole team, whoever wears it. A second set adds nothing.', knot: 'It counts for the whole team, whoever wears it.', mono: 'Three cards of the same hero, one after the other.', motley: 'It counts for the whole team, whoever wears it.', knock: 'Whoever is stunned misses their next move.', leech: 'Cards that hit everybody heal the most.', pick: 'Best against anybody who hides behind one.', eye: 'Luck is the chance that a hit does 60% more.', kind: 'Spirit is how strong their healing and their shields are.', cobble: 'Defence is how much of a hit they do not feel.',
  };
  const adds = (x, k) => (x.stat ? Object.entries(x.stat).map(([q, v]) => [4, 6].map((n) => n + ' pieces: ' + STAT[q] + ' +' + v * n / 2 + '%').join('. ') + '.').join(' ') : k === 'bobbin' ? '4 pieces: 2 charge. 6 pieces: 3 charge.' : k === 'thorn' ? '4 pieces hurt twice as much, and 6 three times.' : '');

  function one(k) {
    const sv = P.sv, x = D.SETS[k], w = places(sv, k), mine = sv.gear.filter((q) => q.set === k), d = h('div', 'wk1'), who = Object.keys(sv.heroes).map(Number).filter((i) => G.setsOf(sv, i).sets[k]);
    d.innerHTML = '<div class="set9 on big">' + A.icon(x.icon) + '<div><b>With ' + x.n + ' pieces</b><p>' + x.text + '</p></div></div>' + (adds(x, k) ? '<p><b>More of it</b> ' + adds(x, k) + '</p>' : '') + (MORE[k] ? '<p>' + MORE[k] + '</p>' : '') + '<p>You have <b>' + mine.length + (mine.length === 1 ? ' piece' : ' pieces') + '</b>' + (who.length ? '. Worn by ' + names(who.map((i) => D.HEROES[i].name)) : '') + '.</p><h3>Where to find it</h3>';
    const go = h('div', 'items'), jump = (name, small, fn) => go.append(btn('btn alt', name + '<small>' + small + '</small>', () => { K.close(); fn(); }));
    w.story.slice(-3).reverse().forEach((st) => jump(st.name, 'Story ' + st.id, () => P.prep(st.id))); w.lost.filter((q) => q.open).slice(-1).forEach((q) => jump(q.s.name + ' ' + q.lv, 'Training', () => P.prep('t:' + q.s.id + '-' + q.lv)));
    if (!go.childNodes.length) go.append(h('p', 'small', 'Further on in the story' + (w.lost.length ? ', and in ' + w.lost[0].s.name + ' from level ' + w.lost[0].lv + ' on' : '') + '.')); else if (w.later) go.append(h('p', 'small', 'And further on in the story.')); d.append(go); K.popup(x.name, d);
  }

  function sets(pg) {
    const sv = P.sv, ids = Object.keys(D.SETS), row = (k) => { const x = D.SETS[k], n = sv.gear.filter((q) => q.set === k).length, b = btn('set9 on', A.icon(x.icon) + '<div><b>' + x.name + '</b><p>' + x.text + '</p></div><em>' + (n ? 'You have ' + n : '') + '</em>', () => { snd('tap'); one(k); }); b.dataset.set = k; return b; };
    pg.append(h('p', '', 'Wear enough pieces of one set, and its bonus switches on. With six sockets that makes three small sets, or a big one and a small one. Tap a set to see where to find it.'));
    for (const n of [2, 4]) { const l = h('div', 'sets9 wk'); ids.filter((k) => D.SETS[k].n === n).forEach((k) => l.append(row(k))); pg.append(h('h2', 'bare', n + ' pieces <small>' + (n === 2 ? 'Small sets' : 'Big sets') + '</small>'), l); }
  }
  function pieces(pg) {
    const box = (t, l) => pg.append(h('h2', 'bare', t), h('div', 'wkl', l.map(([ic, a, b]) => '<div>' + A.icon(ic) + '<p><b>' + a + '</b> ' + b + '</p></div>').join('')));
    box('Six sockets', D.SLOTS.map((s) => [s.icon, s.name, (s.stats.length > 1 ? 'One of these: ' : 'Always ') + names(s.stats.map((q) => STAT[q])) + '.']));
    box('What the numbers mean', Object.entries(D.STATS).map(([, s]) => [s.icon, s.name, s.text]));
    box('How good is a piece?', D.RARITY.map((r, n) => ['coat', r.name, 'Starts at +' + r.base + '%' + (n ? ', with ' + n + (n === 1 ? ' extra.' : ' extras.') : ', without extras.')]));
    box('Making it better', [['coin', 'Upgrade', 'Tap a piece on the Gear page. Every plus costs coins, up to +10.'], ['star', 'Extras', 'At +3, +6 and +9, one of the extras grows. A piece without any gets its first one.'], ['bag', 'Finding more', 'Every stage drops two kinds of set, and says which. Lost Property, in Training, drops nothing but gear.']]);
  }
  function wiki(t, back) {
    if (t) tab = t; if (back) from = back; const pg = h('div', 'page wiki'), seg = h('div', 'seg'), T = { sets: 'Gear sets', gear: 'Gear', fight: 'Fighting' };
    for (const k in T) { const b = btn(k === tab ? 'on' : '', T[k], () => { snd('tap'); wiki(k); }); if (k === tab) b.setAttribute('aria-current', 'page'); seg.append(b); }
    pg.append(h('div', 'hd', '<small>Wiki</small><h1>' + { sets: 'Gear sets', gear: 'How gear works', fight: 'How to fight' }[tab] + '</h1>'), seg);
    if (tab === 'sets') sets(pg); else if (tab === 'gear') pieces(pg); else pg.append(K.rules());
    const home = btn('homeb', A.icon('home'), () => g.Home.home()); home.setAttribute('aria-label', 'Home'); show(K.bar('Wiki', home, btn('', 'Back', () => { const f = from; from = null; (f || (() => g.Home.home()))(); })), pg);
  }
  g.Wiki = { open: wiki, one, places, MORE }; if (g.__game) g.__game.wiki = wiki;
})(window);
