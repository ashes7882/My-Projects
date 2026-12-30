// The packed page as the phone shows it: as text under its own address, with the link to the app late, missing, silent or lost. And as the app really does it: the small page first, and then the game in pieces, some of which get lost.
const { chromium } = require('playwright'), fs = require('fs'), html = fs.readFileSync(require('path').resolve(__dirname, '../expo/assets/game.html')), HOME = 'https://daybreak.invalid/', game = require('../expo/assets/game-text');
(async () => {
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); let bad = 0; const ok = (n, v) => { console.log(v ? 'ok  ' : 'FAIL', n); if (!v) bad++; };
  const run = async (name, { bridge, answer, push, save, lose }, check) => {
    const cx = await br.newContext({ viewport: { width: 390, height: 760 }, isMobile: true, hasTouch: true }), pg = await cx.newPage(), heard = [], errs = []; pg.on('pageerror', (e) => errs.push(e.message)); let out = 0;
    await cx.route('**/*', (r) => (r.request().url() === HOME ? r.fulfill({ contentType: 'text/html; charset=utf-8', body: lose === undefined ? html : game.page }) : (out++, r.abort())));
    const hello = () => pg.evaluate((k) => window.hello && hello(k, { about: 'Test', version: '9' }), save || {}).catch(() => {});
    await pg.exposeFunction('_post', (s) => { const m = JSON.parse(s); heard.push(m.t); if (m.t === 'hello' && answer) hello(); if (m.t === 'more') feed(m.from); }); let sent = 0; const feed = async (from) => { for (let i = from; i < Math.min(from + 6, game.pieces.length); i++) if (!lose || ++sent % lose) await pg.evaluate(`window.take && take(${i}, (p) => ${game.pieces[i]}); true;`).catch(() => {}); };
    if (bridge !== null) await pg.addInitScript((d) => { const put = () => { window.ReactNativeWebView = { postMessage: (s) => window._post(s) }; }; d ? setTimeout(put, d) : put(); }, bridge);
    const t0 = Date.now(); await pg.goto(HOME); if (push) await hello(); await pg.waitForSelector('.poster', { timeout: 40000 }).catch(() => {}); const t = Date.now() - t0; await pg.waitForTimeout(500); const n = await pg.locator('.poster').count(), c = await pg.locator('.btn:has-text("Continue")').count();
    ok(`${name} (${t} ms, ${heard.filter((x) => x === 'hello').length} knocks)`, n === 1 && !errs.length && !out && check({ heard, c })); if (errs.length) console.log(errs); await cx.close();
  };
  await Promise.all([run('normal phone', { bridge: 0, answer: true }, (r) => r.heard.includes('on')), run('link 700 ms late', { bridge: 700, answer: true }, (r) => r.heard.includes('on')), run('question lost, app hands over by itself', { bridge: 0, push: true }, (r) => r.heard.includes('on'))]);
  await Promise.all([run('link much too late', { bridge: 5000, answer: true }, () => true), run('app never answers', { bridge: 0 }, (r) => r.heard.includes('on') && !r.heard.includes('keep')), run('plain browser', { bridge: null }, (r) => !r.heard.length)]);
  await Promise.all([run('in pieces, as the app does it', { bridge: 0, answer: true, lose: 0 }, (r) => r.heard.includes('on') && r.heard.filter((x) => x === 'more').length > 20), run('in pieces, and every ninth is lost', { bridge: 0, answer: true, lose: 9 }, (r) => r.heard.includes('on'))]);
  console.log(bad ? bad + ' problems' : 'all good'); await br.close();
})();
