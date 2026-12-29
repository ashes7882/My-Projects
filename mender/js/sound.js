// Every sound in the game, made on the spot, so there are no audio files to license or download.
(function (g) {
  let ctx = null, on = true, main = null, C = null, out = null, room = null, wave = {}; // C, out, room: where the sound being written right now goes
  try { on = localStorage.getItem('mender.sound') !== 'off'; } catch (e) {}
  const R = (a, b) => a + Math.random() * (b - a);

  // ---------- the instrument ----------
  // Loudness is held in check at the end of the line, so that a storm of sounds cannot crackle a phone's speaker.
  function desk(c) {
    const squeeze = c.createDynamicsCompressor(), loud = c.createGain(), hall = c.createConvolver(), wet = c.createGain(), n = Math.ceil(c.sampleRate * 1.9), tail = c.createBuffer(2, n, c.sampleRate);
    for (let k = 0; k < 2; k++) { const d = tail.getChannelData(k); let low = 0; for (let i = 0; i < n; i++) { const u = i / n; low += ((Math.random() * 2 - 1) - low) * (0.75 - 0.55 * u); d[i] = low * (1 - u) ** 3.2 * (i < c.sampleRate * 0.012 ? i / (c.sampleRate * 0.012) : 1); } } // a stone street at night
    squeeze.threshold.value = -16; squeeze.knee.value = 12; squeeze.ratio.value = 7; squeeze.attack.value = 0.002; squeeze.release.value = 0.16; loud.gain.value = 0.95; hall.buffer = tail; wet.gain.value = 0.34;
    const fx = c.createGain(), talk = c.createGain(), near = c.createGain(); fx.connect(squeeze); hall.connect(wet).connect(fx); talk.gain.value = 1.15; talk.connect(loud); near.gain.value = 0.10; talk.connect(near).connect(hall); // voices go past the squeeze, and the noises make room for them
    const cap = c.createDynamicsCompressor(); cap.threshold.value = -5; cap.knee.value = 4; cap.ratio.value = 20; cap.attack.value = 0.001; cap.release.value = 0.09; loud.gain.value = 0.82; // and nothing ever goes over the top
    squeeze.connect(loud).connect(cap).connect(c.destination); return { dry: fx, hall, talk, fx };
  }
  function noise(kind) { // two seconds of each, made once
    const key = kind + C.sampleRate; if (wave[key]) return wave[key]; const n = C.sampleRate * 2, b = C.createBuffer(1, n, C.sampleRate), d = b.getChannelData(0); let a = 0; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; if (kind === 'low') { a = (a + 0.02 * w) / 1.02; d[i] = a * 3.4; } else d[i] = w; } return (wave[key] = b);
  }
  const gate = (at, len, vol, rise = 0.004, hold = 0) => { const a = C.createGain(), t = at; a.gain.setValueAtTime(0.0001, t); a.gain.exponentialRampToValueAtTime(Math.max(0.0002, vol), t + Math.min(rise, len * 0.9)); if (hold) a.gain.setValueAtTime(vol, t + Math.min(rise + hold, len * 0.95)); a.gain.exponentialRampToValueAtTime(0.0001, t + len); return a; };
  const send = (node, far) => { node.connect(out); if (far) { const s = C.createGain(); s.gain.value = far; node.connect(s).connect(room); } };
  // A note: pitch (and where it slides to), length, loudness. o.type, o.rise, o.hold, o.far (how much echo), o.fm: [ratio, depth] for metal and glass.
  function note(at, f, to, len, vol, o = {}) {
    const t = C.now9 + at, s = C.createOscillator(), a = gate(t, len, vol, o.rise, o.hold); s.type = o.type || 'sine'; s.frequency.setValueAtTime(f, t); if (to && to !== f) s.frequency.exponentialRampToValueAtTime(Math.max(12, to), t + len * (o.slide || 1));
    if (o.fm) { const m = C.createOscillator(), k = C.createGain(); m.frequency.setValueAtTime(f * o.fm[0], t); k.gain.setValueAtTime(f * o.fm[1], t); k.gain.exponentialRampToValueAtTime(Math.max(0.01, f * o.fm[1] * 0.04), t + len * 0.7); m.connect(k).connect(s.frequency); m.start(t); m.stop(t + len); }
    if (o.shake) { const m = C.createOscillator(), k = C.createGain(); m.frequency.value = o.shake[0]; k.gain.value = f * o.shake[1]; m.connect(k).connect(s.frequency); m.start(t); m.stop(t + len); }
    s.connect(a); send(a, o.far); s.start(t); s.stop(t + len + 0.02);
  }
  // A rush of air: noise through a filter that moves from f to `to`. o.q: how narrow, o.kind: 'low' for rumble, o.pass: lowpass, highpass or bandpass.
  function air(at, f, to, len, vol, o = {}) {
    const t = C.now9 + at, s = C.createBufferSource(), q = C.createBiquadFilter(), a = gate(t, len, vol, o.rise === undefined ? len * 0.35 : o.rise, o.hold); s.buffer = noise(o.kind || 'white'); s.loop = true; q.type = o.pass || 'bandpass'; q.Q.value = o.q === undefined ? 1.2 : o.q; q.frequency.setValueAtTime(f, t); q.frequency.exponentialRampToValueAtTime(Math.max(20, to), t + len); s.connect(q).connect(a); send(a, o.far); s.start(t, Math.random() * 1.4); s.stop(t + len + 0.02);
  }

  // ---------- the materials ----------
  const thump = (at, vol = 0.5, f = 120, len = 0.34) => { note(at, f, f * 0.28, len, vol, { rise: 0.002 }); air(at, 900, 120, len * 0.5, vol * 0.5, { pass: 'lowpass', rise: 0.002, q: 0.7 }); };
  const boom = (at, vol = 0.7, len = 1.5) => { note(at, 82, 26, len, vol, { rise: 0.004, far: 0.3 }); note(at, 164, 34, len * 0.45, vol * 0.4, { type: 'triangle', rise: 0.002 }); air(at, 1600, 60, len * 0.8, vol * 0.9, { kind: 'low', pass: 'lowpass', rise: 0.004, far: 0.5 }); };
  const swish = (at, vol = 0.16, len = 0.24, f = 700, to = 3200) => air(at, f, to, len, vol, { q: 0.9 });
  const clink = (at, vol = 0.10, f = R(2600, 3400), len = 0.28) => note(at, f, f, len, vol, { fm: [2.76, 1.1], far: 0.25 }); // glass on glass
  const coin = (at, vol = 0.09, f = R(3300, 4700)) => { note(at, f, f * 0.995, 0.34, vol, { fm: [1.51, 1.6], far: 0.15 }); note(at + 0.004, f * 1.43, f * 1.42, 0.22, vol * 0.5, { fm: [2.2, 0.8] }); };
  const smash = (at, vol = 0.3, n = 12) => { air(at, 5200, 2600, 0.22, vol, { pass: 'highpass', rise: 0.001, far: 0.3 }); for (let i = 0; i < n; i++) clink(at + 0.01 + R(0, 0.32) ** 1.3, vol * R(0.12, 0.34), R(2200, 6800), R(0.08, 0.26)); };
  const crackle = (at, len, vol = 0.12, thick = 34) => { for (let i = 0, n = Math.round(len * thick); i < n; i++) { const t = at + R(0, len); air(t, R(2400, 7600), R(1400, 5200), R(0.008, 0.035), vol * R(0.4, 1.4), { q: R(0.7, 3), rise: 0.0008 }); } };
  const buzz = (at, len, vol = 0.10, f = 58, to = f) => { note(at, f, to, len, vol, { type: 'sawtooth', rise: 0.02, hold: len * 0.7, shake: [31, 0.10] }); note(at, f * 2.02, to * 2.02, len, vol * 0.6, { type: 'square', rise: 0.02, hold: len * 0.7, shake: [47, 0.07] }); air(at, 3200, 4600, len, vol * 0.7, { q: 0.6, rise: 0.02, hold: len * 0.7 }); }; // a wire with too much in it
  const strike = (at, vol = 0.6, near = 1) => { air(at, 7800, 700, 0.10, vol * 0.95, { pass: 'highpass', rise: 0.0008, q: 0.4, far: 0.4 }); air(at + 0.012, 3600, 260, 0.36, vol * 0.8, { q: 0.5, rise: 0.001, far: 0.4 }); note(at, 1900, 70, 0.16, vol * 0.4, { type: 'sawtooth', rise: 0.001 }); crackle(at + 0.05, 0.4, vol * 0.24, 46); if (near) thump(at, vol * 0.8, 96, 0.5); };
  const rumble = (at, len = 2, vol = 0.5) => { for (let i = 0; i < 5; i++) { const t = at + (i / 5) * len * 0.7 + R(0, 0.12); air(t, R(160, 320), R(48, 80), len * R(0.35, 0.6), vol * R(0.5, 1) * (1 - i * 0.13), { kind: 'low', pass: 'lowpass', rise: 0.05, far: 0.5 }); } };
  const crack = (at, vol = 0.34) => { for (let i = 0; i < 6; i++) { const t = at + (i ? R(0, 0.13) : 0); air(t, R(1500, 4600), R(700, 1900), R(0.02, 0.06), vol * (i ? R(0.3, 0.8) : 1), { q: R(3, 9), rise: 0.0006, far: 0.25 }); } note(at, 420, 90, 0.12, vol * 0.6, { type: 'triangle', rise: 0.001 }); }; // ice giving way
  const frost = (at, len, vol = 0.05, n = 16) => { for (let i = 0; i < n; i++) { const f = [2093, 2349, 2794, 3136, 3520, 4186, 4699][Math.floor(R(0, 7))] * (Math.random() < 0.3 ? 2 : 1); note(at + R(0, len), f, f, R(0.3, 0.9), vol * R(0.35, 1), { rise: 0.003, far: 0.6 }); } };
  const wind = (at, len, vol = 0.2, f = 420, to = 900) => { air(at, f, to, len, vol, { q: 3.2, rise: len * 0.4, far: 0.3 }); air(at + len * 0.1, f * 1.9, to * 1.4, len * 0.9, vol * 0.5, { q: 5, rise: len * 0.5, far: 0.3 }); };
  const chord = (at, F, len, vol = 0.06, o = {}) => F.forEach((f, i) => { note(at + i * (o.roll || 0), f, f, len, vol, { type: o.type || 'triangle', rise: o.rise === undefined ? 0.02 : o.rise, hold: o.hold, far: 0.5 }); if (o.wide) note(at + i * (o.roll || 0), f * 1.006, f * 1.006, len, vol * 0.7, { type: o.type || 'triangle', rise: o.rise === undefined ? 0.02 : o.rise, hold: o.hold, far: 0.5 }); });
  const swell = (at, len, F, vol = 0.05) => chord(at, F, len * 1.12, vol, { type: 'sawtooth', rise: len * 0.9, wide: 1 }); // something coming
  const flutter = (at, len, vol = 0.03, n = 24) => { for (let i = 0; i < n; i++) { const f = R(1500, 3600), t = at + R(0, len); note(t, f, f * R(0.9, 1.15), R(0.05, 0.14), vol * R(0.4, 1), { shake: [R(24, 40), 0.03], rise: 0.01, far: 0.3 }); } }; // fireflies
  const growl = (at, len = 0.3, vol = 0.12, f = 150) => { note(at, f, f * 0.7, len, vol, { type: 'sawtooth', rise: 0.03, shake: [27, 0.18], hold: len * 0.4 }); air(at, 700, 420, len, vol * 0.6, { q: 2, rise: 0.03 }); };
  const claw = (at, vol = 0.22) => { air(at, 5200, 1300, 0.09, vol, { q: 1.6, rise: 0.002 }); note(at, 900, 260, 0.06, vol * 0.3, { type: 'triangle', rise: 0.001 }); };
  const coals = (at, len, vol = 0.06) => { for (let i = 0, n = Math.max(2, Math.round(len * 13)); i < n; i++) { const t = at + R(0, len); air(t, R(900, 3200), R(500, 1500), R(0.012, 0.05), vol * R(0.4, 1.6), { q: R(1.5, 5), rise: 0.001 }); } air(at, 240, 200, len, vol * 1.6, { kind: 'low', pass: 'lowpass', rise: len * 0.2, hold: len * 0.5 }); }; // a fire minding its own business
  const whoof = (at, vol = 0.3, len = 0.7) => { air(at, 220, 1500, len * 0.35, vol, { pass: 'lowpass', rise: len * 0.12, q: 0.8 }); air(at + len * 0.18, 1300, 160, len * 0.85, vol * 0.8, { pass: 'lowpass', rise: 0.03, far: 0.3 }); note(at, 74, 46, len * 0.8, vol * 0.5, { rise: 0.03 }); }; // and one that has just been fed
  const anvil = (at, vol = 0.4) => { note(at, 1244, 1240, 1.5, vol * 0.42, { fm: [1.41, 1.3], far: 0.5, rise: 0.001 }); note(at, 2217, 2210, 0.9, vol * 0.26, { fm: [2.09, 0.9], far: 0.4, rise: 0.001 }); note(at, 415, 412, 0.7, vol * 0.30, { type: 'triangle', rise: 0.001 }); air(at, 6200, 2400, 0.06, vol * 0.7, { pass: 'highpass', rise: 0.0006 }); thump(at, vol * 0.9, 110, 0.3); };
  const hush = (at, len = 0.5, vol = 0.12) => air(at, 1700, 700, len, vol, { q: 0.8, rise: len * 0.3 }); // somebody breathing out

  // ---------- what each move sounds like ----------
  // cut: the close-up. t(p) turns a moment in the picture (0 to 1) into seconds; k is how much shorter everything is when the game runs at double speed.
  // hit: the same move in the fight, landing at h seconds.
  const MOVES = {
    // Nim. A coat, a grin, and other people's money.
    needle: { cut(t, k) { hush(0, 0.18 * k, 0.05); coin(t(0.10), 0.06); swish(t(0.24), 0.22, 0.42 * k, 500, 4200); swish(t(0.38), 0.18, 0.2, 900, 5200); claw(t(0.45), 0.34); thump(t(0.46), 0.42, 150, 0.26); for (let i = 0; i < 9; i++) coin(t(0.48) + i * 0.055 * k + R(0, 0.02), 0.085 * (1 - i * 0.07)); coin(t(0.74), 0.10, 3951); }, hit(h) { swish(0.02, 0.18, Math.max(0.12, h * 0.8), 500, 3800); claw(h, 0.28); thump(h, 0.36, 160, 0.22); for (let i = 0; i < 6; i++) coin(h + 0.04 + i * 0.06, 0.07); swish(h + 0.24, 0.10, 0.34, 2600, 700); } },
    jar: { cut(t, k) { clink(t(0.03), 0.10, 2900); flutter(t(0.02), 0.6 * k, 0.03, 18); swish(t(0.22), 0.12, 0.34 * k, 400, 1500); swish(t(0.41), 0.30, 0.18, 700, 5600); smash(t(0.46), 0.34, 14); thump(t(0.46), 0.32, 130, 0.28); flutter(t(0.47), 1.0 * k, 0.05, 44); chord(t(0.48), [523, 784, 1175], 0.9 * k, 0.035); }, hit(h) { swish(Math.max(0, h - 0.32), 0.16, 0.3, 600, 2600); smash(h, 0.30, 12); thump(h, 0.26, 140, 0.24); flutter(h, 0.7, 0.045, 30); } },
    burst: { cut(t, k) {
      note(t(0.02), 65, 49, 1.0 * k, 0.20, { rise: 0.2 }); coin(t(0.10), 0.14, 3951); for (let i = 0; i < 30 && t(0.12) + i * 0.085 * k < t(0.25); i++) coin(t(0.12) + i * 0.085 * k, 0.05 * Math.min(1.2, 0.5 + i / 16), 3951 * (1 + (i % 2) * 0.12)); coin(t(0.265), 0.16, 4699); thump(t(0.265), 0.30, 200, 0.12); // up it goes, round and round, and she catches it
      swish(t(0.28), 0.20, 0.5 * k, 300, 2400); for (let i = 0; i < 9; i++) { clink(t(0.29 + i * 0.013), 0.09, 1568 * 1.122 ** i); flutter(t(0.29 + i * 0.013), 0.4 * k, 0.035, 4); } swell(t(0.28), t(0.43) - t(0.28), [131, 196, 262, 330, 392], 0.045); air(t(0.30), 300, 5200, t(0.43) - t(0.30), 0.22, { q: 0.8, rise: (t(0.43) - t(0.30)) * 0.9 });
      smash(t(0.455), 0.55, 18); boom(t(0.455), 0.95, 1.9); smash(t(0.50), 0.36, 10); chord(t(0.50), [262, 392, 523, 659, 784], 1.2 * k, 0.045, { wide: 1, hold: 0.4 * k }); flutter(t(0.48), 1.1 * k, 0.07, 34); for (let i = 0; i < 10; i++) coin(t(0.50) + R(0, 0.7 * k), 0.05 * R(0.4, 1)); buzz(t(0.52), t(0.73) - t(0.52), 0.035, 65, 131); // every light in the city, in one hand
      swell(t(0.69), t(0.80) - t(0.69), [196, 294, 392, 587], 0.05); swish(t(0.735), 0.34, t(0.806) - t(0.735), 260, 5200); boom(t(0.806), 1.0, 2.2); smash(t(0.806), 0.30, 14); chord(t(0.83), [523, 659, 784, 1047, 1319], 1.3 * k, 0.05, { wide: 1, roll: 0.03 * k }); clink(t(0.878), 0.13, 3136, 0.7); for (let i = 0; i < 12; i++) coin(t(0.83) + R(0, 0.7 * k), 0.06 * R(0.4, 1));
    }, hit(h) { flutter(0, h, 0.04, 34); air(0.05, 300, 3800, h, 0.16, { q: 0.8, rise: h * 0.9 }); smash(h, 0.42, 20); boom(h, 0.75, 1.4); flutter(h, 1.0, 0.05, 46); for (let i = 0; i < 9; i++) coin(h + R(0, 0.6), 0.05); } },

    // Soot. Mostly brave.
    pounce: { cut(t, k) { note(t(0.03), 720, 540, 0.22, 0.05, { shake: [9, 0.05], rise: 0.03 }); growl(t(0.16), 0.36 * k, 0.12, 170); swish(t(0.27), 0.22, 0.36 * k, 500, 3000); claw(t(0.455), 0.32); claw(t(0.48), 0.26); claw(t(0.505), 0.22); thump(t(0.46), 0.42, 170, 0.24); note(t(0.46), 1300, 300, 0.05, 0.18, { type: 'square', rise: 0.001 }); growl(t(0.54), 0.4 * k, 0.09, 190); }, hit(h) { growl(0.02, Math.max(0.14, h * 0.6), 0.08, 180); swish(h * 0.4, 0.16, h * 0.6, 600, 3000); claw(h, 0.28); claw(h + 0.06, 0.22); claw(h + 0.12, 0.18); thump(h, 0.34, 180, 0.2); } },
    light: { cut(t, k) { hush(t(0.02), 0.4 * k, 0.05); chord(t(0.12), [392, 494], 0.9 * k, 0.03, { rise: 0.3 * k }); chord(t(0.40), [523, 659, 784, 988], 1.6 * k, 0.055, { roll: 0.09 * k, wide: 1 }); note(t(0.42), 1568, 1568, 1.2 * k, 0.05, { fm: [2, 0.4], far: 0.6 }); flutter(t(0.44), 1.0 * k, 0.03, 26); note(t(0.41), 131, 131, 1.2 * k, 0.12, { rise: 0.05 }); }, hit(h) { chord(h - 0.12 > 0 ? h - 0.12 : 0, [523, 659, 784, 1047], 1.1, 0.05, { roll: 0.06, wide: 1 }); note(h, 1568, 1568, 0.8, 0.045, { fm: [2, 0.4], far: 0.6 }); flutter(h, 0.7, 0.028, 18); } },
    dawn: { cut(t, k) {
      hush(t(0.02), 0.4 * k, 0.06); for (let i = 0; i < 4; i++) { thump(t(0.10 + i * 0.045), 0.30, 62, 0.16); thump(t(0.10 + i * 0.045) + 0.14 * k, 0.20, 52, 0.18); } note(t(0.13), 1175, 880, 0.3 * k, 0.03, { shake: [7, 0.04], rise: 0.06 }); // a very small heart, in a very large dark
      swell(t(0.27), (t(0.43) - t(0.27)) * 0.88, [98, 147, 196, 294, 392], 0.05); air(t(0.28), 180, 2600, t(0.43) - t(0.28), 0.20, { q: 0.7, rise: (t(0.43) - t(0.28)) * 0.9 }); growl(t(0.36), 0.3 * k, 0.16, 74);
      boom(t(0.455), 0.9, 2.2); chord(t(0.455), [196, 294, 392, 494, 587, 784, 988], 1.9 * k, 0.05, { wide: 1, hold: 0.6 * k }); swish(t(0.645), 0.20, 0.5 * k, 400, 2600); air(t(0.66), 240, 3600, t(0.79) - t(0.66), 0.26, { q: 0.7, rise: (t(0.79) - t(0.66)) * 0.9 }); growl(t(0.66), 0.5 * k, 0.16, 110); boom(t(0.79), 0.6, 1.5); chord(t(0.815), [784, 988, 1175, 1568, 1976], 1.3 * k, 0.045, { roll: 0.08 * k }); note(t(0.46), 98, 98, 2.2 * k, 0.16, { type: 'triangle', rise: 0.02, hold: 0.8 * k }); flutter(t(0.52), 1.7 * k, 0.035, 40); growl(t(0.47), 1.0 * k, 0.10, 90);
    }, hit(h) { air(0, 200, 2200, h, 0.14, { q: 0.7, rise: h * 0.9 }); boom(h, 0.7, 1.5); chord(h, [392, 494, 587, 784, 988], 1.7, 0.05, { wide: 1, roll: 0.03 }); flutter(h, 0.9, 0.03, 24); } },

    // Tess. If it hums, she loves it.
    bolt: { cut(t, k) { crackle(t(0.03), t(0.24) - t(0.03), 0.09, 30); buzz(t(0.10), 0.36 * k, 0.05, 52, 90); swish(t(0.24), 0.18, 0.24 * k, 900, 6200); buzz(t(0.40), 0.12, 0.10, 90, 190); strike(t(0.46), 0.62); buzz(t(0.47), 0.5 * k, 0.07, 64); crackle(t(0.52), 0.9 * k, 0.09, 26); rumble(t(0.56), 1.1 * k, 0.18); }, hit(h) { strike(Math.max(0, h * 0.45), 0.30, 0); strike(h, 0.52); crackle(h + 0.05, 0.4, 0.09, 30); } },
    storm: { cut(t, k) { clink(t(0.02), 0.09, 2500); clink(t(0.07), 0.08, 2900); buzz(t(0.02), 0.6 * k, 0.045, 48, 62); note(t(0.31), 500, 1900, t(0.455) - t(0.31), 0.06, { rise: 0.05, shake: [14, 0.02] }); smash(t(0.455), 0.34, 14); strike(t(0.46), 0.6); for (const p of [0.53, 0.60, 0.665, 0.75, 0.83]) strike(t(p) + R(0, 0.03), R(0.26, 0.42), 0); rumble(t(0.48), 1.8 * k, 0.40); }, hit(h) { note(0.1, 600, 1700, Math.max(0.1, h * 0.7), 0.04, { rise: 0.04 }); smash(h * 0.84, 0.22, 9); strike(h, 0.5); strike(h + 0.12, 0.34, 0); strike(h + 0.25, 0.26, 0); rumble(h, 1.0, 0.3); } },
    thunder: { cut(t, k) {
      rumble(t(0.02), 1.0 * k, 0.30); crackle(t(0.02), 0.5 * k, 0.07, 22); wind(t(0.08), 1.6 * k, 0.14, 260, 620); for (const [p, v] of [[0.13, 0.26], [0.21, 0.36]]) { strike(t(p), v, 0); rumble(t(p) + 0.05, 0.8 * k, 0.24); }
      buzz(t(0.28), t(0.435) - t(0.28), 0.10, 46, 184); air(t(0.30), 500, 7400, t(0.435) - t(0.30), 0.24, { q: 0.7, rise: (t(0.435) - t(0.30)) * 0.92 });
      strike(t(0.455), 0.95); boom(t(0.455), 0.95, 2.0); buzz(t(0.47), t(0.645) - t(0.47), 0.09, 62, 110); crackle(t(0.47), t(0.64) - t(0.47), 0.13, 44); swish(t(0.625), 0.26, 0.16, 500, 6000); // she has caught it. And now she throws it
      strike(t(0.665), 1.0); boom(t(0.665), 1.0, 2.4); strike(t(0.71), 0.5, 0); strike(t(0.76), 0.4, 0); strike(t(0.83), 0.34, 0); rumble(t(0.67), 2.6 * k, 0.62); crackle(t(0.70), 1.2 * k, 0.12, 34);
    }, hit(h) { buzz(0.05, h * 0.9, 0.07, 50, 130); for (let i = 0; i < 3; i++) strike(h * (0.62 + i * 0.12), 0.24, 0); strike(h, 0.85); boom(h, 0.85, 1.7); strike(h + 0.16, 0.44, 0); strike(h + 0.33, 0.34, 0); rumble(h, 1.7, 0.5); } },

    // Bram. Coals, breath and iron.
    warm: { cut(t, k) { coals(t(0.01), t(0.42) - t(0.01), 0.05); hush(t(0.13), 0.5 * k, 0.09); air(t(0.26), 160, 900, t(0.42) - t(0.26), 0.14, { kind: 'low', pass: 'lowpass', rise: (t(0.42) - t(0.26)) * 0.8 }); whoof(t(0.42), 0.30, 0.9 * k); chord(t(0.43), [196, 294, 392, 494, 587], 1.9 * k, 0.045, { wide: 1, rise: 0.08, roll: 0.05 * k }); flutter(t(0.48), 1.2 * k, 0.025, 22); coals(t(0.46), 1.5 * k, 0.05); }, hit(h) { coals(0, h, 0.04); whoof(h, 0.24, 0.6); chord(h, [294, 392, 494, 587, 784], 1.2, 0.04, { wide: 1, roll: 0.05, rise: 0.05 }); flutter(h + 0.05, 0.7, 0.025, 14); } },
    iron: { cut(t, k) { coals(t(0.01), t(0.2), 0.06); note(t(0.10), 220, 210, 0.7 * k, 0.05, { fm: [1.41, 0.5], rise: 0.01, far: 0.3 }); swish(t(0.21), 0.16, 0.34 * k, 260, 1300); air(t(0.40), 260, 3400, t(0.46) - t(0.40), 0.26, { q: 0.7, rise: (t(0.46) - t(0.40)) * 0.9 }); anvil(t(0.46), 0.34); boom(t(0.46), 0.36, 1.1); whoof(t(0.465), 0.20, 0.8 * k); crackle(t(0.48), 0.8 * k, 0.09, 30); anvil(t(0.545), 0.12); coals(t(0.6), 1.0 * k, 0.05); }, hit(h) { swish(h * 0.45, 0.15, 0.28, 260, 1500); air(h * 0.72, 300, 3400, h * 0.28, 0.20, { q: 0.7, rise: h * 0.24 }); anvil(h, 0.26); boom(h, 0.26, 0.8); whoof(h, 0.13, 0.5); crackle(h + 0.03, 0.4, 0.08, 28); } },
    hearth: { cut(t, k) {
      wind(t(0.01), t(0.14) - t(0.01), 0.26, 380, 900); coals(t(0.02), t(0.13), 0.04); wind(t(0.055), 0.4 * k, 0.24, 700, 1500); hush(t(0.17), 0.6 * k, 0.12); whoof(t(0.225), 0.22, 0.6 * k); coals(t(0.14), t(0.29) - t(0.14), 0.08);
      wind(t(0.29), t(0.44) - t(0.29), 0.20, 340, 1100); swell(t(0.29), (t(0.435) - t(0.29)) * 0.95, [98, 147, 196, 294], 0.045); swish(t(0.31), 0.20, 0.5 * k, 220, 1300); clink(t(0.42), 0.10, 3136, 0.5);
      anvil(t(0.455), 0.55); boom(t(0.455), 1.0, 2.4); whoof(t(0.46), 0.40, 1.0 * k); crackle(t(0.47), 0.7 * k, 0.11, 34); // and now the windows, from the middle outwards
      [392, 440, 494, 587, 659, 784, 880, 988, 1175].forEach((f, i) => { const at = t(0.50 + i * 0.016); note(at, f, f, 1.5 * k, 0.045, { type: 'triangle', rise: 0.01, far: 0.6 }); whoof(at, 0.06, 0.3); }); chord(t(0.52), [196, 294, 392], 1.6 * k, 0.04, { wide: 1, rise: 0.3 * k });
      boom(t(0.667), 0.7, 1.8); whoof(t(0.667), 0.44, 1.4 * k); chord(t(0.67), [196, 294, 392, 494, 587, 784, 988], 2.2 * k, 0.05, { wide: 1, hold: 0.7 * k }); flutter(t(0.70), 1.6 * k, 0.03, 34); coals(t(0.70), 1.6 * k, 0.07);
    }, hit(h) { coals(0, h, 0.06); swish(h * 0.3, 0.18, h * 0.5, 220, 1200); anvil(h, 0.46); boom(h, 0.8, 1.7); whoof(h, 0.36, 0.9); chord(h + 0.05, [196, 294, 392, 494, 587, 784], 1.8, 0.05, { wide: 1, roll: 0.05 }); flutter(h + 0.1, 1.0, 0.03, 24); } },

    // Neve. Quiet, right up to the end.
    skate: { cut(t, k) { for (let i = 0; i < 3; i++) air(t(0.01 + i * 0.072), 3600, 6200, 0.24 * k, 0.13, { q: 2.4, rise: 0.03, far: 0.2 }); air(t(0.22), 2600, 7200, t(0.45) - t(0.22), 0.18, { q: 2.2, rise: 0.12, far: 0.3 }); note(t(0.455), 3136, 3100, 1.0 * k, 0.09, { fm: [1.41, 0.9], far: 0.6, rise: 0.002 }); claw(t(0.455), 0.30); crack(t(0.465), 0.40); thump(t(0.46), 0.34, 130, 0.26); crack(t(0.53), 0.24); frost(t(0.48), 1.0 * k, 0.05, 18); }, hit(h) { air(0.02, 2800, 6600, h, 0.13, { q: 2.3, rise: h * 0.5, far: 0.2 }); note(h, 3136, 3100, 0.6, 0.07, { fm: [1.41, 0.9], far: 0.5, rise: 0.002 }); claw(h, 0.24); crack(h, 0.34); thump(h, 0.28, 140, 0.22); frost(h, 0.5, 0.04, 9); air(h + 0.2, 6000, 3000, 0.5, 0.08, { q: 2.4 }); } },
    fort: { cut(t, k) { hush(t(0.02), 0.5 * k, 0.07); frost(t(0.10), 0.9 * k, 0.04, 14); note(t(0.20), 392, 784, t(0.41) - t(0.20), 0.05, { rise: 0.3 * k, far: 0.4 }); for (let i = 0; i < 9; i++) crack(t(0.40 + i * 0.020), 0.32 * (1 - i * 0.05)); thump(t(0.42), 0.55, 84, 0.6); boom(t(0.42), 0.4, 1.0); chord(t(0.45), [392, 587, 784, 1175], 1.6 * k, 0.04, { wide: 1 }); frost(t(0.48), 1.2 * k, 0.05, 20); }, hit(h) { for (let i = 0; i < 6; i++) crack(h * 0.7 + i * 0.05, 0.26); thump(h * 0.72, 0.45, 90, 0.5); chord(h * 0.8, [392, 587, 784, 1175], 0.9, 0.035, { wide: 1 }); frost(h * 0.8, 0.7, 0.04, 12); } },
    // The Cold Queen. rose: stems under the floor, and one bell. kind: a very old lullaby, three notes of it
    rose: { cut(t, k) { note(t(0.03), 196, 196, 1.2 * k, 0.05, { rise: 0.3, far: 0.7 }); hush(t(0.02), 0.6 * k, 0.05); note(t(0.24), 98, 131, t(0.44) - t(0.24), 0.08, { rise: 0.3 * k, far: 0.4 }); for (let i = 0; i < 9; i++) crack(t(0.45 + i * 0.022), 0.30 - 0.02 * i); thump(t(0.455), 0.42, 96, 0.5); boom(t(0.455), 0.45, 1.2); [784, 1175, 1568].forEach((f, i) => note(t(0.52 + i * 0.05), f, f, 1.6 * k, 0.05, { fm: [1.41, 0.8], far: 0.8, rise: 0.003 })); frost(t(0.5), 1.0 * k, 0.045, 16); }, hit(h) { for (let i = 0; i < 6; i++) crack(h * (0.4 + i * 0.10), 0.16 + 0.03 * i); thump(h, 0.40, 100, 0.4); note(h + 0.03, 1175, 1175, 0.9, 0.05, { fm: [1.41, 0.8], far: 0.7, rise: 0.003 }); frost(h, 0.6, 0.04, 10); } },
    kind: { cut(t, k) { hush(t(0.02), 1.2 * k, 0.06); [[0.06, 659], [0.22, 784], [0.40, 587]].forEach(([p, f]) => { note(t(p), f, f, 1.5 * k, 0.05, { type: 'triangle', rise: 0.06, far: 0.8 }); note(t(p), f * 2, f * 2, 1.2 * k, 0.018, { fm: [1.41, 0.6], far: 0.9, rise: 0.01 }); }); chord(t(0.44), [294, 440, 587], 1.8 * k, 0.035, { wide: 1, rise: 0.4 * k }); frost(t(0.30), 1.4 * k, 0.035, 18); }, hit(h) { [659, 784, 587].forEach((f, i) => note(h * 0.4 + i * 0.16, f, f, 0.8, 0.045, { type: 'triangle', rise: 0.03, far: 0.8 })); frost(h, 0.6, 0.03, 8); } },
    // Thin ice: one blade, a very long line, and then what was under it
    lake: { cut(t, k) {
      note(t(0.045), 2093, 2093, 1.0 * k, 0.05, { fm: [1.41, 0.7], far: 0.8, rise: 0.002 }); crack(t(0.06), 0.10); note(t(0.02), 65, 65, 1.4 * k, 0.12, { rise: 0.4 }); for (let i = 0; i < 6; i++) air(t(0.13 + i * 0.026), 3400, 6400, 0.26 * k, 0.12, { q: 2.4, rise: 0.04, far: 0.3 }); swell(t(0.13), t(0.285) - t(0.13), [147, 220, 330, 440], 0.045); for (let i = 0; i < 6; i++) crack(t(0.30 + i * 0.022), 0.08 + 0.03 * i); note(t(0.29), 98, 98, 1.1 * k, 0.12, { rise: 0.3 }); wind(t(0.29), t(0.43) - t(0.29), 0.16, 300, 1100); crack(t(0.445), 0.10);
      smash(t(0.455), 0.55, 30); boom(t(0.455), 1.0, 2.2); crack(t(0.457), 0.5); for (let i = 0; i < 8; i++) crack(t(0.475 + i * 0.018), 0.30 - 0.03 * i); wind(t(0.46), 1.2 * k, 0.22, 1300, 420); for (let i = 0; i < 9; i++) note(t(0.50 + i * 0.018), 1568 + i * 196, 1560 + i * 194, 0.8 * k, 0.035, { fm: [1.41, 0.8], far: 0.7, rise: 0.002 });
      note(t(0.675), 2637, 2637, 1.2 * k, 0.05, { fm: [1.41, 0.9], far: 0.8, rise: 0.002 }); smash(t(0.72), 0.50, 34); crack(t(0.72), 0.45); boom(t(0.72), 0.8, 1.8); chord(t(0.725), [165, 247, 330, 494, 659, 988], 2.0 * k, 0.045, { wide: 1 }); frost(t(0.74), 1.5 * k, 0.05, 28);
    }, hit(h) { air(0, 2800, 6800, h, 0.14, { q: 2.2, rise: h * 0.5, far: 0.2 }); for (let i = 0; i < 4; i++) crack(h * (0.4 + i * 0.12), 0.10 + 0.04 * i); smash(h, 0.46, 24); boom(h, 0.8, 1.5); crack(h, 0.4); chord(h + 0.03, [165, 247, 330, 494, 659], 1.2, 0.04, { wide: 1 }); frost(h + 0.05, 0.8, 0.045, 14); } },
    // Iva's ring: every splinter has a note of its own, going up; and then all of them at once
    shards: { cut(t, k) { for (let i = 0; i < 9; i++) note(t(0.04 + i * 0.042), 1568 + i * 196, 1560 + i * 194, 0.7 * k, 0.045 + 0.004 * i, { fm: [1.41, 0.8], far: 0.6, rise: 0.002 }); air(t(0.40), 1200, 7000, t(0.46) - t(0.40), 0.20, { q: 1.6, rise: 0.04, far: 0.2 }); for (let i = 0; i < 6; i++) crack(t(0.46 + i * 0.016), 0.34 - 0.04 * i); for (let i = 0; i < 6; i++) note(t(0.468 + i * 0.026), 3322 - i * 270, 3300 - i * 268, 0.9 * k, 0.05, { fm: [1.41, 0.9], far: 0.7, rise: 0.002 }); thump(t(0.46), 0.34, 120, 0.28); }, hit(h) { for (let i = 0; i < 6; i++) note(h * (0.1 + i * 0.12), 1568 + i * 262, 1560 + i * 260, 0.4, 0.045, { fm: [1.41, 0.8], far: 0.5, rise: 0.002 }); air(h * 0.7, 1200, 7000, h * 0.3, 0.16, { q: 1.6, rise: h * 0.2, far: 0.2 }); for (let i = 0; i < 4; i++) crack(h + i * 0.02, 0.30 - 0.04 * i); note(h, 3322, 3300, 0.7, 0.05, { fm: [1.41, 0.9], far: 0.6, rise: 0.002 }); thump(h, 0.28, 130, 0.24); } },
    whiteout: { cut(t, k) {
      hush(t(0.03), 0.9 * k, 0.14); note(t(0.02), 73, 73, 1.3 * k, 0.14, { rise: 0.3 }); for (let i = 0; i < 5; i++) air(t(0.125 + i * 0.030), 3400, 6400, 0.26 * k, 0.12, { q: 2.4, rise: 0.04, far: 0.3 }); wind(t(0.16), t(0.44) - t(0.16), 0.24, 320, 1200);
      swell(t(0.28), t(0.44) - t(0.28), [147, 220, 294, 440], 0.04); frost(t(0.28), t(0.44) - t(0.28), 0.045, 22); crack(t(0.445), 0.5); boom(t(0.45), 0.7, 0.9); // and then nothing at all, for as long as she likes
      note(t(0.50), 2349, 2349, 1.0 * k, 0.035, { rise: 0.2, far: 0.8 }); note(t(0.55), 3520, 3520, 0.9 * k, 0.022, { rise: 0.2, far: 0.8 }); for (let i = 0; i < 7; i++) crack(t(0.605 + i * 0.009), 0.07 + 0.012 * i); claw(t(0.665), 0.16); clink(t(0.665), 0.10, 4186, 0.3);
      smash(t(0.685), 0.60, 30); crack(t(0.685), 0.5); boom(t(0.685), 0.95, 2.0); smash(t(0.72), 0.34, 18); wind(t(0.69), 1.7 * k, 0.32, 1300, 420); frost(t(0.72), 1.5 * k, 0.05, 26); chord(t(0.70), [147, 220, 294, 440, 587], 1.9 * k, 0.045, { wide: 1 });
    }, hit(h) { wind(0, h, 0.18, 320, 1100); frost(0, h, 0.03, 12); for (let i = 0; i < 4; i++) crack(h + i * 0.04, 0.4); boom(h, 0.7, 1.3); smash(h, 0.36, 16); wind(h, 1.0, 0.2, 1100, 420); frost(h + 0.1, 0.9, 0.045, 16); } },
  };

  // ---------- everything else ----------
  const S = {
    whisper: () => [[0.16, 2600, 1700, 0], [0.10, 3400, 2500, 0.15], [0.20, 2100, 3000, 0.24], [0.13, 2800, 1900, 0.43], [0.24, 1900, 1300, 0.55]].forEach(([l, a, b, at]) => air(at, a, b, l, 0.22, { q: 5, rise: l * 0.3 })),
    tap: () => note(0, 520, 480, 0.05, 0.05, { type: 'triangle' }),
    draw: () => { note(0, 300, 420, 0.05, 0.05, { type: 'triangle' }); air(0, 2600, 4200, 0.07, 0.03, { rise: 0.01 }); },
    merge: () => { note(0, 440, 440, 0.12, 0.10, { type: 'triangle' }); note(0.07, 660, 660, 0.22, 0.11, { type: 'triangle', far: 0.3 }); clink(0.07, 0.03, 2640); },
    hit: () => { thump(0, 0.34, 170, 0.2); air(0, 2400, 500, 0.09, 0.20, { rise: 0.001 }); },
    block: () => { note(0, 900, 860, 0.16, 0.06, { fm: [1.7, 1.2], far: 0.2 }); thump(0, 0.2, 210, 0.1); },
    heal: () => { note(0, 520, 780, 0.24, 0.08, { rise: 0.02, far: 0.4 }); note(0.08, 1047, 1047, 0.3, 0.04, { rise: 0.02, far: 0.5 }); },
    shield: () => { note(0, 260, 390, 0.26, 0.12, { type: 'triangle', far: 0.3 }); note(0.03, 1560, 1560, 0.3, 0.03, { fm: [1.5, 0.6], far: 0.4 }); },
    weave: () => [523, 659, 784].forEach((f, i) => note(i * 0.06, f, f, 0.24, 0.09, { type: 'triangle', far: 0.3 })),
    ult: () => { [262, 392, 523, 784, 1047].forEach((f, i) => note(i * 0.07, f, f, 0.5, 0.09, { type: 'triangle', far: 0.4 })); air(0, 300, 4200, 0.5, 0.08); },
    whoosh: () => swish(0, 0.13, 0.22, 500, 2400),
    slam: () => { thump(0, 0.55, 130, 0.4); boom(0, 0.4, 0.8); },
    trap: () => { note(0, 120, 50, 0.3, 0.10, { type: 'square' }); thump(0, 0.3, 100, 0.3); },
    down: () => note(0, 320, 40, 0.42, 0.09, { type: 'sawtooth', far: 0.2 }),
    win: () => [392, 523, 659, 784].forEach((f, i) => note(i * 0.11, f, f, 0.4, 0.11, { type: 'triangle', far: 0.4 })),
    lose: () => [330, 277, 220, 165].forEach((f, i) => note(i * 0.17, f, f, 0.5, 0.11, { type: 'triangle', far: 0.4 })),
  };

  // Write one sound into a context. Returns a way to stop it early, softly.
  function into(c, d, f) {
    const mine = c.createGain(), back = c.createGain(); mine.connect(d.dry); back.connect(d.hall); C = c; C.now9 = c.currentTime + 0.012; out = mine; room = back; f();
    return { stop(s = 0.09) { for (const n of [mine, back]) { n.gain.cancelScheduledValues(c.currentTime); n.gain.setValueAtTime(n.gain.value, c.currentTime); n.gain.linearRampToValueAtTime(0.0001, c.currentTime + s); } setTimeout(() => { mine.disconnect(); back.disconnect(); }, s * 1000 + 60); } };
  }
  function wake() { if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); main = desk(ctx); } if (ctx.state === 'suspended') ctx.resume(); }
  function live(f) { if (!on) return null; try { wake(); return into(ctx, main, f); } catch (e) { return null; } }
  const cutOf = (icon, ms, when) => () => { const s = ms / 1000; MOVES[icon].cut(when || ((p) => (0.05 + 0.89 * p) * s), Math.min(1, ms / (MOVES[icon].ms || 2400))); };
  MOVES.winter = MOVES.whiteout; // the same silence
  MOVES.edge = MOVES.skate; MOVES.glass = MOVES.fort; // Iva and Neve learned them together
  MOVES.burst.ms = MOVES.dawn.ms = MOVES.thunder.ms = MOVES.whiteout.ms = MOVES.lake.ms = 4800;
  g.Sound = {
    MOVES, desk, into, cutOf, // for the tests
    play(n) { if (S[n]) live(S[n]); },
    // A hero's close-up, ms long, and the same move landing in the fight h milliseconds from now. Nothing at all in a flash of a fight (tests run at fifty times the speed).
    cut(icon, ms, when) { return MOVES[icon] && ms > 300 ? live(cutOf(icon, ms, when)) : null; }, // when: turns a moment in the picture into seconds, for a film that does not run evenly
    land(icon, h) { return MOVES[icon] && h > 60 ? live(() => MOVES[icon].hit(h / 1000)) : null; },
    open() { if (!on) return null; try { wake(); return { ctx, ...main }; } catch (e) { return null; } }, // for the voices
    get on() { return on; },
    toggle() { on = !on; try { localStorage.setItem('mender.sound', on ? 'on' : 'off'); } catch (e) {} return on; },
  };
})(window);
