// Paints the characters of js/doll.js and js/foes.js smoothly, at full screen resolution, and the cards they appear on.
(function (g) {
  const L = g.DOLLS, LINE = '#241320';
  const hex = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)], css = (c, a) => 'rgba(' + c.map(Math.round).join(',') + ',' + (a === undefined ? 1 : a) + ')';
  const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), lum = (c) => (c[0] * 0.35 + c[1] * 0.5 + c[2] * 0.15) / 255;

  // Same drawing calls as the pixel pen, painted with gradients and smooth outlines instead.
  class Brush {
    constructor(x, ink) { this.x = x; this.ink = ink; this.inv = ink === 'inv'; this.line = this.inv ? '#f2f1ea' : ink ? '#0c0b0e' : LINE; this.hd = true; x.lineJoin = x.lineCap = 'round'; }
    save() { this.x.save(); } restore() { this.x.restore(); }
    at(x, y, deg = 0, sx = 1, sy = sx) { this.x.translate(x, y); this.x.rotate(deg * Math.PI / 180); this.x.scale(sx, sy); }
    tones(color, o) { // light, base, dark, deep
      let c = hex(color); if (this.ink && !o.keep) { let l = lum(c); if (this.inv) { l = l > 0.56 ? 0.1 : l > 0.17 ? 0.3 : 0.9; } c = l > 0.56 ? [250, 249, 243] : l > 0.17 ? [138, 137, 132] : [30, 29, 32]; if (l > 0.56) return [[255, 255, 255], c, [205, 203, 198], [168, 166, 166]].map((v) => css(v)); }
      return [mix(c, [255, 244, 214], 0.5), mix(c, [255, 250, 235], 0.06), mix(c, this.ink && !o.keep ? [20, 20, 24] : [92, 34, 84], 0.3), mix(c, this.ink && !o.keep ? [6, 6, 9] : [54, 18, 70], 0.5)].map((v) => css(v));
    }
    paint(path, grad, color, o = {}) {
      const x = this.x; x.save(); if (o.over) x.globalCompositeOperation = 'source-atop'; x.beginPath(); path(); 
      if (!o.soft && !o.flat || (o.flat && !o.soft)) { x.strokeStyle = this.line; x.lineWidth = o.thin ? 0.9 : 1.5; x.stroke(); }
      const t = this.tones(color, o); if (o.flat) x.fillStyle = t[1]; else { const gr = grad(); gr.addColorStop(0, t[0]); gr.addColorStop(0.42, t[1]); gr.addColorStop(0.86, t[2]); gr.addColorStop(1, t[3]); x.fillStyle = gr; } if (o.soft && !o.flat) x.globalAlpha *= 0.86; x.fill();
      if (this.ink && !o.keep && !o.flat) { const l = lum(hex(color)); if (l > 0.17 && l <= 0.56) { x.clip(); x.strokeStyle = this.inv ? 'rgba(245,245,238,.8)' : 'rgba(12,11,14,.75)'; x.lineWidth = 0.42; x.beginPath(); for (let i = -90; i < 120; i += 1.7) { x.moveTo(i, -40); x.lineTo(i - 60, 60); } x.stroke(); } } // engraver's hatching
      x.restore();
    }
    ell(cx, cy, rx, ry, color, o) { const x = this.x; this.paint(() => x.ellipse(cx, cy, rx, ry, 0, 0, 7), () => x.createRadialGradient(cx - rx * 0.36, cy - ry * 0.46, 0, cx - rx * 0.1, cy - ry * 0.1, Math.max(rx, ry) * 1.25), color, o); return this; }
    poly(p, color, o = {}) { // corners are gently rounded so nothing looks faceted
      const x = this.x, xs = p.map((q) => q[0]), ys = p.map((q) => q[1]), n = p.length, x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), R = o.round === undefined ? 1.7 : o.round;
      this.paint(() => { for (let i = 0; i < n; i++) { const a = p[(i + n - 1) % n], b = p[i], c = p[(i + 1) % n], u = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, v = Math.hypot(c[0] - b[0], c[1] - b[1]) || 1, dot = ((a[0] - b[0]) * (c[0] - b[0]) + (a[1] - b[1]) * (c[1] - b[1])) / (u * v), sharp = dot > 0.3 ? 0.22 : 1, r1 = Math.min(R * sharp, u * 0.42), r2 = Math.min(R * sharp, v * 0.42); const s = [b[0] + (a[0] - b[0]) / u * r1, b[1] + (a[1] - b[1]) / u * r1], e = [b[0] + (c[0] - b[0]) / v * r2, b[1] + (c[1] - b[1]) / v * r2]; if (i) x.lineTo(...s); else x.moveTo(...s); x.quadraticCurveTo(b[0], b[1], ...e); } x.closePath(); },
        () => x.createLinearGradient(x0, y0, x0 + (x1 - x0) * 0.75, y1), color, o); return this;
    }
    cap(x1, y1, x2, y2, w, color, o = {}) {
      const x = this.x, a = w / 2, b = (o.w2 === undefined ? w : o.w2) / 2, k = Math.atan2(y2 - y1, x2 - x1); let nx = -Math.sin(k), ny = Math.cos(k); if (nx * 0.5 + ny * 0.86 > 0) { nx = -nx; ny = -ny; } const m = Math.max(a, b);
      this.paint(() => { x.arc(x1, y1, a, k + Math.PI / 2, k - Math.PI / 2); x.arc(x2, y2, b, k - Math.PI / 2, k + Math.PI / 2); x.closePath(); }, () => x.createLinearGradient(x1 + nx * m, y1 + ny * m, x1 - nx * m, y1 - ny * m), color, o); return this;
    }
    box(x, y, w, h, color, o) { return this.poly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], color, { round: 0.7, ...o }); }
    dot(x, y, w, h, color, o) { const c = this.x; this.paint(() => c.roundRect(x, y, w, h, Math.min(w, h) * 0.4), null, color, { flat: true, soft: true, ...o }); return this; }
    ring(cx, cy, r, w, color, o) { const x = this.x, t = this.tones(color, o || {}); x.save(); x.beginPath(); x.arc(cx, cy, r, 0, 7); x.strokeStyle = this.line; x.lineWidth = w + 1.5; x.stroke(); const gr = x.createLinearGradient(cx - r, cy - r, cx + r, cy + r); gr.addColorStop(0, t[0]); gr.addColorStop(1, t[2]); x.strokeStyle = gr; x.lineWidth = w; x.stroke(); x.restore(); return this; }

    glow(cx, cy, r, color) { const x = this.x, c = hex(color), gr = x.createRadialGradient(cx, cy, 0, cx, cy, r); gr.addColorStop(0, css(mix(c, [255, 255, 255], 0.6), 0.95)); gr.addColorStop(0.35, css(c, 0.6)); gr.addColorStop(1, css(c, 0)); x.fillStyle = gr; x.fillRect(cx - r, cy - r, r * 2, r * 2); return this; }
    // Fine tapered lines for hair and beards: [[x1, y1, bendX, bendY, x2, y2], ...]
    strands(list, color, w = 0.9) { const x = this.x; x.save(); x.globalCompositeOperation = 'source-atop'; x.fillStyle = color; for (const [a, b, c, d, e, f] of list) { const n = Math.hypot(e - a, f - b) || 1, px = -(f - b) / n * w / 2, py = (e - a) / n * w / 2; x.beginPath(); x.moveTo(a, b); x.quadraticCurveTo(c + px, d + py, e, f); x.quadraticCurveTo(c - px, d - py, a, b); x.fill(); } x.restore(); }

    // A proper illustrated face: lashes, shaded iris, two highlights, brows and a soft blush.
    face(p, o) {
      const c = this.x, X = o.x || 0, Y = o.y || 0, ink = o.color || '#2a1420', mood = p.eyes || 'open', iris = hex(this.ink ? '#4a4a4e' : o.iris || '#7a4a2a');
      const curve = (pts, w, col) => { c.beginPath(); c.moveTo(pts[0], pts[1]); c.quadraticCurveTo(pts[2], pts[3], pts[4], pts[5]); c.strokeStyle = col; c.lineWidth = w; c.stroke(); };
      if (o.cheek !== false) for (const cx of [20.6, 33.4]) { const gr = c.createRadialGradient(cx + X, 22 + Y, 0, cx + X, 22 + Y, 2.8); gr.addColorStop(0, css(hex(o.blush || '#ea7f68'), 0.75)); gr.addColorStop(1, css(hex(o.blush || '#ea7f68'), 0)); c.fillStyle = gr; c.fillRect(cx + X - 3, 19 + Y, 6, 6); }
      for (const [ex, rx, side] of [[23.1, 2.35, -1], [31.1, 2.05, 1]]) {
        const x = ex + X, y = 18.5 + Y;
        if (mood === 'shut') { curve([x - 2.3, y - 1.6 * -side * side, x, y + 0.6, x + 2.3, y - 1.4], 1, ink); curve([x - 2.2, y + 1.7, x, y - 0.2, x + 2.2, y + 1.7], 0.8, ink); continue; }
        if (mood === 'blink') { curve([x - 2.4, y + 0.2, x, y + 2, x + 2.4, y + 0.2], 1.1, ink); continue; }
        if (mood === 'glad') { curve([x - 2.4, y + 0.9, x, y - 2.8, x + 2.4, y + 0.9], 1.15, ink); continue; }
        const top = mood === 'mad' ? 0.5 : 0; c.save(); c.beginPath(); c.ellipse(x, y, rx, 3.5, 0, 0, 7); c.fillStyle = '#fffdf8'; c.fill(); c.clip();
        const gr = c.createLinearGradient(x, y - 3, x, y + 3.4); gr.addColorStop(0, css(mix(iris, [10, 0, 20], 0.72))); gr.addColorStop(0.5, css(iris)); gr.addColorStop(1, css(mix(iris, [255, 240, 190], 0.55))); c.beginPath(); c.ellipse(x + 0.35, y + 0.3, rx * 0.84, 3, 0, 0, 7); c.fillStyle = gr; c.fill();
        c.beginPath(); c.ellipse(x + 0.4, y + 0.1, rx * 0.4, 1.4, 0, 0, 7); c.fillStyle = css(mix(iris, [0, 0, 0], 0.85)); c.fill(); c.fillStyle = 'rgba(30,8,30,.32)'; c.fillRect(x - 4, y - 4, 8, 2.3); c.fillStyle = '#fff'; c.beginPath(); c.arc(x - 0.6, y - 1.4, 0.92, 0, 7); c.fill(); c.beginPath(); c.arc(x + 1, y + 1.5, 0.45, 0, 7); c.fill(); c.restore();
        if (mood === 'mad') curve([x - rx - 0.5, y - 2.8 + (side < 0 ? -0.6 : 1.5) * 1, x, y - 3.3 + top, x + rx + 0.5, y - 2.8 + (side < 0 ? 1.5 : -0.6)], 1.25, ink); else curve([x - rx - 0.5, y - 1.7, x - 0.2, y - 5, x + rx + 0.6, y - 1.9], 1.15, ink);
        curve([x - rx * 0.6, y + 3.4, x, y + 3.9, x + rx * 0.7, y + 3.2], 0.4, css(hex(ink), 0.6)); const brow = o.brow || ink; if (mood === 'mad') curve([x - 2.7, y - 5.2 + (side < 0 ? -0.7 : 1), x, y - 5.1, x + 2.7, y - 5.2 + (side < 0 ? 1 : -0.7)], 1.2, brow); else curve([x - 2.4, y - 5.9, x, y - 6.9, x + 2.5, y - 5.9], 0.95, brow);
      }
      curve([27.2 + X, 21.6 + Y, 28 + X, 22 + Y, 27.4 + X, 22.2 + Y], 0.5, 'rgba(120,50,50,.6)');
      if (o.mouth !== false) { const mx = 27.2 + X, my = 24 + Y; if (p.mouth === 'yell') { c.beginPath(); c.moveTo(mx - 2.5, my - 0.8); c.quadraticCurveTo(mx, my - 1.5, mx + 2.5, my - 0.8); c.quadraticCurveTo(mx + 2, my + 3, mx, my + 3); c.quadraticCurveTo(mx - 2, my + 3, mx - 2.5, my - 0.8); c.fillStyle = '#6a1626'; c.fill(); c.save(); c.clip(); c.fillStyle = '#fff'; c.fillRect(mx - 3, my - 1.6, 6, 1.4); c.fillStyle = '#e8707c'; c.beginPath(); c.ellipse(mx, my + 2.7, 1.7, 1.2, 0, 0, 7); c.fill(); c.restore(); c.strokeStyle = ink; c.lineWidth = 0.5; c.stroke(); } else curve([mx - 1.9, my - 0.5, mx, my + (p.mouth === 'smile' ? 1.8 : 0.5), mx + 1.9, my - 0.6], 0.75, ink); }
    }
  }

  // ---------- the scene behind each skill ----------
  const HUE = { soot: ['#d9c8ff', '#6d55c0', '#1c1240'], nim: ['#ffe0a0', '#c0792a', '#3a1508'], odo: ['#9fd2ff', '#3f78b5', '#152c55'], wren: ['#ffc3a0', '#cf4f3c', '#4c1226'], moth: ['#e9b8ff', '#7f3fa0', '#2a1048'], pell: ['#ffe39a', '#c98a1c', '#4e2508'], quill: ['#ffffff', '#a9a8a2', '#33323a'] };
  // A hero's second skill gets its own colour, so two cards by the same hero never look alike.
  const HUE2 = { wall: ['#d2fff4', '#2f938f', '#0a3440'], drop: ['#ffb3c2', '#93203f', '#2c0718'], heart: ['#fff6c4', '#5da062', '#123c30'], horn: ['#ffd3a4', '#c6562a', '#481507'], pen: ['#eef3ff', '#7788b0', '#20283e'] };
  const hue = (d, icon) => HUE2[icon] || HUE[d];
  function scene(x, W, H, d, icon, ult) {
    const [hi, mid, lo] = ult ? ['#fff3b8', '#d8891a', '#2a0f12'] : hue(d, icon), fx = W * 0.36, fy = H * 0.38, rnd = (i) => ((Math.sin(i * 91.7 + icon.length * 13.1) * 43758.5) % 1 + 1) % 1;
    let gr = x.createRadialGradient(fx, fy, 0, fx, fy, H * 0.78); gr.addColorStop(0, hi); gr.addColorStop(0.34, mid); gr.addColorStop(1, lo); x.fillStyle = gr; x.fillRect(0, 0, W, H);
    x.save(); x.globalCompositeOperation = 'overlay'; const rays = ult ? 22 : 15; for (let i = 0; i < rays; i++) { const a = i / rays * 6.283 + 0.2, b = a + (0.08 + rnd(i) * 0.13); const rg = x.createRadialGradient(fx, fy, 0, fx, fy, H); rg.addColorStop(0, 'rgba(255,255,255,.75)'); rg.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = rg; x.beginPath(); x.moveTo(fx, fy); x.lineTo(fx + Math.cos(a) * H * 1.2, fy + Math.sin(a) * H * 1.2); x.lineTo(fx + Math.cos(b) * H * 1.2, fy + Math.sin(b) * H * 1.2); x.fill(); } x.restore();
    const glow = (px, py, r, col, a = 1) => { const q = x.createRadialGradient(px, py, 0, px, py, r); q.addColorStop(0, col); q.addColorStop(1, 'rgba(255,255,255,0)'); x.globalAlpha = a; x.fillStyle = q; x.fillRect(px - r, py - r, r * 2, r * 2); x.globalAlpha = 1; };
    x.save(); x.lineCap = 'round';
    if (icon === 'needle' || icon === 'burst') for (let i = 0; i < (ult ? 26 : 9); i++) { const y = rnd(i) * H, k = ult ? (i / 26) * 6.283 : 0.1; x.strokeStyle = i % 3 ? 'rgba(255,255,255,.55)' : 'rgba(255,70,50,.95)'; x.lineWidth = 1 + rnd(i + 9) * 2; x.beginPath(); if (ult) { x.moveTo(fx + Math.cos(k) * H, fy + Math.sin(k) * H); x.lineTo(fx + Math.cos(k) * 30, fy + Math.sin(k) * 30); } else { x.moveTo(-10, y); x.quadraticCurveTo(W * 0.5, y - 14 + rnd(i + 4) * 28, W + 10, y - 26); } x.stroke(); }
    if (icon === 'wall' || icon === 'gate') { x.strokeStyle = 'rgba(210,240,255,.7)'; x.lineWidth = 2; for (let r = 0; r < 3; r++) { x.beginPath(); x.arc(W * 0.5, H * 0.62, W * (0.62 + r * 0.17), Math.PI * 1.02, Math.PI * 1.98); x.stroke(); } for (let j = 0; j < 6; j++) for (let i = 0; i < 5; i++) { const px = i * 24 + (j % 2) * 12, py = 8 + j * 20; x.globalAlpha = 0.22; x.beginPath(); for (let k = 0; k < 6; k++) x.lineTo(px + Math.cos(k * 1.047) * 12, py + Math.sin(k * 1.047) * 12); x.closePath(); x.stroke(); } x.globalAlpha = 1; }
    if (icon === 'horn') for (let r = 0; r < 5; r++) { x.strokeStyle = 'rgba(255,248,205,' + (0.85 - r * 0.15) + ')'; x.lineWidth = 4 - r * 0.6; x.beginPath(); x.arc(fx, fy, 38 + r * 17, 0, 7); x.stroke(); }
    if (icon === 'heart' || icon === 'sun') { glow(W * 0.62, H * 0.16, H * 0.55, 'rgba(255,240,170,.9)'); for (let i = 0; i < 10; i++) { const px = rnd(i) * W, py = rnd(i + 20) * H * 0.75, s = 2 + rnd(i + 40) * 4; x.fillStyle = i % 2 ? 'rgba(200,255,170,.95)' : 'rgba(255,255,230,.95)'; x.fillRect(px - s * 0.3, py - s, s * 0.6, s * 2); x.fillRect(px - s, py - s * 0.3, s * 2, s * 0.6); } }
    if (icon === 'sunder' || icon === 'oath' || icon === 'bash') { for (let i = 0; i < 12; i++) { const a = rnd(i) * 6.283, r = 40 + rnd(i + 7) * 70; x.save(); x.translate(fx + Math.cos(a) * r, fy + Math.sin(a) * r); x.rotate(a); const q = x.createLinearGradient(-6, 0, 8, 0); q.addColorStop(0, 'rgba(255,255,255,.95)'); q.addColorStop(1, 'rgba(255,255,255,.1)'); x.fillStyle = q; x.beginPath(); x.moveTo(-7, 0); x.lineTo(3, -3 - rnd(i) * 3); x.lineTo(10, 1); x.lineTo(2, 4); x.fill(); x.restore(); } }
    if (icon === 'page' || icon === 'pen') for (let i = 0; i < 7; i++) { x.save(); x.translate(rnd(i) * W, rnd(i + 11) * H * 0.7); x.rotate(rnd(i + 5) * 3); x.fillStyle = 'rgba(255,255,255,.9)'; x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 6; x.fillRect(-9, -12, 18, 24); x.shadowBlur = 0; x.fillStyle = 'rgba(40,40,50,.5)'; for (let k = 0; k < 4; k++) x.fillRect(-6, -8 + k * 5, 12 - (k % 2) * 4, 1.4); x.restore(); }
    x.restore();
    const clear = (px, py, r) => Math.hypot((px - 36) / 1.05, py - 62) > 27 + r; // keep the face free
    return { glow, rnd, fx, fy, clear };
  }
  // Sparks, embers and drops drawn over the character.
  function front(x, W, H, icon, ult, s) {
    x.save(); x.globalCompositeOperation = 'lighter';
    if (icon === 'flame' || icon === 'sun') for (let i = 0; i < 12; i++) { const px = 8 + s.rnd(i) * (W - 12), py = 14 + s.rnd(i + 30) * H * 0.62, r = 5 + s.rnd(i + 3) * 8; if (!s.clear(px, py, r)) continue; s.glow(px, py, r * 1.7, 'rgba(255,140,40,.8)'); x.fillStyle = '#fff2c0'; x.save(); x.translate(px, py); x.rotate(s.rnd(i) * 2 - 1); for (const k of [-1, 1]) { x.beginPath(); x.ellipse(k * r * 0.34, 0, r * 0.36, r * 0.2, k * 0.7, 0, 7); x.fill(); } x.restore(); }
    else for (let i = 0; i < (ult ? 16 : 8); i++) if (s.clear(s.rnd(i + 2) * W, s.rnd(i + 50) * H * 0.8, 4)) s.glow(s.rnd(i + 2) * W, s.rnd(i + 50) * H * 0.8, 2 + s.rnd(i) * 5, ult ? 'rgba(255,214,110,.95)' : 'rgba(255,255,255,.8)');
    x.restore();
    if (icon === 'drop' || icon === 'blot') for (let i = 0; i < 17; i++) { const px = W * 0.12 + s.rnd(i) * W * 0.85, py = H * 0.12 + s.rnd(i + 8) * H * 0.55, r = 2 + s.rnd(i + 4) * 4.5; if (!s.clear(px, py, r)) continue; const col = icon === 'drop' ? ['#ff8a78', '#c0141c', '#5e0412'] : ['#77757f', '#1c1b22', '#050507']; const q = x.createRadialGradient(px - r * 0.3, py - r * 0.4, 0, px, py, r * 1.2); q.addColorStop(0, col[0]); q.addColorStop(0.4, col[1]); q.addColorStop(1, col[2]); x.fillStyle = q; x.beginPath(); x.moveTo(px, py - r * 2.1); x.quadraticCurveTo(px + r * 1.2, py - r * 0.2, px + r, py + r * 0.3); x.arc(px, py + r * 0.2, r, 0, Math.PI); x.quadraticCurveTo(px - r * 1.2, py - r * 0.2, px, py - r * 2.1); x.fill(); x.fillStyle = 'rgba(255,255,255,.85)'; x.beginPath(); x.arc(px - r * 0.35, py - r * 0.1, r * 0.22, 0, 7); x.fill(); }
  }
  const FRAME = { 1: ['#fdf4e0', '#b99a6a', '#6b4a2c', '#e8d2a4'], 2: ['#ffffff', '#a9bfce', '#4e6274', '#e9f3fa'], 3: ['#fffbe0', '#f2bb3a', '#8a5208', '#ffe58a'] };
  const POSE = { bash: 'strike', wall: 'guard', gate: 'cast', needle: 'strike', drop: 'wind', burst: 'cast', flame: 'cast', heart: 'happy', sun: 'cast', sunder: 'wind', horn: 'cast', oath: 'strike', blot: 'strike', pen: 'cast', page: 'cast' };

  const W = 92, H = 154, done = {}, D = Math.min(3, Math.max(2, Math.ceil(g.devicePixelRatio || 1)));
  // The finished card face, without its number. Kept, since the same few cards are drawn again and again.
  function card(hero, icon, rank, ult) {
    const key = [hero, icon, ult ? 'u' : rank].join('|'); if (done[key]) return done[key];
    const out = document.createElement('canvas'); out.width = W * D; out.height = H * D; const x = out.getContext('2d'); x.scale(D, D); x.save(); x.beginPath(); x.roundRect(0, 0, W, H, 9); x.clip();
    const s = scene(x, W, H, hero, icon, ult), pose = L.POSES[POSE[icon]] || L.POSES.idle, ink = L.INK.includes(hero), U = hero === 'moth' ? 2.2 : 2.32, layer = document.createElement('canvas'); layer.width = out.width; layer.height = out.height; const q = layer.getContext('2d');
    const lean = pose.lean * Math.PI / 180, hx = 26.5 + 23 * Math.sin(lean), hy = 40 - 23 * Math.cos(lean); q.scale(D, D); q.translate(hero === 'odo' ? 38 : 35, hero === 'moth' ? 74 : 62); q.scale(U, U); q.translate(-hx, -hy); L.WHO[hero](new Brush(q, ink), pose);
    // light along the upper edges of the figure
    const rim = document.createElement('canvas'); rim.width = out.width; rim.height = out.height; const r = rim.getContext('2d'); r.drawImage(layer, 0, 0); r.globalCompositeOperation = 'source-in'; r.fillStyle = ult ? '#ffe9a0' : hue(hero, icon)[0]; r.fillRect(0, 0, rim.width, rim.height); r.globalCompositeOperation = 'destination-out'; r.drawImage(layer, -1.7 * D, 1.9 * D); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-atop'; q.globalAlpha = 0.75; q.drawImage(rim, 0, 0);
    x.save(); x.shadowColor = ult ? 'rgba(255,210,90,.95)' : 'rgba(20,5,25,.6)'; x.shadowBlur = (ult ? 14 : 9) * D; x.shadowOffsetY = ult ? 0 : 3 * D; x.drawImage(layer, 0, 0, W, H); x.restore(); front(x, W, H, icon, ult, s);
    let gr = x.createLinearGradient(0, H * 0.54, 0, H); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.6, css(hex(ult ? '#2a0f12' : hue(hero, icon)[2]), 0.82)); gr.addColorStop(1, css(hex(ult ? '#1a0709' : hue(hero, icon)[2]), 0.98)); x.fillStyle = gr; x.fillRect(0, H * 0.54, W, H * 0.46);
    gr = x.createLinearGradient(0, 0, 0, 34); gr.addColorStop(0, 'rgba(10,0,20,.55)'); gr.addColorStop(1, 'rgba(10,0,20,0)'); x.fillStyle = gr; x.fillRect(0, 0, W, 34);
    x.save(); x.globalCompositeOperation = 'soft-light'; gr = x.createLinearGradient(0, 0, W, H * 0.7); gr.addColorStop(0, 'rgba(255,255,255,.75)'); gr.addColorStop(0.42, 'rgba(255,255,255,.12)'); gr.addColorStop(0.43, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, W, H); x.restore(); // gloss
    // bevelled metal frame
    const f = ult ? FRAME[3] : FRAME[rank], T = ult || rank === 3 ? 4.5 : rank === 2 ? 4 : 3.2; gr = x.createLinearGradient(0, 0, W, H); [[0, 0], [0.2, 1], [0.36, 3], [0.55, 1], [0.78, 2], [0.9, 3], [1, 1]].forEach(([p, i]) => gr.addColorStop(p, f[i])); x.lineWidth = T; x.strokeStyle = gr; x.beginPath(); x.roundRect(T / 2 + 0.6, T / 2 + 0.6, W - T - 1.2, H - T - 1.2, 8); x.stroke();
    x.lineWidth = 0.7; x.strokeStyle = 'rgba(20,6,16,.85)'; x.beginPath(); x.roundRect(T + 0.9, T + 0.9, W - T * 2 - 1.8, H - T * 2 - 1.8, 5.5); x.stroke(); x.strokeStyle = 'rgba(255,255,255,.7)'; x.beginPath(); x.roundRect(1.2, 1.2, W - 2.4, H - 2.4, 8.5); x.stroke(); x.lineWidth = 1.2; x.strokeStyle = '#160810'; x.beginPath(); x.roundRect(0.3, 0.3, W - 0.6, H - 0.6, 9); x.stroke();
    // rank stars, or a crown gem for an ultimate
    const star = (cx, cy, R) => { x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, k = i % 2 ? R * 0.46 : R; x.lineTo(cx + Math.cos(a) * k, cy + Math.sin(a) * k); } x.closePath(); x.lineWidth = 2.2; x.strokeStyle = '#2a1008'; x.stroke(); const sg = x.createLinearGradient(cx, cy - R, cx, cy + R); sg.addColorStop(0, '#fffbe0'); sg.addColorStop(0.45, '#ffd34a'); sg.addColorStop(1, '#d9820c'); x.fillStyle = sg; x.fill(); };
    if (!ult) for (let i = 0; i < rank; i++) star(13.5 + i * 11.5, 14, 6.4); else { x.save(); x.translate(16, 16); x.rotate(Math.PI / 4); const gg = x.createLinearGradient(-7, -7, 7, 7); gg.addColorStop(0, '#ffe3d6'); gg.addColorStop(0.4, '#ff5a3c'); gg.addColorStop(1, '#8a0c14'); x.fillStyle = gg; x.strokeStyle = '#ffe08a'; x.lineWidth = 2; x.beginPath(); x.roundRect(-6.5, -6.5, 13, 13, 2.5); x.fill(); x.stroke(); x.restore(); x.fillStyle = 'rgba(255,255,255,.85)'; x.beginPath(); x.ellipse(14, 12, 2.6, 1.4, -0.7, 0, 7); x.fill(); }
    x.restore(); return (done[key] = out);
  }
  function cardEl(...a) { const s = card(...a), c = document.createElement('canvas'); c.width = s.width; c.height = s.height; c.className = 'art'; c.getContext('2d').drawImage(s, 0, 0); return c; }
  // Paint a team's cards ahead of time, a little at a time, so nothing stutters mid-fight.
  function warm(heroes) { const jobs = []; for (const h of heroes) { for (const s of h.skills) for (const r of [1, 2, 3]) jobs.push([h.id, s.icon, r, false]); jobs.push([h.id, h.ult.icon, 1, true]); } const next = () => { const j = jobs.shift(); if (!j) return; card(...j); setTimeout(next, 8); }; next(); }
  // One figure on a clear ground: the whole 88 by 68 unit box at r pixels per unit.
  function figure(name, pose, r) {
    const c = document.createElement('canvas'); c.width = Math.ceil(L.BW * r); c.height = Math.ceil(L.BH * r); const x = c.getContext('2d'), mode = L.INK.includes(name) ? (name === 'copyist2' ? 'inv' : 'ink') : '';
    x.setTransform(r, 0, 0, r, -L.BX * r, -L.BY * r); L.WHO[name](new Brush(x, mode), L.POSES[pose]); if (!mode) return c;
    const o = document.createElement('canvas'); o.width = c.width; o.height = c.height; const q = o.getContext('2d'), k = 0.75 * r; // a pale rim lifts ink figures off the black
    for (let i = 0; i < 12; i++) q.drawImage(c, Math.cos(i * 0.5236) * k, Math.sin(i * 0.5236) * k); q.globalCompositeOperation = 'source-in'; q.fillStyle = mode === 'inv' ? '#121114' : '#efeee6'; q.fillRect(0, 0, o.width, o.height); q.globalCompositeOperation = 'source-over'; q.drawImage(c, 0, 0); return o;
  }
  g.HD = { figure, density: () => Math.min(2.5, Math.max(1.5, g.devicePixelRatio || 1)), card, cardEl, warm, Brush };
})(window);
