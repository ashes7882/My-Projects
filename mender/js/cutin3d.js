// Cinematic cut-ins built from 3D renders (see tools/3d). A hero without renders keeps the painted cut-in.
(function (g) {
  // For each move: which render shows from which moment (0 to 1), when the blow lands, and the colour of its light.
  const SHOTS = {
    odo: {
      // Animated: `beats` maps the moment in the cut-in to a frame, so the wind-up is slow, the swing fast, and the blow holds.
      bash: { seq: 'odo-bash', n: 29, flip: 1, beats: [[0, 0], [0.33, 10], [0.4, 12.5], [0.475, 18], [0.56, 18], [0.5601, 19], [0.72, 24], [1, 28]], hit: 0.475, at: [0.52, 0.5], glow: '255,205,140', sparks: 1.5, shatter: 0.56, ms: 1900 },
      wall: { shots: [[0, 'guard']], hit: 0.42, at: [0.62, 0.66], glow: '120,190,255', dome: 1 },
      gate: { seq: 'odo-gate', n: 30, beats: [[0, 0], [0.3, 9], [0.38, 12], [0.455, 16.5], [0.5, 17], [0.72, 23], [1, 29]], hit: 0.455, at: [0.6, 0.84], glow: '255,205,120', sparks: 2, bars: 1, low: 5, ms: 2600 },
    },
    moth: {
      flame: { seq: 'moth-flame', n: 29, beats: [[0, 0], [0.33, 9], [0.41, 12.5], [0.49, 17], [0.54, 17.9], [0.78, 23.5], [1, 28]], hit: 0.49, at: [0.66, 0.76], glow: '255,165,70', sparks: 1.6, crisp: 1, ms: 2100 },
      heart: { shots: [[0, 'heart']], hit: 0.3, at: [0.63, 0.72], glow: '255,200,120', gentle: 1 },
      sun: { seq: 'moth-sun', n: 30, beats: [[0, 0], [0.24, 6], [0.4, 13], [0.5, 17], [0.74, 22], [1, 29]], hit: 0.42, at: [0.7, 0.4], glow: '255,190,90', sparks: 1.8, sun: 1, ms: 2700 },
    },
  };
  // Heroes and bosses shown from one close-up. face: where the face is in the picture (across, down); size: height against the screen's.
  const FACES = /*FACES*/{
    wren: { face: [0.55, 0.35], size: 1.32, look: 1 },
    pell: { face: [0.53, 0.33], size: 1.32, look: 1 },
    quill: { face: [0.6, 0.45], size: 1.4, look: 1 },
    castellan: { face: [0.52, 0.34], size: 1.3, look: 1 },
    castellan2: { face: [0.55, 0.42], size: 1.45, look: 1 },
    copyist: { face: [0.55, 0.45], size: 1.45, look: 1 },
    copyist2: { face: [0.55, 0.45], size: 1.45, look: 1 },
  }/*END*/;
  const rush = (o) => ({ bust: 1, hit: 0.46, at: o.foe ? [0.26, 0.52] : [0.74, 0.52], sparks: 1.5, ms: 1700, ...o }), calmly = (o) => ({ bust: 1, gentle: 1, hit: 0.3, at: o.foe ? [0.24, 0.62] : [0.76, 0.62], ms: 1650, ...o });
  SHOTS.wren = { needle: rush({ glow: '255,150,110', cut: 1 }), drop: rush({ glow: '255,80,90', cut: 2 }), burst: rush({ glow: '255,190,110', cut: 9, sparks: 2.2, ms: 2300 }) };
  SHOTS.pell = { sunder: rush({ glow: '255,200,110', cut: 1, shatter: 0.56 }), horn: calmly({ glow: '255,190,90' }), oath: rush({ glow: '255,215,120', cut: 3, sparks: 2.2, ms: 2300 }) };
  SHOTS.quill = { blot: rush({ glow: '205,210,230', cut: 2 }), pen: calmly({ glow: '200,215,255' }), page: rush({ glow: '255,250,235', cut: 5, sparks: 1.6, ms: 2300 }) };
  const BOSS = { atk: rush({ glow: '255,120,80', cut: 1, foe: 1, shatter: 0.56 }), sweep: rush({ glow: '255,120,80', cut: 3, foe: 1, sparks: 2 }), guard: calmly({ glow: '130,185,255', foe: 1 }), fray: rush({ glow: '255,70,70', cut: 2, foe: 1 }), summon: calmly({ glow: '255,120,70', foe: 1 }), snuff: calmly({ glow: '150,150,170', foe: 1 }), rally: calmly({ glow: '255,110,60', foe: 1 }) };
  SHOTS.nim = {
    needle: { seq: 'nim-needle', n: 29, cut: 18, beats: [[0, 0], [0.3, 9], [0.39, 12.5], [0.47, 17.6], [0.52, 18], [0.5201, 19], [0.72, 23], [1, 28]], hit: 0.47, at: [0.5, 0.45], glow: '255,190,90', sparks: 1.4, ms: 1900 },
    jar: { seq: 'nim-jar', n: 29, beats: [[0, 0], [0.24, 6], [0.38, 12.5], [0.47, 16.6], [0.53, 17.3], [0.78, 22.5], [1, 28]], hit: 0.47, at: [0.5, 0.45], glow: '255,190,80', sparks: 1.2, shatter: 0.54, ms: 2100 },
    burst: { seq: 'nim-burst', n: 30, beats: [[0, 0], [0.26, 7], [0.36, 11.5], [0.44, 14], [0.8, 23.5], [1, 29]], hit: 0.4, at: [0.5, 0.42], glow: '255,190,100', sparks: 1.8, ms: 2700 },
  };
  if (g.Living) SHOTS.nim = g.Living.shots;
  // Where the lantern is on screen in each frame (across, down, and for the sun its radius against the height).
  SHOTS.moth.flame.lamp = [[0.652, 0.736], [0.653, 0.736], [0.654, 0.736], [0.655, 0.736], [0.656, 0.735], [0.657, 0.733], [0.656, 0.729], [0.643, 0.708], [0.624, 0.673], [0.61, 0.649], [0.605, 0.638], [0.617, 0.629], [0.647, 0.616], [0.668, 0.678], [0.663, 0.763], [0.647, 0.754], [0.65, 0.762], [0.652, 0.766], [0.653, 0.769], [0.655, 0.771], [0.657, 0.775], [0.66, 0.78], [0.664, 0.785], [0.667, 0.79], [0.671, 0.795], [0.674, 0.8], [0.676, 0.804], [0.678, 0.807], [0.679, 0.808]];
  SHOTS.moth.sun.lamp = [[0.744, 0.766, 0.001], [0.744, 0.768, 0.001], [0.745, 0.775, 0.001], [0.746, 0.784, 0.001], [0.746, 0.793, 0.001], [0.746, 0.8, 0.001], [0.745, 0.802, 0.001], [0.744, 0.772, 0.001], [0.74, 0.701, 0.001], [0.733, 0.614, 0], [0.725, 0.532, 0], [0.716, 0.466, 0], [0.708, 0.423, 0], [0.703, 0.405, 0], [0.701, 0.403, 0.104], [0.7, 0.404, 0.168], [0.699, 0.405, 0.192], [0.698, 0.406, 0.201], [0.697, 0.406, 0.211], [0.698, 0.406, 0.213], [0.698, 0.405, 0.212], [0.699, 0.405, 0.223], [0.7, 0.405, 0.234], [0.702, 0.404, 0.231], [0.703, 0.404, 0.237], [0.704, 0.403, 0.252], [0.705, 0.402, 0.255], [0.706, 0.402, 0.252], [0.706, 0.402, 0.265], [0.707, 0.402, 0.275]];
  const img = {}, load = (src) => { if (!img[src]) { const i = new Image(); i.src = 'art3d/' + src + '.webp'; img[src] = i; } return img[src]; };
  const seg = (p, a, b) => Math.max(0, Math.min(1, (p - a) / (b - a))), out = (t) => 1 - (1 - t) ** 3, rnd = (i) => ((Math.sin(i * 127.1 + 3.7) * 43758.5453) % 1 + 1) % 1, TAU = 6.2832;
  const plan = (o) => (o.villain ? FACES[o.art] && BOSS[o.move] : SHOTS[o.hero] && SHOTS[o.hero][o.move] && (!SHOTS[o.hero][o.move].bust || FACES[o.hero]) ? SHOTS[o.hero][o.move] : null), whoOf = (o) => (o.villain ? o.art : o.hero);
  const names = (hero, m) => (m.uses ? m.uses : m.bust ? ['bust/' + hero] : m.seq ? Array.from({ length: m.n }, (_, i) => m.seq + '/' + String(i).padStart(2, '0')) : m.shots.map(([, n]) => hero + '-' + n));
  const warm = (hero) => { if (FACES[hero]) load('bust/' + hero); for (const m of Object.values(SHOTS[hero] || {})) if (!m.bust || FACES[hero]) names(hero, m).forEach(load); };
  const ready = (o) => { const m = plan(o); return !!m && names(whoOf(o), m).every((n) => { const i = load(n); return i.complete && i.naturalWidth > 0; }); };
  const beat = (m, p) => { const b = m.beats; let i = 0; while (i < b.length - 2 && p >= b[i + 1][0]) i++; const u = seg(p, b[i][0], b[i + 1][0]); return b[i][1] + (b[i + 1][1] - b[i][1]) * u; };

  function frame(x, W, H, o, m, p, time, reel) { // reel: decoded frames, when there are any
    const hit = seg(p, m.hit, 1), struck = p >= m.hit, blow = struck && !m.gentle, light = (px, py, r, c, a) => { const q = x.createRadialGradient(px, py, 0, px, py, r); q.addColorStop(0, 'rgba(' + c + ',' + a + ')'); q.addColorStop(0.35, 'rgba(' + c + ',' + a * 0.4 + ')'); q.addColorStop(1, 'rgba(' + c + ',0)'); x.fillStyle = q; x.fillRect(px - r, py - r, r * 2, r * 2); };
    const hx = m.at[0] * W, hy = m.at[1] * H, shake = blow ? (1 - hit) ** 3 * (o.ult ? 13 : 8) : 0; x.save(); x.translate(Math.sin(time * 0.09) * shake, Math.cos(time * 0.113) * shake);
    // the dark behind: haze, shafts of light, out-of-focus embers
    let q = x.createLinearGradient(0, 0, 0, H); q.addColorStop(0, '#0b0a12'); q.addColorStop(0.6, '#1d161c'); q.addColorStop(1, '#2c1c17'); x.fillStyle = q; x.fillRect(-20, -20, W + 40, H + 40); x.globalCompositeOperation = 'lighter'; light(W * 0.2, H * 0.05, W * 0.6, '255,150,80', 0.3); light(W * 0.86, H * 0.12, W * 0.55, '90,130,220', 0.32);
    for (let i = 0; i < 5; i++) { x.save(); x.translate(W * (0.1 + i * 0.17), -20); x.rotate(0.42 + Math.sin(time * 0.0004 + i) * 0.03); const bw = 46 + i * 12; q = x.createLinearGradient(-bw / 2, 0, bw / 2, 0); q.addColorStop(0, 'rgba(255,205,150,0)'); q.addColorStop(0.5, 'rgba(255,205,150,.15)'); q.addColorStop(1, 'rgba(255,205,150,0)'); x.fillStyle = q; x.fillRect(-bw / 2, 0, bw, H * 1.5); x.restore(); }
    for (let i = 0; i < 9; i++) light(((rnd(i) * W + time * (0.004 + rnd(i + 5) * 0.008)) % (W + 80)) - 40, H * (0.62 + rnd(i + 9) * 0.4), 60 + rnd(i + 2) * 60, '150,120,110', 0.075); // smoke
    for (let i = 0; i < 16; i++) { const px = (rnd(i + 20) * W + time * 0.012 * (rnd(i) - 0.3) + W) % W, py = (rnd(i + 40) * H - time * 0.014 * (0.4 + rnd(i)) + H * 40) % H, r = 2 + rnd(i + 60) * 7; x.fillStyle = 'rgba(255,170,90,' + (0.05 + rnd(i + 80) * 0.12) + ')'; x.beginPath(); x.arc(px, py, r, 0, TAU); x.fill(); }
    if (m.bars && p > m.hit) { x.globalCompositeOperation = 'source-over'; const d = seg(p, m.hit + 0.02, m.hit + 0.13) ** 3; for (let i = 0; i < 8; i++) { const bx = W * 0.44 + i * W * 0.078; q = x.createLinearGradient(bx, 0, bx + 13, 0); q.addColorStop(0, '#10131a'); q.addColorStop(0.35, '#8d9db0'); q.addColorStop(0.55, '#566375'); q.addColorStop(1, '#0c0e14'); x.fillStyle = q; x.fillRect(bx, -H + H * 1.02 * d, 13, H); } for (const y of [0.2, 0.55]) { q = x.createLinearGradient(0, 0, 0, 14); x.fillStyle = '#333d4b'; x.fillRect(W * 0.42, -H + H * 1.02 * d + H * y, W * 0.7, 12); x.fillStyle = 'rgba(190,210,230,.5)'; x.fillRect(W * 0.42, -H + H * 1.02 * d + H * y, W * 0.7, 2.5); } }
    // the hero: a slow push in, a hard cut on the swing with a smear, a kick of scale on the blow
    x.globalCompositeOperation = 'source-over';
    if (m.paint) g.Living.cut(m.paint, x, W, H, p, time / 1000);
    else if (m.bust) {
      const n = whoOf(o), im = img['bust/' + n], F = FACES[n], dir = m.foe ? -1 : 1, gather = seg(p, 0, m.hit - 0.1), go = m.gentle ? 0 : seg(p, m.hit - 0.1, m.hit) ** 2.2, rest = blow ? out(hit) : 0, sc = (F.size || 1.5) * H / im.naturalHeight * (m.gentle ? 1 + 0.05 * p : 1 - 0.05 * Math.sin(gather * 1.57) + 0.5 * go - 0.2 * rest), w = im.naturalWidth * sc, h = im.naturalHeight * sc, flip = dir * (F.look || 1) < 0;
      const cx = W * (0.5 - dir * (m.gentle ? 0.15 - 0.02 * p : 0.17 + 0.04 * gather - 0.17 * go + 0.05 * rest)), cy = H * (0.36 + 0.06 * go), fig = (dx, dy, al) => { x.save(); x.globalAlpha = al; x.translate(cx + dx, cy + dy); if (flip) x.scale(-1, 1); x.drawImage(im, -F.face[0] * w, -F.face[1] * h, w, h); x.restore(); };
      if (go > 0 && go < 1) for (let i = 7; i > 0; i--) fig(-dir * i * W * 0.03 * go, i * 2 * go, 0.13); x.save(); x.shadowColor = 'rgba(' + m.glow + ',.55)'; x.shadowBlur = 30; fig(0, 0, 1); x.restore();
      x.globalCompositeOperation = 'lighter'; if (blow && hit < 0.3) fig(0, 0, (1 - hit / 0.3) * 0.4); light(W * (0.5 - dir * 0.42), H * 1.05, W * 0.5, m.glow, 0.28);
      if (m.cut && blow) for (let i = 0; i < m.cut; i++) { // the strokes of the blow
        const t0 = i * 0.035, u = seg(hit, t0, t0 + 0.3); if (u <= 0 || u >= 1) continue; const a0 = m.cut === 1 ? -0.55 : -0.9 + (i / Math.max(1, m.cut - 1)) * 1.8 + rnd(i) * 0.3, L2 = W * (0.62 + rnd(i + 5) * 0.2), A = -L2 + 2 * L2 * Math.max(0, u * 1.8 - 0.8), B = -L2 + 2 * L2 * Math.min(1, u * 3.2); x.save(); x.translate(hx + (rnd(i + 2) - 0.5) * W * 0.16, hy + (rnd(i + 8) - 0.5) * H * 0.24); x.rotate(a0 * dir);
        for (const [tk, col, al] of [[64, m.glow, 0.3], [34, m.glow, 0.85], [15, '255,255,255', 1]]) { x.fillStyle = 'rgba(' + col + ',' + al * (1 - u) + ')'; x.beginPath(); x.moveTo(A, 0); x.quadraticCurveTo((A + B) / 2, -tk - 26, B, 0); x.quadraticCurveTo((A + B) / 2, tk * 0.35 - 26, A, 0); x.fill(); } x.restore(); }
      x.globalCompositeOperation = 'source-over';
    } else if (m.seq) {
      const f = beat(m, p), a = Math.floor(f), mixed = f - a, list = reel || names(o.hero, m).map((n) => img[n]), im = list[Math.min(m.n - 1, a)], nx = list[Math.min(m.n - 1, a + 1)], iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height, s = Math.max(W / iw, H / ih) * (1.03 + (struck ? (1 - out(hit)) * 0.05 : 0)), w = iw * s, h = ih * s, px = (W - w) / 2, py = (H - h) * (m.low ? 1 : 0.5) - (m.low || 0);
      x.save(); if (m.flip) { x.translate(W, 0); x.scale(-1, 1); } x.drawImage(im, px, py, w, h); const slow = p < m.beats[1][0] || p > m.beats[m.beats.length - 3][0]; const mix = m.crisp ? seg(mixed, 0.65, 1) : mixed; if (slow && mix > 0.05 && a !== 18) { x.globalAlpha = mix; x.drawImage(nx, px, py, w, h); x.globalAlpha = 1; }
      if (struck && hit < 0.16) { x.globalCompositeOperation = 'lighter'; x.globalAlpha = (1 - hit / 0.16) * 0.3; x.drawImage(im, px, py, w, h); } x.restore();
      if (m.lamp) {
        const A = m.lamp[Math.min(m.n - 1, a)], B = m.lamp[Math.min(m.n - 1, a + 1)], v = (i) => A[i] + (B[i] - A[i]) * mixed, lx = px + v(0) * w, ly = py + v(1) * h, R = m.sun ? v(2) * h : 0, fl = 1 + Math.sin(time * 0.021) * 0.06 + Math.sin(time * 0.047) * 0.05, pow = struck ? 1 : 0.55 + 0.45 * seg(p, 0, m.hit);
        if (R > 3) { // the small sun: deep orange toward its rim, white at the heart, with rays that turn and shiver
          x.globalCompositeOperation = 'lighter'; light(lx, ly, W * 0.8, '255,110,35', 0.42 * fl);
          const halo = R * 2.5 * fl; q = x.createRadialGradient(lx, ly, R * 0.72, lx, ly, halo); q.addColorStop(0, 'rgba(255,120,30,0)'); q.addColorStop(0.14, 'rgba(255,170,80,.85)'); q.addColorStop(0.24, 'rgba(255,130,45,.5)'); q.addColorStop(0.5, 'rgba(255,95,25,.17)'); q.addColorStop(1, 'rgba(255,80,20,0)'); x.fillStyle = q; x.fillRect(lx - halo, ly - halo, halo * 2, halo * 2);
          for (let i = 0; i < 70; i++) { const an = rnd(i) * TAU + time * 0.00016 * (i % 2 ? 1 : -1), len = R * (1.35 + rnd(i + 4) ** 3 * 3.6) * (0.88 + 0.12 * Math.sin(time * 0.007 + i * 2)), wd = 0.018 + rnd(i + 8) * 0.05; q = x.createRadialGradient(lx, ly, R * 0.96, lx, ly, len); q.addColorStop(0, 'rgba(255,190,100,.2)'); q.addColorStop(1, 'rgba(255,110,30,0)'); x.fillStyle = q; x.beginPath(); x.moveTo(lx + Math.cos(an - wd) * R * 0.96, ly + Math.sin(an - wd) * R * 0.96); x.lineTo(lx + Math.cos(an) * len, ly + Math.sin(an) * len); x.lineTo(lx + Math.cos(an + wd) * R * 0.96, ly + Math.sin(an + wd) * R * 0.96); x.fill(); }
          x.save(); x.beginPath(); x.arc(lx, ly, R * 1.01, 0, TAU); x.clip(); x.globalCompositeOperation = 'source-over'; x.drawImage(im, px, py, w, h); x.globalCompositeOperation = 'multiply'; q = x.createRadialGradient(lx, ly, 0, lx, ly, R); q.addColorStop(0, '#fff4dc'); q.addColorStop(0.55, '#ffd9a0'); q.addColorStop(0.85, '#ff9c46'); q.addColorStop(1, '#ff6a1a'); x.fillStyle = q; x.fillRect(lx - R * 1.1, ly - R * 1.1, R * 2.2, R * 2.2); x.restore();
          x.globalCompositeOperation = 'screen'; q = x.createRadialGradient(lx, ly, 0, lx, ly, R * 1.35); q.addColorStop(0, 'rgba(255,248,225,.9)'); q.addColorStop(0.45, 'rgba(255,205,130,.35)'); q.addColorStop(0.72, 'rgba(255,120,40,.3)'); q.addColorStop(1, 'rgba(255,90,20,0)'); x.fillStyle = q; x.fillRect(lx - R * 1.4, ly - R * 1.4, R * 2.8, R * 2.8);
        } else { x.globalCompositeOperation = 'lighter'; light(lx, ly, W * 0.3 * fl, '255,150,60', 0.62 * pow); light(lx, ly, W * 0.07, '255,225,170', 0.6 * pow); }
        x.globalCompositeOperation = 'source-over';
      }
    } else {
      let k = 0; m.shots.forEach(([t], i) => { if (p >= t) k = i; }); const t0 = m.shots[k][0], t1 = m.shots[k + 1] ? m.shots[k + 1][0] : 1, f = seg(p, t0, t1), im = img[o.hero + '-' + m.shots[k][1]], fresh = k > 0 ? 1 - seg(p, t0, t0 + 0.09) : 0;
    const s = Math.max(W / im.naturalWidth, H / im.naturalHeight) * (1.1 + f * 0.05 + (blow ? (1 - out(hit)) * 0.07 : 0)), w = im.naturalWidth * s, h = im.naturalHeight * s, px = (W - w) / 2 - (k ? 0 : f * W * 0.02) - fresh * W * 0.13, py = (H - h) * 0.45;
    if (fresh > 0) for (let i = 5; i > 0; i--) { x.globalAlpha = 0.16 * fresh; x.drawImage(im, px - i * W * 0.045 * fresh, py - i * 3 * fresh, w, h); } x.globalAlpha = 1; x.save(); x.shadowColor = 'rgba(0,0,0,.65)'; x.shadowBlur = 26; x.drawImage(im, px, py, w, h); x.restore();
    if (blow && hit < 0.3) { x.globalCompositeOperation = 'lighter'; x.globalAlpha = (1 - hit / 0.3) * 0.32; x.drawImage(im, px, py, w, h); x.globalAlpha = 1; } // lit by the blow
    }
    x.globalCompositeOperation = 'lighter';
    if (m.dome && p > 0.3) { const e = out(seg(p, 0.3, 0.5)), a = 0.75 * (1 - seg(p, 0.85, 1)), cx = hx, cy = hy, R = W * 0.36 * e; for (const [r, lw, al] of [[R, 2.2, 0.95], [R * 0.985, 9, 0.22], [R * 0.93, 1, 0.4]]) { x.strokeStyle = 'rgba(160,215,255,' + al * a + ')'; x.lineWidth = lw; x.beginPath(); x.arc(cx, cy, r, 0, TAU); x.stroke(); } x.save(); x.beginPath(); x.arc(cx, cy, R, 0, TAU); x.clip(); light(cx, cy, R * 1.1, m.glow, 0.24 * a); x.strokeStyle = 'rgba(170,220,255,' + 0.26 * a + ')'; x.lineWidth = 0.9; for (let j = -7; j < 8; j++) for (let i = -7; i < 8; i++) { const gx = cx + i * 27 + (j & 1) * 13.5, gy = cy + j * 23.4; x.beginPath(); for (let c = 0; c <= 6; c++) x.lineTo(gx + Math.cos(c * 1.0472 + 0.5236) * 15, gy + Math.sin(c * 1.0472 + 0.5236) * 15); x.stroke(); } x.restore(); }
    if (m.gentle) { // healing: the lamp breathes, warmth spreads in slow rings, and motes of light drift up
      const e = seg(p, 0.12, 0.45), a2 = e * (1 - seg(p, 0.9, 1) * 0.5), br = 1 + Math.sin(time * 0.0045) * 0.07; light(hx, hy, W * 0.62 * br, m.glow, 0.5 * a2); light(hx, hy, W * 0.13 * br, '255,240,200', 0.6 * a2);
      for (let i = 0; i < 3; i++) { const u = seg(p, 0.24 + i * 0.17, 0.72 + i * 0.17); if (u <= 0 || u >= 1) continue; x.strokeStyle = 'rgba(255,215,140,' + 0.5 * Math.sin(u * Math.PI) * (1 - u) + ')'; x.lineWidth = 7 * (1 - u) + 1; x.beginPath(); x.arc(hx, hy, W * (0.06 + 0.5 * out(u)), 0, TAU); x.stroke(); }
      for (let i = 0; i < 44; i++) { const u = (rnd(i) + p * (0.5 + rnd(i + 9) * 0.7)) % 1, mx = hx + (rnd(i + 20) - 0.56) * W * 0.95 + Math.sin(time * 0.0016 + i * 2) * 9, my = H * (1.05 - u * 1.1), r = (1.6 + rnd(i + 30) * 3.4) * (0.7 + 0.3 * Math.sin(time * 0.008 + i)), al = a2 * Math.sin(u * Math.PI); light(mx, my, r * 4.2, '255,200,110', 0.55 * al); light(mx, my, r * 1.3, '255,248,220', 0.9 * al); }
    }
    if (struck && !m.gentle) {
      const n = Math.round((m.sparks || 0.7) * 58), fl = (1 - seg(hit, 0, 0.34)) ** 2; light(hx, hy, W * 0.62, m.glow, 0.7 * fl); light(hx, hy, W * 0.16, '255,255,245', fl); if (!m.shatter && !m.lamp && !m.bust && !m.paint) for (const [d, lw] of [[0, 5], [0.06, 2]]) { const r = out(seg(hit, d, 0.6 + d)) * W * 0.5; x.strokeStyle = 'rgba(' + m.glow + ',' + 0.6 * (1 - seg(hit, d, 0.6 + d)) + ')'; x.lineWidth = lw; x.beginPath(); x.ellipse(hx, hy, r, r * 0.42, -0.12, 0, TAU); x.stroke(); }
      x.lineCap = 'round'; for (let i = 0; i < n; i++) { const a = -Math.PI * (0.02 + rnd(i) * 1.02) + (rnd(i + 3) - 0.5) * 0.6, v = (0.35 + rnd(i + 100) * 0.95) * W * 0.72, life = 0.45 + rnd(i + 200) * 0.5, t = hit / life; if (t >= 1) continue; const at = (u) => [hx + Math.cos(a) * v * out(u), hy + Math.sin(a) * v * out(u) + u * u * H * 0.62], [ax, ay] = at(t), [bx, by] = at(Math.max(0, t - 0.055)), hot = 1 - t; x.strokeStyle = 'rgba(255,' + Math.round(120 + 130 * hot) + ',' + Math.round(40 + 160 * hot * hot) + ',' + hot + ')'; x.lineWidth = (0.7 + rnd(i + 300) * 2) * (0.4 + hot * 0.6); x.beginPath(); x.moveTo(bx, by); x.lineTo(ax, ay); x.stroke(); }
    }
    x.globalCompositeOperation = 'source-over'; if (struck && !m.gentle) for (let i = 0; i < 12; i++) { const t = seg(hit, 0, 0.9), a = rnd(i + 7) * Math.PI, r = (24 + rnd(i + 11) * 54) * (0.5 + t); q = x.createRadialGradient(0, 0, 0, 0, 0, r); q.addColorStop(0, 'rgba(150,125,110,' + 0.13 * (1 - t) * seg(hit, 0.08, 0.25) + ')'); q.addColorStop(1, 'rgba(120,98,86,0)'); x.save(); x.translate(hx + Math.cos(a) * W * 0.3 * out(t), hy + 10 - Math.sin(a) * H * 0.2 * t); x.fillStyle = q; x.fillRect(-r, -r, r * 2, r * 2); x.restore(); }
    if (m.shatter && struck) {
      const cx = W * 0.5, cy = H * 0.5, gone = seg(p, m.shatter, m.shatter + 0.2), grow = out(seg(p, m.hit, m.hit + 0.035)); x.globalCompositeOperation = 'source-over';
      // Cracks run out from the blow in broken lines, joined here and there; on the cut the pane bursts into slivers.
      const N = 17, reach = (i) => (0.34 + rnd(i + 11) * 0.42) * W, ang = (i) => ((i + rnd(i) * 0.75) / N) * TAU, pt = (i, k) => { const u = k / 6, a = ang(i % N) + (rnd(i % N * 7 + k * 3) - 0.5) * 0.2 * (0.4 + u), r = reach(i % N) * u ** 1.25 * grow; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; };
      if (gone < 0.12) { const cracks = (dx, c, w) => { x.strokeStyle = c; x.lineJoin = 'bevel'; for (let i = 0; i < N; i++) for (let k = 0; k < 6; k++) { const [ax, ay] = pt(i, k), [bx, by] = pt(i, k + 1); x.lineWidth = w * (1.5 - k * 0.2) * (0.6 + rnd(i + 90) * 0.8); x.beginPath(); x.moveTo(ax + dx, ay + dx); x.lineTo(bx + dx, by + dx); if (k > 0 && rnd(i * 5 + k) < 0.5) { const [dx2, dy2] = pt(i + 1, k + (rnd(i + k) < 0.5 ? 0 : 1)); x.moveTo(ax + dx, ay + dx); x.lineTo(dx2 + dx, dy2 + dx); } x.stroke(); } }; cracks(1.1, 'rgba(5,8,16,.65)', 1.5); cracks(0, 'rgba(240,248,255,.92)', 0.95); for (let i = 0; i < 9; i++) { const [ax, ay] = pt(i * 2, 1 + (i % 3)), [bx, by] = pt(i * 2, 2 + (i % 3)), [ex, ey] = pt(i * 2 + 1, 2 + (i % 2)); x.fillStyle = 'rgba(225,240,255,' + (0.07 + rnd(i + 40) * 0.16) + ')'; x.beginPath(); x.moveTo(ax, ay); x.lineTo(bx, by); x.lineTo(ex, ey); x.fill(); } }
      else if (gone < 1) for (let i = 0; i < 46; i++) { const a = rnd(i) * TAU, d = (0.06 + rnd(i + 50) * 0.42) * W, fly = out(gone) * W * (0.3 + rnd(i + 31) * 0.75), z = (7 + rnd(i + 8) * 26) * (1 + gone * 0.9), fade = 1 - gone; x.save(); x.translate(cx + Math.cos(a) * (d + fly), cy + Math.sin(a) * (d + fly) * 0.8 + gone * gone * H * 0.55); x.rotate(a + gone * (rnd(i + 3) - 0.5) * 7); x.scale(1, 0.35 + Math.abs(Math.cos(gone * 5 + i)) * 0.65); const q2 = x.createLinearGradient(-z, -z, z, z); q2.addColorStop(0, 'rgba(255,255,255,' + 0.75 * fade + ')'); q2.addColorStop(0.45, 'rgba(150,185,215,' + 0.22 * fade + ')'); q2.addColorStop(1, 'rgba(235,245,255,' + 0.5 * fade + ')'); x.fillStyle = q2; x.beginPath(); x.moveTo(-z, z * (rnd(i + 5) - 0.5) * 0.5); x.lineTo(z * 0.1, -z * (0.25 + rnd(i + 6) * 0.4)); x.lineTo(z, z * (rnd(i + 7) - 0.5) * 0.3); x.lineTo(-z * 0.1, z * 0.4 * rnd(i + 9)); x.closePath(); x.fill(); x.restore(); }
    }
    x.restore(); if (blow && hit < 0.09) { x.fillStyle = 'rgba(255,250,235,' + (1 - hit / 0.09) * 0.85 + ')'; x.fillRect(0, 0, W, H); }
    q = x.createRadialGradient(W / 2, H * 0.45, H * 0.45, W / 2, H * 0.5, W * 0.68); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(4,2,8,.72)'); x.fillStyle = q; x.fillRect(0, 0, W, H);
    const rim = o.ult || o.rank === 3 ? ['#fff6c8', '#f2b52e', '#8a5208'] : o.rank === 2 ? ['#ffffff', '#b3c7d5', '#526678'] : ['#fff3dc', '#cbb083', '#735434']; for (const [a, b] of [[15.5, 1.5], [H - 1.5, H - 15.5]]) { q = x.createLinearGradient(0, 0, W, 0); rim.forEach((c, i) => q.addColorStop(i * 0.3, c)); q.addColorStop(1, rim[1]); x.strokeStyle = '#0c0408'; x.lineWidth = 8; x.beginPath(); x.moveTo(-5, a); x.lineTo(W + 5, b); x.stroke(); x.strokeStyle = q; x.lineWidth = 3.6; x.stroke(); }
  }

  function play(host, o) {
    return new Promise((done) => {
      const m = plan(o), el = document.createElement('div'), c = document.createElement('canvas'), label = document.createElement('p'); el.className = 'cutin big real' + (o.villain ? ' vs' : ''); label.textContent = o.name; el.append(c, label); host.append(el);
      const W = el.clientWidth, H = el.clientHeight, D = Math.min(2.5, Math.max(1.5, g.devicePixelRatio || 1)); c.width = W * D; c.height = H * D; const x = c.getContext('2d'), ms = (o.calm ? 900 : m.ms || (o.ult ? 2300 : 1650)) * o.speed; let t0 = 0, over = false, rang = false, whooshed = false;
      const end = () => { if (over) return; over = true; clearTimeout(late); el.remove(); if (reel) reel.forEach((b) => b.close()); done(); }, late = setTimeout(end, ms + 1800); el.onclick = (e) => { e.stopPropagation(); end(); };
      let reel = null; const tick = (now) => { if (over) return; t0 = t0 || now; const t = (now - t0) / ms; if (t >= 1) return end(); const p = o.calm ? 0.8 : seg(t, 0.05, 0.94); x.setTransform(D, 0, 0, D, 0, 0); frame(x, W, H, o, m, p, o.calm ? 0 : now - t0, reel); if (!o.calm) el.style.transform = 'translateX(' + (t < 0.06 ? -100 * (1 - out(t / 0.06)) : t > 0.94 ? 100 * seg(t, 0.94, 1) ** 3 : 0) + '%)'; if (!whooshed && m.beats && p >= m.beats[2][0] - 0.02) { whooshed = true; o.sound('whoosh'); } if (!rang && p >= m.hit) { rang = true; o.sound(m.gentle ? 'heal' : m.dome ? 'shield' : 'slam'); } requestAnimationFrame(tick); };
      // Unpack every frame before the first one shows, so nothing stutters mid-swing.
      const go = () => { if (!over) { o.sound('whoosh'); requestAnimationFrame(tick); } };
      if (m.seq && g.createImageBitmap) { el.style.transform = 'translateX(-100%)'; Promise.all(names(o.hero, m).map((n) => createImageBitmap(img[n]))).then((r) => { reel = r; go(); }, go); } else go();
    });
  }
  g.Cut3D = { SHOTS, FACES, BOSS, plan, warm, ready, frame, play, img };
})(window);
