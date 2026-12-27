// Phone app only: the back button, and a way for testers to say what they think.
(function (g) {
  const P = g.Phone; if (!P) return; const S = g.STORY, G = g.Game, $ = (q) => document.querySelector(q), app = $('#app'), sheet = $('#sheet'), named = (q, t) => [...document.querySelectorAll(q)].find((b) => b.textContent.trim().startsWith(t));

  // ---------- back: closes what is open, or opens the menu. Only the title screen lets go ----------
  g.phoneBack = () => {
    if (!sheet.hidden) { sheet.hidden = true; return true; } const cut = $('.cutin'); if (cut) { cut.click(); return true; } if ($('.title')) return false; if ($('.talk')) { P.hint('Tap to go on, or tap Skip'); return true; }
    const go = named('.bar button, .top2 button', 'Back') || named('.page button', 'Story map') || named('.bar button, .top2 button', 'Menu'); if (!go) return false; go.click(); return true;
  };

  // ---------- how smoothly it runs, measured only while a fight or a film scene is on ----------
  const run = { n: 0, ms: 0 }; let last = 0; const beat = (now) => { const d = now - last; last = now; if (d < 400 && $('.field,.moment')) { run.n++; run.ms += d; if (run.n % 600 === 0) localStorage.setItem('phone.smooth', String(Math.round(run.n / run.ms * 1000))); } requestAnimationFrame(beat); }; requestAnimationFrame(beat);

  // ---------- feedback ----------
  function report() {
    let sv = null; try { sv = JSON.parse(localStorage.getItem(S.SAVE)); } catch (e) {} const at = sv && G.current(sv), stars = sv ? S.CHAPTERS.reduce((n, c) => n + G.chapterStars(sv, c.id, false), 0) : 0, fps = run.n > 200 ? Math.round(run.n / run.ms * 1000) : localStorage.getItem('phone.smooth'), bad = JSON.parse(localStorage.getItem('phone.trouble') || '[]');
    return ['Daybreak Thieves, version ' + P.version(), '', '1. What did you like most?', '', '2. What was confusing or annoying?', '', '3. Where did you stop, and why?', '', '4. Would you play chapter 2? Yes / no', '', '----', 'Phone: ' + P.about() + ', screen ' + innerWidth + ' x ' + innerHeight, 'Got to: ' + (sv ? (at ? 'stage ' + at.id : 'the end of chapter 1') + ', ' + stars + ' stars' : 'not started'), 'Smoothness: ' + (fps ? fps + ' pictures a second' : 'not measured yet'), 'Problems: ' + (bad.length ? bad.join('; ') : 'none')].join('\n');
  }
  const ask = (cls, words) => { const b = document.createElement('button'); b.type = 'button'; b.className = cls; b.textContent = words; b.onclick = () => P.share(report()); return b; };
  const look = () => {
    const foot = $('.title .foot'); if (foot && !foot.querySelector('.tester')) { const d = document.createElement('div'); d.className = 'tester'; d.style.cssText = 'display:flex;justify-content:center;gap:6px;font-size:14px;color:#cfc3b2;text-shadow:0 1px 3px #000;margin-top:2px'; const b = ask('', 'Tell us what you think'); b.style.cssText = 'text-decoration:underline;text-underline-offset:3px;color:#f0d79c;padding:6px 4px;margin:-6px 0'; d.append('Version ' + P.version() + '.', b); foot.append(d); }
    const done = [...document.querySelectorAll('.page h1')].find((e) => /^Chapter \d+ complete/.test(e.textContent)), pg = done && done.closest('.page'); if (pg && !pg.querySelector('.tester')) pg.append(ask('btn alt tester', 'Tell us what you think'));
  };
  new MutationObserver(look).observe(app, { childList: true, subtree: false }); look();
})(window);
