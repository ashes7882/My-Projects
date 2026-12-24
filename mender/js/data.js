// All tunable game content lives here: heroes, enemies, patches, events.
(function (g) {
  const HEROES = [
    {
      id: 'odo', name: 'Odo', role: 'Bulwark', max: 120, color: '#7fa6c9',
      skills: [
        { name: 'Gate Bash', icon: 'bash', target: 'enemy', dmg: [14, 22, 36], selfShield: [8, 12, 20], tauntFrom: 2 },
        { name: 'Hold the Line', icon: 'wall', target: 'team', shield: [8, 14, 24] },
      ],
      ult: { name: 'Portcullis', icon: 'gate', target: 'team', shield: 26, stunAll: true },
    },
    {
      id: 'wren', name: 'Wren', role: 'Needle', max: 76, color: '#d9785f',
      skills: [
        { name: 'Quickstitch', icon: 'needle', target: 'enemy', dmg: [20, 32, 52] },
        { name: 'Unpick', icon: 'drop', target: 'enemy', dmg: [8, 12, 18], bleed: [4, 6, 10] },
      ],
      ult: { name: 'Thousand Threads', icon: 'burst', target: 'enemy', dmg: 85 },
    },
    {
      id: 'moth', name: 'Moth', role: 'Lamplighter', max: 84, color: '#8e4fa3',
      skills: [
        { name: 'Cinder Moths', icon: 'flame', target: 'enemies', dmg: [9, 15, 25] },
        { name: 'Warm Light', icon: 'heart', target: 'ally', heal: [13, 22, 20], healAllFrom: 3 },
      ],
      ult: { name: 'Lanternburst', icon: 'sun', target: 'enemies', dmg: 34, healAll: 18 },
    },
  ];

  // Moves: atk = one hero, sweep = every hero, guard = shield self,
  // rally = strengthen all enemies, fray = knock a rank off your best cards.
  const ENEMIES = {
    rat: { name: 'Cellar Rat', hp: 58, moves: [{ name: 'Bite', k: 'atk', v: 23 }, { name: 'Bite', k: 'atk', v: 23 }, { name: 'Gnaw', k: 'atk', v: 34 }] },
    bones: { name: 'Hollow Guard', hp: 88, moves: [{ name: 'Cleave', k: 'atk', v: 31 }, { name: 'Raise Shield', k: 'guard', v: 25 }, { name: 'Overhead Blow', k: 'atk', v: 39 }] },
    hexer: { name: 'Hexer', hp: 68, moves: [{ name: 'Hex', k: 'sweep', v: 16 }, { name: 'Dark Chant', k: 'rally', v: 4 }, { name: 'Hex', k: 'sweep', v: 18 }, { name: 'Unravel', k: 'fray', v: 1 }] },
    ogre: { name: 'Gate Cyclops', hp: 280, elite: true, moves: [{ name: 'Smash', k: 'atk', v: 52 }, { name: 'Stomp', k: 'sweep', v: 26 }, { name: 'Roar', k: 'rally', v: 6 }, { name: 'Crushing Blow', k: 'atk', v: 70 }] },
    mimic: { name: 'Mimic', hp: 230, elite: true, moves: [{ name: 'Chomp', k: 'atk', v: 47 }, { name: 'Swallow Thread', k: 'fray', v: 2 }, { name: 'Gold Burst', k: 'sweep', v: 34 }, { name: 'Snap Shut', k: 'guard', v: 40 }] },
    castellan: {
      name: 'The Castellan', hp: 646, boss: true,
      moves: [{ name: "Warden's Blade", k: 'atk', v: 55 }, { name: 'Wide Cleave', k: 'sweep', v: 29 }, { name: 'Bar the Gate', k: 'guard', v: 43 }, { name: 'Call the Cellar', k: 'summon', v: 1 }],
      enraged: [{ name: 'Red Harvest', k: 'sweep', v: 36 }, { name: 'Rip the Seams', k: 'fray', v: 2 }, { name: "Headsman's Fall", k: 'atk', v: 70 }, { name: 'Call the Cellar', k: 'summon', v: 1 }],
    },
  };

  const PACKS = {
    easy: [['rat', 'rat'], ['bones', 'rat'], ['rat', 'hexer']],
    mid: [['bones', 'hexer'], ['rat', 'rat', 'rat'], ['bones', 'bones'], ['rat', 'hexer', 'rat']],
    late: [['bones', 'hexer', 'rat'], ['bones', 'bones', 'hexer'], ['hexer', 'rat', 'hexer']],
    elite: [['ogre'], ['mimic'], ['mimic', 'rat']],
    boss: [['castellan']],
  };

  const PATCHES = {
    whet: { name: 'Whetted Needle', text: 'All damage +15%.' },
    wool: { name: 'Thick Wool', text: 'Every hero gains 15% max health, and heals that much now.' },
    knot: { name: 'Double Knot', text: 'Each merge deals 7 damage to a random enemy.' },
    loose: { name: 'Loose Thread', text: 'Your first move each turn costs no action.' },
    pockets: { name: 'Deep Pockets', text: 'Hold 1 more card.' },
    dye: { name: 'Red Dye', text: 'Bleed you apply is 60% stronger.' },
    quilt: { name: 'Quilted Lining', text: 'Everyone starts each fight with 14 shield.' },
    oil: { name: 'Lantern Oil', text: 'Attacks that hit all enemies deal 35% more.' },
    bobbin: { name: 'Spare Bobbin', text: 'Everyone starts each fight with 2 ultimate charge.' },
    gold: { name: 'Gold Thread', text: 'Rank 3 cards are 35% stronger.', rare: true },
    kit: { name: 'Mending Kit', text: 'After each fight, everyone heals 10%.' },
    wright: { name: 'Trapwright', text: 'Traps deal triple damage to enemies, and every room has one.' },
    motley: { name: 'Motley Coat', text: 'Patchwork weaves also give everyone 1 ultimate charge.', rare: true },
    mono: { name: 'Single Cloth', text: 'Solid weaves refund 1 action, once per turn.', rare: true },
    thorn: { name: 'Thorned Hem', text: 'Enemies that hit a shielded hero take 7 damage.' },
    eye: { name: 'Sharp Eye', text: 'Attacks have a 20% chance to deal 60% more.' },
  };

  const EVENTS = [
    {
      id: 'loom', art: 'loom', name: 'The Hungry Loom', text: 'A loom works by itself in an empty hall. It is weaving something, and it is short on thread. Yours would do.',
      options: [
        { label: 'Feed it blood', note: 'Everyone loses 20% health. Gain a rare patch.', do: { hurt: 0.2, patch: 'rare' } },
        { label: 'Feed it thread', note: 'Lose 30 thread. Gain a patch.', cost: 30, do: { patch: 'any' } },
        { label: 'Walk on', note: 'Nothing happens.', do: {} },
      ],
    },
    {
      id: 'well', art: 'well', name: 'The Stitched Well', text: 'Somebody sewed this well shut. Something below is knocking politely.',
      options: [
        { label: 'Cut the stitches', note: 'Half the time, everyone heals 40%. Otherwise, everyone loses 12%.', do: { gamble: true } },
        { label: 'Pull the loose thread', note: 'Gain 35 thread.', do: { thread: 35 } },
      ],
    },
    {
      id: 'armour', art: 'armour', name: 'An Empty Suit', text: 'A suit of armour kneels in the corridor and offers you its own breastplate.',
      options: [
        { label: 'Take the plate', note: 'Gain Thick Wool. Everyone loses 10% health.', do: { give: 'wool', hurt: 0.1 } },
        { label: 'Kneel with it', note: 'Everyone heals 20%.', do: { heal: 0.2 } },
      ],
    },
  ];

  g.DATA = { HEROES, ENEMIES, PACKS, PATCHES, EVENTS, ULT_COST: 5, HAND: 7, ACTIONS: 3 };
})(typeof window !== 'undefined' ? window : globalThis);
