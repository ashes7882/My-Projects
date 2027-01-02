// DAYBREAK THIEVES: heroes, shadow beasts and card types. Same shape as js/data.js, which the older game uses.
(function (g) {
  const old = g.DATA;
  // The Sun fades the Stars, the Stars guide through the Moon's dark, and the Moon covers the Sun.
  const TYPES = {
    sun: { name: 'Sun', beats: 'star', icon: 'sun', color: '#e39a22' },
    star: { name: 'Star', beats: 'moon', icon: 'star', color: '#c9467e' },
    moon: { name: 'Moon', beats: 'sun', icon: 'moon', color: '#4a78cc' },
  };
  const HEROES = [
    {
      id: 'nim', name: 'Nim', role: 'Thief', type: 'sun', max: 112, atk: 108, def: 100, color: '#e0a13c',
      nope: "I don't work for free. Try again!",
      bio: "Sells fireflies in jars, and says that they are sunlight. She grew up alone in the market, and doesn't trust anybody. All she has from her family is a necklace with three coins.",
      skills: [
        { name: 'Sleight', icon: 'needle', target: 'enemy', dmg: [17, 27, 45], steal: true },
        { name: 'Firefly Jar', icon: 'jar', target: 'enemies', dmg: [8, 13, 22], dull: 1, warm: 1 },
      ],
      ult: { name: 'Everything Must Go', icon: 'burst', target: 'enemies', dmg: 44, dull: 2, warm: 1 },
      passive: { name: 'Quick Hands', key: 'quick', icon: 'needle', at: [4, 5, 6, 7, 8, 9], text: (v) => 'Every card Nim plays makes her hit ' + v + '% harder until the fight ends, up to 5 times.' },
      bonds: [{ name: 'Warm Pockets', text: 'Sleight heals Nim for a quarter of the damage it does.', on: 0, add: { leech: 0.25 } }, { name: 'Sticky Glass', text: 'Enemies hit by Firefly Jar take 30% more damage for the rest of the turn.', on: 1, add: { weaken: 1 } }, { name: 'Head Start', text: 'Nim starts every fight with 2 of the 5 charges for her ultimate.', start: 2 }, { name: 'Both Hands', text: 'The first Sleight of every turn hits twice. The second hit is half as strong.', flag: 'twice' }, { name: 'Clearance Sale', text: 'Everything Must Go does 30% more damage, and gives you an extra action.', on: 2, up: 1.3, add: { again: 1 } }],
    },
    {
      id: 'soot', name: 'Soot', role: 'Fox Cub', type: 'moon', max: 86, atk: 100, def: 104, color: '#8f78e0',
      nope: 'Maybe next time?',
      bio: "A small shadow fox who is afraid of the dark. The pack left Soot behind. Now Soot lives with Nim.",
      skills: [
        { name: 'Pounce', icon: 'pounce', target: 'enemy', dmg: [15, 24, 40], weaken: 2 },
        { name: 'Night Light', icon: 'light', target: 'ally', heal: [14, 23, 22], healAllFrom: 3, warm: 1 },
      ],
      ult: { name: 'Little Sunrise', icon: 'dawn', target: 'enemies', dmg: 32, healAll: 20, warm: 1 },
      passive: { name: 'Small but Brave', key: 'brave', icon: 'pounce', at: [15, 18, 21, 24, 27, 30], text: (v) => 'While anybody in the team is below half health, Soot bites and heals ' + v + '% harder.' },
      bonds: [{ name: 'Nose First', text: 'Pounce also makes the enemy hit 25% softer for a turn.', on: 0, add: { dull: 1 } }, { name: 'Follow the Light', text: 'Night Light heals everybody from rank 2, instead of rank 3.', on: 1, add: { heal: [14, 16, 22], healAllFrom: 2 } }, { name: 'Extra Blanket', text: 'Night Light also shields whoever it heals, for half as much.', on: 1, add: { wrap: 0.5 } }, { name: 'Not Tonight', text: 'Once a fight, a hero who would fall stays up with 1 health.', flag: 'save' }, { name: 'A Bigger Sunrise', text: 'Little Sunrise is 30% stronger, and also shields everybody.', on: 2, up: 1.3, add: { shield: 14 } }],
    },
    {
      id: 'tess', name: 'Tess', role: 'Storm Catcher', type: 'star', max: 98, atk: 110, def: 94, color: '#f0c22e',
      nope: 'That was a nine! Come back when it is a TEN!',
      bio: "Catches lightning in glass bottles, and has been struck by it four times. She is very loud, and very brave.",
      skills: [
        { name: 'Live Wire', icon: 'bolt', target: 'enemy', dmg: [15, 24, 40], chain: 0.5 },
        { name: 'Bottled Storm', icon: 'storm', target: 'enemies', dmg: [7, 12, 19], spark: 1, sparkFrom: 2 },
      ],
      ult: { name: 'Thunderhead', icon: 'thunder', target: 'enemies', dmg: 42, spark: 2 },
      passive: { name: 'Static', key: 'static', icon: 'bolt', at: [7, 8, 9, 10, 11, 12], text: (v) => 'When your turn ends, a spark hits the weakest enemy for ' + v + "% of Tess's attack." },
      bonds: [{ name: 'Long Jump', text: 'Live Wire jumps a second time.', on: 0, add: { jumps: 2 } }, { name: 'Shaken Up', text: "Bottled Storm fills everybody else's ultimate from rank 1, instead of rank 2.", on: 1, add: { sparkFrom: 1 } }, { name: 'Fully Charged', text: 'Tess starts every fight with 2 of the 5 charges for her ultimate.', start: 2 }, { name: 'Static Storm', text: 'The spark from Static hits every enemy.', flag: 'static' }, { name: 'Eye of the Storm', text: 'Thunderhead does 30% more damage, and stuns the strongest enemy for a turn.', on: 2, up: 1.3, add: { stunTop: 1 } }],
    },
    {
      id: 'neve', name: 'Neve', role: 'Ice Skater', type: 'moon', max: 118, atk: 96, def: 116, color: '#7fc4ff',
      nope: 'Not yet. Ask me again.',
      bio: "Comes from the far north, and can turn water into ice. Somebody has cut up her river with a saw, and she wants to know who it was.",
      skills: [
        { name: 'Figure of Eight', icon: 'skate', target: 'enemy', dmg: [14, 23, 38], dull: 2, freezeFrom: 3 },
        { name: 'Snow Fort', icon: 'fort', target: 'allies', shield: [9, 15, 24] },
      ],
      ult: { name: 'Whiteout', icon: 'whiteout', target: 'enemies', dmg: 26, stunAll: true, cold: true },
      passive: { name: 'Thick Ice', key: 'thick', icon: 'fort', at: [5, 6, 7, 8, 9, 10], text: (v) => 'While Neve is standing, the whole team takes ' + v + '% less damage.' },
      bonds: [{ name: 'Sharp Edges', text: 'Figure of Eight freezes from rank 2, instead of rank 3.', on: 0, add: { freezeFrom: 2 } }, { name: 'Warm Inside', text: 'Snow Fort also heals everybody for a third as much.', on: 1, add: { thaw: 0.34 } }, { name: 'Long Winter', text: 'Half of every shield stays up for your next turn.', flag: 'winter' }, { name: 'Brittle', text: 'Frozen enemies take 30% more damage.', flag: 'brittle' }, { name: 'Deep Winter', text: 'Whiteout does 30% more damage, and shields everybody.', on: 2, up: 1.3, add: { shield: 16 } }],
    },
    {
      id: 'bram', name: 'Bram', role: 'Blacksmith', type: 'sun', max: 128, atk: 90, def: 112, color: '#d9622b',
      nope: "I can't leave the fire. Sorry. Come back?",
      bio: "A blacksmith. When he was nine, the Cold Queen froze his whole village. He has looked after its last fire for twenty years, all alone.",
      skills: [
        { name: 'Hot Iron', icon: 'iron', target: 'enemy', dmg: [11, 18, 30], might: [15, 22, 32] },
        { name: 'Warm Hands', icon: 'warm', target: 'ally', heal: [18, 29, 46], warm: 1 },
      ],
      ult: { name: 'The Last Fire', icon: 'hearth', target: 'allies', healAll: 30, might: 40, warm: 1, proof: 2 },
      passive: { name: 'Hearth', key: 'hearth', icon: 'heart', at: [5, 6, 7, 8, 9, 10], text: (v) => "At the start of your turn, whoever is hurt most heals for " + v + "% of Bram's health." },
      bonds: [{ name: 'Second Helping', text: 'At rank 3, Warm Hands heals everybody.', on: 1, add: { healAllFrom: 3 } }, { name: 'A Good Edge', text: 'Hot Iron strengthens everybody for a turn longer.', on: 0, add: { long: 1 } }, { name: 'Stoked', text: 'Bram starts every fight with 2 of the 5 charges for his ultimate.', start: 2 }, { name: 'Tempered', text: 'While Bram has strengthened the team, everybody takes 12% less damage.', flag: 'temper' }, { name: 'Every Hearth', text: "The Last Fire is 30% stronger, and fills everybody else's ultimate by 1.", on: 2, up: 1.3, add: { spark: 1 } }],
    },
    {
      id: 'iva', name: 'Iva', role: 'Glass Dancer', type: 'star', max: 94, atk: 112, def: 90, color: '#8f86ea',
      nope: 'The lake is closed. Do try again.',
      bio: "Neve's best friend. She let the Cold Queen take away her pain, and lost her memories with it. Now she has got both of them back.",
      skills: [
        { name: 'Inside Edge', icon: 'edge', target: 'enemy', dmg: [12, 20, 33], bleed: [7, 11, 17] },
        { name: 'Ring of Glass', icon: 'shards', target: 'enemies', dmg: [6, 10, 17], bleed: [4, 6, 9] },
      ],
      ult: { name: 'Thin Ice', icon: 'lake', target: 'enemies', dmg: 30, shatter: 2 },
      passive: { name: 'Both Edges', key: 'edges', icon: 'edge', at: [5, 7, 9, 11, 13, 15], text: (v) => 'Iva hits as a Star or as a Moon, whichever is better. When it is the stronger side, she does ' + v + '% more.' },
      bonds: [{ name: 'Finer Glass', text: 'Inside Edge leaves half as many splinters again.', on: 0, add: { bleed: [11, 17, 25] } }, { name: 'Dizzy', text: 'Ring of Glass also makes every enemy hit 25% softer for a turn.', on: 1, add: { dull: 1 } }, { name: 'It Does Not Melt', text: 'Splinters wear off half as fast.', flag: 'keen' }, { name: 'Hand to Hand', text: 'When an enemy falls, the splinters in it jump to the next one.', flag: 'pass' }, { name: 'The Whole Lake', text: 'Thin Ice does 30% more damage, and raises your 2 weakest cards by a rank.', on: 2, up: 1.3, add: { lift: [2] } }],
    },
    {
      id: 'vera', name: 'Vera', role: 'Captain of the Watch', type: 'sun', max: 106, atk: 104, def: 106, color: '#4a68c8',
      nope: 'My orders are quite clear. You are free to go.',
      bio: "Captain of the king's guard. She always followed her orders, and never asked why. Her falcon is made of light, and has been with her since she was seven.",
      skills: [
        { name: 'Spear Thrust', icon: 'spear', target: 'enemy', dmg: [17, 27, 44] },
        { name: 'Falcon\'s Eye', icon: 'falcon', target: 'enemy', dmg: [6, 9, 15], tag: 2, tagv: [6, 10, 16] },
      ],
      ult: { name: 'First Light', icon: 'dawnbird', target: 'enemies', dmg: 30, tag: 2, tagv: 9 },
      passive: { name: 'On Watch', key: 'watch', icon: 'wall', at: [8, 10, 12, 14, 16, 18], text: (v) => 'While Vera is standing, everybody else takes ' + v + '% less damage.' },
      bonds: [{ name: 'Longer Reach', text: 'Spear Thrust does 30% more damage.', on: 0, up: 1.3 }, { name: 'A Second Look', text: 'Falcon\'s Eye also makes the enemy hit 25% softer for a turn.', on: 1, add: { dull: 1 } }, { name: 'It Never Blinks', text: 'The falcon stays on an enemy for a turn longer.', flag: 'blink' }, { name: 'On to the Next', text: 'When a marked enemy falls, the falcon flies on to another one.', flag: 'onward' }, { name: 'Stand Behind Me', text: 'First Light does 30% more damage, and gives everybody a shield.', on: 2, up: 1.3, add: { shield: 16 } }],
    },
    // ---------- the first event, The Last Day: only in Nim's jars while it is on. What they are like is in story/event-1.md ----------
    {
      id: 'lark', name: 'Lark', role: 'Bell Ringer', type: 'star', max: 100, atk: 108, def: 96, color: '#d9a441',
      nope: 'She shakes her head, smiles, and taps the glass. Not this one.',
      bio: "Her voice is so strong that it can break stone, so she never speaks. She talks with her hands, and fights with two bells.",
      skills: [
        { name: 'First Stroke', icon: 'stroke', target: 'enemy', dmg: [12, 19, 32], note: [1, 2, 3] },
        { name: 'Peal', icon: 'peal', target: 'enemies', dmg: [6, 10, 17], note: [1, 1, 2] },
      ],
      ult: { name: 'Every Bell in the City', icon: 'toll', target: 'enemies', dmg: 24, note: 1, ring: 3 },
      passive: { name: 'Still Ringing', key: 'ringing', icon: 'peal', at: [5, 6, 7, 8, 9, 10], text: (v) => 'When your turn ends, every note Lark has left in an enemy rings again, for ' + v + '% of her attack. Then half of them fade away.' },
      bonds: [{ name: 'Good Bronze', text: 'First Stroke leaves one note more.', on: 0, add: { louder: 1 } }, { name: 'Ears Ringing', text: 'Peal also makes every enemy hit 25% softer for a turn.', on: 1, add: { dull: 1 } }, { name: 'Up Before Dawn', text: 'Lark starts every fight with 2 of the 5 charges for her ultimate.', start: 2 }, { name: 'It Goes On', text: 'Only one note fades away every turn, instead of half of them.', flag: 'echoes' }, { name: 'And the Next City', text: 'Every Bell in the City does 30% more damage, and stuns the strongest enemy for a turn.', on: 2, up: 1.3, add: { stunTop: 1 } }],
    },
    {
      id: 'rowan', name: 'Rowan', role: 'Night Gardener', type: 'moon', max: 104, atk: 102, def: 102, color: '#6f9a5b',
      nope: "Not today. Give me a little time.",
      bio: "Plants grow wherever he touches them with his left hand. But his touch can also kill. That is why he keeps away from people.",
      skills: [
        { name: 'Thorn Lash', icon: 'thorn', target: 'enemy', dmg: [10, 16, 27], seed: [12, 20, 33] },
        { name: 'Nightbloom', icon: 'nightbloom', target: 'ally', heal: [15, 24, 38], ripe: 1 },
      ],
      ult: { name: 'Noon', icon: 'noon', target: 'enemies', dmg: 14, seed: 18, bloom: 1, healAll: 16 },
      passive: { name: 'In Full Flower', key: 'flower', icon: 'nightbloom', at: [5, 6, 7, 8, 9, 10], text: (v) => 'When a seed flowers, it also heals everybody in the team for ' + v + "% of Rowan's attack." },
      bonds: [{ name: 'Good Soil', text: 'The seeds from Thorn Lash do 30% more damage.', on: 0, add: { seed: [16, 26, 43] } }, { name: 'Sweet Smell', text: 'At rank 3, Nightbloom heals everybody.', on: 1, add: { healAllFrom: 3 } }, { name: 'Early Spring', text: 'Rowan starts every fight with 2 of the 5 charges for his ultimate.', start: 2 }, { name: 'Deep Roots', text: 'When an enemy falls, the seeds in it go on growing in another one.', flag: 'roots' }, { name: 'The Longest Noon', text: 'Noon is 30% stronger, and gives everybody a shield.', on: 2, up: 1.3, add: { shield: 14 } }],
    },
    {
      id: 'marisol', name: 'Marisol', role: 'Sunset Weaver', type: 'sun', max: 108, atk: 104, def: 100, color: '#c2412e',
      nope: "Not today, darling. Try again.",
      bio: "A dressmaker who sews with the light of the last sunset. She can't see any colours, except for the red of her thread.",
      skills: [
        { name: 'Running Stitch', icon: 'stitch', target: 'enemy', dmg: [13, 21, 35], tie: 2, lone: 1.3 },
        { name: 'Red Curtain', icon: 'curtain', target: 'allies', shield: [8, 13, 21], tug: [5, 8, 13] },
      ],
      ult: { name: 'The Last Evening', icon: 'evening', target: 'enemies', dmg: 30, tie: 3, tug: 12 },
      passive: { name: 'By a Thread', key: 'thread', icon: 'stitch', at: [10, 14, 18, 22, 26, 30], text: (v) => 'Once a fight, when somebody in the team would fall, her thread holds them at ' + v + '% of their health.' },
      bonds: [{ name: 'Double Thread', text: 'Running Stitch ties them together for a turn longer.', on: 0, add: { longer: 1 } }, { name: 'Lined with Silk', text: 'Red Curtain also heals everybody for a third as much.', on: 1, add: { thaw: 0.34 } }, { name: 'Needle Ready', text: 'Marisol starts every fight with 2 of the 5 charges for her ultimate.', start: 2 }, { name: 'Pulled Tight', text: 'Enemies who are tied together feel 60% of it, instead of 40%.', flag: 'tight' }, { name: 'One More Evening', text: 'The Last Evening does 30% more damage, and gives everybody a shield.', on: 2, up: 1.3, add: { shield: 16 } }],
    },
    // ---------- chapter 5 ----------
    {
      id: 'ruan', name: 'Ruan', role: 'Wreck Diver', type: 'moon', max: 94, atk: 104, def: 92, color: '#3fa7b8',
      nope: "You're good, I'll give you that. But I work alone. Try again?",
      bio: "Dives down to sunken ships, and takes what nobody needs any more. He can move water with his hands. He is always joking, except when somebody mentions the night of the flood.",
      skills: [
        { name: 'Light Fingers', icon: 'fingers', target: 'enemy', dmg: [11, 18, 30], swag: [25, 35, 50] },
        { name: 'Under', icon: 'under', target: 'allies', under: [1, 1, 2], dip: [4, 7, 11] },
      ],
      ult: { name: 'The Seventh Wave', icon: 'seventh', target: 'enemies', dmg: 22, erase: true, stunTop: true },
      passive: { name: 'Four Minutes', key: 'minutes', icon: 'under', at: [20, 25, 30, 35, 40, 50], text: (v) => 'Ruan can hold his breath for four minutes. Once in every fight, when he would fall, he comes back up with ' + v + '% of his health.' },
      bonds: [{ name: 'Deep Pockets', text: 'Light Fingers makes his next card 20% stronger still.', on: 0, add: { swag: [45, 55, 70] } }, { name: 'Two at a Time', text: 'Under hides two heroes from rank 2, instead of rank 3.', on: 1, add: { under: [1, 2, 2] } }, { name: 'High Tide', text: 'Ruan starts every fight with 2 of the 5 charges for his ultimate.', start: 2 }, { name: 'Finders Keepers', text: "Light Fingers also takes the enemy's shield.", on: 0, add: { steal: true } }, { name: 'The Eighth Wave', text: 'The Seventh Wave is 30% stronger, and gives everybody a shield.', on: 2, up: 1.3, add: { shield: 14 } }],
    },
  ];
  const ENEMIES = {
    // Chapter 5: the sea. uses: what Ruan does with a card that he has taken, by its rank. grip: how hard you have to hit him before he drops it
    stalker: { name: 'Tide Stalker', type: 'moon', hp: 92, moves: [{ name: 'Bladed Legs', k: 'atk', v: 30 }, { name: 'Under the Surface', k: 'guard', v: 18 }, { name: 'Long Beak', k: 'atk', v: 35 }], lore: 'It hunts in shallow water. It stands completely still until something comes close, and then it is very fast.' },
    wrecker: { name: 'Wrecker', type: 'sun', folk: 1, hp: 98, moves: [{ name: 'Boarding Hook', k: 'atk', v: 32 }, { name: 'Cut the Ropes', k: 'sweep', v: 18 }, { name: 'Sharkskin', k: 'guard', v: 19 }], lore: 'Wreckers come at night, in small boats. They take a ship apart while there are still people living on it.' },
    ruan: { name: 'Ruan', role: 'The Wreck Diver', type: 'moon', hp: 425, boss: true, size: 4.2, yields: 1, picks: 1, grip: 46, half: 'He stops smiling', angryArt: 'ruan', angryType: 'moon', angryText: 'He stops smiling', bow: 'All right, all right. You win.', oops: 'He drops it!', acts: { atk: 'fingers', sweep: 'seventh', mend: 'under', guard: 'under' },
      uses: { atk: [32, 40, 50], sweep: [18, 22, 28], mend: [24, 34, 46], guard: [26, 34, 44] },
      moves: [{ name: 'Light Fingers', k: 'loot' }, { name: 'Undertow', k: 'sweep', v: 19 }, { name: 'Light Fingers', k: 'loot' }, { name: 'Rope and Knife', k: 'atk', v: 34 }],
      enraged: [{ name: 'The Seventh Wave', k: 'sweep', v: 27, film: 'seventh' }, { name: 'Light Fingers', k: 'loot' }, { name: 'Light Fingers', k: 'loot' }, { name: 'Undertow', k: 'sweep', v: 22 }],
      lore: 'The best diver in Saltmercy, and the best thief. He only ever stole from ships without people on them. Until tonight.' },
    // stages 4 to 6. copies: whatever your last card was, it does the same when your turn ends (by the rank of the card)
    murmur: { name: 'Echo', type: 'star', folk: 1, hp: 96, copies: { atk: [20, 27, 36], sweep: [11, 15, 20], mend: [6, 9, 12], guard: [8, 11, 14] }, moves: [{ name: 'Waiting for a Word', k: 'atk', v: 27 }], lore: 'It is made of black sea water. It has no voice of its own, so it uses the voice of somebody you have lost.' },
    saltguard: { name: 'Saltguard', type: 'sun', hp: 112, moves: [{ name: 'Hold the Post', k: 'guard', v: 24 }, { name: 'Salt Blade', k: 'atk', v: 35 }, { name: 'Old Orders', k: 'sweep', v: 16 }], lore: 'The king told them to guard the sea gate, and nobody ever told them to stop. They drowned twenty years ago, and they are still standing there.' },
    vera5: { name: 'Vera', role: 'Your Friend', art: 'vera', type: 'sun', hp: 520, boss: true, size: 3.9, yields: 1, she: 1, tongue: 'vera5', half: 'She is crying', angryArt: 'vera', angryType: 'sun', angryText: 'She is crying', bow: 'Stop. Please. Just stop.', wind: 'Make her stop', oops: 'She can\'t do it.', acts: { atk: 'spear', sweep: 'spear' },
      moves: [{ name: 'The Blunt End', k: 'atk', v: 30 }, { name: 'Send the Falcon', k: 'refuse', v: 0 }, { name: 'Out of My Way', k: 'guard', v: 22 }],
      enraged: [{ name: 'Stay Down!', k: 'atk', v: 52, steady: 42 }, { name: 'Send the Falcon', k: 'refuse', v: 0 }, { name: 'The Blunt End', k: 'atk', v: 34 }],
      lore: 'She is holding her spear the wrong way round, with the blade behind her. She doesn\'t want to hurt Nim. She wants to stop her.' },
    // stages 7 to 10. choir: three notes in one turn are a chord. calls: it calls one of you by name
    choir1: { name: 'High Voice', art: 'chorister', type: 'star', folk: 1, choir: 1, opens: 1, hp: 128, wind: 'Break the note', oops: 'The note breaks!', moves: [{ name: 'The Chord', k: 'note', v: 40, steady: 30 }, { name: 'Shrill', k: 'atk', v: 33 }], lore: 'The highest of the three voices. It can hold a note for a year.' },
    choir2: { name: 'Middle Voice', art: 'chorister2', type: 'moon', folk: 1, choir: 1, opens: 1, hp: 140, wind: 'Break the note', oops: 'The note breaks!', moves: [{ name: 'The Chord', k: 'note', v: 40, steady: 30 }, { name: 'Hum', k: 'mend', v: 14 }], lore: 'The middle voice. Nobody ever notices it, until it is missing.' },
    choir3: { name: 'Low Voice', art: 'chorister3', type: 'sun', folk: 1, choir: 1, opens: 1, hp: 156, wind: 'Break the note', oops: 'The note breaks!', moves: [{ name: 'The Chord', k: 'note', v: 40, steady: 30 }, { name: 'Undertone', k: 'sweep', v: 17 }], lore: 'The lowest of the three voices. You do not hear it. You feel it in your teeth.' },
    listener: { name: 'The Listener', role: 'The Loneliest Thing in the Sea', type: 'moon', hp: 530, boss: true, size: 5.6, yields: 1, folk: 1, calls: 1, wind: 'Get away from it', oops: 'It lets go!', half: 'It stops pretending', angryArt: 'listener', angryType: 'moon', angryText: 'It stops pretending', bow: 'Please... do not go.', acts: { atk: 'call9', sweep: 'cry9', mend: 'beg9', guard: 'beg9' },
      moves: [{ name: 'A Familiar Voice', k: 'atk', v: 36 }, { name: 'Everybody at Once', k: 'sweep', v: 21 }, { name: 'Good Night, Love', k: 'guard', v: 28 }],
      enraged: [{ name: 'Stay With Me', k: 'sweep', v: 34, steady: 60, film: 'cry9' }, { name: 'Do Not Go', k: 'atk', v: 42 }, { name: 'Please', k: 'mend', v: 34 }],
      lore: 'It was alone in the dark for longer than there have been people. Then a piece of the sun fell down beside it, and it heard somebody call a name. It only wanted them to go on talking.' },
    // Chapter 4: the Flats
    // the top of the tower. mirror: every card that hits it throws the light over to the other side. seen: the same card twice in a turn does nothing to him. wings: how hard the falcon hits, once Vera has put her spear down
    mirror: { name: 'Looking Glass', type: 'moon', hp: 84, folk: 1, mirror: 1, moves: [{ name: 'Long Fingers', k: 'atk', v: 26 }, { name: 'Turn Away', k: 'guard', v: 15 }, { name: 'Come Closer', k: 'atk', v: 30 }], lore: 'It has watched the same street for twenty years. Lately somebody in there has started to look back.' },
    winder: { name: 'The Winder', type: 'star', hp: 120, folk: 1, opens: 1, moves: [{ name: 'Let It Down', k: 'atk', v: 24, hunt: 1, dim: 2 }, { name: 'The Crank', k: 'atk', v: 40 }, { name: 'Wind Up', k: 'guard', v: 18 }], lore: 'It has turned the same wheel for three hundred years. Nobody ever told it what the wheel was for.' },
    commander: { name: 'Commander Rook', role: 'The Old Soldier', type: 'moon', hp: 430, boss: true, size: 5.3, yields: 1, seen: 1, perch: 'crow', wings: 9, half: 'Vera has one more question', angryArt: 'commander', angryType: 'star', angryText: 'He has stopped holding back', bow: 'Where did you get those?', acts: { atk: 'lance', sweep: 'windows', mark: 'sendcrow' },
      moves: [{ name: 'Go and Look', k: 'mark' }, { name: 'The Long Spear', k: 'atk', v: 33, dives: 1.7 }, { name: 'Every Window', k: 'sweep', v: 19 }, { name: 'Stand Your Ground', k: 'guard', v: 32 }],
      enraged: [{ name: 'Every Window', k: 'sweep', v: 25 }, { name: 'I Taught Her That', k: 'atk', v: 48, steady: 52 }, { name: 'Go and Look', k: 'mark' }, { name: 'The Long Spear', k: 'atk', v: 40, dives: 1.7 }],
      lore: 'Twenty years, and not one night off. He will tell you that it is for the good of the city. He has stopped saying it out loud when he is alone.' },
    // Underlamp, at the foot of the tower. lids: it is either open or shut. folds: it gets up again, once, if somebody helps
    padlock: { name: 'Gaoler', type: 'star', hp: 80, folk: 1, moves: [{ name: 'Shackle', k: 'atk', v: 29 }, { name: 'Bar the Door', k: 'guard', v: 17 }, { name: 'Drag Down', k: 'atk', v: 33 }], lore: 'He locked his own mask the day he was given the post, and handed in the key. It was the only way to be sure of himself.' },
    latch: { name: 'Mr Latch', role: 'Keeper of the Keys', type: 'moon', hp: 395, boss: true, size: 4.2, yields: 1, locks: 1, half: 'Somebody has moved his keys', angryArt: 'latch', angryType: 'moon', angryText: 'He starts again from one', bow: 'They are open. They are all OPEN.', acts: { atk: 'greatkey', sweep: 'rollcall' },
      moves: [{ name: 'The Great Key', k: 'atk', v: 34, per: 9 }, { name: 'Behind Bars', k: 'guard', v: 32 }, { name: 'Roll Call', k: 'sweep', v: 17, per: 4 }],
      enraged: [{ name: 'Roll Call', k: 'sweep', v: 20, per: 4 }, { name: 'The Great Key', k: 'atk', v: 40, per: 9 }, { name: 'Behind Bars', k: 'guard', v: 34 }],
      lore: 'He counts them every hour. He has never lost one, and he has never slept well. An open door makes him feel ill.' },
    shutter: { name: 'Lurker', type: 'moon', hp: 96, lids: 1, moves: [{ name: 'Out of the Dark', k: 'atk', v: 36 }, { name: 'Close the Doors', k: 'shut' }], lore: 'When the people of a house are taken away, something else moves in. It wears the doors.' },
    rook: { name: 'Iron Raven', type: 'star', hp: 72, moves: [{ name: 'Iron Beak', k: 'atk', v: 25 }, { name: 'Shriek', k: 'sweep', v: 14 }, { name: 'Dive', k: 'atk', v: 31 }, { name: 'Steel Feathers', k: 'guard', v: 15 }], lore: 'The Commander had them made when the real ravens stopped coming back to him. These always come back.' },
    catcher: { name: 'Fowler', type: 'moon', hp: 92, opens: 1, wind: 'Spoil the throw', moves: [{ name: 'Barbed Net', k: 'net', steady: 30 }, { name: 'The Long Hook', k: 'atk', v: 28 }, { name: 'Under the Cloak', k: 'guard', v: 17 }], lore: 'Every feather in his cloak had a name once. He brings them back to the tower, and he has never said in what condition.' },
    starch: { name: 'Oathbound', type: 'sun', hp: 62, folk: 1, folds: 1, moves: [{ name: 'Old Sabre', k: 'atk', v: 25 }, { name: 'Hold the Line', k: 'guard', v: 15 }, { name: 'Last Order', k: 'atk', v: 28 }], lore: 'He swore to guard the tower until somebody relieved him. That was a hundred years ago, and nobody has come.' },
    mangle: { name: 'The Scald', type: 'star', hp: 196, elite: true, minion: 'starch', call: 'GET UP.', wind: 'Break the swing', moves: [{ name: 'Both Hooks', k: 'atk', v: 50, steady: 40 }, { name: 'On Your Feet', k: 'summon' }, { name: 'Boiling Steam', k: 'sweep', v: 19 }], lore: 'He minded the boiling vats under the tower, until the day he fell in. The Commander would not let him die. He needed the sheets.' },
    peeper: { name: 'Watcher', type: 'star', hp: 66, moves: [{ name: 'Stare', k: 'atk', v: 24 }, { name: 'Look Through You', k: 'atk', v: 29 }, { name: 'Fold the Wings', k: 'guard', v: 14 }], lore: 'A moth that flew too near to the great lamp, and did not burn. Whatever it sees now, the tower sees.' },
    watch: { name: 'Night Watchman', type: 'sun', folk: 1, hp: 94, moves: [{ name: 'Halberd', k: 'atk', v: 28 }, { name: 'Close the Visor', k: 'guard', v: 18 }, { name: 'Lantern in the Eyes', k: 'sweep', v: 17 }], lore: 'He used to know everybody in this street by name. He has been ordered not to.' },
    whistler: { name: 'Hornblower', type: 'moon', folk: 1, hp: 76, opens: 1, minion: 'watch', call: 'The horn!', moves: [{ name: 'Sound the Horn', k: 'summon' }, { name: 'Thorn Whip', k: 'atk', v: 26 }], lore: 'One long note, and every door in the street has to open. Two, and the watch comes for whoever is behind it.' },
    vera: { name: 'Vera', role: 'Captain of the Watch', type: 'sun', hp: 420, boss: true, size: 3.9, yields: 1, she: 1, perch: 1, half: 'She takes her cape off her arm', angryArt: 'vera', angryType: 'sun', angryText: 'She has stopped being careful', bow: 'That... has not happened before.', acts: { atk: 'spear', sweep: 'dawnbird', mark: 'falcon' },
      moves: [{ name: 'Go On, Then', k: 'mark' }, { name: 'Spear Thrust', k: 'atk', v: 34, dives: 1.8 }, { name: 'By the Book', k: 'guard', v: 34 }, { name: 'Half Turn', k: 'sweep', v: 20 }],
      enraged: [{ name: 'First Light', k: 'sweep', v: 30, film: 'dawnbird' }, { name: 'Go On, Then', k: 'mark' }, { name: 'Spear Thrust', k: 'atk', v: 40, dives: 1.8 }],
      lore: 'She waited for you to finish your sandwiches. She has never lost, and she has never been late, and she would like to know why it is always morning when she arrives.' },
    coat: { name: 'Frost Wraith', type: 'moon', hp: 86, moves: [{ name: 'Ice Claws', k: 'atk', v: 27 }, { name: 'Deep Cold', k: 'guard', v: 18 }, { name: 'Embrace', k: 'atk', v: 24, chill: 1 }], lore: 'Somebody froze to death on this road, and never noticed. All it wants is to be warm. It will take that from you.' },
    post: { name: 'The Last Postman', type: 'star', hp: 104, elite: true, moves: [{ name: 'Every Door', k: 'sweep', v: 19 }, { name: 'Return to Sender', k: 'fray', v: 1 }, { name: 'What You Owe', k: 'atk', v: 34 }], lore: 'He went out with the letters on the first night of the long winter, and he is still on his round. He knocks. Nobody should open.' },
    draught: { name: 'Gale Wraith', type: 'star', hp: 72, moves: [{ name: 'Snatch the Flame', k: 'atk', v: 21, hunt: 1 }, { name: 'Howl', k: 'atk', v: 36 }, { name: 'Blow It Out', k: 'atk', v: 22, hunt: 1, dim: 2 }], lore: 'The wind was alone up here for so long that it grew a mouth. It has not had anything warm in it for twenty years.' },
    drift: { name: 'The Drift', type: 'moon', hp: 300, boss: true, size: 4.1, yields: 1, crust: 3, half: 'It cracks from top to bottom', angryArt: 'drift2', angryType: 'moon', angryText: 'It cracks from top to bottom', bow: 'Where...',
      moves: [{ name: 'Both Fists', k: 'atk', v: 40 }, { name: 'Avalanche', k: 'sweep', v: 26 }, { name: 'Gather the Snow', k: 'crust', v: 2 }, { name: 'Buried', k: 'atk', v: 38, chill: 1 }],
      enraged: [{ name: 'Avalanche', k: 'sweep', v: 31 }, { name: 'Buried', k: 'atk', v: 46, chill: 1 }, { name: 'Gather the Snow', k: 'crust', v: 1 }, { name: 'Both Fists', k: 'atk', v: 49 }],
      lore: 'Twenty years of snow, a front door, a signpost, and half a sledge. It has been looking for something for so long that it has forgotten what it looks like.' },
    drift2: { name: 'The Drift', type: 'moon', hp: 1, moves: [], lore: '' },
    // The people who asked her to make it stop hurting. guard: in the village, after the fires. usher: on the road, where they have time to be polite
    guard: { name: 'Glass Guard', type: 'star', hp: 98, folk: 1, moves: [{ name: 'Put It Out', k: 'atk', v: 22, hunt: 1, dim: 3 }, { name: 'So Sorry', k: 'atk', v: 34 }, { name: 'Put It Out', k: 'atk', v: 22, hunt: 1, dim: 2 }, { name: 'Stand Fast', k: 'guard', v: 24 }], lore: 'It has put out every fire in this valley, and begged pardon each time. Behind the mask there is somebody who used to live here.' },
    usher: { name: 'Road Guard', art: 'guard', type: 'moon', hp: 78, folk: 1, manners: 1, moves: [{ name: 'So Sorry', k: 'atk', v: 32 }, { name: 'Cold Steel', k: 'atk', v: 25, chill: 1 }, { name: 'Stand Fast', k: 'guard', v: 15 }], lore: 'It turns the first blow aside, every time, without seeming to look. Somebody trained for years to do that. It does not remember who.' },
    lancer: { name: 'Frost Lancer', type: 'star', hp: 100, folk: 1, wind: 'Knock it aside', moves: [{ name: 'Lower the Lance', k: 'atk', v: 58, steady: 34 }, { name: 'Shield Up', k: 'guard', v: 26 }, { name: 'Run Them Through', k: 'sweep', v: 19 }], lore: 'It looks at one person at a time, in a straight line, for as long as it takes.' },
    cat: { name: 'Ash Lynx', type: 'moon', hp: 82, moves: [{ name: 'Cold Claws', k: 'atk', v: 29 }, { name: 'Smother', k: 'snuff' }, { name: 'Pounce', k: 'atk', v: 34 }, { name: 'Crouch', k: 'guard', v: 18 }], lore: 'Every cold hearth has one. It lies down in the ashes while they are still warm, and that is the last of the fire.' },
    // What the glass on the stairs shows: everybody, without the hurting part. acts: they still move like the real ones
    gsoot: { name: 'Glass Soot', role: 'Reflection', type: 'moon', hp: 80, folk: 1, acts: { atk: 'pounce' }, moves: [{ name: 'Sit Nicely', k: 'guard', v: 16 }, { name: 'Pounce, Politely', k: 'atk', v: 30 }, { name: 'Not Afraid', k: 'atk', v: 34 }], lore: 'It is not scared of anything. It has not got anybody to be scared for.' },
    gtess: { name: 'Glass Tess', role: 'Reflection', type: 'star', hp: 88, folk: 1, acts: { atk: 'bolt', sweep: 'storm' }, moves: [{ name: 'Rather Not', k: 'sweep', v: 17 }, { name: 'Indoor Voice', k: 'fray', v: 1 }, { name: 'Quite Safe', k: 'atk', v: 33 }], lore: 'It has never once shouted. It has never once been hit by lightning, either.' },
    gneve: { name: 'Glass Neve', role: 'Reflection', type: 'moon', hp: 96, folk: 1, acts: { atk: 'skate', guard: 'fort' }, moves: [{ name: 'On Time', k: 'atk', v: 31, chill: 1 }, { name: 'Keep Out', k: 'guard', v: 22 }, { name: 'Early Train', k: 'atk', v: 35 }], lore: 'It took the early train, and never thought about it again.' },
    gbram: { name: 'Glass Bram', role: 'Reflection', type: 'sun', hp: 104, folk: 1, acts: { atk: 'iron', mend: 'warm' }, moves: [{ name: 'Never Mind', k: 'atk', v: 35 }, { name: 'Clean Hands', k: 'mend', v: 26 }, { name: 'Let It Go Out', k: 'atk', v: 38 }], lore: 'It let the fire go out when it was nine, and went to bed.' },
    gnim: { name: 'Glass Nim', role: 'Reflection', type: 'sun', hp: 178, elite: true, folk: 1, acts: { atk: 'needle', sweep: 'jar' }, moves: [{ name: 'Nothing Taken', k: 'atk', v: 40 }, { name: 'Nothing for Sale', k: 'sweep', v: 21 }, { name: 'All Put Away', k: 'fray', v: 1 }, { name: 'Nobody Home', k: 'guard', v: 26 }], lore: 'It has very clean hands. There is nothing round its neck.' },
    queen: { name: 'The Cold Queen', role: 'Boss', type: 'moon', hp: 330, boss: true, size: 4.1, yields: 1, she: 1, hearths: 'hearths', half: 'What is in her crown wakes up', angryArt: 'queen', angryType: 'moon', angryText: 'The ice grows back', bow: 'Oh. It is... warm.', acts: { atk: 'rose', sweep: 'winter', numb: 'kind' },
      moves: [{ name: 'There, There', k: 'numb', v: 30 }, { name: 'A Rose for You', k: 'atk', v: 44 }, { name: 'Hush, Now', k: 'sweep', v: 27, chill: 1 }, { name: 'Her Veil', k: 'guard', v: 32 }],
      enraged: [{ name: 'Put Them Out', k: 'atk', v: 30, hunt: 1, dim: 3 }, { name: 'There, There', k: 'numb', v: 30 }, { name: 'Hush, Now', k: 'sweep', v: 27, chill: 1 }, { name: 'Put Them Out', k: 'atk', v: 30, hunt: 1, dim: 4 }, { name: 'A Rose for You', k: 'atk', v: 46 }],
      lore: 'She could not make it warm. So she made it not matter. She has been very kind to everybody, and there is hardly anybody left.' },
    iva: { name: 'Iva', role: 'Glass Dancer', type: 'moon', cross: ['moon', 'star'], hp: 380, boss: true, size: 3.9, yields: 1, she: 1, half: 'Something in her arm gives way', angryArt: 'iva', angryType: 'moon', angryText: 'Something in her arm gives way', bow: 'That was... a figure of eight.', oops: 'Nothing left to throw', acts: { atk: 'edge', sweep: 'shards', guard: 'glass' },
      moves: [{ name: 'Ring of Glass', k: 'sweep', v: 7, shards: 6 }, { name: 'Outside Edge', k: 'atk', v: 42, chill: 1 }, { name: 'Wall of Glass', k: 'guard', v: 34 }, { name: 'Inside Edge', k: 'atk', v: 46 }],
      enraged: [{ name: 'Ring of Glass', k: 'sweep', v: 7, shards: 8 }, { name: 'Outside Edge', k: 'atk', v: 50, chill: 1 }, { name: 'Ring of Glass', k: 'sweep', v: 8, shards: 6 }, { name: 'Inside Edge', k: 'atk', v: 54 }],
      lore: 'She and Neve learned to skate on the same lake. Something hurt so much that she asked for it to be taken away, and it was, with everything it was joined to.' },
    bram: { name: 'Bram', type: 'sun', hp: 262, boss: true, size: 4.0, yields: 1, half: 'He stops saying sorry', angryArt: 'bram', angryType: 'sun', angryText: 'He stops saying sorry', bow: 'All right. All right. Sorry.', acts: { atk: 'iron', sweep: 'iron', mend: 'warm' }, wind: 'Keep him off the fire',
      moves: [{ name: 'Hot Iron', k: 'atk', v: 38 }, { name: 'Mind the Floor', k: 'sweep', v: 27 }, { name: 'Warm Hands', k: 'mend', v: 34, steady: 44 }, { name: 'Hot Iron', k: 'atk', v: 42 }],
      enraged: [{ name: 'The Last Fire', k: 'mend', v: 62, steady: 60, film: 'hearth' }, { name: 'Hot Iron', k: 'atk', v: 46 }, { name: 'Mind the Floor', k: 'sweep', v: 32 }, { name: 'Hot Iron', k: 'atk', v: 46 }, { name: 'Warm Hands', k: 'mend', v: 36, steady: 52 }],
      lore: 'He has kept one fire going for twenty years, all by himself. He thinks you have come to take it. Everybody else did.' },
    fib: { name: 'Nightfox', type: 'sun', hp: 60, moves: [{ name: 'Nip', k: 'atk', v: 22 }, { name: 'Dark Coat', k: 'guard', v: 16 }, { name: 'Pounce', k: 'atk', v: 27 }], lore: 'A fox made of shadow. It hunts anything that shines.' },
    hush: { name: 'Hushwing', type: 'star', hp: 74, moves: [{ name: 'Swoop', k: 'atk', v: 24 }, { name: 'Blow Out', k: 'fray', v: 1 }, { name: 'Talons', k: 'atk', v: 29 }], lore: 'It makes no sound at all. You only notice when the lights go out.' },
    lamp2: { name: 'The Lamplighter', type: 'sun', hp: 1, moves: [], lore: '' },
    cold: { name: 'Coldwick', type: 'moon', hp: 62, moves: [{ name: 'Snuff', k: 'atk', v: 25 }, { name: 'Stiff Bow', k: 'guard', v: 18 }, { name: 'Cold Flame', k: 'sweep', v: 15 }], lore: 'One of the Lamplighter\'s servants. He sold his own warmth, a little at a time, until this was what was left.' },
    bail: { name: 'The Bailiff', type: 'star', hp: 200, elite: true, moves: [{ name: 'Collect', k: 'atk', v: 34 }, { name: 'Lock Up', k: 'guard', v: 36 }, { name: 'Final Notice', k: 'atk', v: 44 }, { name: 'Rattle', k: 'sweep', v: 20 }], lore: 'He comes when you cannot pay. He has a key for everybody.' },
    lamp: { name: 'The Lamplighter', type: 'star', hp: 420, boss: true, size: 3.8, minion: 'cold', call: 'Boys!', half: 'Half a bottle left', angryArt: 'lamp2', angryType: 'sun', angryText: 'He drinks the sunlight',
      moves: [{ name: 'Lamp-Pole', k: 'atk', v: 48 }, { name: 'Boys!', k: 'summon' }, { name: 'Gaslight', k: 'sweep', v: 30 }, { name: 'Tip of the Hat', k: 'guard', v: 40 }, { name: 'Lights Out', k: 'fray', v: 2 }],
      enraged: [{ name: 'Wildfire', k: 'sweep', v: 37 }, { name: 'Paid in Full', k: 'atk', v: 62 }, { name: 'Lights Out', k: 'fray', v: 2 }, { name: 'Boys!', k: 'summon' }],
      lore: 'He sold light to a city that had none, and wrote down everyone who could not pay. He has never once been in the dark.' },
    mutt: { name: 'Mutterling', type: 'moon', hp: 78, opens: 1, moves: [{ name: 'Say It Back', k: 'atk', v: 15, echo: 0.4 }, { name: 'Bark', k: 'guard', v: 20 }, { name: 'Say It Back', k: 'atk', v: 18, echo: 0.4 }, { name: 'Gossip', k: 'sweep', v: 14 }], lore: 'An old root that has listened for too long. It repeats everything, and it is never quite polite.' },
    twig: { name: 'Thornfox', type: 'star', hp: 58, moves: [{ name: 'Thorns', k: 'atk', v: 21 }, { name: 'Stand Guard', k: 'guard', v: 16 }, { name: 'Tear', k: 'atk', v: 26 }], lore: 'Briars, and the skull of something old. Smudge built them so that the den would not be empty, and gave every one of them a name.' },
    smudge: { name: 'King Smudge', type: 'sun', hp: 188, elite: true, crown: 28, yields: 1, minion: 'twig', call: 'GUARDS!',
      moves: [{ name: 'Royal Decree', k: 'ban' }, { name: 'Royal Pounce', k: 'atk', v: 42 }, { name: 'Crown On', k: 'guard', v: 28 }, { name: 'Royal Decree', k: 'ban' }, { name: 'Guards!', k: 'summon' }, { name: 'Crown On', k: 'guard', v: 28 }],
      lore: 'King of an empty den. The crown is home-made. It is best not to say so.' },
    hound: { name: 'Lamp Hound', type: 'star', hp: 66, bursts: 15, moves: [{ name: 'Run Down', k: 'atk', v: 27 }, { name: 'Ice Coat', k: 'guard', v: 17 }, { name: 'Cold Jaws', k: 'atk', v: 33 }], lore: 'Cut out of a frozen river, with a stolen spark shut inside. Break the ice, and the spark goes for whoever is nearest.' },
    hunt: { name: 'The Huntmaster', type: 'moon', hp: 385, boss: true, size: 3.8, minion: 'hound', call: 'Fetch.', half: 'The lamp cracks', angryArt: 'hunt2', angryType: 'star', angryText: 'The lightning wakes up',
      moves: [{ name: 'Take Aim', k: 'mark' }, { name: 'No Escape', k: 'atk', v: 72, aimed: 1, steady: 44 }, { name: 'The Horn', k: 'summon' }, { name: 'White Light', k: 'sweep', v: 32 }, { name: 'Silver Buttons', k: 'guard', v: 34 }],
      enraged: [{ name: 'Take Aim', k: 'mark' }, { name: 'No Escape', k: 'atk', v: 84, aimed: 1, steady: 52 }, { name: 'White Light', k: 'sweep', v: 39 }, { name: 'The Horn', k: 'summon' }],
      lore: "The king's hunter. He has never raised his voice, never been late, and never once been sorry." },
    hunt2: { name: 'The Huntmaster', type: 'star', hp: 1, moves: [], lore: '' },
    // Two heroes you have to beat before you can hope to win them over. acts: which of their own moves they use. film: the ultimate, over the whole screen.
    tess: { name: 'Tess', type: 'star', hp: 460, boss: true, size: 3.9, yields: 1, she: 1, half: 'She is having a wonderful time', angryArt: 'tess', angryType: 'star', angryText: 'Fully charged', bow: 'HA! Again! Do it AGAIN!', acts: { atk: 'bolt', sweep: 'storm' }, wind: 'Knock it out of her',
      moves: [{ name: 'Live Wire', k: 'atk', v: 45 }, { name: 'Goggles Down', k: 'guard', v: 30 }, { name: 'Thunderhead', k: 'sweep', v: 47, steady: 60, film: 'thunder' }, { name: 'Bottled Storm', k: 'sweep', v: 26 }],
      enraged: [{ name: 'Bottled Storm', k: 'sweep', v: 29 }, { name: 'Thunderhead', k: 'sweep', v: 52, steady: 68, film: 'thunder' }, { name: 'Live Wire', k: 'atk', v: 53 }],
      lore: 'She has been hit by lightning four times. She is hoping for five, and she thinks it is on your wrist.' },
    neve: { name: 'Neve', type: 'moon', hp: 500, boss: true, size: 3.9, yields: 1, she: 1, half: 'She takes off one glove', angryArt: 'neve', angryType: 'moon', angryText: 'She takes off one glove', bow: 'Good. I was getting warm.', acts: { atk: 'skate', guard: 'fort' },
      moves: [{ name: 'Figure of Eight', k: 'atk', v: 43, chill: 1 }, { name: 'Snow Fort', k: 'guard', v: 38 }, { name: 'Black Ice', k: 'sweep', v: 27 }, { name: 'Figure of Eight', k: 'atk', v: 48, chill: 1 }],
      enraged: [{ name: 'Whiteout', k: 'sweep', v: 37, chill: 1, film: 'whiteout' }, { name: 'Figure of Eight', k: 'atk', v: 53, chill: 1 }, { name: 'Snow Fort', k: 'guard', v: 42 }],
      lore: 'Somebody is cutting up her river. She has followed the saw marks for a year, and she has stopped asking nicely.' },
    cub: { name: 'Pack Cub', art: 'fib', type: 'moon', hp: 54, moves: [{ name: 'Stand in Front', k: 'guard', v: 15 }, { name: 'Little Teeth', k: 'atk', v: 24 }, { name: 'Tumble', k: 'atk', v: 28 }], lore: 'Smaller than it thinks it is. When it has had enough, it goes and sits down.' },
    dusk: { name: 'Mother Dusk', type: 'moon', hp: 470, boss: true, size: 3.7, yields: 1, packed: 1, piece: 6, minion: 'cub', call: 'Behind me.', half: 'The sun breaks out', angryArt: 'dusk2', angryType: 'sun', angryText: 'She cannot hold it in', bow: 'Enough.',
      moves: [{ name: 'Long Shadow', k: 'sweep', v: 24 }, { name: 'Gather Round', k: 'summon' }, { name: 'Old Teeth', k: 'atk', v: 52 }, { name: 'Nightfall', k: 'fray', v: 2 }, { name: 'Curl Up', k: 'guard', v: 38 }],
      enraged: [{ name: 'Too Bright', k: 'sweep', v: 32, self: 34 }, { name: 'Burning Teeth', k: 'atk', v: 70 }, { name: 'Too Bright', k: 'sweep', v: 32, self: 34 }, { name: 'Nightfall', k: 'fray', v: 2 }],
      lore: 'Older than the city. She swallowed a piece of the sun, and it has been burning her for twenty years. She has never told the cubs.' },
    dusk2: { name: 'Mother Dusk', type: 'sun', hp: 1, moves: [], lore: '' },
    thin: { name: 'Faded Fox', type: 'sun', hp: 62, moves: [{ name: 'After the Light', k: 'atk', v: 22, hunt: 1 }, { name: 'Cold Teeth', k: 'atk', v: 27 }, { name: 'Hungry', k: 'atk', v: 24, hunt: 1, dim: 2 }], lore: 'It used to be a Nightfox. There is almost nothing left of it but the eyes, and they are looking for a light.' },
    whopper: { name: 'Gloomhorn', type: 'star', hp: 215, elite: true, moves: [{ name: 'Dark Coat', k: 'guard', v: 34 }, { name: 'Gore', k: 'atk', v: 38, dim: 2 }, { name: 'Stampede', k: 'sweep', v: 26 }, { name: 'Gore', k: 'atk', v: 42, dim: 2 }], lore: 'It has eaten every lamp in the street, and it is still hungry.' },
  };
  // Somebody to look after. Every enemy that reaches the stag puts out a light; Night Light puts some back; all twelve together hurt every enemy.
  // it, a, all, shines, last: how it is talked about. burns: what it loses every turn. fuel: what it gets for every enemy that falls
  // goal: the fight is won when all of them are lit. kindle: how many a warm card lights, by rank, and with an ultimate
  // chip: how many every hit on her lights. art: the picture it shares
  // holds: a shield keeps it up as well as anything warm does. grip: what it gets back when the last wave comes, because somebody has taken hold of it
  const WARDS = { biglamp: { name: 'The Great Lamp', it: 'the lamp', a: 'chain', holds: 1, grip: 3, all: 'Every chain is holding', shines: 'Let it GO!', last: 'The last chain', lights: 8, max: 12, after: 5, blaze: 24, burns: 1, fuel: 2, lore: 'Four tons of iron and glass, and a piece of the sun. For twenty years it has looked for one person, every single night.' }, hearths: { name: 'The Village', art: 'roofs', it: 'the village', a: 'chimney', goal: 1, chip: 1, all: 'Thirty chimneys', shines: 'Out of one ember', last: 'The last chimney', lights: 4, max: 30, after: 30, blaze: 0, fuel: 0, kindle: [2, 3, 5, 6], lore: 'One ember, carried up a hill in two hands. From up here you can see every house in the valley.' }, roofs: { name: 'The Village', it: 'the village', a: 'chimney', goal: 1, all: 'Thirty chimneys', shines: 'Every fire is lit', last: 'The last chimney', lights: 6, max: 30, after: 30, blaze: 0, fuel: 2, kindle: [1, 2, 4, 5], lore: 'Thirty houses, thirty hearths, and somebody in every one of them who stopped in the middle of a sentence.' },
    sled: { name: 'The Last Fire', it: 'the fire', a: 'flame', all: 'It has never been this big', shines: 'The fire roars', last: 'The last ember', lights: 7, max: 12, after: 6, blaze: 22, burns: 1, fuel: 2, lore: 'All the warmth there is in the north, in a pot with a lid. The lid is off. It has not been outside for twenty years either.' },
    stag: { name: 'The Old Stag', it: 'the stag', a: 'light', all: 'Every antler is lit', shines: 'The stag shines', last: 'The last light', lights: 5, max: 12, after: 7, blaze: 30, lore: 'Older than the pond. It had a light on every antler once, and the whole wood could find its way home by them.' } };
  g.DATA = { ...old, TYPES, HEROES, ENEMIES, WARDS, HAND_MIN: 5, START: [0] }; const D = g.DATA;
  // ---------- gear: six sockets, sets of two and of four, and five things a piece can be good for ----------
  D.STATS = { atk: { name: 'Attack', icon: 'sword', text: 'How hard they hit.' }, max: { name: 'Health', icon: 'heart', text: 'How much they can take.' }, def: { name: 'Defence', icon: 'wall', text: 'How much of it they feel.' }, luck: { name: 'Luck', icon: 'star', text: 'The chance that a hit does 60% more.' }, spirit: { name: 'Spirit', icon: 'light', text: 'How strong their healing and their shields are.' } };
  // stats: what the piece itself can be for. The first three only ever do one thing; gloves, boots and hats are worth looking for
  D.SLOTS = [
    { id: 'weapon', name: 'Weapon', noun: 'Blade', icon: 'sword', stats: ['atk'] }, { id: 'armour', name: 'Coat', noun: 'Coat', icon: 'coat', stats: ['max'] }, { id: 'charm', name: 'Charm', noun: 'Charm', icon: 'ring', stats: ['def'] },
    { id: 'gloves', name: 'Gloves', noun: 'Gloves', icon: 'glove', stats: ['atk', 'luck', 'spirit'] }, { id: 'boots', name: 'Boots', noun: 'Boots', icon: 'boot', stats: ['max', 'def', 'luck'] }, { id: 'hat', name: 'Hat', noun: 'Hat', icon: 'hat', stats: ['atk', 'max', 'def', 'spirit'] },
  ].map((x) => ({ ...x, stat: x.stats[0], label: { atk: 'attack', max: 'health', def: 'defence' }[x.stats[0]] }));
  D.RARITY = [{ name: 'Plain', base: 5, step: 0.6 }, { name: 'Fine', base: 8, step: 0.9 }, { name: 'Rare', base: 12, step: 1.2 }, { name: 'Royal', base: 16, step: 1.5 }];
  D.EXTRA = { atk: [3, 5], max: [3, 5], def: [3, 6], luck: [2, 4], spirit: [3, 6] }; // the extras: from, to. Every third plus makes one of them grow by as much again
  // n: how many pieces. stat: what the wearer gets. Sets of two can be worn twice or three times over
  D.SETS = {
    whet: { n: 2, name: 'Whetstone', icon: 'sword', stat: { atk: 12 }, text: 'Attack +12%.' }, quilt: { n: 2, name: 'Quilted', icon: 'heart', stat: { max: 12 }, text: 'Health +12%, and a small shield at the start of every fight.' }, cobble: { n: 2, name: 'Cobblestone', icon: 'wall', stat: { def: 15 }, text: 'Defence +15%.' }, eye: { n: 2, name: 'Sharp Eye', icon: 'star', stat: { luck: 12 }, text: 'Luck +12%.' }, kind: { n: 2, name: 'Kind Hands', icon: 'light', stat: { spirit: 15 }, text: 'Spirit +15%.' },
    bobbin: { n: 2, name: 'Head Start', icon: 'burst', text: 'The wearer starts every fight with 1 ultimate charge.' }, thorn: { n: 2, name: 'Briar', icon: 'spikes', text: 'Whoever hits the wearer is hurt as well.' }, loose: { n: 2, name: 'Loose Thread', icon: 'needle', text: 'The first card you move every turn costs no action.' }, wick: { n: 2, name: 'Lamp Wick', icon: 'flame', text: 'In the dark, every enemy starts out lit.' },
    gold: { n: 4, name: 'Gold Thread', icon: 'crown', text: "The wearer's rank 3 cards are 40% stronger." }, oil: { n: 4, name: 'Lamp Oil', icon: 'jar', text: "The wearer's cards that hit everybody deal 35% more." }, leech: { n: 4, name: 'Second Helping', icon: 'warm', text: 'The wearer is healed for a quarter of the damage they deal.' }, encore: { n: 4, name: 'Encore', icon: 'echo', text: "One in five of the wearer's cards costs no action." }, knock: { n: 4, name: 'Door Knocker', icon: 'stun', text: 'Every hit of theirs has a 15% chance to stun an enemy for a turn. 5% if it is a boss.' },
    soup: { n: 4, name: 'Hot Soup', icon: 'hearth', text: 'At the start of every turn, the wearer gets 7% of their health back.' }, candle: { n: 4, name: 'Last Candle', icon: 'dawn', text: 'Once in every fight, the wearer does not fall, but gets up again with 30% health.' }, pick: { n: 4, name: 'Skeleton Key', icon: 'lock', text: "The wearer's attacks go straight through shields." }, umbrella: { n: 4, name: 'Big Umbrella', icon: 'fort', text: 'The wearer takes a fifth of every hit that is meant for somebody else.' }, dye: { n: 4, name: 'Stained Glass', icon: 'edge', text: "The wearer's splinters are 60% stronger." },
    pockets: { n: 4, name: 'Deep Pockets', icon: 'bag', text: 'You hold 1 more card.' }, knot: { n: 4, name: 'Double Knot', icon: 'ring', text: 'Every time two cards merge, a random enemy is hurt.' }, mono: { n: 4, name: 'One Good Coat', icon: 'coat', text: 'Three in a row by the wearer gives you 1 action back, once a turn.' }, motley: { n: 4, name: 'Motley', icon: 'motley', text: 'Three different heroes in one turn give everybody 1 ultimate charge.' },
  };
})(typeof window !== 'undefined' ? window : globalThis);
