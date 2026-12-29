// Card faces built from 3D renders. A card whose render has not loaded yet shows its colours first and the character as soon as it can.
(function (g) {
  const S = g.Scene, old = g.HD.cardEl, W = 92, H = 154, D = Math.min(3, Math.max(2, Math.ceil(g.devicePixelRatio || 1))), TAU = Math.PI * 2;
  // For each card: the render, where its face is (across, down), how wide to draw it, and whether to mirror it.
  const ART = /*ART*/{
    'odo|bash': ['odo-bash/04', 0.48, 0.4, 215, 1], 'odo|wall': ['odo-guard', 0.57, 0.42, 190, 0], 'odo|gate': ['odo-gate/10', 0.5, 0.4, 230, 0],
    'moth|flame': ['moth-flame/20', 0.56, 0.5, 215, 0], 'moth|heart': ['moth-heart', 0.5, 0.42, 205, 0], 'moth|sun': ['moth-sun/20', 0.47, 0.42, 205, 0],
    'nim|needle': ['nim3/steal', 0.655, 0.27, 205, 0], 'nim|jar': ['nim3/throw', 0.57, 0.42, 222, 0], 'nim|burst': ['nim3/whole', 0.5, 0.16, 150, 0],
    'soot|pounce': ['nim3/spounce', 0.76, 0.5, 178, 0], 'soot|light': ['nim3/sglow', 0.52, 0.34, 100, 0], 'soot|dawn': ['nim3/sface', 0.66, 0.5, 124, 0],
    'tess|bolt': ['who/tess', 0.365, 0.150, 205, 0], 'tess|storm': ['nim3/tessb', 0.53, 0.225, 330, 0], 'tess|thunder': ['who/tess', 0.41, 0.17, 158, 0],
    'neve|skate': ['who/neve', 0.365, 0.120, 205, 0], 'neve|fort': ['nim3/neveb', 0.536, 0.165, 330, 0], 'neve|whiteout': ['who/neve', 0.41, 0.135, 158, 0],
    'wren|needle': ['bust/wren', 0.53, 0.34, 118, 0], 'wren|drop': ['bust/wren', 0.55, 0.36, 152, 1], 'wren|burst': ['bust/wren', 0.53, 0.36, 104, 0],
    'pell|sunder': ['bust/pell', 0.5, 0.34, 128, 0], 'pell|horn': ['bust/pell', 0.54, 0.35, 160, 1], 'pell|oath': ['bust/pell', 0.5, 0.36, 112, 0],
    'quill|blot': ['bust/quill', 0.58, 0.46, 112, 0], 'quill|pen': ['bust/quill', 0.62, 0.47, 150, 1], 'quill|page': ['bust/quill', 0.56, 0.45, 98, 0],
  }/*END*/;
  // light, colour and shadow of each skill
  const TONE = { bolt: ['#fff0a0', '#b8860f', '#1a1206'], storm: ['#ffe58a', '#2b6a8a', '#051520'], thunder: ['#fff6c0', '#d99a16', '#24140a'], skate: ['#dcf3ff', '#2f74bd', '#051428'], fort: ['#d4f0ff', '#4b5fc4', '#0a1036'], whiteout: ['#ffffff', '#5aa9e6', '#0a1a3a'], bash: ['#a9d6ff', '#2f6cab', '#07132a'], wall: ['#a8fff0', '#1f7d80', '#051d24'], gate: ['#ffe9a8', '#c07a1c', '#1d0a06'], needle: ['#ffc2a0', '#b5382a', '#22060c'], drop: ['#ff9db0', '#8a1230', '#1b0410'], burst: ['#ffe2a0', '#d0461f', '#22060a'], pounce: ['#ffcf9a', '#6a3fc4', '#150a2e'], light: ['#fff0b0', '#2f9466', '#05180f'], dawn: ['#fff0b8', '#e2702a', '#2a0c12'], jar: ['#ffe08a', '#1f7d72', '#041a1c'], flame: ['#ffc37a', '#8a3a9c', '#170724'], heart: ['#fff0b8', '#4f8f4c', '#071c14'], sun: ['#fff0b0', '#e07a18', '#240a08'], sunder: ['#ffe0a0', '#b0701a', '#210e05'], horn: ['#ffd09a', '#b8481c', '#200804'], oath: ['#fff0b8', '#d08a1c', '#1f0b05'], blot: ['#e8ecf5', '#5a5f70', '#0a0a10'], pen: ['#dfe8ff', '#5a6c9c', '#0a0d18'], page: ['#ffffff', '#8a8578', '#0d0c0b'] };
  const METAL = { 1: ['#f0d8b8', '#a9764a', '#4a2a16', '#d3a27a'], 2: ['#ffffff', '#a5b6c6', '#414e5e', '#e6f0f8'], 3: ['#fffbe0', '#eebb45', '#7d4a0a', '#ffe58a'] }, base = {};
  const rnd = (i) => ((Math.sin(i * 91.7 + 5.3) * 43758.5453) % 1 + 1) % 1, rgba = (h, a) => 'rgba(' + [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)).join(',') + ',' + a + ')';
  function paint(hero, icon, rank, ult, im) {
    const c = document.createElement('canvas'), x = c.getContext('2d'), [hi, mid, lo] = TONE[icon], a = ART[hero + '|' + icon]; c.width = W * D; c.height = H * D; x.scale(D, D); x.beginPath(); x.roundRect(0, 0, W, H, 8); x.clip();
    const glow = (px, py, r, col, al) => { const q = x.createRadialGradient(px, py, 0, px, py, r); q.addColorStop(0, rgba(col, al)); q.addColorStop(0.4, rgba(col, al * 0.35)); q.addColorStop(1, rgba(col, 0)); x.fillStyle = q; x.fillRect(px - r, py - r, r * 2, r * 2); };
    x.fillStyle = lo; x.fillRect(0, 0, W, H); glow(W * 0.55, H * 0.3, H * 0.62, mid, 1); x.globalCompositeOperation = 'lighter'; glow(W * 0.55, H * 0.25, H * 0.3, hi, 0.5);
    for (let i = 0; i < 16; i++) { const an = rnd(i) * TAU, w = 0.03 + rnd(i + 9) * 0.07, q = x.createRadialGradient(W * 0.55, H * 0.26, 8, W * 0.55, H * 0.26, H * 0.75); q.addColorStop(0, rgba(hi, ult ? 0.3 : 0.17)); q.addColorStop(1, rgba(hi, 0)); x.fillStyle = q; x.beginPath(); x.moveTo(W * 0.55, H * 0.26); x.lineTo(W * 0.55 + Math.cos(an - w) * H, H * 0.26 + Math.sin(an - w) * H); x.lineTo(W * 0.55 + Math.cos(an + w) * H, H * 0.26 + Math.sin(an + w) * H); x.fill(); }
    for (let i = 0; i < 7; i++) glow(rnd(i + 3) * W, H * (0.45 + rnd(i + 17) * 0.5), 26 + rnd(i) * 26, mid, 0.13); x.globalCompositeOperation = 'source-over';
    if (im) {
      const [, fx, fy, w, flip] = a, h = w * im.naturalHeight / im.naturalWidth, L = document.createElement('canvas'), q = L.getContext('2d'); L.width = c.width; L.height = c.height; q.scale(D, D); q.translate(W * 0.52, H * 0.33); if (flip) q.scale(-1, 1); q.drawImage(im, -fx * w, -fy * h, w, h);
      // a rim of the skill's own light along the figure's edge
      const R = document.createElement('canvas'), r = R.getContext('2d'); R.width = L.width; R.height = L.height; r.drawImage(L, 0, 0); r.globalCompositeOperation = 'source-in'; r.fillStyle = hi; r.fillRect(0, 0, R.width, R.height); r.globalCompositeOperation = 'destination-out'; r.drawImage(L, -1.1 * D, 1.4 * D); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-atop'; q.globalAlpha = 0.6; q.drawImage(R, 0, 0);
      x.save(); x.shadowColor = ult ? rgba(hi, 0.95) : 'rgba(0,0,0,.8)'; x.shadowBlur = (ult ? 16 : 11) * D; x.drawImage(L, 0, 0, W, H); x.restore();
    }
    const L = g.Living; if (L && L.zap && im) { // the lightning and the ice are not in the pictures, so the cards get their own
      const at = (u, v) => [(u - a[1]) * a[3] + W * 0.52, (v - a[2]) * a[3] * im.naturalHeight / im.naturalWidth + H * 0.33];
      if (icon === 'bolt' || icon === 'thunder') { const [px, py] = at(0.207, 0.178); x.globalCompositeOperation = 'lighter'; glow(px, py, 26, '#ffb52e', 0.8); x.globalCompositeOperation = 'source-over'; for (let i = 0; i < (ult ? 7 : 4); i++) L.zap(x, px, py, px + Math.cos(i * 1.31 + 3.6) * (ult ? 60 : 26), py + Math.sin(i * 1.31 + 3.6) * (ult ? 62 : 26), ult ? 4.6 : 3, i * 7 + 3, { fork: 2, n: 6 }); }
      if (icon === 'storm') for (const [x0, x1, s] of [[4, 14, 5], [84, 80, 9]]) L.zap(x, x0, 26, x1, 124, 4.4, s, { fork: 3, n: 8 });
      if (icon === 'skate' || icon === 'whiteout') { const [px, py] = at(0.232, 0.080); if (ult) for (let i = 0; i < 9; i++) L.snow(x, 8 + ((i * 37) % 78), 14 + ((i * 53) % 96), 3 + (i % 3) * 1.6, i, 0.9); L.flake(x, px, py, ult ? 19 : 14, 0.2, 1); }
      if (icon === 'fort') for (let i = 0; i < 5; i++) L.ice(x, 6 + i * 20, 128 + (i % 2) * 5, i % 4 ? 40 : 58, 1, i + 3, 1.2, 1);
    }
    let q = x.createLinearGradient(0, H * 0.5, 0, H); q.addColorStop(0, rgba(lo, 0)); q.addColorStop(0.62, rgba(lo, 0.86)); q.addColorStop(1, rgba(lo, 1)); x.fillStyle = q; x.fillRect(0, H * 0.5, W, H * 0.5); q = x.createLinearGradient(0, 0, 0, 30); q.addColorStop(0, 'rgba(5,3,10,.7)'); q.addColorStop(1, 'rgba(5,3,10,0)'); x.fillStyle = q; x.fillRect(0, 0, W, 30);
    x.globalCompositeOperation = 'lighter'; for (let i = 0; i < (ult ? 26 : 13); i++) { const px = rnd(i + 30) * W, py = H * (0.25 + rnd(i + 60) * 0.7), r = 0.8 + rnd(i + 90) * 2.2; glow(px, py, r * 3, hi, 0.55); glow(px, py, r * 0.9, '#ffffff', 0.7); } x.globalCompositeOperation = 'source-over';
    // the metal: an outer bevel, a dark channel, an inner hairline and worked corners
    const f = METAL[ult ? 3 : rank], T = ult || rank === 3 ? 4.6 : rank === 2 ? 4 : 3.4, met = x.createLinearGradient(0, 0, W, H); [[0, 0], [0.16, 1], [0.32, 3], [0.5, 2], [0.66, 1], [0.84, 3], [1, 2]].forEach(([p, i]) => met.addColorStop(p, f[i])); const box = (o, r) => { x.beginPath(); x.roundRect(o, o, W - o * 2, H - o * 2, r); };
    x.lineWidth = T; x.strokeStyle = met; box(T / 2, 7); x.stroke(); x.lineWidth = 0.6; x.strokeStyle = 'rgba(255,255,255,.65)'; box(0.9, 7.4); x.stroke(); x.lineWidth = 1.3; x.strokeStyle = 'rgba(8,3,10,.9)'; box(T + 0.5, 5); x.stroke(); x.lineWidth = 0.7; x.strokeStyle = met; box(T + 2.6, 3.6); x.stroke();
    for (const [cx, cy, sx, sy] of [[0, 0, 1, 1], [W, 0, -1, 1], [0, H, 1, -1], [W, H, -1, -1]]) { x.save(); x.translate(cx, cy); x.scale(sx, sy); x.beginPath(); x.moveTo(0, 0); x.lineTo(T + 13, 0); x.quadraticCurveTo(T + 5, T + 1, T + 4.5, T + 4.5); x.quadraticCurveTo(T + 1, T + 5, 0, T + 13); x.closePath(); x.fillStyle = met; x.fill(); x.lineWidth = 0.7; x.strokeStyle = 'rgba(12,4,10,.85)'; x.stroke(); x.fillStyle = 'rgba(255,255,255,.75)'; x.beginPath(); x.arc(T + 0.8, T + 0.8, 1, 0, TAU); x.fill(); x.restore(); }
    // stars on a dark ribbon, or a lit gem for an ultimate
    if (ult) { const gx = W / 2, gy = 6.5; x.save(); x.translate(gx, gy); x.rotate(Math.PI / 4); q = x.createLinearGradient(-6, -6, 6, 6); q.addColorStop(0, '#fff'); q.addColorStop(0.35, '#ff7a4a'); q.addColorStop(1, '#7d0612'); x.fillStyle = q; x.strokeStyle = '#ffe9a8'; x.lineWidth = 1.6; x.beginPath(); x.rect(-5, -5, 10, 10); x.fill(); x.stroke(); x.restore(); x.globalCompositeOperation = 'lighter'; glow(gx, gy, 18, '#ff8a4a', 0.7); x.globalCompositeOperation = 'source-over'; }
    else for (let i = 0; i < rank; i++) { const cx = 15 + i * 11.5, cy = 15; x.beginPath(); for (let k = 0; k < 10; k++) { const an = -Math.PI / 2 + k * Math.PI / 5, r = k % 2 ? 2.7 : 6; x.lineTo(cx + Math.cos(an) * r, cy + Math.sin(an) * r); } x.closePath(); x.lineWidth = 2.4; x.strokeStyle = '#1a0a08'; x.stroke(); q = x.createLinearGradient(cx, cy - 6, cx, cy + 6); q.addColorStop(0, '#fffbe0'); q.addColorStop(0.5, '#ffcf45'); q.addColorStop(1, '#b5640a'); x.fillStyle = q; x.fill(); }
    return c;
  }
  function card(hero, icon, rank, ult, src) { const key = [hero, icon, ult ? 'u' : rank, src ? 1 : 0, src && src.tagName === 'CANVAS' ? 1 : 0].join('|'); return base[key] || (base[key] = paint(hero, icon, rank, ult, src)); }
  const worn = (hero, path) => (g.Living && g.Living.wears(hero) ? g.Living.look(path) : null); // the same picture in the hero's outfit
  g.HD.cardEl = (hero, icon, rank, ult) => {
    const a = ART[hero + '|' + icon]; if (!a) return old(hero, icon, rank, ult); const im = S.load(a[0]), el = document.createElement('canvas'); el.className = 'art'; el.width = W * D; el.height = H * D;
    let more = 20; const put = () => { const x = el.getContext('2d'), w = worn(hero, a[0]); x.clearRect(0, 0, el.width, el.height); x.drawImage(card(hero, icon, rank, ult, w || (im.complete && im.naturalWidth ? im : null)), 0, 0); if (!w && g.Living && g.Living.wears(hero) && !g.Dye.dead && more-- > 0) setTimeout(put, 200); }; put(); if (!im.complete) im.addEventListener('load', put); return el;
  };
  const warm = g.HD.warm; g.HD.warm = (heroes) => { warm(heroes.filter((h) => h.skills.some((s) => !ART[h.id + '|' + s.icon]))); const jobs = []; for (const h of heroes) for (const s of [...h.skills, h.ult]) if (ART[h.id + '|' + s.icon]) for (const r of s === h.ult ? [1] : [1, 2, 3]) jobs.push([h.id, s.icon, r, s === h.ult]); const next = () => { const j = jobs.shift(); if (!j) return; const path = ART[j[0] + '|' + j[1]][0], im = S.load(path), w = worn(j[0], path); if (w) card(...j, w); else if (im.complete && im.naturalWidth) card(...j, im); setTimeout(next, 12); }; setTimeout(next, 400); };
  g.HD.ART = ART;
})(window);
