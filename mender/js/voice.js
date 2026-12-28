// What people say when they attack. The words and recordings are in kept/voices.js; this decides who says what, and when.
(function (g) {
  const V = g.VOICES || {}, said = {}, tape = new Map(); let on = true, now = null; try { on = localStorage.getItem('mender.voices') !== 'off'; } catch (e) {}
  // Everybody has a few lines for each move. They come in a shuffled order, and never the same one twice running.
  function next(id, n) { const b = said[id] = said[id] || { left: [], last: -1 }; if (!b.left.length) { b.left = Array.from({ length: n }, (_, i) => i).sort(() => Math.random() - 0.5); if (n > 1 && b.left[0] === b.last) b.left.push(b.left.shift()); } return (b.last = b.left.shift()); }
  function hear(L) { // unpack a recording, once
    if (tape.has(L)) return tape.get(L); const S = g.Sound && g.Sound.open(); if (!S) return Promise.resolve(null); const raw = atob(L[2]), u = new Uint8Array(raw.length); for (let i = 0; i < raw.length; i++) u[i] = raw.charCodeAt(i);
    const p = new Promise((ok) => { try { const r = S.ctx.decodeAudioData(u.buffer, ok, () => ok(null)); if (r && r.catch) r.catch(() => ok(null)); } catch (e) { ok(null); } }); tape.set(L, p); return p;
  }
  function line(key, part = 'say') {
    const K = V[key], A = K && K[part]; if (!A) return null; const L = A[next(key + part, A.length)], me = { text: L[0], len: L[1], lead: L[3] || 0, parts: L[4] || [], who: K.who, get heard() { return !!(L[2] && on && g.Sound && g.Sound.on); }, stop() {}, play }; // heard: somebody has recorded it, and the sound is on
    function play(at = 0, room = 0.42) { // at: seconds from now. room: how far the noises drop back
      let over = false, src = null, gain = null; me.stop = (s = 0.1) => { over = true; if (gain) { const S = g.Sound.open(); if (S) { gain.gain.setValueAtTime(gain.gain.value, S.ctx.currentTime); gain.gain.linearRampToValueAtTime(0.0001, S.ctx.currentTime + s); src.stop(S.ctx.currentTime + s + 0.02); } } };
      if (!me.heard) return me; const S = g.Sound.open(); if (!S) return me; const t0 = S.ctx.currentTime + at; g.Voice.log.push(key + ' ' + part + ' ' + me.text); if (g.Voice.log.length > 40) g.Voice.log.shift();
      hear(L).then((b) => { if (over || !b || !g.Sound.on) return; const c = S.ctx, t = Math.max(c.currentTime + 0.01, t0); if (now && now !== me && now.until > t + 0.3) now.stop(0.12); now = me; me.until = t + b.duration; src = c.createBufferSource(); gain = c.createGain(); src.buffer = b; src.connect(gain).connect(S.talk); src.start(t); const f = S.fx.gain; f.cancelScheduledValues(c.currentTime); f.setValueAtTime(f.value, c.currentTime); f.setValueAtTime(f.value, t); f.linearRampToValueAtTime(room, t + 0.07); f.setValueAtTime(room, t + Math.max(0.1, L[1] - 0.12)); f.linearRampToValueAtTime(1, t + L[1] + 0.12); }); return me;
    }
    return me;
  }
  g.Voice = {
    log: [], line, has: (key, part = 'say') => !!(V[key] && V[key][part]),
    // the line of a boss: the second half may have its own
    foe: (art, move) => line(art + '.' + move) || line(String(art).replace(/2$/, '') + '.' + move),
    learn(who) { if (on && g.Sound && g.Sound.on) for (const K of Object.values(V)) if (who.includes(K.who)) for (const p of ['say', 'a', 'b', 'c']) (K[p] || []).forEach((L) => L[2] && hear(L)); },
    caption(host, L) { if (!L) return; const q = document.createElement('q'); q.textContent = L.heard && L.parts.length ? L.parts[0][1] : L.text; host.append(q); return q; },
    get on() { return on; }, toggle() { on = !on; try { localStorage.setItem('mender.voices', on ? 'on' : 'off'); } catch (e) {} if (!on && now) now.stop(); return on; },
  };
})(window);
