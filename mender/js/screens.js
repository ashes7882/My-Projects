// Every screen outside a fight: title, story map, dialogue, stage prep, results, heroes and gear.
(function () {
  const D = window.DATA, G = window.Game, S = window.STORY, A = window.Art, K = window.Kit, { h, btn, show, snd } = K;
  let sv = null, hard = false, slot = -1, chap = 1;

  // ---------- saving ----------
  const KEY = S.SAVE || 'mender.save', TT = S.TITLE || { small: 'The', big: 'Mender', place: 'title', cast: [['wren', 7], ['odo', 7.4], ['moth', 7]], text: 'The sky tore. The Keep shut its gate. She has a needle, and she is going in.', thread: '#ff4231' };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch (e) {} };
  const load = () => { try { const s = JSON.parse(localStorage.getItem(KEY)); return s && s.v === 2 ? G.update(s) : null; } catch (e) { return null; } };

  // Outfits: open with the third extra copy of a hero, then worn everywhere until they are changed.
  const outfit = (i) => (window.OUTFITS || {})[D.HEROES[i].id], skinOf = (i) => (window.SKINS || {})[D.HEROES[i].id], hasLook = (i, k = 1) => k === 2 ? !!(skinOf(i) && sv.heroes[i]) : !!(outfit(i) && sv.heroes[i] && (sv.heroes[i].bond || 0) >= G.BOND.look), inLook = (i, v = sv) => { const he = v && v.heroes[i], k = he ? +he.look || 0 : 0; return k === 2 ? (skinOf(i) ? 2 : 0) : k && outfit(i) && (he.bond || 0) >= G.BOND.look ? 1 : 0; }; // 0 everyday, 1 the outfit, 2 the skin
  const dress = (v = sv) => { if (window.Living && window.Living.wear) { let came = false; const p = window.Living.wear(Object.fromEntries(D.HEROES.map((d, i) => [d.id, inLook(i, v)]))); p.then(() => { came = true; }); setTimeout(() => { if (!came) p.then(() => { if (K.app.querySelector('.tav') && window.__game.home) window.__game.home(); }); }, 60); return p; } }; // a skin that comes late: the tavern is set up again with it
  const wear = (i, k) => { if (k && !hasLook(i, k)) return; sv.heroes[i].look = k; dress(); save(); };
  const seen = (i, on, f) => { const L = window.Living; return !L || !L.asIf ? f() : on ? L.asIf(D.HEROES[i].id + (on === 2 ? '*' : ''), f) : L.bare(f); }; // the hero in the outfit, or in everyday clothes, whatever is worn

  // ---------- shared pieces ----------
  const MONEY = { ...(S.GEM ? { gem: ['gem', 'Sunstones'] } : {}), coin: ['coin', 'Coins'], tome: ['book', 'Tomes'], silk: ['needle', 'Silk'], seal: ['seal', 'Seals'] };
  const amount = (k, n) => '<span class="amt ' + k + '" title="' + MONEY[k][1] + '">' + A.icon(MONEY[k][0]) + n + '</span>';
  const purse = (only) => h('div', 'purse', Object.keys(MONEY).filter((k) => (only ? only.includes(k) : k !== 'gem')).map((k) => amount(k, S.SAVE && sv[k] > 9999 ? Math.floor(sv[k] / 100) / 10 + 'k' : sv[k] || 0)).join(''));
  const price = (c) => Object.keys(c).map((k) => '<span class="amt ' + k + (sv[k] < c[k] ? ' no' : '') + '">' + A.icon(MONEY[k][0]) + c[k] + '</span>').join('');
  const stars = (bits) => '<span class="stars">' + [1, 2, 4].map((b) => '<i class="' + (bits & b ? 'on' : '') + '">' + A.icon('star') + '</i>').join('') + '</span>';
  const menuBtn = () => { const m = btn('menub', S.SAVE ? A.icon('bars') : 'Menu', () => K.menu(...(window.Intro ? [btn('btn alt', 'How the world got dark <small>The beginning, once more</small>', () => { K.close(); window.Intro.play(goHome); })] : []), btn('btn alt', 'Title screen <small>Your progress is saved</small>', () => { K.close(); title(); }))); m.setAttribute('aria-label', 'Menu'); return m; };
  const forTests = () => !window.Phone || / test/.test(window.Phone.version()), gift = () => { const t = S.TRY; if (!t || !S.GEM || !sv || sv.gift === t.id || !forTests()) return; sv.gift = t.id; sv.gem = (sv.gem || 0) + t.gem; save(); }; // sunstones to try the jars with, once
  const goHome = () => window.Home.home(), homeBtn = () => { const b = btn('homeb', A.icon('home'), goHome); b.setAttribute('aria-label', 'Home'); return b; };
  function hub(tab, ...body) {
    if (S.SAVE) { K.theme(chap); const p = h('div', 'top2'), b = homeBtn(); p.append(b, purse(), menuBtn()); return show(p, ...body); } // everything opens from the tavern
    const nav = h('nav', 'nav'), dot = Object.keys(sv.heroes).some((i) => G.canImprove(sv, +i));
    for (const [id, name, ic, go] of [['story', 'Story', 'sword', storyMap], ['heroes', 'Heroes', 'crown', heroes], ['gear', 'Gear', 'bag', gear]]) {
      const b = btn(id === tab ? 'on' : '', A.icon(ic) + name + (id === 'heroes' && dot ? '<u></u>' : ''), () => go()); if (id === tab) b.setAttribute('aria-current', 'page'); nav.append(b);
    }
    K.theme(chap); const p = h('div', 'top2'); p.append(purse(), menuBtn()); show(p, ...body, nav);
  }
  const STAT = { atk: 'attack', max: 'health', def: 'defence', luck: 'luck', spirit: 'spirit' };
  const itemArt = (it) => '<div class="it r' + it.rar + '">' + A.icon(D.SLOTS[it.slot].icon) + '<em>' + A.icon(D.SETS[it.set].icon) + '</em>' + (it.plus ? '<b>+' + it.plus + '</b>' : '') + '</div>';
  const itemLine = (it) => '+' + G.itemStat(it) + '% ' + STAT[G.mainOf(it)], extras = (it) => (it.extra || []).map(([k, v]) => '+' + v + '% ' + STAT[k]).join(', ');

  const dawned = (v) => !!(S.DAWN && v && G.cleared(v, S.DAWN.id)); // the city has its morning back

  // ---------- title ----------
  function title() {
    sv = null; K.theme(1); const old = load(); dress(old); const t = h('div', 'title'), p = h('div', 'poster'), cast = h('div', 'cast'), f = h('div', 'foot');
    for (const [n, z] of TT.cast) if (window.Scene.has(n)) cast.append(A.sprite(n, z));
    if (dawned(old)) t.classList.add('dawned'); p.append(K.room(4, dawned(old) ? S.DAWN.place : TT.place), cast, h('div', 'logo', '<small>' + TT.small + '</small><h1>' + TT.big + '</h1><svg viewBox="0 0 330 34" aria-hidden="true"><path class="th" d="M4 20C40 4 62 30 96 17S150 6 176 18s52 8 92-1" fill="none" stroke="' + TT.thread + '" stroke-width="2.6" stroke-linecap="round"/><path d="M262 18.6L326 4.5 268 22.5c-7 2-9-3-6-3.9z" fill="#f6dfae" stroke="#6b4311" stroke-width=".8"/></svg>'));
    f.append(h('p', '', dawned(old) ? ((Object.entries(S.ENDS || {}).reverse().find(([id, e]) => e.text && G.cleared(old, id)) || [])[1] || S.DAWN).text : TT.text));
    const begin = () => { K.close(); sv = G.newSave(); dress(); hard = false; chap = 1; save(); const on = () => prep(G.LIST[0].id, true); window.Intro ? window.Intro.play(on) : on(); };
    if (old) { const c = G.current(old); f.append(btn('btn', 'Continue <small>' + (c ? 'Stage ' + c.id + ': ' + c.name : S.SOON ? 'Coming next: ' + S.SOON : 'Every chapter complete') + '</small>', () => { sv = old; hard = false; chap = c ? c.ch : S.CHAPTERS.length; S.SAVE ? goHome() : storyMap(); })); }
    f.append(btn(old ? 'btn alt' : 'btn', 'New game', () => {
      if (!old) return begin();
      const d = h('div'); d.style.cssText = 'display:grid;gap:14px'; d.append(h('p', '', 'This erases your heroes, gear and story progress. It cannot be undone.'), btn('btn alt', 'Erase and start over', begin)); K.popup('Start over?', d, 'Keep my game');
    }), btn('btn alt', 'How to play', K.help));
    const newest = G.LIST[G.LIST.length - 1], tester = forTests(); // never in the version for the shops
    if (tester && S.SAVE && !(old && G.open(old, newest.id))) f.append(btn('skipto', 'Testers: jump to ' + newest.name, () => { const d = h('div'); d.style.cssText = 'display:grid;gap:14px'; d.append(h('p', '', 'This marks every stage before it as finished, and gives your heroes the levels and gear they would have by then.'), btn('btn', 'Jump ahead', () => { K.close(); sv = old || G.newSave(); dress(); G.skipTo(sv, newest.id); hard = false; chap = newest.ch; save(); goHome(); })); K.popup('Jump to ' + newest.name + '?', d, 'Not now'); }));
    t.append(p, f); show(t);
  }

  // ---------- story map ----------
  function storyMap() {
    const ch = S.CHAPTERS.find((c) => c.id === chap), after = S.CHAPTERS.find((c) => c.id === chap + 1), list = G.LIST.filter((s) => s.ch === ch.id), openHard = G.hardOpen(sv, ch.id); if (!openHard) hard = false;
    const head = h('div', 'chap'), got = G.chapterStars(sv, ch.id, hard);
    const turnTo = (n) => { if (!G.chapterOpen(sv, n)) return K.popup(S.CHAPTERS.find((c) => c.id === n).name, h('p', '', 'Finish this chapter first.')); chap = n; hard = false; storyMap(); };
    const name = h('div', 'cname', '<div><small>Chapter ' + ch.id + (hard ? ', hard' : '') + '</small><h1>' + ch.name + '</h1></div>'); const go = (n, t) => { const b = btn('turn', A.icon('up'), () => turnTo(n)); b.classList.add(t); b.setAttribute('aria-label', t === 'prev' ? 'Previous chapter' : 'Next chapter'); return b; };
    if (ch.id > 1) name.prepend(go(ch.id - 1, 'prev')); if (after) name.append(go(ch.id + 1, 'next')); head.append(name);
    const sw = h('div', 'seg'); for (const [m, n] of [[false, 'Normal'], [true, 'Hard']]) { const b = btn(m === hard ? 'on' : '', (m && !openHard ? A.icon('lock') : '') + n, () => { if (m && !openHard) { K.popup('Hard mode', h('p', '', 'Finish the chapter to unlock it. Enemies are much stronger, and they drop better gear.')); return; } hard = m; storyMap(); }); sw.append(b); }
    if (S.HARD !== false) head.append(sw);
    const chests = h('div', 'chests', '<p>' + A.icon('star') + got + '/' + list.length * 3 + '</p>');
    G.CHESTS.forEach((c, n) => { if (c.at > list.length * 3) return; const st = G.chestState(sv, ch.id, hard, n), b = btn('ch ' + st, '', () => {
      if (st === 'ready') { const r = G.openChest(sv, ch.id, hard, n), m = hard ? 2 : 1; save(); snd('win'); storyMap(); K.popup('Star chest', h('p', 'big', ['coin', 'silk', 'seal'].filter((k) => r[k]).map((k) => amount(k, r[k] * m)).join(' '))); }
      else K.popup('Star chest', h('p', '', st === 'taken' ? 'Already opened.' : 'Opens when you have ' + c.at + ' stars in this chapter.'));
    }); b.append(A.sprite(st === 'taken' ? 'chestOpen' : 'chest', 2), h('span', '', String(c.at))); b.setAttribute('aria-label', 'Star chest, ' + c.at + ' stars, ' + st); chests.append(b); });
    const STEP = 104, H = list.length * STEP + 190, box = h('div', 'climb'), path = h('div', 'path2'); path.style.height = H + 'px';
    const at = (n) => [50 + 24 * Math.sin(n * 1.15 + 0.4), H - 78 - n * STEP], curve = (a, z) => { let d = ''; for (let n = a; n <= z + 0.001; n += 0.1) { const [x, y] = at(n); d += (d ? 'L' : 'M') + x.toFixed(2) + ' ' + y.toFixed(1); } return d; }, sewn = list.filter((s) => G.cleared(sv, s.id, hard)).length;
    path.innerHTML = '<svg class="path" viewBox="0 0 100 ' + H + '" preserveAspectRatio="none" aria-hidden="true"><path class="way" d="' + curve(sewn, list.length) + '"/>' + (sewn ? '<path class="sewn" d="' + curve(0, sewn) + '"/>' : '') + '</svg>'; let now = null;
    list.forEach((s, n) => {
      const can = G.open(sv, s.id, hard), done = G.cleared(sv, s.id, hard), [x, y] = at(n);
      const b = btn('stage' + (done ? ' done' : can ? ' open' : '') + (s.boss ? ' boss' : s.elite ? ' elite' : '') + (x > 50 ? ' left' : ''), '<b>' + (s.boss ? A.icon('crown') : can ? n + 1 : A.icon('lock')) + '</b><span><strong>' + (can ? s.name : 'Locked') + '</strong>' + (can ? stars(G.starsOf(sv, s.id, hard)) : '') + '</span>', () => prep(s.id));
      b.disabled = !can; b.style.left = x + '%'; b.style.top = y + 'px'; path.append(b); if (can && !done) now = b;
    });
    const [nx, ny] = at(list.length), ready2 = after && G.chapterOpen(sv, after.id), nb = btn('stage boss next' + (nx > 50 ? ' left' : '') + (ready2 ? ' ready' : ''), '<b>' + A.icon(ready2 ? 'up' : 'ask') + '</b><span><strong>' + (after ? 'Chapter ' + after.id + ': ' + after.name : 'Next: ' + S.NEXT.name) + '</strong></span>', () => (after ? turnTo(after.id) : K.popup(S.NEXT.name, h('p', '', S.NEXT.text)))); nb.style.left = nx + '%'; nb.style.top = ny + 'px'; path.append(nb);
    const world = h('div', 'world' + (dawned(sv) && ch.id === 1 ? ' dawned' : '')), sky = K.room(4, dawned(sv) && ch.id === 1 ? S.DAWN.place : (S.MAP || { 1: 'title', 2: 'page' })[ch.id]); world.append(sky, h('div', 'veil'), box); box.append(path); head.append(chests); hub('story', head, world);
    const far = sky.firstChild, glide = () => { if (far && far.style) far.style.top = -(far.offsetHeight - world.clientHeight) * (box.scrollHeight - box.clientHeight > 4 ? Math.min(1, box.scrollTop / (box.scrollHeight - box.clientHeight)) : 1) + 'px'; }; box.onscroll = glide;
    box.scrollTop = now ? now.offsetTop - box.clientHeight / 2 : 0; glide();
  }

  // ---------- dialogue ----------
  const WHO = { castellan: ['The Castellan', 'castellan', '#b9413a'], quill0: ['Someone', 'quill0', '#4a4a46'], traveller: ['A traveller', 'traveller', '#4a4a46'], proof: ['The Proofreader', 'proof', '#4a4a46'], copyist: ['The Copyist', 'copyist', '#1c1c1a'], linnet: ['Linnet', 'linnet', '#d8432b'] };
  Object.assign(WHO, S.WHO); D.HEROES.forEach((d) => { WHO[d.id] = [d.name, d.id, 'var(--' + d.id + ')']; });
  function talk(lines, place, done) {
    if (!lines || !lines.length) return done();
    const t = h('div', 'talk'), stage = h('div', 'set'), box = h('div', 'said'), sides = [null, null], hold = { who: null }, els = [h('div', 'who2 l'), h('div', 'who2 r')]; let n = -1, last = 1, here = place, film = null;
    stage.append(K.room(9, place), ...els); t.append(stage, box); t.tabIndex = 0;
    const next = () => {
      if (!t.isConnected && n >= 0) return; if (++n >= lines.length) return done(); if (n) snd('tap');
      const [who, text, fx = {}] = lines[n], w = who && WHO[who]; t.classList.toggle('whispering', !!fx.whisper); if (fx.whisper) snd('whisper'); if (fx.place && fx.place !== here) { here = fx.place; const olds = [...stage.querySelectorAll('.room')], rm = K.room(9, here); rm.classList.add('fadein2'); olds[olds.length - 1].after(rm); setTimeout(() => olds.forEach((o) => o.remove()), 900); } if (fx.clear) { sides.fill(null); els.forEach((e) => e.replaceChildren()); }
      if (fx.shake) { t.classList.remove('quake'); void t.offsetWidth; t.classList.add('quake'); snd('slam'); } if (film && !fx.keep) { film.remove(); film = null; } if (fx.place || fx.rest) stage.classList.remove('sunlit'); if (fx.place) stage.classList.remove('dark'); if (fx.dark) { stage.classList.add('dark'); snd('down'); } if (fx.leave) { const i = sides.indexOf(fx.leave); if (i >= 0) { sides[i] = null; els[i].replaceChildren(); } } if (fx.light) { stage.classList.add('sunlit'); const he = els[sides.indexOf(fx.light)]; if (he && he.firstElementChild.act) he.firstElementChild.act('light'); snd('ult'); } if (fx.scene) { film = window.Scene.moment(fx.scene, snd); stage.append(film); } let side = sides.indexOf(who);
      if (fx.stay) hold.who = fx.stay; if (fx.leave) hold.who = null; if (w && side < 0) { side = fx.side !== undefined ? fx.side : sides[0] === null ? 0 : sides[1] === null ? 1 : hold.who && sides.includes(hold.who) ? 1 - sides.indexOf(hold.who) : 1 - last; sides[side] = who; els[side].replaceChildren(...(w[1] ? [A.sprite(w[1], 11)] : [])); els[side].classList.remove('in'); void els[side].offsetWidth; els[side].classList.add('in'); }
      if (w) last = side; els.forEach((e, i) => e.classList.toggle('on', (!!w && i === side) || (!!fx.rest && sides[i] === fx.rest) || (!!fx.light && sides[i] === fx.light) || (!!fx.gift && sides[i] === fx.gift) || (!!fx.look && sides[i] === fx.look) || (!!fx.act && sides[i] === fx.act[0]) || (!!fx.colour && sides[i] === fx.colour)));
      const voice = w && els[side].firstElementChild; if (voice && fx.bare && voice.act) voice.act('bare'); if (voice && fx.mood && voice.act) voice.act(fx.mood); if (voice && fx.grey && voice.act) voice.act('grey'); if (fx.colour) { const he = els[sides.indexOf(fx.colour)]; if (he) he.firstElementChild.act('colour'); stage.classList.add('sunlit'); setTimeout(() => stage.classList.remove('sunlit'), 2600); snd('ult'); } if (voice && voice.say) voice.say(text); if (fx.act) { const he = els[sides.indexOf(fx.act[0])]; if (he) he.firstElementChild.act(fx.act[1]); snd('heal'); } if (fx.gift) { const he = els[sides.indexOf(fx.gift)]; if (he) he.firstElementChild.act('gift'); snd('heal'); } if (fx.rest) { const still = els[sides.indexOf(fx.rest)]; if (still && still.firstElementChild.act) still.firstElementChild.act('rest'); }
      box.className = 'said' + (w ? '' : ' plain') + (fx.whisper ? ' whisper' : '') + (side === 1 ? ' r' : ''); box.replaceChildren(); if (w) { const nm = h('h3', '', w[0]); nm.style.background = w[2]; box.append(nm); }
      const p = h('p'); p.setAttribute('aria-label', text); if (K.calm) p.textContent = text; else [...text].forEach((ch, i) => { const b = h('b'); b.textContent = ch; b.style.animationDelay = i * 14 + 'ms'; p.append(b); }); box.append(p, h('small', '', 'Tap to continue'));
    };
    const skip = btn('skip', 'Skip', () => { n = lines.length; done(); }); skip.onclick = (e) => { e.stopPropagation(); snd('tap'); n = lines.length; done(); };
    t.append(skip); t.onclick = next; t.onkeydown = (e) => { if (e.target === t && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); next(); } };
    show(t); next(); t.focus({ preventScroll: true });
  }

  // ---------- before a stage ----------
  const TIPS = S.TIPS || {
    '1-1': [['Tap a card to read it', 'Tap it again to play it. You get 3 actions a turn.'], ['Merge to get stronger', 'Drag a card next to its twin. A move costs 1 action.'], ['Watch the badges', 'They show what each enemy does next. Shields last until your next turn.']],
    '1-2': [['Aim before you attack', 'Tap an enemy to aim at it. Tap it again for its details.'], ['Finish a weave', "Play one hero's cards three times in a turn. The third is 50% stronger."]],
    '1-4': [['Use the types', 'Pick a card. A gold arrow marks an enemy it is strong against.'], ['Three heroes, one weave', 'Play a card from each hero in one turn and everyone gains a shield.']],
    '1-6': [['Mind the spikes', 'They hit everyone without a shield, including enemies.']],
    '2-1': [['Enemies in the dark', 'They hide their moves and take 30% less damage. Hit one to light it.'], ['Bring a lamp', 'Any Ember card lights every enemy. Light lasts through your next turn.']],
    '2-4': [['Quill can redraw cards', 'Redraw raises the rank of the weakest cards in your hand.']],
    '2-10': [['The Copyist', 'He snuffs your lights. Keep an Ember card ready to answer.']],
    '1-10': [['The Castellan', 'He changes type at half health. Save an ultimate.']],
  };
  // Somebody who might come along if you win: who, and how likely. The odds are always shown.
  function prize(st) {
    const i = st.drops, d = D.HEROES[i], he = sv.heroes[i], n = he ? he.bond || 0 : 0, top = he && n >= G.BOND.max, c = h('div', 'joined prize'); c.style.background = 'var(--' + d.id + ')'; c.append(A.face(d.id, 58));
    c.append(h('div', '', '<b>' + (he ? (top ? d.name + "'s bond is complete" : d.name + "'s bond") : 'Win ' + d.name + ' over') + '</b><small>' + (top ? 'Another copy turns into ' + G.BOND.coin + ' coins and ' + G.BOND.silk + ' silk.' : he ? 'Next: ' + d.bonds[n].name : 'The chance grows every time you miss.') + '</small>'), h('strong', '', G.chance(sv, i) + '%')); return c;
  }
  // What a hero brings to the team, in a list.
  const kit = (d, n) => { const list = h('div', 'news'); [...d.skills, d.ult].forEach((s, k) => list.insertAdjacentHTML('beforeend', '<p>' + A.icon(s.icon) + '<span><b>' + s.name + '</b>' + (k === 2 ? ' <em>Ultimate</em>' : '') + '<br>' + S.SKILLS[s.icon] + '</span></p>')); if (d.passive) list.insertAdjacentHTML('beforeend', '<p>' + A.icon(d.passive.icon) + '<span><b>' + d.passive.name + '</b> <em>Passive</em><br>' + d.passive.text(d.passive.at[n || 0]) + '</span></p>'); return list; };
  // The moment of truth: a star runs along the odds, and stops.
  function reveal(r) {
    const x = r.drop, d = D.HEROES[x.i], box = h('div', 'drop'), bar = h('div', 'odds', '<u style="width:' + x.chance + '%"></u><i>' + A.icon('star') + '</i>'), stop = x.got ? x.chance * (0.25 + 0.6 * Math.random()) : x.chance + (100 - x.chance) * (0.2 + 0.7 * Math.random()), out = h('div', 'after'); box.style.setProperty('--stop', stop + '%'); box.style.setProperty('--c2', 'var(--' + d.id + ')');
    box.append(h('p', 'small c', (x.fresh || !sv.heroes[x.i] ? 'Will ' + d.name + ' come along?' : 'Another ' + d.name + '?') + ' <b>' + x.chance + '%</b>'), bar, out);
    const card = h('div', 'joined'); card.style.background = 'var(--' + d.id + ')'; card.append(A.face(d.id, 76));
    if (x.fresh) { card.append(h('div', '', '<h2>' + d.name + ' joins you</h2><p>' + K.type(d.type) + D.TYPES[d.type].name + ' ' + d.role + ', level ' + sv.heroes[x.i].lv + '</p>')); out.append(card, kit(d)); }
    else if (x.bond) { const b = d.bonds[x.bond - 1]; card.append(h('div', '', '<h2>' + d.name + "'s bond grows</h2><p>" + pips(x.bond) + '</p>')); out.append(card, h('div', 'news', '<p>' + A.icon('star') + '<span><b>' + b.name + '</b> <em>New</em><br>' + b.text + '</span></p><p>' + A.icon(d.passive.icon) + '<span><b>' + d.passive.name + '</b> <em>Stronger</em><br>' + d.passive.text(d.passive.at[x.bond]) + '</span></p>')); if (x.bond === G.BOND.look && outfit(x.i)) { const o = h('div', 'joined look'), t = btn('btn mini', 'Put it on', () => { wear(x.i, true); snd('merge'); t.textContent = 'Wearing it'; t.disabled = true; }); o.style.background = 'var(--' + d.id + ')'; o.append(seen(x.i, true, () => A.face(d.id, 76)), h('div', '', '<h2>' + outfit(x.i).name + '</h2><p>A new outfit for ' + d.name + '</p>'), t); out.append(o); } }
    else if (x.full) { card.append(h('div', '', '<h2>' + d.name + ', again</h2><p>The bond is complete, so you get ' + G.BOND.coin + ' coins and ' + G.BOND.silk + ' silk.</p>')); out.append(card); }
    else { card.classList.add('no'); card.append(h('div', '', '<h2>Not this time</h2><p>\u201c' + d.nope + '\u201d</p>')); out.append(card, h('p', 'note', 'Next time the chance is <b>' + x.next + '%</b>.' + (x.next >= 100 ? ' That is a promise.' : ''))); }
    const done = () => { if (box.classList.contains('done')) return; box.classList.add('done'); snd(x.got ? 'ult' : 'down'); }; if (K.calm) box.classList.add('done'); else { setTimeout(() => snd('whoosh'), 350); setTimeout(done, 1900); box.onclick = done; } return box;
  }
  const pips = (n) => '<span class="bond">' + Array.from({ length: G.BOND.max }, (_, k) => '<i class="' + (k < n ? 'on' : '') + '"></i>').join('') + '</span>';
  // Everybody you have met, to choose up to three from.
  const crew = (pick, all, again) => pick.replaceChildren(...all.map((i) => { const d = D.HEROES[i], on = sv.team.includes(i), b = btn('mem' + (on ? ' on' : ''), '', () => { if (on) sv.team = sv.team.filter((x) => x !== i); else if (sv.team.length < 3) sv.team.push(i); else { sv.team.shift(); sv.team.push(i); } save(); again(); }); b.style.setProperty('--c2', 'var(--' + d.id + ')'); b.append(A.face(d.id, 52)); b.insertAdjacentHTML('beforeend', '<span>' + K.type(d.type) + d.name + '</span><small>Level ' + sv.heroes[i].lv + '</small>'); b.setAttribute('aria-pressed', on); return b; }));
  function prep(id, quick) {
    const st = G.stage(id); chap = st.ch; K.theme(chap); const isHard = hard, first = !G.cleared(sv, id, isHard), had = G.starsOf(sv, id, isHard), all = Object.keys(sv.heroes).map(Number);
    if (quick) return enter(st, isHard, first);
    const kinds = [...new Set(st.waves.flat())], pg = h('div', 'page');
    const last = st.waves[st.waves.length - 1].slice(0, 3);
    pg.append(h('div', 'hd', '<small>Stage ' + st.id + (isHard ? ', hard' : '') + '</small><h1>' + st.name + '</h1>'), h('p', '', st.blurb));
    pg.append(h('div', 'foesline', kinds.map((k) => { const e = D.ENEMIES[k]; return '<span>' + K.type(e.type) + (k === 'squire' && first ? 'The Squire' : e.name) + '</span>'; }).join('')));
    pg.append(h('ul', 'goals', [[1, 'Win the fight'], [2, 'Nobody falls'], [4, 'Win within ' + (st.turns + (isHard ? 2 : 0)) + ' turns']].map(([b, t]) => '<li class="' + (had & b ? 'on' : '') + '">' + A.icon('star') + t + '</li>').join('')));
    pg.append(h('p', 'small', (st.waves.length > 1 ? st.waves.length + ' waves. ' : '') + (st.trap ? (S.SNAP ? S.SNAP.list : 'Spike traps. ') : '') + (st.beam && S.BEAM ? S.BEAM.list : '') + (st.bird ? 'The falcon fights with you. ' : '') + (st.mirrors ? 'The light burns whoever it rests on. ' : '') + (st.tide ? 'The sea takes two cards every turn. ' : '') + (st.deck ? 'The ship rolls from side to side. ' : '') + (st.air ? 'You have ' + st.air + ' breaths. ' : '') + (kinds.some((k) => D.ENEMIES[k].copies) ? 'They copy your last card. ' : '') + (st.rope ? 'Get ' + st.rope + ' people across the bridge. ' : '') + (st.deep ? 'One card less in every wave. ' : '') + (kinds.some((k) => D.ENEMIES[k].choir) ? 'Three voices, one chord. ' : '') + (kinds.some((k) => D.ENEMIES[k].calls) ? 'It calls you by name. ' : '') + (st.palm ? 'Only ' + st.palm + ' cards in your hand. ' : '') + (st.dark ? (S.LAMP ? 'In the dark. ' : 'Dark. ') : '') + 'Drops ' + G.stageSets(st, isHard).map((s) => D.SETS[s].name).join(' and ') + ' gear.'));
    if (st.drops !== undefined && G.chance) pg.append(prize(st));
    const pick = h('div', 'roster'), pow = h('p', 'pow'), go = btn('btn', 'Start', () => { save(); enter(st, isHard, first); });
    const own = st.solo, draw = () => {
      if (own !== undefined) { const d = D.HEROES[own], p9 = G.teamPower(sv, [own]), w9 = Math.round(G.recommended(st, isHard, 1) / 10) * 10, c9 = h('div', 'onlynim'); c9.style.background = 'var(--' + d.id + ')'; c9.append(A.face(d.id, 58), h('div', '', '<b>' + d.name + '</b><small>Level ' + sv.heroes[own].lv + '. Nobody can help her this time.</small>')); pick.className = ''; pick.replaceChildren(c9); pow.className = 'pow' + (p9 < w9 * 0.92 ? ' low' : ''); pow.innerHTML = d.name + ' alone <b>' + p9 + '</b> Suggested <b>' + w9 + '</b>'; go.disabled = false; return; }
      crew(pick, all, draw);
      const p = G.teamPower(sv), coming = st.early ? G.newcomers(sv, st).length : 0, alone = coming > 0, want = Math.round(G.recommended(st, isHard, sv.team.length) * (alone ? 0.11 * all.length / Math.min(3, all.length + coming) : 0.1)) * 10, sets = G.activeSets(sv); pow.className = 'pow' + (p < want * 0.92 ? ' low' : '');
      pow.innerHTML = 'Team power <b>' + p + '</b> Suggested <b>' + want + '</b>' + (alone ? '<br><small>Help is closer than you think.</small>' : '') + (sets.length ? '<br><small>Set bonus: ' + sets.map((s) => D.SETS[s].name).join(', ') + '</small>' : '');
      if (st.dark && !sv.team.some((i) => D.HEROES[i].type === 'ember' || [...D.HEROES[i].skills, D.HEROES[i].ult].some((k) => k.warm))) pow.innerHTML += '<br><small>' + (S.LAMP ? 'Nobody in this team can light the dark. Bring Nim, Soot or Bram.' : 'No Ember hero, so nobody carries a lamp.') + '</small>'; const need = Math.min(3, all.length); go.disabled = sv.team.length < need; go.textContent = sv.team.length < need ? 'Pick ' + need + ' heroes' : 'Start';
    };
    draw(); pg.append(h('h2', '', own !== undefined ? 'Who fights' : 'Your team'), pick); const foot = h('div', 'foot2'); foot.append(pow, go); if (!first && !isHard) pg.append(btn('btn alt', 'Watch the story again', () => talk([...st.before, ...(st.mid ? st.mid.lines : []), ...st.after], st.place, () => prep(id))));
    const view = K.bare(() => K.strip(last.map(K.artOf), last.length > 1 ? 3.6 : 4.4, st.place, st.n + 20)); view.classList.add('low');
    show(K.bar(isHard ? 'Hard mode' : 'Story', ...(S.SAVE ? [homeBtn()] : []), btn('', 'Back', storyMap)), view, pg, foot);
  }
  function enter(st, isHard, first) {
    if (st.arena && window.Arena) window.Arena.warm(st.arena); // unpacks while the story is being told
    window.Scene.warmMoments(st.after); window.Scene.warmMoments(st.before);
    const fight = () => window.Fight.play({
      battle: G.battle(sv, st.id, isHard), title: st.name, place: st.place, arena: st.arena, seed: st.n + 20, tips: first && !isHard ? TIPS[st.id] : null, mid: first && !isHard && st.mid && !sv.seen['m' + st.id] ? { ...st.mid, told: () => { sv.seen['m' + st.id] = 1; save(); } } : null, who: WHO,
      onLeave: () => prep(st.id),
      onEnd: (b) => { const r = G.finish(sv, st.id, isHard, b); save(); const res = () => result(st, isHard, b, r); if (r.win && r.first && !isHard) talk(st.after, st.place, res); else res(); },
    });
    const key = 'b' + st.id, go = () => (st.early && G.newcomers(sv, st).length ? welcome(st, fight) : fight()); if (first && !isHard && !sv.seen[key]) { sv.seen[key] = 1; save(); talk(st.before, st.place, go); } else go();
  }

  // Somebody joins in the middle of a stage, just before the fight.
  function welcome(st, then) {
    const who = G.newcomers(sv, st); G.join(sv, st); save(); const all = Object.keys(sv.heroes).map(Number), pg = h('div', 'page'), v = K.strip(who.length > 1 ? who.map((i) => D.HEROES[i].id) : [D.HEROES[0].id, D.HEROES[who[0]].id], 4.4, st.place, st.n + 20); v.firstChild.after(h('div', 'glory')); v.querySelectorAll('.doll').forEach((c, i) => setTimeout(() => c.act('happy'), i * 260));
    for (const i of who) {
      const d = D.HEROES[i], card = h('div', 'joined'); card.style.background = 'var(--' + d.id + ')'; card.append(A.face(d.id, 76), h('div', '', '<h2>' + d.name + ' joins you</h2><p>' + K.type(d.type) + D.TYPES[d.type].name + ' ' + d.role + ', level ' + sv.heroes[i].lv + '</p>'));
      pg.append(card, kit(d));
    }
    const go = btn('btn push', 'To the fight', then); if (all.length < 4) { pg.append(go); return show(K.bar(st.name), v, pg), snd('win'); } // more than three: choose who comes along
    const pick = h('div', 'roster'), foot = h('div', 'foot2'), draw = () => { crew(pick, all, draw); go.disabled = sv.team.length < 3; go.textContent = sv.team.length < 3 ? 'Pick 3 heroes' : 'To the fight'; }; draw(); pg.append(h('h2', '', 'Who comes along?'), h('p', 'small', 'Three can fight at once. You can change this before every stage.'), pick); foot.append(go); show(K.bar(st.name), v, pg, foot); snd('win');
  }

  // ---------- after a stage ----------
  const list = (is) => is.map((i) => D.HEROES[i].name).join(is.length > 2 ? ', ' : ' and ');
  function result(st, isHard, b, r) {
    const pg = h('div', 'page'), team = [...sv.team].filter((i) => r.win ? r.xp.some((x) => x.i === i) : true);
    if (r.win) {
      const after = G.LIST[G.LIST.findIndex((s) => s.id === st.id) + 1];
      pg.append(h('div', 'hd', '<small>' + st.name + '</small><h1>' + ((S.ENDS || {})[st.id] && r.first ? 'Chapter ' + st.ch + ' complete' : 'Stage clear') + '</h1>'), h('div', 'bigstars', stars(r.got)), h('p', 'small c', 'Won in ' + b.turn + (b.turn === 1 ? ' turn' : ' turns') + (b.fallen ? ', ' + b.fallen + (b.fallen === 1 ? ' hero fell' : ' heroes fell') : ', nobody fell') + '.'));
      for (const j of r.joined || []) { const d = D.HEROES[j], c = h('div', 'joined'); c.style.background = 'var(--' + d.id + ')'; c.append(A.sprite(d.id, 4), h('div', '', '<h2>' + d.name + ' joins you</h2><p>' + K.type(d.type) + ' ' + d.role + ', level ' + sv.heroes[j].lv + '</p>')); pg.append(c); }
      if (r.drop) { pg.append(reveal(r)); if (!r.drop.full) { const d = D.HEROES[r.drop.i], more = btn('btn alt', (r.drop.got ? 'Play again' : 'Try again') + ' <small>' + G.chance(sv, r.drop.i) + '% chance of ' + (sv.heroes[r.drop.i] ? 'another ' : '') + d.name + '</small>', () => prep(st.id)); pg.append(more); } }
      const rows = h('div', 'xps'); r.xp.forEach((x) => { const d = D.HEROES[x.i], he = sv.heroes[x.i], full = he.lv >= G.cap(he), e = h('div'); e.append(A.sprite(d.id, 2)); e.insertAdjacentHTML('beforeend', '<div><p>' + d.name + ' <b>Level ' + he.lv + '</b>' + (x.to > x.from ? ' <em>Level up</em>' : '') + '</p><div class="xpbar"><i style="width:' + (full ? 100 : he.xp / G.xpNeed(he.lv) * 100) + '%"></i></div></div><small>' + (full ? 'At cap' : '+' + x.xp + ' XP') + '</small>'); rows.append(e); }); if (Object.keys(sv.heroes).length > r.xp.length + (r.joined !== null || (r.drop && r.drop.fresh) ? 1 : 0)) rows.append(h('small', 'small', 'Heroes who stayed behind got half.')); pg.append(rows);
      const loot = h('div', 'loot', ['gem', 'coin', 'tome', 'silk', 'seal'].filter((k) => r[k]).map((k) => amount(k, r[k])).join('')); r.items.forEach((it) => loot.insertAdjacentHTML('beforeend', itemArt(it) + '<p>' + D.RARITY[it.rar].name + ' ' + G.itemName(it) + '<br><small>' + itemLine(it) + '</small></p>')); pg.append(loot);
      const next = after && G.open(sv, after.id, isHard) ? after : null, stuck = G.waiting(sv); if (stuck.length) pg.append(h('p', 'note', list(stuck) + (stuck.length > 1 ? ' are' : ' is') + ' at the level cap and can ascend. Until then, experience is wasted.'));
      const up = Object.keys(sv.heroes).some((i) => G.canImprove(sv, +i)); if (up) pg.append(btn('btn alt push', 'Upgrade heroes', () => heroes()));
      pg.append(btn('btn' + (up ? '' : ' push'), next ? (next.ch !== st.ch ? 'Chapter ' + next.ch : 'Next stage') + ' <small>' + next.name + '</small>' : 'Story map', () => (next ? prep(next.id) : storyMap()))); if (next) pg.append(btn('btn alt', 'Story map', storyMap)); else if (S.SOON && r.first) pg.insertBefore(h('p', 'note', S.NEXT.text), rows);
      if (st.boss && r.first && !isHard && S.HARD !== false) pg.insertBefore(h('p', 'note', 'Hard mode is open for this chapter. Enemies hit much harder there, and drop better gear.'), rows);
    } else {
      const low = st.solo !== undefined ? G.teamPower(sv, [st.solo]) < G.recommended(st, isHard, 1) : G.teamPower(sv) < G.recommended(st, isHard, sv.team.length);
      pg.append(h('div', 'hd', '<small>' + st.name + '</small><h1>Defeated</h1>'), h('p', '', b.ward && !b.ward.alive ? (D.WARDS[b.ward.kind].goal ? 'The last chimney goes out, and Bram fetches more coals. You lose nothing else. Anything warm lights chimneys, and so does everybody you beat.' : D.WARDS[b.ward.kind].holds ? 'The last chain goes, and Bram throws himself under the lamp just long enough to get everybody down the stairs. You lose nothing else. Night Light, Warm Hands and Snow Fort put chains back, and so does everything you beat.' : D.WARDS[b.ward.kind].burns ? 'The fire goes out, and Bram runs back to the forge for another spark. You lose nothing else. Night Light and Warm Hands feed it, and so does everything you beat.' : 'The last light on the stag goes out, and you lose sight of it. You lose nothing else. Night Light puts lights back.') : 'Your heroes get away. You lose nothing.'), h('p', 'note', G.waiting(sv).length ? list(G.waiting(sv)) + ' can ascend. Visit the Heroes page: it raises the level cap and makes them stronger straight away.' : low ? 'Your team is below the suggested power of ' + G.recommended(st, isHard, sv.team.length) + '. Study tomes, train skills, or replay an earlier stage for gear.' : 'Check the enemy types before you go in, and keep a shield card for its strongest move.'),
        btn('btn push', 'Try again', () => prep(st.id)), btn('btn alt', 'Upgrade heroes', () => heroes()), btn('btn alt', 'Story map', storyMap));
      snd('lose');
    }
    show(K.bar(r.win ? 'Victory' : 'Defeat', ...(S.SAVE ? [homeBtn()] : [])), (() => { const v = K.strip(r.win || S.WHO ? team.map((i) => D.HEROES[i].id) : team.map(() => 'grave'), 4, r.win && (S.ENDS || {})[st.id] ? S.ENDS[st.id].place : st.place, st.n + 20); if (r.win) { v.querySelectorAll('.doll').forEach((c) => c.act('happy')); v.firstChild.after(h('div', 'glory')); } return v; })(), pg);
  }

  // ---------- heroes ----------
  function heroes() {
    const pg = h('div', 'page'), grid = h('div', 'grid');
    D.HEROES.forEach((d, i) => {
      const own = sv.heroes[i], b = btn('hc' + (own ? '' : ' off'), '', () => (own ? hero(i) : K.popup(!G.from(i) ? d.name : d.name === undefined || !(G.from(i) && G.cleared(sv, G.from(i).id)) ? 'Not met yet' : d.name, h('p', '', !G.from(i) ? 'Only in Nim\u2019s jars, while ' + ((S.JARS && S.JARS.event || {}).name || 'their event') + ' is on.' : G.from(i) && G.cleared(sv, G.from(i).id) ? 'You have beaten ' + d.name + ', but that is not the same as winning. Go back to ' + G.from(i).name + ' for a ' + G.chance(sv, i) + '% chance.' : 'Keep following the story.')))); b.style.setProperty('--c2', 'var(--' + d.id + ')'); b.append(A.sprite(d.id, 6.6));
      b.insertAdjacentHTML('beforeend', own ? '<b>' + K.type(d.type) + d.name + '</b><small>Level ' + own.lv + '</small><strong>' + G.stats(sv, i).power + '</strong>' + (G.canImprove(sv, i) ? '<u></u>' : '') : '<b>' + (G.from(i) && G.cleared(sv, G.from(i).id) ? d.name + '</b><small>Not won over yet</small>' : !G.from(i) ? d.name + '</b><small>In the jars</small>' : 'Not met yet</b>')); grid.append(b);
    });
    pg.append(h('h1', '', 'Heroes'), grid); hub('heroes', pg);
    const turn9 = () => { if (!grid.isConnected) return; const seen9 = [...grid.querySelectorAll('.hc:not(.off)')].filter((e) => { const r = e.getBoundingClientRect(); return r.top > 0 && r.bottom < innerHeight; }).map((e) => e.querySelector('.living')).filter((f) => f && f.show); if (seen9.length) seen9[Math.floor(Math.random() * seen9.length)].show(Math.floor(Math.random() * 3)); setTimeout(turn9, 2600 + Math.random() * 1800); }; setTimeout(turn9, 1200); // one at a time, somebody shows off
  }
  const probe = (i) => G.battle(sv, '1-1', false, [i]); // a stand-in fight, to read a hero's real card numbers
  // Somebody at home: every few seconds they do something of their own, and straight away if you tap them. say: where their words go
  const roomy = (f) => (window.Living && window.Living.roomy ? window.Living.roomy(f) : f());
  function atHome(pic, id, say) {
    let n = Math.floor(Math.random() * 3), tm = 0, m = Math.floor(Math.random() * 9), hush = 0; const L = (S.CHAT || {})[id] || [];
    const go = (tapped) => { clearTimeout(tm); const f = pic.firstChild; if (!pic.isConnected && tapped !== 0) return; let ms = 0; if (f && f.show && !document.querySelector('.modal:not([hidden]), #sheet:not([hidden])')) ms = f.show(n++); if (tapped && say && L.length) { say.textContent = '\u201c' + L[m++ % L.length] + '\u201d'; say.classList.remove('on'); void say.offsetWidth; say.classList.add('on'); clearTimeout(hush); hush = setTimeout(() => say.classList.remove('on'), 3600); if (f && f.say) f.say(say.textContent); } tm = setTimeout(go, (ms || 1200) + 2600 + Math.random() * 3200); };
    tm = setTimeout(() => go(0), 1500); pic.tabIndex = 0; pic.setAttribute('role', 'button'); pic.setAttribute('aria-label', 'Say hello to ' + D.HEROES.find((x) => x.id === id).name); pic.onclick = () => { snd('tap'); go(true); }; const still = () => { const box = pic.closest('.htop'); if (box && (box.scrollLeft || box.scrollTop)) box.scrollLeft = box.scrollTop = 0; }; pic.addEventListener('focus', () => requestAnimationFrame(still)); setTimeout(() => { const box = pic.closest('.htop'); if (box) box.addEventListener('scroll', still); }, 0); // a picture wider than the phone must not push the page sideways
    pic.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pic.click(); } };
  }
  // One hero, on one screen: the picture stays, and the page underneath it changes
  const TABS = [['stats', 'Stats', 'heart'], ['cards', 'Cards', 'sword'], ['gear', 'Gear', 'coat'], ['bond', 'Bond', 'star'], ['looks', 'Outfits', 'crown']], WHERE = { lv: 'stats', sk: 'cards', ge: 'gear', bo: 'bond' }; let tab = 'stats';
  const diff = (n) => (n > 0 ? '<i class="up9">+' + n + '</i>' : n < 0 ? '<i class="dn9">\u2212' + -n + '</i>' : '');
  function hero(i, flash, to) {
    const d = D.HEROES[i], he = sv.heroes[i], s = G.stats(sv, i), cap = G.cap(he), full = he.lv >= cap, b = probe(i), pg = h('div', 'page plain tab9'), c2 = 'var(--' + d.id + ')'; tab = to || WHERE[flash] || tab; if (tab === 'looks' && (!outfit(i) || (window.Dye && window.Dye.dead))) tab = 'stats';
    const again = (what, tune) => { save(); snd(tune || 'merge'); hero(i, what); }, line = (ic, on, name, tag, text) => '<div class="sk bo' + (on ? '' : ' off') + '" style="--c2:' + c2 + '"><div class="ico">' + A.icon(on ? ic : 'lock') + '</div><div><h3>' + name + (tag ? ' <small>' + tag + '</small>' : '') + '</h3><p>' + text + '</p></div></div>';
    const top = h('div', 'htop' + (tab === 'gear' ? ' geared' : '')); top.style.setProperty('--c2', c2); const pic = h('div', 'pic' + (flash ? ' glow' : '')), said = h('div', 'chat'); pic.append(roomy(() => A.sprite(d.id, 8.4))); if (flash) pic.firstChild.act('happy', 900); atHome(pic, d.id, said);
    // whoever has a film of their own walks here, and the place goes by behind them. Until its pictures are here, they stand
    const tall9 = Math.min(318, 0.39 * innerHeight), walk9 = tab !== 'looks' && window.Scene && window.Scene.stroller ? window.Scene.stroller(d.id, 0.43 * tall9, 0.80 * tall9) : null, place = (S.HOME || {})[d.id], lane = walk9 && window.Scene.passing(d.id, walk9.pace * 1.08); if (lane) { lane.hidden = walk9.hidden = true; pic.append(walk9); walk9.onup = () => { lane.hidden = walk9.hidden = false; const r = top.querySelector('.room:not(.passing)'); if (r) r.remove(); pic.replaceChildren(walk9); }; }
    top.append(K.room(5, place), ...(lane ? [lane] : []), pic, h('div', 'plate', '<h1>' + d.name + '</h1><p class="ln">' + K.type(d.type) + D.TYPES[d.type].name + ' ' + d.role + '</p><p class="pw2">Power <b class="' + (flash ? 'fl' : '') + '">' + s.power + '</b></p>'), said);
    const bar9 = h('div', 'tabs9'); TABS.forEach(([id, name, ic]) => { if (id === 'looks' && !skinOf(i) && (!outfit(i) || (window.Dye && window.Dye.dead))) return; const dot = id === 'stats' ? G.canStudy(sv, i) || G.canAscend(sv, i) : id === 'cards' ? [0, 1, 2].some((k) => G.canTrain(sv, i, k)) : id === 'gear' ? he.gear.some((g9, n) => !g9 && sv.gear.some((x) => x.slot === n && G.wearer(sv, x.id) === null)) : false, t = btn(id === tab ? 'on' : '', A.icon(ic) + '<span>' + name + '</span>' + (dot ? '<u></u>' : ''), () => hero(i, null, id)); t.setAttribute('aria-pressed', id === tab); bar9.append(t); });
    if (tab === 'stats') {
      const bare = G.stats(sv, i, { ...he, gear: he.gear.map(() => 0) }), row = (k, v, base, pc) => '<div class="st9">' + A.icon(D.STATS[k].icon) + '<span>' + D.STATS[k].name + '</span><b>' + v + (pc ? '%' : '') + '</b>' + (v > base ? '<i>+' + Math.round((v - base) * 10) / 10 + '</i>' : '') + '</div>';
      const box = h('div', 'stats9', row('max', s.max, bare.max) + row('atk', s.atk, bare.atk) + row('def', s.def, bare.def) + row('luck', s.luck, bare.luck, 1) + row('spirit', s.spirit, bare.spirit, 1)); [...box.children].forEach((e, n) => { const k = ['max', 'atk', 'def', 'luck', 'spirit'][n]; e.onclick = () => { snd('tap'); K.popup(D.STATS[k].name, h('p', '', D.STATS[k].text)); }; });
      const lv = h('section', 'blk', '<h2>Level ' + he.lv + ' <small>of ' + cap + '</small></h2><div class="xpbar"><i style="width:' + (full ? 100 : he.xp / G.xpNeed(he.lv) * 100) + '%"></i></div>'), c = G.ascCost(he);
      if (!full) { const t = btn('btn', 'Study a tome ' + price({ tome: 1 }) + '<small>+' + G.TOME + ' XP. ' + (G.xpNeed(he.lv) - he.xp) + ' needed for the next level</small>', () => { const up = G.study(sv, i); again('lv', up > 0 ? 'win' : 'draw'); }); t.disabled = !G.canStudy(sv, i); lv.append(t); }
      else if (c) { lv.append(h('p', 'small', 'At the level cap. Ascending raises it to ' + (cap + 10) + ' and adds 10% health and attack.')); const t = btn('btn gold', 'Ascend ' + price(c), () => { G.ascend(sv, i); again('lv', 'ult'); }); t.disabled = !G.canAscend(sv, i); lv.append(t); if (sv.seal < c.seal) lv.append(h('p', 'small', 'Seals come from boss and elite stages, and from the Seal Trials.')); }
      pg.append(box, lv, h('p', 'bio9', d.bio));
    } else if (tab === 'cards') {
      [0, 1, 2].forEach((k) => {
        const lvl = he.skill[k], cost = G.skillCost(lvl), st = b.stats({ hero: i, skill: k, rank: 1 }), row = h('div', 'sk' + (k === 2 ? ' u' : '')); row.style.setProperty('--c2', c2);
        row.innerHTML = '<div class="ico">' + A.icon(st.icon) + '</div><div><h3>' + st.name + '</h3><p>' + (k === 2 ? 'Ultimate. ' : '') + K.effects(st, i) + '</p><small>Level ' + lvl + (cost ? '. Next: 12% stronger' : ', fully trained') + '</small></div>';
        if (cost) { const t = btn('btn mini', price(cost), () => { G.train(sv, i, k); again('sk'); }); t.setAttribute('aria-label', 'Train ' + st.name); t.disabled = !G.canTrain(sv, i, k); row.append(t); } pg.append(row);
      }); if (d.passive) pg.insertAdjacentHTML('beforeend', line(d.passive.icon, true, d.passive.name, 'Passive, always on', d.passive.text(d.passive.at[he.bond || 0])));
    } else if (tab === 'gear') {
      const w = G.setsOf(sv, i); D.SLOTS.forEach((sl, n) => { const it = he.gear[n] && G.item(sv, he.gear[n]), t = btn('socket s' + n + (it ? '' : ' bare'), it ? itemArt(it) : '<div class="it none">' + A.icon(sl.icon) + '</div>', () => choose(i, n)); t.insertAdjacentHTML('beforeend', '<small>' + (it ? itemLine(it).replace(/ .*/, '') + ' ' + A.icon(D.STATS[G.mainOf(it)].icon) : sl.name) + '</small>'); t.setAttribute('aria-label', sl.name + (it ? ': ' + G.itemName(it) : ', empty')); top.append(t); });
      const list = h('div', 'sets9'), ids = Object.keys(w.n).sort((x, y) => (w.sets[y] || 0) - (w.sets[x] || 0) || w.n[y] / D.SETS[y].n - w.n[x] / D.SETS[x].n); ids.forEach((k) => { const x = D.SETS[k], on = w.sets[k]; list.insertAdjacentHTML('beforeend', '<div class="set9' + (on ? ' on' : '') + '">' + A.icon(x.icon) + '<div><b>' + x.name + (on > 1 ? ' \u00d7' + on : '') + '</b><p>' + x.text + '</p></div><em>' + w.n[k] + '/' + x.n + '</em></div>'); });
      const row = h('div', 'two9'); row.append(btn('btn', 'Wear the strongest', () => { G.equipBest(sv, i); again('ge', 'shield'); }), btn('btn alt', 'All gear', () => gear())); if (window.Wiki) row.append(btn('btn alt wide9 ic9', A.icon('book') + 'What does every set do?', () => window.Wiki.open('sets', () => hero(i, '', 'gear')))); pg.append(row, ids.length ? list : h('p', 'note', 'Six sockets. Two or four pieces of the same set do something special. Tap a socket, or let ' + d.name + ' choose.'));
    } else if (tab === 'bond') {
      const n = he.bond || 0, at = G.from(i); pg.append(h('h2', 'bare', 'Bond ' + pips(n)), h('p', 'small', n >= G.BOND.max ? 'The bond is complete.' : 'Every extra copy of ' + d.name + ' opens the next line, strengthens ' + d.passive.name + ', and adds ' + Math.round(G.BOND.stat * 100) + '% health, attack and defence.'));
      if (window.Tales && G.taleOpen(sv, d.id)) pg.append(btn('btn alt', 'Memories <small>' + S.TALES[d.id].name + ', ' + G.told(sv, d.id) + ' of 6' + (G.told(sv, d.id) < 6 ? '. At the end: a copy of ' + d.name : '') + '</small>', () => window.Tales.one(d.id)));
      if (at && n < G.BOND.max && G.open(sv, at.id)) pg.append(btn('btn alt', at.name + ' <small>' + G.chance(sv, i) + '% chance of another ' + d.name + '</small>', () => prep(at.id)));
      pg.insertAdjacentHTML('beforeend', line(d.passive.icon, true, d.passive.name, 'Passive, always on', d.passive.text(d.passive.at[n]) + (n < G.BOND.max ? ' <i>Next: ' + d.passive.at[n + 1] + '%.</i>' : '')) + d.bonds.map((x, k) => line(['star', 'star', 'star', 'star', d.ult.icon][k], k < n, x.name, '', x.text)).join(''));
    } else { // the outfit: anybody may try it on, and it can be kept on once it is won
      const o = outfit(i), mine = hasLook(i), left = G.BOND.look - (he.bond || 0), row9 = h('div', 'looks'), tiles = [], mark = (k) => tiles.forEach((t) => { t.classList.toggle('on', t.look === k); t.setAttribute('aria-pressed', t.look === k); });
      [[0, 'Everyday'], ...(skinOf(i) ? [[2, skinOf(i).name]] : []), ...(o && !(window.Dye && window.Dye.dead) ? [[1, o.name]] : [])].forEach(([k, name]) => { const t = btn('look' + (k === 1 && !mine ? ' shut' : ''), '', async () => { if (!k || hasLook(i, k)) wear(i, k); if (k === 2 && window.Living) await window.Living.skin(d.id); if (!t.isConnected) return; snd('pick'); mark(k); const f = seen(i, k, () => roomy(() => A.sprite(d.id, 8.4))); pic.replaceChildren(f); f.act('happy', 900); note.textContent = say(k); }); t.look = k; t.style.setProperty('--c2', c2); t.append(seen(i, k, () => A.face(d.id, 92)), h('b', '', name)); tiles.push(t); row9.append(t); });
      const more = left > 1 ? left + ' more copies of ' + d.name + '.' : 'one more copy of ' + d.name + '.', say = (k) => (k === 2 || (k && mine) ? d.name + ' wears it everywhere, on the cards too.' : k ? 'Only trying it on. It opens with ' + more : mine || !o ? 'Tap an outfit to change.' : o.name + ' opens with ' + more + ' Tap it to try it on.'), note = h('p', 'small', say(inLook(i))); mark(inLook(i)); row9.classList.toggle('three', tiles.length > 2); pg.append(row9, note);
    }
    const ids = Object.keys(sv.heroes).map(Number), n = ids.indexOf(i), keep = flash && K.app.querySelector('.tab9') ? K.app.querySelector('.tab9').scrollTop : 0;
    show(K.bar(d.name, btn('sq9', A.icon('up'), () => hero(ids[(n + ids.length - 1) % ids.length])), btn('sq9 nx', A.icon('up'), () => hero(ids[(n + 1) % ids.length])), btn('', 'Back', heroes)), top, bar9, purse(), pg); K.app.querySelectorAll('.sq9').forEach((x, k) => x.setAttribute('aria-label', k ? 'Next' : 'Previous')); pg.scrollTop = keep;
  }
  // Pick a piece for one socket: what it is worth to this hero, against what is there now
  function choose(i, n) {
    const list = h('div', 'items'), he = sv.heroes[i], now = G.stats(sv, i).power, w = G.cares(i), rate = (it) => { const g9 = he.gear.slice(); g9[n] = it ? it.id : 0; return G.stats(sv, i, { ...he, gear: g9 }).power - now; }, mine = sv.gear.filter((x) => x.slot === n).map((it) => ({ it, by: rate(it) })).sort((a, b) => b.by - a.by || b.it.rar - a.it.rar), done = () => { save(); snd('shield'); K.close(); hero(i, 'ge'); };
    if (he.gear[n]) list.append(btn('btn alt', 'Take off', () => { G.unequip(sv, i, n); done(); }));
    mine.forEach(({ it, by }) => { const w9 = G.wearer(sv, it.id), b = btn('ir' + (w9 === i ? ' on' : ''), itemArt(it) + '<div><b>' + itemLine(it) + '</b><small>' + (extras(it) ? extras(it) + '<br>' : '') + G.itemName(it) + (w9 === null || w9 === i ? '' : '. Worn by ' + D.HEROES[w9].name) + '</small></div><span>' + (w9 === i ? 'On' : diff(by) || '=') + '</span>', () => { G.equip(sv, i, it.id); done(); }); list.append(b); });
    if (!mine.length) list.append(h('p', '', 'Nothing for this socket yet. Every stage can drop gear, and Lost Property is full of it.')); K.popup(D.SLOTS[n].name, list);
  }

  // ---------- gear ----------
  let only = ''; // one set, or all of them
  function gear() {
    const pg = h('div', 'page'), seg = h('div', 'seg g7'), grid = h('div', 'bag9'), sets = [...new Set(sv.gear.map((x) => x.set))].sort((a, b) => D.SETS[a].name.localeCompare(D.SETS[b].name)); if (only && !sets.includes(only)) only = '';
    const shown = sv.gear.filter((x) => (slot < 0 || x.slot === slot) && (!only || x.set === only)).sort((a, b) => b.rar - a.rar || b.plus - a.plus || a.set.localeCompare(b.set) || a.id - b.id);
    [[-1, 'All', 'bag'], ...D.SLOTS.map((s, n) => [n, s.name, s.icon])].forEach(([n, t, ic]) => { const b = btn(n === slot ? 'on' : '', n < 0 ? 'All' : A.icon(ic), () => { slot = n; gear(); }); b.setAttribute('aria-label', t); seg.append(b); });
    const pick = btn('btn alt setpick', (only ? A.icon(D.SETS[only].icon) + D.SETS[only].name : 'Every set') + ' <small>' + (only ? D.SETS[only].text : sets.length + ' of ' + Object.keys(D.SETS).length + ' found. Tap to choose one') + '</small>', () => { const l = h('div', 'items'), go = (k) => { only = k; K.close(); gear(); }; l.append(btn('btn alt', 'Every set', () => go(''))); Object.keys(D.SETS).forEach((k) => { const x = D.SETS[k], n = sv.gear.filter((q) => q.set === k).length, b = btn('set9' + (n ? ' on' : ''), A.icon(x.icon) + '<div><b>' + x.name + '</b><p>' + x.text + '</p></div><em>' + n + '</em>', () => go(k)); b.disabled = !n; l.append(b); }); K.popup('Sets', l); });
    shown.forEach((it) => { const w = G.wearer(sv, it.id), b = btn('cell9', itemArt(it) + '<small>' + itemLine(it).replace(/ .*/, '') + A.icon(D.STATS[G.mainOf(it)].icon) + '</small>', () => piece(it)); if (w !== null) b.append(A.face(D.HEROES[w].id, 22)); b.setAttribute('aria-label', G.itemName(it) + ', ' + itemLine(it)); grid.append(b); });
    pg.append(h('h1', '', 'Gear'), seg, pick, ...(window.Wiki ? [btn('btn alt ic9', A.icon('book') + 'What does every set do?', () => window.Wiki.open('sets', gear))] : []), shown.length ? grid : h('p', '', 'Nothing here yet. Win stages to find gear.')); hub('gear', pg);
  }
  function piece(it, grew) {
    const d = h('div'), w = G.wearer(sv, it.id), c = G.plusCost(it), x = D.SETS[it.set]; d.style.cssText = 'display:grid;gap:13px';
    d.innerHTML = '<div class="ir flat">' + itemArt(it) + '<div><b>' + itemLine(it) + '</b><small>' + D.RARITY[it.rar].name + ' ' + D.SLOTS[it.slot].name.toLowerCase() + (w === null ? '' : ', worn by ' + D.HEROES[w].name) + '</small></div></div>' + ((it.extra || []).length ? '<ul class="ex9">' + it.extra.map(([k, v]) => '<li' + (grew && grew.k === k ? ' class="new"' : '') + '>' + A.icon(D.STATS[k].icon) + '+' + v + '% ' + STAT[k] + (grew && grew.k === k ? '<em>' + (grew.fresh ? 'New' : '+' + grew.n) + '</em>' : '') + '</li>').join('') + '</ul>' : '') + '<div class="set9 on">' + A.icon(x.icon) + '<div><b>' + x.name + '</b><p>' + x.text + '</p></div><em>' + x.n + ' pieces</em></div>';
    if (c !== null) { const t = 3 - it.plus % 3, b = btn('btn', 'Upgrade to +' + (it.plus + 1) + ' ' + price({ coin: c }) + '<small>' + '+' + G.itemStat(it, it.plus + 1) + '% ' + STAT[G.mainOf(it)] + '. ' + (it.plus < 9 ? (t === 1 ? 'And an extra grows' : 'An extra grows at +' + (it.plus + t)) : 'The last one') + '</small>', () => { const r = G.enhance(sv, it); save(); snd(r && r.grew ? 'win' : 'merge'); gear(); piece(it, r && r.grew); }); b.disabled = !G.canEnhance(sv, it); d.append(b); } else d.append(h('p', 'small', 'Fully upgraded.'));
    const s = btn('btn alt', w === null ? 'Sell for ' + G.worth(it) + ' coins' : 'Take it off to sell it', () => { G.sell(sv, it.id); save(); snd('hit'); K.close(); gear(); }); s.disabled = w !== null; d.append(s); K.popup(G.itemName(it), d);
  }

  window.Screens = { get sv() { return sv; }, get chap() { return chap; }, set chap(v) { chap = v; hard = false; }, save, gift, purse, menuBtn, crew, talk, title, WHO, itemArt, itemLine, storyMap, prep, heroes, hero, gear };
  window.__game = { get chap() { return chap; }, set chap(v) { chap = v; }, get save() { return sv; }, set save(v) { sv = v; dress(); }, storyMap, talk, prep, heroes, hero, gear };
  A.ready.then(title);
})();
