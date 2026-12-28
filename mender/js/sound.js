// Tiny synthesised sounds, so there are no audio files to license.
(function (g) {
  let ctx = null, on = true;
  try { on = localStorage.getItem('mender.sound') !== 'off'; } catch (e) {}
  function tone(f, len, type, vol, slide, at) {
    const t = ctx.currentTime + (at || 0), o = ctx.createOscillator(), a = ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t);
    if (slide) o.frequency.exponentialRampToValueAtTime(slide, t + len);
    a.gain.setValueAtTime(vol, t); a.gain.exponentialRampToValueAtTime(0.0001, t + len);
    o.connect(a).connect(ctx.destination); o.start(t); o.stop(t + len);
  }
  // Breath, for things that whisper: noise through a narrow, moving gap.
  function breath(len, vol, f, to, at) {
    const t = ctx.currentTime + (at || 0), n = Math.ceil(ctx.sampleRate * len), b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    const s = ctx.createBufferSource(), q = ctx.createBiquadFilter(), a = ctx.createGain(); s.buffer = b; q.type = 'bandpass'; q.Q.value = 5; q.frequency.setValueAtTime(f, t); q.frequency.linearRampToValueAtTime(to, t + len); a.gain.setValueAtTime(0.0001, t); a.gain.linearRampToValueAtTime(vol, t + len * 0.3); a.gain.linearRampToValueAtTime(0.0001, t + len); s.connect(q).connect(a).connect(ctx.destination); s.start(t);
  }
  const S = {
    whisper: () => [[0.16, 2600, 1700, 0], [0.10, 3400, 2500, 0.15], [0.20, 2100, 3000, 0.24], [0.13, 2800, 1900, 0.43], [0.24, 1900, 1300, 0.55]].forEach(([l, a, b, at]) => breath(l, 0.22, a, b, at)),
    tap: () => tone(520, 0.05, 'square', 0.03),
    draw: () => tone(300, 0.05, 'triangle', 0.06, 420),
    merge: () => { tone(440, 0.09, 'triangle', 0.12); tone(660, 0.14, 'triangle', 0.12, 0, 0.07); },
    hit: () => tone(190, 0.13, 'sawtooth', 0.09, 60),
    block: () => tone(900, 0.06, 'square', 0.04, 500),
    heal: () => { tone(520, 0.12, 'sine', 0.1, 780); },
    shield: () => tone(260, 0.12, 'triangle', 0.12, 390),
    weave: () => [523, 659, 784].forEach((f, i) => tone(f, 0.16, 'triangle', 0.1, 0, i * 0.06)),
    ult: () => [262, 392, 523, 784, 1047].forEach((f, i) => tone(f, 0.3, 'triangle', 0.11, 0, i * 0.07)),
    whoosh: () => tone(180, 0.16, 'sawtooth', 0.04, 760),
    slam: () => { tone(150, 0.22, 'square', 0.1, 40); tone(90, 0.3, 'triangle', 0.16, 35); },
    trap: () => tone(120, 0.3, 'square', 0.09, 50),
    down: () => tone(320, 0.4, 'sawtooth', 0.08, 40),
    win: () => [392, 523, 659, 784].forEach((f, i) => tone(f, 0.25, 'triangle', 0.12, 0, i * 0.11)),
    lose: () => [330, 277, 220, 165].forEach((f, i) => tone(f, 0.35, 'triangle', 0.12, 0, i * 0.17)),
  };
  g.Sound = {
    play(n) { if (!on) return; try { ctx = ctx || new (window.AudioContext || window.webkitAudioContext)(); if (ctx.state === 'suspended') ctx.resume(); S[n](); } catch (e) {} },
    get on() { return on; },
    toggle() { on = !on; try { localStorage.setItem('mender.sound', on ? 'on' : 'off'); } catch (e) {} return on; },
  };
})(window);
