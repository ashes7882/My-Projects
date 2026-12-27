// Phone app only. Runs before the game: brings back the save if the web view has lost it, keeps a second copy, and notes any errors for the feedback text.
(function (g) {
  const P = g.Phone, NOTE = 'phone.trouble'; if (!P) return;
  const mine = (k) => /^(daybreak|mender)\./.test(k), put = localStorage.setItem.bind(localStorage);
  try { const names = JSON.parse(P.kept('names') || '[]'); for (const k of names) { const v = P.kept(k); if (v != null && localStorage.getItem(k) === null) put(k, v); } } catch (e) {}
  const was = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { was.call(this, k, v); if (this !== localStorage || !mine(k)) return; try { P.keep(k, String(v)); const n = new Set(JSON.parse(P.kept('names') || '[]')); if (!n.has(k)) { n.add(k); P.keep('names', JSON.stringify([...n])); } } catch (e) {} };
  const note = (t) => { try { const l = JSON.parse(localStorage.getItem(NOTE) || '[]'); if (!l.includes(t)) put(NOTE, JSON.stringify([...l, t].slice(-6))); } catch (e) {} };
  g.addEventListener('error', (e) => { if (e.message) note(e.message + ' (' + String(e.filename).split('/').pop() + ':' + e.lineno + ')'); }); g.addEventListener('unhandledrejection', (e) => note(String((e.reason && e.reason.message) || e.reason)));
  g.addEventListener('contextmenu', (e) => e.preventDefault());
})(window);
