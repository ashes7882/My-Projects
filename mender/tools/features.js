// Checks the hero panel, the ultimate effect and the cut-ins. Usage: node tools/features.js <outdir> [frames|live|ult|villain|foe|boss]
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const out = process.argv[2], url = 'file://' + path.resolve(__dirname, '../index.html');
  const br = await chromium.launch(); let bad = 0; const ok = (n, v) => { if (!v) bad++; console.log(v ? 'ok  ' : 'FAIL', n); };
  const open = async (q, vp) => { const pg = await br.newPage({ viewport: vp || { width: 390, height: 780 } }); pg.setDefaultTimeout(8000); pg.on('pageerror', (e) => { bad++; console.log('ERROR', e.message); }); await pg.goto(url + q); return pg; };
  const fight = async (pg, edit) => { await pg.evaluate((s) => { const r = Run.newRun(5); r.row = 0; r.stage = 'battle'; new Function('r', s)(r); localStorage.setItem('mender.run', JSON.stringify(r)); }, edit || ''); await pg.reload(); await pg.click('text=Continue'); };
  const ready = (pg) => pg.waitForFunction(() => !document.querySelector('#app.busy'));
  const frames = async () => { // every move at six moments
    const pg = await open(''); await pg.waitForSelector('.poster');
    await pg.evaluate(() => {
      const M = [['odo', 'bash', 2, ['rat'], []], ['odo', 'wall', 1, [], ['odo', 'wren', 'moth']], ['odo', 'gate', 1, ['bones', 'hexer', 'rat'], ['odo'], 1], ['wren', 'needle', 3, ['bones'], []], ['wren', 'drop', 2, ['hexer'], []], ['wren', 'burst', 1, ['castellan2'], [], 1], ['moth', 'flame', 2, ['rat', 'rat', 'rat'], []], ['moth', 'heart', 1, [], ['wren']], ['moth', 'sun', 1, ['bones', 'hexer'], ['odo'], 1]];
      const wrap = document.createElement('div'); wrap.id = 'all'; wrap.style.cssText = 'position:fixed;inset:0;z-index:99;background:#000;display:grid;grid-template-columns:repeat(5,390px);gap:4px;width:1970px';
      for (const [hero, move, rank, foes, allies, ult] of M) for (const p of [0.2, 0.36, 0.52, 0.62, 0.8]) { const W = 195, H = 75 + (ult ? 30 : 0), c = document.createElement('canvas'); c.width = W; c.height = H; c.style.cssText = 'width:390px;image-rendering:pixelated'; const x = c.getContext('2d'); x.imageSmoothingEnabled = false; const o = { hero, move, rank, foes, allies, ult: !!ult }, k = Math.floor(p * 30); Cutin.backdrop(x, W, H, o, k); Cutin.stage(x, W, H, o, k)(p); wrap.append(c); }
      document.body.append(wrap); document.body.style.overflow = 'visible';
    });
    await pg.setViewportSize({ width: 1970, height: 1600 }); await pg.screenshot({ path: out + '/frames.png' });
  };
  const live = async () => {
    const pg = await open(''); await fight(pg, "r.temper={'0-0':1}"); await ready(pg);
    await pg.locator('.hero').first().click(); await pg.waitForTimeout(150); await pg.screenshot({ path: out + '/1-sheet.png' });
    const txt = await pg.textContent('#sheet'); ok('sheet lists health, both skills and the ultimate', ['120/120', 'Gate Bash', 'Hold the Line', 'Portcullis', 'Tempered'].every((s) => txt.includes(s)));
    await pg.click('#sheet >> text=Close'); ok('sheet closes', await pg.locator('#sheet').isHidden());
    await pg.locator('.hand .card').first().click(); await pg.locator('.hand .card').first().click(); await pg.waitForSelector('.cutin'); await pg.waitForTimeout(560); await pg.screenshot({ path: out + '/2-cutin.png' });
    const t = Date.now(); if (await pg.locator('.cutin').count()) await pg.locator('.cutin').click({ force: true }).catch(() => {}); ok('tapping skips a cut-in', (await pg.locator('.cutin').count()) === 0 && Date.now() - t < 500);
  };
  const ult = async () => {
    const pg = await open(''); await fight(pg, "r.patches=['bobbin','quilt']"); await ready(pg);
    // one short of full, then play any of that hero's cards
    const i = await pg.evaluate(() => { const c = __battle.hand.findIndex((x) => x.skill < 2); __battle.heroes[__battle.hand[c].hero].charge = 4; return __battle.hand[c].uid && c; });
    const card = pg.locator('.hand .card').nth(i); await card.click(); await card.click(); await pg.waitForSelector('.banner.gold', { timeout: 6000 }); await pg.waitForTimeout(260); await pg.screenshot({ path: out + '/3-ult-arrives.png' });
    await ready(pg); await pg.waitForTimeout(300); ok('hero stays marked and the card is in hand', (await pg.locator('.hero.ready').count()) === 1 && (await pg.locator('.card.ult').count()) === 1);
    await pg.screenshot({ path: out + '/4-ult-ready.png' }); await pg.locator('.hero.ready').click(); await pg.waitForTimeout(150); await pg.screenshot({ path: out + '/5-sheet-status.png' }); await pg.click('#sheet >> text=Close');
    const u = pg.locator('.card.ult'); await u.click({ force: true }); await u.click({ force: true }); await pg.waitForSelector('.cutin.big'); await pg.waitForTimeout(950); await pg.screenshot({ path: out + '/6-ult-cutin.png' });
    await pg.waitForFunction(() => !document.querySelector('.cutin')); await pg.waitForFunction(() => !document.querySelector('#app.busy') || document.querySelector('.page')); ok('mark clears once the ultimate is used', (await pg.locator('.hero.ready').count()) === 0);
  };
  const villain = async () => { // every boss move at six moments
    const pg = await open(''); await pg.waitForSelector('.poster');
    await pg.evaluate(() => {
      const H3 = (b) => ['odo', 'wren', 'moth'].map((hero, i) => ({ hero, blocked: b && i === 0 })), M = [['atk', 0, [{ hero: 'wren' }]], ['atk', 1, [{ hero: 'odo', blocked: true }]], ['sweep', 0, H3(1)], ['sweep', 1, H3(0)], ['guard', 0, []], ['summon', 0, []], ['summon', 1, []], ['fray', 1, []]];
      const wrap = document.createElement('div'); wrap.style.cssText = 'position:fixed;inset:0;z-index:99;background:#000;display:grid;grid-template-columns:repeat(5,390px);gap:4px;width:1970px;align-content:start';
      for (const [move, angry, hits] of M) for (const p of [0.25, 0.42, 0.52, 0.64, 0.85]) { const big = move === 'atk' || move === 'sweep', W = 195, H = big ? 105 : 75, c = document.createElement('canvas'); c.width = W; c.height = H; c.style.cssText = 'width:390px;image-rendering:pixelated'; const x = c.getContext('2d'); x.imageSmoothingEnabled = false; const o = { villain: true, angry: !!angry, art: angry ? 'castellan2' : 'castellan', weapon: angry ? 'axe' : 'sword', move, hits, big }, k = Math.floor(p * 40); Cutin.backdrop(x, W, H, o, k); Cutin.stage(x, W, H, o, k)(p); wrap.append(c); }
      document.body.append(wrap); document.body.style.overflow = 'visible';
    });
    await pg.setViewportSize({ width: 1970, height: 1500 }); await pg.screenshot({ path: out + '/frames-boss.png' });
  };
  const foe = async () => {
    const pg = await open(''); await fight(pg); await ready(pg); const f = pg.locator('.foe');
    await f.nth(1).click(); ok('first tap aims without opening a panel', (await pg.locator('#sheet').isHidden()) && (await f.nth(1).getAttribute('class')).includes('aim')); await pg.screenshot({ path: out + '/7-aim.png' });
    await f.nth(1).click(); await pg.waitForTimeout(150); await pg.screenshot({ path: out + '/8-foe.png' });
    const same = await pg.evaluate(() => { const e = __battle.enemies[1], t = document.querySelector('#sheet').textContent; return t.includes(e.intent.name) && t.includes(e.hp + '/' + e.max) && __battle.moveList(e).every((m) => t.includes(m.name)); }); ok('panel shows health, next move and every move', same);
    await pg.click('#sheet >> text=Close');
  };
  const boss = async () => {
    const pg = await open(''); await fight(pg, "r.row=6;r.col=0;r.party.forEach(p=>{p.max=p.hp=600})"); await ready(pg);
    await pg.locator('.foe').first().click(); await pg.waitForTimeout(150); await pg.screenshot({ path: out + '/9-boss-sheet.png' }); await pg.click('#sheet >> text=Close');
    await pg.click('text=End turn'); await pg.waitForSelector('.cutin.vs'); await pg.waitForTimeout(800); await pg.screenshot({ path: out + '/a-boss-cutin.png' });
    await ready(pg); ok('the hit lands after the cut-in', await pg.evaluate(() => __battle.heroes.some((h) => h.hp === 600 - 55)));
    await pg.evaluate(() => { const e = __battle.enemies[0]; e.hp = 324; __battle.hurt(e, 10); __battle.flush(); __battle.plan(e); }); // force the second form's opening move
    await pg.click('text=End turn'); await pg.waitForSelector('.cutin.vs p'); ok('second form uses its new move', (await pg.textContent('.cutin.vs p')) === 'Red Harvest'); await ready(pg);
    await pg.click('text=Menu'); await pg.click('text=Attack cut-ins: on'); await pg.click('#sheet >> text=Close'); await pg.click('text=End turn'); await pg.waitForTimeout(500); ok('menu switch turns boss cut-ins off', (await pg.locator('.cutin').count()) === 0); await ready(pg);
  };
  const parts = { frames, live, ult, villain, foe, boss }, only = process.argv[3];
  await Promise.all(only ? [parts[only]()] : Object.values(parts).map((f) => f())); console.log(bad ? bad + ' problems' : 'all good'); await br.close();
})();
