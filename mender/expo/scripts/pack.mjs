// Packs the whole game (../index.html with its scripts, styles, fonts and pictures) for the Expo app, in two forms:
// assets/game-text.js: a small page, and the game in pieces of a few hundred kilobytes, which the app hands to the page one after the other. The app never holds the game as one text: at 30 MB, copied several times on the way, that was too much for a phone (0.22.0 to 0.23.1 crashed at start).
// assets/game.html: the same page with all of its pieces already in it, for the checks (tools/check_expo_page.js, check_expo_link.js).
// One page needs no web server and no internet, and works the same in Expo Go, in store builds and on both kinds of phone.
import { readFileSync, readdirSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), game = join(here, '../..'), out = join(here, '../assets/game.html');
const text = (p) => readFileSync(join(game, p), 'utf8'), b64 = (p) => readFileSync(join(game, p)).toString('base64');
const page = text('index.html'), safe = (js) => js.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');

const css = [...page.matchAll(/<link rel="stylesheet" href="([^"]+)">/g)].map((m) => text(m[1])).join('\n').replace(/url\(\.\.\/(fonts\/[^)]+\.woff2)\)/g, (_, f) => `url(data:font/woff2;base64,${b64(f)})`);
if (/url\((?!["']?data:|#)/.test(css)) throw Error('a file named in the styles is not packed');

// Pictures the game asks for by name. Moving art is already inside js/kept/art.js.
const files = JSON.parse(text('phone/files.json')), art = {};
for (const [folder, names] of Object.entries(files)) for (const n of names) art[`art3d/${folder}/${n}.webp`] = b64(`art3d/${folder}/${n}.webp`);

const scripts = [...page.matchAll(/<script src="([^"]+)"><\/script>/g)].map((m) => m[1]);
if (scripts.length < 20 || page.replace(/<script src="[^"]+"><\/script>/g, '').includes('<script')) throw Error('the page has changed: check scripts/pack.mjs');

// Only plain letters leave this file. Android keeps a text at one byte a letter only as long as every letter fits; a single one that does not doubles all of it.
const wide = /[^\x00-\x7f]/g, inScript = (t) => t.replace(wide, (c) => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0')), inStyle = (t) => t.replace(/[^\x00-\x7f]/gu, (c) => '\\' + c.codePointAt(0).toString(16) + ' '), inPage = (t) => t.replace(/[^\x00-\x7f]/gu, (c) => '&#' + c.codePointAt(0) + ';');
const plain = (what, t) => { const at = t.search(/[^\x00-\x7f]/); if (at >= 0) throw Error(`a letter that is not plain is left in ${what}: ${JSON.stringify(t.slice(Math.max(0, at - 40), at + 40))}`); return t; };

// The pieces: pictures the game asks for by name, the moving art, and the scripts. Each is a call on p, the hands of the page (see start).
const PIECE = 200000, pieces = [];
const album = (kind, all) => { let open = [], size = 0; const shut = () => { if (open.length) pieces.push(`p.${kind}({${open.join(',')}})`); open = []; size = 0; }; for (const [k, v] of Object.entries(all)) { if (size && size + v.length > PIECE) shut(); open.push(`${JSON.stringify(k)}:"${v}"`); size += v.length; } shut(); };
const MOVING = ['js/kept/art.js', 'js/kept/guests-art.js'], moving = {}; for (const f of MOVING) { if (!scripts.includes(f)) throw Error('where is the moving art?'); new Function('window', text(f))(moving); } new Function('window', text('js/kept/skins.js'))(moving); // with the skins, which a web page fetches later
const PLACES = 'js/kept/arena.js', places = {}; for (const f of [PLACES, ...readdirSync(join(game, 'js/kept')).filter((f) => /^arena-\d+\.js$/.test(f)).map((f) => 'js/kept/' + f)]) new Function('window', text(f))(places); // the places of the fights, all chapters
album('art', art); album('kept', moving.KEPT_ART); album('place', places.KEPT_ARENA);
const code = ['phone/phone-start.js', ...scripts.filter((f) => !MOVING.includes(f) && f !== PLACES), 'phone/phone.js'].map((f) => `// ---- ${f}\n${text(f)}`).join('\n;\n');
for (let i = 0, k = 0; i < code.length; i += PIECE, k++) pieces.push(`p.code(${k},${inScript(JSON.stringify(code.slice(i, i + PIECE))).replace(/</g, '\\u003c')})`);
pieces.forEach((t, i) => plain(`piece ${i}`, t));

// Runs first, in the page: takes the pieces, asks for the ones that are missing, puts the pictures where the game looks for them, and starts the game once everything is there and the app has handed over the save.
const start = `
(function (g) {
  const ART = {}, KEPT = (g.KEPT_ART = {}), PLACE = (g.KEPT_ARENA = {}), CODE = [], ALL = ${pieces.length}, got = new Set(), own = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  const packed = (v) => { v = String(v); if (v.startsWith('data:')) return v; const i = v.indexOf('art3d/'); if (i < 0) return v; const n = v.slice(i), k = n.startsWith('art3d/nim3/') && KEPT[n.slice(11, -5)], d = ART[n] || k; return d ? 'data:image/webp;base64,' + d : v; };
  Object.defineProperty(HTMLImageElement.prototype, 'src', { ...own, set(v) { own.set.call(this, packed(v)); } });
  // color-mix() is the newest thing the page is drawn with (Android web view 111, iPhone iOS 16.2)
  const old = () => { if (g.CSS && CSS.supports('color', 'color-mix(in srgb, red, blue)')) return false; document.body.innerHTML = '<div style="position:fixed;inset:0;display:flex;flex-direction:column;justify-content:center;padding:32px;text-align:center;background:#0b0910;color:#f4ead7;font:18px/1.5 sans-serif"><b style="color:#e6bd6c;font-size:24px">One small update first</b><p>This phone cannot draw the game yet. On Android, please update "Android System WebView" and Chrome in the Play Store. On an iPhone, please update iOS.</p></div>'; return true; };
  // The link to the app may appear late or not at all, so it is looked up each time, and a page that has all of its pieces can always start without it.
  let kept = {}, info = {}, started = false, linked = false, full = false, given = null, moved = Date.now(); const link = () => g.ReactNativeWebView;
  const say = (t, more) => { try { link().postMessage(JSON.stringify({ t, ...more })); return true; } catch (e) { return false; } };
  const begin = () => { started = true; if (!old()) g.startGame(); };
  g.addEventListener('error', (e) => { if (performance.now() > 60000 || document.querySelector('.poster')) return; const text = (e.message || 'error') + ' line ' + e.lineno; say('oops', { text }); const d = document.createElement('p'); d.style.cssText = 'position:fixed;left:16px;right:16px;bottom:16px;color:#b3a797;font:13px sans-serif;z-index:99'; d.textContent = text; (document.body || document.documentElement).append(d); });
  const phone = { keep: (k, v) => { kept[k] = v; if (linked) say('keep', { k, v }); }, kept: (k) => (k in kept ? kept[k] : null), about: () => info.about, version: () => info.version, share: (text) => say('share', { text }), hint: (text) => say('hint', { text }) };
  // The app hands over the saved game, and only then does the game begin.
  const open = () => { if (!full || !given) return; if (!started) { linked = true; [kept, info] = given; g.Phone = phone; g.sayToApp = say; begin(); } say('on'); };
  g.hello = (k, i) => { given = [k, i]; open(); };
  const knock = (t0) => {
    if (started) return; const t = Date.now() - t0;
    if (!link() && t > 1200) return begin(); // a plain browser
    if (link() && t > 6000) { g.Phone = phone; g.sayToApp = say; begin(); say('on'); return; } // the app does not answer: play, but leave its copy of the save alone
    say('hello'); setTimeout(knock, 300, t0);
  };
  // The pieces
  const hands = { art: (o) => Object.assign(ART, o), kept: (o) => Object.assign(KEPT, o), place: (o) => Object.assign(PLACE, o), code: (k, t) => { CODE[k] = t; } }, ask = () => { let i = 0; while (got.has(i)) i++; moved = Date.now(); if (i < ALL) say('more', { from: i, have: got.size, of: ALL }); };
  const whole = () => { if (full || got.size < ALL || document.readyState === 'loading') return; full = true; const s = document.createElement('script'); s.textContent = 'window.startGame = function () {\\n' + CODE.join('') + '\\n};'; CODE.length = 0; document.head.append(s); s.remove(); if (given) open(); else knock(Date.now()); };
  g.take = (i, f) => { if (!got.has(i)) { f(hands); got.add(i); } moved = Date.now(); if (got.size === ALL) whole(); else if (i % ${6} === ${5}) ask(); };
  g.addEventListener('DOMContentLoaded', () => { whole(); if (!full) ask(); const w = setInterval(() => { if (full) return clearInterval(w); if (Date.now() - moved > 900) ask(); }, 300); }); // whatever got lost on the way is asked for again
})(window);`;

const shell = plain('the page', inPage(page)
  .replace(/(<link rel="stylesheet"[^>]+>\s*)+/, () => `<style>${inStyle(css)}</style>\n<script>${inScript(start)}</script>`)
  .replace(/<meta name="claude:search"[^>]+>\n?/, '')
  .replace(/<script src="[^"]+"><\/script>\n?/g, ''));
const html = shell.replace('</body>', () => `<script>\n${pieces.map((t, i) => `take(${i}, (p) => ${t});`).join('\n')}\n</script>\n</body>`);

mkdirSync(dirname(out), { recursive: true });
writeFileSync(out, html);
writeFileSync(join(dirname(out), 'game-text.js'), `module.exports = {\n  page: ${JSON.stringify(shell)},\n  pieces: [\n${pieces.map((t) => JSON.stringify(t)).join(',\n')},\n  ],\n};\n`);
console.log(`game packed: ${scripts.length} scripts, ${Object.keys(art).length} pictures, ${(html.length / 1048576).toFixed(1)} MB; the page itself ${(shell.length / 1024).toFixed(0)} KB, ${pieces.length} pieces, the largest ${(Math.max(...pieces.map((t) => t.length)) / 1024).toFixed(0)} KB`);
