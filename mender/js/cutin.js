// The strip that slides in when a hero plays a card and acts out that card.
// Laid out on a grid of 2 CSS pixels and painted at full screen resolution.
(function (g) {
  const A = g.Art, PX = 2; let FINE = PX * Math.min(2, g.HD.density()); // painted pixels per grid step; drops by itself on slow phones
  let on = true; try { on = localStorage.getItem('mender.cutins') !== 'off'; } catch (e) {}
  const BG = { odo: ['#24486b', '#3b6b97'], wren: ['#7c2c20', '#b04a35'], moth: ['#4b2459', '#7a3f8f'], pell: ['#6b4710', '#a5761c'], quill: ['#2c2c2a', '#5b5b56'] };
  const seg = (p, a, b) => Math.max(0, Math.min(1, (p - a) / (b - a)));
  const out = (t) => 1 - (1 - t) ** 3, inn = (t) => t * t * t, mix = (a, b, t) => a + (b - a) * t;
  const tmp = document.createElement('canvas'), tx = tmp.getContext('2d'), L = g.DOLLS;
  // Which pose a hero is in as a card plays out, and when the blow lands.
  const ACT = { bash: [[0, 'wind'], [0.42, 'strike'], [0.86, 'idle']], wall: [[0, 'guard']], gate: [[0, 'cast'], [0.42, 'strike']], needle: [[0, 'wind'], [0.27, 'strike']], drop: [[0, 'wind'], [0.08, 'strike'], [0.44, 'wind']], burst: [[0, 'cast'], [0.66, 'strike']], flame: [[0, 'cast']], heart: [[0, 'cast']], sun: [[0, 'cast'], [0.56, 'strike']], sunder: [[0, 'wind'], [0.36, 'strike']], horn: [[0, 'idle'], [0.12, 'cast']], oath: [[0, 'wind'], [0.18, 'strike'], [0.3, 'wind'], [0.36, 'strike'], [0.56, 'wind'], [0.64, 'strike']], blot: [[0, 'wind'], [0.28, 'strike']], pen: [[0, 'strike']], page: [[0, 'cast'], [0.4, 'strike']] };
  const LANDS = { bash: 0.48, gate: 0.5, needle: 0.34, drop: 0.5, burst: 0.24, flame: 0.55, sun: 0.55, sunder: 0.46, oath: 0.2, blot: 0.5, page: 0.6 };
  const FOUL = { atk: [[0, 'wind'], [0.4, 'strike']], sweep: [[0, 'wind'], [0.38, 'strike']], guard: [[0, 'guard']], summon: [[0, 'cast'], [0.36, 'strike'], [0.7, 'idle']], fray: [[0, 'wind'], [0.26, 'strike'], [0.72, 'idle']], snuff: [[0, 'cast']] };
  const when = (list, p) => { let r = list[0][1]; for (const [t, n] of list) if (p >= t) r = n; return r; };
  const HELD = { hammer: 1, sword: 1, axe: 1, pen: 1, feather: 1, feather2: 1 }, PROP = { shield: 'bigshield', spear: 'bigneedle', staff: 'lamp' };

  const VILLAIN = {};

  // One frame of a move. p runs 0 to 1 and the blow lands near p = 0.5.
  function stage(x, W, H, o, tick) {
    let now = 0;
    const ground = H - 10, big = o.ult ? 4 : 3, hx = W * 0.24, n = (o.foes || []).length;
    const spr = (name, cx, foot, s, k = {}) => { // sprite standing with its feet at (cx, foot)
      if (HELD[name] || (name === 'staff' && !o.villain)) return; // people carry their own things now
      const id = PROP[name] || name, r = s / 3 * FINE; let pose = k.pose;
      if (!pose) { const hit = (o.hits || []).find((h) => h.hero === name); pose = PROP[name] ? 'idle' : o.villain ? (name === o.art ? when(FOUL[o.move], now) : hit && now > 0.5 ? (hit.blocked ? 'guard' : 'hurt') : 'idle') : name === o.hero ? when(ACT[o.move], now) : (o.foes || []).includes(name) && now > LANDS[o.move] ? 'hurt' : o.move === 'wall' ? 'guard' : (o.move === 'heart' || o.move === 'horn') && now > 0.45 ? 'happy' : 'idle'; }
      let img = A.doll(id, pose, r); if (k.tint) { tmp.width = img.width; tmp.height = img.height; tx.drawImage(img, 0, 0); tx.globalCompositeOperation = 'source-atop'; tx.fillStyle = k.tint; tx.fillRect(0, 0, tmp.width, tmp.height); img = tmp; }
      x.save(); x.globalAlpha = k.alpha === undefined ? 1 : k.alpha; x.translate(cx, foot); x.rotate((k.rot || 0) * (PROP[name] ? 1 : 0.35)); x.scale((k.flip ? -1 : 1) * (k.sx || 1), k.sy || 1);
      x.scale(1 / FINE, 1 / FINE); x.drawImage(img, (L.BX - 24) * r, (L.BY - (k.mid ? 23 : 46)) * r); x.restore();
    };
    const box = (cx, cy, s, c) => { if (s < 0.3) return; x.fillStyle = c; x.beginPath(); x.arc(cx, cy, s * 0.56, 0, 7); x.fill(); };
    const line = (x1, y1, x2, y2, c, w) => { if (!(w >= 0.3)) return; x.save(); x.lineCap = 'round'; x.strokeStyle = c; x.lineWidth = w; x.beginPath(); x.moveTo(x1, y1); x.lineTo(x2, y2); x.stroke(); x.restore(); };
    const glow = (cx, cy, rr, c, a = 0.8) => { x.save(); x.globalCompositeOperation = 'lighter'; x.globalAlpha = a; const q = x.createRadialGradient(cx, cy, 0, cx, cy, rr); q.addColorStop(0, c); q.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = q; x.fillRect(cx - rr, cy - rr, rr * 2, rr * 2); x.restore(); };
    const steel = (bx, by, w, h, up) => { const q = up ? x.createLinearGradient(bx, 0, bx + w, 0) : x.createLinearGradient(0, by, 0, by + h); q.addColorStop(0, '#f1f6fa'); q.addColorStop(0.45, '#97a8ba'); q.addColorStop(1, '#3b4758'); x.fillStyle = q; x.beginPath(); x.roundRect(bx, by, w, h, 1.2); x.fill(); };
    const spray = (cx, cy, q, count, reach, cols, fall = 14) => { if (q <= 0 || q >= 1) return; for (let i = 0; i < count; i++) { const a = i * 2.399, r = out(q) * reach * (0.5 + (i * 7 % 10) / 20); box(cx + Math.cos(a) * r, cy + Math.sin(a) * r * 0.8 + fall * q * q, Math.max(1, 5 * (1 - q)), cols[i % cols.length]); } };
    const star = (cx, cy, r, c) => { glow(cx, cy, r * 1.7, c, 0.75); x.save(); x.translate(cx, cy); const q = x.createRadialGradient(0, 0, 0, 0, 0, r); q.addColorStop(0, '#ffffff'); q.addColorStop(0.4, c); q.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = q; x.beginPath(); for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8, R = i % 2 ? r * 0.2 : i % 4 ? r * 0.68 : r * 1.25; x.lineTo(Math.cos(a) * R, Math.sin(a) * R); } x.fill(); x.restore(); };
    const ring = (cx, cy, r, c, w) => { x.save(); x.strokeStyle = c; x.lineWidth = w; x.beginPath(); x.arc(cx, cy, Math.max(0, r), 0, 7); x.stroke(); x.restore(); };
    const fs = n > 2 ? 2.2 : n > 1 ? 2.6 : big, fx = (i) => (n === 1 ? W * 0.76 : W * (0.59 + 0.29 * i / (n - 1)));
    const foes = (f) => o.foes.forEach((name, i) => { const k = f(i) || {}; spr(name, fx(i) + (k.dx || 0), ground + (k.dy || 0), fs, { flip: true, ...k }); });
    const jolt = (q) => (q > 0 && q < 1 ? Math.sin(q * 40) * 4 * (1 - q) : 0), hot = (q) => (q > 0 && q < 0.35 ? '#fff' : undefined);
    const quake = (q, s) => { if (q > 0 && q < 1) x.translate(Math.sin(q * 60) * s * (1 - q), Math.cos(q * 47) * s * (1 - q)); };

    const arc = (cx, cy, r, a0, a1, t, c) => { if (t <= 0) return; const n = 34, up = [], dn = []; for (let i = 0; i <= n * t; i++) { const f = i / n, a = mix(a0, a1, f), w = 1 + 9 * Math.sin(f * Math.PI); up.push([cx + Math.cos(a) * (r + w * 0.4), cy + Math.sin(a) * (r + w * 0.4)]); dn.push([cx + Math.cos(a) * (r - w), cy + Math.sin(a) * (r - w)]); } x.save(); x.shadowColor = c; x.shadowBlur = 9 * FINE / 2; const q = x.createRadialGradient(cx, cy, r - 10, cx, cy, r + 4); q.addColorStop(0, 'rgba(255,255,255,.1)'); q.addColorStop(0.6, c); q.addColorStop(1, '#ffffff'); x.fillStyle = q; x.beginPath(); [...up, ...dn.reverse()].forEach((p, i) => (i ? x.lineTo(...p) : x.moveTo(...p))); x.fill(); x.restore(); };
    if (o.villain) { const kit = { x, W, H, o, tick, ground, spr, box, line, spray, star, ring, quake, jolt, hot, arc, steel, glow }; return (p) => { now = p; VILLAIN[o.move](p, kit); }; }

    const moves = {
      bash(p) { // wind up, charge, hammer down
        const back = out(seg(p, 0, 0.3)), go = inn(seg(p, 0.3, 0.48)), q = seg(p, 0.48, 0.95), reach = fx(0) - 15 * big + 8;
        quake(q, 3); foes(() => ({ dx: out(q) * 14 + jolt(q), rot: out(q) * 0.25, tint: hot(q) }));
        const cx = mix(hx - 12 * back, reach, go); if (go > 0 && go < 1) for (let i = 1; i < 4; i++) spr(o.hero, cx - i * 11, ground, big, { alpha: 0.25, rot: 0.2 });
        spr(o.hero, cx, ground, big, { rot: mix(-0.18 * back, 0.22, go) * (1 - q * 0.6) }); spr('hammer', cx + mix(4 - 14 * back, 25, go), ground - mix(20 + 24 * back, 20, go), big * 0.85, { mid: true, rot: mix(-0.7 * back, 1.9, go) });
        if (q > 0 && q < 0.4) star(fx(0) - 6, ground - 20, 10 + 26 * out(q / 0.4), '#fff5c9'); spray(fx(0) - 6, ground - 20, q, 10 + o.rank * 6, 40, ['#fff', '#ffd75a', '#8fc3ee']);
      },
      wall(p) { // the shield swells into a dome and attacks bounce off
        const up = out(seg(p, 0.12, 0.42)), c = W * 0.42, r = 52 * up; quake(seg(p, 0.4, 0.6), 2);
        o.allies.filter((a) => a !== o.hero).forEach((a, i) => spr(a, c - 26 - i * 24, ground, 2.2));
        spr(o.hero, c + 6, ground, big, { rot: 0.1 * up });
        spr('shield', c + 30, ground - 18, 1.5 + 2 * up, { mid: true });
        if (r > 4) { x.globalAlpha = 0.28; x.fillStyle = '#9fd8ff'; x.beginPath(); x.arc(c - 6, ground, r + 8, Math.PI, 0); x.fill(); x.globalAlpha = 1; for (let i = 0; i <= 26; i++) { const a = Math.PI + (i / 26) * Math.PI; box(c - 6 + Math.cos(a) * (r + 8), ground + Math.sin(a) * (r + 8), 3, (i + tick) % 5 ? '#c9ebff' : '#fff'); } }
        for (let i = 0; i < 3 + o.rank * 2; i++) { const t = seg(p, 0.42 + i * 0.05, 0.72 + i * 0.05), y = 12 + (i * 17) % 42; if (t <= 0 || t >= 1) continue; const hit = c + 48; t < 0.5 ? line(mix(W, hit, t * 2), y, mix(W, hit, t * 2) + 12, y - 3, '#ffb39c', 2) : spray(hit, y, (t - 0.5) * 2, 6, 16, ['#fff', '#9fd8ff'], 6); }
      },
      gate(p) { // an iron gate drops onto everyone
        const lift = out(seg(p, 0, 0.3)), d = inn(seg(p, 0.3, 0.5)), q = seg(p, 0.5, 0.95); quake(q, 6);
        foes(() => ({ dx: jolt(q), sy: 1 - 0.18 * out(q), tint: hot(q) }));
        const top = mix(-H, 0, d), l = W * 0.5; if (d > 0) { for (let i = 0; i <= 6; i++) { const gx = l + i * (W * 0.075); x.fillStyle = '#161d2b'; x.fillRect(gx - 1, top - 4, 8, H); steel(gx + 1, top - 4, 4.6, H - 5, true); } for (const y of [14, 40, 66]) { x.fillStyle = '#161d2b'; x.fillRect(l - 4, top + y - 1, W * 0.5 + 6, 8); steel(l - 4, top + y + 0.6, W * 0.5 + 6, 5); } }
        spr('hammer', hx + 22, ground - 40 - 10 * lift + 24 * d, big, { mid: true, rot: -0.6 * lift + 1.4 * d }); spr(o.hero, hx, ground - 6 * lift * (1 - d), big, { rot: -0.12 * lift + 0.2 * d });
        for (let i = 0; i < 5; i++) spray(l + i * W * 0.11, ground, q, 8, 26, ['#e9dcc0', '#b7a88c', '#fff'], -8);
      },
      needle(p) { // darting stabs that leave red stitches behind
        const jabs = 1 + o.rank, tx0 = fx(0), ty = ground - 22; let q = 0;
        for (let i = 0; i < jabs; i++) q = Math.max(q, seg(p, 0.3 + i * 0.13, 0.46 + i * 0.13) % 1);
        foes(() => ({ dx: jolt(q), tint: q > 0 && q < 0.4 ? '#fff' : undefined }));
        const dash = out(seg(p, 0.05, 0.28)), step = seg(p, 0.28, 0.3 + jabs * 0.13); spr(o.hero, mix(hx, tx0 - 62, dash) + Math.abs(Math.sin(step * jabs * Math.PI)) * 9, ground, big, { rot: 0.16 * dash });
        for (let i = 0; i < jabs; i++) { const t = seg(p, 0.3 + i * 0.13, 0.42 + i * 0.13); if (!t) continue; const y0 = ty - 16 + (i * 13) % 34, y1 = y0 + (i % 2 ? -12 : 12), x0 = tx0 - 46, x1 = mix(x0, tx0 + 34, out(t));
          line(x0, y0, x1, mix(y0, y1, out(t)), '#ff4a30', 2); for (let s = 1; s < 5; s++) if (s / 5 < t) { const sx = mix(x0, tx0 + 34, s / 5), sy = mix(y0, y1, s / 5); line(sx - 2, sy - 4, sx + 2, sy + 4, '#ffd9cc', 2); }
          if (t < 1) spr('spear', x1, mix(y0, y1, t), 2, { mid: true, rot: Math.PI / 2 }); spray(tx0, y0 + 3, seg(p, 0.36 + i * 0.13, 0.6 + i * 0.13), 7, 24, ['#fff', '#ff8b70']); }
      },
      drop(p) { // hook a thread, then yank it out
        const cast = out(seg(p, 0.08, 0.34)), pull = inn(seg(p, 0.38, 0.52)), q = seg(p, 0.5, 0.98), tx0 = fx(0), ty = ground - 22; quake(q, 2);
        foes(() => ({ dx: -12 * pull * (1 - q) + jolt(q), rot: -0.2 * pull * (1 - q), tint: hot(q) }));
        const bx = hx - 14 * pull; spr(o.hero, bx, ground, big, { rot: 0.12 * cast - 0.34 * pull });
        const ex = mix(bx + 16, tx0 - 4, cast) - 70 * out(q); if (cast > 0) for (let i = 0; i <= 20; i++) { const t = i / 20, sag = Math.sin(t * Math.PI * (q ? 3 : 1)) * mix(12, 1, pull) * (q ? 8 * q + 1 : 1); box(mix(bx + 16, ex, t), ty + sag, 3, i % 4 ? '#ff4a30' : '#ffc2b4'); }
        for (let i = 0; i < 6 + o.rank * 5; i++) { const t = seg(q, i * 0.02, 0.6 + i * 0.02); if (t > 0 && t < 1) { const a = -2.6 + (i * 0.73) % 2.2; box(tx0 - 6 + Math.cos(a) * 34 * t, ty + Math.sin(a) * 26 * t + 52 * t * t, 5 - 2 * t, i % 3 ? '#e02d1c' : '#8f150c'); } }
      },
      burst(p) { // needles from every direction, then the threads pull tight
        const tx0 = fx(0), ty = ground - 30, q = seg(p, 0.7, 1), shake = seg(p, 0.2, 0.7); quake(q, 7);
        foes(() => ({ dx: shake > 0 && shake < 1 ? Math.sin(p * 160) * 3 : jolt(q), tint: hot(q) || (shake > 0 && shake < 1 && tick % 4 < 2 ? '#ffb7a6' : undefined), sx: 1 - 0.25 * Math.sin(q * Math.PI) }));
        const leap = Math.sin(seg(p, 0, 0.7) * Math.PI); spr(o.hero, hx, ground - 22 * leap, big, { rot: -0.2 + 0.4 * seg(p, 0, 0.7) });
        for (let i = 0; i < 26; i++) { const t = seg(p, 0.12 + i * 0.018, 0.24 + i * 0.018); if (!t) continue; const a = i * 2.399, R = 110, r = mix(R, -26, inn(t)), cx = tx0 + Math.cos(a) * r, cy = ty + Math.sin(a) * r * 0.7; x.globalAlpha = 1 - q; line(tx0 + Math.cos(a) * R, ty + Math.sin(a) * R * 0.7, cx, cy, i % 2 ? '#ff4a30' : '#ffb39c', 1.500); x.globalAlpha = 1; if (t < 1 && cx > hx + 40) spr('spear', cx, cy, 2, { mid: true, rot: a - Math.PI / 2 }); }
        if (q > 0 && q < 0.5) star(tx0, ty, 20 + 90 * q, '#fff5c9'); spray(tx0, ty, q, 34, 80, ['#fff', '#ff4a30', '#ffd75a']);
      },
      flame(p) { // a swarm of glowing moths
        const up = out(seg(p, 0, 0.25)), many = 5 + o.rank * 3; spr('staff', hx + 24, ground - 24 - 8 * up, big * 0.9, { mid: true, rot: 0.25 * up }); spr(o.hero, hx, ground, big, { rot: -0.08 * up });
        foes((i) => { const q = seg(p, 0.55 + i * 0.05, 0.98); return { dx: jolt(q), tint: hot(q) || (q > 0 && tick % 4 < 2 ? '#ff9a4e' : undefined) }; });
        if (up) box(hx + 26, ground - 44, 7 + Math.sin(tick) * 2, '#ffe28a');
        for (let i = 0; i < many; i++) { const t = seg(p, 0.16 + i * 0.022, 0.52 + i * 0.022), k = i % Math.max(1, n); if (!t || t >= 1) continue; const mx = mix(hx + 26, fx(k), t), my = mix(ground - 44, ground - 18, t) + Math.sin(t * 9 + i * 2) * 13 * (1 - t), f = (tick + i) % 4 < 2 ? 4 : 1; box(mx, my, 3, '#fff3c4'); box(mx - 3, my - f / 2, 3, '#ff9a2e'); box(mx + 3, my - f / 2, 3, '#ff9a2e'); box(mx - 7, my, 2, '#ff5a2088'); }
        o.foes.forEach((_, i) => { const q = seg(p, 0.55 + i * 0.05, 0.98); if (q > 0 && q < 1) for (let j = 0; j < 9 + o.rank * 4; j++) { const t = (q * 2 + j * 0.137) % 1; box(fx(i) - 16 + (j * 11) % 32, ground - t * (26 + o.rank * 7), 7 * (1 - t) * (1 - q * 0.6), ['#ffe28a', '#ff9a2e', '#e0391c'][j % 3]); } });
      },
      heart(p) { // a pool of lamplight over whoever needs it
        const self = o.allies.length === 1 && o.allies[0] === o.hero, up = out(seg(p, 0.05, 0.4)), who = self ? [] : o.allies.filter((a) => a !== o.hero || o.allies.length === 1), at = self ? [hx + W * 0.24] : who.map((_, i) => (who.length === 1 ? W * 0.72 : W * (0.62 + 0.24 * i)));
        const lx = self ? at[0] : hx; if (o.allies.includes(o.hero) && !self) at.push(hx);
        for (const ax of at) { x.globalAlpha = 0.4 * up; x.fillStyle = '#ffe28a'; x.beginPath(); x.moveTo(ax - 8, 0); x.lineTo(ax + 8, 0); x.lineTo(ax + 32, ground + 2); x.lineTo(ax - 32, ground + 2); x.fill(); x.globalAlpha = 1; }
        who.forEach((a, i) => spr(a, at[i], ground - Math.sin(seg(p, 0.35, 0.8) * Math.PI) * 5, big)); spr('staff', lx + 24, ground - 24 - 8 * up, big * 0.9, { mid: true }); spr(o.hero, lx, ground, big, { rot: -0.06 * up });
        for (const ax of at) for (let i = 0; i < 4 + o.rank * 2; i++) { const t = seg(p, 0.28 + i * 0.04, 0.72 + i * 0.04); if (!t || t >= 1) continue; const cx = ax - 20 + (i * 13) % 42, cy = ground - 4 - t * 48; x.globalAlpha = 1 - t * t; x.fillStyle = i % 2 ? '#a6e86f' : '#fff3c4'; x.fillRect(cx - 1, cy - 4, 3, 9); x.fillRect(cx - 4, cy - 1, 9, 3); x.globalAlpha = 1; }
      },
      blot(p) { // flicks a great drop of ink that sticks
        const back = out(seg(p, 0, 0.26)), fl = seg(p, 0.28, 0.5), q = seg(p, 0.5, 1), tx0 = fx(0), ty = ground - 24; quake(q, 3);
        foes(() => ({ dx: jolt(q), tint: hot(q) || (q > 0.35 ? '#0008' : undefined) })); spr('pen', hx + mix(10 - 14 * back, 28, seg(p, 0.26, 0.34)), ground - 28 - 8 * back, big * 0.8, { mid: true, rot: mix(-0.7 * back, 0.7, seg(p, 0.26, 0.34)) }); spr(o.hero, hx, ground, big, { rot: mix(-0.14 * back, 0.2, seg(p, 0.26, 0.36)) });
        if (fl > 0 && fl < 1) { const bx = mix(hx + 30, tx0, fl), by = ty - 26 * Math.sin(fl * Math.PI); for (let i = 0; i < 6; i++) box(bx - i * 6, by + i * 1.5, 13 - i * 2, '#0a0a0a'); box(bx + 2, by - 3, 3, '#fff'); }
        if (q) { const r = 12 + o.rank * 4; for (let i = 0; i < 16 + o.rank * 5; i++) { const a = i * 2.399, d = r * out(seg(q, 0, 0.3)) * (0.3 + (i * 7 % 10) / 12); box(tx0 + Math.cos(a) * d, ty + Math.sin(a) * d * 0.85, 9 - (i % 4) * 2, '#0a0a0a'); } for (let i = 0; i < 5; i++) { const w = tx0 - 14 + i * 7, l = 22 * seg(q, 0.2, 1) * (0.5 + (i * 3 % 5) / 6); x.fillStyle = '#0a0a0a'; x.fillRect(w, ty + 8, 4, l); } box(tx0 - 5, ty - 8, 4, '#fff'); }
      },
      pen(p) { // draws better cards in the air
        const n2 = Math.max(1, o.rank), c = W * 0.26; spr(o.hero, c, ground, big, { rot: 0.05 * Math.sin(p * 30) });
        let px = c + 24, py = ground - 30;
        for (let i = 0; i < n2; i++) { const t = seg(p, 0.15 + i * 0.16, 0.42 + i * 0.16), cx = W * (n2 === 1 ? 0.68 : 0.52 + 0.19 * i), cy = H / 2 - 2, w = 26, hh = 38; if (!t) continue; const done2 = seg(p, 0.42 + i * 0.16, 0.6 + i * 0.16);
          if (done2) { x.fillStyle = done2 < 0.4 ? '#fff' : '#f1e3c6'; x.fillRect(cx - w / 2, cy - hh / 2, w, hh); x.fillStyle = ['#d8432b', '#e9b23c', '#5d89b3'][i]; x.fillRect(cx - w / 2, cy - hh / 2, w, 13); for (let j = 0; j < 2; j++) { line(cx - 6 + j * 9, cy + 6, cx - 1 + j * 9, cy + 12, '#d8432b', 2); line(cx - 1 + j * 9, cy + 6, cx - 6 + j * 9, cy + 12, '#d8432b', 2); } if (done2 < 0.7) star(cx, cy, 10 + 26 * done2, '#fff5c9'); }
          const per = 2 * (w + hh), at = (d) => { d = Math.min(d, per - 0.01); return d < w ? [cx - w / 2 + d, cy - hh / 2] : d < w + hh ? [cx + w / 2, cy - hh / 2 + d - w] : d < 2 * w + hh ? [cx + w / 2 - (d - w - hh), cy + hh / 2] : [cx - w / 2, cy + hh / 2 - (d - 2 * w - hh)]; };
          for (let d = 0; d < per * t; d += 0.8) { const [a, b2] = at(d); box(a, b2, 3, done2 ? '#0a0a0a' : '#fff'); } if (t < 1) [px, py] = at(per * t); }
        spr('pen', px + 9, py - 10, big * 0.75, { mid: true });
      },
      page(p) { // everything is wiped back to white
        const up = out(seg(p, 0, 0.3)), wipe = inn(seg(p, 0.34, 0.6)), q = seg(p, 0.6, 1); quake(q, 6); spr(o.hero, hx, ground - 10 * up * (1 - wipe), big, { rot: -0.1 * up }); spr('pen', hx + 24, ground - 40 - 16 * up, big, { mid: true, rot: -0.3 * up });
        foes(() => ({ dx: jolt(q), tint: q && q < 0.5 ? '#0a0a0a' : undefined, alpha: q ? 1 - 0.35 * Math.sin(q * Math.PI) : 1 }));
        if (wipe && q < 0.75) { x.globalAlpha = q ? 1 - q / 0.75 : 1; x.fillStyle = '#f4f4ee'; const edge = mix(W, W * 0.4, wipe); x.fillRect(edge, 0, W, H); for (let j = 0; j < H; j += 5) x.fillRect(edge - ((j * 7) % 13), j, 14, 5); x.globalAlpha = 1; if (q) foes(() => ({ dx: jolt(q), tint: '#0a0a0a', alpha: 1 - q })); }
        for (let i = 0; i < 9; i++) { const t = seg(p, 0.55 + i * 0.02, 0.98); if (t > 0 && t < 1) { x.save(); x.translate(W * 0.7 + Math.cos(i * 2.4) * 70 * out(t), H * 0.5 + Math.sin(i * 2.4) * 34 * out(t) + 26 * t * t); x.rotate(i + t * 5); x.globalAlpha = 1 - t; x.fillStyle = '#fff'; x.fillRect(-6, -8, 12, 16); x.fillStyle = '#999'; x.fillRect(-4, -4, 8, 1); x.fillRect(-4, 0, 8, 1); x.restore(); } }
      },
      sunder(p) { // a low lunge that splits the armour open
        const back = out(seg(p, 0, 0.3)), go = inn(seg(p, 0.3, 0.46)), q = seg(p, 0.46, 1), tx0 = fx(0), cx = mix(hx - 10 * back, tx0 - 34, go); quake(q, 3);
        if (go > 0 && go < 1) for (let i = 1; i < 4; i++) spr(o.hero, cx - i * 12, ground, big, { alpha: 0.25, rot: 0.25 });
        foes(() => ({ dx: jolt(q) + 8 * out(q), tint: hot(q) })); spr(o.hero, cx, ground, big, { rot: mix(-0.15 * back, 0.3, go) * (1 - q * 0.5) });
        spr('sword', cx + mix(-6, 26, go), ground - mix(26 + 14 * back, 18, go), big * 0.9, { mid: true, rot: mix(-0.9 * back, 1.7, go) });
        if (q) { const g2 = 5 * out(q), y = ground - 40; let px = tx0 + 6, py = y; for (let i = 1; i < 7; i++) { const nx = tx0 + 6 + (i % 2 ? -5 : 5), ny = y + i * 7 * out(seg(q, 0, 0.3)); line(px, py, nx, ny, '#1a0f0d', g2); line(px, py, nx, ny, '#ffd75a', g2 * 0.45); px = nx; py = ny; } }
        if (q > 0 && q < 0.35) star(tx0, ground - 22, 12 + 60 * q, '#fff5c9'); for (let i = 0; i < 4 + o.rank * 2; i++) { const t = seg(q, 0, 0.8); if (t > 0 && t < 1) { x.save(); x.translate(tx0 + (i % 2 ? 1 : -1) * (10 + i * 6) * t, ground - 24 - 30 * t + 60 * t * t); x.rotate(t * 6 + i); x.fillStyle = i % 2 ? '#c9d6e2' : '#8b9bb0'; x.fillRect(-4, -3, 8, 6); x.restore(); } }
      },
      horn(p) { // a shout that lifts everyone
        const up = out(seg(p, 0.05, 0.35)), c = W * 0.3, rest = o.allies.filter((a) => a !== o.hero); quake(seg(p, 0.35, 0.7), 2);
        for (let i = 0; i < 4; i++) { const t = seg(p, 0.3 + i * 0.1, 0.75 + i * 0.1); if (t > 0 && t < 1) { x.globalAlpha = 1 - t; ring(c, ground - 26, 14 + 130 * t, i % 2 ? '#fff3c4' : '#ffd75a', 4); x.globalAlpha = 1; } }
        rest.forEach((a, i) => { const t = seg(p, 0.45 + i * 0.08, 0.8 + i * 0.08), ax = W * (0.64 + 0.2 * i); spr(a, ax, ground - 12 * Math.sin(t * Math.PI), 2.7, { tint: t > 0 && t < 0.2 ? '#ffe28a' : undefined }); for (let j = 0; j < 3 + o.rank; j++) { const k = seg(p, 0.45 + j * 0.05, 0.9); if (k > 0 && k < 1) { const ux = ax - 14 + (j * 11) % 30, uy = ground - 4 - 46 * k; line(ux, uy, ux, uy + 7, '#ffd75a', 3); box(ux - 3, uy + 3, 3, '#ffd75a'); box(ux + 3, uy + 3, 3, '#ffd75a'); } } });
        spr(o.hero, c, ground, big, { rot: -0.14 * up, sy: 1 + 0.05 * Math.sin(p * 30) * (p > 0.3 && p < 0.7 ? 1 : 0) }); spr('sword', c + 16, ground - 26 - 24 * up, big * 0.9, { mid: true, rot: 0.15 * up });
      },
      oath(p) { // three crossing cuts, then the blade goes straight through
        const tx0 = fx(0), ty = ground - 30, cuts = [0.2, 0.32, 0.44], end = seg(p, 0.64, 0.72), q = seg(p, 0.7, 1); quake(q, 8);
        foes(() => ({ dx: jolt(q) + (p > 0.2 && p < 0.6 ? Math.sin(p * 150) * 3 : 0) + 10 * out(q), rot: 0.2 * out(q), tint: hot(q) }));
        const n2 = cuts.filter((c) => p > c).length, cx = end ? mix(tx0 - 44, tx0 + 40, inn(end)) : n2 ? tx0 + (n2 % 2 ? -40 : 34) : hx; spr(o.hero, end ? Math.min(cx, W - 26) : cx, ground - (n2 === 2 ? 14 : 0), big, { flip: n2 === 2, rot: 0.2 * (n2 % 2 ? 1 : -1) });
        cuts.forEach((c, i) => { const t = seg(p, c, c + 0.08); if (!t || q) return; const s = i % 2 ? -1 : 1; line(tx0 - 44 * s, ty - 26, mix(tx0 - 44 * s, tx0 + 44 * s, t), mix(ty - 26, ty + 26, t), '#ffd75a', 5); line(tx0 - 44 * s, ty - 26, mix(tx0 - 44 * s, tx0 + 44 * s, t), mix(ty - 26, ty + 26, t), '#fff', 2); });
        if (end) { line(0, ty, W * end, ty, '#ffd75a', 9 * (1 - q)); line(0, ty, W * end, ty, '#fff', 4 * (1 - q)); } if (q > 0 && q < 0.45) star(tx0, ty, 24 + 80 * q, '#fff5c9'); spray(tx0, ty, q, 30, 76, ['#fff', '#ffd75a', '#c9d6e2']);
      },
      sun(p) { // the lantern becomes a small sun, then goes off
        const grow = out(seg(p, 0.05, 0.5)), q = seg(p, 0.55, 1), sx = W * 0.48, sy = 28; quake(q, 5);
        if (grow) for (let i = 0; i < 14; i++) { const a = i * Math.PI / 7 + p * 2, r = (q ? 60 + 220 * q : 26 * grow + 10); x.globalAlpha = 0.7 * (1 - q); line(sx + Math.cos(a) * 14, sy + Math.sin(a) * 14, sx + Math.cos(a) * r, sy + Math.sin(a) * r, '#ffd75a', 4); x.globalAlpha = 1; }
        foes(() => ({ dx: 16 * out(q) + jolt(q), rot: 0.2 * out(q), tint: q > 0 && q < 0.5 ? '#2b0d05' : undefined }));
        spr('staff', hx + 26, ground - 40 - 12 * grow, big, { mid: true, rot: 0.4 * grow }); spr(o.hero, hx, ground - 8 * Math.sin(grow * Math.PI / 2) * (1 - q), big);
        x.fillStyle = '#ffb52e'; x.beginPath(); x.arc(sx, sy, 20 * grow + 60 * q * (1 - q), 0, 7); x.fill(); x.fillStyle = '#fff6cf'; x.beginPath(); x.arc(sx, sy, 13 * grow + 50 * q * (1 - q), 0, 7); x.fill();
        if (q > 0) { x.globalAlpha = Math.max(0, 0.95 - q * 2.4); x.fillStyle = '#fff6cf'; x.fillRect(-20, -20, W + 40, H + 40); x.globalAlpha = 1; ring(sx, sy, 200 * q, '#ffe28a', 4); }
      },
    };
    return (p) => { now = p; moves[o.move](p); };
  }

  // The boss's moves. It strikes from the right at the heroes on the left.
  Object.assign(VILLAIN, {
    atk(p, k) { // leaps in and brings the blade down on one hero
      const { x, W, ground, o, spr, spray, star, quake, jolt, hot, arc } = k, up = out(seg(p, 0, 0.32)), dn = inn(seg(p, 0.34, 0.5)), q = seg(p, 0.5, 1), tx0 = W * 0.25, hit = o.hits[0] || {};
      quake(q, 8); const bx = mix(W * 0.76, tx0 + 44, dn), by = ground - Math.sin(Math.min(1, up * 0.5 + dn * 0.5) * Math.PI) * 26;
      spr(hit.hero, tx0 - 10 * out(q) + jolt(q), ground, 3, { sy: 1 - (hit.blocked ? 0.06 : 0.3) * Math.sin(q * Math.PI), rot: hit.blocked ? 0 : -0.3 * out(q), tint: hit.blocked ? undefined : hot(q) });
      if (hit.blocked && dn) spr('shield', tx0 + 20 - 6 * out(q), ground - 26, 2.4, { mid: true });
      if (dn > 0 && dn < 1) for (let i = 1; i < 4; i++) spr(o.art, bx + i * 13, by, 4, { flip: true, alpha: 0.22 });
      spr(o.art, bx, by, 4, { flip: true, rot: 0.16 * up - 0.4 * dn * (1 - q * 0.6) });
      spr(o.weapon, bx + mix(18 * up, -40, dn), by - mix(34 + 26 * up, 18, dn), 3.4, { mid: true, rot: mix(0.5 * up, -2.3, dn) });
      if (dn > 0.3 && q < 0.35) arc(tx0 + 40, ground - 16, 52, -1.4, -3.3, seg(p, 0.42, 0.52), o.angry ? '#ff5a3c' : '#fff');
      if (q > 0 && q < 0.35) star(tx0 + 6, ground - 24, 14 + 60 * q, hit.blocked ? '#bfe6ff' : '#fff5c9'); spray(tx0 + 4, ground - 20, q, 26, 60, hit.blocked ? ['#fff', '#9fd8ff', '#5fa8e0'] : ['#fff', '#ff4a30', '#ffd75a']);
    },
    sweep(p, k) { // one long cut through the whole team
      const { W, ground, o, spr, spray, quake, jolt, hot, line } = k, wind = out(seg(p, 0, 0.32)), cut = seg(p, 0.36, 0.6), n = o.hits.length;
      quake(seg(p, 0.44, 0.95), 5); const at = (i) => W * (0.1 + 0.17 * (i + (3 - n) / 2));
      o.hits.forEach((h, i) => { const q = seg(p, 0.56 - i * 0.06, 1); spr(h.hero, at(i) + jolt(q), ground, 2.6, { rot: h.blocked ? 0 : -0.25 * Math.sin(q * Math.PI), tint: h.blocked ? undefined : hot(q) }); if (h.blocked && cut) spr('shield', at(i) + 13, ground - 18, 1.6, { mid: true }); spray(at(i), ground - 20, q, 12, 34, h.blocked ? ['#fff', '#9fd8ff'] : ['#fff', '#ff4a30', '#ffd75a']); });
      const bx = W * 0.76 + 8 * wind - 22 * out(cut); spr(o.art, bx, ground, 4, { flip: true, rot: 0.2 * wind - 0.45 * out(cut) * (1 - seg(p, 0.75, 1)) });
      const ex = mix(W * 0.68, -10, out(cut)); spr(o.weapon, cut ? mix(bx - 10, bx - 44, out(cut)) : bx + 26 * wind, ground - 30, 3.4, { mid: true, rot: cut ? -1.7 : 1.1 * wind });
      if (cut > 0 && p < 0.8) { const w = 7 * (1 - seg(p, 0.6, 0.8)) + 1; line(W * 0.68, ground - 40, ex, ground - 16, o.angry ? '#ff5a3c' : '#c9d6e2', w); line(W * 0.66, ground - 39, ex + 6, ground - 17, '#fff', w * 0.45); }
    },
    guard(p, k) { // iron bars slam up in front of it, or a great book shuts on the Copyist
      if (k.o.ink) { const { x, W, H, ground, o, spr, spray, quake } = k, d = inn(seg(p, 0.2, 0.48)), q = seg(p, 0.48, 1), bx = W * 0.62; quake(q, 5); spr(o.art, bx, ground, 4, { flip: true });
        for (const s of [-1, 1]) { const w = 46, ex = bx + s * mix(W * 0.6, 0, d) - (s < 0 ? w : 0); x.fillStyle = o.angry ? '#f4f4ee' : '#0a0a0a'; x.fillRect(ex - 2, 3, w + 4, H - 12); x.fillStyle = o.angry ? '#1c1c1a' : '#e8e8e0'; x.fillRect(ex, 5, w, H - 16); x.fillStyle = o.angry ? '#f4f4ee' : '#0a0a0a'; for (let i = 0; i < 6; i++) x.fillRect(ex + 6, 14 + i * 8, w - 14 - (i * 13 % 11), 2); }
        for (let i = 0; i < 5; i++) spray(bx, 12 + i * 12, q, 7, 40, ['#fff', '#bdbdb4', '#777'], 6); return; }
      const { x, W, H, ground, o, spr, spray, quake } = k, d = inn(seg(p, 0.2, 0.48)), q = seg(p, 0.48, 1), bx = W * 0.62; quake(q, 4);
      spr(o.art, bx, ground, 4, { flip: true, sy: 1 - 0.06 * Math.sin(q * Math.PI) }); const top = mix(H, 4, d);
      for (let i = 0; i < 6; i++) { const gx = bx - 38 + i * 14; x.fillStyle = '#161d2b'; x.fillRect(gx - 1, top, 8, H); k.steel(gx + 1, top, 4.6, H, true); }
      for (const y of [12, 34]) { x.fillStyle = '#161d2b'; x.fillRect(bx - 44, top + y, 92, 8); k.steel(bx - 44, top + y + 1.4, 92, 5); }
      for (let i = 0; i < 4; i++) spray(bx - 34 + i * 24, ground, q, 8, 24, ['#e9dcc0', '#b7a88c'], -8);
    },
    summon(p, k) { // stamps, and something small answers
      const { x, W, ground, o, spr, spray, quake } = k, up = out(seg(p, 0, 0.25)), st = seg(p, 0.28, 0.4), q = seg(p, 0.4, 1), run = out(seg(p, 0.46, 0.9)); quake(seg(p, 0.4, 0.7), 5);
      spr(o.art, W * 0.76, ground - 12 * up * (1 - inn(st)), 4, { flip: true, rot: 0.12 * up * (1 - st) }); spray(W * 0.76, ground, seg(p, 0.4, 0.75), 14, 44, ['#e9dcc0', '#b7a88c'], -10);
      const hx = W * 0.46; if (q) { x.fillStyle = '#0d0605'; x.beginPath(); x.ellipse(hx, ground, 26 * out(seg(p, 0.4, 0.52)), 6, 0, 0, 7); x.fill(); }
      if (run) spr(o.minion || 'rat', hx - 46 * run, ground - Math.abs(Math.sin(run * Math.PI * 2)) * 24, 3, { flip: true, rot: -0.5 * (1 - run) });
    },
    snuff(p, k) { // breathes in, and the light goes with it
      const { x, W, H, ground, o, spr, box } = k, pull = out(seg(p, 0.08, 0.5)), q = seg(p, 0.5, 0.62), bx = W * 0.72, by = ground - 34;
      if (!q) { const r = 46 * (1 - pull); x.fillStyle = '#ffe28a55'; x.beginPath(); x.arc(W * 0.24, ground - 24, r, 0, 7); x.fill(); } spr('staff', W * 0.24, ground - 14, 3, { mid: true }); if (pull < 0.95) box(W * 0.24 + 1, ground - 34, 8 * (1 - pull) + 2, '#ffe28a');
      for (let i = 0; i < 22; i++) { const t = (seg(p, 0.05, 0.55) * 2 + i * 0.09) % 1; if (q) break; box(mix(W * 0.26, bx - 10, t), mix(ground - 34 + Math.sin(i * 5) * 16, by, t), 4 * (1 - t) + 1, i % 2 ? '#ffe28a' : '#fff'); }
      spr(o.art, bx, ground, 4, { flip: true, sx: 1 + 0.12 * pull * (1 - q), sy: 1 + 0.05 * pull });
      if (q) { x.globalAlpha = 0.9 * q; x.fillStyle = '#000'; x.fillRect(-20, -20, W + 40, H + 40); x.globalAlpha = 1; for (const dx of [-7, 6]) { const open = Math.sin(seg(p, 0.6, 1) * Math.PI); x.fillStyle = '#fff'; x.fillRect(bx + dx - 3, by + 8 - 2 * open, 7, 1 + 4 * open); } }
    },
    fray(p, k) { // claws open your best cards at the seams
      const { x, W, H, ground, o, spr, spray, quake, line } = k, go = inn(seg(p, 0.2, 0.46)), q = seg(p, 0.46, 1); quake(q, 5);
      for (let i = 0; i < 3; i++) { const cx = W * (0.14 + 0.15 * i), cy = H / 2 + (i % 2 ? 3 : -3), s = seg(p, 0.46 + (2 - i) * 0.04, 0.95), gap = 7 * out(s);
        for (const half of [-1, 1]) { x.save(); x.translate(cx, cy + half * gap); x.rotate(half * 0.22 * out(s)); x.fillStyle = '#2b1d18'; x.fillRect(-13, half < 0 ? -20 : 0, 26, 20); x.fillStyle = half < 0 ? ['#8fb3d3', '#e39a86', '#c79bd6'][i] : '#f1e3c6'; x.fillRect(-11, half < 0 ? -18 : 0, 22, 18); x.restore(); }
        if (s) for (let j = -1; j < 2; j++) line(cx + j * 7, cy - gap, cx + j * 7 + 3 * Math.sin(k.tick + j), cy + gap, '#ff4a30', 2); spray(cx, cy, s, 9, 30, ['#ff4a30', '#ffc2b4', '#f1e3c6']); }
      if (q < 0.5 && go > 0) for (let j = 0; j < 3; j++) { const sx = W * 0.62, y0 = 8 + j * 12; line(sx, y0, mix(sx, 6, go), y0 + 26 * go, j === 1 ? '#fff' : '#ff8b70', 3 * (1 - q)); }
      spr(o.art, W * 0.78 - 26 * go + 14 * out(q), ground, 4, { flip: true, rot: 0.1 - 0.4 * go * (1 - q) });
    },
  });

  // Painted once and reused every frame.
  const saved = {};
  function rays(c) { if (saved['r' + c]) return saved['r' + c]; const k = document.createElement('canvas'), N = 900; k.width = k.height = N; const x = k.getContext('2d'), q = x.createRadialGradient(N / 2, N / 2, 0, N / 2, N / 2, N / 2); q.addColorStop(0, 'rgba(' + c + ',.42)'); q.addColorStop(1, 'rgba(' + c + ',.03)'); x.fillStyle = q; x.translate(N / 2, N / 2); for (let i = 0; i < 16; i++) { const t = i * 6.2832 / 16, w = 0.09 + (i * 7 % 5) * 0.018; x.beginPath(); x.moveTo(0, 0); x.lineTo(Math.cos(t - w) * N, Math.sin(t - w) * N); x.lineTo(Math.cos(t + w) * N, Math.sin(t + w) * N); x.fill(); } return (saved['r' + c] = k); }
  function streak(c) { if (saved['s' + c]) return saved['s' + c]; const k = document.createElement('canvas'); k.width = 256; k.height = 4; const x = k.getContext('2d'), q = x.createLinearGradient(0, 0, 256, 0); q.addColorStop(0, 'rgba(' + c + ',0)'); q.addColorStop(1, 'rgba(' + c + ',.45)'); x.fillStyle = q; x.fillRect(0, 0, 256, 4); return (saved['s' + c] = k); }
  function backdrop(x, W, H, o, tick) {
    const V = o.villain, burst = o.ult || (V && o.big), [a, b] = V ? (o.ink ? (o.angry ? ['#d9d8d0', '#ffffff'] : ['#050507', '#45444a']) : o.angry ? ['#2a0509', '#b3231a'] : ['#150e1c', '#5d4a63']) : o.ult ? ['#1f0d08', '#b06a14'] : BG[o.hero].map((c, i) => (i ? c : c)), cx = V ? W * 0.74 : W * 0.3, cy = H * 0.52;
    let q = x.createRadialGradient(cx, cy, 0, cx, cy, W * 0.78); q.addColorStop(0, b); q.addColorStop(1, a); x.fillStyle = q; x.fillRect(-10, -10, W + 20, H + 20); x.save(); if (!(o.ink && o.angry)) x.globalCompositeOperation = 'lighter';
    const tint = o.ink ? (o.angry ? '60,60,64' : '255,255,255') : V ? '255,95,65' : burst ? '255,196,80' : '255,255,255';
    if (burst) { x.translate(V ? cx : W / 2, H / 2); x.rotate(tick * (V ? -0.01 : 0.01)); x.drawImage(rays(tint), -W * 1.15, -W * 1.15, W * 2.3, W * 2.3); }
    else { const st = streak(tint); for (let i = 0; i < 20; i++) { const l = 34 + (i * 29) % 80, sp = 4 + (i * 7) % 6, y = (i * 23.7) % H, px = (tick * sp + i * 53) % (W + l * 2); x.save(); if (V) x.translate(px - l, y); else { x.translate(W + l * 2 - px, y); x.scale(-1, 1); } x.drawImage(st, 0, 0, l, 0.9 + (i % 4) * 0.6); x.restore(); } }
    x.restore(); q = x.createLinearGradient(0, H - 20, 0, H); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(0,0,0,.5)'); x.fillStyle = q; x.fillRect(-10, H - 20, W + 20, 30);
    const rim = V ? ['#ffb39c', '#d8351f', '#6e0d10'] : o.ult || o.rank === 3 ? ['#fff6c8', '#f2b52e', '#8a5208'] : o.rank === 2 ? ['#ffffff', '#b3c7d5', '#526678'] : ['#fff3dc', '#cbb083', '#735434'];
    for (const [y0, y1] of [[7.6, 0.6], [H - 0.6, H - 7.6]]) { q = x.createLinearGradient(0, 0, W, 0); rim.forEach((c, i) => q.addColorStop(i * 0.25, c)); q.addColorStop(0.75, rim[1]); q.addColorStop(1, rim[0]); x.strokeStyle = '#12060d'; x.lineWidth = 4.4; x.beginPath(); x.moveTo(-4, y0); x.lineTo(W + 4, y1); x.stroke(); x.strokeStyle = q; x.lineWidth = 2.5; x.stroke(); }
  }

  function play(host, o) {
    if (o.villain && g.Living && g.Living.foeShots[o.art] && !g.Living.foeShots[o.art][o.move]) return Promise.resolve(); // this move is acted out in the room
    if (o.ult && !o.villain && g.Ultimate && g.Ultimate.can(o.move, o.hero)) return g.Ultimate.play(host, o);
    if (g.Cut3D && g.Cut3D.ready(o)) return g.Cut3D.play(host, o);
    if (!g.DOLLS.WHO[o.villain ? o.art : o.hero]) return Promise.resolve(); // no painted version to fall back on // this hero has 3D renders
    return new Promise((done) => {
      const el = document.createElement('div'), c = document.createElement('canvas'), label = document.createElement('p');
      el.className = 'cutin' + (o.ult || o.big ? ' big' : '') + (o.villain ? ' vs' : ''); label.textContent = o.name; el.append(c, label); host.append(el);
      const W = el.clientWidth / PX, H = el.clientHeight / PX; c.width = Math.round(W * FINE); c.height = Math.round(H * FINE); c.style.width = '100%'; c.style.height = '100%';
      const x = c.getContext('2d'), ms = (o.calm ? 650 : o.ult ? 1700 : o.big ? 1450 : o.villain ? 1150 : 950 + o.rank * 60) * o.speed; let t0 = 0, over = false, hit = false, frames = 0, last = 0;
      const end = () => { if (over) return; over = true; if (frames > 12 && (last - t0) / frames > 30 && FINE > 2) FINE = Math.max(2, FINE * 0.75); clearTimeout(late); el.remove(); done(); };
      const late = setTimeout(end, ms + 700); // in case the page is hidden and frames stop
      el.onclick = (e) => { e.stopPropagation(); end(); }; // tap to skip
      const frame = (now) => {
        if (over) return; t0 = t0 || now; frames++; last = now; const t = (now - t0) / ms; if (t >= 1) return end();
        const tick = o.calm ? 0 : Math.floor((now - t0) / 33), p = o.calm ? 0.62 : seg(t, 0.08, 0.93);
        x.setTransform(FINE, 0, 0, FINE, 0, 0); x.globalAlpha = 1;
        backdrop(x, W, H, o, tick); stage(x, W, H, o, tick)(p);
        if (!o.calm) el.style.transform = 'translateX(' + (o.villain ? -1 : 1) * (t < 0.08 ? -100 * (1 - out(t / 0.08)) : t > 0.93 ? 100 * inn((t - 0.93) / 0.07) : 0) + '%)';
        if (!hit && p > 0.5) { hit = true; o.sound({ heart: 'heal', wall: 'shield', guard: 'shield', fray: 'down' }[o.move] || 'slam'); }
        requestAnimationFrame(frame);
      };
      o.sound('whoosh'); requestAnimationFrame(frame);
    });
  }
  g.Cutin = { get FINE() { return FINE; }, play, stage, backdrop, get on() { return on; }, toggle() { on = !on; try { localStorage.setItem('mender.cutins', on ? 'on' : 'off'); } catch (e) {} return on; } };
})(window);
