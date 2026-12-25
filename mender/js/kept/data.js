// KEPT: heroes, the Broken, and the reasons people make promises. Same shape as js/data.js, which the older game uses.
(function (g) {
  const old = g.DATA;
  // Love softens Spite, Spite defies Duty, Duty binds Love.
  const TYPES = {
    love: { name: 'Love', beats: 'spite', icon: 'heart', color: '#d2436b' },
    spite: { name: 'Spite', beats: 'duty', icon: 'flame', color: '#d9822b' },
    duty: { name: 'Duty', beats: 'love', icon: 'wall', color: '#3f86bf' },
  };
  const HEROES = [
    {
      id: 'nim', name: 'Nim', role: 'Con Artist', type: 'spite', max: 112, atk: 108, def: 100, color: '#e0a13c',
      bio: 'Sells other people\'s promises, most of them fake. Has never kept one of her own. Always buys two pieces of bread, and couldn\'t tell you why.',
      skills: [
        { name: 'Sleight', icon: 'needle', target: 'enemy', dmg: [17, 27, 45], steal: true },
        { name: 'Firefly Jar', icon: 'jar', target: 'enemies', dmg: [8, 13, 22], dull: 1 },
      ],
      ult: { name: 'Everything Must Go', icon: 'burst', target: 'enemies', dmg: 44, dull: 2 },
    },
  ];
  const ENEMIES = {
    fib: { name: 'Fib', type: 'spite', hp: 60, moves: [{ name: 'Pinch', k: 'atk', v: 22 }, { name: 'Fingers Crossed', k: 'guard', v: 16 }, { name: 'Pinky Swear', k: 'atk', v: 27 }], lore: 'When a child breaks a pinky promise, one of these climbs out of it.' },
    whopper: { name: 'Whopper', type: 'duty', hp: 215, elite: true, moves: [{ name: 'Fingers Crossed', k: 'guard', v: 34 }, { name: 'Tall Tale', k: 'atk', v: 38 }, { name: "It Wasn't Me", k: 'sweep', v: 26 }, { name: 'Tall Tale', k: 'atk', v: 42 }], lore: 'What a Fib becomes when nobody owns up to it.' },
  };
  g.DATA = { ...old, TYPES, HEROES, ENEMIES, HAND_MIN: 5, START: [0] };
})(typeof window !== 'undefined' ? window : globalThis);
