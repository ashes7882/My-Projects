// Drives the real page in a browser. Usage: node tools/shots.js <outdir> look|play
//   look: screenshots of the first screens, and a card drag.  play: a whole run at high speed.
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [out, mode] = process.argv.slice(2), url = 'file://' + path.resolve(__dirname, '../index.html');
  const br = await chromium.launch(), pg = await br.newPage({ viewport: { width: 390, height: 780 } }); const errs = [];
  pg.setDefaultTimeout(8000);
  pg.on('pageerror', (e) => errs.push(e.message)); pg.on('console', (m) => m.type() === 'error' && errs.push(m.text()));
  const shot = (n) => pg.screenshot({ path: path.join(out, n + '.png') });
  const idle = () => pg.waitForFunction(() => !document.querySelector('#app.busy'));
  const open = () => pg.locator('.node.open').first().click({ force: true });
  if (mode === 'look') {
    await pg.goto(url); await pg.waitForSelector('.poster'); await shot('1-title');
    await pg.click('text=New run'); await pg.waitForSelector('.map'); await shot('2-map');
    await open(); await pg.waitForTimeout(300); await idle(); await pg.waitForTimeout(250); await shot('3-battle');
    const card = pg.locator('.hand .card').first(); await card.click(); await pg.waitForTimeout(250); await shot('4-selected');
    const n0 = await pg.evaluate(() => __battle.actions), bx = await card.boundingBox();
    await pg.mouse.move(bx.x + 20, bx.y + 40); await pg.mouse.down(); await pg.mouse.move(bx.x + 125, bx.y + 44, { steps: 6 }); await pg.mouse.up();
    await pg.waitForTimeout(200); await idle(); console.log('drag: actions', n0, '->', await pg.evaluate(() => __battle.actions));
    await pg.click('text=Menu'); await shot('4b-menu'); await pg.reload(); console.log('continue offered after reload:', await pg.locator('text=Continue').count());
  } else {
    await pg.goto(url + '?fast'); await pg.click('text=New run');
    const seen = {}; let rooms = 0, end = false; const until = Date.now() + 40000;
    while (Date.now() < until && !end) {
      const what = await pg.evaluate(() => { // plays a random card when it can
        const q = (s) => document.querySelector(s);
        if (q('.map')) return 'map'; if (q('.page h1')) return 'page:' + q('.page h1').textContent;
        if (q('#app.busy')) return 'wait';
        const u = [...document.querySelectorAll('.hand .card')].filter((x) => x.style.opacity !== '0'), el = u[Math.floor(Math.random() * u.length)];
        if (el) for (let k = 0; k < 2; k++) el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
        return 'battle';
      });
      if (what === 'map') { rooms++; await open(); }
      else if (what.startsWith('page')) {
        if (!seen[what]) { seen[what] = 1; await shot('5-' + what.slice(5).replace(/\W+/g, '-')); }
        if (/mended|runs out/.test(what)) end = true; else await pg.locator('.page button:not([disabled])').first().click();
      } else await pg.waitForTimeout(12);
    }
    if (!end) console.log('stopped at', await pg.evaluate(() => (window.__battle ? 'turn ' + __battle.turn : '') + ' ' + localStorage.getItem('mender.run').slice(0, 60)));
    console.log('run finished:', end, '| rooms', rooms, '| screens', Object.keys(seen).join(', '));
  }
  console.log(mode, errs.length ? 'ERRORS ' + errs.join('\n') : 'no page errors'); await br.close();
})();
