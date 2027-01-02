// Home, and the pages that open from it: the calendar and the training grounds. The rules are in game.js; the pages of the story, the heroes and the gear are in screens.js.
(function (g) {
  const D = g.DATA, G = g.Game, S = g.STORY, A = g.Art, K = g.Kit, P = g.Screens, { h, btn, show, snd } = K; if (!S.SAVE) return;
  const T = { school: 'var(--plum)', ring: 'var(--coral)', till: 'var(--teal)', trial: '#b8552c', lost: '#3a63b8' }, ICON = { gem: 'gem', gear: 'bag', coin: 'coin', tome: 'book', silk: 'needle', seal: 'seal', energy: 'bolt' }, NAME = { gem: 'sunstones', gear: 'gear', coin: 'coins', tome: 'tomes', silk: 'silk', seal: 'seals', energy: 'energy' };
  const amt = (k, n) => '<span class="amt ' + k + '">' + A.icon(ICON[k]) + n + '</span>', words = (o) => ['gem', 'tome', 'silk', 'coin', 'seal', 'energy'].filter((k) => o[k]).map((k) => o[k] + ' ' + NAME[k]).join(' and ');
  const clock = (ms) => { const m = Math.ceil(ms / 60000); return m >= 60 ? Math.floor(m / 60) + ' h ' + (m % 60 ? m % 60 + ' min' : '') : m + ' min'; };
  const homeBtn = () => { const b = btn('homeb', A.icon('home'), home); b.setAttribute('aria-label', 'Home'); return b; }, top = (title, back, ...more) => K.bar(title, ...more, ...(back === home ? [] : [homeBtn()]), btn('', 'Back', back));

  // ---------- home ----------
  let asked = ''; // the calendar opens by itself once a day
  function home() {
    P.gift();
    const sv = P.sv, pg = h('div', 'home'), tav = g.Tavern.open(sv), bar = h('div', 'hometop'), m = h('div', 'homemenu'), now = G.current(sv), d = G.daily(sv), ids = Object.keys(sv.heroes).map(Number), e = G.energy(sv); K.theme(1);
    const purse = P.purse(S.GEM ? ['gem', 'coin'] : undefined); purse.insertAdjacentHTML('beforeend', amt('energy', e)); bar.append(purse, P.menuBtn());
    const tile = (cls, name, small, ic, go, dot) => { const b = btn('tile ' + cls, (ic ? A.icon(ic) : '') + '<b>' + name + '</b><small>' + small + '</small>' + (dot ? '<u></u>' : ''), go); return b; };
    const st = now || G.LIST[G.LIST.length - 1], story = btn('tile story', '<span class="view"><img alt=""></span><em>Story ' + st.id + '</em><b>' + (now ? st.name : 'Story') + '</b><small>' + (now ? S.CHAPTERS.find((c) => c.id === st.ch).name : 'Coming next: ' + S.SOON) + '</small>', () => { P.chap = st.ch; P.storyMap(); }); story.setAttribute('aria-label', 'Story'); story.querySelector('img').src = 'art3d/room/' + st.place + '.webp'; // not in the text above: in the phone app, pictures come out of the page itself, and only this way finds them
    const ready = G.SCHOOLS.filter((s) => G.schoolOpen(sv, s)).length;
    const up = G.climbed(sv), tall = G.towerOpen(sv), T9 = S.TOWER, told = g.Tales ? g.Tales.count(sv) : null;
    m.append(story, tile('train', 'Training', ready ? e + ' energy' : 'After stage 1-2', 'bolt', training, ready && e >= G.ENERGY.max), tile('tower9', 'Tower', !tall ? 'After stage ' + T9.after : up >= G.FLOORS.length ? 'Climbed' : 'Floor ' + (up + 1), 'tower', () => g.Tower.open(), false)); if (told) m.append(tile('tale9', 'Memories', told.open ? told.done + ' of ' + told.all : 'After stage ' + told.first, 'tale', () => g.Tales.open(), told.fresh));
    m.append(tile('people low', 'Heroes', '', 'crown', () => P.heroes(), ids.some((i) => G.canImprove(sv, i))), tile('gear9 low', 'Gear', '', 'bag', () => P.gear()), ...(g.Jars ? [tile('jars low', 'Jars', '', 'jar', () => g.Jars.open(), g.Jars.fresh(sv))] : []), tile('days low', 'Daily', '', 'gift', calendar, d.ready));
    pg.append(tav, bar, m); show(pg); tav.start(); const today = new Date().toDateString(); if (d.ready && asked !== today && G.cleared(sv, '1-1')) { asked = today; setTimeout(() => pg.isConnected && d.ready && document.querySelector('#sheet').hidden && calendar(), K.calm ? 0 : 1100); }
  }

  // ---------- the calendar ----------
  function calendar() {
    const sv = P.sv, d = G.daily(sv), pg = h('div', 'page'), cal = h('div', 'cal'), faces = Object.keys(sv.heroes).map(Number);
    G.DAILY.forEach((r, n) => {
      const got = n < d.got, now = d.ready && n === d.at, grand = !!r.copy, el = btn('day9' + (r.big ? ' big' : '') + (grand ? ' grand' : '') + (got ? ' got' : now ? ' now' : ''), '<i>' + (n + 1) + '</i>' + (grand ? '<b>A copy of any hero you have</b>' : '<span class="amts">' + (r.item !== undefined ? '<span class="it r' + r.item + '">' + A.icon('coat') + '</span>' : '') + ['gem', 'coin', 'tome', 'silk', 'seal', 'energy'].filter((k) => r[k]).map((k) => amt(k, r[k])).join('') + '</span>'), () => (now ? take() : K.popup('Day ' + (n + 1), h('p', '', (got ? 'You have had this one.' : now ? '' : 'Opens on day ' + (n + 1) + ' of your visits. ') + (grand ? 'You choose the hero.' : words(r) ? words(r)[0].toUpperCase() + words(r).slice(1) + (r.item !== undefined ? ', and a rare piece of gear.' : '.') : '')))));
      if (grand) { const f = h('div', 'faces'); faces.slice(0, 7).forEach((i) => f.append(A.face(D.HEROES[i].id, 40))); el.append(f); } el.setAttribute('aria-label', 'Day ' + (n + 1) + (got ? ', opened' : now ? ', open it now' : '')); cal.append(el);
    });
    const go = btn('btn', d.ready ? 'Open day ' + (d.at + 1) : 'Come back tomorrow', () => take()); go.disabled = !d.ready; const foot = h('div', 'foot2'); foot.append(go);
    pg.append(h('div', 'hd', '<small>Daily gift</small><h1>28 sunrises</h1>'), h('p', '', 'One for every day you look in. If you miss a day, it waits for you.'), cal); show(top('The Early Bird', home), pg, foot); const at = cal.querySelector('.now'); if (at && d.at > 11) pg.scrollTop = at.offsetTop - 200;
  }
  function take() {
    const sv = P.sv, d = G.daily(sv); if (!d.ready) return; const r = G.DAILY[d.at];
    if (r.copy) { // the last day: who shall it be?
      const pick = h('div', 'pickcopy'); Object.keys(sv.heroes).map(Number).forEach((i) => { const x = D.HEROES[i], n = sv.heroes[i].bond || 0, b = btn('mem on', '', () => { K.close(); given(G.claimDaily(sv, i)); }); b.style.setProperty('--c2', 'var(--' + x.id + ')'); b.append(A.face(x.id, 64)); b.insertAdjacentHTML('beforeend', '<span>' + x.name + '</span><small>' + (n >= G.BOND.max ? 'Complete' : 'Bond ' + n + ' of ' + G.BOND.max) + '</small>'); pick.append(b); }); return K.popup('Who shall it be?', pick, 'Not yet');
    } given(G.claimDaily(sv));
  }
  function given(out) {
    if (!out) return; P.save(); snd(out.big ? 'ult' : 'win'); calendar(); const box = h('div'); box.style.cssText = 'display:grid;gap:14px;justify-items:start';
    const list = h('p', 'big', ['gem', 'coin', 'tome', 'silk', 'seal', 'energy'].filter((k) => out[k]).map((k) => amt(k, out[k])).join(' ')); if (list.innerHTML) box.append(list); if (out.piece) box.insertAdjacentHTML('beforeend', '<div class="ir flat">' + P.itemArt(out.piece) + '<div><b>' + G.itemName(out.piece) + '</b><small>' + D.RARITY[out.piece.rar].name + ', ' + P.itemLine(out.piece) + '</small></div></div>');
    if (out.hero) { const x = D.HEROES[out.hero.i], c = h('div', 'joined'); c.style.cssText = 'width:100%;background:var(--' + x.id + ')'; c.append(A.face(x.id, 76), h('div', '', out.hero.full ? '<h2>' + x.name + ', again</h2><p>The bond is complete, so you get ' + G.BOND.coin + ' coins and ' + G.BOND.silk + ' silk.</p>' : '<h2>' + x.name + '\'s bond grows</h2><p>' + x.bonds[out.hero.bond - 1].name + ': ' + x.bonds[out.hero.bond - 1].text + '</p>')); box.append(c); }
    K.popup('Day ' + out.day, box, 'Thank you');
  }

  // ---------- training ----------
  function battery() { const sv = P.sv, e = G.energy(sv), left = G.nextEnergy(sv), b = h('div', 'enb', A.icon('bolt') + '<div class="xpbar"><i style="width:' + Math.min(100, e / G.ENERGY.max * 100) + '%"></i></div><b>' + e + '/' + G.ENERGY.max + '</b><p>' + (left ? 'One comes back every ' + G.ENERGY.every / 60000 + ' minutes. Full in ' + clock(left + (G.ENERGY.max - e - 1) * G.ENERGY.every) + '.' : 'Full. Every training fight you win costs ' + G.ENERGY.run + '. Losing costs nothing.') + '</p>'); return b; }
  function training() {
    const sv = P.sv, pg = h('div', 'page'); pg.append(h('div', 'hd', '<small>Training</small><h1>Get stronger</h1>'), battery());
    for (const s of G.SCHOOLS) { const on = G.schoolOpen(sv, s), n = G.reached(sv, s.id), st = G.stage(s.after), b = btn('school' + (on ? '' : ' shut'), A.icon(on ? ICON[s.gives] : 'lock') + '<b>' + s.name + '</b><small>' + (on ? s.text : 'Opens when you have finished ' + st.id + ', ' + st.name + '.') + '</small>' + (on ? '<em>' + NAME[s.gives][0].toUpperCase() + NAME[s.gives].slice(1) + ' \u00b7 ' + n + '/' + s.waves.length + '</em>' : ''), () => (on ? school(s) : K.popup(s.name, h('p', '', 'Finish stage ' + st.id + ', ' + st.name + ', and it opens.')))); b.style.setProperty('--t', T[s.id]); pg.append(b); }
    show(top('The Early Bird', home), pg);
  }
  function school(s) {
    const sv = P.sv, pg = h('div', 'page'), L = h('div', 'lvls'), n = G.reached(sv, s.id); pg.style.setProperty('--t', T[s.id]);
    pg.append(h('div', 'hd', '<small>Training for ' + NAME[s.gives] + '</small><h1>' + s.name + '</h1>'), h('p', '', s.text), battery());
    s.waves.forEach((w, i) => { const lv = i + 1, id = 't:' + s.id + '-' + lv, st = G.stage(id), on = G.drillOpen(sv, s.id, lv), done = lv <= n, wait = !on && lv <= n + 1 && s.needs && s.needs[lv] && !G.cleared(sv, s.needs[lv]), b = btn('lvl' + (done ? ' done' : ''), '<b>' + (on || done ? lv : A.icon('lock')) + '</b><span><strong>Level ' + lv + '</strong><small>' + (on ? 'Suggested power ' + G.recommended(st) + (s.sets ? '. ' + s.sets[i].map((x) => D.SETS[x].name).join(', ') : done ? '' : '. First win pays double') : wait ? 'After story stage ' + s.needs[lv] : 'Win level ' + (lv - 1) + ' first') + '</small></span><span class="amt ' + s.gives + '">' + A.icon(ICON[s.gives]) + st.gives[s.gives] + '</span>', () => ready(s, lv)); b.disabled = !on; L.append(b); });
    pg.append(L); show(top('Training', training), pg); const next = L.children[Math.min(n, s.waves.length - 1)]; if (n > 4 && next) pg.scrollTop = next.offsetTop - 240;
  }
  function ready(s, lv) { // before a training fight: who is in there, and who goes
    const sv = P.sv, st = G.stage('t:' + s.id + '-' + lv), all = Object.keys(sv.heroes).map(Number), pg = h('div', 'page plain'), kinds = [...new Set(st.waves.flat())], last = st.waves[st.waves.length - 1].slice(0, 3); pg.style.setProperty('--t', T[s.id]);
    pg.append(h('div', 'hd', '<small>' + s.name + '</small><h1>Level ' + lv + '</h1>'), h('div', 'foesline', kinds.map((k) => '<span>' + K.type(D.ENEMIES[k].type) + D.ENEMIES[k].name + '</span>').join('')), h('p', 'big', amt(s.gives, st.gives[s.gives] * (lv > G.reached(sv, s.id) ? 2 : 1))), battery());
    const pick = h('div', 'roster'), pow = h('p', 'pow'), go = btn('btn', '', () => { P.save(); fight(s, lv); }), foot = h('div', 'foot2'), skip = G.swift(sv, s.id, lv) ? btn('btn alt', 'Finish it at once <small>You have won this one without anybody falling</small>', () => { const r = G.finishDrill(sv, st.id, null); if (!r.win) return poor(); P.save(); over(s, lv, null, r); }) : null;
    const draw = () => { P.crew(pick, all, draw); const p = G.teamPower(sv), want = G.recommended(st), need = Math.min(3, all.length), sets = G.activeSets(sv); pow.className = 'pow' + (p < want * 0.92 ? ' low' : ''); pow.innerHTML = 'Team power <b>' + p + '</b> Suggested <b>' + want + '</b>' + (sets.length ? '<br><small>Set bonus: ' + sets.map((x) => D.SETS[x].name).join(', ') + '</small>' : ''); go.disabled = sv.team.length < need; go.innerHTML = sv.team.length < need ? 'Pick ' + need + ' heroes' : 'Start <span class="amt energy">' + A.icon('bolt') + G.ENERGY.run + '</span>'; };
    draw(); pg.append(h('h2', '', 'Your team'), pick); if (skip) pg.append(skip); foot.append(pow, go); const view = K.bare(() => K.strip(last.map(K.artOf), last.length > 1 ? 3.6 : 4.4, st.place, lv + 30)); view.classList.add('low'); show(top(s.name, () => school(s)), view, pg, foot);
  }
  const poor = () => K.popup('Out of energy', h('p', '', 'One training fight costs ' + G.ENERGY.run + ', and you have ' + G.energy(P.sv) + '. It comes back by itself: ' + clock(G.nextEnergy(P.sv) + (G.ENERGY.run - G.energy(P.sv) - 1) * G.ENERGY.every) + ' until the next fight. The story costs nothing.'));
  function fight(s, lv) {
    const sv = P.sv, st = G.stage('t:' + s.id + '-' + lv); if (G.energy(sv) < G.ENERGY.run) return poor();
    g.Fight.play({ battle: G.battle(sv, st.id), title: s.name + ', level ' + lv, place: st.place, arena: st.arena, seed: lv + 30, tips: null, onLeave: () => ready(s, lv), onEnd: (b) => { const r = G.finishDrill(sv, st.id, b); P.save(); over(s, lv, b, r); } });
  }
  function over(s, lv, b, r) {
    const sv = P.sv, st = G.stage('t:' + s.id + '-' + lv), pg = h('div', 'page plain'), team = [...sv.team], again = btn('btn alt', 'Again <small>' + G.ENERGY.run + ' energy, ' + G.energy(sv) + ' left</small>', () => ready(s, lv)); pg.style.setProperty('--t', T[s.id]);
    if (r.win) {
      pg.append(h('div', 'hd', '<small>' + s.name + ', level ' + lv + '</small><h1>' + (r.first ? 'Level ' + lv + ' done' : 'Well done') + '</h1>'), h('div', 'loot', ['gem', 'tome', 'silk', 'seal', 'coin'].filter((k) => r[k]).map((k) => amt(k, r[k])).join('') + (r.items || []).map((it) => P.itemArt(it) + '<p>' + D.RARITY[it.rar].name + ' ' + G.itemName(it) + '<br><small>' + P.itemLine(it) + '</small></p>').join('') + (r.first ? '<p>Double, for the first time</p>' : '') + (r.gem ? '<p>The sunstones are for the first training fight of the day</p>' : ''))); const rows = h('div', 'xps'); r.xp.forEach((x) => { const d = D.HEROES[x.i], he = sv.heroes[x.i], full = he.lv >= G.cap(he), e = h('div'); e.append(A.sprite(d.id, 2)); e.insertAdjacentHTML('beforeend', '<div><p>' + d.name + ' <b>Level ' + he.lv + '</b>' + (x.to > x.from ? ' <em>Level up</em>' : '') + '</p><div class="xpbar"><i style="width:' + (full ? 100 : he.xp / G.xpNeed(he.lv) * 100) + '%"></i></div></div><small>' + (full ? 'At cap' : '+' + x.xp + ' XP') + '</small>'); rows.append(e); }); pg.append(rows);
      if (G.drillOpen(sv, s.id, lv + 1)) pg.append(btn('btn push', 'Level ' + (lv + 1), () => ready(s, lv + 1)), again); else { again.classList.add('push'); pg.append(again); } pg.append(btn('btn alt', 'Use what you have won <small>Heroes</small>', () => P.heroes())); snd('win');
    } else pg.append(h('div', 'hd', '<small>' + s.name + ', level ' + lv + '</small><h1>Not yet</h1>'), h('p', '', 'You lose nothing, and it has cost no energy.'), h('p', 'note', G.teamPower(sv) < G.recommended(st) ? 'Your team is below the suggested power of ' + G.recommended(st) + '. Try a level below, or spend what you have on the Heroes page.' : 'Look at the enemy types before you go in, and keep a shield card for the strongest move.'), btn('btn push', 'Try again', () => ready(s, lv)), btn('btn alt', 'Upgrade heroes', () => P.heroes()));
    const v = K.strip(team.map((i) => D.HEROES[i].id), 4, st.place, lv + 30); if (r.win) { v.querySelectorAll('.doll').forEach((c) => c.act('happy')); v.firstChild.after(h('div', 'glory')); } show(top(r.win ? 'Victory' : 'Defeat', () => school(s)), v, pg);
  }
  g.Home = { home, calendar, training, school: (id) => school(G.SCHOOLS.find((s) => s.id === id)), ready: (id, lv) => ready(G.SCHOOLS.find((s) => s.id === id), lv) }; Object.assign(g.__game, { home, calendar, training, school: g.Home.school, drill: g.Home.ready });
})(window);
