// Drives the real game in a browser. Usage: node tools/check.js <outdir> <part>
//   first: a new player's first stage   campaignA to campaignD: five stages each, on Auto   ink: the dark, Quill, chapters   hub: heroes, gear, prep
//   fight: panels, arrows, dragging, ultimates   small: a 360x640 phone   hd: the cards up close   real, moth: the 3D cut-ins   frames: cut-in stills
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [out, part] = process.argv.slice(2), url = 'file://' + path.resolve(__dirname, '../mender.html');
  const br = await chromium.launch(); let bad = 0; const ok = (n, v) => { if (!v) bad++; console.log(v ? 'ok  ' : 'FAIL', n); };
  const pg = await br.newPage({ viewport: part === 'small' ? { width: 360, height: 640 } : { width: 390, height: 780 } , deviceScaleFactor: part === 'hd' ? 3 : 1 }); pg.setDefaultTimeout(9000);
  pg.on('pageerror', (e) => { bad++; console.log('ERROR', e.message, (e.stack || '').split('\n')[1]); });
  const shot = (n) => pg.evaluate(() => document.getAnimations().forEach((a) => { const t = a.effect && a.effect.getComputedTiming(); if (t && t.iterations !== Infinity) a.finish(); })).catch(() => {}).then(() => pg.screenshot({ path: out + '/' + n + '.png' })), ready = () => pg.waitForFunction(() => !document.querySelector('#app.busy'));
  const seed = async (n, extra, q) => { // a save that has cleared the first n stages, upgraded as a normal player would
    await pg.goto(url + (q || '')); await pg.evaluate(([n, extra]) => { const G = Game, sv = G.newSave(); sv.seed = 42; for (const st of G.LIST.slice(0, n)) { sv.seen['b' + st.id] = 1; G.finish(sv, st.id, false, { over: 'win', turn: 4, fallen: 0 }); for (const i of sv.team) { G.equipBest(sv, i); while (sv.tome > 2 && G.study(sv, i) >= 0); G.train(sv, i, 0); G.ascend(sv, i); } } new Function('sv', 'G', extra || '')(sv, G); localStorage.setItem('mender.save', JSON.stringify(sv)); }, [n, extra]); await pg.reload(); await pg.click('text=Continue');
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
        const id = await pg.evaluate((i) => Game.LIST[i].id, n); let won = false;
        if (n >= 7) await pg.evaluate((n) => { __game.save.team = n > 12 ? [[1, 2, 4], [0, 3, 4]][n % 2] : [0, 2, 3]; }, n);
        while (!won && tries < 14) { tries++; await start(id); await pg.waitForFunction(() => document.querySelector('.talk') || document.querySelector('.page'), null, { timeout: 25000 }); await skip(); await pg.waitForSelector('.page h1'); won = /clear/.test(await pg.textContent('.page h1')); if (won && [0, 2, 9, 12, 19].includes(n)) { await pg.waitForTimeout(700); await shot('2' + n + '-result'); }
          await pg.evaluate(() => { const sv = __game.save, G = Game; for (const i of sv.team) { G.equipBest(sv, i); G.ascend(sv, i); while (sv.tome && G.study(sv, i) >= 0); for (const k of [0, 1]) G.train(sv, i, k); } }); }
        ok(id + ' cleared through the screens', won);
      }
      await pg.evaluate(() => __game.storyMap()); await shot('2x-map-' + to); if (to % 10 === 0) { ok('hard mode opens', !(await pg.locator('.seg button:has-text("Hard") .ic').count())); await pg.click('.seg >> text=Hard'); ok('hard stage 1 is playable', await pg.locator('.stage.open').count()); }
      console.log('fights', tries, 'in', Math.round((Date.now() - t0) / 1000) + 's');
    },
    async hub() {
      await seed(6, 'sv.coin=3000;sv.silk=12;sv.tome=9;sv.seal=2;const r=new RNG(4);'); await pg.waitForTimeout(200); await shot('30-map'); await pg.click('.nav >> text=Heroes'); await shot('31-heroes'); await pg.click('.hc >> nth=1'); await shot('32-hero');
      const lv = () => pg.evaluate(() => __game.save.heroes[1].lv + __game.save.heroes[1].xp / 1e4), a = await lv(); await pg.click('text=Study a tome'); ok('studying adds experience', (await lv()) > a);
      const p0 = +(await pg.textContent('.pw2 b')); await pg.click('.tabs9 >> text=Cards'); await pg.locator('.sk .btn:not([disabled])').first().click(); ok('training a skill raises power', +(await pg.textContent('.pw2 b')) > p0); await pg.click('.tabs9 >> text=Gear'); await shot('33-hero-gear');
      await pg.click('.socket >> nth=0'); await pg.waitForTimeout(100); await shot('34-pick-gear'); await pg.click('#sheet >> text=Close');
      await pg.evaluate(() => { const h = __game.save.heroes[1]; h.lv = Game.cap(h); h.xp = 0; __game.hero(1); }); await shot('35-cap'); await pg.click('.btn.gold'); ok('ascending raises the cap', await pg.evaluate(() => Game.cap(__game.save.heroes[1]) === 20));
      await pg.evaluate(() => __game.gear()); await shot('36-gear'); const c0 = await pg.evaluate(() => __game.save.coin); await pg.click('.cell9 >> nth=0'); await pg.click('#sheet .btn:has-text("Upgrade")'); ok('enhancing costs coins', (await pg.evaluate(() => __game.save.coin)) < c0); await shot('37-piece'); await pg.click('#sheet >> text=Close');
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
    async ink() {
      await seed(10); await shot('70-map-ready'); ok('continue opens the newest chapter', await pg.evaluate(() => __game.chap === 2)); await pg.click('.turn.prev'); ok('back to chapter 1', await pg.evaluate(() => __game.chap === 1 && !document.body.classList.contains('ink'))); await shot('71-map-one'); await pg.click('.turn.next');
      await pg.evaluate(() => { __game.save.seen = {}; __game.prep('2-3'); }); await seed(12, 'sv.seen={};sv.team=[0,1,2]'); await pg.evaluate(() => __game.prep('2-3')); await shot('72-prep'); await pg.click('.foot2 >> text=Start'); for (let i = 0; i < 2; i++) await pg.click('.talk'); await pg.waitForTimeout(400); await shot('73-talk'); await skip(); await pg.waitForSelector('.field'); await ready(); await pg.waitForTimeout(300); await shot('74-dark');
      ok('every enemy starts hidden', await pg.evaluate(() => [...document.querySelectorAll('.foe')].every((f) => f.classList.contains('dark') && f.querySelector('.intent').textContent === '?' && f.querySelector('.name').textContent === 'Something')));
      await pg.locator('.foe').first().click(); ok('hidden enemy panel gives nothing away', (await pg.textContent('#sheet')).includes('cannot see')); await pg.click('#sheet >> text=Close');
      const play = async (pick) => { const i = await pg.evaluate((src) => __battle.hand.findIndex(new Function('c', 'return ' + src)), pick); if (i < 0) return false; const id = await pg.evaluate((i) => { const c = __battle.hand[i], s = __battle.stats(c); return DATA.HEROES[c.hero].name + ', ' + s.name; }, i); const el = pg.locator('.hand .card[aria-label^="' + id + '"]').first(); await el.click(); await el.click(); await pg.waitForTimeout(250); await ready(); return true; };
      await pg.evaluate(() => { __battle.enemies.forEach((e) => { e.hp = e.max = 900; }); }); const one = await play('c.hero === 1'); ok('a hit lights only its target', !one || (await pg.locator('.foe.dark').count()) === (await pg.locator('.foe').count()) - 1); await shot('75-one-lit');
      const lamp = await play('c.hero === 2'); ok('an Ember card lights them all', !lamp || (await pg.locator('.foe.dark').count()) === 0); await shot('76-lit');
      await pg.evaluate(() => { __battle.enemies.forEach((e) => { e.intent = { name: 'x', k: 'snuff', v: 1 }; }); }); await pg.click('text=End turn', { force: true }); await pg.waitForTimeout(400); await pg.waitForFunction(() => !document.querySelector('#app.busy'), null, { timeout: 20000 }); ok('snuffing hides them again', (await pg.locator('.foe.dark').count()) === (await pg.locator('.foe').count()));
      await seed(19, 'sv.team=[1,2,4]'); await start('2-10'); await ready(); await pg.waitForTimeout(200); await shot('77-boss-dark'); await play('c.hero === 2'); await shot('78-boss-lit');
      const k = await pg.evaluate(() => { const b = __battle; b.actions = 3; const i = b.hand.findIndex((c) => c.hero === 4 && c.skill === 1); if (i >= 0) return i; b.hand[0] = { uid: b.hand[0].uid, hero: 4, skill: 1, rank: 2 }; return 0; });
      const r = await pg.evaluate((k) => { const b = __battle, before = b.hand.filter((_, i) => i !== k).reduce((n, c) => n + (c.skill < 2 ? 2 ** (c.rank - 1) : 0), 0); b.play(k); return [before, b.hand.reduce((n, c) => n + (c.skill < 2 ? 2 ** (c.rank - 1) : 0), 0)]; }, k); ok('Redraw makes the hand stronger', r[1] > r[0]);
      await pg.evaluate(() => __game.heroes()); await shot('79-heroes'); await pg.evaluate(() => __game.hero(4)); await shot('80-quill');
    },
    async hd() { // close look at the cards at a phone's real resolution
      await seed(8, 'sv.team=[1,2,3]'); await start('1-6'); await ready(); await pg.waitForTimeout(500); await shot('90-hand');
      const sharp = await pg.evaluate(() => [...document.querySelectorAll('.card .art')].every((c) => c.width >= c.clientWidth * Math.min(3, devicePixelRatio))); ok('card art is drawn at full screen resolution', sharp);
      await pg.locator('.hand .card').nth(2).click(); await pg.waitForTimeout(300); await shot('91-picked');
    },
    moth: () => parts.real('moth'),
    async busts() { // cut-ins made from close-ups, moment by moment
      await pg.goto(url); await pg.waitForSelector('.poster'); 
      await pg.evaluate(async () => { const U = { wren: 'burst', pell: 'oath', quill: 'page' }, L = []; for (const n of Object.keys(Cut3D.FACES)) for (const m of Cut3D.SHOTS[n] ? Object.keys(Cut3D.SHOTS[n]) : ['atk', 'sweep', 'guard']) L.push(Cut3D.SHOTS[n] ? { hero: n, move: m, rank: 1, ult: m === U[n] } : { villain: true, art: n, move: m }); for (const o of L) Cut3D.ready(o); while (!L.every((o) => Cut3D.ready(o))) await new Promise((r) => setTimeout(r, 60)); const wrap = document.createElement('div'); wrap.style.cssText = 'position:fixed;inset:0;z-index:99;background:#000;display:grid;grid-template-columns:repeat(6,260px);gap:3px;align-content:start'; for (const o of L) for (const p of [0.2, 0.43, 0.5, 0.56, 0.68, 0.92]) { const c = document.createElement('canvas'); c.width = 780; c.height = 472; c.style.width = '260px'; const x = c.getContext('2d'), m = Cut3D.plan(o); x.scale(2, 2); Cut3D.frame(x, 390, 236, o, m, p, p * m.ms); wrap.append(c); } document.body.append(wrap); wrap.dataset.n = L.length; });
      const n = +(await pg.getAttribute('body > div[data-n]', 'data-n')); await pg.setViewportSize({ width: 1580, height: n * 161 }); await shot('97-busts'); ok(n + ' close-up cut-ins draw', n > 0);
    },
    async real(hero = 'odo') { // the 3D cut-ins, frame by frame, then one played for real
      await pg.goto(url); await pg.waitForSelector('.poster'); await pg.evaluate((h) => { window.REAL = h; Cut3D.warm(h); }, hero); await pg.waitForFunction(() => Object.keys(Cut3D.SHOTS[REAL]).every((move) => Cut3D.ready({ hero: REAL, move }))); ok('3D renders load', true);
      await pg.evaluate(() => { const wrap = document.createElement('div'); wrap.style.cssText = 'position:fixed;inset:0;z-index:99;background:#000;display:grid;grid-template-columns:repeat(4,390px);gap:4px;width:1572px;align-content:start'; const hero = window.REAL; for (const [move, ps] of hero === 'moth' ? [['flame', [0.05, 0.3, 0.42, 0.47, 0.5, 0.56, 0.7, 0.92]], ['heart', [0.12, 0.35, 0.6, 0.85]], ['sun', [0.05, 0.3, 0.4, 0.44, 0.5, 0.6, 0.75, 0.95]]] : [['bash', [0.05, 0.3, 0.4, 0.44, 0.48, 0.55, 0.6, 0.9]], ['wall', [0.2, 0.44, 0.6, 0.8]], ['gate', [0.05, 0.3, 0.4, 0.44, 0.47, 0.55, 0.7, 0.95]]]) for (const p of ps) { const c = document.createElement('canvas'); c.width = 780; c.height = 472; c.style.width = '390px'; const x = c.getContext('2d'); x.scale(2, 2); const o = { hero, move, rank: move === 'bash' || move === 'flame' ? 2 : 1, ult: move === 'gate' || move === 'sun' }; Cut3D.frame(x, 390, 236, o, Cut3D.plan(o), p, p * (Cut3D.plan(o).ms || 1650)); wrap.append(c); } document.body.append(wrap); }); await pg.setViewportSize({ width: 1572, height: 1200 }); await shot('95-' + hero); await pg.setViewportSize({ width: 390, height: 780 });
      await seed(8, 'sv.team=[0,2,3]'); await start('1-6'); await ready(); const c = pg.locator('.hand .card[aria-label^="' + (hero === 'odo' ? 'Odo' : 'Moth') + '"]').first(); if (await c.count()) { await c.click(); await c.click(); await pg.waitForSelector('.cutin.real'); await pg.waitForTimeout(700); await shot('96-' + hero); ok('a real fight uses it', true); await pg.waitForFunction(() => !document.querySelector('.cutin')); }
      const fps = await pg.evaluate(async (hero) => { let n = 0, run = true; const t = performance.now(), k = () => { if (run) { n++; requestAnimationFrame(k); } }; requestAnimationFrame(k); await Cutin.play(document.querySelector('.field'), { hero: hero, name: 'x', move: hero === 'odo' ? 'gate' : 'sun', rank: 1, ult: true, foes: [], allies: [], speed: 1, sound() {} }); run = false; return Math.round(n / ((performance.now() - t) / 1000)); }, hero); console.log('frames a second', fps); ok('smooth', fps > 40);
    },
    async small() {
      await seed(9); await shot('50-map'); await pg.evaluate(() => __game.prep('1-10')); await shot('51-prep'); await pg.click('.foot2 >> text=Start'); await skip(); await pg.waitForSelector('.field'); await ready(); await pg.waitForTimeout(250); await shot('52-boss'); ok('no sideways scroll', await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      await pg.evaluate(() => __game.hero(3)); await shot('53-hero'); ok('no sideways scroll, hero', await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth && document.querySelector('.page').scrollWidth <= innerWidth));
    },
    async frames() {
      await pg.goto(url); await pg.waitForSelector('.poster');
      const slow = await pg.evaluate(() => { // run every animation from first frame to last, at every rank and target count
        const c = document.createElement('canvas'), x = c.getContext('2d'), out = []; c.width = 195 * Cutin.FINE; c.height = 105 * Cutin.FINE;
        const run = (o) => { for (let i = 0; i <= 60; i += 3) { x.setTransform(Cutin.FINE, 0, 0, Cutin.FINE, 0, 0); Cutin.stage(x, 195, 105, o, i)(i / 60); } const t = performance.now(); for (let i = 0; i <= 60; i++) { const p = i / 60; x.setTransform(Cutin.FINE, 0, 0, Cutin.FINE, 0, 0); Cutin.backdrop(x, 195, 105, o, i); Cutin.stage(x, 195, 105, o, i)(p); x.getImageData(0, 0, 1, 1); /* wait for the drawing to finish */ } const ms = (performance.now() - t) / 61; if (ms > 16) out.push(o.move + ' ' + ms.toFixed(1) + 'ms'); };
        for (const d of DATA.HEROES) for (const s of [...d.skills, d.ult]) for (const rank of [1, 2, 3]) for (const n of [1, 2, 3]) run({ hero: d.id, move: s.icon, rank, ult: s === d.ult, foes: ['rat', 'bat', 'ghost'].slice(0, n), allies: ['odo', 'wren', 'moth', 'pell'].filter((a, i) => i < n || a === d.id) });
        for (const move of ['atk', 'sweep', 'guard', 'summon', 'fray', 'snuff']) for (const angry of [false, true]) for (const n of [1, 2, 3]) run({ villain: true, angry, art: 'castellan', weapon: 'sword', move, big: true, hits: ['odo', 'wren', 'moth'].slice(0, n).map((hero, i) => ({ hero, blocked: i === 0 })) }); return out;
      }); ok('every animation runs to its last frame' + (slow.length ? ', slow: ' + slow : ''), !slow.length);
      await pg.evaluate(() => {
        const M = [['sunder', 2, ['bones'], []], ['horn', 3, [], ['odo', 'moth', 'pell']], ['oath', 1, ['castellan'], [], 1]], wrap = document.createElement('div'); wrap.style.cssText = 'position:fixed;inset:0;z-index:99;background:#000;display:grid;grid-template-columns:repeat(5,390px);gap:4px;width:1970px;align-content:start';
        for (const [move, rank, foes, allies, ult] of M) for (const p of [0.2, 0.38, 0.5, 0.66, 0.8]) { const W = 195, H = 75 + (ult ? 30 : 0), c = document.createElement('canvas'); c.width = W * Cutin.FINE; c.height = H * Cutin.FINE; c.style.cssText = 'width:390px'; const x = c.getContext('2d'); x.scale(Cutin.FINE, Cutin.FINE); const o = { hero: 'pell', move, rank, foes, allies, ult: !!ult }, k = Math.floor(p * 30); Cutin.backdrop(x, W, H, o, k); Cutin.stage(x, W, H, o, k)(p); wrap.append(c); } document.body.append(wrap);
      }); await pg.setViewportSize({ width: 1970, height: 530 }); await shot('60-pell');
      await pg.evaluate(() => { document.body.lastElementChild.remove(); const wrap = document.createElement('div'); wrap.style.cssText = 'position:fixed;inset:0;z-index:99;background:#555;display:grid;grid-template-columns:repeat(5,390px);gap:4px;width:1970px;align-content:start'; const H3 = ['odo', 'wren', 'quill'].map((hero, i) => ({ hero, blocked: i === 0 })), V = (move, angry, hits) => ({ villain: true, ink: true, angry, art: angry ? 'copyist2' : 'copyist', weapon: angry ? 'feather2' : 'feather', minion: 'inkling', move, hits: hits || [], big: move === 'atk' || move === 'sweep' });
        const M = [{ hero: 'quill', move: 'blot', rank: 2, foes: ['hatch'], allies: [] }, { hero: 'quill', move: 'pen', rank: 3, foes: [], allies: [] }, { hero: 'quill', move: 'page', rank: 1, ult: true, foes: ['squid', 'comma', 'footnote'], allies: [] }, V('atk', false, H3.slice(1, 2)), V('sweep', true, H3), V('snuff', false), V('snuff', true), V('summon', false), V('fray', true), V('guard', false)];
        for (const o of M) for (const p of [0.22, 0.4, 0.52, 0.66, 0.85]) { const W = 195, H = 75 + (o.ult || o.big ? 30 : 0), c = document.createElement('canvas'); c.width = W * Cutin.FINE; c.height = H * Cutin.FINE; c.style.cssText = 'width:390px'; const x = c.getContext('2d'); x.scale(Cutin.FINE, Cutin.FINE); const k = Math.floor(p * 30); Cutin.backdrop(x, W, H, o, k); Cutin.stage(x, W, H, o, k)(p); wrap.append(c); } document.body.append(wrap); });
      await pg.setViewportSize({ width: 1970, height: 1720 }); await shot('61-ink');
    },
  };
  parts.campaignA = () => parts.campaign(0, 5); parts.campaignB = () => parts.campaign(5, 10); parts.campaignC = () => parts.campaign(10, 15); parts.campaignD = () => parts.campaign(15, 20);
  try { await parts[part](); } catch (e) { bad++; console.log('STOPPED', e.message.split('\n')[0]); await shot('99-' + part); }
  console.log(bad ? bad + ' problems' : 'all good'); await br.close();
})();
