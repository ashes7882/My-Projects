// Packs the whole game (../index.html with its scripts, styles, fonts and pictures) into one page, assets/game.html, for the Expo app.
// One page needs no web server and no internet, and works the same in Expo Go, in store builds and on both kinds of phone.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), game = join(here, '../..'), out = join(here, '../assets/game.html');
const text = (p) => readFileSync(join(game, p), 'utf8'), b64 = (p) => readFileSync(join(game, p)).toString('base64');
const page = text('index.html'), safe = (js) => js.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');

const css = text('css/style.css').replace(/url\(\.\.\/(fonts\/[^)]+\.woff2)\)/g, (_, f) => `url(data:font/woff2;base64,${b64(f)})`);
if (/url\((?!["']?data:|#)/.test(css)) throw Error('a file named in the styles is not packed');

// Pictures the game asks for by name. Moving art is already inside js/kept/art.js.
const files = JSON.parse(text('phone/files.json')), art = { 'art3d/nim3/whole.webp': b64('art3d/nim3/whole.webp') };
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
  const app = g.ReactNativeWebView, say = (t, more) => app.postMessage(JSON.stringify({ t, ...more }));
  if (!app) { g.addEventListener('DOMContentLoaded', () => { if (!old()) g.startGame(); }); return; } // opened in a plain browser
  let kept = {}, info = {}, started = false; g.sayToApp = say;
  g.Phone = { keep: (k, v) => { kept[k] = v; say('keep', { k, v }); }, kept: (k) => (k in kept ? kept[k] : null), about: () => info.about, version: () => info.version, share: (text) => say('share', { text }), hint: (text) => say('hint', { text }) };
  g.hello = (k, i) => { if (started) return; started = true; kept = k; info = i; if (!old()) g.startGame(); }; // the app hands over the saved game, and only then does the game begin
  const knock = () => { if (started) return; say('hello'); setTimeout(knock, 400); }; g.addEventListener('DOMContentLoaded', knock);
})(window);`;

const body = ['phone/phone-start.js', ...scripts, 'phone/phone.js'].map((f) => `// ---- ${f}\n${text(f)}`).join('\n;\n');
const html = page
  .replace(/<link rel="stylesheet"[^>]+>/, () => `<style>${css}</style>\n<script>${safe(start)}</script>`)
  .replace(/<meta name="claude:search"[^>]+>\n?/, '')
  .replace(/<script src="[^"]+"><\/script>\n?/g, '')
  .replace('</body>', () => `<script>window.startGame = function () {\n${safe(body)}\n};</script>\n</body>`);

mkdirSync(dirname(out), { recursive: true });
writeFileSync(out, html);
console.log(`game packed: ${scripts.length} scripts, ${Object.keys(art).length} pictures, ${(html.length / 1048576).toFixed(1)} MB`);
