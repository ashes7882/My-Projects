// The Early Bird: everybody you have won over, in one room, with nothing to do for once. Drawn in layers (tools/ink/tavern.py), so that people can sit behind the tables and stand behind the bar.
(function (g) {
  const D = g.DATA, S = g.STORY, K = g.Kit, { h } = K, W = 1200, H = 1480;
  const LAYER = { back: [0, 0, 1200, 1480, 1], bar: [0, 551, 506, 453, 3], seat1: [83, 927, 418, 310, 5], seat2: [750, 907, 368, 280, 5], table1: [25, 1093, 535, 387, 7], table2: [703, 1097, 463, 305, 7] };
  // home: where they like to be, in the units of the drawing (the feet), how tall, and between which layers. roam: whether they get up now and then
  const HOME = { bram: [236, 912, 432, 2], nim: [288, 1424, 540, 6], neve: [946, 1338, 482, 6], soot: [632, 1016, 250, 4, 1], tess: [772, 930, 398, 4, 1], iva: [586, 868, 384, 4, 1], vera: [1062, 900, 408, 4, 1] };
  const FLOOR = [[560, 872], [660, 936], [772, 930], [690, 1022], [632, 1016], [905, 972], [1062, 900], [560, 1010], [1010, 1000], [830, 1040]];
  // what the sky is like outside: one step brighter for every chapter that is over
  const SKY = [['#17173f', '#3a3580', '#6a52a4', '130%'], ['#262460', '#7a4a94', '#e2757c', '104%'], ['#4b57a8', '#e88a86', '#ffc27a', '66%'], ['#7fb4e6', '#ffd9a0', '#ffe9b8', '40%'], ['#6cb6f0', '#bfe3fa', '#fff0c8', '20%']];

  function open(sv, o = {}) {
    const box = h('div', 'tav'), tv = h('div', 'tv'), people = []; let k = 0.325, bubbles = [], dead = false, timers = []; box.append(tv);
    const later = (f, ms) => { const t = setTimeout(() => { timers = timers.filter((x) => x !== t); if (box.isConnected) f(); }, ms); timers.push(t); return t; };
    const put = (el, x, y, w, hh, z) => { el.style.cssText += ';left:' + x / W * 100 + '%;top:' + y / H * 100 + '%;width:' + w / W * 100 + '%;height:' + hh / H * 100 + '%;z-index:' + z; tv.append(el); return el; };
    const day = Math.min(SKY.length - 1, S.CHAPTERS.filter((c) => g.Game.hardOpen(sv, c.id)).length), [a, b, c, at] = SKY[day], sky = h('div', 'sky', (day < 2 ? Array.from({ length: 16 }, (_, i) => '<b style="left:' + (i * 37 % 100) + '%;top:' + (i * 23 % 62) + '%;animation-delay:-' + (i * 0.37 % 3).toFixed(2) + 's"></b>').join('') : '') + '<i></i>'); sky.style.cssText = '--s1:' + a + ';--s2:' + b + ';--s3:' + c + ';--sunat:' + at; put(sky, 500, 180, 310, 430, 0);
    for (const n in LAYER) { const [x, y, w, hh, z] = LAYER[n], im = new Image(); im.alt = ''; im.src = 'art3d/room/tav-' + n + '.webp'; put(im, x, y, w, hh, z); }
    put(h('div', 'fire9', '<svg viewBox="0 0 100 100" aria-hidden="true"><path fill="#e24e40" d="M8 100C-6 62 24 58 26 30C40 40 40 52 44 60C50 40 44 20 58 2C60 30 84 34 82 58C92 54 90 48 90 42C104 66 98 86 90 100Z"/><path fill="#f48e34" d="M20 100C8 76 28 68 32 52C40 60 42 70 48 72C54 58 50 44 58 30C62 52 80 60 74 80C80 80 82 76 82 74C88 86 84 94 80 100Z"/><path fill="#fcca4e" d="M32 100C24 84 38 80 42 70C48 78 52 80 54 72C58 82 70 84 66 100Z"/></svg>'), 984, 640, 130, 132, 1);

    // one of them
    function seat(id, i) {
      const [x, y, tall, z, roam] = HOME[id], el = h('button', 'fig9'), inn = h('div', 'in9'), hit = h('div', 'hit9'), sh = h('div', 'shade9'); el.type = 'button'; el.setAttribute('aria-label', 'Talk to ' + D.HEROES[i].name);
      const p = { id, i, x, y, tall, z, roam, el, inn, face: 1, busy: 0, spot: null, fig: null }; const u = () => 7.25 * k * tall / 430 * (id === 'soot' ? 1.05 : 1);
      p.draw = () => { p.fig = g.Living && g.Living.roomy && g.Scene.has(id) ? g.Scene.figure(id, u()) : g.Art.sprite(id, Math.max(3, u())); inn.replaceChildren(p.fig); hit.style.width = tall * 0.46 * k + 'px'; hit.style.height = tall * (z === 6 ? 0.98 : 0.95) * k + 'px'; sh.style.width = tall * 0.42 * k + 'px'; sh.style.height = tall * 0.075 * k + 'px'; };
      if (roam) el.append(sh); el.append(inn, hit); p.set = () => { el.style.left = p.x / W * 100 + '%'; el.style.top = p.y / H * 100 + '%'; el.style.zIndex = roam ? 4 : z; const s = roam ? 0.80 + 0.20 * (p.y - 860) / 60 * 0.55 + 0.14 : 1; inn.style.transform = 'scale(' + (s * p.face).toFixed(3) + ',' + s.toFixed(3) + ') translateY(' + (p.hop || 0).toFixed(1) + 'px) rotate(' + (p.lean || 0).toFixed(3) + 'rad)'; };
      el.onclick = (e) => { e.stopPropagation(); K.snd('tap'); perform(p); const L = (S.CHAT || {})[id] || []; if (L.length) speak(p, L[p.n = ((p.n === undefined ? Math.floor(Math.random() * L.length) : p.n) + 1) % L.length], 3200); };
      tv.append(el); p.draw(); p.set(); return p;
    }
    function perform(p) { if (p.busy) return 0; const f = p.fig, ms = f && f.show ? f.show(Math.floor(Math.random() * 3)) : 0; if (ms) { p.busy = 1; later(() => (p.busy = 0), ms); } return ms; }
    function hush() { bubbles.forEach((x) => x.remove()); bubbles = []; }
    function speak(p, text, ms) {
      hush(); const q = h('div', 'bub', ''); q.textContent = text; box.append(q); bubbles.push(q); const r = box.getBoundingClientRect(), t = tv.getBoundingClientRect(), w = Math.min(210, q.offsetWidth), x = t.left - r.left + p.x * k, y = t.top - r.top + (p.y - p.tall * (p.id === 'soot' ? 0.74 : 0.985)) * k, left = Math.max(w / 2 + 8, Math.min(r.width - w / 2 - 8, x)); q.style.left = left + 'px'; q.style.top = Math.max(q.offsetHeight + 54, y - 8) + 'px'; q.style.setProperty('--tail', Math.max(14, Math.min(w - 14, w / 2 + x - left)) + 'px'); if (p.fig && p.fig.say) p.fig.say(text);
      later(() => { q.remove(); bubbles = bubbles.filter((z) => z !== q); }, ms || 1300 + text.length * 48);
    }
    function chat() { // two people who are both here
      const here = new Map(people.map((p) => [p.id, p])), L = (S.BANTER || []).filter((t) => t.every(([who]) => here.has(who))); if (!L.length || document.querySelector('#sheet:not([hidden])')) return 0; const t = L[chat.n = ((chat.n === undefined ? Math.floor(Math.random() * L.length) : chat.n) + 1 + Math.floor(Math.random() * 3)) % L.length]; let at = 0; for (const [who, text] of t) { const ms = 1250 + text.length * 50; later(() => speak(here.get(who), text, ms + 250), at); at += ms + 330; } return at;
    }
    function stroll() { // somebody gets up and goes to stand somewhere else
      const can = people.filter((p) => p.roam && !p.busy); if (!can.length) return; const p = can[Math.floor(Math.random() * can.length)], free = FLOOR.filter(([x, y]) => (p.id !== 'soot' || y < 935 || (x > 520 && x < 740)) && people.every((q) => q === p || !q.roam || Math.hypot((q.to || q).x - x, ((q.to || q).y - y) * 1.6) > 130) && Math.hypot(p.x - x, p.y - y) > 60); if (!free.length) return; const [X, Y] = free[Math.floor(Math.random() * free.length)], x0 = p.x, y0 = p.y, far = Math.hypot(X - x0, Y - y0), ms = far / (p.id === 'soot' ? 0.21 : p.id === 'tess' ? 0.19 : 0.13), t0 = performance.now(), hop = p.id === 'soot' ? 15 : p.id === 'neve' || p.id === 'iva' ? 2.5 : 6; p.busy = 1; p.to = { x: X, y: Y }; p.face = X > x0 ? -1 : 1;
      const step = (now) => { if (!box.isConnected) return; const t = Math.min(1, (now - t0) / ms), e = t < 0.12 ? t * t / 0.24 : t > 0.88 ? 1 - (1 - t) ** 2 / 0.24 : 0.06 + (t - 0.12) * 0.88 / 0.76, beat = far * e / (p.id === 'soot' ? 62 : 48) * Math.PI; p.x = x0 + (X - x0) * e; p.y = y0 + (Y - y0) * e; p.hop = -Math.abs(Math.sin(beat)) * hop * k; p.lean = (p.id === 'soot' ? 0.03 : 0.028) * Math.sin(beat); if (t >= 1) { p.hop = p.lean = 0; p.busy = 0; p.to = null; if (Math.random() < 0.6) p.face = 1; } p.set(); order(); if (t < 1) requestAnimationFrame(step); }; if (K.calm) { p.x = X; p.y = Y; p.busy = 0; p.to = null; p.set(); order(); } else requestAnimationFrame(step);
    }
    let line = ''; const order = () => { const o = people.filter((p) => p.roam).sort((q, r) => q.y - r.y), now = o.map((p) => p.id).join(); if (now === line) return; line = now; o.forEach((p) => tv.append(p.el)); }; // whoever is further forward is painted last
    const fit = () => { const w = box.clientWidth, hh = box.clientHeight; if (!w) return; const nk = Math.max(w / W, Math.min((hh + 26) / H, w / W * 1.32)); tv.style.width = W * nk + 'px'; tv.style.height = H * nk + 'px'; tv.style.marginLeft = -W * nk / 2 + 'px'; if (Math.abs(nk - k) > 0.004 || !people.length) { k = nk; people.forEach((p) => p.draw()); } };
    // it begins once it is on the page
    const life = () => { if (!box.isConnected) return; const r = Math.random(); if (r < 0.40) { const ms = chat(); later(life, (ms || 600) + 1900 + Math.random() * 2200); } else if (r < 0.74) { stroll(); later(life, 2400 + Math.random() * 2200); } else { const p = people[Math.floor(Math.random() * people.length)]; later(life, (perform(p) || 500) + 1200 + Math.random() * 1800); } };
    box.start = () => { fit(); D.HEROES.forEach((d, i) => { if (sv.heroes[i] && HOME[d.id]) people.push(seat(d.id, i)); }); order(); later(() => people.length && perform(people[Math.floor(Math.random() * people.length)]), 700); later(life, 2600); if (g.ResizeObserver) { const ro = new ResizeObserver(() => { if (!box.isConnected) return ro.disconnect(); fit(); people.forEach((p) => p.set()); }); ro.observe(box); } };
    Object.assign(box, { people, chat, stroll, perform, speak }); return box;
  }
  g.Tavern = { open, HOME, LAYER };
})(window);
