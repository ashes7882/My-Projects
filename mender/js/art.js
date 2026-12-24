// Pictures: sprites come from the art pack when present, otherwise plain stand-ins. Icons are inline SVG.
(function (g) {
  const A = g.ART_DATA, S = 16, inked = {};
  const sheets = A.sheets.map((src) => { const im = new Image(); im.src = src; return im; });
  const ready = Promise.all(sheets.map((im) => new Promise((ok) => { if (im.complete) ok(); else im.onload = im.onerror = () => ok(); })));

  // Black-and-white sprites are only white pixels. Fill the inside and add an outline, so they read on any ground.
  function ink(name) {
    if (inked[name]) return inked[name];
    const f = A.frames[name], N = S + 2, c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d');
    x.drawImage(sheets[1], f[0], f[1], S, S, 1, 1, S, S); const d = x.getImageData(0, 0, N, N), solid = Array.from({ length: N * N }, (_, k) => d.data[k * 4 + 3] > 100), on = (i, j) => i >= 0 && j >= 0 && i < N && j < N && solid[j * N + i];
    const out = new Uint8Array(N * N), todo = [[0, 0]]; out[0] = 1; // everything reachable from the corner is outside
    while (todo.length) { const [i, j] = todo.pop(); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const p = i + a, q = j + b; if (p < 0 || q < 0 || p >= N || q >= N || out[q * N + p] || on(p, q)) continue; out[q * N + p] = 1; todo.push([p, q]); } }
    const flip = name.endsWith('2') && name !== 'dots2' && !/^(tree|grass|shelf|house)/.test(name), light = flip ? 16 : 244, dark = flip ? 244 : 10;
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = (j * N + i) * 4; let v = -1; if (on(i, j)) v = light; else if (!out[j * N + i] || on(i - 1, j) || on(i + 1, j) || on(i, j - 1) || on(i, j + 1)) v = dark; d.data[k] = d.data[k + 1] = d.data[k + 2] = Math.max(0, v); d.data[k + 3] = v < 0 ? 0 : 255; }
    x.putImageData(d, 0, 0); return (inked[name] = c);
  }
  // Draw a 16 by 16 sprite at dx, dy.
  function tile(name, x, dx, dy) { const f = A.frames[name]; if (!f) return; if (f[2]) x.drawImage(ink(name), dx - 1, dy - 1); else x.drawImage(sheets[0], f[0], f[1], S, S, dx, dy, S, S); }
  // Scenery: plain white pixels with no outline.
  function flat(name, x, dx, dy) { const f = A.frames[name]; x.drawImage(sheets[1], f[0], f[1], S, S, dx, dy, S, S); }
  // ---------- drawn characters (js/doll.js, js/foes.js) ----------
  const L = g.DOLLS, inkSet = new Set(L.INK), made = {}, isDoll = (n) => !!L.WHO[n];
  function doll(name, pose, r) { // r = pixels per unit; results are kept
    const k = name + '|' + pose + '|' + r.toFixed(3); if (made[k]) return made[k];
    const c = new L.Pen(r); L.WHO[name](c, L.POSES[pose]); return (made[k] = c.done(inkSet.has(name) ? (name === 'copyist2' ? 'inv' : 'ink') : ''));
  }
  const live = new Set();
  // A character on the page. unit = CSS pixels per drawing unit; it takes up 48 by 48 units and breathes when idle.
  function actor(name, unit) {
    const px = unit >= 1.7 ? 2 : unit >= 1.1 ? 1.5 : 1, r = unit / px, c = document.createElement('canvas'), x = c.getContext('2d'); c.className = 'px doll'; c.width = Math.ceil(L.BW * r); c.height = Math.ceil(L.BH * r);
    c.style.cssText = 'width:' + c.width * px + 'px;height:' + c.height * px + 'px;margin:' + L.BY * unit + 'px ' + (48 - L.BX - L.BW) * unit + 'px ' + (48 - L.BY - L.BH) * unit + 'px ' + L.BX * unit + 'px';
    let held = 0; const draw = (pose) => { x.clearRect(0, 0, c.width, c.height); x.drawImage(doll(name, pose, r), 0, 0); }; draw('idle');
    c.breathe = (n) => { if (!held) draw(n ? 'idle2' : 'idle'); };
    c.act = (pose, ms) => { clearTimeout(held); draw(pose); held = ms ? setTimeout(() => { held = 0; draw('idle'); }, ms) : 1; };
    live.add(c); return c;
  }
  let beat = 0; if (!matchMedia('(prefers-reduced-motion: reduce)').matches) setInterval(() => { beat++; for (const c of live) if (c.isConnected) { c.seen = true; c.breathe(beat % 2); } else if (c.seen) live.delete(c); }, 520);
  // Part of a drawing: x0, y0 and size are in drawing units.
  function crop(name, pose, x0, y0, w, h, css, fine) {
    const r = css / w * (fine || 1) , c = document.createElement('canvas'), k = doll(name, pose, r); c.className = 'px'; c.width = Math.round(w * r); c.height = Math.round(h * r); c.getContext('2d').drawImage(k, Math.round((L.BX - x0) * r), Math.round((L.BY - y0) * r)); c.style.width = css + 'px'; c.style.height = css * h / w + 'px'; return c;
  }
  const HEAD = { moth: [8, -9, 34], odo: [7, -1, 36] };
  const face = (name, css) => { const [x, y, w] = HEAD[name] || [10, 0, 30]; return crop(name, 'idle', x, y, w, w, css, css < 40 ? 1.5 : 0.75); };

  function sprite(name, scale) {
    if (isDoll(name)) return scale < 2.8 ? face(name, 18 * scale) : actor(name, scale / 2);
    const c = document.createElement('canvas'), pad = A.frames[name][2] ? 1 : 0; c.className = 'px'; c.width = c.height = S + pad * 2; const x = c.getContext('2d'); x.imageSmoothingEnabled = false; tile(name, x, pad, pad);
    c.style.width = c.style.height = c.width * scale + 'px'; if (pad) c.style.margin = -scale + 'px'; return c;
  }

  const P = {
    bash: 'M4 4h10l6 8-6 8H4l5-8z', wall: 'M12 2l9 3v7c0 5-4 8-9 10-5-2-9-5-9-10V5z',
    gate: 'M3 21V9a9 9 0 0118 0v12h-3V11h-3v10h-2V11h-2v10H9V11H6v10z',
    needle: 'M21 3L9 13l-6 8 8-6L21 3zM17 5a1 1 0 100 2 1 1 0 000-2z', drop: 'M12 2c4 6 7 9 7 13a7 7 0 01-14 0c0-4 3-7 7-13z',
    burst: 'M12 1l2.5 6.5L21 4l-3.5 6.5L23 12l-5.5 1.5L21 20l-6.5-3.5L12 23l-2.5-6.5L3 20l3.5-6.5L1 12l5.5-1.5L3 4l6.5 3.5z',
    flame: 'M12 2c1 5 7 7 7 13a7 7 0 01-14 0c0-3 2-4 3-7 1 1 2 2 2 3 1-3 2-5 2-9z',
    heart: 'M12 21C5 15 2 12 2 8a5 5 0 0110-2 5 5 0 0110 2c0 4-3 7-10 13z',
    sun: 'M12 7a5 5 0 100 10 5 5 0 000-10zM11 1h2v4h-2zM11 19h2v4h-2zM1 11h4v2H1zM19 11h4v2h-4zM4 5l1.5-1.5 3 3L7 8zM16 17.5l1.5-1.5 3 3-1.5 1.5zM4 19l3-3 1.5 1.5-3 3zM16 6.5l3-3L20.5 5l-3 3z',
    sword: 'M21 2l-9 7-5 6 2 2 6-5zM5 14l5 5-2 1-2-1-3 3-1-1 3-3-1-2z', sweep: 'M2 6c9-4 18 1 20 13-5-7-12-9-20-7l4-3z',
    up: 'M12 2l9 10h-6v10H9V12H3z', fray: 'M4 3h7l-2 5 4 3-4 4 2 6H4zM13 3h7v18h-7l-1-5 4-5-4-3z', summon: 'M12 3v6M12 3a4 4 0 014 4v5h4l-8 9-8-9h4V7a4 4 0 014-4z',
    stun: 'M13 1L4 14h6l-1 9 10-14h-7z', chest: 'M3 10V7a4 4 0 014-4h10a4 4 0 014 4v3h-7v3h-4v-3zM3 12h5v3h8v-3h5v9H3z',
    camp: 'M12 2c1 4 5 5 5 10a5 5 0 01-10 0c0-3 2-3 3-5l1 2c1-2 1-4 1-7zM3 19l18-3v3L3 22z', coin: 'M8 3h8v3H8zM9 7h6v10H9zM8 18h8v3H8z', ask: 'M7 8a5 5 0 119 3c-1 1-3 2-3 5h-3c0-4 3-5 3-7a1.5 1.5 0 00-3-1zM10 18h3v3h-3z',
    leaf: 'M20 3C9 3 4 8 4 14c0 2 .6 3.6 1.5 5L3 21.5 4.5 23l2.7-2.7C8.5 21 10 21 11 21c7 0 9-8 9-18zM8 17c2-5 5-8 9-10-3 4-5 7-7.5 11z', coat: 'M8 3l4 3 4-3 6 4-2 6-3-1v9H7v-9l-3 1-2-6zM11 9v9h2V9z', ring: 'M12 6l-3-4h6zM12 7a7.5 7.5 0 100 15 7.5 7.5 0 000-15zm0 3a4.5 4.5 0 110 9 4.5 4.5 0 010-9z',
    blot: 'M12 3a7 7 0 016 4c3 0 4 3 3 5 1 3-1 6-4 6-1 3-6 4-8 2-3 1-6-1-6-4-2-2-1-5 1-6 0-4 4-7 8-7zM4 3a2 2 0 110 4 2 2 0 010-4zM20 19a2 2 0 110 4 2 2 0 010-4z', pen: 'M21 2C12 3 7 8 6 14l-3 8 2 1 3-6c6 0 11-5 13-15zM9 14c2-4 5-7 8-9-2 4-4 7-8 9z', page: 'M5 2h10l5 5v15H5zM14 3v5h5zM8 11h9v1H8zM8 14h9v1H8zM8 17h6v1H8z', dark: 'M15 2a10 10 0 107 15A9 9 0 0115 2z',
    sunder: 'M12 2l9 3v7c0 5-4 8-9 10l1-6-3-2 3-4-2-3zM10 2.7L3 5v7c0 4 3 7 6 9l1-5-3-2 3-4-2-3z', horn: 'M3 9h5l9-6v18l-9-6H3zM19 8c2 1 2 7 0 8zM5 16h3l1 5H6z', oath: 'M11 1h2l1 13h4v3h-4v5h-4v-5H6v-3h4z',
    star: 'M12 2l3 7 7 .7-5.3 4.8L18.5 22 12 18l-6.5 4 1.8-7.5L2 9.7 9 9z', lock: 'M6 10V7a6 6 0 0112 0v3h2v12H4V10zM9 10h6V7a3 3 0 00-6 0z', book: 'M3 4c4-1 7 0 9 2 2-2 5-3 9-2v15c-4-1-7 0-9 2-2-2-5-3-9-2z', seal: 'M12 2l2.5 2 3-.5 1 3 2.5 2-1 3 1 3-2.5 2-1 3-3-.5L12 21l-2.5-2-3 .5-1-3L3 14.5l1-3-1-3 2.5-2 1-3 3 .5zM12 8a3.5 3.5 0 100 7 3.5 3.5 0 000-7z', bag: 'M8 8V6a4 4 0 018 0v2h4l1 14H3L4 8zM10 8h4V6a2 2 0 00-4 0z',
    skull: 'M12 2a9 9 0 00-9 9c0 3 2 5 4 6v4h10v-4c2-1 4-3 4-6a9 9 0 00-9-9zM8 9a2 2 0 110 5 2 2 0 010-5zm8 0a2 2 0 110 5 2 2 0 010-5z', crown: 'M2 6l5 5 5-8 5 8 5-5-2 14H4z',
    spikes: 'M2 21l4-15 4 15zM8 21l4-19 4 19zM14 21l4-15 4 15z',
  };
  const icon = (n, cls) => '<svg class="ic ' + (cls || '') + '" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="' + P[n] + '"/></svg>';
  g.Art = { ready, sprite, doll, isDoll, crop, face, tile, flat, icon, has: (n) => !!A.frames[n] };
})(window);
