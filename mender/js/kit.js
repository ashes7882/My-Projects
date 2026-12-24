// Small helpers shared by every screen.
(function (g) {
  const D = g.DATA, A = g.Art, snd = (n) => g.Sound.play(n);
  const app = document.getElementById('app'), sheet = document.getElementById('sheet');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, fast = /[?&]fast/.test(location.search);
  const pref = (k, v) => { try { if (v !== undefined) localStorage.setItem('mender.' + k, v); return localStorage.getItem('mender.' + k); } catch (e) { return null; } };
  let double = pref('double') === 'on', auto = pref('auto') === 'on';
  const speed = () => (fast ? 0.02 : double ? 0.5 : 1);
  const wait = (ms) => new Promise((r) => setTimeout(r, ms * speed()));
  const HUES = ['#8fb3d3', '#e39a86', '#c79bd6', '#ecc672', '#d9d9d2'];

  function h(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; }
  const btn = (cls, html, fn) => { const b = h('button', cls, html); b.type = 'button'; b.onclick = () => { snd('tap'); fn(b); }; return b; };
  function show(...els) { app.replaceChildren(...els); }
  const theme = (ch) => document.body.classList.toggle('ink', ch === 2); // the Ink has no colour of its own
  const close = () => { sheet.hidden = true; };
  function popup(title, node, label) {
    const d = h('div'); d.append(h('h2', '', title), node, btn('btn', label || 'Close', close));
    sheet.replaceChildren(d); sheet.hidden = false; sheet.onclick = (e) => { if (e.target === sheet) close(); };
  }
  function bar(title, ...extra) { const b = h('div', 'bar'); b.append(h('h2', '', title), ...extra); return b; }
  const type = (t) => { const d = D.TYPES[t]; return '<span class="ty" style="background:' + d.color + '" title="' + d.name + '">' + A.icon(d.icon) + '</span>'; };
  const artOf = (kind) => D.ENEMIES[kind].art || kind;

  // What a card does, in words.
  function effects(s, hero) {
    const out = [];
    if (s.dmg) out.push(s.dmg + ' damage to ' + (s.all ? 'all enemies' : 'one enemy'));
    if (s.bleed) out.push(s.bleed + ' bleed'); if (s.selfShield) out.push(s.selfShield + ' shield for ' + D.HEROES[hero].name);
    if (s.shield) out.push(s.shield + ' shield for everyone'); if (s.heal) out.push('heals the weakest hero for ' + s.heal); if (s.healAll) out.push('heals everyone for ' + s.healAll);
    if (s.might) out.push('everyone deals ' + s.might + '% more damage for 2 turns'); if (s.weaken) out.push('the enemy takes 30% more damage for ' + s.weaken + ' turns'); if (s.pierce) out.push('ignores shields');
    if (s.lift) out.push('raises your ' + (s.lift === 1 ? 'weakest card' : s.lift + ' weakest cards') + ' by 1 rank'); if (s.erase) out.push('wipes away shields and power'); if (s.dull) out.push((s.all ? 'enemies deal' : 'the enemy deals') + ' 25% less damage for ' + s.dull + ' turns');
    if (s.taunt) out.push('taunts'); if (s.stunAll) out.push('stuns all enemies');
    const t = out.join(', '); return t[0].toUpperCase() + t.slice(1) + '.';
  }

  // The Ink: black ground, scenery in thin white lines, and a pool of lamplight around the heroes.
  const INK = { paper: 1, road: 1, page: 1, library: 1 };
  function inkRoom(seed, place) {
    const c = h('canvas', 'room px'), W = 15, H = 16, T = 16; c.width = W * T; c.height = H * T; const x = c.getContext('2d'), r = new g.RNG(seed); x.imageSmoothingEnabled = false;
    x.fillStyle = '#0c0c0c'; x.fillRect(0, 0, c.width, c.height); const put = (n, i, j, a) => { x.globalAlpha = a; A.flat(n, x, i * T, j * T); x.globalAlpha = 1; };
    const text = 'EVERYTHINGTHERIPTAKESISWRITTENDOWNSOTHATNOTHINGISLOSTEXCEPTTHETHINGITSELFWHICHFADES';
    for (let i = 0; i < W; i++) for (let j = 0; j < 3; j++) {
      if (place === 'library') put('shelf' + (1 + r.int(3)), i, j, 0.4 + j * 0.12);
      else if (place === 'page') put('l' + text[(i + j * W + seed) % text.length], i, j, 0.3 + j * 0.12);
      else if (j === 2) put(place === 'road' ? (i === 7 ? 'inkgate' : 'fence') : 'tree' + (1 + r.int(4)), i, j, 0.75);
      else if (r.next() < (place === 'road' ? 0.3 : 0.75)) put(place === 'road' ? 'house' + (r.next() < 0.5 ? '' : 2) : 'tree' + (1 + r.int(4)), i, j, 0.25 + j * 0.15);
    }
    for (let j = 3; j < H; j++) for (let i = 0; i < W; i++) {
      if (place === 'road' && Math.abs(i - 7) < 2) { if (r.next() < 0.5) put('dots' + (2 + r.int(2)), i, j, 0.35); continue; }
      const q = r.next(); if (place === 'page') { if (j % 2 === 0 && q < 0.8) put('l' + text[(i * 3 + j * 7) % text.length], i, j, 0.09); }
      else if (q < 0.16) put(place === 'library' ? 'dots1' : ['grass1', 'grass2', 'dots1', 'dots3', 'bush'][r.int(5)], i, j, 0.3);
    }
    if (place === 'library') for (const i of [2, 12]) put('candle', i, 3, 1);
    x.strokeStyle = '#d8432b'; x.lineWidth = 1; x.beginPath(); for (let j = 0; j <= 26; j++) { const y = 3 * T + j * 8, px = W * T / 2 + Math.sin(j * 0.55 + seed) * 22; if (j) x.lineTo(px, y); else x.moveTo(px, y); } x.stroke(); // her mother's thread
    const l = x.createRadialGradient(W * T / 2, H * T * 0.86, 10, W * T / 2, H * T * 0.86, 130); l.addColorStop(0, '#ffe9b02e'); l.addColorStop(1, '#ffe9b000'); x.fillStyle = l; x.fillRect(0, 0, c.width, c.height);
    return c;
  }
  function room(seed, place) {
    if (INK[place]) return inkRoom(seed, place);
    const c = h('canvas', 'room px'), W = 15, H = 16, T = 16; c.width = W * T; c.height = H * T;
    const x = c.getContext('2d'), r = new window.RNG(seed); x.imageSmoothingEnabled = false;
    const wallRows = 3;
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      const wall = j < wallRows, name = wall ? 'wall' + (r.next() < 0.7 ? 1 : 2) : (place === 'yard' ? 'yard' : 'floor') + (r.next() < 0.93 ? 1 : 2 + r.int(2));
      if (A.has(name)) { A.tile(name, x, i * T, j * T); continue; }
      x.fillStyle = wall ? '#54483f' : ['#4a413a', '#4d443d', '#463d37'][r.int(3)]; x.fillRect(i * T, j * T, T, T);
      x.fillStyle = '#0003';
      if (wall) { x.fillRect(i * T, j * T + 7, T, 1); x.fillRect(i * T, j * T + 15, T, 1); x.fillRect(i * T + 4, j * T, 1, 7); x.fillRect(i * T + 12, j * T + 8, 1, 7); }
      else { x.fillRect(i * T, j * T, T, 1); x.fillRect(i * T, j * T, 1, T); if (r.next() < 0.12) x.fillRect(i * T + 4 + r.int(6), j * T + 5 + r.int(6), 4, 1); }
    }
    const wash = { yard: '#2a1838', hall: '#16264a' }[place]; if (wash) { x.globalAlpha = place === 'yard' ? 0.42 : 0.38; x.fillStyle = wash; x.fillRect(0, 0, c.width, c.height); x.globalAlpha = 1; }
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

  // A view of a room across the top of a page.
  function strip(names, scale, place, seed, extra) {
    const s = h('div', 'strip'), c = h('div', 'cast'); c.append(...names.map((n) => A.sprite(n, scale))); if (extra) c.insertAdjacentHTML('beforeend', extra);
    s.append(room(seed || 7, place), c); return s;
  }
  function help() {
    const dl = h('dl');
    dl.innerHTML = [
      ['Three actions a turn', 'Playing a card costs one. So does moving a card.'],
      ['Merge', 'Two identical cards side by side merge into a stronger one, up to rank 3. Drag a card next to its twin.'],
      ['Types', 'Ember beats Thorn, Thorn beats Tide, Tide beats Ember. The stronger side deals 30% more and the weaker side 20% less. Pick a card and arrows show who it is good against.'],
      ['Weave', 'Your third card each turn can finish a weave. Three different heroes: everyone gains a shield. The same hero three times: the third card is 50% stronger.'],
      ['Ultimates', 'Playing and merging cards charges that hero. At 5 charge, their ultimate joins your hand.'],
      ['Read the fight', 'Tap a hero for their status and cards. Tap an enemy to aim, and again to see everything it can do.'],
      ['Shield', 'Blocks damage until your next turn. A shielded hero is safe from spikes. Enemies are not.'],
      ['The dark', 'In the Ink, enemies you have not lit hide their moves and take 30% less damage. Hitting one lights it until the end of your next turn. Any Ember card lights them all.'],
      ['Get stronger', 'Study tomes to level up. Spend silk on skills. Wear three pieces of one gear set for its bonus. At the level cap, use seals to ascend.'],
      ['Stars', 'Each stage has three: win, let nobody fall, and win quickly. Stars open chests on the story map.'],
    ].map(([a, b]) => '<div><dt>' + a + '</dt><dd>' + b + '</dd></div>').join('');
    popup('How to play', dl);
  }
  function menu(...extra) {
    const d = h('div'); d.style.cssText = 'display:grid;gap:14px'; const flip = (name, on, fn) => btn('btn alt', name + ': ' + (on ? 'on' : 'off'), (x) => { x.textContent = name + ': ' + (fn() ? 'on' : 'off'); });
    d.append(btn('btn', 'How to play', help), flip('Sound', g.Sound.on, () => g.Sound.toggle()), flip('Attack cut-ins', g.Cutin.on, () => g.Cutin.toggle()), ...extra);
    popup('Menu', d);
  }

  g.Kit = { theme, app, sheet, calm, snd, wait, speed, HUES, h, btn, show, close, popup, bar, type, artOf, effects, room, strip, help, menu, pref,
    get double() { return double; }, set double(v) { double = v; pref('double', v ? 'on' : 'off'); }, get auto() { return auto; }, set auto(v) { auto = v; pref('auto', v ? 'on' : 'off'); } };
})(window);
