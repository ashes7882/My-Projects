// Characters on the page, small portraits, and icons (inline SVG).
(function (g) {
  const L = g.DOLLS, HD = g.HD, made = new Map(); let held = 0;
  // A painted figure at r pixels per unit. Recent ones are kept, up to about 90 MB.
  function doll(name, pose, r) {
    const k = name + '|' + pose + '|' + r.toFixed(2); let c = made.get(k); if (c) { made.delete(k); made.set(k, c); return c; }
    c = HD.figure(name, pose, r); made.set(k, c); held += c.width * c.height; for (const [q, v] of made) { if (held < 23e6 || q === k) break; made.delete(q); held -= v.width * v.height; } return c;
  }
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches, live = new Set();
  // A living character. unit = CSS pixels per drawing unit; it takes up 48 by 48 units of layout.
  function actor(name, unit) { if (g.Scene.has(name)) return g.Scene.figure(name, unit);
    const r = unit * HD.density(), c = document.createElement('canvas'), x = c.getContext('2d'); c.className = 'px doll'; c.width = Math.ceil(L.BW * r); c.height = Math.ceil(L.BH * r);
    c.style.cssText = 'width:' + L.BW * unit + 'px;height:' + L.BH * unit + 'px;margin:' + L.BY * unit + 'px ' + (48 - L.BX - L.BW) * unit + 'px ' + (48 - L.BY - L.BH) * unit + 'px ' + L.BX * unit + 'px;animation-delay:-' + (Math.random() * 3).toFixed(2) + 's';
    let hold = 0; const draw = (pose) => { x.clearRect(0, 0, c.width, c.height); x.drawImage(doll(name, pose, r), 0, 0); }; draw('idle');
    c.blink = () => { if (!hold) { draw('blink'); setTimeout(() => { if (!hold) draw('idle'); }, 130); } };
    c.act = (pose, ms) => { clearTimeout(hold); draw(pose); hold = ms ? setTimeout(() => { hold = 0; draw('idle'); }, ms) : 1; };
    if (L.BLINKS.includes(name)) live.add(c); return c;
  }
  if (!still) setInterval(() => { for (const c of live) if (c.isConnected) { c.seen = true; if (Math.random() < 0.16) c.blink(); } else if (c.seen) live.delete(c); }, 600);
  // Part of a figure: x0, y0, w and h are in drawing units.
  function crop(name, pose, x0, y0, w, h, css) {
    const r = css / w * Math.min(3, Math.max(2, g.devicePixelRatio || 1)), c = document.createElement('canvas'); c.className = 'px'; c.width = Math.round(w * r); c.height = Math.round(h * r); c.getContext('2d').drawImage(doll(name, pose, r), (L.BX - x0) * r, (L.BY - y0) * r); c.style.width = css + 'px'; c.style.height = css * h / w + 'px'; return c;
  }
  const HEAD = { moth: [8, -9, 34], odo: [7, -1, 36] };
  const face = (name, css) => { if (g.Scene.has(name)) return g.Scene.face(name, css); const [x, y, w] = HEAD[name] || [10, 0, 30]; return crop(name, 'idle', x, y, w, w, css); };
  const sprite = (name, scale) => (scale < 2.8 ? (L.WHO[name] && /^chest/.test(name) ? crop(name, 'idle', 3, 1, 42, 46, 18 * scale) : face(name, 18 * scale)) : actor(name, scale / 2));

  const P = {
    bash: 'M4 4h10l6 8-6 8H4l5-8z', wall: 'M12 2l9 3v7c0 5-4 8-9 10-5-2-9-5-9-10V5z',
    gate: 'M3 21V9a9 9 0 0118 0v12h-3V11h-3v10h-2V11h-2v10H9V11H6v10z',
    aim: 'M11 1h2v4.100A7 7 0 0118.900 11H23v2h-4.100A7 7 0 0113 18.900V23h-2v-4.100A7 7 0 015.100 13H1v-2h4.100A7 7 0 0111 5.100zM12 7a5 5 0 100 10 5 5 0 000-10zm0 3.500a1.500 1.500 0 110 3 1.500 1.500 0 010-3z', bolt: 'M14 1L4 13h6l-3 10L20 9h-7z', storm: 'M7 13a5 5 0 01-.5-9.900A6 6 0 0117.500 4 4.500 4.500 0 0118 13h-4l2-4h-4l-3 5h3l-2 6 6-7h2M5 15l-2 5M19 15l-2 5', thunder: 'M12 0l2 6 5-4-2 6 6 1-6 3 4 5-6-2 1 7-4-5-4 5 1-7-6 2 4-5-6-3 6-1-2-6 5 4z',
    spear: 'M23 1l-2 9-4-1.500L5.500 19l-2-2L14.500 6.500 13 3zM4.500 17.500l2 2-4 3.500-1.500-1.500z', falcon: 'M0 4c5-1 9 2 11 6 1-5 6-9 13-9-1 5-3 8-7 9 1 1 1.500 3 .5 4L13 16l-1 7-2-1-1-6C4 15 1 10 0 4z', dawnbird: 'M12 7a4 4 0 0 0-4 4c0 2 2 4 4 4s4-2 4-4a4 4 0 0 0-4-4zM0 3c4 0 7 2 8 5l-2 5C2 12 0 8 0 3zM24 3c-4 0-7 2-8 5l2 5c4-1 6-5 6-10zM11 0h2v5h-2zM6 16l2 1.500L6 22l-1.500-1zM11 17h2v7h-2zM18 16l-2 1.500 2 4.500 1.500-1z',
    edge: 'M20 2L9 9l-6 13 13-7zM17 13l5 3-3 6-6-3zM3 3l5 2-3 5-4-3z', shards: 'M12 0l3 6-3 5-3-5zM24 12l-6 3-5-3 5-3zM12 24l-3-6 3-5 3 5zM0 12l6-3 5 3-5 3zM19.500 4.500l-1 4-3 0 0-3zM19.500 19.500l-4-1 0-3 3 0zM4.500 19.500l1-4 3 0 0 3zM4.500 4.500l4 1 0 3-3 0z', lake: 'M1 15h7l2-5 2 5 3-9 2 9h6v2H1zM3 19h18v1.500H3zM6 22h12v1.500H6zM11 1l1.500 3L11 7 9.500 4zM18 2l1 2-1 2-1-2z',
    iron: 'M3 3h11l3 3h4v5h-4l-3 2H3zM8 13h4l1 10H7z', warm: 'M12 1c1 3 4 4 4 8a4 4 0 01-8 0c0-2 1-3 2-4 0 1 .500 2 1 2 1-1 1-4 1-6zM3 15c2-1 4 0 6 1.500h4c1.500 0 1.500 2 0 2h-3v.700h5l4-2.700c1.500-1 2.700.800 1.500 2L16 23H8l-5-3z', hearth: 'M2 3h20v3h-1v16h-4v-7a5 5 0 00-10 0v7H3V6H2zM12 11c.600 2 3 3 3 6a3 3 0 01-6 0c0-1.300.600-2 1.300-2.700.200.700.500 1.200 1 1.200.700-.800.700-3 .700-4.500z',
    skate: 'M6 2h6v7l6 3c2 1 3 2 3 5H5zM3 19h19v1c0 2-1 3-3 3H5v-2h13c1 0 1-.3 1-1H3zM7 17h2v2H7zm8 0h2v2h-2z', fort: 'M2 22l2-9 3 3 2-9 3 5 3-10 3 11 2-4 2 13z', whiteout: 'M11 1h2v4l3-2 1 2-4 3v3l3-2 .400-5 2 .200-.200 3.400 3.300-1.900 1 1.700-3.300 1.900 3.100 1.700-1.100 1.700-4.300-2.500L13 12l3 1.700 4.300-2.500 1.100 1.700-3.100 1.700 3.300 1.900-1 1.700-3.300-1.900.200 3.400-2 .200-.400-5-3-2v3l4 3-1 2-3-2v4h-2v-4l-3 2-1-2 4-3v-3l-3 2-.400 5-2-.200.200-3.400-3.300 1.900-1-1.700 3.300-1.900-3.100-1.700 1.100-1.700L8 13.700 11 12 8 10.300l-4.300 2.500-1.100-1.700 3.100-1.700-3.300-1.900 1-1.700 3.300 1.900L6.500 4.300l2-.200.400 5 3 2V8L8 5l1-2 3 2z',
    pounce: 'M5 2c2 6 2 12-1 20 5-6 6-13 1-20zM12 1c2 7 2 14-1 22 6-7 6-15 1-22zM19 2c2 6 2 12-1 20 5-6 6-13 1-20z',
    light: 'M12 1c1 4 5 6 5 11a5 5 0 01-10 0c0-2 1-3 2-5 1 1 2 1 2 2 1-3 1-5 1-8zM5 19h14v2H5zM8 22h8v1.500H8z',
    dawn: 'M4 17a8 8 0 0116 0zM11 3h2v4h-2zM2 9.500l1.500-1.400 2.800 2.800-1.400 1.400zM22 9.500l-1.500-1.400-2.800 2.800 1.400 1.400zM1 19h22v2H1z',
    jar: 'M8 2h8v3H8zM7 6h10c0 2 2 3 2 5v8a3 3 0 01-3 3H8a3 3 0 01-3-3v-8c0-2 2-3 2-5zm5 5a3.5 3.5 0 100 7 3.5 3.5 0 000-7z',
    needle: 'M21 3L9 13l-6 8 8-6L21 3zM17 5a1 1 0 100 2 1 1 0 000-2z', drop: 'M12 2c4 6 7 9 7 13a7 7 0 01-14 0c0-4 3-7 7-13z',
    burst: 'M12 1l2.5 6.5L21 4l-3.5 6.5L23 12l-5.5 1.5L21 20l-6.5-3.5L12 23l-2.5-6.5L3 20l3.5-6.5L1 12l5.5-1.5L3 4l6.5 3.5z',
    flame: 'M12 2c1 5 7 7 7 13a7 7 0 01-14 0c0-3 2-4 3-7 1 1 2 2 2 3 1-3 2-5 2-9z',
    moon: 'M15 2a10 10 0 107 15A9 9 0 0115 2z',
    heart: 'M12 21C5 15 2 12 2 8a5 5 0 0110-2 5 5 0 0110 2c0 4-3 7-10 13z',
    sun: 'M12 7a5 5 0 100 10 5 5 0 000-10zM11 1h2v4h-2zM11 19h2v4h-2zM1 11h4v2H1zM19 11h4v2h-4zM4 5l1.5-1.5 3 3L7 8zM16 17.5l1.5-1.5 3 3-1.5 1.5zM4 19l3-3 1.5 1.5-3 3zM16 6.5l3-3L20.5 5l-3 3z',
    sword: 'M21 2l-9 7-5 6 2 2 6-5zM5 14l5 5-2 1-2-1-3 3-1-1 3-3-1-2z', sweep: 'M2 6c9-4 18 1 20 13-5-7-12-9-20-7l4-3z',
    up: 'M12 2l9 10h-6v10H9V12H3z', echo: 'M2 5h11a2 2 0 012 2v5a2 2 0 01-2 2H7l-4 4v-4H2a1 1 0 01-1-1V6a1 1 0 011-1zM17 8h4a2 2 0 012 2v6a2 2 0 01-2 2v3l-3-3h-5l2-2h2z', fray: 'M4 3h7l-2 5 4 3-4 4 2 6H4zM13 3h7v18h-7l-1-5 4-5-4-3z', summon: 'M12 3v6M12 3a4 4 0 014 4v5h4l-8 9-8-9h4V7a4 4 0 014-4z',
    stun: 'M13 1L4 14h6l-1 9 10-14h-7z', chest: 'M3 10V7a4 4 0 014-4h10a4 4 0 014 4v3h-7v3h-4v-3zM3 12h5v3h8v-3h5v9H3z',
    hat: 'M6 15C6 8 8.5 4 12 4s6 4 6 11c2 .5 4 1.4 4 2.6C22 19.600 17.500 21 12 21S2 19.600 2 17.600C2 16.400 4 15.500 6 15zM7.500 13.200h9c-.1-.9-.2-1.700-.4-2.500H7.900c-.2.8-.3 1.600-.4 2.500z', glove: 'M7 21v-5L3.600 11.200c-1-1.500 1-3 2.200-1.800L8 11.600V4.400c0-1.700 2.400-1.700 2.400 0V9h.7V3.200c0-1.700 2.400-1.700 2.400 0V9h.7V4c0-1.700 2.400-1.700 2.400 0v5.600h.7V6.600c0-1.600 2.200-1.600 2.200 0v7.200c0 1.500-.6 2.700-1.500 3.700V21z', boot: 'M8 2h8v10.500l4.500 2.500c1 .6 1.500 1.500 1.500 2.600V20H7c-.6-3 .6-5 .6-8zM7 21.200h15V23H7z', home: 'M12 2.6L1.6 12H5v9h5.2v-6h3.6v6H19v-9h3.4z', bars: 'M3 5h18v3H3zM3 10.5h18v3H3zM3 16h18v3H3z', camp: 'M12 2c1 4 5 5 5 10a5 5 0 01-10 0c0-3 2-3 3-5l1 2c1-2 1-4 1-7zM3 19l18-3v3L3 22z', coin: 'M8 3h8v3H8zM9 7h6v10H9zM8 18h8v3H8z', ask: 'M7 8a5 5 0 119 3c-1 1-3 2-3 5h-3c0-4 3-5 3-7a1.5 1.5 0 00-3-1zM10 18h3v3h-3z',
    leaf: 'M20 3C9 3 4 8 4 14c0 2 .6 3.6 1.5 5L3 21.5 4.5 23l2.7-2.7C8.5 21 10 21 11 21c7 0 9-8 9-18zM8 17c2-5 5-8 9-10-3 4-5 7-7.5 11z', coat: 'M8 3l4 3 4-3 6 4-2 6-3-1v9H7v-9l-3 1-2-6zM11 9v9h2V9z', ring: 'M12 6l-3-4h6zM12 7a7.5 7.5 0 100 15 7.5 7.5 0 000-15zm0 3a4.5 4.5 0 110 9 4.5 4.5 0 010-9z',
    blot: 'M12 3a7 7 0 016 4c3 0 4 3 3 5 1 3-1 6-4 6-1 3-6 4-8 2-3 1-6-1-6-4-2-2-1-5 1-6 0-4 4-7 8-7zM4 3a2 2 0 110 4 2 2 0 010-4zM20 19a2 2 0 110 4 2 2 0 010-4z', pen: 'M21 2C12 3 7 8 6 14l-3 8 2 1 3-6c6 0 11-5 13-15zM9 14c2-4 5-7 8-9-2 4-4 7-8 9z', page: 'M5 2h10l5 5v15H5zM14 3v5h5zM8 11h9v1H8zM8 14h9v1H8zM8 17h6v1H8z', dark: 'M15 2a10 10 0 107 15A9 9 0 0115 2z',
    sunder: 'M12 2l9 3v7c0 5-4 8-9 10l1-6-3-2 3-4-2-3zM10 2.7L3 5v7c0 4 3 7 6 9l1-5-3-2 3-4-2-3z', horn: 'M3 9h5l9-6v18l-9-6H3zM19 8c2 1 2 7 0 8zM5 16h3l1 5H6z', oath: 'M11 1h2l1 13h4v3h-4v5h-4v-5H6v-3h4z',
    star: 'M12 2l3 7 7 .7-5.3 4.8L18.5 22 12 18l-6.5 4 1.8-7.5L2 9.7 9 9z', lock: 'M6 10V7a6 6 0 0112 0v3h2v12H4V10zM9 10h6V7a3 3 0 00-6 0z', book: 'M3 4c4-1 7 0 9 2 2-2 5-3 9-2v15c-4-1-7 0-9 2-2-2-5-3-9-2z', seal: 'M12 2l2.5 2 3-.5 1 3 2.5 2-1 3 1 3-2.5 2-1 3-3-.5L12 21l-2.5-2-3 .5-1-3L3 14.5l1-3-1-3 2.5-2 1-3 3 .5zM12 8a3.5 3.5 0 100 7 3.5 3.5 0 000-7z', bag: 'M8 8V6a4 4 0 018 0v2h4l1 14H3L4 8zM10 8h4V6a2 2 0 00-4 0z',
    skull: 'M12 2a9 9 0 00-9 9c0 3 2 5 4 6v4h10v-4c2-1 4-3 4-6a9 9 0 00-9-9zM8 9a2 2 0 110 5 2 2 0 010-5zm8 0a2 2 0 110 5 2 2 0 010-5z', crown: 'M2 6l5 5 5-8 5 8 5-5-2 14H4z',
    spikes: 'M2 21l4-15 4 15zM8 21l4-19 4 19zM14 21l4-15 4 15z',
  };
  const icon = (n, cls) => '<svg class="ic ' + (cls || '') + '" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="' + P[n] + '"/></svg>';
  // The stolen sun, in ten pieces: the mark of this game. won: how many of them are back (they are lit). The same pieces hang over the fireplace in the tavern (tools/3d/tavern3d_room.py)
  const SUN = [[[-25.0,-14.0],[-10.6,-27.4],[11.3,-13.2],[11.3,-10.9],[-4.1,1.9],[-19.9,3.6],[-20.0,3.5]],[[51.0,-1.9],[49.9,4.8],[48.3,9.9],[47.7,9.7],[22.3,-12.3],[22.6,-14.7],[36.2,-37.4],[40.6,-33.1],[44.6,-27.7],[47.7,-21.7],[49.8,-15.3],[50.9,-8.6]],[[5.1,49.4],[0.2,50.3],[-6.5,50.4],[-6.7,50.4],[-21.3,20.8],[-21.0,15.0],[-5.3,12.0],[8.4,26.9]],[[-41.5,-29.6],[-39.9,-32.9],[-36.1,-38.5],[-31.4,-43.3],[-26.1,-47.4],[-20.1,-50.6],[-13.8,-52.8],[-12.1,-53.1],[-13.3,-35.4],[-26.5,-20.8]],[[19.1,-20.2],[-4.2,-32.1],[-3.2,-49.8],[1.7,-50.8],[8.5,-51.0],[15.2,-50.2],[21.7,-48.4],[27.8,-45.5],[28.3,-45.2]],[[-12.0,50.1],[-18.5,49.1],[-24.9,47.2],[-31.0,44.2],[-36.5,40.3],[-41.0,36.0],[-26.5,20.4]],[[46.5,18.0],[46.3,19.3],[44.4,25.8],[41.4,31.9],[37.6,37.4],[32.9,42.3],[27.5,46.4],[21.6,49.5],[15.2,51.8],[13.4,52.1],[16.7,29.5],[45.9,17.9]],[[-43.8,29.2],[-44.1,28.8],[-47.3,22.9],[-49.6,16.5],[-50.9,9.9],[-50.9,9.4],[-26.2,10.0],[-26.1,10.1],[-27.3,15.7]],[[16.0,23.0],[3.6,7.0],[19.0,-5.8],[46.1,14.0]],[[-51.9,4.3],[-52.5,-2.0],[-52.1,-8.7],[-50.6,-15.3],[-48.1,-21.6],[-46.6,-24.2],[-32.3,-14.1],[-27.2,3.3]]]; // tools/ink/sunbreak.py 14
  const sun = (won, cls = '') => '<svg class="sun10 ' + cls + '" viewBox="-60 -60 120 120" aria-hidden="true">' + SUN.map((p, i) => { const at = [9, 0, 4, 7, 2, 5, 8, 1, 6, 3].indexOf(i), on = at < won, cx = p.reduce((a, v) => a + v[0], 0) / p.length, cy = p.reduce((a, v) => a + v[1], 0) / p.length, n = p.length, f = p.slice(Math.floor(n * 0.45), Math.floor(n * 0.45) + 3), L = (q) => 'M' + q.map((v) => v.join(' ')).join('L') + 'z'; return '<g class="' + (on ? 'on' : 'off') + '" style="--d:' + (i * 0.7 % 4).toFixed(1) + 's;--x:' + (cx / 26).toFixed(2) + 'px;--y:' + (cy / 26).toFixed(2) + 'px"><path class="a" fill="' + (on ? ['#fcca4e', '#f7b43c', '#ffd970'][i % 3] : ['#5b4377', '#4d3868', '#664c84'][i % 3]) + '" d="' + L(p) + '"/><path class="b" d="' + L([[+cx.toFixed(1), +cy.toFixed(1)], ...f]) + '"/><path class="c" d="' + L(p) + '"/></g>'; }).join('') + '</svg>';
  g.Art = { sun, ready: Promise.resolve(), sprite, doll, crop, face, icon };
})(window);
