// Drives the real game in a browser. Usage: node tools/check.js <outdir> <part>
//   first: a new player's first stage   campaignA / campaignB: stages 1-5 / 6-10 on Auto   hub: heroes, gear, prep
//   fight: panels, arrows, dragging, ultimates   small: a 360x640 phone   frames: cut-in stills
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [out, part] = process.argv.slice(2), url = 'file://' + path.resolve(__dirname, '../index.html');
  const br = await chromium.launch(); let bad = 0; const ok = (n, v) => { if (!v) bad++; console.log(v ? 'ok  ' : 'FAIL', n); };
  const pg = await br.newPage({ viewport: part === 'small' ? { width: 360, height: 640 } : { width: 390, height: 780 } }); pg.setDefaultTimeout(9000);
  pg.on('pageerror', (e) => { bad++; console.log('ERROR', e.message, (e.stack || '').split('\n')[1]); });
  const shot = (n) => pg.screenshot({ path: out + '/' + n + '.png' }), ready = () => pg.waitForFunction(() => !document.querySelector('#app.busy'));
  const seed = async (n, extra, q) => { // a save that has cleared the first n stages, upgraded as a normal player would
    await pg.goto(url + (q || '')); await pg.evaluate(([n, extra]) => { const G = Game, sv = G.newSave(); sv.seed = 42; for (const st of G.LIST.slice(0, n)) { sv.seen['b' + st.id] = 1; G.finish(sv, st.id, false, { over: 'win', turn: 4, fallen: 0 }); for (const i of sv.team) { G.equipBest(sv, i); while (sv.tome > 2 && G.study(sv, i) >= 0); G.train(sv, i, 0); } } new Function('sv', 'G', extra || '')(sv, G); localStorage.setItem('mender.save', JSON.stringify(sv)); }, [n, extra]); await pg.reload(); await pg.click('text=Continue');
  };
  const skip = async () => { while (await pg.locator('.skip').count()) await pg.locator('.skip').click(); };
  const start = async (id) => { await pg.evaluate((i) => __game.prep(i), id); await pg.click('.foot2 >> text=Start'); await skip(); await pg.waitForSelector('.field'); };

  const parts = {
    async first() {
      await pg.goto(url); await pg.waitForSelector('.poster'); await shot('01-title'); await pg.click('text=New game'); await pg.waitForSelector('.talk'); await pg.waitForTimeout(300); await shot('02-narrator');
      for (let i = 0; i < 4; i++) await pg.click('.talk'); await pg.waitForTimeout(400); await shot('03-dialogue'); await skip(); await pg.waitForSelector('.field'); await ready(); await pg.waitForTimeout(300); await shot('04-first-fight');
      ok('two heroes at first', (await pg.locator('.hero').count()) === 2); await pg.reload(); ok('progress is saved', await pg.locator('text=Stage 1-1').count());
    },
    async campaign(from, to) {
      await seed(from, 'localStorage.setItem("mender.auto","on")', '?fast'); let tries = 0; const t0 = Date.now();
      for (let n = from; n < to; n++) {
        const id = '1-' + (n + 1); let won = false;
        if (n >= 7) await pg.evaluate(() => { __game.save.team = [0, 2, 3]; });
        while (!won && tries < 25) { tries++; await start(id); await pg.waitForFunction(() => document.querySelector('.talk') || document.querySelector('.page'), null, { timeout: 25000 }); await skip(); await pg.waitForSelector('.page h1'); won = /clear/.test(await pg.textContent('.page h1')); if (won && [0, 2, 9].includes(n)) { await pg.waitForTimeout(700); await shot('2' + n + '-result'); }
          await pg.evaluate(() => { const sv = __game.save, G = Game; for (const i of sv.team) { G.equipBest(sv, i); while (sv.tome && G.study(sv, i) >= 0); for (const k of [0, 1]) G.train(sv, i, k); } }); }
        ok(id + ' cleared through the screens', won);
      }
      await pg.evaluate(() => __game.storyMap()); await shot('2x-map-' + to); if (to === 10) { ok('hard mode opens', !(await pg.locator('.seg button:has-text("Hard") .ic').count())); await pg.click('.seg >> text=Hard'); ok('hard stage 1 is playable', await pg.locator('.stage.open').count()); }
      console.log('fights', tries, 'in', Math.round((Date.now() - t0) / 1000) + 's');
    },
    async hub() {
      await seed(6, 'sv.coin=3000;sv.silk=12;sv.tome=9;sv.seal=2;const r=new RNG(4);'); await pg.waitForTimeout(200); await shot('30-map'); await pg.click('.nav >> text=Heroes'); await shot('31-heroes'); await pg.click('.hc >> nth=1'); await shot('32-hero');
      const lv = () => pg.evaluate(() => __game.save.heroes[1].lv + __game.save.heroes[1].xp / 1e4), a = await lv(); await pg.click('text=Study a tome'); ok('studying adds experience', (await lv()) > a);
      const p0 = +(await pg.textContent('.pw2 b')); await pg.locator('.sk .btn:not([disabled])').first().click(); ok('training a skill raises power', +(await pg.textContent('.pw2 b')) > p0); await pg.locator('.slots').scrollIntoViewIfNeeded(); await shot('33-hero-gear');
      await pg.click('.slot >> nth=0'); await pg.waitForTimeout(100); await shot('34-pick-gear'); await pg.click('#sheet >> text=Close');
      await pg.evaluate(() => { const h = __game.save.heroes[1]; h.lv = Game.cap(h); h.xp = 0; __game.hero(1); }); await shot('35-cap'); await pg.click('.btn.gold'); ok('ascending raises the cap', await pg.evaluate(() => Game.cap(__game.save.heroes[1]) === 20));
      await pg.evaluate(() => __game.gear()); await shot('36-gear'); const c0 = await pg.evaluate(() => __game.save.coin); await pg.click('.items .ir >> nth=0'); await pg.click('text=Enhance'); ok('enhancing costs coins', (await pg.evaluate(() => __game.save.coin)) < c0); await shot('37-piece'); await pg.click('#sheet >> text=Close');
      await pg.evaluate(() => __game.prep('1-7')); await shot('38-prep'); await pg.locator('.roster').scrollIntoViewIfNeeded(); await shot('39-team');
      ok('chest opens at 10 stars', await pg.evaluate(() => Game.chestState(__game.save, 1, false, 0) === 'ready')); await pg.evaluate(() => __game.storyMap()); await pg.locator('.ch.ready').first().click({ force: true }); ok('chest gives its reward', await pg.locator('#sheet .amt').count()); await pg.click('#sheet >> text=Close');
      for (const [f, n] of [['heroes', 'heroes'], ['storyMap', 'map'], ['gear', 'gear']]) { await pg.evaluate((x) => __game[x](), f); ok('no sideways scroll: ' + n, await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); }
    },
    async fight() {
      await seed(8, 'sv.team=[0,2,3];sv.heroes[3].skill=[2,2,1]'); await start('1-6'); await ready(); await pg.waitForTimeout(250); await shot('40-fight');
      const dmg = pg.locator('.hand .card[aria-label*="Sunder"], .hand .card[aria-label*="Cinder"], .hand .card[aria-label*="Bash"]').first(); await dmg.click(); await pg.waitForTimeout(250); await shot('41-arrows'); ok('type arrows match the rules', await pg.evaluate(() => { const c = document.querySelector('.card.sel'), n = c.getAttribute('aria-label').split(',')[0], hero = __battle.heroes[DATA.HEROES.findIndex((h) => h.name === n)]; return [...document.querySelectorAll('.foe')].every((f, i) => { const e = __battle.edge(hero, __battle.foes()[i]); return f.querySelector('.mark').className === 'mark' + (e > 1 ? ' good' : e < 1 ? ' bad' : ''); }); }));
      await pg.locator('.hero').nth(2).click(); await pg.waitForTimeout(120); await shot('42-hero-panel'); ok('hero panel', (await pg.textContent('#sheet')).includes('Oathbreaker')); await pg.click('#sheet >> text=Close');
      await pg.locator('.foe').first().click(); await pg.waitForTimeout(120); await shot('43-foe-panel'); ok('enemy panel names the type it is weak to', /Weak to (Ember|Thorn|Tide)/.test(await pg.textContent('#sheet'))); await pg.click('#sheet >> text=Close');
      const n0 = await pg.evaluate(() => __battle.actions), c = pg.locator('.hand .card').first(), bx = await c.boundingBox(); await pg.mouse.move(bx.x + 20, bx.y + 40); await pg.mouse.down(); await pg.mouse.move(bx.x + 125, bx.y + 44, { steps: 6 }); await pg.mouse.up(); await pg.waitForTimeout(200); await ready(); ok('dragging a card moves it', (await pg.evaluate(() => __battle.actions)) === n0 - 1);
      await pg.evaluate(() => { __battle.hand.push({ uid: 9001, hero: 3, skill: 2, rank: 1 }); __battle.heroes[3].charge = 5; __battle.actions = 3; const m = __battle.hand.findIndex((x) => x.skill < 2); __battle.freeMove = true; }); await pg.click('text=2x'); ok('2x toggles', await pg.evaluate(() => Kit.double)); await pg.click('text=2x');
      await pg.click('text=Auto'); await pg.waitForSelector('.cutin'); await pg.waitForTimeout(420); await shot('44-auto'); await pg.click('.bar >> text=Auto', { force: true });
      await pg.waitForFunction(() => !document.querySelector('#app.busy'), null, { timeout: 25000 }); await pg.click('.bar >> text=Menu'); await pg.click('text=Leave this fight'); ok('leaving returns to the stage page', await pg.locator('.page >> text=Your team').count());
    },
    async small() {
      await seed(9); await shot('50-map'); await pg.evaluate(() => __game.prep('1-10')); await shot('51-prep'); await pg.click('.foot2 >> text=Start'); await skip(); await pg.waitForSelector('.field'); await ready(); await pg.waitForTimeout(250); await shot('52-boss'); ok('no sideways scroll', await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      await pg.evaluate(() => __game.hero(3)); await shot('53-hero'); ok('no sideways scroll, hero', await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth && document.querySelector('.page').scrollWidth <= innerWidth));
    },
    async frames() {
      await pg.goto(url); await pg.waitForSelector('.poster');
      const slow = await pg.evaluate(() => { // run every animation from first frame to last, at every rank and target count
        const c = document.createElement('canvas'), x = c.getContext('2d'), out = []; c.width = 195; c.height = 105;
        const run = (o) => { const t = performance.now(); for (let i = 0; i <= 60; i++) { const p = i / 60; x.setTransform(1, 0, 0, 1, 0, 0); Cutin.backdrop(x, 195, 105, o, i); Cutin.stage(x, 195, 105, o, i)(p); } const ms = (performance.now() - t) / 61; if (ms > 12) out.push(o.move + ' ' + ms.toFixed(1) + 'ms'); };
        for (const d of DATA.HEROES) for (const s of [...d.skills, d.ult]) for (const rank of [1, 2, 3]) for (const n of [1, 2, 3]) run({ hero: d.id, move: s.icon, rank, ult: s === d.ult, foes: ['rat', 'bat', 'ghost'].slice(0, n), allies: ['odo', 'wren', 'moth', 'pell'].filter((a, i) => i < n || a === d.id) });
        for (const move of ['atk', 'sweep', 'guard', 'summon', 'fray']) for (const angry of [false, true]) for (const n of [1, 2, 3]) run({ villain: true, angry, art: 'castellan', weapon: 'sword', move, big: true, hits: ['odo', 'wren', 'moth'].slice(0, n).map((hero, i) => ({ hero, blocked: i === 0 })) }); return out;
      }); ok('every animation runs to its last frame' + (slow.length ? ', slow: ' + slow : ''), !slow.length);
      await pg.evaluate(() => {
        const M = [['sunder', 2, ['bones'], []], ['horn', 3, [], ['odo', 'moth', 'pell']], ['oath', 1, ['castellan'], [], 1]], wrap = document.createElement('div'); wrap.style.cssText = 'position:fixed;inset:0;z-index:99;background:#000;display:grid;grid-template-columns:repeat(5,390px);gap:4px;width:1970px;align-content:start';
        for (const [move, rank, foes, allies, ult] of M) for (const p of [0.2, 0.38, 0.5, 0.66, 0.8]) { const W = 195, H = 75 + (ult ? 30 : 0), c = document.createElement('canvas'); c.width = W; c.height = H; c.style.cssText = 'width:390px;image-rendering:pixelated'; const x = c.getContext('2d'); x.imageSmoothingEnabled = false; const o = { hero: 'pell', move, rank, foes, allies, ult: !!ult }, k = Math.floor(p * 30); Cutin.backdrop(x, W, H, o, k); Cutin.stage(x, W, H, o, k)(p); wrap.append(c); } document.body.append(wrap);
      }); await pg.setViewportSize({ width: 1970, height: 530 }); await shot('60-pell');
    },
  };
  parts.campaignA = () => parts.campaign(0, 5); parts.campaignB = () => parts.campaign(5, 10);
  try { await parts[part](); } catch (e) { bad++; console.log('STOPPED', e.message.split('\n')[0]); await shot('99-' + part); }
  console.log(bad ? bad + ' problems' : 'all good'); await br.close();
})();
