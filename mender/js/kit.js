// Small helpers shared by every screen.
(function (g) {
  const D = g.DATA, A = g.Art, snd = (n) => g.Sound.play(n);
  const app = document.getElementById('app'), sheet = document.getElementById('sheet');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, fast = /[?&]fast/.test(location.search);
  const pref = (k, v) => { try { if (v !== undefined) localStorage.setItem('mender.' + k, v); return localStorage.getItem('mender.' + k); } catch (e) { return null; } };
  let double = pref('double') === 'on', auto = pref('auto') === 'on';
  const speed = () => (fast ? 0.02 : double ? 0.5 : 1);
  const wait = (ms) => new Promise((r) => setTimeout(r, ms * speed()));
  const HUES = ['#8fb3d3', '#e39a86', '#c79bd6', '#ecc672', '#d9d9d2', '#b7b0f4'];

  function h(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; }
  const btn = (cls, html, fn) => { const b = h('button', cls, html); b.type = 'button'; b.onclick = () => { snd('tap'); fn(b); }; return b; };
  function show(...els) { app.classList.remove('arena9'); app.replaceChildren(...els); }
  if (g.STORY.SAVE) document.body.classList.add('kept'); if (/[?&]side/.test(location.search)) document.body.classList.add('side'); /* a trial: the game on its side */ const theme = (ch) => document.body.classList.toggle('ink', ch === 2 && !g.STORY.SAVE); // the Ink has no colour of its own
  const close = () => { sheet.hidden = true; };
  function popup(title, node, label) {
    const d = h('div'); d.append(h('h2', '', title), node, btn('btn', label || 'Close', close));
    sheet.replaceChildren(d); sheet.hidden = false; sheet.onclick = (e) => { if (e.target === sheet) close(); };
  }
  function bar(title, ...extra) { const b = h('div', 'bar'); b.append(h('h2', title.length > 16 && extra.length > 2 ? 'long' : '', title), ...extra); return b; }
  const type = (t) => { const d = D.TYPES[t]; return '<span class="ty" style="background:' + d.color + '" title="' + d.name + '">' + A.icon(d.icon) + '</span>'; };
  const artOf = (kind) => D.ENEMIES[kind].art || kind;

  // What a card does, in words.
  function effects(s, hero) {
    const out = [];
    if (s.dmg) out.push(s.dmg + ' damage to ' + (s.all ? 'all enemies' : 'one enemy'));
    if (s.note) out.push(s.all ? 'leaves ' + (s.note === 1 ? 'a note' : s.note + ' notes') + ' in each' : 'leaves ' + s.note + (s.note === 1 ? ' note' : ' notes')); if (s.ring) out.push('and then every note rings ' + s.ring + ' times at once');
    if (s.seed) out.push(s.bloom ? 'plants a seed in each, and every seed flowers at once, for ' + s.seed + ' or more' : 'plants a seed: in 2 turns it flowers, for ' + s.seed + ' more'); if (s.tie) out.push(s.all ? 'ties them all together for ' + s.tie + ' turns' : 'ties it to another enemy for ' + s.tie + ' turns: what you do to one, the other feels too'); if (s.lone) out.push('hits ' + Math.round((s.lone - 1) * 100) + '% harder if there is nobody to tie it to');
    if (s.steal) out.push('steals its shield'); if (s.bleed) out.push(g.STORY.GLASS ? 'leaves ' + s.bleed + ' splinters' + (s.all ? ' in each' : '') : s.bleed + ' bleed'); if (s.shatter) out.push('breaks every splinter in them for twice the damage'); if (s.tag) out.push((s.all ? 'and marks them all: for ' : 'marks it: for ') + s.tag + ' turns, every card that hits ' + (s.all ? 'a marked enemy' : 'it') + ' brings the falcon down as well, for ' + s.tagv); if (s.selfShield) out.push(s.selfShield + ' shield for ' + D.HEROES[hero].name);
    if (s.shield) out.push(s.shield + ' shield for everyone'); if (s.heal) out.push('heals the weakest hero for ' + s.heal); if (s.under) out.push((s.under > 1 ? 'hides the two weakest heroes' : 'hides the weakest hero') + ' under the water until your next turn, and heals ' + (s.under > 1 ? 'them' : 'that hero') + ' for ' + s.dip); if (s.swag) out.push('his next card is ' + s.swag + '% stronger'); if (s.healAll) out.push('heals everyone for ' + s.healAll); if (s.lights) out.push(D.WARDS[s.ward].goal ? 'lights ' + s.lights + ' chimneys' : 'puts ' + s.lights + ' ' + D.WARDS[s.ward].a + (s.lights === 1 ? '' : 's') + ' back on ' + D.WARDS[s.ward].it);
    if (s.might) out.push('everyone deals ' + s.might + '% more damage for ' + (2 + (s.long || 0)) + ' turns'); if (s.proof) out.push('nobody can be frozen for ' + s.proof + ' turns'); if (s.weaken) out.push('the enemy takes 30% more damage for ' + s.weaken + ' turns'); if (s.pierce) out.push('ignores shields');
    if (s.lift) out.push('raises your ' + (s.lift === 1 ? 'weakest card' : s.lift + ' weakest cards') + ' by 1 rank'); if (s.erase) out.push('wipes away shields and power'); if (s.dull) out.push((s.all ? 'enemies deal' : 'the enemy deals') + ' 25% less damage for ' + s.dull + (s.dull === 1 ? ' turn' : ' turns'));
    if (s.chain) out.push('jumps to another enemy for ' + s.chain); if (s.freeze) out.push('freezes it, so it misses a turn'); if (s.spark) out.push("fills everyone else's ultimate by " + s.spark);
    if (s.tug) out.push((out.length ? 'and ' : '') + 'pulls on every thread, for ' + s.tug); if (s.ripe) out.push('makes every seed a turn older'); if (s.taunt) out.push('taunts'); if (s.stunAll) out.push(s.cold ? 'freezes them all, so they miss a turn' : 'stuns all enemies');
    const t = out.join(', '); return t[0].toUpperCase() + t.slice(1) + '.';
  }

  const room = (seed, place) => g.Scene.room(seed, place);
  // A view of a room across the top of a page.
  function strip(names, scale, place, seed, extra) {
    const s = h('div', 'strip'), c = h('div', 'cast'); c.append(...names.map((n) => A.sprite(n, scale))); if (extra) c.insertAdjacentHTML('beforeend', extra);
    s.append(room(seed || 7, place), c); return s;
  }
  function rules() {
    const dl = h('dl');
    const S = g.STORY, T = Object.values(D.TYPES), dark = S.CHAPTERS.some((c) => c.dark || c.stages.some((s) => s.dark)), traps = S.CHAPTERS.some((c) => c.stages.some((s) => s.trap));
    dl.innerHTML = [
      ['Three actions a turn', 'Playing a card costs one. So does moving a card.'],
      ['Merge', 'Two identical cards side by side merge into a stronger one, up to rank 3. Drag a card next to its twin.'],
      ['Your hand', 'Every turn fills it up, and so does every new wave. As long as you have actions left, you have cards to play.'],
      ['Types', T.map((t) => t.name + ' beats ' + D.TYPES[t.beats].name).join(', ') + '. The stronger side deals 30% more and the weaker side 20% less. Pick a card and arrows show who it is good against.'],
      S.WEAVE ? ['Three in a row', 'Play three cards of the same hero in one turn, and the third is 50% stronger.' + (D.HEROES.length > 2 ? ' Play three different heroes, and everyone gains a shield.' : '')] : ['Weave', 'Your third card each turn can finish a weave. Three different heroes: everyone gains a shield. The same hero three times: the third card is 50% stronger.'],
      ['Ultimates', 'Playing and merging cards charges that hero. At 5 charge, their ultimate joins your hand.'],
      ['Read the fight', 'Tap a hero for their status and cards. Tap an enemy to aim, and again to see everything it can do.'],
      ['Shield', 'Blocks damage until your next turn.' + (traps ? (S.SNAP ? ' It also keeps a cold snap out.' : ' A shielded hero is safe from spikes. Enemies are not.') : '')],
      S.CHAPTERS.some((c) => c.stages.some((s) => s.beam)) && ['The light', 'The light from the tower rests on one hero, and moves along every turn. Every enemy goes for whoever it is on, and that hero hits 25% harder.'],
      S.CHAPTERS.some((c) => c.stages.some((s) => s.tide)) && ['The sea', 'In Saltmercy the tide takes the two wet cards on the left when your turn ends. On a ship that rolls, you hit 33% harder in one turn, and they do in the next. Under water every card costs a breath, and every enemy you beat gives 4 back.'],
      S.CHAPTERS.some((c) => c.stages.some((s) => s.waves.flat().some((k) => D.ENEMIES[k].copies))) && ['Echoes', 'When your turn ends, they do the same as your last card. End with a shield or a healing card, and they can hardly hurt you.'],
      S.CHAPTERS.some((c) => c.stages.some((s) => s.rope)) && ['The bridge', 'Somebody has to hold the rope, and cannot play cards. At the end of every turn, people get across. From the second turn in a row, it hurts.'],
      S.CHAPTERS.some((c) => c.stages.some((s) => s.waves.flat().some((k) => D.ENEMIES[k].choir))) && ['The Choir', 'If all three of them sing until your turn ends, everybody is hit. Hit one of them until the bar under its sign is empty, and there is no chord.'],
      S.CHAPTERS.some((c) => c.stages.some((s) => s.deep)) && ['Going deeper', 'In the deep, you can hold one card less after every wave. Merge your cards, and keep an ultimate for the end.'],
      S.CHAPTERS.some((c) => c.stages.some((s) => s.waves.flat().some((k) => D.ENEMIES[k].calls))) && ['The Listener', 'Every turn it calls one of you by name. That hero cannot hurt it, until somebody else has played a card.'],
      S.CHAPTERS.some((c) => c.stages.some((s) => s.bird)) && ['The falcon', 'In some fights a wild falcon is on your side. At the end of every turn it comes down on whoever you hit last. If somebody catches it in a net, beat them, and it is free.'],
      dark && ['The dark', S.LAMP ? 'In the dark, enemies hide their moves and take 30% less damage. Hitting one lights it until the end of your next turn. ' + S.LAMP : 'In the Ink, enemies you have not lit hide their moves and take 30% less damage. Hitting one lights it until the end of your next turn. Any Ember card lights them all.'],
      ['Notes, seeds and thread', 'The three of The Last Day have their own ways. Lark leaves notes, and they ring again when your turn ends. Rowan plants seeds, and in two turns they flower, which hurts the enemy and heals your team. Marisol ties enemies together: what a card does to one of them, the others feel as well.'],
      S.TOWER && ['The tower', 'Fifty floors, one after another, and every one of them pays once. The fifth of every five is a boss, and has sunstones.'],
      S.TALES && ['Memories', 'What happened to everybody before the story. Six stages each, with that hero alone, and a free copy of them at the end. They cost no energy.'],
      S.JARS && ['Sunstones', 'The story, the tower, the memories, the daily gift and the first training fight of the day give them. Nim takes them for jars, and there is somebody in every twentieth jar at the latest.'],
      ['Get stronger', 'Study tomes to level up. Spend silk on skills. Fill all six gear sockets: two or four pieces of one set do something special. At the level cap, use seals to ascend.'],
      ['Stars', 'Each stage has three: win, let nobody fall, and win quickly. Stars open chests on the story map.'],
    ].filter(Boolean).map(([a, b]) => '<div><dt>' + a + '</dt><dd>' + b + '</dd></div>').join('');
    return dl;
  }
  const help = () => popup('How to play', rules());
  function menu(...extra) {
    const d = h('div'); d.style.cssText = 'display:grid;gap:14px'; const flip = (name, on, fn) => btn('btn alt', name + ': ' + (on ? 'on' : 'off'), (x) => { x.textContent = name + ': ' + (fn() ? 'on' : 'off'); });
    d.append(btn('btn', 'How to play', help), ...(g.Wiki && !document.querySelector('.field') ? [btn('btn alt', 'Wiki <small>Gear sets, gear, and how to fight</small>', () => { close(); g.Wiki.open('sets'); })] : []), flip('Sound', g.Sound.on, () => g.Sound.toggle()), ...(g.VOICES ? [flip('Voices', g.Voice.on, () => g.Voice.toggle())] : []), flip('Attack cut-ins', g.Cutin.on, () => g.Cutin.toggle()), ...extra); if (g.VOICES) d.append(h('p', 'small c', 'Voices made with elevenlabs.io'));
    popup('Menu', d);
  }

  const bare = (f) => (g.Living && g.Living.bare ? g.Living.bare(f) : f()); // whoever you fight wears their everyday clothes
  g.Kit = { bare, theme, app, sheet, calm, snd, wait, speed, HUES, h, btn, show, close, popup, bar, type, artOf, effects, room, strip, help, rules, menu, pref,
    get double() { return double; }, set double(v) { double = v; pref('double', v ? 'on' : 'off'); }, get auto() { return auto; }, set auto(v) { auto = v; pref('auto', v ? 'on' : 'off'); } };
})(window);
