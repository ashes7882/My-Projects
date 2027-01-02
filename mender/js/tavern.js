// The Early Bird: everybody you have won over, in one room, with nothing to do for once.
// The room is a real one (tools/3d/tavern3d.py), inked over (tools/ink/tavern_paint.py). A place in it is [X, d]: across the picture, which is 1200 wide, and how many metres away.
(function (g) {
  const D = g.DATA, S = g.STORY, K = g.Kit, { h } = K, W = 1200, H = 1800, floorY = (d) => 313 + 9025 / d, metre = (d) => 3112 / d;
  // stand: how much bigger their standing drawing has to be, to go with the others. seat: where their stool is. tall: how high the drawing of them on it is, in metres. top: how much of that is under their hair
  const HOME = { nim: { seat: [222, 7.95], tall: 1.35, top: 0.908, stand: 1.19, up: 1.66 }, neve: { seat: [985, 7.95], tall: 1.385, top: 0.918, stand: 1.16, up: 1.70 }, tess: { seat: [452, 10.7], tall: 1.405, top: 0.918, stand: 1.14, up: 1.62 }, vera: { seat: [752, 10.9], tall: 1.62, top: 0.88 }, bram: { seat: [1052, 11.0], tall: 1.445, top: 0.888, stand: 1.27, up: 1.80 }, iva: { seat: [142, 11.0], tall: 1.32, top: 0.88, stand: 1.24, up: 1.68 }, soot: { seat: [408, 8.15], tall: 0.62, top: 0.80 }, ruan: { seat: [548, 13.0], tall: 1.45, top: 0.9, stand: 1.20, up: 1.80 }, lark: { seat: [668, 12.6], tall: 1.50, top: 0.915, stand: 1.16, up: 1.72 }, rowan: { seat: [905, 12.4], tall: 1.48, top: 0.825, stand: 1.20, up: 1.84 }, marisol: { seat: [318, 12.0], tall: 1.47, top: 0.872, stand: 1.16, up: 1.74 } };
  const SPOTS = [[598, 10.0], [330, 9.6], [880, 9.5], [610, 12.0], [300, 11.9], [905, 11.9]], RUNS = [[408, 8.15], [600, 10.2], [800, 9.4], [330, 9.2], [560, 11.9]]; // where people go and stand, and where Soot does
  const LAMPS = [[150, 235, 74], [318, 370, 62], [470, 235, 50], [742, 300, 64], [905, 250, 74], [1075, 340, 64], [185, 805, 70], [345, 735, 62], [560, 215, 120], [1045, 640, 60]];
  // what the sky is like outside: one step brighter for every chapter that is over
  const SKY = [['#17173f', '#3a3580', '#6a52a4', '130%'], ['#262460', '#7a4a94', '#e2757c', '104%'], ['#4b57a8', '#e88a86', '#ffc27a', '66%'], ['#7fb4e6', '#ffd9a0', '#ffe9b8', '40%'], ['#6cb6f0', '#bfe3fa', '#fff0c8', '20%']];

  function open(sv) {
    const box = h('div', 'tav'), tv = h('div', 'tv'), people = []; let k = 0, bubbles = [], timers = []; box.append(tv);
    const later = (f, ms) => { const t = setTimeout(() => { timers = timers.filter((x) => x !== t); if (box.isConnected) f(); }, ms); timers.push(t); return t; };
    const put = (el, x, y, w, hh, z) => { el.style.cssText += ';position:absolute;left:' + x / W * 100 + '%;top:' + y / H * 100 + '%;width:' + w / W * 100 + '%;height:' + hh / H * 100 + '%;z-index:' + z; tv.append(el); return el; };
    const pic = (n, x, y, w, hh, z) => { const im = new Image(); im.alt = ''; im.src = 'art3d/room/tav-' + n + '.webp'; return put(im, x, y, w, hh, z); };
    const day = Math.min(SKY.length - 1, S.CHAPTERS.filter((c) => g.Game.hardOpen(sv, c.id)).length), [a, b, c, at] = SKY[day], sky = h('div', 'sky', (day < 2 ? Array.from({ length: 16 }, (_, i) => '<b style="left:' + (i * 37 % 100) + '%;top:' + (i * 23 % 62) + '%;animation-delay:-' + (i * 0.37 % 3).toFixed(2) + 's"></b>').join('') : '') + '<i></i>'); sky.style.cssText = '--s1:' + a + ';--s2:' + b + ';--s3:' + c + ';--sunat:' + at; put(sky, 400, 300, 280, 470, 0);
    pic('city', 400, 300, 280, 470, 0).style.filter = ['none', 'none', 'brightness(1.35)', 'brightness(1.7) saturate(.9)', 'brightness(1.9) saturate(.85)'][day]; pic('room', 0, 0, W, H, 1); pic('table', 372, 960, 460, 480, 1394);
    if (g.Scene.hearth) { const f = h('div', 'hearth9'); put(f, 860, 800, 230, 210, 2); f.make = () => f.replaceChildren(g.Scene.hearth(230 * k, 210 * k)); box.fire = f; }
    put(h('div', 'warm9'), 480, 560, 900, 900, 1300); LAMPS.forEach(([x, y, r], i) => { const e = put(h('div', 'lamp9'), x - r, y - r, 2 * r, 2 * r, 2); e.style.animationDelay = -(i * 0.83 % 3.4).toFixed(2) + 's'; });

    // one of them
    function seat(id, i) {
      const T = HOME[id], el = h('button', 'fig9'), inn = h('div', 'in9'), hit = h('div', 'hit9'), sh = h('div', 'shade9'), skin9 = !!(g.Living && g.Living.inSkin && g.Living.inSkin(id)), here = !skin9 && !!(g.Scene.sitting && g.Living && g.Living.PUP['sit' + id]), stool = here ? pic('stool', 0, 0, 10, 10, 2) : null; el.type = 'button'; el.setAttribute('aria-label', 'Talk to ' + D.HEROES[i].name);
      const p = { id, i, X: skin9 ? Math.max(225, Math.min(965, T.seat[0])) : T.seat[0], d: T.seat[1], el, inn, T, busy: 0, face: 1, up: !here, soot: id === 'soot', stands: id !== 'soot' && !here };
      p.high = () => (p.up ? (p.soot ? T.tall : T.up || 1.70) : T.tall) * metre(p.d) * (p.up && !p.soot ? 1 : T.top); // how far up their hair is, in the units of the picture
      const unit = (d) => 7.25 * k * (p.soot ? 312 : 540) * (8.3 / d) / 430 * (p.soot ? 1.05 : T.stand || 1);
      p.draw = () => { p.at = p.d; p.seated = here ? g.Scene.sitting(id, T.tall * metre(T.seat[1]) * k) : null; p.fig = p.up ? stand() : p.seated; p.pose = h('div', 'pose9'); p.pose.append(p.fig); inn.replaceChildren(p.pose); if (stool) { const m = metre(T.seat[1]), w = 0.50 * m, hh = 0.62 * m; stool.style.cssText += ';left:' + (T.seat[0] - w / 2) / W * 100 + '%;top:' + (floorY(T.seat[1]) - hh * 0.955) / H * 100 + '%;width:' + w / W * 100 + '%;height:' + hh / H * 100 + '%;z-index:' + (Math.round(floorY(T.seat[1])) - 2); stool.style.filter = 'brightness(.7)'; stool.hidden = !p.up; } p.set(); };
      const stand = () => { p.at = p.d; return g.Living && g.Living.roomy && g.Scene.has(id) ? g.Scene.figure(id, unit(p.d)) : g.Art.sprite(id, Math.max(3, unit(p.d))); };
      // walking has a drawing of its own (Scene.walking), for whoever has one. From one drawing to the next they fade, quickly
      p.swap = (f) => { const old = p.pose; p.fig = f; p.pose = h('div', 'pose9'); p.pose.append(f); inn.append(p.pose); if (old) { old.style.transition = 'opacity .13s'; old.style.opacity = 0; setTimeout(() => old.remove(), K.calm ? 0 : 150); } };
      const gait = (p.gait = (!skin9 && g.Scene.walks && g.Scene.walks(id)) || null); /* a skin is one standing drawing: no stool, and no legs of its own to walk on */ if (gait) later(gait.warm, 400);
      p.go = (d) => { const f = gait && gait.ready() ? g.Scene.walker(id, metre(d) * k) : null; if (!f) return false; p.at = d; p.swap(f); return true; };
      p.rise = (on) => { p.up = on; if (on && !K.calm && gait && gait.ready()) { if (stool) stool.hidden = false; return; } // straight into the walk
        if (stool) stool.hidden = !on; p.fig = on ? stand() : p.seated || stand(); p.face = 1; if (!on && p.seated) p.seated = g.Scene.sitting(id, T.tall * metre(T.seat[1]) * k); p.swap(!on && p.seated ? p.seated : p.fig); p.set(); };
      p.halt = () => { if (p.fig.rest) p.fig.rest(); else { p.face = 1; p.swap(stand()); } p.set(); }; // from a film they come to rest in the film
      el.append(sh, inn, hit); p.set = () => { const y = floorY(p.d), m = metre(p.d) * k, s = p.at / p.d; el.style.left = p.X / W * 100 + '%'; el.style.top = y / H * 100 + '%'; el.style.zIndex = Math.round(y); p.pose.style.transform = p.up ? 'scale(' + (s * p.face).toFixed(3) + ',' + s.toFixed(3) + ') translateY(' + (p.hop || 0).toFixed(1) + 'px) rotate(' + (p.lean || 0).toFixed(3) + 'rad)' : ''; const w = (p.soot ? 0.44 : p.up ? 0.52 : 0.72) * m; sh.style.width = w * 1.25 + 'px'; sh.style.height = w * 0.30 + 'px'; hit.style.width = (p.soot ? 0.5 : p.up ? 0.6 : 0.78) * m + 'px'; hit.style.height = p.high() * k + 'px'; };
      el.onclick = (e) => { e.stopPropagation(); K.snd('tap'); perform(p); const L = (S.CHAT || {})[id] || []; if (L.length) speak(p, L[p.n = ((p.n === undefined ? Math.floor(Math.random() * L.length) : p.n) + 1) % L.length], 3200); };
      tv.append(el); p.draw(); return p;
    }
    function perform(p) { if (p.busy) return 0; const f = p.fig, ms = f && f.show ? f.show(Math.floor(Math.random() * 3)) : 0; if (ms) { p.busy = 1; later(() => (p.busy = 0), ms); } return ms; }
    function hush() { bubbles.forEach((x) => x.remove()); bubbles = []; }
    function speak(p, text, ms) {
      hush(); const q = h('div', 'bub', ''); q.textContent = text; box.append(q); bubbles.push(q); const r = box.getBoundingClientRect(), t = tv.getBoundingClientRect(), w = Math.min(210, q.offsetWidth), x = t.left - r.left + p.X * k, y = t.top - r.top + (floorY(p.d) - p.high()) * k, left = Math.max(w / 2 + 8, Math.min(r.width - w / 2 - 8, x)); q.style.left = left + 'px'; q.style.top = Math.max(q.offsetHeight + 54, y - 8) + 'px'; q.style.setProperty('--tail', Math.max(14, Math.min(w - 14, w / 2 + x - left)) + 'px'); if (p.fig && p.fig.say) p.fig.say(text);
      later(() => { q.remove(); bubbles = bubbles.filter((z) => z !== q); }, ms || 1300 + text.length * 48);
    }
    function chat() { // two people who are both here
      const here = new Map(people.map((p) => [p.id, p])), L = (S.BANTER || []).filter((t) => t.every(([who]) => here.has(who))); if (!L.length || document.querySelector('#sheet:not([hidden])')) return 0; const t = L[chat.n = ((chat.n === undefined ? Math.floor(Math.random() * L.length) : chat.n) + 1 + Math.floor(Math.random() * 3)) % L.length]; let at = 0; for (const [who, text] of t) { const ms = 1250 + text.length * 50; later(() => speak(here.get(who), text, ms + 250), at); at += ms + 330; } return at;
    }
    // from here to there on foot, and round the table, not through it. A way is a line with corners; how far along it somebody is, is counted in metres
    function walk(p, X, d, then) {
      const near = (q) => q[1] < 8.9, way = [[p.X, p.d]], last = [X, d]; if (near(way[0]) !== near(last)) { const f = near(last) ? last : way[0]; way.push([f[0] < 600 ? 345 : 850, 9.35]); } way.push(last);
      const len = way.slice(1).map((b, i) => Math.hypot((b[0] - way[i][0]) / metre((b[1] + way[i][1]) / 2), b[1] - way[i][1])), far = len.reduce((a, b) => a + b, 0), legs = !K.calm && !p.soot && p.go((d + p.d) / 2), W9 = legs ? p.gait : null, film = W9 && W9.film ? Math.max(1, Math.round(far / W9.snap / W9.part)) * W9.part : 0, ms = film ? film / W9.fps * 1158 : far / (legs ? W9.pace : p.soot ? 1.15 : p.id === 'tess' ? 0.95 : 0.72) * 1000, t0 = performance.now(), hop = p.soot ? 15 : p.id === 'neve' || p.id === 'iva' ? 2.5 : 6; p.busy = 1; p.to = [X, d];
      const from = p.phase || 0; if (film) { p.phase = (from + film) % W9.film; p.fig.frame(from); } const end = () => { p.hop = p.lean = 0; p.busy = 0; p.to = null; p.X = X; p.d = d; p.set(); if (then) then(); }, turn = (a, b) => { if (Math.abs(b[0] - a[0]) > 8) p.face = (b[0] > a[0] ? -1 : 1) * (legs ? -1 : 1); }; turn(way[0], way[1]); p.set(); if (K.calm) return end();
      const step = (now) => { if (!box.isConnected) return; const t = Math.min(1, (now - t0) / ms), e = t < 0.12 ? t * t / 0.24 : t > 0.88 ? 1 - (1 - t) ** 2 / 0.24 : 0.06 + (t - 0.12) * 0.88 / 0.76; const gone = film ? Math.floor(film * e + 1e-6) / film * far : far * e; let m = gone, i = 0; while (i < len.length - 1 && m > len[i]) m -= len[i++]; const a = way[i], b = way[i + 1], u = len[i] ? Math.min(1, m / len[i]) : 1; turn(a, b); p.X = a[0] + (b[0] - a[0]) * u; p.d = 1 / (1 / a[1] + (1 / b[1] - 1 / a[1]) * u);
        if (film) p.fig.frame(from + Math.floor(film * e + 1e-6)); else if (legs) p.fig.step(gone, Math.min(1, (now - t0) / 260, (ms - (now - t0)) / 260)); else { const beat = far * e / (p.soot ? 0.20 : 0.36) * Math.PI; p.hop = -Math.abs(Math.sin(beat)) * hop * k; p.lean = (p.soot ? 0.03 : 0.028) * Math.sin(beat); } if (t >= 1) return end(); p.set(); requestAnimationFrame(step); }; requestAnimationFrame(step);
    }
    const free = (L, p) => L.filter(([x, d]) => people.every((q) => q === p || Math.hypot((q.to || [q.X])[0] - x, (floorY((q.to || [0, q.d])[1]) - floorY(d)) * 1.7) > (q.up ? 150 : 120)) && Math.hypot(p.X - x, floorY(p.d) - floorY(d)) > 60), any = (L) => L[Math.floor(Math.random() * L.length)];
    // up from the stool and over there; and back again, and down on it
    function send(p, X, d) { if (!p.up && p.seated) { p.rise(true); p.d -= 0.1; p.set(); } p.since = performance.now() + 1e9; walk(p, X, d, () => { p.since = performance.now(); if (p.fig && (p.fig.step || p.fig.rest)) return p.halt(); p.face = Math.random() < 0.6 ? 1 : p.face; p.set(); }); return p.id; }
    function home(p) { const [X, d] = p.T.seat; walk(p, X, d - 0.12, () => { p.X = X; p.d = d; p.rise(false); }); return p; }
    function stroll(who) { // somebody gets up and goes to stand somewhere else, and after a while sits down again
      const out = people.filter((p) => p.up && p.seated && !p.soot), back = out.find((p) => !p.busy && performance.now() - p.since > 6500); if (back && !who) return home(back);
      const can = people.filter((p) => !p.busy && (p.soot || !p.seated || (p.gait && !p.up && out.length < 2))), p = who || any(can); if (!p) return null; const to = any(free(p.soot ? RUNS : SPOTS, p)); if (!to) return null; send(p, to[0], to[1]); return p;
    }
    const fit = () => { const w = box.clientWidth, hh = box.clientHeight; if (!w) return; const nk = Math.max(w / W, hh / H); tv.style.width = W * nk + 'px'; tv.style.height = H * nk + 'px'; tv.style.marginLeft = -W * nk / 2 + 'px'; tv.style.top = -Math.min(420 * nk, Math.max(0, 1478 * nk - hh)) + 'px'; if (Math.abs(nk - k) > 0.004 || !people.length) { k = nk; people.forEach((p) => p.draw()); if (box.fire) box.fire.make(); } }; // a short screen loses the ceiling, not the people
    // it begins once it is on the page
    const life = () => { if (!box.isConnected) return; const r = Math.random(); if (r < 0.40) { const ms = chat(); later(life, (ms || 600) + 1900 + Math.random() * 2200); } else if (r < 0.76) { stroll(); later(life, 2400 + Math.random() * 2200); } else { const p = any(people); later(life, (perform(p) || 500) + 1200 + Math.random() * 1800); } };
    box.start = () => { fit(); D.HEROES.forEach((d, i) => { if (sv.heroes[i] && HOME[d.id]) people.push(seat(d.id, i)); }); later(() => people.length && perform(any(people)), 700); later(life, 2600); if (g.ResizeObserver) { const ro = new ResizeObserver(() => { if (!box.isConnected) return ro.disconnect(); fit(); people.forEach((p) => p.set()); }); ro.observe(box); } };
    Object.assign(box, { people, chat, stroll, send, home, perform, speak }); return box;
  }
  g.Tavern = { open, HOME };
})(window);
