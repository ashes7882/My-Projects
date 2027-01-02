// The Unfinished Tower: its page, and what comes before and after a floor. The rules are in game.js, the floors in kept/tower.js.
// Trial.ready, Trial.won and Trial.lost are shared with the backstories (tales.js).
(function (g) {
  const D = g.DATA, G = g.Game, S = g.STORY, A = g.Art, K = g.Kit, P = g.Screens, { h, btn, show, snd } = K; if (!S.SAVE) return;
  const ICON = { coin: 'coin', tome: 'book', silk: 'needle', seal: 'seal', gem: 'gem' }, KEYS = ['gem', 'seal', 'tome', 'silk', 'coin'], amt = (k, n) => '<span class="amt ' + k + '">' + A.icon(ICON[k]) + n + '</span>', home = () => g.Home.home();
  const homeBtn = () => { const b = btn('homeb', A.icon('home'), home); b.setAttribute('aria-label', 'Home'); return b; };
  const gives = (o) => KEYS.filter((k) => o[k]).map((k) => amt(k, o[k])).join(''), up1 = (t) => t[0].toUpperCase() + t.slice(1);
  const pic = (name) => { const im = document.createElement('img'); im.alt = ''; im.src = 'art3d/room/' + name + '.webp'; return im; }; // never as text: in the phone app, pictures come out of the page itself, and only this way finds them

  // ---------- before a fight: who is in there, what it pays, and who goes ----------
  function ready(o) { // o: { st, small, title, text, back, backName, fight, fixed: who has to go }
    const sv = P.sv, st = o.st, all = Object.keys(sv.heroes).map(Number), pg = h('div', 'page plain'), kinds = [...new Set(st.waves.flat())], last = st.waves[st.waves.length - 1].slice(0, 3);
    pg.append(h('div', 'hd', '<small>' + o.small + '</small><h1>' + o.title + '</h1>')); if (o.text) pg.append(h('p', '', o.text)); pg.append(h('div', 'foesline', kinds.map((k) => '<span>' + K.type(D.ENEMIES[k].type) + D.ENEMIES[k].name + '</span>').join('')));
    if (o.pays) pg.append(h('p', 'big pays', o.pays)); (o.more || []).forEach((e) => pg.append(e)); const foot = h('div', 'foot2'), go = btn('btn', 'Start', () => { P.save(); o.fight(); });
    if (o.fixed) foot.append(go);
    else {
      const pick = h('div', 'roster'), pow = h('p', 'pow'), need = Math.min(3, all.length), draw = () => { P.crew(pick, all, draw); const p = G.teamPower(sv), want = G.recommended(st), sets = G.activeSets(sv); pow.className = 'pow' + (p < want * 0.92 ? ' low' : ''); pow.innerHTML = 'Team power <b>' + p + '</b> Suggested <b>' + want + '</b>' + (sets.length ? '<br><small>Set bonus: ' + sets.map((x) => D.SETS[x].name).join(', ') + '</small>' : ''); go.disabled = sv.team.length < need; go.textContent = sv.team.length < need ? 'Pick ' + need + ' heroes' : 'Start'; };
      draw(); pg.append(h('h2', '', 'Your team'), pick); foot.append(pow, go);
    }
    if (st.arena && g.Arena) g.Arena.warm(st.arena); const view = K.bare(() => K.strip(last.map(K.artOf), last.length > 1 ? 3.6 : 4.4, st.place, (st.lv || 1) + 40)); view.classList.add('low'); show(K.bar(o.backName, homeBtn(), btn('', 'Back', o.back)), view, pg, foot);
  }
  // ---------- and after it ----------
  function levels(r) { // what everybody has learned
    const sv = P.sv, rows = h('div', 'xps'); r.xp.forEach((x) => { const d = D.HEROES[x.i], he = sv.heroes[x.i], full = he.lv >= G.cap(he), e = h('div'); e.append(A.sprite(d.id, 2)); e.insertAdjacentHTML('beforeend', '<div><p>' + d.name + ' <b>Level ' + he.lv + '</b>' + (x.to > x.from ? ' <em>Level up</em>' : '') + '</p><div class="xpbar"><i style="width:' + (full ? 100 : he.xp / G.xpNeed(he.lv) * 100) + '%"></i></div></div><small>' + (full ? 'At cap' : '+' + x.xp + ' XP') + '</small>'); rows.append(e); }); return rows;
  }
  const loot = (r, more) => h('div', 'loot', gives(r) + (r.items || []).map((it) => P.itemArt(it) + '<p>' + D.RARITY[it.rar].name + ' ' + G.itemName(it) + '<br><small>' + P.itemLine(it) + '</small></p>').join('') + (more || ''));
  function done(o) { // o: { win, small, title, body: [...], foot: [...], team, place, back }
    const pg = h('div', 'page plain'); pg.append(h('div', 'hd', '<small>' + o.small + '</small><h1>' + o.title + '</h1>'), ...o.body.filter(Boolean)); const v = K.strip(o.team.map((i) => D.HEROES[i].id), 4, o.place, 40); if (o.win) { v.querySelectorAll('.doll').forEach((c) => c.act('happy')); v.firstChild.after(h('div', 'glory')); } show(K.bar(o.win ? 'Victory' : 'Defeat', homeBtn(), btn('', 'Back', o.back)), v, pg); snd(o.win ? 'win' : 'lose');
  }
  g.Trial = { ready, levels, loot, done, amt, gives, homeBtn, pic };
  if (!S.TOWER) return;

  // ---------- the tower itself, cut open from top to bottom ----------
  function tower() {
    const sv = P.sv, T = S.TOWER; if (!G.towerOpen(sv)) { const st = G.stage(T.after); return K.popup(T.name, h('p', '', 'Finish story stage ' + st.id + ', ' + st.name + ', and somebody will tell you where it is.')); }
    if (!sv.seen.tower) { sv.seen.tower = 1; P.save(); return P.talk(T.enter, 'bridge', tower); }
    const top = G.climbed(sv), now = Math.min(top + 1, G.FLOORS.length), all = top >= G.FLOORS.length, box = h('div', 'spire'), build = h('div', 'storeys'), pg = h('div', 'towerpage'); let here = null;
    T.bands.slice().reverse().forEach((b, k) => {
      const n = T.bands.length - 1 - k, from = n * 5 + 1, shut = b.needs && !G.cleared(sv, b.needs), at = now >= from && now < from + 5 && !all, past = top >= from + 4, e = h('div', 'storey' + (at ? ' here' : past ? ' past' : ' dark') + (shut ? ' shut' : '')); e.append(pic(b.place), h('div', 'nm9', '<small>Floors ' + from + ' to ' + (from + 4) + '</small><b>' + b.name + '</b>')); const row = h('div', 'wins');
      for (let f = from; f < from + 5; f++) { const won = f <= top, next = f === now && !all && !shut, x = btn('win9' + (won ? ' on' : next ? ' next' : '') + (f % 5 === 0 ? ' pays9' : ''), won ? A.icon('tick') : f % 5 === 0 ? A.icon('gem') : String(f), () => (next ? floor(f) : peek(f))); x.setAttribute('aria-label', 'Floor ' + f + (won ? ', climbed' : next ? ', next' : ', not yet')); row.append(x); }
      if (shut) e.append(h('p', 'after9', A.icon('lock') + 'After ' + b.needs)); e.append(row); build.append(e); if (at || (all && !n)) here = here || e;
    });
    const sky = h('div', 'sky9', '<p>' + (all ? 'You have been to the top.' : top ? 'You have climbed ' + top + (top === 1 ? ' floor' : ' floors') : 'Nobody has found the top.') + '</p>'), base = h('div', 'base9'), finds = Object.keys(T.finds).filter((f) => +f <= top), foot = h('div', 'foot2'), b = G.bandOf(now), blocked = !all && b.needs && !G.cleared(sv, b.needs);
    box.append(sky, build, base); const head = h('div', 'hd9', '<h1>' + T.name + '</h1><p>' + T.text + '</p>'), more = btn('btn alt mini9', A.icon('ask') + 'What you have found <small>' + finds.length + ' of ' + Object.keys(T.finds).length + '</small>', () => { const d = h('div', 'finds9'); d.innerHTML = finds.length ? finds.map((f) => '<p><b>Floor ' + f + '</b>' + T.finds[f] + '</p>').join('') : '<p>Nothing yet. There is something on every fifth floor, besides the sunstones.</p>'; K.popup('What you have found', d); }); head.append(more);
    const go = btn('btn', all ? 'The top' : blocked ? 'After story stage ' + b.needs : 'Climb to floor ' + now + ' <small>' + (G.floor('u:' + now).boss ? 'A boss. ' : '') + 'Suggested power ' + G.floorPower(now) + '</small>', () => (all ? K.popup('The top', h('p', '', T.finds[G.FLOORS.length])) : floor(now))); go.disabled = !!blocked; foot.append(go);
    pg.append(head, box); show(K.bar('The Early Bird', amtEl('gem', sv.gem || 0), btn('', 'Back', home)), pg, foot); if (here) pg.scrollTop = Math.max(0, here.offsetTop + box.offsetTop - pg.clientHeight * 0.42);
  }
  const amtEl = (k, n) => { const e = h('span', 'purse one9', amt(k, n)); return e; };
  function peek(n) { const st = G.floor('u:' + n), top = G.climbed(P.sv); K.popup('Floor ' + n, h('p', '', (n <= top ? 'You have been here. ' + (S.TOWER.finds[n] ? S.TOWER.finds[n] : 'Every floor pays once.') : 'Suggested power ' + G.floorPower(n) + '. ' + (st.boss ? 'Somebody is waiting on it.' : 'Climb the floors under it first.') + '<br><br>' + gives(st.gives)))); }
  function floor(n) {
    const sv = P.sv, st = G.floor('u:' + n); if (!G.floorOpen(sv, n)) return tower(); const what = st.band9 || G.bandOf(n).what || '';
    ready({ st, small: G.bandOf(n).name, title: 'Floor ' + n, text: what, pays: gives(st.gives) + (st.gives.gear ? '<span class="amt gear">' + A.icon('bag') + 'Gear</span>' : ''), back: tower, backName: 'The tower', fight: () => fight(n) });
  }
  function fight(n) { const sv = P.sv, st = G.floor('u:' + n), team = [...sv.team]; g.Fight.play({ battle: G.battle(sv, st.id), title: 'Floor ' + n, place: st.place, arena: st.arena, seed: n + 40, tips: null, onLeave: () => floor(n), onEnd: (b) => { const r = G.finishFloor(sv, st.id, b); P.save(); over(n, r, team); } }); }
  function over(n, r, team) {
    const sv = P.sv, st = G.floor('u:' + n), find = S.TOWER.finds[n];
    if (!r.win) return done({ win: false, small: 'The Unfinished Tower', title: 'Floor ' + n + ' holds', team, place: st.place, back: tower, body: [h('p', '', 'You lose nothing. The tower remembers you a little better now, and that is all.'), h('p', 'note', G.teamPower(sv) < G.recommended(st) ? 'Your team is below the suggested power of ' + G.recommended(st) + '. Night School is the quickest way to more levels.' : 'Look at the enemy types before you go in, and keep a shield card for the strongest move.'), btn('btn push', 'Try again', () => floor(n)), btn('btn alt', 'Training', () => g.Home.training()), btn('btn alt', 'Upgrade heroes', () => P.heroes())] });
    const more = n < G.FLOORS.length ? btn('btn push', 'Floor ' + (n + 1), () => (G.floorOpen(sv, n + 1) ? floor(n + 1) : tower())) : null;
    done({ win: true, small: 'The Unfinished Tower', title: n === G.FLOORS.length ? 'The top' : 'Floor ' + n + ' climbed', team, place: st.place, back: tower, body: [loot(r), find ? h('div', 'found9', A.icon('ask') + '<div><b>You find something</b><p>' + find + '</p></div>') : null, levels(r), more, btn('btn alt', 'Back to the tower', tower)] });
  }
  g.Tower = { open: tower, floor, over }; Object.assign(g.__game, { tower, floor });
})(window);
