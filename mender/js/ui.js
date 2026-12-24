// Everything on screen. The rules live in battle.js and run.js.
(function () {
  const D = window.DATA, R = window.Run, A = window.Art, snd = (n) => window.Sound.play(n);
  const app = document.getElementById('app'), sheet = document.getElementById('sheet');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const SPEED = /[?&]fast/.test(location.search) ? 0.02 : 1;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms * SPEED));
  let run = null;

  // ---------- saving ----------
  const KEY = 'mender.run';
  const save = () => { try { run && !['won', 'lost'].includes(run.stage) ? localStorage.setItem(KEY, JSON.stringify(run)) : localStorage.removeItem(KEY); } catch (e) {} };
  const load = () => { try { const r = JSON.parse(localStorage.getItem(KEY)); return r && r.v === 1 ? r : null; } catch (e) { return null; } };
  const stat = (k, n) => { try { const s = JSON.parse(localStorage.getItem('mender.stats')) || {}; if (n) { s[k] = (s[k] || 0) + n; localStorage.setItem('mender.stats', JSON.stringify(s)); } return s[k] || 0; } catch (e) { return 0; } };

  // ---------- helpers ----------
  function h(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; }
  const btn = (cls, html, fn) => { const b = h('button', cls, html); b.type = 'button'; b.onclick = () => { snd('tap'); fn(b); }; return b; };
  function show(...els) { app.replaceChildren(...els); }
  function bar(title) {
    const b = h('div', 'bar'), t = h('h2', '', title);
    b.append(t);
    if (run) b.append(h('div', 'thread', A.icon('coin') + run.thread), btn('', 'Patches', openPatches));
    b.append(btn('', 'Menu', openMenu));
    return b;
  }
  function popup(title, node) {
    const d = h('div'); d.append(h('h2', '', title), node, btn('btn', 'Close', () => { sheet.hidden = true; }));
    sheet.replaceChildren(d); sheet.hidden = false;
    sheet.onclick = (e) => { if (e.target === sheet) sheet.hidden = true; };
  }
  function openMenu() {
    const d = h('div'); d.style.cssText = 'display:grid;gap:14px';
    d.append(btn('btn', 'How to play', openHelp), btn('btn alt', window.Sound.on ? 'Sound: on' : 'Sound: off', (x) => { x.textContent = window.Sound.toggle() ? 'Sound: on' : 'Sound: off'; }),
      btn('btn alt', window.Cutin.on ? 'Attack cut-ins: on' : 'Attack cut-ins: off', (x) => { x.textContent = window.Cutin.toggle() ? 'Attack cut-ins: on' : 'Attack cut-ins: off'; }),
      btn('btn alt', 'Title screen <small>Saved. A fight in progress starts over</small>', () => { sheet.hidden = true; titleScreen(); }));
    popup('Menu', d);
  }
  // A view of the room across the top of a page.
  function strip(names, scale, extra) {
    const s = h('div', 'strip'), c = h('div', 'cast'); c.append(...names.map((n) => A.sprite(n, scale))); if (extra) c.insertAdjacentHTML('beforeend', extra);
    s.append(room(run.seed + 50 + run.row), c); return s;
  }
  function openPatches() {
    const dl = h('dl');
    const list = [...run.patches.map((p) => D.PATCHES[p]), ...Object.entries(run.temper).map(([k, n]) => { const d = R.describe({ temper: k }); return { name: d.name + (n > 1 ? ' x' + n : ''), text: d.text }; })];
    dl.innerHTML = list.length ? list.map((p) => '<div><dt>' + p.name + '</dt><dd>' + p.text + '</dd></div>').join('') : '<dd>None yet. Win a fight to earn your first.</dd>';
    popup('Your patches', dl);
  }
  function openHelp() {
    const dl = h('dl');
    dl.innerHTML = [
      ['Three actions a turn', 'Playing a card costs one. So does moving a card.'],
      ['Merge', 'Two identical cards side by side merge into a stronger one, up to rank 3. Drag a card next to its twin.'],
      ['Weave', 'Your third card each turn can finish a weave. Three different heroes: everyone gains 8 shield. The same hero three times: the third card is 50% stronger.'],
      ['Ultimates', 'Playing and merging cards charges that hero. At 5 charge, their ultimate joins your hand.'],
      ['Check your heroes', 'Tap a hero in a fight to see their health, status and what each of their cards does.'],
      ['Read the enemies', 'The badge above each enemy shows what it will do next, and to whom. Tap an enemy to aim at it. Tap it again for its health, status and full list of moves.'],
      ['Shield', 'Blocks damage until your next turn. A shielded hero is safe from spikes. Enemies are not.'],
    ].map(([a, b]) => '<div><dt>' + a + '</dt><dd>' + b + '</dd></div>').join('');
    popup('How to play', dl);
  }

  // The room behind a fight, drawn from pack tiles when there are any.
  function room(seed) {
    const c = h('canvas', 'room px'), W = 15, H = 16, T = 16; c.width = W * T; c.height = H * T;
    const x = c.getContext('2d'), r = new window.RNG(seed); x.imageSmoothingEnabled = false;
    const wallRows = 3;
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      const wall = j < wallRows, name = wall ? 'wall' + (r.next() < 0.7 ? 1 : 2) : 'floor' + (r.next() < 0.93 ? 1 : 2 + r.int(2));
      if (A.has(name)) { A.tile(name, x, i * T, j * T); continue; }
      x.fillStyle = wall ? '#54483f' : ['#4a413a', '#4d443d', '#463d37'][r.int(3)]; x.fillRect(i * T, j * T, T, T);
      x.fillStyle = '#0003';
      if (wall) { x.fillRect(i * T, j * T + 7, T, 1); x.fillRect(i * T, j * T + 15, T, 1); x.fillRect(i * T + 4, j * T, 1, 7); x.fillRect(i * T + 12, j * T + 8, 1, 7); }
      else { x.fillRect(i * T, j * T, T, 1); x.fillRect(i * T, j * T, 1, T); if (r.next() < 0.12) x.fillRect(i * T + 4 + r.int(6), j * T + 5 + r.int(6), 4, 1); }
    }
    if (A.has('door')) { A.tile('door', x, 7 * T, 2 * T); for (const i of [4, 10]) A.tile('banner', x, i * T, T); for (const i of [0, 14]) A.tile('grate', x, i * T, 2 * T); }
    x.fillStyle = '#0006'; x.fillRect(0, wallRows * T, W * T, 4);
    for (const px of [2, W - 3]) { // torchlight
      const gx = px * T + 8, gy = 1.6 * T, l = x.createRadialGradient(gx, gy, 2, gx, gy, 62);
      l.addColorStop(0, '#ffc060aa'); l.addColorStop(1, '#ff902000'); x.fillStyle = l; x.fillRect(0, 0, c.width, c.height);
      x.fillStyle = '#3a2718'; x.fillRect(gx - 1, gy, 3, 8); x.fillStyle = '#ff9a2e'; x.fillRect(gx - 2, gy - 5, 5, 5); x.fillStyle = '#ffe28a'; x.fillRect(gx - 1, gy - 3, 3, 3);
    }
    const v = x.createLinearGradient(0, H * T * 0.5, 0, H * T); v.addColorStop(0, '#0000'); v.addColorStop(1, '#0a1c1baa'); x.fillStyle = v; x.fillRect(0, 0, c.width, c.height);
    return c;
  }

  // ---------- screens ----------
  function go() { save(); ({ map: mapScreen, battle: battleScreen, reward: rewardScreen, rest: restScreen, shop: shopScreen, event: eventScreen, won: endScreen, lost: endScreen })[run.stage](); }

  function titleScreen() {
    run = null; const saved = load(), t = h('div', 'title'), p = h('div', 'poster'), cast = h('div', 'cast'), f = h('div', 'foot');
    for (const n of ['odo', 'wren', 'moth']) cast.append(A.sprite(n, 5));
    p.append(room(4), h('h1', '', 'The Mender'), cast);
    f.append(h('p', '', 'Three heroes, one hand of cards, and a keep that is coming apart at the seams.'));
    if (saved) f.append(btn('btn', 'Continue <small>Room ' + Math.max(1, saved.row + 1) + ' of ' + R.ROWS + '</small>', () => { run = saved; go(); }));
    f.append(btn(saved ? 'btn alt' : 'btn', 'New run', () => { run = R.newRun((Math.random() * 2 ** 32) >>> 0); stat('runs', 1); go(); }), btn('btn alt', 'How to play', openHelp));
    const w = stat('wins'); if (w) f.append(h('p', '', 'Keeps mended: ' + w));
    t.append(p, f); show(t);
  }

  const NODE = { fight: ['sword', 'Fight'], elite: ['skull', 'Elite'], shop: ['coin', 'Tinker'], rest: ['camp', 'Rest'], event: ['ask', 'Unknown'], boss: ['crown', 'The Castellan'] };
  function mapScreen() {
    const m = h('div', 'map'), open = R.choices(run), last = R.ROWS - 1;
    const pos = (r, c) => { const n = run.map[r].length; return [n === 1 ? 50 : 18 + (64 * c) / (n - 1) + (((r * 7 + c * 5) % 5) - 2) * 1.3, r === last ? 9 : 91 - (r * 64) / (last - 1)]; };
    let s = '';
    run.map.forEach((row, r) => row.forEach((n, c) => n.to.forEach((to) => {
      const [x1, y1] = pos(r, c), [x2, y2] = pos(r + 1, to), live = r === run.row && c === run.col;
      s += '<line x1="' + x1 + '%" y1="' + y1 + '%" x2="' + x2 + '%" y2="' + y2 + '%" stroke="' + (live ? '#d8432b' : '#f1e3c6') + '" stroke-width="' + (live ? 4 : 2) + '" stroke-dasharray="7 6" opacity="' + (live ? 1 : r < run.row ? 0.15 : 0.35) + '"/>';
    })));
    m.innerHTML = '<svg class="path">' + s + '</svg>';
    run.map.forEach((row, r) => row.forEach((n, c) => {
      const can = r === run.row + 1 && open.includes(c), done = r === run.row && c === run.col, [ic, label] = NODE[n.kind];
      const b = btn('node ' + n.kind + (can ? ' open' : '') + (done ? ' done' : ''), A.icon(ic) + '<span>' + label + '</span>', () => { R.enter(run, c); go(); });
      b.disabled = !can; const [x, y] = pos(r, c); b.style.left = x + '%'; b.style.top = y + '%'; m.append(b);
    }));
    const p = h('div', 'party');
    D.HEROES.forEach((d, i) => { const q = run.party[i], e = h('div'); e.append(A.sprite(d.id, 2), h('span', '', d.name), h('span', '', q.hp + '/' + q.max)); p.append(e); });
    show(bar('The Keep'), m, p);
  }

  function page(title, text, ...rest) { const p = h('div', 'page'); if (title) p.append(h('h1', '', title)); if (text) p.append(h('p', '', text)); p.append(...rest); return p; }
  function pick(o, fn, cost) {
    const d = R.describe(o);
    const b = btn('pick' + (d.rare ? ' rare' : ''), '<div class="sw"></div><div><b>' + d.name + '</b><span>' + d.text + '</span></div>' + (cost ? '<div class="cost">' + cost + '</div>' : ''), fn);
    const sw = b.querySelector('.sw'); if (d.hero !== undefined) sw.append(A.sprite(D.HEROES[d.hero].id, 2)); else sw.innerHTML = A.icon(PATCH_ICON[o.patch] || 'needle');
    return b;
  }
  const PATCH_ICON = { whet: 'needle', wool: 'heart', knot: 'burst', loose: 'fray', pockets: 'chest', dye: 'drop', quilt: 'wall', oil: 'flame', bobbin: 'coin', gold: 'crown', kit: 'heart', wright: 'spikes', motley: 'sun', mono: 'up', thorn: 'spikes', eye: 'sword' };

  function rewardScreen() {
    const back = () => { run.stage = 'map'; delete run.offer; go(); };
    show(bar('Victory'), page('Choose a patch', 'You found ' + run.gained + ' thread. Sew one of these on. It lasts the whole run.',
      ...run.offer.map((o) => pick(o, () => { R.take(run, o); back(); })),
      btn('btn alt push', 'Skip and take 15 thread', () => { run.thread += 15; back(); })));
  }
  function restScreen() {
    const done = () => { run.stage = 'map'; go(); }, art = strip(['odo', 'wren', 'moth'], 4, '<div class="fire">' + A.icon('camp') + '</div>');
    const list = []; D.HEROES.forEach((d, i) => d.skills.forEach((s, j) => list.push({ temper: i + '-' + j })));
    const temper = () => show(bar('Campfire'), page('Temper a skill', 'It stays 30% stronger for the rest of the run.', ...list.map((o) => pick(o, () => { R.take(run, o); done(); }))));
    show(bar('Campfire'), art, page('A quiet corner', 'The fire is already lit. You try not to wonder by whom.',
      btn('btn', 'Rest <small>Everyone heals 35%</small>', () => { snd('heal'); R.healAll(run, 0.35); done(); }),
      btn('btn alt', 'Temper a skill <small>Make one skill 30% stronger</small>', temper)));
  }
  function shopScreen() {
    const items = run.shop.map((o) => { const b = pick(o, () => { run.thread -= o.price; R.take(run, o); run.shop = run.shop.filter((x) => x !== o); go(); }, o.price); b.disabled = run.thread < o.price; return b; });
    const heal = btn('btn alt', 'Bandages for 25 thread <small>Everyone heals 25%</small>', () => { run.thread -= 25; R.healAll(run, 0.25); snd('heal'); go(); });
    heal.disabled = run.thread < 25 || run.party.every((p) => p.hp >= p.max);
    show(bar('The Tinker'), strip(['barrel', 'tinker', 'anvil'], 4), page('Buttons, thread, favours', 'Nothing here is stolen, the Tinker says, before you ask.', ...items, heal, btn('btn push', 'Leave', () => { run.stage = 'map'; delete run.shop; go(); })));
  }
  function eventScreen() {
    const ev = D.EVENTS[run.event];
    show(bar('Unknown'), strip([ev.art], 6), page(ev.name, ev.text, ...ev.options.map((o, i) => {
      const b = btn('btn' + (i ? ' alt' : ''), o.label + '<small>' + o.note + '</small>', () => {
        const said = R.chooseEvent(run, i); save();
        show(bar('Unknown'), strip([ev.art], 6), page(ev.name, said, btn('btn push', 'Continue', go)));
      });
      b.disabled = !!o.cost && run.thread < o.cost; return b;
    })));
  }
  function endScreen() {
    const won = run.stage === 'won'; if (won) stat('wins', 1); snd(won ? 'win' : 'lose');
    show(bar(won ? 'Victory' : 'Defeat'), strip(won ? ['odo', 'wren', 'moth'] : ['grave', 'grave', 'grave'], 5), page(won ? 'The Keep is mended' : 'The thread runs out',
      won ? 'The Castellan folds like old cloth. Beyond the gate, the next world is drawn in black and white.' : 'You fell in room ' + (run.row + 1) + ' of ' + R.ROWS + ', after ' + run.fights + (run.fights === 1 ? ' fight' : ' fights') + '. The next Mender will pick up where you frayed.',
      h('p', '', 'Patches sewn: ' + (run.patches.length + Object.values(run.temper).reduce((a, b) => a + b, 0))),
      btn('btn push', 'New run', () => { run = R.newRun((Math.random() * 2 ** 32) >>> 0); stat('runs', 1); go(); }), btn('btn alt', 'Title screen', titleScreen)));
  }

  // ---------- battle ----------
  function battleScreen() {
    const b = R.makeBattle(run), k = R.node(run).kind;
    const field = h('div', 'field'), foes = h('div', 'row'), team = h('div', 'row'), dock = h('div', 'dock');
    foes.id = 'foes'; team.id = 'team';
    const info = h('div', 'info'), hand = h('div', 'hand'), ctl = h('div', 'ctl'), weave = h('div', 'weave'), tip = h('p'), end = btn('btn', 'End turn', () => act(() => b.endTurn()));
    ctl.append(weave, tip, end); dock.append(info, hand, ctl);
    const trap = h('div', 'trap'); trap.hidden = !b.trap;
    field.append(room(run.seed + run.row), trap, foes, team);
    show(bar(k === 'boss' ? 'The Castellan' : 'Room ' + (run.row + 1) + ' of ' + R.ROWS), field, dock);

    let busy = true, sel = null, target = null, cards = new Map(), order = [], teach = run.fights === 0;
    const units = new Map(), key = (e) => (e.hero !== undefined ? 'h' + e.hero : 'e' + e.uid);

    function addUnit(u) {
      const hero = u.side === 'hero', d = hero ? D.HEROES[u.i] : D.ENEMIES[u.kind], el = h('div', 'unit ' + (hero ? 'hero' : 'foe'));
      const o = { el, u, hp: u.hp, shield: u.shield, bleed: 0, charge: u.charge || 0, stun: false, taunt: false, ready: false, art: hero ? d.id : u.kind };
      o.intent = h('div', 'intent'); o.tags = h('div', 'tags'); o.body = h('div', 'body'); o.bar = h('div', 'hp', '<i></i><b></b>'); o.pips = h('div', 'pips', '<i></i>'.repeat(D.ULT_COST));
      o.body.append(A.sprite(hero ? d.id : u.kind, hero ? 4 : d.boss ? 7 : d.elite ? 6 : 4.5));
      if (hero) {
        o.body.prepend(h('div', 'aura')); o.rdy = h('div', 'rdy', 'Ultimate ready');
        el.append(o.tags, o.body, h('div', 'name', d.name), o.bar, o.pips, o.rdy);
        el.tabIndex = 0; el.setAttribute('role', 'button'); el.setAttribute('aria-label', d.name + ': health, status and abilities');
        el.onclick = () => { snd('tap'); heroSheet(o); }; el.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); el.click(); } };
      }
      else { el.append(o.intent, o.tags, o.body, h('div', 'name', d.name), o.bar); 
        el.tabIndex = 0; el.setAttribute('role', 'button'); el.setAttribute('aria-label', d.name + ': tap to aim, tap again for details');
        el.onclick = () => { // first tap aims, a second tap opens the details
          if (o.hp <= 0) return; snd('tap');
          if (target === u.uid) return foeSheet(o);
          if (busy) return; target = u.uid; refresh(); if (sel === null) say(d.name, 'Aiming here. Tap it again for details.');
        };
        el.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); el.click(); } }; }
      (hero ? team : foes).append(el); units.set(hero ? 'h' + u.i : 'e' + u.uid, o); paint(o);
    }
    function paint(o) {
      const [i, t] = o.bar.children; i.style.transform = 'scaleX(' + o.hp / o.u.max + ')'; t.textContent = o.hp + '/' + o.u.max; o.bar.classList.toggle('low', o.hp / o.u.max < 0.35);
      o.tags.innerHTML = (o.shield ? '<div class="tag sh">' + A.icon('wall') + o.shield + '</div>' : '') + (o.bleed ? '<div class="tag bl">' + A.icon('drop') + o.bleed + '</div>' : '') + (o.u.power ? '<div class="tag pw">' + A.icon('up') + o.u.power + '</div>' : '') + (o.stun ? '<div class="tag st">Stunned</div>' : '') + (o.taunt ? '<div class="tag">Taunt</div>' : '');
      if (o.u.side === 'hero') { [...o.pips.children].forEach((p, n) => p.classList.toggle('on', n < o.charge)); o.el.classList.toggle('ready', o.ready && o.hp > 0); }
      o.el.classList.toggle('dead', o.hp <= 0);
    }
    // Everything about one hero: health, status, who is after them, and what each card does at every rank.
    function heroSheet(o) {
      const i = o.u.i, d = D.HEROES[i], box = h('div', 'who'), top = h('div', 'top'), pic = h('div', 'pic'), side = h('div');
      box.style.setProperty('--c2', 'var(--' + d.id + ')'); pic.append(A.sprite(d.id, 5));
      const bar = h('div', 'hp', '<i style="transform:scaleX(' + o.hp / o.u.max + ')"></i><b>' + o.hp + '/' + o.u.max + '</b>');
      const pips = h('div', 'pips', Array.from({ length: D.ULT_COST }, (_, n) => '<i class="' + (n < o.charge ? 'on' : '') + '"></i>').join(''));
      side.append(h('p', '', d.role), bar, pips, h('p', 'small', o.ready ? 'Ultimate ready to play' : 'Ultimate charge ' + o.charge + ' of ' + D.ULT_COST)); top.append(pic, side);
      const st = [];
      if (o.hp <= 0) st.push(['skull', 'Fallen', 'Out of this fight. Gets up afterwards with a quarter of their health.']);
      if (o.shield) st.push(['wall', o.shield + ' shield', 'Blocks that much damage. Fades when your next turn starts.']);
      if (o.taunt) st.push(['bash', 'Taunting', 'Single attacks hit ' + d.name + ' until your next turn.']);
      if (!busy && o.hp > 0) {
        const wall = b.team().find((x) => x.taunt); let n = 0; const from = [];
        for (const e of b.foes()) if (!e.stun && e.intent && ((e.intent.k === 'atk' && (wall ? wall.i : e.intent.target) === i) || e.intent.k === 'sweep')) { n += b.intentDamage(e); from.push(D.ENEMIES[e.kind].name); }
        if (n) st.push(['sword', n + ' damage incoming', 'From ' + from.join(', ') + '.']);
      }
      const list = h('div', 'st', st.length ? st.map(([ic, t, s]) => '<div>' + A.icon(ic) + '<p><b>' + t + '</b> ' + s + '</p></div>').join('') : '<p class="small">No shield or other effects right now.</p>');
      const skill = (k) => {
        const ult = k === 2, one = (rank) => effects(b.stats({ hero: i, skill: k, rank }), i), s = b.stats({ hero: i, skill: k, rank: 1 }), temper = run.temper[i + '-' + k];
        return '<section class="ab' + (ult ? ' u' : '') + '"><h3>' + A.icon(s.icon) + s.name + (ult ? ' <small>Ultimate</small>' : temper ? ' <small>Tempered x' + temper + '</small>' : '') + '</h3>' +
          (ult ? '<p>' + one(1) + '</p>' : [1, 2, 3].map((r) => '<p><span class="rk r' + r + '">' + 'x'.repeat(r) + '</span>' + one(r) + '</p>').join('')) + '</section>';
      };
      box.append(top, list); box.insertAdjacentHTML('beforeend', skill(0) + skill(1) + skill(2)); popup(d.name, box);
    }
    // Everything about one enemy: health, status, its next move and the full order it follows.
    const MOVE_ICON = { atk: 'sword', sweep: 'sweep', guard: 'wall', rally: 'up', fray: 'fray', summon: 'summon' };
    function moveText(k, v) {
      return { atk: v + ' damage to one hero.', sweep: v + ' damage to every hero.', guard: 'Gains ' + v + ' shield through your next turn.', rally: 'Every enemy deals ' + v + ' more damage for the rest of the fight.',
        fray: 'Takes ' + v + (v === 1 ? ' rank off your best card.' : ' ranks off your best cards.'), summon: 'Calls a Cellar Rat. Attacks instead if there is no room.' }[k];
    }
    function foeSheet(o) {
      const e = o.u, d = D.ENEMIES[e.kind], box = h('div', 'who foe-sheet'), top = h('div', 'top'), pic = h('div', 'pic'), side = h('div'), dmg = (m) => m.k === 'atk' || m.k === 'sweep';
      box.style.setProperty('--c2', '#5b2f2b'); pic.append(A.sprite(o.art, 5));
      side.append(h('p', '', d.boss ? 'Boss' : d.elite ? 'Elite' : 'Enemy'), h('div', 'hp', '<i style="transform:scaleX(' + o.hp / e.max + ')"></i><b>' + o.hp + '/' + e.max + '</b>')); top.append(pic, side);
      const st = [];
      if (o.shield) st.push(['wall', o.shield + ' shield', 'Blocks that much damage. Fades when its turn starts.']);
      if (o.bleed) st.push(['drop', o.bleed + ' bleed', 'Loses that much health after it acts, ignoring shield. Then the bleed shrinks.']);
      if (e.power) st.push(['up', '+' + e.power + ' power', 'Each of its attacks deals that much more. Already counted below.']);
      if (o.stun) st.push(['stun', 'Stunned', 'Misses its next move.']);
      if (d.boss && !e.enraged) st.push(['crown', 'Coming undone', 'At half health it changes form, hits harder and uses new moves.']);
      const list = h('div', 'st', st.length ? st.map(([ic, t, s]) => '<div>' + A.icon(ic) + '<p><b>' + t + '</b> ' + s + '</p></div>').join('') : '<p class="small">No shield or other effects right now.</p>');
      const row = (m, v, cls, note) => '<div class="' + cls + '">' + A.icon(MOVE_ICON[m.k]) + '<p><b>' + m.name + '</b> ' + moveText(m.k, v) + (note ? ' <em>' + note + '</em>' : '') + '</p></div>';
      const mv = h('div', 'mv'), all = b.moveList(e), m = e.intent; let s = '';
      if (!busy && m && !e.stun) {
        const wall = b.team().find((x) => x.taunt), who = m.k === 'atk' ? D.HEROES[wall ? wall.i : m.target].name : '';
        s += '<h3>Next move</h3>' + row(m, dmg(m) ? b.intentDamage(e) : m.v, 'next', who && 'Aimed at ' + who + (wall ? ', who is taunting.' : '.'));
      }
      s += '<h3>Moves, in order</h3>' + all.map((x) => row(x, b.moveValue(e, x) + (dmg(x) ? e.power : 0), '')).join('');
      mv.innerHTML = s; box.append(top, list, mv); popup(d.name, box);
    }
    function intents() {
      for (const o of units.values()) if (o.u.side === 'enemy') {
        const e = o.u, m = e.intent; if (!m || !e.alive) { o.intent.style.visibility = 'hidden'; continue; }
        o.intent.style.visibility = ''; o.stun = e.stun;
        const calmMove = !['atk', 'sweep'].includes(m.k); o.intent.className = 'intent' + (calmMove ? ' calm' : '');
        const ic = MOVE_ICON[m.k];
        o.intent.innerHTML = A.icon(ic) + '<span>' + (m.k === 'atk' ? b.intentDamage(e) : m.k === 'sweep' ? b.intentDamage(e) + ' all' : { guard: m.v, rally: '+' + m.v, fray: 'Fray', summon: 'Call' }[m.k]) + '</span>';
        if (m.k === 'atk') { const wall = b.team().find((x) => x.taunt); o.intent.append(A.sprite(D.HEROES[wall ? wall.i : m.target].id, 1.25)); }
        paint(o);
      }
    }

    // --- hand ---
    const width = () => { const n = Math.max(order.length, 6), gap = 4; return Math.min(58, (hand.clientWidth - gap * (n - 1)) / n); };
    const slotX = (i, w) => (hand.clientWidth - (order.length * (w + 4) - 4)) / 2 + i * (w + 4);
    function lay() {
      const w = width(); hand.style.setProperty('--w', w + 'px');
      order.forEach((c, i) => { const el = cards.get(c.uid); if (el && !el.classList.contains('drag')) el.style.transform = 'translate(' + slotX(i, w) + 'px,' + (sel === c.uid ? -8 : 0) + 'px)'; if (el) el.classList.toggle('sel', sel === c.uid); });
    }
    function face(el, c) {
      const s = b.stats(c), d = D.HEROES[c.hero];
      el.className = el.className.replace(/ r\d| ult/g, '') + (c.skill === 2 ? ' ult' : ' r' + c.rank);
      el.style.setProperty('--c', ['#8fb3d3', '#e39a86', '#c79bd6'][c.hero]); el.style.setProperty('--c2', 'var(--' + d.id + ')');
      const top = h('div', 'top'); top.append(A.sprite(d.id, 1.75));
      el.replaceChildren(top); el.insertAdjacentHTML('beforeend', A.icon(s.icon) + '<div class="num">' + (s.dmg || s.shield || s.heal || s.healAll) + '</div>' + (c.skill < 2 ? '<div class="rank">' + 'x'.repeat(c.rank) + '</div>' : ''));
      el.setAttribute('aria-label', d.name + ', ' + s.name + (c.skill < 2 ? ', rank ' + c.rank : ', ultimate'));
    }
    function setHand(snap, eaten, from) {
      const ids = new Set(snap.map((c) => c.uid)); order = snap;
      for (const [id, el] of cards) if (!ids.has(id)) { cards.delete(id); if (eaten && eaten.gone === id) { const i = snap.findIndex((c) => c.uid === eaten.into); el.style.transform = 'translate(' + slotX(i, width()) + 'px,0)'; } el.style.opacity = 0; el.style.pointerEvents = 'none'; setTimeout(() => el.remove(), 180); }
      snap.forEach((c) => {
        let el = cards.get(c.uid);
        if (!el) { el = h('button', 'card'); el.type = 'button'; const fly = from && from.uid === c.uid; el.style.transform = fly ? 'translate(' + from.x + 'px,' + from.y + 'px) scale(.5)' : 'translate(' + hand.clientWidth + 'px,0)'; hand.append(el);
          if (fly) { el.classList.add('fly'); setTimeout(() => el.classList.remove('fly'), 600); } cards.set(c.uid, el); grip(el, c.uid); el.getBoundingClientRect(); }
        face(el, c);
      });
      lay();
    }
    function grip(el, uid) { // tap to read, tap again to play, drag sideways to move, drag up to play
      let sx, sy, drag = false, from, base;
      el.onpointerdown = (e) => { if (busy) return; sx = e.clientX; sy = e.clientY; drag = false; from = order.findIndex((c) => c.uid === uid); base = slotX(from, width()); try { el.setPointerCapture(e.pointerId); } catch (x) {} };
      el.onpointermove = (e) => {
        if (busy || sx === undefined) return; const dx = e.clientX - sx, dy = e.clientY - sy;
        if (!drag && Math.hypot(dx, dy) > 9) { drag = true; el.classList.add('drag'); }
        if (drag) { el.style.transform = 'translate(' + (base + dx) + 'px,' + dy + 'px)'; const t = spot(dx); preview(from, dy < -70 ? from : t); }
      };
      const spot = (dx) => Math.max(0, Math.min(order.length - 1, Math.round(from + dx / (width() + 4))));
      const preview = (f, t) => { const w = width(); order.forEach((c, i) => { if (c.uid === uid) return; const j = i > f && i <= t ? i - 1 : i < f && i >= t ? i + 1 : i; cards.get(c.uid).style.transform = 'translate(' + slotX(j, w) + 'px,0)'; }); };
      el.onpointerup = (e) => {
        if (sx === undefined) return; const dx = e.clientX - sx, dy = e.clientY - sy; sx = undefined;
        el.classList.remove('drag'); if (busy) return;
        if (!drag) return tap(uid);
        if (dy < -70) return play(uid);
        const t = spot(dx); if (t === from) return lay();
        if (b.actions < 1 && !b.freeMove) { say('No actions left', 'End the turn to draw new cards.'); return lay(); }
        sel = null; act(() => b.move(from, t));
      };
      el.onpointercancel = () => { sx = undefined; el.classList.remove('drag'); lay(); };
      el.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (!busy) tap(uid); } };
    }
    function tap(uid) { if (sel === uid) return play(uid); sel = uid; snd('tap'); refresh(); }
    function play(uid) {
      if (b.actions < 1) { say('No actions left', 'End the turn to draw new cards.'); return lay(); }
      sel = null; const i = order.findIndex((c) => c.uid === uid); act(() => b.play(i, target));
    }

    // --- text under the field ---
    const say = (t, s, em) => { info.innerHTML = '<div><b>' + t + '</b>' + (em ? '<em>' + em + '</em>' : '') + '</div><div>' + s + '</div>'; };
    function effects(s, hero) {
      const out = [];
      if (s.dmg) out.push(s.dmg + ' damage to ' + (s.all ? 'all enemies' : 'one enemy'));
      if (s.bleed) out.push(s.bleed + ' bleed'); if (s.selfShield) out.push(s.selfShield + ' shield for ' + D.HEROES[hero].name);
      if (s.shield) out.push(s.shield + ' shield for everyone'); if (s.heal) out.push('heals the weakest hero for ' + s.heal); if (s.healAll) out.push('heals everyone for ' + s.healAll);
      if (s.taunt) out.push('taunts'); if (s.stunAll) out.push('stuns all enemies');
      const t = out.join(', '); return t[0].toUpperCase() + t.slice(1) + '.';
    }
    function describe(c) {
      const w = b.weaveWith(c.hero), s = b.stats(c, w), t = effects(s, c.hero);
      return [s.name, t, w === 'solid' ? 'Solid weave. Tap to play' : w === 'patchwork' ? 'Patchwork weave. Tap to play' : 'Tap again to play'];
    }
    function refresh() {
      if (!b.foes().some((e) => e.uid === target)) target = b.foes().length ? b.foes()[0].uid : null;
      for (const [id, o] of units) if (id[0] === 'e') o.el.classList.toggle('aim', o.u.uid === target);
      intents(); lay();
      const c = order.find((x) => x.uid === sel);
      if (c) say(...describe(c));
      else if (teach && b.turn === 1) say(b.actions === 3 ? 'Tap a card to read it' : 'Merge to get stronger', b.actions === 3 ? 'Tap it again to play it. Tap an enemy to aim at it.' : 'Drag a card next to its twin. A move costs 1 action.');
      else if (teach && b.turn === 2) say('Watch the badges', 'They show what each enemy will do next. Shields last until your next turn.');
      else if (teach && b.turn === 3) say('Finish a weave', 'Play three different heroes for shields, or one hero three times for a stronger last card.');
      else say('Turn ' + b.turn, 'Tap a card or a hero to read about them. Drag a card to move it.');
      weave.replaceChildren(...[0, 1, 2].map((n) => { const e = h('i'); if (b.played[n] !== undefined) { e.className = 'on'; e.style.background = 'var(--' + D.HEROES[b.played[n]].id + ')'; e.append(A.sprite(D.HEROES[b.played[n]].id, 1.25)); } return e; }));
      tip.textContent = b.actions + (b.actions === 1 ? ' action' : ' actions') + ' left' + (b.freeMove ? ', free move ready' : '');
      dock.classList.toggle('spent', b.actions < 1); end.disabled = busy;
      if (b.trap) { trap.classList.toggle('soon', b.trap.left === 1); trap.innerHTML = A.icon('spikes') + (b.trap.left === 1 ? 'Spikes this turn: ' + b.trap.dmg + '. Shield up' : 'Spikes in ' + b.trap.left + ' turns'); }
    }

    // --- playing back what happened ---
    function pop(o, text, cls) {
      const p = h('div', 'pop ' + (cls || ''), text); o.el.append(p);
      const a = p.animate(calm ? [{ transform: 'translate(-50%,0)' }, { transform: 'translate(-50%,0)' }] : [{ transform: 'translate(-50%,10px) scale(.6)' }, { transform: 'translate(-50%,-12px) scale(1.15)', offset: 0.25 }, { transform: 'translate(-50%,-34px)', opacity: 0 }], 850); a.onfinish = () => p.remove();
    }
    const twitch = (el, cls) => { el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); };
    async function banner(t, ms) { const e = h('div', 'banner', t); field.append(e); await wait(ms); e.remove(); }

    // A hero's ultimate arrives: the room dims, the hero lights up, and the card flies from them to the hand.
    async function ultReady(e) {
      const c = e.snap.find((x) => x.uid === e.card), o = units.get('h' + c.hero), d = D.HEROES[c.hero];
      const dim = h('div', 'dim'), fx = h('div', 'fx', '<i class="ring"></i><i class="ring two"></i>' + Array.from({ length: 14 }, (_, n) => '<i class="spark" style="--x:' + (n * 37 % 100 - 50) + 'px;--d:' + (n % 7) * 45 + 'ms"></i>').join(''));
      field.append(dim); o.el.classList.add('front'); o.body.append(fx); o.ready = true; paint(o); snd('ult');
      const tag = h('div', 'banner gold', '<small>' + d.name + "'s ultimate is ready</small>" + d.ult.name); field.append(tag);
      await wait(520);
      const a = o.body.getBoundingClientRect(), z = hand.getBoundingClientRect();
      setHand(e.snap, null, { uid: e.card, x: a.left - z.left, y: a.top - z.top }); await wait(650);
      dim.remove(); fx.remove(); tag.remove(); o.el.classList.remove('front');
    }
    async function playback(ev) {
      for (const e of ev) {
        const o = units.get(key(e));
        if (e.t === 'turn') { for (const u of units.values()) if (u.u.side === 'hero' && e.n > 1) { u.shield = 0; u.taunt = false; paint(u); } intents(); if (e.n > 1) await wait(150); }
        else if (e.t === 'draw' && e.ult) await ultReady(e);
        else if (e.t === 'draw') { snd('draw'); setHand(e.snap); await wait(75); }
        else if (e.t === 'merge') { await wait(150); setHand(e.snap, { gone: e.eaten, into: e.card }); snd('merge'); const c = cards.get(e.card); if (c) twitch(c, 'bump'); await wait(230); }
        else if (e.t === 'moved' || e.t === 'hand') { setHand(e.snap); await wait(160); }
        else if (e.t === 'fray') { setHand(e.snap); const c = cards.get(e.card); if (c) twitch(c, 'shake'); snd('down'); await wait(300); }
        else if (e.t === 'play') { setHand(e.snap); const u = units.get('h' + e.hero); twitch(u.body, 'lunge-u'); const em = info.querySelector('em'); if (em) em.remove();
          const d = D.HEROES[e.hero], s = e.skill === 2 ? d.ult : d.skills[e.skill];
          if (window.Cutin.on) await window.Cutin.play(field, { hero: d.id, heroName: d.name, move: s.icon, name: s.name, rank: e.rank, ult: e.skill === 2, foes: e.foes.map((x) => units.get('e' + x).art), allies: e.allies.map((x) => D.HEROES[x].id), speed: SPEED, calm, sound: snd });
          else if (e.skill === 2) await banner(s.name, 700); else await wait(140); }
        else if (e.t === 'weave') { snd('weave'); await banner(e.kind === 'solid' ? 'Solid weave' : 'Patchwork weave', 520); }
        else if (e.t === 'charge') { const u = units.get('h' + e.hero); u.charge = e.v; if (!e.v) u.ready = false; paint(u); }
        else if (e.t === 'hit') { o.hp = e.hp; o.shield = e.shield; paint(o); twitch(o.body, 'shake'); snd(e.n ? 'hit' : 'block'); pop(o, e.n ? '-' + e.n : 'Blocked', e.crit ? 'crit' : e.kind === 'bleed' ? 'bleed' : e.n ? '' : 'sh'); await wait(190); }
        else if (e.t === 'heal') { o.hp = e.hp; paint(o); if (e.n) { snd('heal'); pop(o, '+' + e.n, 'heal'); await wait(130); } }
        else if (e.t === 'shield') { o.shield = e.v; paint(o); snd('shield'); pop(o, '+' + e.n, 'sh'); await wait(90); }
        else if (e.t === 'status') { o.bleed = e.bleed; paint(o); }
        else if (e.t === 'taunt') { units.get('h' + e.hero).taunt = true; paint(units.get('h' + e.hero)); }
        else if (e.t === 'stun') { o.stun = true; paint(o); }
        else if (e.t === 'skip') { o.stun = false; pop(o, 'Stunned'); await wait(400); }
        else if (e.t === 'down') { snd('down'); paint(o); await wait(260); }
        else if (e.t === 'enemyphase') { sel = null; lay(); for (const u of units.values()) if (u.u.side === 'enemy') { u.shield = 0; } await wait(200); }
        else if (e.t === 'trap') { snd('trap'); twitch(field, 'shake'); await banner('Spikes!', 420); }
        else if (e.t === 'act') { twitch(o.body, 'lunge-d');
          if (window.Cutin.on && D.ENEMIES[o.u.kind].boss) {
            const angry = o.art === 'castellan2';
            await window.Cutin.play(field, { villain: true, angry, art: o.art, weapon: angry ? 'axe' : 'sword', move: e.k, name: e.name, big: e.k === 'atk' || e.k === 'sweep', hits: e.hits.map((x) => ({ hero: D.HEROES[x.hero].id, blocked: x.blocked })), speed: SPEED, calm, sound: snd }); continue;
          } if (e.k === 'fray') pop(o, 'Fray'); if (e.k === 'summon') pop(o, 'To me!'); await wait(170); }
        else if (e.t === 'rally') { for (const u of units.values()) if (u.u.side === 'enemy' && u.u.alive) { paint(u); pop(u, 'Power +' + e.v); } await wait(350); }
        else if (e.t === 'spawn') { addUnit(b.enemies.find((x) => x.uid === e.uid)); await wait(250); }
        else if (e.t === 'enrage') { snd('trap'); if (A.has('castellan2')) { o.body.replaceChildren(A.sprite('castellan2', 7)); o.art = 'castellan2'; } twitch(field, 'shake'); await banner('The Castellan comes undone', 900); }
        else if (e.t === 'over') { snd(e.result === 'win' ? 'win' : 'lose'); await banner(e.result === 'win' ? 'Room cleared' : 'Your heroes fall', 1000); }
      }
    }
    async function act(fn) {
      if (busy) return; busy = true; app.classList.add('busy'); end.disabled = true;
      let ev = fn();
      while (ev) {
        await playback(ev);
        if (!field.isConnected) return;
        ev = null;
        if (b.over) { app.classList.remove('busy'); R.finishBattle(run, b); return go(); }
        if (b.actions < 1 && !b.freeMove) { await wait(250); ev = b.endTurn(); } // nothing left to do
      }
      for (const o of units.values()) { o.shield = o.u.shield; o.hp = o.u.hp; o.bleed = o.u.bleed || 0; o.charge = o.u.charge || 0; o.stun = !!o.u.stun; o.taunt = !!o.u.taunt; o.ready = o.u.side === 'hero' && b.hand.some((c) => c.hero === o.u.i && c.skill === 2); paint(o); }
      busy = false; app.classList.remove('busy'); refresh();
    }
    b.heroes.forEach(addUnit); b.enemies.forEach(addUnit);
    say(k === 'boss' ? 'The Castellan' : k === 'elite' ? 'An elite blocks the way' : 'Enemies ahead', 'Shuffling your cards.');
    if (window.__resize) removeEventListener('resize', window.__resize); window.__resize = () => { if (hand.isConnected) lay(); }; addEventListener('resize', window.__resize);
    window.__battle = b; busy = false; act(() => b.start());
  }

  A.ready.then(titleScreen);
})();
