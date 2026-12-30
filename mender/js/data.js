// Tunable game content: heroes, enemies, gear sets, growth. The story and stages are in story.js.
(function (g) {
  // Each type beats the next one in the ring: ember, thorn, tide, then ember again.
  const TYPES = {
    ember: { name: 'Ember', beats: 'thorn', icon: 'flame', color: '#d8432b' },
    thorn: { name: 'Thorn', beats: 'tide', icon: 'leaf', color: '#5c9a3f' },
    tide: { name: 'Tide', beats: 'ember', icon: 'drop', color: '#3f86bf' },
  };
  const STRONG = 1.3, WEAK = 0.8;

  // dmg, heal and might scale with attack; shields with defence. Lists are rank 1, 2, 3.
  const HEROES = [
    {
      id: 'odo', name: 'Odo', role: 'Bulwark', type: 'tide', max: 120, atk: 100, def: 115, color: '#7fa6c9',
      bio: 'Once the warden of the Keep gate. He left the night it closed, and has not said why.',
      skills: [
        { name: 'Gate Bash', icon: 'bash', target: 'enemy', dmg: [14, 22, 36], selfShield: [8, 12, 20], tauntFrom: 2 },
        { name: 'Hold the Line', icon: 'wall', target: 'team', shield: [8, 14, 24] },
      ],
      ult: { name: 'Portcullis', icon: 'gate', target: 'team', shield: 26, stunAll: true },
    },
    {
      id: 'wren', name: 'Wren', role: 'Needle', type: 'thorn', max: 76, atk: 105, def: 95, color: '#d9785f',
      bio: 'A Mender. She can sew anything back together: cloth, walls, a road. She is looking for one person.',
      skills: [
        { name: 'Quickstitch', icon: 'needle', target: 'enemy', dmg: [20, 32, 52] },
        { name: 'Unpick', icon: 'drop', target: 'enemy', dmg: [8, 12, 18], bleed: [4, 6, 10] },
      ],
      ult: { name: 'Thousand Threads', icon: 'burst', target: 'enemy', dmg: 85 },
    },
    {
      id: 'moth', name: 'Moth', role: 'Lamplighter', type: 'ember', max: 84, atk: 100, def: 100, color: '#8e4fa3',
      bio: 'Kept one lamp burning in the cellars for three winters. Talks to it. Says it started first.',
      skills: [
        { name: 'Cinder Moths', icon: 'flame', target: 'enemies', dmg: [9, 15, 25] },
        { name: 'Warm Light', icon: 'heart', target: 'ally', heal: [13, 22, 20], healAllFrom: 3 },
      ],
      ult: { name: 'Lanternburst', icon: 'sun', target: 'enemies', dmg: 34, healAll: 18 },
    },
    {
      id: 'pell', name: 'Pell', role: 'Squire', type: 'ember', max: 96, atk: 105, def: 105, color: '#c58a1e',
      bio: "The Castellan's last squire. Loyal, tired, and very good at finding the gap in a suit of armour.",
      skills: [
        { name: 'Sunder', icon: 'sunder', target: 'enemy', dmg: [16, 26, 42], weaken: 2 },
        { name: 'Battle Cry', icon: 'horn', target: 'team', might: [20, 30, 45] },
      ],
      ult: { name: 'Oathbreaker', icon: 'oath', target: 'enemy', dmg: 78, weaken: 2, pierce: true },
    },
    {
      id: 'quill', name: 'Quill', role: 'Unfinished', type: 'tide', max: 88, atk: 100, def: 100, color: '#8a8a86',
      bio: 'A drawing somebody ran out of page for. Has a face now, and is getting used to it.',
      skills: [
        { name: 'Blot', icon: 'blot', target: 'enemy', dmg: [15, 24, 40], dull: 2 },
        { name: 'Redraw', icon: 'pen', target: 'hand', lift: [1, 2, 3], selfShield: [6, 10, 16] },
      ],
      ult: { name: 'Blank Page', icon: 'page', target: 'enemies', dmg: 32, dull: 2, erase: true },
    },
  ];

  // Moves: atk = one hero, sweep = every hero, guard = shield self,
  // rally = strengthen all enemies, fray = knock ranks off your best cards,
  // summon = call a minion, snuff = put out every light (in the dark chapters).
  const ENEMIES = {
    rat: { name: 'Cellar Rat', type: 'thorn', hp: 58, moves: [{ name: 'Bite', k: 'atk', v: 23 }, { name: 'Bite', k: 'atk', v: 23 }, { name: 'Gnaw', k: 'atk', v: 34 }] },
    slime: { name: 'Yard Slime', type: 'tide', hp: 72, moves: [{ name: 'Slap', k: 'atk', v: 20 }, { name: 'Harden', k: 'guard', v: 22 }, { name: 'Splash', k: 'sweep', v: 13 }] },
    bat: { name: 'Belfry Bat', type: 'ember', hp: 46, moves: [{ name: 'Swoop', k: 'atk', v: 27 }, { name: 'Screech', k: 'sweep', v: 12 }] },
    spider: { name: 'Thread Spider', type: 'thorn', hp: 64, moves: [{ name: 'Fangs', k: 'atk', v: 30 }, { name: 'Cut Thread', k: 'fray', v: 1 }, { name: 'Fangs', k: 'atk', v: 30 }] },
    ghost: { name: 'Lost Guest', type: 'tide', hp: 60, moves: [{ name: 'Wail', k: 'sweep', v: 17 }, { name: 'Cold Hand', k: 'atk', v: 29 }] },
    bones: { name: 'Hollow Guard', type: 'tide', hp: 88, moves: [{ name: 'Cleave', k: 'atk', v: 31 }, { name: 'Raise Shield', k: 'guard', v: 25 }, { name: 'Overhead Blow', k: 'atk', v: 39 }] },
    hexer: { name: 'Hexer', type: 'ember', hp: 68, moves: [{ name: 'Hex', k: 'sweep', v: 16 }, { name: 'Dark Chant', k: 'rally', v: 4 }, { name: 'Hex', k: 'sweep', v: 18 }, { name: 'Unravel', k: 'fray', v: 1 }] },
    mimic: { name: 'Mimic', type: 'ember', hp: 230, elite: true, moves: [{ name: 'Chomp', k: 'atk', v: 36 }, { name: 'Swallow Thread', k: 'fray', v: 2 }, { name: 'Gold Burst', k: 'sweep', v: 34 }, { name: 'Snap Shut', k: 'guard', v: 40 }] },
    squire: { name: 'Pell', art: 'pell', type: 'ember', hp: 250, elite: true, moves: [{ name: 'Sunder', k: 'atk', v: 32 }, { name: 'High Guard', k: 'guard', v: 45 }, { name: 'Battle Cry', k: 'rally', v: 5 }, { name: 'Oathbreaker', k: 'atk', v: 43 }] },
    ogre: { name: 'Gate Cyclops', type: 'thorn', hp: 280, elite: true, moves: [{ name: 'Smash', k: 'atk', v: 38 }, { name: 'Stomp', k: 'sweep', v: 26 }, { name: 'Roar', k: 'rally', v: 6 }, { name: 'Crushing Blow', k: 'atk', v: 50 }] },
    castellan: {
      name: 'The Castellan', type: 'tide', angryType: 'ember', hp: 646, boss: true, minion: 'rat', weapon: 'sword',
      angryArt: 'castellan2', angryWeapon: 'axe', angryText: 'The Castellan comes undone',
      moves: [{ name: "Warden's Blade", k: 'atk', v: 42 }, { name: 'Wide Cleave', k: 'sweep', v: 29 }, { name: 'Bar the Gate', k: 'guard', v: 43 }, { name: 'Call the Cellar', k: 'summon', v: 1 }],
      enraged: [{ name: 'Red Harvest', k: 'sweep', v: 36 }, { name: 'Rip the Seams', k: 'fray', v: 2 }, { name: "Headsman's Fall", k: 'atk', v: 52 }, { name: 'Call the Cellar', k: 'summon', v: 1 }],
    },
    // ---- the Ink
    inkling: { name: 'Inkling', type: 'tide', hp: 62, moves: [{ name: 'Drip', k: 'atk', v: 24 }, { name: 'Pool', k: 'guard', v: 20 }, { name: 'Drip', k: 'atk', v: 24 }] },
    comma: { name: 'Loose Comma', type: 'ember', hp: 48, moves: [{ name: 'Nip', k: 'atk', v: 26 }, { name: 'Pause', k: 'fray', v: 1 }, { name: 'Nip', k: 'atk', v: 30 }] },
    foldbat: { name: 'Folded Bat', type: 'thorn', hp: 50, moves: [{ name: 'Paper Cut', k: 'atk', v: 28 }, { name: 'Flutter', k: 'snuff', v: 1 }, { name: 'Flock', k: 'sweep', v: 14 }] },
    hatch: { name: 'Crosshatch', type: 'thorn', hp: 74, moves: [{ name: 'Scratch', k: 'atk', v: 31 }, { name: 'Shade In', k: 'rally', v: 4 }, { name: 'Scratch', k: 'atk', v: 31 }] },
    squid: { name: 'Blot Squid', type: 'tide', hp: 80, moves: [{ name: 'Spray', k: 'sweep', v: 16 }, { name: 'Ink Cloud', k: 'snuff', v: 1 }, { name: 'Lash', k: 'atk', v: 34 }] },
    footnote: { name: 'Footnote', type: 'ember', hp: 78, moves: [{ name: 'Sting', k: 'atk', v: 33 }, { name: 'See Below', k: 'guard', v: 26 }, { name: 'Small Print', k: 'sweep', v: 17 }] },
    copygate: { name: 'The Copied Gate', type: 'thorn', hp: 290, elite: true, moves: [{ name: 'Stay Out', k: 'guard', v: 44 }, { name: 'Drop', k: 'atk', v: 42 }, { name: 'Every Knock', k: 'sweep', v: 27 }, { name: 'Drop', k: 'atk', v: 48 }] },
    proof: { name: 'The Proofreader', type: 'ember', hp: 330, elite: true, moves: [{ name: 'Strike Out', k: 'atk', v: 50 }, { name: 'Delete', k: 'fray', v: 2 }, { name: 'Red Pencil', k: 'sweep', v: 36 }, { name: 'Lights Out', k: 'snuff', v: 1 }] },
    bookworm: { name: 'The Bookworm', type: 'tide', hp: 300, elite: true, moves: [{ name: 'Lights Out', k: 'snuff', v: 1 }, { name: 'Devour', k: 'atk', v: 46 }, { name: 'Coil', k: 'guard', v: 40 }, { name: 'Shelf Fall', k: 'sweep', v: 30 }] },
    copyist: {
      name: 'The Copyist', type: 'thorn', angryType: 'tide', hp: 660, boss: true, minion: 'inkling', weapon: 'feather', ink: true,
      angryArt: 'copyist2', angryWeapon: 'feather2', angryText: 'The Copyist turns the page',
      moves: [{ name: 'Take It Down', k: 'atk', v: 42 }, { name: 'Snuff the Lamp', k: 'snuff', v: 1 }, { name: 'Long Sentence', k: 'sweep', v: 29 }, { name: 'First Draft', k: 'summon', v: 1 }, { name: 'Close the Book', k: 'guard', v: 40 }],
      enraged: [{ name: 'Strike Through', k: 'sweep', v: 34 }, { name: 'Edit', k: 'fray', v: 2 }, { name: 'Full Stop', k: 'atk', v: 52 }, { name: 'Snuff the Lamp', k: 'snuff', v: 1 }, { name: 'Second Draft', k: 'summon', v: 1 }],
    },
  };

  // A hero wearing all three pieces of a set switches its effect on for the whole team.
  const SETS = {
    quilt: { name: 'Quilted', icon: 'wall', text: 'Everyone starts each fight with a shield.' },
    bobbin: { name: 'Bobbin', icon: 'coin', text: 'Everyone starts each fight with 2 ultimate charge.' },
    thorn: { name: 'Briar', icon: 'spikes', text: 'Enemies that hit a shielded hero are hurt.' },
    loose: { name: 'Loose Thread', icon: 'fray', text: 'Your first move each turn costs no action.' },
    eye: { name: 'Sharp Eye', icon: 'sword', text: 'Attacks have a 20% chance to deal 60% more.' },
    dye: { name: 'Red Dye', icon: 'drop', text: 'Bleed is 60% stronger.' },
    knot: { name: 'Double Knot', icon: 'burst', text: 'Each merge hurts a random enemy.' },
    oil: { name: 'Lamp Oil', icon: 'flame', text: 'Attacks that hit all enemies deal 35% more.' },
    pockets: { name: 'Deep Pocket', icon: 'chest', text: 'Hold 1 more card.' },
    gold: { name: 'Gold Thread', icon: 'crown', text: 'Rank 3 cards are 35% stronger.' },
    motley: { name: 'Motley', icon: 'sun', text: 'Patchwork weaves also give everyone 1 ultimate charge.' },
    wick: { name: 'Lamp Wick', icon: 'flame', text: 'In the dark, enemies start each wave already lit.' },
    mono: { name: 'Single Cloth', icon: 'up', text: 'Solid weaves refund 1 action, once per turn.' },
  };
  const SLOTS = [
    { id: 'weapon', name: 'Weapon', stat: 'atk', label: 'attack', icon: 'sword', noun: 'Blade' },
    { id: 'armour', name: 'Armour', stat: 'max', label: 'health', icon: 'coat', noun: 'Coat' },
    { id: 'charm', name: 'Charm', stat: 'def', label: 'defence', icon: 'ring', noun: 'Charm' },
  ];
  const RARITY = [{ name: 'Plain', base: 6, step: 1 }, { name: 'Fine', base: 10, step: 1.3 }, { name: 'Rare', base: 15, step: 1.7 }, { name: 'Royal', base: 21, step: 2.2 }];

  // what the gear pages ask about: here a piece does one thing, has no extras, and three of a kind make a set
  SLOTS.forEach((s) => { s.stats = [s.stat]; }); Object.values(SETS).forEach((s) => { s.n = 3; });
  const STATS = { atk: { name: 'Attack', icon: 'sword', text: 'How hard they hit.' }, max: { name: 'Health', icon: 'heart', text: 'How much they can take.' }, def: { name: 'Defence', icon: 'wall', text: 'How little of it hurts.' }, luck: { name: 'Luck', icon: 'star', text: 'How often a hit lands twice as hard.' }, spirit: { name: 'Spirit', icon: 'flame', text: 'How well they heal and shield.' } };

  g.DATA = { TYPES, STRONG, WEAK, HEROES, ENEMIES, SETS, SLOTS, RARITY, STATS, EXTRA: {}, ULT_COST: 5, ACTIONS: 3 };
})(typeof window !== 'undefined' ? window : globalThis);
