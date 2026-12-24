// Checks the boss fight, the victory screen and a small phone. Usage: node tools/boss.js <outdir>
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const out = process.argv[2], url = 'file://' + path.resolve(__dirname, '../index.html') + '?fast';
  const br = await chromium.launch(); let failed = false;
  const start = async (vp, edit) => {
    const pg = await br.newPage({ viewport: vp }); pg.setDefaultTimeout(8000); pg.on('pageerror', (e) => { failed = true; console.log('ERROR', e.message); });
    await pg.goto(url); await pg.evaluate((src) => { const r = Run.newRun(5); new Function('r', src)(r); localStorage.setItem('mender.run', JSON.stringify(r)); }, edit);
    await pg.reload(); await pg.click('text=Continue'); return pg;
  };
  const ready = (pg) => pg.waitForFunction(() => !document.querySelector('#app.busy'));
  const boss = async () => {
    const pg = await start({ width: 390, height: 780 }, "r.row=6;r.col=0;r.stage='battle';r.party.forEach(p=>{p.max=p.hp=600});r.patches=['whet','gold','bobbin']");
    await ready(pg); await pg.waitForTimeout(300); await pg.screenshot({ path: out + '/a-boss.png' });
    let angry = false; const until = Date.now() + 40000;
    while (Date.now() < until) {
      const s = await pg.evaluate(() => { if (document.querySelector('.page')) return 'end'; if (document.querySelector('#app.busy')) return 'wait'; if (__battle.enemies[0].enraged && !window.shotDone) { window.shotDone = 1; return 'angry'; } const u = [...document.querySelectorAll('.hand .card')].filter((x) => x.style.opacity !== '0'); const e = u[u.length - 1]; for (let k = 0; k < 2; k++) e.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' })); return 'ok'; });
      if (s === 'end') break; if (s === 'angry') { angry = true; await pg.waitForTimeout(200); await pg.screenshot({ path: out + '/b-enraged.png' }); }
      await pg.waitForTimeout(12);
    }
    await pg.screenshot({ path: out + '/c-victory.png' }); console.log('boss turned:', angry, '| ending:', await pg.textContent('.page h1'), '| save cleared:', await pg.evaluate(() => localStorage.getItem('mender.run') === null));
  };
  const small = async () => {
    const pg = await start({ width: 360, height: 640 }, "r.row=4;r.col=r.map[4].findIndex(n=>n.kind==='fight');r.stage='battle';r.patches=['wright','bobbin','pockets']");
    await ready(pg); await pg.waitForTimeout(300); await pg.locator('.hand .card').nth(3).click(); await pg.waitForTimeout(250); await pg.screenshot({ path: out + '/d-small.png' });
    console.log('sideways scroll on small phone:', await pg.evaluate(() => document.documentElement.scrollWidth > innerWidth));
  };
  await Promise.all([boss(), small()]); console.log(failed ? 'FAILED' : 'no page errors'); await br.close();
})();
