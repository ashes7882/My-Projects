// Packs the whole game (../index.html with its scripts, styles, fonts and pictures) into one page, assets/game.html, for the Expo app.
// One page needs no web server and no internet, and works the same in Expo Go, in store builds and on both kinds of phone.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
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

// Runs first: pictures come out of the page itself, and the app outside answers through messages.
const start = `
(function (g) {
  const ART = ${JSON.stringify(art)}, own = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  const packed = (v) => { v = String(v); if (v.startsWith('data:')) return v; const i = v.indexOf('art3d/'); if (i < 0) return v; const n = v.slice(i), k = n.startsWith('art3d/nim3/') && (g.KEPT_ART || {})[n.slice(11, -5)], d = ART[n] || k; return d ? 'data:image/webp;base64,' + d : v; };
  Object.defineProperty(HTMLImageElement.prototype, 'src', { ...own, set(v) { own.set.call(this, packed(v)); } });
  // color-mix() is the newest thing the page is drawn with (Android web view 111, iPhone iOS 16.2)
  const old = () => { if (g.CSS && CSS.supports('color', 'color-mix(in srgb, red, blue)')) return false; document.body.innerHTML = '<div style="position:fixed;inset:0;display:flex;flex-direction:column;justify-content:center;padding:32px;text-align:center;background:#0b0910;color:#f4ead7;font:18px/1.5 sans-serif"><b style="color:#e6bd6c;font-size:24px">One small update first</b><p>This phone cannot draw the game yet. On Android, please update "Android System WebView" and Chrome in the Play Store. On an iPhone, please update iOS.</p></div>'; return true; };
  // The link to the app may appear late or not at all, so it is looked up each time, and the game can always start without it.
  let kept = {}, info = {}, started = false, linked = false; const link = () => g.ReactNativeWebView;
  const say = (t, more) => { try { link().postMessage(JSON.stringify({ t, ...more })); return true; } catch (e) { return false; } };
  const begin = () => { started = true; if (!old()) g.startGame(); };
  g.addEventListener('error', (e) => { if (performance.now() > 20000 || document.querySelector('.poster')) return; const text = (e.message || 'error') + ' line ' + e.lineno; say('oops', { text }); const d = document.createElement('p'); d.style.cssText = 'position:fixed;left:16px;right:16px;bottom:16px;color:#b3a797;font:13px sans-serif;z-index:99'; d.textContent = text; (document.body || document.documentElement).append(d); });
  const phone = { keep: (k, v) => { kept[k] = v; if (linked) say('keep', { k, v }); }, kept: (k) => (k in kept ? kept[k] : null), about: () => info.about, version: () => info.version, share: (text) => say('share', { text }), hint: (text) => say('hint', { text }) };
  // The app hands over the saved game, and only then does the game begin.
  g.hello = (k, i) => { if (!started) { linked = true; kept = k; info = i; g.Phone = phone; g.sayToApp = say; begin(); } say('on'); };
  g.addEventListener('DOMContentLoaded', () => {
    const t0 = Date.now(), knock = () => {
      if (started) return; const t = Date.now() - t0;
      if (!link() && t > 1200) return begin(); // a plain browser
      if (link() && t > 6000) { g.Phone = phone; g.sayToApp = say; begin(); say('on'); return; } // the app does not answer: play, but leave its copy of the save alone
      say('hello'); setTimeout(knock, 300);
    }; knock();
  });
})(window);`;

const body = ['phone/phone-start.js', ...scripts, 'phone/phone.js'].map((f) => `// ---- ${f}\n${text(f)}`).join('\n;\n');
// Only plain letters leave this file. Android keeps a text at one byte a letter only as long as every letter fits; a single one that does not (0.22.0 had one "…", in a note) doubles all of it, in every copy, and thirty megabytes became sixty: the app died before it had shown anything.
const inScript = (t) => t.replace(/[^\x00-\x7f]/g, (c) => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0')), inStyle = (t) => t.replace(/[^\x00-\x7f]/gu, (c) => '\\' + c.codePointAt(0).toString(16) + ' '), inPage = (t) => t.replace(/[^\x00-\x7f]/gu, (c) => '&#' + c.codePointAt(0) + ';');
const html = inPage(page)
  .replace(/(<link rel="stylesheet"[^>]+>\s*)+/, () => `<style>${inStyle(css)}</style>\n<script>${inScript(safe(start))}</script>`)
  .replace(/<meta name="claude:search"[^>]+>\n?/, '')
  .replace(/<script src="[^"]+"><\/script>\n?/g, '')
  .replace('</body>', () => `<script>window.startGame = function () {\n${inScript(safe(body))}\n};</script>\n</body>`);

if (/[^\x00-\x7f]/.test(html)) throw Error('a letter that is not plain is left in the page: ' + JSON.stringify(html.slice(html.search(/[^\x00-\x7f]/) - 40).slice(0, 80)));
mkdirSync(dirname(out), { recursive: true });
writeFileSync(out, html);
// The same page as text inside the app's own code, in pieces, for phones and versions of Expo Go that do not let a page be opened from a file.
const parts = []; for (let i = 0; i < html.length; i += 60000) parts.push(JSON.stringify(html.slice(i, i + 60000)).replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029'));
writeFileSync(join(dirname(out), 'game-text.js'), `module.exports = [\n${parts.join(',\n')}\n];\n`);
console.log(`game packed: ${scripts.length} scripts, ${Object.keys(art).length} pictures, ${(html.length / 1048576).toFixed(1)} MB`);
