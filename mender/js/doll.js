// The people of the game, built from simple shapes so each one can be posed. js/hd.js paints them.
// Units: a character stands on y = 46, centred on x = 24, inside a 96 by 76 box that leaves room for weapons.
(function (g) {
  const BX = -27, BY = -18, BW = 96, BH = 76;

  // ---------- people ----------
  // Arm angles: 0 hangs down, 90 points forward (right), 180 up, -90 back. Weapon angle: 0 points up, 90 forward.
  const POSES = {
    idle: { near: -14, far: 24, wpn: -34, hold: [62, 4], lean: 0, bob: 0 },
    idle2: { near: -18, far: 20, wpn: -37, hold: [58, 5], lean: 0, bob: 1 },
    blink: { near: -14, far: 24, wpn: -34, hold: [62, 4], lean: 0, bob: 0, eyes: 'blink' },
    wind: { near: -128, far: 50, wpn: -58, hold: [24, -24], lean: -11, bob: 0, eyes: 'mad', step: 2 },
    strike: { near: 92, far: -40, wpn: 92, hold: [104, 34], lean: 13, bob: 2, eyes: 'mad', mouth: 'yell', step: 5 },
    cast: { near: -164, far: 60, wpn: 2, hold: [138, 6], lean: -4, bob: -1, eyes: 'open', mouth: 'yell', step: 2 },
    guard: { near: -34, far: 86, wpn: -46, hold: [70, -4], lean: 5, bob: 2, eyes: 'mad', step: 4 },
    hurt: { near: -64, far: -30, wpn: -88, hold: [30, -30], lean: -15, bob: 1, eyes: 'shut', mouth: 'ow', step: 1 },
    happy: { near: -166, far: 26, wpn: 6, hold: [128, 4], lean: 0, bob: 0, eyes: 'glad', mouth: 'smile' },
  };
  function person(c, s, p) {
    const step = p.step || 0, skin = s.skin || '#f2b98f', W = s.wide || 0;
    if (s.behind) { c.save(); c.at(24, 40 + p.bob * 0.5, p.lean); c.at(-24, -40); s.behind(c, p); c.restore(); }
    if (!s.noLegs) { // far leg, then near leg
      c.cap(28 + W * 0.4, 38, 29 + step + W * 0.6, 44, 5.4, s.legs || '#4c3a4a'); c.ell(30.5 + step + W * 0.6, 44.8, 4.2, 2.6, s.boots || '#5a3826');
      c.cap(20 - W * 0.4, 38, 19 - step - W * 0.6, 44, 5.6, s.legs || '#4c3a4a'); c.ell(20 - step - W * 0.6, 45, 4.4, 2.7, s.boots || '#5a3826');
    }
    c.save(); c.at(24, 40, p.lean); c.at(-24, -40 + p.bob);
    const arm = (sx, sy, a, col, hand) => { const k = a * Math.PI / 180, L = s.reach || 9.5, hx = sx + Math.sin(k) * L, hy = sy + Math.cos(k) * L; c.cap(sx, sy, hx, hy, 5.6 + W * 0.25, col, { w2: 4.8 }); return [hx, hy, () => c.ell(hx, hy, 2.9, 2.9, hand || skin)]; };
    const [fx, fy, fh] = arm(31 + W * 0.7, 30, s.hold ? p.hold[0] : p.far, s.sleeveFar || s.sleeve); if (s.hold) { c.save(); c.at(fx, fy, p.hold[1]); s.hold(c, p, p.hold[1]); c.restore(); fh(); } else if (s.farItem) { c.save(); c.at(fx, fy, 0); s.farItem(c, p); c.restore(); } else fh();
    if (s.torso) s.torso(c, p);
    c.save(); c.at(25, 26, -p.lean * 0.5); c.at(-25, -26); s.head(c, p, skin); c.restore();
    const [nx, ny, nh] = arm(17 - W * 0.7, 30, p.near, s.sleeve); if (s.item) { c.save(); c.at(nx, ny, p.wpn); s.item(c, p); c.restore(); } nh(); if (s.shoulder) s.shoulder(c, p);
    c.restore();
  }
  const face = (c, p, o = {}) => c.face(p, o);
  const WHO = {};

  WHO.odo = (c, p) => person(c, {
    wide: 5, legs: '#4a5568', boots: '#5b3b2a', sleeve: '#8fa3b8', reach: 9,
    behind(c) { c.poly([[12, 28], [36, 28], [38, 43], [10, 43]], '#35567d'); },
    torso(c) { c.poly([[13, 27], [36, 27], [38, 41], [11, 41]], '#8597ab'); c.poly([[17, 27], [32, 27], [33, 43], [16, 43]], '#4d80b5'); c.dot(23, 31, 3, 9, '#e8d9b0'); c.dot(20.5, 34, 8, 2.6, '#e8d9b0'); c.box(12, 37.5, 25, 3, '#6b4229'); c.box(22, 37, 5, 4, '#e2b54a'); },
    head(c, p, skin) {
      c.ell(25, 18, 11.5, 10, skin); c.poly([[13, 19], [17, 21], [24, 21.5], [36.5, 19], [37.5, 25], [33, 32], [27, 36], [20, 33], [14, 27]], '#b5622f'); c.poly([[19, 26], [24, 24], [30, 24.5], [33, 27], [27, 33]], '#cf7a3c', { soft: true }); c.strands([[16, 23, 17, 28, 22, 32], [20, 25, 21, 30, 25, 34.5], [27, 27, 27, 31, 27, 35], [33, 24, 33, 29, 29, 33.5], [36, 22, 36, 26, 32.5, 31]], '#7c3513', 1.1); c.strands([[18, 24, 19, 29, 23, 32.5], [30, 25, 31, 29, 28, 33]], '#ffb574', 1.2);
      c.ell(27.5, 20.6, 2.8, 2.2, '#e39a72'); face(c, p, { y: -2.4, brow: '#8a4522', cheek: false, mouth: false, iris: '#3f6fa3' }); c.cap(21, 23.8, 27, 22.6, 2.2, '#cf7a3c', { w2: 1.6 }); c.cap(34, 23.6, 28, 22.6, 2.2, '#cf7a3c', { w2: 1.6 }); if (p.mouth === 'yell') c.ell(27.6, 26, 2.6, 2, '#6a1c28', { flat: true, soft: true });
      c.cap(13, 9, 6, 2.5, 5, '#efe0bd', { w2: 1.4 }); c.cap(37, 9, 44, 2.5, 5, '#efe0bd', { w2: 1.4 });
      c.poly([[12.5, 14], [13.5, 7], [19, 2.5], [25, 1.5], [31, 2.5], [36.5, 7], [37.5, 14]], '#9db0c4'); c.box(12, 11.6, 26, 3.4, '#6f8299'); c.box(23.2, 1.6, 3.6, 13, '#c9d6e2'); c.dot(14.5, 12.8, 1.3, 1.3, '#dbe6f0'); c.dot(19, 12.8, 1.3, 1.3, '#dbe6f0'); c.dot(30, 12.8, 1.3, 1.3, '#dbe6f0'); c.dot(34.5, 12.8, 1.3, 1.3, '#dbe6f0');
    },
    farItem(c, p) { const w = p.far > 70 ? 11.5 : 8.5; c.ell(1, 0, w, 11.5, '#6f8299'); c.ell(1, 0, w - 2, 9.4, '#4d80b5'); c.ell(1, 0, 3, 3.6, '#e2b54a'); },
    item(c) { c.cap(0, 7, 0, -17, 2.8, '#7a4b2c'); c.box(-8.5, -24, 17, 9.5, '#8b9bb0'); c.box(-8.5, -24, 3, 9.5, '#c3d0dc'); c.box(5.5, -24, 3, 9.5, '#66778c'); c.box(-2, -25, 4, 11.5, '#e2b54a'); },
    shoulder(c) { c.ell(13.8, 29, 5.6, 4.6, '#a9bacb'); },
  }, p);

  WHO.wren = (c, p) => person(c, {
    legs: '#5b3550', boots: '#8a4a30', sleeve: '#f0e2c8',
    behind(c, p) { const s = p.lean * 0.3; c.poly([[14, 9], [8, 16], [6 - s, 27], [9 - s, 34], [14, 33], [17, 24]], '#c45f2b'); c.poly([[14, 26], [10, 27], [2 - s * 1.5, 31], [0 - s * 2, 37], [6, 34], [14, 30]], '#c7382c'); },
    torso(c) { c.poly([[18, 27], [30, 27], [34.5, 41], [13.5, 41]], '#b83a3a'); c.poly([[20.5, 29], [28.5, 29], [30.5, 40], [19, 40]], '#f3e6cc'); c.dot(21, 35, 8.5, 1, '#c98a5a'); c.dot(23, 37, 1.2, 1.2, '#c7382c'); c.dot(26, 37, 1.2, 1.2, '#4d80b5'); c.poly([[16.5, 25], [32, 25], [32.5, 29], [25, 31], [16, 29]], '#d9432f'); },
    head(c, p, skin) {
      c.ell(12.5, 8.5, 6, 5.6, '#d9743a'); c.ell(12.8, 8, 2.2, 1.8, '#f0a060', { soft: true }); c.cap(7, 3, 19, 13, 1.3, '#d7e0e8', { flat: true });
      c.ell(25, 17, 10.8, 10.4, skin); face(c, p, { iris: '#4f8a4a', brow: '#a04e22' });
      c.poly([[13.5, 20], [13, 12], [17, 5.5], [25, 3.6], [33, 5.6], [37, 12], [36.8, 18], [34.5, 13.5], [31, 11], [26, 13.5], [21, 11.5], [17.5, 15], [17, 23], [15, 25]], '#d9743a', { round: 0.8 }); c.poly([[18, 8], [24, 5.4], [30, 6.4], [27, 9], [21, 9.6]], '#f0a060', { soft: true });
      c.strands([[25, 3.8, 18, 6, 15.5, 18], [26, 4, 22, 8, 21, 12], [27, 4, 28, 8, 26.5, 13], [28, 4, 32, 7, 32, 12], [30, 4.8, 35, 9, 35.6, 16]], '#8f3f16', 1.1); c.strands([[24, 5, 19, 8, 18.5, 13], [27, 5, 30, 8, 30.5, 11], [22, 5.6, 16, 9, 15, 15]], '#ffc58a', 1.3); c.strands([[9, 5, 13, 6, 17, 11], [8, 9, 11, 11, 15, 13]], '#8f3f16', 0.9);
    },
    item(c) { c.cap(0, 9, 0, -27, 2.4, '#cfdbe6', { w2: 0.8 }); c.ring(0, 9.5, 2.4, 1.5, '#cfdbe6'); c.cap(0, 11, -5, 14, 1.2, '#e23a28', { flat: true }); c.cap(-5, 14, -10, 11, 1.2, '#e23a28', { flat: true }); c.cap(-10, 11, -14, 15, 1.2, '#e23a28', { flat: true }); },
  }, p);

  WHO.moth = (c, p) => person(c, {
    noLegs: true, sleeve: '#7d4397', skin: '#eab592', reach: 10,
    behind(c) { c.ell(24, 44, 12, 3, '#3d1f4d'); },
    torso(c) { c.poly([[17, 26], [32, 26], [38, 45.5], [10, 45.5]], '#7d4397'); c.poly([[22.5, 28], [28, 28], [31, 45.5], [20, 45.5]], '#5a2d70', { soft: true }); c.dot(11, 43, 26.5, 1.6, '#e9b23c'); c.dot(14, 36, 1.5, 1.5, '#e9b23c'); c.dot(33, 38, 1.5, 1.5, '#e9b23c'); c.dot(16, 40, 1.3, 1.3, '#e9b23c'); },
    head(c, p, skin) {
      c.ell(25, 18, 10.4, 9.4, skin); face(c, p, { y: -1.2, brow: '#f4f1ea', cheek: true, mouth: false, iris: '#8a5a20', blush: '#e08f74' }); c.ell(28.5, 21.8, 2.4, 2, '#dc9576');
      c.poly([[15, 21], [20, 23.5], [27, 24], [35.5, 21.5], [35, 28], [31, 34], [26, 40], [21, 34], [16, 28]], '#e9e6dd'); c.poly([[21, 27], [26, 25.5], [30, 27], [27, 36]], '#ffffff', { soft: true }); c.strands([[17, 25, 18, 31, 23, 36], [21, 26, 22, 32, 25, 38], [30, 26, 30, 32, 27, 38], [33.5, 25, 33, 30, 30, 35]], '#a9a3b4', 1); c.cap(22, 24, 27.5, 23.4, 2, '#ffffff', { w2: 1.4 }); c.cap(34, 24, 29, 23.4, 2, '#ffffff', { w2: 1.4 }); if (p.mouth === 'yell') c.ell(28, 26.5, 2.2, 1.7, '#6a1c28', { flat: true, soft: true });
      c.poly([[14, 12], [19, 3], [22, -5], [18, -10], [13, -9], [20, -13], [28, -8], [32, 2], [36, 12]], '#6b3685'); c.poly([[22, -6], [27, -5], [30, 3], [26, 6]], '#8f55aa', { soft: true }); c.ell(25, 12, 15.5, 3.6, '#7d4397'); c.box(16, 8, 18.5, 3, '#e9b23c'); c.dot(24, 7.6, 3.6, 3.8, '#fff0b8');
    },
    hold(c, p, tilt) { c.cap(0, 16, 0, -16, 2.4, '#6b4229'); c.cap(0, -16, 5, -19, 2, '#6b4229'); c.save(); c.at(6, -18, -tilt); c.glow(0, 6.5, 13, '#ffc85a'); c.box(-4, 1, 8, 2, '#4b3a34'); c.box(-3.5, 3, 7, 7, '#ffe9a0', { flat: true }); c.dot(-1.3, 4.5, 2.6, 4.5, '#ff9a2e'); c.box(-4, 10, 8, 2, '#4b3a34'); c.restore(); },
  }, p);

  WHO.pell = (c, p) => person(c, {
    wide: 1, legs: '#6c7789', boots: '#8696a8', sleeve: '#93a3b5',
    behind(c, p) { const s = p.lean * 0.4; c.poly([[16, 27], [32, 27], [33 - s, 43], [22 - s, 46], [9 - s * 1.5, 42]], '#b5791c'); },
    torso(c) { c.poly([[16, 27], [32, 27], [33.5, 41], [14.5, 41]], '#9aaabc'); c.poly([[19, 27], [30, 27], [31, 42], [18, 42]], '#d59a2a'); c.poly([[24.5, 30], [28, 33], [24.5, 38], [21, 33]], '#fff0c0'); c.box(15, 37, 18, 2.4, '#6b4229'); },
    head(c, p, skin) {
      c.ell(25, 17.5, 10.6, 10, skin); face(c, p, { iris: '#7a5030', brow: '#5a3420' });
      c.poly([[14, 19], [13, 11], [16, 5], [21, 3], [23, 0.5], [27, 3], [33, 4], [37, 9.5], [37, 17], [34.5, 12.5], [30, 13.5], [27, 10.5], [22, 14], [18.5, 12], [17.5, 18], [16, 22]], '#7b4a2a', { round: 0.8 }); c.poly([[18, 8], [23, 5], [30, 6.5], [26, 9], [20, 10.5]], '#a86c3e', { soft: true }); c.strands([[23, 2, 16, 6, 16, 17], [24, 2, 20, 8, 19, 12], [25, 2, 25, 7, 23.5, 13], [27, 3, 30, 7, 30, 13], [30, 3.6, 35, 8, 35.4, 14]], '#43220f', 1.1); c.strands([[22, 3.6, 18, 7, 17.6, 11], [26, 4, 28, 7, 27.4, 10.4], [31, 5, 34, 8, 34, 11]], '#d9a066', 1.2); c.dot(20, 23.5, 4, 1, '#d08060');
    },
    item(c) { c.poly([[-2.3, -4], [-2.3, -23], [0, -28], [2.3, -23], [2.3, -4]], '#d3dee8', { sx: 6 }); c.dot(-0.5, -23, 1, 18, '#ffffff'); c.box(-6, -4.5, 12, 2.6, '#e2b54a'); c.cap(0, -2, 0, 4, 2.6, '#6b4229'); c.ell(0, 5.5, 2, 2, '#e2b54a'); },
    shoulder(c) { c.ell(16, 28.6, 5, 4.2, '#b4c2d0'); c.dot(12.5, 27.5, 5, 1, '#e4ecf3'); },
  }, p);

  const RED = { keep: true, flat: true, soft: true };
  WHO.quill = (c, p, blank) => person(c, {
    legs: '#ffffff', boots: '#222222', sleeve: '#ffffff', skin: '#ffffff',
    behind(c, p) { const s = p.lean * 0.3; c.poly([[15, 26], [9, 28], [1 - s, 33], [-2 - s * 2, 40], [6, 36], [15, 31]], '#222222'); },
    torso(c) { c.poly([[18, 27], [31, 27], [33, 41], [15.5, 41]], '#ffffff'); c.dot(20, 32, 9, 1, '#222222'); c.dot(20, 35, 10, 1, '#222222'); c.dot(19, 38, 7, 1, '#222222'); c.poly([[16.5, 25], [32, 25], [32.5, 29], [25, 30.5], [16, 29]], '#222222'); },
    head(c, p) {
      c.ell(25, 17, 10.8, 10.4, '#ffffff'); if (!blank) { face(c, p, { color: '#111111', iris: '#111111', cheek: false }); c.cap(33, 21, 35.5, 23.5, 1, '#e23a28', RED); c.cap(35.5, 21, 33, 23.5, 1, '#e23a28', RED); c.cap(18.5, 22, 21, 24.5, 1, '#e23a28', RED); c.cap(21, 22, 18.5, 24.5, 1, '#e23a28', RED); }
      c.poly([[13.5, 19], [12.5, 11], [15, 6], [12, 2], [19, 3.5], [21, -1], [25, 2.5], [31, -1], [31.5, 3.5], [38, 4], [36, 9], [38, 16], [34, 12], [31, 14.5], [27, 11], [23, 14.5], [19, 11.5], [17, 18], [15, 22]], '#1a1a1a', { round: 0.5 }); c.strands([[22, 2, 16, 6, 15, 15], [24, 3, 21, 8, 20, 11], [26, 3.4, 27, 7, 25, 12], [30, 2, 32, 7, 31.4, 13], [34, 5, 36, 8, 36, 13]], '#8d8c99', 0.9);
    },
    item(c) { c.cap(0, 8, 0, -8, 1.6, '#1a1a1a'); c.poly([[0, -6], [-5, -11], [-6, -19], [-2, -28], [3, -31], [5, -22], [4, -12]], '#ffffff'); c.cap(0, -6, 1, -27, 1.1, '#1a1a1a', { flat: true, soft: true }); for (const y of [-12, -16, -20]) c.cap(-5, y, 0, y + 3, 0.9, '#1a1a1a', { flat: true, soft: true }); },
  }, p);
  WHO.quill0 = (c, p) => WHO.quill(c, p, true);

  g.DOLLS = { BLINKS: ['odo', 'wren', 'moth', 'pell', 'quill', 'squire'], WHO, POSES, person, face, RED, BX, BY, BW, BH };
})(window);
