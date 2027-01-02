// The battle screen. The rules live in battle.js; this shows them and passes on what the player does.
(function (g) {
  const D = g.DATA, A = g.Art, K = g.Kit, { app, calm, snd, wait, h, btn, show } = K;

  // Runs one battle on screen. o: { battle, title, place, tips, onEnd(battle), onLeave() }
  function play_(o_) {
    const b = o_.battle, tips = o_.tips || []; K.theme(b.dark && !(g.STORY && g.STORY.LAMP) ? 2 : 1); const SNAP = g.STORY && g.STORY.SNAP;
    const field = h('div', 'field'), foes = h('div', 'row'), team = h('div', 'row'), dock = h('div', 'dock');
    foes.id = 'foes'; team.id = 'team';
    const info = h('div', 'info'), hand = h('div', 'hand'), ctl = h('div', 'ctl'), weave = h('div', 'weave'), tip = h('p'), end = btn('btn', 'End turn', () => act(() => b.endTurn()));
    ctl.append(weave, tip, end); dock.append(info, hand, ctl);
    const beam = h('div', 'trap beam'); beam.hidden = b.beam === null || b.beam === undefined; const beamOn = () => { if (beam.hidden || b.beam === null || b.beam === undefined) return; const n = b.nextLight(); beam.innerHTML = A.icon('burst') + 'In the light: ' + D.HEROES[b.beam].name + (n !== b.beam ? '<small>Next: ' + D.HEROES[n].name + '</small>' : ''); for (const o of units.values()) if (o.u.side === 'hero') { const on = o.u.i === b.beam && o.u.alive; if (on === !!o.cone) continue; if (on) { o.cone = h('i', 'cone'); o.body.prepend(o.cone); } else { o.cone.remove(); o.cone = null; } } };
    // The light that goes from mirror to mirror: who it is on, and what it will do to them
    const glareOn = () => { if (!b.glare) return; const u = b.glare.on, foe9 = u && u.side === 'enemy'; beam.hidden = false; beam.classList.add('glare9'); beam.classList.toggle('theirs', !!foe9); beam.innerHTML = A.icon('burst') + (u ? 'In the light: ' + (foe9 ? D.ENEMIES[u.kind] : D.HEROES[u.i]).name + '<small>' + (foe9 ? 'Burns it for ' : 'Burns for ') + b.burn + ' when your turn ends</small>' : 'The light is turning'); for (const o of units.values()) { if (o.u.side === 'ward') continue; const on = o.u === u && o.u.alive; if (on === !!o.cone) continue; if (on) { o.cone = h('i', 'cone cold9'); o.body.prepend(o.cone); } else { o.cone.remove(); o.cone = null; } } };
    // The wild falcon goes round over everybody's heads. Its chip says whether it is free.
    const wildTag = h('div', 'trap beam wildtag'), wild = h('div', 'wild'); wildTag.hidden = !b.bird; if (b.bird) { wild.append(K.bare(() => g.Scene.figure('falcon', 1.7))); if (wild.firstChild.aloft) wild.firstChild.aloft(); } const birdOn = () => { if (b.wing) { wildTag.hidden = wild.hidden = false; wildTag.innerHTML = A.icon('falcon') + 'The falcon<small>Strikes with every card</small>'; wild.classList.remove('gone'); if (!wild.firstChild) { wild.append(K.bare(() => g.Scene.figure('falcon', 1.7))); if (wild.firstChild.aloft) wild.firstChild.aloft(); } field.classList.add('snapping'); } if (!b.bird) return; const by = b.bird.held && b.enemies.find((x) => x.uid === b.bird.held); wildTag.innerHTML = A.icon('falcon') + (by ? 'In the net<small>Beat the ' + D.ENEMIES[by.kind].name + '</small>' : 'The falcon<small>Hits whoever you hit last</small>'); wildTag.classList.toggle('held', !!by); wild.classList.toggle('gone', !!by); for (const o of units.values()) if (o.u.side === 'enemy') { const on = !!by && by.uid === o.u.uid; if (on === !!o.has9) continue; if (on) { o.has9 = h('div', 'netted'); o.has9.append(K.bare(() => g.Scene.figure('falcon', 1.15))); o.body.append(o.has9); } else { o.has9.remove(); o.has9 = null; } } };
    // The sea. The tide: which cards it will take; the deck: who is standing uphill
    const sea = h('div', 'trap beam tide9'); const says9 = b.waves.flat().some((k) => D.ENEMIES[k].copies); sea.hidden = !b.tide && b.deck === null && !b.air && !says9; const seaOn = (v) => { if (b.air) { const n = b.air.v; sea.classList.toggle('down9', n < 4); sea.innerHTML = A.icon('under') + 'Air ' + n; } else if (says9) sea.innerHTML = A.icon('echo') + 'Last card'; else if (b.tide) { const n = b.wet.length; sea.innerHTML = A.icon('seventh') + (n ? '-' + n + (n > 1 ? ' cards' : ' card') : '-0 cards'); } else if (b.deck !== null && b.deck !== undefined) { const up = (v || b.deck) > 0; sea.classList.toggle('down9', !up); sea.innerHTML = A.icon('up') + (up ? 'You +33%' : 'They +33%') + '<small>Next: ' + (up ? 'they' : 'you') + '</small>'; field.classList.toggle('roll-a', up); field.classList.toggle('roll-b', !up); } };
    const trap = h('div', 'trap'); trap.hidden = !b.trap; if ((b.trap && SNAP) || !beam.hidden || !sea.hidden || b.bird || b.glare) field.classList.add('snapping');
    const waveTag = h('div', 'wave'); const waves = () => { waveTag.textContent = b.waves.length > 1 ? 'Wave ' + (b.wave + 1) + ' of ' + b.waves.length : ''; waveTag.classList.toggle('left', b.enemies.length > 1 && b.enemies[b.enemies.length - 1].kind === 'bail'); }; waves();
    field.append(K.room(o_.seed || 3, o_.place), waveTag, trap, beam, sea, wildTag, wild, foes, team); wild.hidden = !b.bird; const burst = g.Scene.vfx(field);
    const autoB = btn('tog' + (K.auto ? ' on' : ''), 'Auto', () => { K.auto = !K.auto; autoB.classList.toggle('on', K.auto); robot(); }), fastB = btn('tog' + (K.double ? ' on' : ''), '2x', () => { K.double = !K.double; fastB.classList.toggle('on', K.double); });
    show(K.bar(o_.title, autoB, fastB, btn('', 'Menu', () => K.menu(btn('btn alt', 'Leave this fight <small>You keep nothing from it</small>', () => { K.close(); o_.onLeave(); })))), field, dock);

    if (g.Living) g.Living.mood = o_.place === 'breakwater' ? 'sea' : '';
    const told = {}; let busy = true, sel = null, target = null, cards = new Map(), order = [];
    const units = new Map(), key = (e) => (e.hero !== undefined ? 'h' + e.hero : 'e' + e.uid);
    // A place with real depth (js/arena.js), where there is one and the phone can draw it: the field fills the screen, and the cards lie over it. From behind only if everybody in the team has been drawn from behind.
    const arena = o_.arena && g.Arena && g.Arena.can(o_.arena) ? g.Arena.stage(field, { name: o_.arena, units: () => [...units.values()], calm, still: () => !K.sheet.hidden, high: () => { const r = dock.getBoundingClientRect(), f = field.getBoundingClientRect(); return f.height ? Math.min(0.56, (f.bottom - r.top + 116) / f.height) : 0.3; }, top: () => 62, aim: () => (busy ? null : units.get('e' + target)) }) : null, L9 = g.Living, backs = !!arena && !!L9 && b.heroes.filter((x) => !x.out).every((x) => L9.canBack(D.HEROES[x.i].id));
    const closeUp = (f) => (arena && L9 && L9.closeUp ? L9.closeUp(f) : f()); // our side stands right in front of the camera there
    if (arena) { app.classList.add('arena9'); field.classList.add('deep9'); }

    function addUnit(u) {
      const hero = u.side === 'hero', d = hero ? D.HEROES[u.i] : D.ENEMIES[u.kind], el = h('div', 'unit ' + (hero ? 'hero' : 'foe'));
      const o = { el, u, hp: u.hp, shield: u.shield, bleed: 0, charge: u.charge || 0, stun: false, taunt: false, ready: false, lit: hero || b.seen(u), art: hero ? d.id : K.artOf(u.kind) };
      o.intent = h('div', 'intent'); o.tags = h('div', 'tags'); o.body = h('div', 'body'); o.bar = h('div', 'hp', '<i></i><b></b><u></u>'); o.pips = h('div', 'pips', '<i></i>'.repeat(D.ULT_COST));
      o.spr = hero ? closeUp(() => (backs ? L9.behind(() => A.sprite(o.art, 3.9)) : A.sprite(o.art, b.size === 1 && !arena ? 5.1 : 3.9))) : K.bare(() => A.sprite(o.art, d.boss ? d.size || 4.3 : d.elite ? 4.2 : b.size === 1 && !arena ? 4 : 3.5)); o.body.append(o.spr);
      if (hero) {
        o.body.prepend(h('div', 'aura')); o.rdy = h('div', 'rdy', 'Ultimate ready');
        el.append(o.tags, o.body, h('div', 'name', K.type(d.type) + d.name), o.bar, o.pips, o.rdy);
        el.tabIndex = 0; el.setAttribute('role', 'button'); el.setAttribute('aria-label', d.name + ': health, status and abilities');
        el.onclick = () => { snd('tap'); heroSheet(o); }; el.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); el.click(); } };
      }
      else { o.name = h('div', 'name', K.type(b.typeOf(u)) + d.name); o.mark = h('div', 'mark'); o.body.append(o.mark); el.append(o.intent, o.tags, o.body, o.name, o.bar);
        el.tabIndex = 0; el.setAttribute('role', 'button'); el.setAttribute('aria-label', d.name + ': tap to aim, tap again for details');
        el.onclick = () => { // first tap aims, a second tap opens the details
          if (o.hp <= 0) return; snd('tap');
          if (target === u.uid) return foeSheet(o);
          if (busy) return; target = u.uid; refresh(); if (sel === null) say(d.name, 'Aiming here. Tap it again for details.');
        };
        el.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); el.click(); } }; }
      if (d.cross) el.classList.add('crossing'); (hero ? team : foes).append(el); units.set(hero ? 'h' + u.i : 'e' + u.uid, o); paint(o); if (arena) arena.places();
    }
    // Somebody to look after stands with the team. Lights instead of health, twelve of them.
    function addWard() {
      const w = b.ward, d = D.WARDS[w.kind], el = h('div', 'unit hero ward w-' + w.kind), o = { el, u: w, hp: 0 }; o.tags = h('div', 'tags'); o.body = h('div', 'body'); o.spr = closeUp(() => A.sprite(d.art || w.kind, 3.9)); o.body.append(o.spr); o.lamps = h('div', 'lamps', '<i></i>'.repeat(Math.min(12, w.max))); o.count = h('b'); const row = h('div', 'lit'); row.append(o.count, o.lamps);
      el.append(o.tags, o.body, h('div', 'name', d.name.replace(/^The /, '')), row); el.tabIndex = 0; el.setAttribute('role', 'button'); el.onclick = () => { snd('tap'); wardSheet(); }; el.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); el.click(); } };
      const first = team.children[1]; team.insertBefore(el, first || null); units.set('ward', o); lamps(w.lights); if (arena) arena.places();
    }
    function lamps(n) { const o = units.get('ward'); const per = o.u.max / o.lamps.children.length; [...o.lamps.children].forEach((p, i) => p.classList.toggle('on', n >= Math.round((i + 1) * per) || (i === 0 && n > 0))); o.count.textContent = n + '/' + o.u.max; o.el.classList.toggle('low', n < 3); if (o.spr.lights) o.spr.lights(n); o.el.setAttribute('aria-label', D.WARDS[o.u.kind].name + ': ' + n + ' of ' + o.u.max + ' ' + D.WARDS[o.u.kind].a + 's'); }
    const W9 = () => D.WARDS[b.ward.kind], many = (n) => n + ' ' + W9().a + (n === 1 ? '' : 's'); // how the one we look after is talked about
    function wardSheet() {
      const w = b.ward, d = D.WARDS[w.kind], box = h('div', 'who'), top = h('div', 'top'), pic = h('div', 'pic'), side = h('div'), prey = b.foes().filter((e) => !e.stun && e.intent && (e.intent.k === 'sweep' || e.intent.target === 'ward')), n = prey.reduce((s, e) => s + b.dims(e), 0); box.style.setProperty('--c2', d.burns || d.goal ? '#8a3f1f' : '#2f6a86'); pic.append(A.sprite(d.art || w.kind, 2.9)); if (pic.firstChild.lights) pic.firstChild.lights(w.lights);
      side.append(h('p', 'ln', A.icon('light') + (d.goal ? 'Light all ' + w.max : 'Look after it')), h('p', 'small', w.lights + ' of ' + w.max + ' ' + d.a + 's')); top.append(pic, side);
      const st = d.goal ? [['burst', 'All ' + w.max, 'When every chimney is lit, the fight is won, whoever is still standing.'], ['warm', 'Anything warm', 'Firefly Jar, Night Light and Warm Hands light ' + d.kindle[0] + ', ' + d.kindle[1] + ' or ' + d.kindle[2] + ' chimneys, by rank. The ultimates of Nim, Soot and Bram light ' + d.kindle[3] + '.'], d.chip ? ['sword', 'Shake the ice', 'Every hit on the Queen lights ' + many(d.chip) + ' too, whoever it comes from.'] : ['sword', 'One less in the way', 'Every enemy you beat lights ' + many(d.fuel) + '.'], ['light', d.chip ? 'The Queen' : 'The guards', d.chip ? 'She puts fires out, and is very sorry about it. If the last one goes out, the fight is lost.' : 'They put fires out, very politely. If the last one goes out, the fight is lost.'], ['jar', 'Firefly Jar', 'While they look at the jar, every enemy puts out one less.']] : d.holds ? [['light', 'It is coming down', 'One chain breaks every turn, and two more whenever a Winder gets at it. If the last one goes, the fight is lost.'], ['wall', 'Hold it up', 'Night Light, Warm Hands and Snow Fort put chains back. The higher the rank, the more.'], ['sword', 'Or hit', 'Everything up here is hanging on to it. Whenever you beat something, ' + many(d.fuel) + ' go back on.'], ['jar', 'Firefly Jar', 'While they look at the jar, every enemy breaks one chain less.'], ['burst', 'All twelve', 'When every chain is holding you can let it swing, and it hits every enemy.']] : d.burns ? [['light', 'It burns down', 'By one flame every turn, and more when something reaches it. If ' + d.last.toLowerCase() + ' goes out, the fight is lost.'], ['warm', 'Feed it', 'Night Light and Warm Hands put flames back. The higher the rank, the more.'], ['sword', 'Firewood', 'Everything out here has a branch or two in it. When you beat something, the fire gets ' + many(d.fuel) + '.'], ['jar', 'Firefly Jar', 'While they look at the jar, every enemy puts out one flame less.'], ['burst', 'All twelve', 'When it is that big it roars, and hurts every enemy.']] : [['light', 'Its lights', 'Every beast that reaches it puts some out. If the last one goes out, the fight is lost.'], ['dawn', 'Night Light', 'Puts lights back. The higher the rank, the more.'], ['jar', 'Firefly Jar', 'While they look at the jar, every enemy puts out one light less.'], ['burst', 'All twelve', 'When every antler is lit it shines, and hurts every enemy.']]; if (!busy && prey.length) st.unshift(['sword', n ? many(n) + ' in danger' : 'Safe this turn', 'From ' + prey.map((e) => D.ENEMIES[e.kind].name).join(', ') + '.']);
      box.append(top, h('p', 'lore', d.lore), h('div', 'st', st.map(([ic, t, s]) => '<div>' + A.icon(ic) + '<p><b>' + t + '</b> ' + s + '</p></div>').join(''))); K.popup(d.name, box);
    }
    // A frozen enemy stands in a block of ice until it has missed its turn.
    function iced(o) { if (o.ice) return; const L = window.Living, k = o.ice = document.createElement('canvas'), r = o.body.getBoundingClientRect(), w = Math.max(80, r.width * 1.1), t = Math.max(70, r.height * 0.8); k.className = 'iced'; k.width = Math.round(w * 2); k.height = Math.round(t * 2); if (L && L.ice) L.ice(k.getContext('2d'), k.width / 2, k.height * 0.98, k.height * 0.74, 1, 4, 1.7); o.body.append(k); o.spr.classList.add('frozen'); }
    function thaw(o) { if (o.ice) { const k = o.ice; o.ice = null; k.classList.add('gone'); setTimeout(() => k.remove(), 500); } o.spr.classList.remove('frozen'); o.cold = false; }
    function paint(o) {
      const [i, t] = o.bar.children; i.style.transform = 'scaleX(' + o.hp / o.u.max + ')'; o.bar.style.setProperty('--v', o.hp / o.u.max); t.innerHTML = o.hp + '<small>/' + o.u.max + '</small>'; { const u9 = o.bar.lastElementChild; o.bar.style.setProperty('--s', Math.min(1, (o.shield || 0) / o.u.max)); u9.className = o.shield ? '' : 'none'; } o.bar.classList.toggle('low', o.hp / o.u.max < 0.35);
      o.tags.innerHTML = (o.shield ? '<div class="tag sh">' + A.icon((D.ENEMIES[o.u.kind] || {}).crown ? 'crown' : 'wall') + o.shield + '</div>' : '') + (o.bleed ? '<div class="tag bl' + (g.STORY && g.STORY.GLASS ? ' glass' : '') + '">' + A.icon(g.STORY && g.STORY.GLASS ? 'edge' : 'drop') + o.bleed + '</div>' : '') + (o.tag ? '<div class="tag fk">' + A.icon('falcon') + o.tag + '</div>' : '') + (o.notes ? '<div class="tag nt">' + A.icon('stroke') + o.notes + '</div>' : '') + (o.seeds ? '<div class="tag sd">' + A.icon('nightbloom') + (o.seeds > 1 ? o.seeds + '\u00d7' : '') + o.soon + '</div>' : '') + (o.tie > 0 && o.hp > 0 ? '<div class="tag ti">' + A.icon('stitch') + o.tie + '</div>' : '') + (o.u.power ? '<div class="tag pw">' + A.icon('up') + o.u.power + '</div>' : '') + (o.u.weak && o.hp > 0 ? '<div class="tag wk">Weak</div>' : '') + (o.u.dull && o.hp > 0 ? '<div class="tag">Dull</div>' : '') + (o.quick && o.hp > 0 ? '<div class="tag pw">' + A.icon('up') + o.quick + '%</div>' : '') + (o.might ? '<div class="tag pw">' + A.icon('up') + o.might + '%</div>' : '') + (o.swag && o.hp > 0 ? '<div class="tag sw">' + A.icon('fingers') + '+' + o.swag + '%</div>' : '') + (o.dived && o.hp > 0 ? '<div class="tag nice">' + A.icon('under') + 'Under</div>' : '') + (o.stun ? '<div class="tag st' + (o.cold ? ' cold' : '') + '">' + (o.cold ? 'Frozen' : 'Stunned') + '</div>' : '') + (o.taunt ? '<div class="tag">Taunt</div>' : '') + (o.u.side === 'enemy' && o.hp > 0 && o.u.polite && !o.stun ? '<div class="tag nice">Glass parry</div>' : '') + (o.u.side === 'enemy' && o.hp > 0 && (D.ENEMIES[o.u.kind] || {}).cross ? '<div class="tag nice">Next turn ' + K.type(D.ENEMIES[o.u.kind].cross[1 - (o.u.side8 || 0)]) + '</div>' : '') + (o.u.side === 'enemy' && o.hp > 0 && (D.ENEMIES[o.u.kind] || {}).lids ? '<div class="tag ' + (b.open(o.u) ? 'nice">Open' : 'pk">Shut tight') + '</div>' : o.u.side === 'enemy' && o.hp > 0 && b.soft(o.u) < 1 ? '<div class="tag pk">' + (o.u.crust ? 'Packed snow ' + o.u.crust : 'Half damage') + '</div>' : '');
      if (o.u.side === 'hero') { [...o.pips.children].forEach((p, n) => p.classList.toggle('on', n < o.charge)); o.el.classList.toggle('ready', o.ready && o.hp > 0); }
      const calls = (D.ENEMIES[o.u.kind] || {}).yields; o.el.classList.toggle('dead', o.hp <= 0 && !calls); o.el.classList.toggle('yields', o.hp <= 0 && !!calls);
      if (o.spr.shade && o.u.side === 'enemy' && b.dark) o.spr.shade(!o.lit);
      if (o.spr.lid) o.spr.lid(o.hp > 0 && b.open(o.u)); if (o.spr.tone) o.spr.tone(b.typeOf(o.u)); if (o.spr.ring) o.spr.ring(o.u.intent && o.u.intent.of && !o.u.stun ? o.u.intent.shards : 10);
      if (o.name) { o.el.classList.toggle('dark', !o.lit); o.name.innerHTML = o.lit ? K.type(b.typeOf(o.u)) + D.ENEMIES[o.u.kind].name : 'Something'; if (!o.lit) t.textContent = ''; }
    }
    // Everything about one hero: health, status, who is after them, and what each card does at every rank.
    function heroSheet(o) {
      const i = o.u.i, d = D.HEROES[i], box = h('div', 'who'), top = h('div', 'top'), pic = h('div', 'pic'), side = h('div');
      box.style.setProperty('--c2', 'var(--' + d.id + ')'); pic.append(A.sprite(d.id, 3.6));
      const bar = h('div', 'hp', '<i style="transform:scaleX(' + o.hp / o.u.max + ')"></i><b>' + o.hp + '/' + o.u.max + '</b>'); bar.style.setProperty('--v', o.hp / o.u.max);
      const pips = h('div', 'pips', Array.from({ length: D.ULT_COST }, (_, n) => '<i class="' + (n < o.charge ? 'on' : '') + '"></i>').join(''));
      side.append(h('p', 'ln', K.type(d.type) + d.role), bar, pips, h('p', 'small', o.ready ? 'Ultimate ready to play' : 'Ultimate charge ' + o.charge + ' of ' + D.ULT_COST)); top.append(pic, side);
      const st = [];
      if (o.hp <= 0) st.push(['skull', 'Fallen', 'Out of this fight. Back on their feet afterwards.']);
      if (o.shield) st.push(['wall', o.shield + ' shield', 'Blocks that much damage. Fades when your next turn starts.']);
      if (o.might) st.push(['up', '+' + o.might + '% damage', 'From Battle Cry. Lasts until the end of your next turn at most.']);
      if (o.taunt) st.push(['bash', 'Taunting', 'Single attacks hit ' + d.name + ' until your next turn.']);
      if (!busy && o.hp > 0) {
        const wall = b.team().find((x) => x.taunt); let n = 0; const from = [];
        for (const e of b.foes()) if (b.seen(e) && !e.stun && e.intent && ((e.intent.k === 'atk' && (wall ? wall.i : e.intent.target) === i) || e.intent.k === 'sweep')) { n += b.incoming(e, o.u); from.push(D.ENEMIES[e.kind].name); }
        if (b.foes().some((e) => !b.seen(e))) st.push(['dark', 'Something in the dark', 'Enemies you have not lit may also be after ' + d.name + '.']);
        if (n) st.push(['sword', n + ' damage incoming', 'From ' + from.join(', ') + '.']);
      }
      if (o.u.under) st.push(['under', 'Under the water', b.team().length > 1 ? 'Nothing can hit this hero until your next turn.' : 'This hero takes only half damage until your next turn.']); if (o.u.swag) st.push(['fingers', 'Stolen strength', 'The next card of this hero is ' + o.u.swag + '% stronger.']);
      if (b.glare && b.glare.on === o.u) st.push(['burst', 'In the light', 'Burns for ' + b.burn + ' when your turn ends. A shield takes it first. Hit a Looking Glass to throw the light over to them.']);
      const list = h('div', 'st', st.length ? st.map(([ic, t, s]) => '<div>' + A.icon(ic) + '<p><b>' + t + '</b> ' + s + '</p></div>').join('') : '<p class="small">No shield or other effects right now.</p>');
      const skill = (k) => {
        const ult = k === 2, one = (rank) => K.effects(b.stats({ hero: i, skill: k, rank }), i), s = b.stats({ hero: i, skill: k, rank: 1 }), lv = o.u.skill[k];
        return '<section class="ab' + (ult ? ' u' : '') + '"><h3>' + A.icon(s.icon) + s.name + ' <small>' + (ult ? 'Ultimate, level ' : 'Level ') + lv + '</small>' + '</h3>' +
          (ult ? '<p>' + one(1) + '</p>' : [1, 2, 3].map((r) => '<p><span class="rk r' + r + '">' + 'x'.repeat(r) + '</span>' + one(r) + '</p>').join('')) + '</section>';
      };
      const P = d.passive ? '<section class="ab pas"><h3>' + A.icon(d.passive.icon) + d.passive.name + ' <small>Passive</small></h3><p>' + d.passive.text(d.passive.at[o.u.bond || 0]) + (o.quick ? ' Now +' + o.quick + '%.' : '') + '</p></section>' + b.bonds(i, o.u.bond).map((x) => '<section class="ab pas"><h3>' + A.icon('star') + x.name + ' <small>Bond</small></h3><p>' + x.text + '</p></section>').join('') : '';
      box.append(top, list); box.insertAdjacentHTML('beforeend', skill(0) + skill(1) + skill(2) + P); K.popup(d.name, box);
    }
    // Everything about one enemy: health, status, its next move and the full order it follows.
    const iconOf = (m) => (m.echo ? 'echo' : MOVE_ICON[m.k]); let lastCard = '';
    const MOVE_ICON = { shut: 'wall', net: 'falcon', snuff: 'dark', atk: 'sword', sweep: 'sweep', guard: 'wall', mend: 'heart', crust: 'fort', numb: 'heart', rally: 'up', fray: 'fray', summon: 'summon', ban: 'crown', fetch: 'crown', mark: 'aim', miss: 'aim', loot: 'fingers', refuse: 'falcon' }, nameOf = (x) => D.HEROES[x.hero === undefined ? x.who : x.hero].skills[x.skill].name;
    function moveText(k, v, minion) {
      return { refuse: 'Sends the falcon at Nim. But the falcon has known Nim for a long time.', loot: 'Takes your best card, and plays it himself.', atk: v + ' damage to one hero.', sweep: v + ' damage to every hero.', guard: 'Gains ' + v + ' shield through your next turn.', mend: 'Heals for ' + v + '.', numb: 'Takes the hurt away from whoever is hurt most: heals them for ' + v + '% of their health, and they cannot move next turn. Anything warm brings them back.', crust: 'Packs on ' + v + (v === 1 ? ' layer' : ' layers') + ' of snow.', rally: 'Every enemy deals ' + v + ' more damage for the rest of the fight.',
        fray: 'Takes ' + v + (v === 1 ? ' rank off your best card.' : ' ranks off your best cards.'), shut: 'Shut tight. Takes a quarter of the damage, and hits nobody.', net: 'Throws a net over the falcon. It cannot help you until you beat whoever has it.', mark: minion === 'falcon' || minion === 'crow' ? 'The ' + minion + ' goes and sits on one hero, and that is where the spear goes next.' : 'Picks out one hero. His next shot goes there, and so do the hounds.', miss: 'It comes to nothing.', summon: 'Calls ' + (minion || 'help') + '. Attacks instead if there is no room.', snuff: 'Puts out every light, hiding all enemies again.', ban: 'Forbids one of your cards for a turn. Cannot do it without the crown.', fetch: 'Too busy getting the crown back to do anything else.' }[k];
    }
    function foeSheet(o) {
      if (!o.lit) return K.popup('Something in the dark', h('p', '', 'You cannot see what it is or what it is about to do, and it takes 30% less damage. Hit it to light it up, or ' + (g.STORY && g.STORY.LAMP ? 'play anything warm to light them all: Firefly Jar, Night Light or Warm Hands.' : 'play any Ember card to light them all.')));
      const e = o.u, d = D.ENEMIES[e.kind], box = h('div', 'who foe-sheet'), top = h('div', 'top'), pic = h('div', 'pic'), side = h('div'), dmg = (m) => m.k === 'atk' || m.k === 'sweep';
      box.style.setProperty('--c2', '#5b2f2b'); pic.append(K.bare(() => A.sprite(o.art, /^lamp/.test(o.art) ? 2.7 : 3.6))); pic.classList.add('fl2'); const ty = b.typeOf(e), T = D.TYPES;
      side.append(h('p', 'ln', K.type(ty) + (d.acts ? d.role || D.HEROES.find((x) => x.id === e.kind).role : d.boss ? 'Boss' : d.elite ? 'Elite' : 'Enemy')), h('p', 'small', T[ty].name + '. Weak to ' + Object.values(T).find((t) => t.beats === ty).name + '.'), h('div', 'hp', '<i style="transform:scaleX(' + o.hp / e.max + ')"></i><b>' + o.hp + '/' + e.max + '</b>')); side.querySelector('.hp').style.setProperty('--v', o.hp / e.max); top.append(pic, side);
      const st = [];
      if (o.shield) st.push(d.crown ? ['crown', o.shield + ' shield', 'The crown. Steal it or break it, and the king cannot give orders.'] : ['wall', o.shield + ' shield', 'Blocks that much damage. Fades when its turn starts.']); if (d.yields && d.crown) st.push(['summon', 'Nobody without a king', 'When the king gives up, the ' + D.ENEMIES[d.minion].name + 'es fall down too.']);
      if (o.bleed) st.push(g.STORY && g.STORY.GLASS ? ['edge', o.bleed + ' splinters', 'It loses that much health after its turn, whatever its shield. Then a few of them wear off.'] : ['drop', o.bleed + ' bleed', 'Loses that much health after it acts, ignoring shield. Then the bleed shrinks.']);
      if (e.tag > 0) st.push(['falcon', 'Marked', 'For ' + (e.tag === 1 ? 'one more turn' : e.tag + ' more turns') + ', every card that hits it brings the falcon down as well, for ' + e.tagv + '.']);
      if (e.notes) st.push(['stroke', e.notes + (e.notes === 1 ? ' note' : ' notes'), 'When your turn ends, each of them rings again, for ' + b.tone + '. Then ' + (b.team().some((x) => b.kit(x, 'echoes')) ? 'one fades.' : 'half of them fade.')]);
      for (const q of e.seeds) st.push(['nightbloom', 'A seed', 'Flowers ' + (q.in < 2 ? 'at the end of this turn' : 'in ' + q.in + ' turns') + ', for ' + q.v + ', and heals your team.']);
      if (e.tie > 0) st.push(['stitch', 'Tied', 'For ' + (e.tie === 1 ? 'one more turn' : e.tie + ' more turns') + '. When a card hits one enemy who is tied, the others who are tied feel ' + Math.round(b.share * 100) + '% of it.']);
      if (e.power) st.push(['up', '+' + e.power + ' power', 'Each of its attacks deals that much more. Already counted below.']);
      if (e.weak) st.push(['sunder', 'Weakened', 'Takes 30% more damage from cards.']);
      if (e.dull) st.push(['blot', 'Dulled', 'Deals 25% less damage.']);
      if (o.stun) st.push(['stun', o.cold ? 'Frozen' : 'Stunned', 'Misses its next move.']);
      if (d.lids) st.push(b.open(e) ? ['burst', 'Open', 'It has to open to hit you, and then it takes 25% more damage. Now is the time.'] : ['wall', 'Shut', 'Takes a quarter of the damage while it is shut. It opens next turn.']); if (d.folds) st.push(['up', e.up ? 'Risen' : 'Bound by oath', e.up ? 'It has got up once already. Next time it stays down.' : 'The first time it falls, it gets up again with half its health, if any enemy is still standing at the end of your turn.']); if (b.bird && b.bird.held === e.uid) st.push(['falcon', 'It has the falcon', 'Beat it, and the falcon is free.']);
      if (d.copies) st.push(['echo', 'The last word', 'When your turn ends, it does the same as your last card. After an attack it attacks: ' + d.copies.atk.map((v) => b.moveValue(e, { k: 'atk', v })).join(', ') + ' for a card of rank 1, 2 and 3. After a shield or a healing card it only shields or heals itself, and only a little.']);
      if (d.picks) st.push(['fingers', 'Light fingers', 'He takes your best card, and plays it himself when your turn ends. Hit him hard enough, and he drops it.']);
      if (d.locks) st.push(['lock', e.enraged ? 'Two locks a turn' : 'A lock a turn', 'At the start of your turn he locks ' + (e.enraged ? 'your two best cards' : 'your best card') + '. Every hit on him opens one, and so does merging it.' + (b.shut ? ' Now locked: ' + b.shut + '.' : '')]);
      if (d.seen) st.push(['eye', 'He has seen that one', 'The same card twice in a turn does nothing to him, whatever its rank. Play different ones. Ultimates always work.']); if (d.mirror && b.glare) st.push(['burst', 'It throws the light', 'Every card that hits a Looking Glass throws the light over to the other side: onto the strongest of them, or onto whoever hit it. When your turn ends, it burns whoever it is on.']); if (b.glare && b.glare.on === e) st.push(['burst', 'In the light', 'Burns for ' + b.burn + ' when your turn ends, straight through a shield. Leave the mirrors alone now.']);
      if (d.manners) st.push(['wall', e.polite ? 'Glass parry' : 'Parry is down', 'It turns the first hit of every turn aside, and takes no damage from it. Use a small card for that, or a Firefly Jar for all of them at once. It cannot parry while it is frozen or stunned.']); if (d.cross) st.push([d.cross[1 - (e.side8 || 0)], 'She crosses over', 'Every turn she changes sides. Now she is ' + T[ty].name + ', next turn ' + T[d.cross[1 - (e.side8 || 0)]].name + '. ' + Object.values(T).find((t) => t.beats === d.cross[1 - (e.side8 || 0)]).name + ' will beat that.']);
      if (e.crust) st.push(['fort', 'Packed snow, ' + e.crust + (e.crust === 1 ? ' layer' : ' layers'), 'Takes 40% less damage. Every warm card melts a layer: Firefly Jar, Night Light, Warm Hands, and the ultimates of Nim, Soot and Bram.']); else if (!d.lids && b.soft(e) < 1) st.push(['wall', 'Behind the cubs', 'Takes half damage while one of them is standing.']); if (e.piece) st.push(['sun', 'The piece of the sun', 'Sleight pulls at it: 1 for each rank. When all ' + d.piece + ' are gone, Nim has it, and the fight is over.']);
      if (d.boss && !e.enraged) st.push(['crown', d.half || 'Coming undone', d.cross ? 'At half health she hits harder and uses new moves.' : d.angryType === d.type ? 'From half health on: harder hits, and new moves.' : 'At half health it changes form and type, hits harder and uses new moves.']);
      const list = h('div', 'st', st.length ? st.map(([ic, t, s]) => '<div>' + A.icon(ic) + '<p><b>' + t + '</b> ' + s + '</p></div>').join('') : '<p class="small">No shield or other effects right now.</p>');
      const eats = (m) => (b.ward && !m.hunt && m.dim > 1 ? ' If it goes for ' + W9().it + ', it puts out ' + many(m.dim) + '.' : ''), does = (m, v) => (b.ward && m.hunt ? 'Goes for ' + W9().it + ', and puts out ' + (m.dim > 1 ? many(m.dim) : 'a ' + W9().a) + '.' : moveText(m.k, v, d.perch ? (d.perch === 'crow' ? 'crow' : 'falcon') : d.minion && 'a ' + D.ENEMIES[d.minion].name) + (b.ward && m.k === 'sweep' ? ' Puts out a ' + W9().a + ' too.' : ''));
      const row = (m, v, cls, note) => '<div class="' + cls + '">' + A.icon(iconOf(m)) + '<p><b>' + m.name + '</b> ' + does(m, v) + (m.echo ? ' Your hardest hit on it this turn makes it stronger.' : '') + (m.k === 'mark' && d.perch ? ' Any card that hero plays shakes it off.' : '') + (m.dives ? ' Nearly twice as hard on whoever the ' + (d.perch === 'crow' ? 'crow' : 'falcon') + ' is sitting on.' : '') + (m.per ? ' And ' + (m === e.intent ? m.per : Math.round(m.per * b.scale.dmg)) + ' more for every card of yours that is locked.' : '') + (m.self ? ' It burns her too.' : '') + (m.loot ? ' He has taken this card from you.' : '') + (m.steady || m.need ? ' Hit ' + (d.she ? 'her' : d.folk ? 'it' : 'him') + ' for ' + (m.need ? m.steady : Math.round(m.steady * b.growth)) + (m.loot ? ' before you end your turn, and he drops it. Then you get your card back.' : d.folk ? ' before you end your turn, and it misses.' : d.acts ? ' before you end your turn, and it fizzles out.' : ' before he fires, and he misses.') : '') + (m.shards || m.of ? ' ' + (m.of ? m.shards : m.shards) + ' pieces of glass, ' + (m.of ? m.each : b.moveValue(e, m)) + ' each. Every hit on her knocks one out of the ring.' : '') + (m.chill ? ' Whoever it hurts is frozen for a turn. A shield keeps the cold out.' : '') + eats(m) + (note ? ' <em>' + note + '</em>' : '') + '</p></div>';
      const mv = h('div', 'mv'), all = b.moveList(e), m = e.intent; let s = '';
      if (!busy && m && !e.stun) {
        const wall = b.team().find((x) => x.taunt), who = m.k !== 'atk' ? '' : m.target === 'ward' ? D.WARDS[b.ward.kind].name.replace('The', 'the') : D.HEROES[wall ? wall.i : m.target].name;
        s += '<h3>Next move</h3>' + (m.target === 'ward' ? '<div class="next">' + A.icon('light') + '<p><b>' + m.name + '</b> ' + (b.dims(e) ? 'Goes for ' + W9().it + ', and puts out ' + many(b.dims(e)) + '.' : 'It is looking at the fireflies, and will not put anything out.') + '</p></div>' : '') + (m.target === 'ward' ? '' : row(m, m.k === 'atk' ? b.incoming(e, wall || b.heroes[m.target]) : m.k === 'sweep' ? span(e) : m.v, 'next', who && 'Aimed at ' + who + (wall ? ', who is taunting.' : '.')));
      }
      s += '<h3>Moves, in order</h3><p class="small">Before your defence and types are counted.</p>' + all.map((x) => row(x, b.moveValue(e, x) * (x.shards || 1) + (dmg(x) ? e.power : 0), '')).join('');
      mv.innerHTML = s; box.append(top, ...(d.lore ? [h('p', 'lore', d.lore)] : []), list, mv); K.popup(d.name, box);
    }
    const span = (e) => { const v = b.team().map((x) => b.incoming(e, x)), lo = Math.min(...v), hi = Math.max(...v); return lo === hi ? String(lo) : lo + '-' + hi; };
    function intents() {
      for (const o of units.values()) if (o.u.side === 'enemy') {
        const e = o.u, m = e.intent; if (!m || !e.alive) { o.intent.style.visibility = 'hidden'; continue; }
        o.intent.style.visibility = ''; o.stun = e.stun; if (!o.lit) { o.intent.className = 'intent calm'; o.intent.innerHTML = '<span>?</span>'; paint(o); continue; }
        const calmMove = !['atk', 'sweep'].includes(m.k); o.intent.className = 'intent' + (calmMove ? ' calm' : '');
        const ic = m.target === 'ward' ? 'light' : (m.k === 'mark' && D.ENEMIES[e.kind].perch) || m.plain ? 'falcon' : iconOf(m); o.intent.classList.toggle('perched', !!m.plain); o.intent.classList.toggle('hunt', m.target === 'ward');
        o.intent.innerHTML = A.icon(ic) + '<span>' + (m.target === 'ward' ? (b.dims(e) ? '\u2212' + b.dims(e) : '0') : m.k === 'atk' ? b.incoming(e, b.team().find((x) => x.taunt) || b.heroes[m.target]) : m.k === 'sweep' ? span(e) + ' all' : { guard: m.v, mend: '+' + m.v, crust: 'Packs snow', numb: 'There, there', rally: '+' + m.v, fray: (g.STORY && g.STORY.FRAY && 'Dims a card') || 'Fray', summon: 'Call', snuff: 'Snuff', ban: 'Forbids', fetch: 'My crown!', shut: 'Shut', net: 'Casts the net', mark: D.ENEMIES[e.kind].perch ? 'Sends the ' + ofBird() : 'Takes aim', refuse: 'Sends the falcon', miss: 'Missed' }[m.k]) + '</span>';
        if (m.k === 'atk') { const wall = b.team().find((x) => x.taunt); o.intent.append(A.sprite(m.target === 'ward' ? W9().art || b.ward.kind : D.HEROES[wall ? wall.i : m.target].id, 1.25)); }
        if (e.piece) { const row = h('div', 'piece', '<b>' + A.icon('sun') + '</b>' + Array.from({ length: d9(e) }, (_, i) => '<i class="' + (i < e.piece ? 'on' : '') + '"></i>').join('')); o.intent.append(row); o.intent.classList.add('aimed'); }
        if (m.of) { const row = h('div', 'piece glass', '<b>' + A.icon('whiteout') + '</b>' + Array.from({ length: m.of }, (_, i) => '<i class="' + (i < m.shards ? 'on' : '') + '"></i>').join('')); o.intent.append(row); o.intent.classList.add('aimed'); }
        if (m.need) { const bar = h('div', 'aimbar', '<i></i><b>' + (m.loot ? 'Make him drop it' : D.ENEMIES[e.kind].wind || 'Break his aim') + ' ' + m.steady + '</b>'); bar.firstChild.style.width = 100 * m.steady / m.need + '%'; o.intent.append(bar); o.intent.classList.add('aimed'); }
        paint(o);
      }
      for (const o of units.values()) if (o.u.side === 'hero') prey(o, !!b.mark && b.mark.hero === o.u.i); roomFor();
    }
    // Somebody tall can push their own sign out of the top of a small screen; then it comes down over their head.
    function roomFor() { if (arena) return; for (const o of units.values()) if (o.u.side === 'enemy' && o.u.alive) { let y = 0; for (let n = o.intent; n && n !== field; n = n.offsetParent) y += n.offsetTop; const d = Math.max(0, Math.ceil(5 - y)); if (d !== (o.down || 0)) { o.down = d; o.intent.style.transform = o.tags.style.transform = d ? 'translateY(' + d + 'px)' : ''; } } }
    const d9 = (e) => D.ENEMIES[e.kind].piece;
    // The hero the hunter is looking at.
    const ofBird = () => { const e = b.enemies.find((x) => D.ENEMIES[x.kind].perch); return e && D.ENEMIES[e.kind].perch === 'crow' ? 'crow' : 'falcon'; };
    function prey(o, on, bird) { if (on === !!o.prey) return; if (!on) { o.prey.remove(); o.prey = null; return; } if (bird) { o.prey = h('div', 'prey bird ' + ofBird()); o.prey.append(K.bare(() => g.Scene.figure(ofBird(), ofBird() === 'crow' ? 2.3 : 1.45))); o.body.append(o.prey); return; } o.prey = h('div', 'prey', '<svg viewBox="0 0 100 100" aria-hidden="true"><g fill="none" stroke-linecap="round"><circle cx="50" cy="50" r="34"/><path d="M50 6v20M50 74v20M6 50h20M74 50h20"/></g></svg>'); o.body.append(o.prey); }

    // --- hand ---
    // Cards are wide and overlap like a held hand; the one you pick comes to the front.
    const width = () => Math.min(92, hand.clientWidth * 0.235, (hand.clientHeight - 6) * 92 / 154);
    const step = (w) => Math.min(w + 4, (hand.clientWidth - w) / Math.max(1, order.length - 1));
    const slotX = (i, w) => { const s = step(w); return (hand.clientWidth - (s * (order.length - 1) + w)) / 2 + i * s; };
    function lay() {
      const w = width(); hand.style.setProperty('--w', w + 'px');
      order.forEach((c, i) => { const el = cards.get(c.uid); if (!el) return; const on = sel === c.uid, drag = el.classList.contains('drag'); el.style.zIndex = drag ? 60 : on ? 50 : i + 1; if (!drag) el.style.transform = 'translate(' + slotX(i, w) + 'px,' + (on ? -14 : 0) + 'px)'; el.classList.toggle('sel', on); });
    }
    function face(el, c) {
      const s = b.stats(c), d = D.HEROES[c.hero];
      el.className = el.className.replace(/ r\d| ult/g, '') + (c.skill === 2 ? ' ult' : ' r' + c.rank);
      el.style.setProperty('--c', K.HUES[c.hero]); el.style.setProperty('--c2', 'var(--' + d.id + ')');
      const look = c.hero + s.icon + c.rank; if (el.dataset.look !== look) { el.dataset.look = look; el.replaceChildren(window.HD.cardEl(d.id, s.icon, c.rank, c.skill === 2), h('div', 'val')); }
      el.querySelector('.val').innerHTML = A.icon(s.icon) + '<span class="num">' + (s.dmg || s.shield || s.heal || s.healAll || '+' + (s.lift || s.might || s.dip)) + '</span>';
      const no = b.banned(c); el.classList.toggle('banned', no); let seal = el.querySelector('.nope'); const cold = b.heroes[c.hero].iced, why = !no ? '' : cold ? 'cold' : c.locked ? 'locked' : 'no9'; if (seal && !seal.classList.contains(why || 'x')) { seal.remove(); seal = null; } if (no && !seal) { seal = h('div', 'nope ' + why, A.icon({ cold: 'whiteout', locked: 'lock', no9: 'crown' }[why]) + '<b>' + { cold: 'Frozen', locked: 'Locked', no9: 'No!' }[why] + '</b>'); el.append(seal); }
      const old9 = !no && b.knows(c) && !!s.dmg; let eye9 = el.querySelector('.knows9'); if (old9 && !eye9) el.append(h('div', 'knows9', A.icon('eye') + '<b>He knows it</b>')); else if (!old9 && eye9) eye9.remove(); el.classList.toggle('seen9', old9);
      el.setAttribute('aria-label', d.name + ', ' + s.name + (c.skill < 2 ? ', rank ' + c.rank : ', ultimate') + (no ? (b.heroes[c.hero].iced ? ', frozen this turn' : ', forbidden this turn') : ''));
    }
    function setHand(snap, eaten, from) {
      const ids = new Set(snap.map((c) => c.uid)); order = snap;
      for (const [id, el] of cards) if (!ids.has(id)) { cards.delete(id); if (eaten && eaten.gone === id) { const i = snap.findIndex((c) => c.uid === eaten.into); el.style.transform = 'translate(' + slotX(i, width()) + 'px,0)'; } el.style.opacity = 0; el.style.pointerEvents = 'none'; setTimeout(() => el.remove(), 180); }
      snap.forEach((c) => {
        let el = cards.get(c.uid);
        if (!el) { el = h('button', 'card'); el.type = 'button'; const fly = from && from.uid === c.uid; el.style.transform = fly ? 'translate(' + from.x + 'px,' + from.y + 'px) scale(.5)' : 'translate(' + hand.clientWidth + 'px,0)'; hand.append(el);
          if (fly) { el.classList.add('fly'); setTimeout(() => el.classList.remove('fly'), 600); } cards.set(c.uid, el); grip(el, c.uid); el.getBoundingClientRect(); }
        face(el, c);
      });
      lay();
    }
    function grip(el, uid) { // tap to read, tap again to play, drag sideways to move, drag up to play
      let sx, sy, drag = false, from, base;
      el.onpointerdown = (e) => { if (busy) return; sx = e.clientX; sy = e.clientY; drag = false; from = order.findIndex((c) => c.uid === uid); base = slotX(from, width()); try { el.setPointerCapture(e.pointerId); } catch (x) {} };
      el.onpointermove = (e) => {
        if (busy || sx === undefined) return; const dx = e.clientX - sx, dy = e.clientY - sy;
        if (!drag && Math.hypot(dx, dy) > 9) { drag = true; el.classList.add('drag'); el.style.zIndex = 60; }
        if (drag) { el.style.transform = 'translate(' + (base + dx) + 'px,' + dy + 'px)'; const t = spot(dx); preview(from, dy < -70 ? from : t); }
      };
      const spot = (dx) => Math.max(0, Math.min(order.length - 1, Math.round(from + dx / step(width()))));
      const preview = (f, t) => { const w = width(); order.forEach((c, i) => { if (c.uid === uid) return; const j = i > f && i <= t ? i - 1 : i < f && i >= t ? i + 1 : i; cards.get(c.uid).style.transform = 'translate(' + slotX(j, w) + 'px,0)'; }); };
      el.onpointerup = (e) => {
        if (sx === undefined) return; const dx = e.clientX - sx, dy = e.clientY - sy; sx = undefined;
        el.classList.remove('drag'); if (busy) return;
        if (!drag) return tap(uid);
        if (dy < -70) return play(uid);
        const t = spot(dx); if (t === from) return lay();
        if (b.actions < 1 && !b.freeMove) { say('No actions left', 'End the turn to draw new cards.'); return lay(); }
        sel = null; act(() => b.move(from, t));
      };
      el.onpointercancel = () => { sx = undefined; el.classList.remove('drag'); lay(); };
      el.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (!busy) tap(uid); } };
    }
    const MELT = (i) => { const w = b.hand.find((c) => c.hero !== i && !b.banned(c) && b.stats(c).warm); return D.HEROES[i].name + (w ? ' cannot move this turn, unless something warm melts the ice. Play ' + b.stats(w).name + '.' : ' cannot move until your next turn. You can still move and merge the cards.'); };
    function tap(uid) { if (sel === uid) return play(uid); sel = uid; snd('tap'); refresh(); }
    function play(uid) {
      if (b.actions < 1) { say('No actions left', 'End the turn to draw new cards.'); return lay(); }
      const i = order.findIndex((c) => c.uid === uid), c9 = b.hand.find((c) => c.uid === uid) || order[i]; if (b.banned(c9)) { snd('block'); twitch(cards.get(uid), 'shake'); if (b.heroes[c9.hero].iced) say(D.HEROES[c9.hero].name + ' is frozen', MELT(c9.hero)); else if (c9.locked) say('Locked', 'Hit Mr Latch to open it, or merge it.'); else say('By order of the king', 'No ' + nameOf(c9) + ' until your next turn. You can still move it and merge it.'); return lay(); }
      sel = null; act(() => b.play(i, target));
    }

    // --- text under the field ---
    const say = (t, s, em) => { info.innerHTML = '<div><b>' + t + '</b>' + (em ? '<em>' + em + '</em>' : '') + '</div><div>' + s + '</div>'; };
    function describe(c) {
      const w = b.weaveWith(c.hero), s = b.stats(c, w), t = K.effects(s, c.hero);
      if (b.heroes[c.hero].iced) return [s.name, MELT(c.hero), 'Frozen']; if (c.locked) return [s.name, 'Hit Mr Latch to open it, or merge it.', 'Locked']; if (b.banned(c)) return [s.name, 'By order of the king: not until your next turn. You can still move it and merge it.', 'Forbidden'];
      if (s.dmg && b.knows(c)) return [s.name, 'He has seen this one already this turn. It will do nothing to him.', 'He knows it'];
      return [s.name, t, w === 'solid' ? (g.STORY.WEAVE || ['Solid weave'])[0] + '. Tap to play' : w === 'patchwork' ? (g.STORY.WEAVE || ['', 'Patchwork weave'])[1] + '. Tap to play' : 'Tap again to play'];
    }
    // A tip with a third word waits until that enemy turns up; the others come one a turn.
    const met = {}, tipNow = () => { for (const [, , k] of tips) if (k && met[k] === undefined && b.foes().some((e) => e.kind === k)) met[k] = b.turn; const own = tips.filter((t) => t[2] && met[t[2]] !== undefined); return (own.length && own[b.turn - met[own[0][2]]]) || (own.length ? null : tips.filter((t) => !t[2])[b.turn - 1]); };
    function refresh() { beamOn(); glareOn(); birdOn(); seaOn(); { const W = new Set(b.wet.map((c) => c.uid)); for (const [id, el] of cards) el.classList.toggle('wet9', W.has(id)); }
      if (!b.foes().some((e) => e.uid === target)) target = b.foes().length ? b.foes()[0].uid : null;
      const c = order.find((x) => x.uid === sel), hits = c && b.stats(c).dmg;
      for (const [id, o] of units) if (id[0] === 'e') { o.el.classList.toggle('aim', o.u.uid === target); const e = hits && o.u.alive && o.lit ? b.edge(b.heroes[c.hero], o.u) : 1; o.mark.className = 'mark' + (e > 1 ? ' good' : e < 1 ? ' bad' : ''); o.mark.innerHTML = e === 1 ? '' : A.icon('up'); }
      intents(); lay();
      if (c) say(...describe(c));
      else if (tipNow()) say(...tipNow().slice(0, 2));
      else say('Turn ' + b.turn, 'Tap a card or a hero to read about them. Drag a card to move it.');
      weave.replaceChildren(...[0, 1, 2].map((n) => { const e = h('i'); if (b.played[n] !== undefined) { e.className = 'on'; e.style.background = 'var(--' + D.HEROES[b.played[n]].id + ')'; e.append(A.sprite(D.HEROES[b.played[n]].id, 1.25)); } return e; }));
      tip.textContent = b.actions + (b.actions === 1 ? ' action' : ' actions') + ' left' + (b.freeMove ? ', free move ready' : '');
      dock.classList.toggle('spent', b.actions < 1); end.disabled = busy;
      if (b.trap) { trap.classList.toggle('soon', b.trap.left === 1); trap.innerHTML = SNAP ? A.icon('whiteout') + (b.trap.left === 1 ? 'Cold snap this turn: ' + b.trap.dmg + '. Shields up' : 'Cold snap in ' + b.trap.left + ' turns') : A.icon('spikes') + (b.trap.left === 1 ? 'Spikes this turn: ' + b.trap.dmg + '. Shield up' : 'Spikes in ' + b.trap.left + ' turns'); }
    }

    // --- a few words in the middle of a fight, which waits for them ---
    const mid = o_.mid; const chat = (lines) => new Promise((ok) => {
      const box = h('div', 'mid9'), pic = h('div', 'who2 l on'), said = h('div', 'said'), skip = btn('skip', 'Skip', () => end9()); let n = -1, t = 0; const end9 = () => { clearTimeout(t); box.classList.add('gone'); setTimeout(() => box.remove(), 260); ok(); };
      const next = () => { clearTimeout(t); if (++n >= lines.length) return end9(); if (n) snd('tap'); const [who, text, fx = {}] = lines[n], w = who && o_.who && o_.who[who]; said.className = 'said' + (w ? '' : ' plain'); if (fx.shake) snd('slam'); const had = pic.dataset.who || ''; if ((w ? who : '') !== had) { pic.dataset.who = w ? who : ''; pic.replaceChildren(...(w && w[1] ? [A.sprite(w[1], 11)] : [])); pic.classList.remove('in'); void pic.offsetWidth; pic.classList.add('in'); } said.replaceChildren(); if (w) { const nm = h('h3', '', w[0]); nm.style.background = w[2]; said.append(nm); } const v = pic.firstChild; if (v && v.say) v.say(text); said.append(h('p', '', text), h('small', '', 'Tap to continue')); if (K.auto) t = setTimeout(next, 1500 + text.length * 34); };
      box.append(pic, said, skip); skip.onclick = (e) => { e.stopPropagation(); snd('tap'); end9(); }; box.onclick = next; box.tabIndex = 0; box.onkeydown = (e) => { if (e.target === box && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); next(); } }; app.append(box); next(); box.focus({ preventScroll: true });
    });
    const pause9 = async () => { if (!mid || mid.done) return; mid.done = 1; if (mid.told) mid.told(); if (arena) { await arena.go('normal', 420 * K.speed()); arena.hold(false); } await chat(mid.lines); };

    // --- playing back what happened ---
    function pop(o, text, cls) {
      const p = h('div', 'pop ' + (cls || ''), text); o.el.append(p);
      const a = p.animate(calm ? [{ transform: 'translate(-50%,0)' }, { transform: 'translate(-50%,0)' }] : [{ transform: 'translate(-50%,10px) scale(.6)' }, { transform: 'translate(-50%,-12px) scale(1.15)', offset: 0.25 }, { transform: 'translate(-50%,-34px)', opacity: 0 }], 850); a.onfinish = () => p.remove();
    }
    const twitch = (el, cls) => { el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); };
    async function banner(t, ms, cls) { const e = h('div', 'banner' + (cls ? ' ' + cls : ''), t); field.append(e); await wait(ms); e.remove(); }

    // A hero's ultimate arrives: the room dims, the hero lights up, and the card flies from them to the hand.
    async function ultReady(e) {
      const c = e.snap.find((x) => x.uid === e.card), o = units.get('h' + c.hero), d = D.HEROES[c.hero];
      const dim = h('div', 'dim'), fx = h('div', 'fx', '<i class="ring"></i><i class="ring two"></i>' + Array.from({ length: 14 }, (_, n) => '<i class="spark" style="--x:' + (n * 37 % 100 - 50) + 'px;--d:' + (n % 7) * 45 + 'ms"></i>').join(''));
      field.append(dim); o.el.classList.add('front'); o.body.append(fx); o.ready = true; paint(o); o.spr.act('cast', 1100 * K.speed()); snd('ult');
      const tag = h('div', 'banner gold', '<small>' + d.name + "'s ultimate is ready</small>" + d.ult.name); field.append(tag);
      await wait(520);
      const a = o.body.getBoundingClientRect(), z = hand.getBoundingClientRect();
      setHand(e.snap, null, { uid: e.card, x: a.left - z.left, y: a.top - z.top }); await wait(650);
      dim.remove(); fx.remove(); tag.remove(); o.el.classList.remove('front');
    }
    const home9 = async () => { if (field.classList.contains('strike9')) await wait(280); arena.hold(false); await arena.go('normal', 520 * K.speed()); }; // the last sparks fall before the camera leaves
    async function playback(ev) {
      let i9 = -1; const brisk = () => { for (let j = i9 + 1; j < ev.length && !['play', 'act', 'wave', 'turn', 'enemyphase'].includes(ev[j].t); j++) if (ev[j].t === 'hit') return 0.42; return 1; }; // one card, several enemies: they do not wait for each other
      for (const e of ev) { i9++;
        if (arena && ['turn', 'draw', 'wave', 'play', 'over'].includes(e.t)) { if (e.t === 'play') arena.hold(false); else await home9(); }
        const o = units.get(key(e));
        if (e.t === 'turn') { for (const u of units.values()) if (u.u.side === 'hero' && e.n > 1) { u.shield = (e.keep || {})[u.u.i] || 0; u.taunt = false; paint(u); } intents(); if (e.n > 1) await wait(150); }
        else if (e.t === 'draw' && e.ult) await ultReady(e);
        else if (e.t === 'draw') { snd('draw'); setHand(e.snap); await wait(75); }
        else if (e.t === 'merge') { await wait(150); setHand(e.snap, { gone: e.eaten, into: e.card }); snd('merge'); const c = cards.get(e.card); if (c) twitch(c, 'bump'); await wait(230); }
        else if (e.t === 'lock') { snd('block'); setHand(e.snap); const c = cards.get(e.card); if (c) { twitch(c, 'shake'); const q = c.querySelector('.nope.locked'); if (q) twitch(q, 'snap9'); } intents(); if (!told.lock) { told.lock = 1; say('He locks your best card', 'Hit him to open it, or merge the card.'); } await wait(360); }
        else if (e.t === 'unlock') { snd('merge'); setHand(e.snap); const c = cards.get(e.card); if (c) twitch(c, 'bump'); intents(); await wait(170); }
        else if (e.t === 'moved' || e.t === 'hand') { setHand(e.snap); await wait(160); }
        else if (e.t === 'fray') { setHand(e.snap); const c = cards.get(e.card); if (c) twitch(c, 'shake'); snd('down'); await wait(300); }
        else if (e.t === 'echo') { await wait(180); snd('whisper'); if (lastCard) pop(o, '\u201c' + lastCard + '!\u201d', 'say'); if (o.spr.perform) o.spr.act('shout'); intents(); twitch(o.intent, 'louder'); await wait(420); }
        else if (e.t === 'play') { setHand(e.snap); lastCard = (e.skill === 2 ? D.HEROES[e.hero].ult : D.HEROES[e.hero].skills[e.skill]).name; const u = units.get('h' + e.hero); if (!u.spr.perform) { twitch(u.body, 'lunge-u'); u.spr.act(e.skill === 0 ? 'strike' : 'cast', 520 * K.speed()); } const em = info.querySelector('em'); if (em) em.remove();
          const d = D.HEROES[e.hero], s = e.skill === 2 ? d.ult : d.skills[e.skill];
          const line = g.Voice && e.skill !== 2 ? g.Voice.line(s.icon) : null, big = e.skill === 2 && window.Cutin.on && g.Ultimate && g.Ultimate.can(s.icon, d.id); if (line && !(window.Cutin.on && g.Cut3D.ready({ hero: d.id, move: s.icon, ult: false }))) line.play(0.05); else if (!line && !big && g.Voice && g.Voice.has(s.icon, 'c')) g.Voice.line(s.icon, 'c').play(0.1);
          const low = arena && (e.foes.length || e.skill === 2) ? arena.go('strike', window.Cutin.on ? 420 : 380 * K.speed(), u) : null; if (arena) arena.hold(true); if (low && !window.Cutin.on) await low;
          if (window.Cutin.on) await window.Cutin.play(field, { line, hero: d.id, heroName: d.name, move: s.icon, name: s.name, rank: e.rank, ult: e.skill === 2, foes: e.foes.map((x) => units.get('e' + x).art), allies: e.allies.map((x) => D.HEROES[x].id), speed: K.speed(), calm, sound: snd });
          else if (e.skill === 2) await banner(s.name, 700); else await wait(140);
          if (u.spr.perform) { const a = g.Living && (g.Living.ACTS[d.id] || {})[s.icon], h9 = a && a.hit ? a.ms * a.hit * K.speed() : 0; if (!(g.Sound.land && !calm && g.Sound.land(s.icon, h9))) snd('whoosh');
            if (e.skill === 2 && !calm) { field.style.setProperty('--ult', ({ thunder: '#ffe27a', whiteout: '#cfeaff' })[s.icon] || '#ffd98a'); field.classList.add('ulting'); } await u.spr.perform(s.icon, e.foes.map((x) => units.get('e' + x).body), field, K.speed());
            if (e.skill === 2 && !calm) { field.classList.remove('ulting'); const boom = h('div', 'boom'); field.append(boom); twitch(field, 'quake2'); setTimeout(() => boom.remove(), 900); } } }
        else if (e.t === 'encore') { const u = units.get('h' + e.hero); snd('merge'); pop(u, 'Encore!', 'heal'); await wait(160); }
        else if (e.t === 'candle') { const u = units.get('h' + e.hero); snd('ult'); burst(u.body, 'heal'); pop(u, 'Last Candle', 'heal'); u.spr.act('happy'); await wait(420); }
        else if (e.t === 'umbrella') { const u = units.get('h' + e.hero); snd('shield'); pop(u, 'Umbrella', 'sh'); await wait(120); }
        else if (e.t === 'weave') { snd('weave'); await banner(e.kind === 'solid' ? (g.STORY.WEAVE || ['Solid weave'])[0] : (g.STORY.WEAVE || ['', 'Patchwork weave'])[1], 520); }
        else if (e.t === 'charge') { const u = units.get('h' + e.hero); u.charge = e.v; if (!e.v) u.ready = false; paint(u); }
        else if (e.t === 'hit') { o.hp = e.hp; o.shield = e.shield; paint(o); if (arena) arena.spark(o, e.crit ? 5 : e.n ? 2.6 : 1.2); twitch(o.body, 'shake'); o.spr.act(e.n ? 'hurt' : 'guard', 380 * K.speed()); snd(e.n ? 'hit' : 'block'); burst(o.body, e.n ? 'hit' : 'block', e.crit || e.edge > 0); if (e.crit || (e.n && e.n > o.u.max * 0.3)) twitch(field, 'quake'); pop(o, e.n ? '-' + e.n + (e.edge > 0 ? '<small>Strong</small>' : e.edge < 0 ? '<small>Weak</small>' : '') : 'Blocked', e.crit ? 'crit' : e.edge > 0 ? 'strong' : e.edge < 0 ? 'poor' : e.kind === 'bleed' ? 'bleed' : e.n ? '' : 'sh'); await wait(190 * brisk()); }
        else if (e.t === 'heal') { o.hp = e.hp; paint(o); if (e.n) { snd('heal'); burst(o.body, 'heal'); pop(o, '+' + e.n, 'heal'); await wait(130); } }
        else if (e.t === 'shield') { o.shield = e.v; paint(o); snd('shield'); burst(o.body, 'shield'); pop(o, '+' + e.n, 'sh'); await wait(90); }
        else if (e.t === 'shatter') { snd('merge'); pop(o, 'Shatter!', 'say'); const L = field.living; if (L && !calm) { const [x0, y0] = L.at(o.body); for (let i = 0; i < 14; i++) { const a = Math.random() * 6.28, k = 90 + Math.random() * 240; L.add({ k: 'bit', x: x0, y: y0, vx: Math.cos(a) * k, vy: Math.sin(a) * k - 60, r: 2 + Math.random() * 5, col: i % 3 ? '255,255,255' : '190,150,255', life: 0.4 + Math.random() * 0.4 }); } } await wait(160); }
        else if (e.t === 'pass') { const L = field.living, a = units.get('e' + e.from); snd('whoosh'); if (L && a && !calm) { const [x0, y0] = L.at(a.body), [x1, y1] = L.at(o.body); for (let i = 0; i < 6; i++) L.add({ k: 'splinter', x: x0 + (Math.random() - 0.5) * 50, y: y0 + (Math.random() - 0.5) * 50, X: x1 + (Math.random() - 0.5) * 40, Y: y1 + (Math.random() - 0.5) * 40, r: 22 + Math.random() * 10, tone: 1, t: -0.02 * i, life: 0.3 }); } await wait(320); }
        else if (e.t === 'status') { o.bleed = e.bleed; if (e.tag !== undefined) o.tag = e.tag; if (e.notes !== undefined) { o.notes = e.notes; o.seeds = e.seeds; o.soon = e.soon; o.tie = e.tie; } paint(o); }
        else if (e.t === 'note') { bells(o, e.n, 0.6); if (!told.note) { told.note = 1; say('A note stays behind', 'When your turn ends, every note rings again. Then half of them fade away.'); } }
        else if (e.t === 'ring') { snd('merge'); bells(o, Math.min(7, e.n * (e.times > 1 ? 2 : 1)), 0.8); await wait(120 * brisk()); }
        else if (e.t === 'plant') { const L = field.living; if (L && !calm) { const [x0, y0] = L.at(o.body); L.add({ k: 'seed9', x: x0, y: y0, r: 8, life: 0.9 }); } if (!told.seed) { told.seed = 1; say('Something has been planted', 'In two turns it flowers. That hurts the enemy, and heals your whole team.'); } }
        else if (e.t === 'flower') { const L = field.living; snd('heal'); if (L && !calm) { const [x0, y0, , h0] = L.at(o.body); L.add({ k: 'lily9', x: x0, y: y0 + h0 * 0.34, r: Math.min(96, h0 * 0.44), f: Math.random() * 6, life: 1.3, big: 1 }); for (let i = 0; i < 14; i++) { const a = Math.random() * 6.28, v = 60 + Math.random() * 220; L.add({ k: 'petal9', x: x0, y: y0, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 50, r: 4 + Math.random() * 5, f: Math.random() * 6, g: 150, life: 0.5 + Math.random() * 0.6 }); } } pop(o, 'It flowers!', 'heal'); await wait(300 * brisk()); }
        else if (e.t === 'tie') { snd('trap'); const U = e.uids.map((id) => units.get('e' + id)).filter(Boolean); U.forEach((u, i) => { if (i) strung(U[i - 1].body, u.body, 0.8, 34); }); if (!told.tie) { told.tie = 1; say('Tied together', 'What a card does to one of them, the other feels as well.'); } await wait(260 * brisk()); }
        else if (e.t === 'tug') { const a = e.from ? units.get('e' + e.from) : units.get('h' + e.hero); if (a) strung(a.body, o.body, 0.5, 10); await wait(90 * brisk()); }
        else if (e.t === 'roots') { const L = field.living, a = units.get('e' + e.from); if (L && a && !calm) { const [x0, y0, , h0] = L.at(a.body), [x1, y1, , h1] = L.at(o.body); L.add({ k: 'lash', x: x0, y: y0 + h0 * 0.4, X: x1, Y: y1 + h1 * 0.3, r: 11, f: 3, h: 0.55, life: 0.7, bend: -30 }); } snd('whoosh'); await wait(300); }
        else if (e.t === 'thread') { const L = field.living, u = units.get('h' + e.hero); snd('ult'); if (L && !calm) { const [x0, y0, , h0] = L.at(u.body); L.add({ k: 'cross9', x: x0, y: y0, r: Math.min(60, h0 * 0.4), f: -0.2, life: 1.1 }); } burst(u.body, 'heal'); pop(u, '\u201cNot yet.\u201d', 'heal'); await banner('<small>By a thread</small>' + D.HEROES[e.hero].name + ' is still standing', 1100, 'gold'); }
        else if (e.t === 'light') { let n = 0; for (const id of e.uids) { const u = units.get('e' + id); if (u && !u.lit) { u.lit = true; n++; paint(u); twitch(u.body, 'flare'); } } if (n) { intents(); snd('heal'); await wait(200); } }
        else if (e.t === 'dim') { if (o) { o.lit = false; paint(o); } }
        else if (e.t === 'snuff') { snd('down'); twitch(field, 'gust'); for (const u of units.values()) if (u.u.side === 'enemy') { u.lit = false; paint(u); } intents(); await wait(420); }
        else if (e.t === 'lift') { setHand(e.snap); const c = cards.get(e.card); if (c) twitch(c, 'bump'); snd('merge'); await wait(230); }
        else if (e.t === 'erase') { o.shield = 0; paint(o); }
        else if (e.t === 'share') { const w = units.get('ward'); if (w.spr.act) w.spr.act('cast'); snd('heal'); await wait(220); }
        else if (e.t === 'ward') { const w = units.get('ward'); lamps(e.v); if (e.n > 0) { w.spr.act('cast'); snd('heal'); burst(w.body, 'heal'); pop(w, '+' + e.n + '<small>' + W9().a + (e.n === 1 ? '' : 's') + '</small>', 'heal'); await wait(ev.filter((q) => q.t === 'ward' && q.n > 0).length > 1 ? 120 * brisk() : 330); } else if (e.n < 0) { w.spr.act('hurt'); snd('down'); twitch(w.body, 'shake'); pop(w, '\u2212' + -e.n + '<small>' + W9().a + (e.n === -1 ? '' : 's') + '</small>', 'out'); await wait(300); } else if (e.look) { pop(w, 'Looking at the jar', 'say'); await wait(320); } if (e.hold) { snd('weave'); await banner('<small>' + W9().last + '</small>will not go out', 1000, 'gold'); } }
        else if (e.t === 'fuel') { pop(o, W9().goal ? 'One less in the way' : W9().holds ? 'One less on the chains' : 'Firewood', 'say'); await wait(160 * brisk()); }
        else if (e.t === 'numb') { const u = units.get('h' + e.who); snd('heal'); pop(u, e.can ? 'It stops hurting' : 'Too warm to freeze', 'say'); await wait(420); }
        else if (e.t === 'hearths') { o.hp = e.hp; paint(o); addWard(); snd('ult'); twitch(units.get('ward').body, 'flare'); await banner('<small>One ember</small>Light every hearth', 1300, 'gold'); if (!told.hearth) { told.hearth = 1; tips.push(['Light every hearth', 'Anything warm lights chimneys, and every hit on her lights one more.', 'hearths9']); } }
        else if (e.t === 'polite') { o.spr.act('guard', 420 * K.speed()); snd('whoosh'); paint(o); pop(o, 'Parried', 'say'); if (!told.nice) { told.nice = 1; say('Glass parry', 'The first hit on it every turn does nothing. Use a small card for that.'); } await wait(330); }
        else if (e.t === 'shard') { snd('merge'); intents(); twitch(o.intent, 'louder'); const L = field.living; if (L && !calm) { const [x0, y0, , h0] = L.at(o.body); for (let i = 0; i < 9; i++) L.add({ k: 'bit', x: x0 - 40, y: y0 - h0 * 0.36, vx: (Math.random() - 0.5) * 340, vy: -40 - Math.random() * 220, r: 2 + Math.random() * 4, col: i % 2 ? '255,255,255' : '150,215,255', life: 0.35 + Math.random() * 0.4 }); } await wait(130); }
        else if (e.t === 'cross') { paint(o); snd('whoosh'); twitch(o.name, 'flare'); pop(o, 'Crosses over', 'say'); await wait(300); }
        else if (e.t === 'crust') { paint(o); if (e.more) { snd('block'); pop(o, 'Packed snow', 'say'); await wait(280); } else { burst(o.body, 'hit'); pop(o, e.v ? 'Melting' : 'Melted!', 'heal'); const L = field.living; if (L && !calm) { const [x0, y0, , h0] = L.at(o.body); for (let i = 0; i < 14; i++) L.add({ k: 'snow', x: x0 + (Math.random() - 0.5) * 120, y: y0, vx: (Math.random() - 0.5) * 220, vy: -60 - Math.random() * 160, r: 4 + Math.random() * 7, f: Math.random() * 6, w: 3, life: 0.6 + Math.random() * 0.5 }); } await wait(200); } }
        else if (e.t === 'blaze') { const w = units.get('ward'); await wait(200); w.spr.act('blaze'); snd('ult'); twitch(field, 'bright'); await banner('<small>' + W9().all + '</small>' + W9().shines, W9().goal ? 1300 : 950, 'gold'); if (W9().goal) for (const u of units.values()) if (u.u.side === 'enemy' && u.hp > 0) { u.spr.act('guard', 900); u.intent.style.visibility = 'hidden'; } }
        else if (e.t === 'bare') { // there goes the crown, and with it the royal voice
          const got = e.thief !== undefined && units.get('h' + e.thief), L = o.spr.perform && field.living; o.spr.act(got ? 'taken' : 'bare'); { const L = g.Voice && g.Voice.foe((D.ENEMIES[o.u.kind] || {}).tongue || o.art, got ? 'taken' : 'bare'); if (L) L.play(0.15); } snd(got ? 'whoosh' : 'down'); intents(); twitch(o.intent, 'louder');
          if (got && L && !calm) { const [x0, y0, , h0] = L.at(o.body), [x1, y1, w1, h1] = L.at(got.body), ms = 620 * K.speed(); L.add({ k: 'crown', x: x0, y: y0 - h0 * 0.3, X: x1 - w1 * 0.05, Y: y1 - h1 * 0.42, arc: 70, r: 44, life: ms / 1000 }); await wait(620); } if (got) got.spr.act('crowned');
          pop(o, got ? '\u201cGive it BACK!\u201d' : '\u201cMy CROWN!\u201d', 'say'); await wait(520); }
        else if (e.t === 'ban') { const nm = nameOf(e); setHand(order); snd('trap'); await banner('<small>By order of the king</small>No ' + nm + '!', 950, 'royal'); }
        else if (e.t === 'unban') setHand(order);
        else if (e.t === 'might') { for (const u of units.values()) if (u.u.side === 'hero' && u.hp > 0) { u.might = e.v; paint(u); if (e.v) { burst(u.body, 'power'); pop(u, '+' + e.v + '%', 'heal'); } } if (e.v) { snd('weave'); await wait(220); } }
        else if (e.t === 'wave') { await wait(250); for (const [id, u] of units) if (id[0] === 'e' && u.hp <= 0) { u.el.remove(); units.delete(id); } for (const id of e.uids) { addUnit(b.enemies.find((x) => x.uid === id)); if (b.dark) { const u = units.get('e' + id); u.lit = b.has('wick'); paint(u); } } waves(); intents(); snd('whoosh'); if (e.again) weave.replaceChildren(h('i'), h('i'), h('i')); await banner((e.again ? '<small>' + D.ACTIONS + ' actions and new cards</small>' : '') + (e.n === e.of ? 'Final wave' : 'Wave ' + e.n), e.again ? 850 : 650); if (mid && mid.wave === e.n) await pause9(); }
        else if (e.t === 'taunt') { units.get('h' + e.hero).taunt = true; paint(units.get('h' + e.hero)); }
        else if (e.t === 'stun') { o.stun = true; o.cold = !!e.cold; if (e.cold) { snd('shield'); iced(o); } paint(o); }
        else if (e.t === 'chain') { const L = field.living, a = units.get('e' + e.from); snd('hit'); if (L && !calm) { const [x0, y0] = L.at(a.body), [x1, y1] = L.at(o.body); L.add({ k: 'zap', x: x0, y: y0, X: x1, Y: y1, r: 13, f: Math.random() * 99, fork: 3, life: 0.3, grow: 0.3 }); } await wait(170); }
        else if (e.t === 'iced') { iced(o); snd('shield'); o.cold = true; setHand(order); pop(o, 'Frozen!', 'say'); if (!told.ice) { told.ice = 1; say(D.HEROES[e.hero].name + ' is frozen', 'Firefly Jar and Night Light melt the ice at once. It is gone after your next turn anyway.'); } await wait(480); }
        else if (e.t === 'melt') { if (o.ice) { thaw(o); snd('heal'); burst(o.body, 'heal'); setHand(order); await wait(240); } }
        else if (e.t === 'passive') { if (e.key === 'quick') { o.quick = e.n; paint(o); pop(o, '+' + e.n + '%<small>' + e.name + '</small>', 'heal'); } else if (e.key === 'hearth') { pop(o, e.name, 'say'); o.spr.act('cast', 420 * K.speed()); const L = field.living, t = units.get('h' + e.who); if (L && t && !calm) { const [x0, y0] = L.at(o.body), [x1, y1] = L.at(t.body); for (let j = 0; j < 5; j++) L.add({ k: 'fire', x: x0 - 24, y: y0 - 34, X: x1 + (Math.random() - 0.5) * 30, Y: y1 + (Math.random() - 0.5) * 30, r: 7 + Math.random() * 5, w: (Math.random() - 0.5) * 70, life: 0.26 + 0.03 * j }); } await wait(240); } else if (e.key === 'ringing') { pop(o, e.name, 'say'); o.spr.act('cast', 420 * K.speed()); await wait(200); } else if (e.key === 'flower') { o.spr.act('cast', 420 * K.speed()); } else if (e.key === 'static') { pop(o, e.name, 'say'); o.spr.act('cast', 420 * K.speed()); const L = field.living; for (const id of e.uids) { const t = units.get('e' + id); if (L && t && !calm) { const [x0, y0] = L.at(o.body), [x1, y1] = L.at(t.body); L.add({ k: 'zap', x: x0, y: y0, X: x1, Y: y1, r: 11, f: Math.random() * 99, fork: 2, life: 0.3, grow: 0.25 }); } } snd('hit'); await wait(230); } }
        else if (e.t === 'extra') { pop(units.get('h' + e.hero), 'Again!', 'say'); snd('whoosh'); await wait(160); }
        else if (e.t === 'deck') { seaOn(e.v); snd('whoosh'); if (!told['deck' + e.v]) { told['deck' + e.v] = 1; say(e.v > 0 ? 'You are uphill' : 'The ship rolls over to the other side', e.v > 0 ? 'This turn you hit 33% harder.' : 'This turn they hit 33% harder. Use shields, and heal.'); } await wait(260); }
        else if (e.t === 'tide') { snd('wave9'); for (const id of e.cards) { const el = cards.get(id); if (el) el.classList.add('washed9'); } await wait(520); setHand(e.snap); seaOn(); if (!told.tide) { told.tide = 1; say('The sea has taken two cards', 'Play the wet cards first, or move the good ones to the right.'); } await wait(160); }
        else if (e.t === 'loot') { const el = cards.get(e.card), to = o.body.getBoundingClientRect(); snd('fingers'); o.spr.act('fingers'); if (el && !calm) { const r = el.getBoundingClientRect(), c9 = el.cloneNode(true); c9.classList.add('taken9'); c9.style.cssText = 'position:fixed;z-index:60;margin:0;transform:none;left:' + r.left + 'px;top:' + r.top + 'px;width:' + r.width + 'px;height:' + r.height + 'px'; document.body.append(c9); c9.animate([{ transform: 'none' }, { transform: 'translate(0,-34px) rotate(-7deg) scale(1.08)', offset: 0.28 }, { transform: 'translate(' + (to.left + to.width / 2 - r.left - r.width / 2) + 'px,' + (to.top + to.height * 0.4 - r.top - r.height / 2) + 'px) rotate(24deg) scale(.28)', opacity: 0.9 }], { duration: 620 / K.speed(), easing: 'cubic-bezier(.5,0,.3,1)' }).onfinish = () => c9.remove(); } setHand(e.snap); await wait(620); intents(); pop(o, '\u201cMine now.\u201d', 'say'); if (!told.loot) { told.loot = 1; say('He has taken your best card', 'Hit him hard enough before your turn ends, and he drops it.'); } await wait(380); }
        else if (e.t === 'dropped') { snd('merge'); const to = hand.getBoundingClientRect(), r = o.body.getBoundingClientRect(); setHand(e.snap, null, { uid: e.card, x: r.left + r.width / 2 - to.left - 40, y: r.top + r.height * 0.4 - to.top }); const c = cards.get(e.card); if (c) twitch(c, 'bump'); await wait(300); }
        else if (e.t === 'under') { snd('under'); o.dived = true; o.body.classList.add('dived9'); paint(o); const L = field.living; if (L && !calm) { const [x0, y0, , h0] = L.at(o.body); for (let i = 0; i < 16; i++) { const a = -Math.PI * (0.15 + 0.7 * Math.random()), v = 90 + Math.random() * 170; L.add({ k: 'snow', x: x0 + (Math.random() - 0.5) * 46, y: y0 + h0 * 0.42, vx: Math.cos(a) * v, vy: Math.sin(a) * v, r: 3 + Math.random() * 5, f: Math.random() * 6, w: 1, life: 0.5 + Math.random() * 0.4 }); } } pop(o, e.four ? '\u201cFour minutes!\u201d' : 'Under', 'heal'); await wait(e.four ? 620 : 260); }
        else if (e.t === 'up') { o.dived = false; o.body.classList.remove('dived9'); paint(o); }
        else if (e.t === 'copy') { intents(); o.intent.classList.remove('said9'); void o.intent.offsetWidth; o.intent.classList.add('said9'); snd('copy9'); if (!told.copy) { told.copy = 1; say('They copy your last card', 'After an attack, they attack. End your turn with a shield or a healing card, and they can hardly hurt you.'); } }
        else if (e.t === 'air') { seaOn(); sea.classList.remove('puff9'); void sea.offsetWidth; sea.classList.add('puff9'); if (e.n > 0) snd('under'); if (e.v === 3 && e.n < 0 && !told.air) { told.air = 1; say('Only 3 breaths left', 'Beat an enemy, and you get 4 back. Without any air, every card hurts whoever plays it.'); } await wait(e.n > 0 ? 160 : 0); }
        else if (e.t === 'choke') { snd('under'); pop(o, 'No air!', 'say'); await wait(150); }
        else if (e.t === 'icewall') { if (!calm) { const w9 = h('i', 'icewall9'); field.append(w9); setTimeout(() => w9.remove(), 1700); } snd('shield'); say('Neve holds the water back', 'You can breathe again: 12 breaths, for the last wave.'); await wait(700); }
        else if (e.t === 'refuse') {
          const H = units.get('h' + b.team()[0].i); let s9 = field.querySelector('.between9'); if (o.spr.lend) o.spr.lend(1);
          if (!s9) { await wing(o.body, H.body, 620, 1); if (field.living) field.living.drop('falcon'); /* it has landed */ s9 = h('div', 'between9'); s9.append(K.bare(() => g.Scene.figure('falcon', 1.5))); const f9 = field.getBoundingClientRect(), v9 = o.body.getBoundingClientRect(), n9 = H.body.getBoundingClientRect(); s9.style.left = (v9.left + v9.width / 2) * 0.82 + (n9.left + n9.width / 2) * 0.18 - f9.left + 'px'; s9.style.top = v9.bottom + 34 - f9.top + 'px'; field.append(s9); snd('trap'); pop(o, '\u201cGo on! What are you waiting for?\u201d', 'say'); say('The falcon will not do it', 'It lands between the two of them, and turns its back on Vera.'); await wait(900); }
          else { twitch(s9, 'shake'); snd('trap'); pop(o, '\u201cPlease...\u201d', 'say'); await wait(620); }
        }
        else if (e.t === 'gone') { pop(o, 'Nobody there', 'say'); await wait(200); }
        else if (e.t === 'swag') { o.swag = e.v; paint(o); if (e.v) pop(o, '+' + e.v + '% next card', 'heal'); await wait(e.v ? 180 : 0); }
        else if (e.t === 'held') { snd('ult'); pop(o, 'Not tonight!', 'say'); burst(o.body, 'heal'); await wait(620); }
        else if (e.t === 'mark' && D.ENEMIES[o.u.kind].perch) { const u = units.get('h' + e.who); if (o.spr.lend) o.spr.lend(1); await wing(o.body, u.body, 520, 1, ofBird()); prey(u, true, 1); snd('trap'); pop(u, 'Marked', 'say'); await wait(420); }
        else if (e.t === 'beam') { beamOn(); snd('whisper'); }
        else if (e.t === 'glare') { const L = field.living; if (L && !calm && o) { const [x0, y0, , h0] = L.at(o.body); L.add({ k: 'look9', x: x0, y: y0, r: Math.max(70, h0 * 0.6), f: o.u.side === 'hero' ? 0.25 : -0.25, life: 0.55 }); } snd('whisper'); glareOn(); if (!told.glare && b.turn > 1) { told.glare = 1; say(o.u.side === 'hero' ? 'Now it is on you' : 'Now it is on them', 'It burns whoever it is on when your turn ends. Every card that hits a mirror throws it over.'); } await wait(260); }
        else if (e.t === 'scorch') { const L = field.living; if (L && !calm) { const [x0, y0, , h0] = L.at(o.body); for (let i = 0; i < 3; i++) L.add({ k: 'look9', x: x0, y: y0, r: Math.max(80, h0 * 0.7), f: 0.2 * (i - 1), t: -0.05 * i, life: 0.6 }); } snd('ult'); twitch(o.body, 'flare'); await wait(300); }
        else if (e.t === 'shade') { glareOn(); const s9 = units.get('h1'); if (s9) { s9.spr.act('cast'); pop(s9, 'Stay behind me', 'say'); } say('A very small fox sits down in the light', 'From now on it burns only half as much on your side.'); await banner('<small>A very small fox sits down in the light</small>Stay behind Soot', 1300, 'gold'); }
        else if (e.t === 'known') { snd('block'); o.spr.act('guard', 420 * K.speed()); pop(o, '\u201cAgain?\u201d', 'say'); if (!told.known) { told.known = 1; say('He has seen that one before', 'The same card twice in a turn does nothing to him. Play something else.'); } await wait(420); }
        else if (e.t === 'wing') { birdOn(); snd('ult'); twitch(field, 'bright'); await banner('<small>It does not wait to be told</small>The falcon strikes with every card', 1300, 'gold'); }
        else if (e.t === 'shaken') { snd('win'); pop(units.get('h' + e.hero), 'Shaken off!', 'say'); intents(); await wait(240); }
        else if (e.t === 'swoop' && e.wild) { wild.classList.add('gone'); await wing(wild, o.body, 300, 0.5); setTimeout(() => birdOn(), 330 * K.speed()); }
        else if (e.t === 'swoop') { const V = units.get('h' + D.HEROES.findIndex((x) => x.id === 'vera')); if (V) { if (V.spr.lend) V.spr.lend(1); await wing(V.body, o.body, 300, 0.5); if (V.spr.lend) setTimeout(() => V.spr.lend(0), 330 * K.speed()); } }
        else if (e.t === 'stoop') { wild.classList.add('gone'); await wing(wild, o.body, 340, 0.5); setTimeout(() => birdOn(), 360 * K.speed()); if (!told.stoop) { told.stoop = 1; say('The falcon helps', 'At the end of every turn it comes down on whoever you hit last.'); } }
        else if (e.t === 'netted') { wild.classList.add('gone'); await wing(wild, o.body, 420); snd('trap'); birdOn(); pop(o, '\u201cGot it!\u201d', 'say'); twitch(o.has9 || o.body, 'shake'); if (!told.net) { told.net = 1; tips.push(['Let it out', 'The falcon cannot help while it is in the net. Beat whoever has it.', 'net9']); } await wait(420); }
        else if (e.t === 'freed') { snd('win'); if (o.has9) { o.has9.remove(); o.has9 = null; } pop(o, 'Free!', 'heal'); await wing(o.body, wild, 420); birdOn(); }
        else if (e.t === 'onward') { const a = units.get('e' + e.from); snd('whoosh'); if (a) await wing(a.body, o.body, 380); }
        else if (e.t === 'mark') { const u = units.get('h' + e.who); prey(u, true); snd('trap'); pop(u, 'Marked', 'say'); await wait(520); }
        else if (e.t === 'unmark') { const u = units.get('h' + e.hero), bird = u.prey && u.prey.classList.contains('bird'); prey(u, false); if (bird) { const V = [...units.values()].find((x) => x.u.side === 'enemy' && D.ENEMIES[x.u.kind].perch); if (V) { if (V.u.alive) await wing(u.body, V.body, 380, 1, ofBird()); if (V.spr.lend) V.spr.lend(0); } } }
        else if (e.t === 'steady') { intents(); twitch(o.intent, 'louder'); }
        else if (e.t === 'spoiled') { snd('win'); intents(); pop(o, e.loot ? '\u201cOops!\u201d' : D.ENEMIES[o.u.kind].oops || ((D.ENEMIES[o.u.kind] || {}).she ? 'Fzzzt...' : D.ENEMIES[o.u.kind].folk ? 'It misses!' : 'He misses!'), 'say'); await wait(560); }
        else if (e.t === 'piece') { snd('merge'); intents(); twitch(o.intent, 'louder'); pop(o, e.v ? 'It moves!' : 'Got it!', 'say'); await wait(480); }
        else if (e.t === 'taken') { snd('win'); twitch(field, 'bright'); await banner('<small>The third piece of the sun</small>Nim has it!', 1100, 'gold'); }
        else if (e.t === 'burst') { const L = field.living, a = units.get('e' + e.from); snd('trap'); if (L && !calm) { const [x0, y0] = L.at(a.body), [x1, y1] = L.at(o.body); L.smash(x0, y0, 0); L.add({ k: 'zap', x: x0, y: y0, X: x1, Y: y1, r: 14, f: Math.random() * 99, fork: 3, life: 0.34, grow: 0.3 }); } await wait(200); }
        else if (e.t === 'skip') { o.stun = false; pop(o, o.cold ? 'Frozen' : 'Stunned'); if (o.cold) thaw(o); paint(o); await wait(400); }
        else if (e.t === 'down' && e.yields) { const L = g.Voice && g.Voice.foe((D.ENEMIES[o.u.kind] || {}).tongue || o.art, 'yields'); if (L) L.play(0.1); o.spr.act('sulk'); snd('down'); paint(o); pop(o, '\u201c' + (D.ENEMIES[o.u.kind].bow || 'I LET you win!') + '\u201d', 'say'); await wait((D.ENEMIES[o.u.kind].acts ? 1300 : 700)); }
        else if (e.t === 'down' && o.u.kind === 'twig' && !calm) { o.spr.act('fall'); snd('slam'); await wait(560); burst(o.body, 'die'); paint(o); await wait(240); }
        else if (e.t === 'down' && (D.ENEMIES[o.u.kind] || {}).folds && !calm) { if (o.ice) thaw(o); o.spr.act('fold'); snd('down'); await wait(520); burst(o.body, 'die'); paint(o); if (!o.u.up && b.folded.length && !told.fold) { told.fold = 1; say('It will rise again', 'Unless nobody is left standing when your turn ends.'); } await wait(160); }
        else if (e.t === 'down') { snd('down'); burst(o.body, 'die'); paint(o); await wait(420 * brisk()); }
        else if (e.t === 'enemyphase') { if (arena) await home9(); sel = null; lay(); for (const u of units.values()) if (u.u.side === 'enemy') { u.shield = 0; } await wait(200); }
        else if (e.t === 'trap') { snd('trap'); twitch(field, 'shake'); if (SNAP && !calm && field.living) { const L = field.living, r9 = field.getBoundingClientRect(); for (let i = 0; i < 60; i++) L.add({ k: 'snow', x: Math.random() * r9.width, y: -20 - Math.random() * 60, vx: 60 + Math.random() * 120, vy: 260 + Math.random() * 260, r: 5 + Math.random() * 10, f: Math.random() * 6, w: 2, life: 0.8 + Math.random() * 0.6 }); } await banner(SNAP ? 'Cold snap!' : 'Spikes!', SNAP ? 620 : 420); }
        else if (e.t === 'act') { if (arena) { await arena.go('foe', 260 * K.speed()); arena.hold(true); } const own = D.ENEMIES[o.u.kind].acts, mv = e.film || (own && (own[e.k] || (e.k === 'sweep' && 'whiteout'))) || 'strike', live = o.spr.perform && (e.k === 'atk' || e.k === 'sweep' || (own && own[e.k])); if (!o.spr.perform) twitch(o.body, 'lunge-d'); if (!live) o.spr.act(e.k === 'guard' || e.k === 'fetch' ? e.k : 'strike', 420 * K.speed()); if ((D.ENEMIES[o.u.kind] || {}).crown && (e.k === 'guard' || e.k === 'fetch')) { for (const u of units.values()) if (u.u.side === 'hero') u.spr.act('uncrowned'); if (e.k === 'fetch') { pop(o, '\u201cMINE!\u201d', 'say'); await wait(650); } }
          if (g.Voice && !calm && !(window.Cutin.on && D.ENEMIES[o.u.kind].boss)) { const L = g.Voice.foe((D.ENEMIES[o.u.kind] || {}).tongue || o.art, e.k) || (own && own[e.k] && g.Voice.line(own[e.k])); if (L) { L.play(0.05); if (!['fetch', 'summon', 'fray'].includes(e.k)) pop(o, '\u201c' + L.text + '\u201d', 'say'); } }
          if (window.Cutin.on && D.ENEMIES[o.u.kind].boss) {
            const def = D.ENEMIES[o.u.kind], angry = o.art === def.angryArt;
            const line = g.Voice && !calm ? g.Voice.foe((D.ENEMIES[o.u.kind] || {}).tongue || o.art, e.k) || (own && own[e.k] && g.Voice.line(own[e.k])) : null; if (line && !(g.Living && g.Living.foeShots[o.art] && g.Living.foeShots[o.art][e.k])) line.play(0.05);
            if (e.film && g.Ultimate && g.Ultimate.can(e.film, o.art)) { field.style.setProperty('--ult', e.film === 'whiteout' ? '#cfeaff' : '#ffe27a'); await g.Ultimate.play(field, { hero: o.art, heroName: def.name, move: e.film, name: e.name, speed: K.speed(), calm, sound: snd }); }
            else await window.Cutin.play(field, { line, tune: own && own[e.k], villain: true, angry, art: o.art, weapon: angry ? def.angryWeapon : def.weapon, minion: def.minion && K.artOf(def.minion), ink: !!def.ink, move: e.k, name: e.name, big: e.k === 'atk' || e.k === 'sweep', hits: e.hits.map((x) => ({ hero: D.HEROES[x.hero].id, blocked: x.blocked })), speed: K.speed(), calm, sound: snd }); if (live) { const a9 = own && g.Living && (g.Living.ACTS[o.art] || {})[mv]; if (!(a9 && !calm && g.Sound.land(mv, a9.ms * (a9.hit || 0.5) * K.speed()))) snd('whoosh'); if (e.film && !calm) field.classList.add('ulting'); await o.spr.perform(mv, e.hits.map((x) => units.get('h' + x.hero).body), field, K.speed()); if (e.film && !calm) { field.classList.remove('ulting'); const boom = h('div', 'boom'); field.append(boom); twitch(field, 'quake2'); setTimeout(() => boom.remove(), 900); } } if (e.k === 'summon' && def.call) pop(o, def.call); if (e.k === 'fray' && g.STORY) pop(o, g.STORY.FRAY || 'Fray'); continue;
          } if (e.k === 'fray') pop(o, (g.STORY && g.STORY.FRAY) || 'Fray'); if (e.k === 'summon') pop(o, D.ENEMIES[o.u.kind].call || 'To me!'); if (e.k === 'snuff') pop(o, 'Lights out'); if (live) { snd('whoosh'); await o.spr.perform(mv, [...e.hits.map((x) => units.get('h' + x.hero).body), ...(e.ward ? [units.get('ward').body] : [])], field, K.speed()); } else await wait(170); }
        else if (e.t === 'rally') { for (const u of units.values()) if (u.u.side === 'enemy' && u.u.alive) { paint(u); burst(u.body, 'power'); pop(u, 'Power +' + e.v); } await wait(350); }
        else if (e.t === 'spawn' && e.up) { const was = units.get('e' + e.from), u9 = b.enemies.find((x) => x.uid === e.uid); addUnit(u9); const n9 = units.get('e' + e.uid); if (was) { was.el.replaceWith(n9.el); units.delete('e' + e.from); } n9.spr.act('unfold'); snd('shield'); pop(n9, 'Up again!', 'say'); await wait(520); }
        else if (e.t === 'spawn') { addUnit(b.enemies.find((x) => x.uid === e.uid)); await wait(250); }
        else if (e.t === 'enrage') { if (mid && mid.rage) await pause9(); snd('trap'); const def = D.ENEMIES[o.u.kind], turns = g.Living && g.Living.foeShots[def.angryArt]; o.art = def.angryArt; if (turns && turns.enrage && window.Cutin.on) await window.Cutin.play(field, { line: g.Voice && !calm ? g.Voice.foe(def.tongue || def.angryArt, 'enrage') : null, villain: true, angry: true, art: def.angryArt, move: 'enrage', name: def.angryText, big: true, hits: [], speed: K.speed(), calm, sound: snd }); if (def.angryArt !== o.u.kind) { o.spr = A.sprite(o.art, def.size || 4.3); o.body.replaceChildren(o.spr, o.mark); } else o.spr.act('cast', 900 * K.speed()); paint(o); twitch(field, 'shake'); await banner(def.angryText, 900); }
        else if (e.t === 'over') { snd(e.result === 'win' ? 'win' : 'lose'); for (const u of units.values()) if (u.hp > 0 && (u.u.side === 'hero') === (e.result === 'win')) u.spr.act('happy'); if (b.ward && e.result === 'win') units.get('ward').spr.act('happy'); await banner(e.result === 'win' ? 'Victory' : b.ward && !b.ward.alive ? W9().last + ' goes out' : 'Your heroes fall', 1000, e.result === 'win' ? 'gold' : ''); }
      }
    }
    // The falcon, from one place to another. h: how far through its flight it strikes; after that it turns for home
    function strung(from, to, life, bend) { const L = field.living; if (!L || calm) return; const [x0, y0] = L.at(from), [x1, y1] = L.at(to); L.add({ k: 'line9', x: x0, y: y0, X: x1, Y: y1, bend, life: life * K.speed(), tight: 0.45 }); } // a red thread between two of them
    function bells(o, n, life) { const L = field.living; if (!L || calm) return; const [x0, y0, , h0] = L.at(o.body); for (let i = 0; i < n; i++) { const a = -2.7 + (i + 0.5) / n * 2.3; L.add({ k: 'note9', x: x0, y: y0, X: x0 + Math.cos(a) * h0 * 0.42, Y: y0 + Math.sin(a) * h0 * 0.42, r: 11, t: -0.05 * i, life: life * K.speed() }); } }
    async function wing(from, to, ms, h9 = 1, kind = 'falcon') { const L = field.living; if (!L || calm) return wait(ms * 0.4); const [x0, y0] = L.at(from), [x1, y1] = L.at(to), k = K.speed(), life = ms / h9 / 1000 * k; L.add(kind === 'crow' ? { k: 'crow', x: x0 + 20, y: y0 - 50, X: x1, Y: y1 - 34, small: 26, r: 46, life, f: 3 } : { k: 'falcon', x: x0 - 26, y: y0 - 34, X: x1, Y: y1 - (h9 < 1 ? 0 : 34), small: 0.10, r: h9 < 1 ? 0.24 : 0.17, h: h9, life, f: 3 }); snd('whoosh'); await wait(ms); }
    async function act(fn) {
      if (busy) return; busy = true; app.classList.add('busy'); end.disabled = true;
      let ev = fn();
      while (ev) {
        await playback(ev);
        if (!field.isConnected) return;
        ev = null;
        if (b.over) { app.classList.remove('busy'); return o_.onEnd(b); }
        if (b.actions < 1 && !b.freeMove) { await wait(250); ev = b.endTurn(); } // nothing left to do
      }
      for (const o of units.values()) { if (o.u.side === 'ward') { lamps(o.u.lights); continue; } if (o.u.side === 'enemy') o.lit = b.seen(o.u); o.shield = o.u.shield; o.hp = o.u.hp; o.bleed = o.u.bleed || 0; o.tag = o.u.tag || 0; o.notes = o.u.notes || 0; o.seeds = (o.u.seeds || []).length; o.soon = o.seeds ? Math.min(...o.u.seeds.map((q) => q.in)) : 0; o.tie = o.u.tie || 0; o.charge = o.u.charge || 0; o.stun = !!o.u.stun; o.taunt = !!o.u.taunt; o.swag = o.u.swag || 0; if (!!o.dived !== !!o.u.under) { o.dived = !!o.u.under; o.body.classList.toggle('dived9', o.dived); } o.might = o.u.side === 'hero' && b.might ? b.might.v : 0; o.ready = o.u.side === 'hero' && b.hand.some((c) => c.hero === o.u.i && c.skill === 2); paint(o); }
      if (arena) await home9(); if (!field.isConnected) return; busy = false; app.classList.remove('busy'); refresh(); robot();
    }
    function robot() { // the Auto button plays the next action, pausing while a panel is open
      clearTimeout(robot.t); if (!K.auto) return;
      robot.t = setTimeout(() => { if (!K.auto || b.over || !field.isConnected) return; if (busy) return; if (!K.sheet.hidden) return robot(); sel = null; act(() => window.Auto.act(b, window.Auto.choose(b))); }, 300 * K.speed());
    }
    b.heroes.filter((x) => !x.out).forEach((x) => window.Cut3D.warm(D.HEROES[x.i].id)); if (g.Voice) setTimeout(() => g.Voice.learn([...b.heroes.filter((x) => !x.out).map((x) => D.HEROES[x.i].id), ...b.waves.flat()]), 300);
    b.waves.flat().forEach((k) => { const d = D.ENEMIES[k]; if (d && d.boss) { if (g.Living && g.Living.foeShots[K.artOf(k)]) setTimeout(() => g.Living.warm('lbust'), 900); window.Cut3D.warm(K.artOf(k)); window.Cut3D.warm(d.angryArt); if (g.Scene.has(d.angryArt)) g.Scene.load('who/' + d.angryArt); } });
    window.HD.warm(b.heroes.filter((x) => !x.out).map((x) => D.HEROES[x.i]));
    b.heroes.filter((x) => !x.out).forEach(addUnit); if (b.ward) addWard(); b.enemies.forEach(addUnit);
    say(o_.title, 'Shuffling your cards.');
    if (window.__resize) removeEventListener('resize', window.__resize); window.__resize = () => { if (hand.isConnected) lay(); }; addEventListener('resize', window.__resize);
    window.__battle = b; busy = false; act(() => b.start());
  }

  g.Fight = { play: play_ };
})(window);
