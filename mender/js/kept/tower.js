// THE UNFINISHED TOWER: fifty floors, in ten lots of five. The fifth of every lot is a boss, and pays sunstones.
// It remembers whoever has climbed it, and puts them in your way: that is why people turn up in it who ought to be somewhere else.
(function (g) {
  const S = g.STORY;
  S.GEM = 1; // there are sunstones in this game
  S.TOWER = {
    name: 'The Unfinished Tower', after: '2-7',
    text: 'King Umber began it in the week after the sun went, and stopped. He has never said what it was for. It remembers everybody who has climbed it, and puts them in your way.',
    enter: [
      [null, 'It stands on its own, in the middle of nothing, with no road to it. There are no workmen. There is still a ladder against the wall.', { place: 'bridge' }],
      ['nim', 'Who builds a tower and forgets to put a roof on?'],
      [null, 'King Umber began it in the week after the sun went. One morning he sent everybody home, and he has never said why.'],
      [null, 'People who have been inside all say the same thing. It remembers you. And whoever it remembers, it uses.', { place: 'vault' }],
      ['nim', 'There are sunstones on the sills. Just lying there.'],
      [null, 'They have been left on every fifth floor, in a neat line, at the height of a small hand.'],
    ],
    // what: where you are. rule: how the fights differ there. ease: how hard, against floors of the same power (from tools/sim_tower.js). top: the same, for the boss. needs: a part of the story that has to come first
    bands: [
      { name: 'The Foundations', ease: 1.14, top: 1, place: 'vault', arena: 'cellar', sets: ['quilt', 'whet', 'eye'], waves: [[['cold', 'fib'], ['cold', 'fib', 'cold']], [['hush', 'cold'], ['cold', 'hush', 'cold']], [['fib', 'hush', 'fib'], ['hush', 'cold', 'hush']], [['cold', 'hush', 'cold'], ['fib', 'cold', 'fib']], [['cold', 'hush', 'cold'], ['cold', 'bail', 'cold']]] },
      { name: 'Somebody\'s Attic', ease: 1.28, top: 1, place: 'loft', arena: 'loft', rule: { dark: 1 }, what: 'There is no light in here. Enemies hide what they are going to do, until something warm lights them.', sets: ['cobble', 'kind', 'bobbin'], waves: [[['hush', 'mutt'], ['mutt', 'hush', 'mutt']], [['twig', 'hush'], ['twig', 'mutt', 'twig']], [['mutt', 'fib', 'mutt'], ['hush', 'twig', 'hush']], [['twig', 'mutt', 'twig'], ['hush', 'mutt', 'hush']], [['hush', 'twig', 'hush'], ['mutt', 'whopper', 'mutt']]] },
      { name: 'The Hunting Floor', ease: 1.24, top: 1.08, place: 'camp', arena: 'camp', sets: ['loose', 'thorn', 'wick'], waves: [[['hound', 'twig'], ['hound', 'fib', 'hound']], [['hound', 'cold'], ['cold', 'hound', 'cold']], [['hound', 'hound'], ['twig', 'hound', 'twig']], [['cold', 'hound', 'cold'], ['hound', 'hound', 'hound']], [['hound', 'hound'], ['hunt']]] },
      { name: 'The Window Nobody Shut', ease: 1.0, top: 0.88, place: 'blizzard', arena: 'pass', needs: '3-4', rule: { trap: 1 }, what: 'Every third turn a cold snap comes in at the window, and hurts whoever has no shield. That goes for them as well.', sets: ['soup', 'knock', 'quilt'], waves: [[['draught', 'coat'], ['coat', 'draught', 'coat']], [['coat', 'coat'], ['draught', 'coat', 'draught']], [['draught', 'draught'], ['coat', 'post']], [['coat', 'draught', 'coat'], ['draught', 'post', 'draught']], [['coat', 'draught', 'coat'], ['drift']]] },
      { name: 'The Nursery', ease: 1.26, top: 0.86, place: 'hollow', arena: 'hollow', needs: '3-4', what: 'The walls have been painted to look like a sky. Somebody did it from memory.', sets: ['candle', 'pick', 'whet'], waves: [[['thin', 'fib', 'thin'], ['cub', 'thin', 'cub']], [['mutt', 'thin'], ['thin', 'mutt', 'thin']], [['cub', 'cub'], ['twig', 'smudge', 'twig']], [['thin', 'hush', 'thin'], ['cub', 'whopper', 'cub']], [['cub', 'thin', 'cub'], ['dusk']]] },
      { name: 'The Glaziers\' Floor', ease: 1.3, top: 1, place: 'stairs', arena: 'stairs', needs: '3-10', what: 'Forty panes of black glass, ordered and never fitted. They show you people you know.', sets: ['leech', 'umbrella', 'eye'], waves: [[['guard', 'usher'], ['usher', 'guard', 'usher']], [['lancer', 'guard'], ['guard', 'lancer', 'guard']], [['gsoot', 'gtess'], ['gneve', 'usher', 'gneve']], [['usher', 'lancer', 'usher'], ['gbram', 'gsoot']], [['gneve', 'gtess'], ['gbram', 'gnim', 'gsoot']]] },
      { name: 'The Long Watch', ease: 1.42, top: 1, place: 'under', arena: 'under', needs: '4-6', rule: { beam: 1 }, what: 'A light rests on one of you every turn. Everybody goes for whoever it is on, and whoever it is on hits a quarter harder.', sets: ['gold', 'oil', 'knot'], waves: [[['watch', 'peeper'], ['peeper', 'watch', 'peeper']], [['whistler', 'watch'], ['peeper', 'whistler', 'peeper']], [['shutter', 'peeper'], ['watch', 'shutter', 'watch']], [['watch', 'whistler', 'watch'], ['shutter', 'watch', 'shutter']], [['watch', 'whistler', 'watch'], ['starch', 'mangle', 'starch']]] },
      { name: 'The Locked Floor', ease: 1.46, top: 1.0, place: 'cells', arena: 'cells', needs: '4-7', sets: ['encore', 'dye', 'bobbin'], waves: [[['padlock', 'starch'], ['padlock', 'rook', 'padlock']], [['rook', 'padlock'], ['starch', 'padlock', 'starch']], [['padlock', 'watch', 'padlock'], ['rook', 'rook', 'rook']], [['starch', 'padlock', 'starch'], ['padlock', 'catcher', 'padlock']], [['padlock', 'starch', 'padlock'], ['latch']]] },
      { name: 'The Hall of Looking', ease: 1.34, top: 0.98, place: 'mirrors', arena: 'mirrors', needs: '4-10', rule: { mirrors: 1 }, what: 'The light burns whoever it is on when your turn ends. Hit a Looking Glass, and it jumps over to the other side.', sets: ['pockets', 'mono', 'motley'], waves: [[['mirror', 'peeper'], ['mirror', 'watch']], [['mirror', 'rook'], ['peeper', 'mirror', 'peeper']], [['mirror', 'starch', 'mirror'], ['winder', 'mirror']], [['watch', 'mirror', 'watch'], ['mirror', 'winder', 'mirror']], [['mirror', 'winder', 'mirror'], ['mirror', 'lancer', 'mirror']]] },
      { name: 'No Roof', ease: 1.42, top: 1.0, place: 'towertop', arena: 'towertop', needs: '4-10', what: 'The top. Nobody ever told the wind that it was not finished.', sets: ['encore', 'leech', 'gold'], waves: [[['rook', 'catcher'], ['rook', 'winder', 'rook']], [['starch', 'rook', 'starch'], ['catcher', 'winder']], [['winder', 'rook', 'winder'], ['lancer', 'rook', 'lancer']], [['rook', 'catcher', 'rook'], ['winder', 'mangle']], [['rook', 'starch', 'rook'], ['commander']]] },
    ],
    // What there is to find on the way up. One line on a floor; whoever reads them all knows more than anybody in the story does
    finds: {
      5: 'Two letters are scratched into the wall, at the height of your knee. Whoever it was got tired after that.',
      10: 'Every step is really two steps: a tall one, and a very low one beside it. Only the low ones are worn.',
      15: 'A nail, with a coat on it. It would fit a child of four. Nobody has ever moved it.',
      20: 'There are shutters here, with three bolts. The bolts are on the inside. They were not made to keep anybody out.',
      25: 'The sky on the wall is the wrong blue. In one corner somebody has tried again, and again, and has nearly got it.',
      30: 'A bill from the glaziers. Forty windows, black, as ordered, for the young lady\'s room. It has been paid twice.',
      35: 'A doctor\'s bag, left open. Every bottle in it is empty, and every label says the same thing. Keep out of the sun.',
      40: 'A row of pencil marks on a door frame, one for every birthday. They stop at four.',
      45: 'A mirror, turned to the wall. On the back it says: she asked me what day looks like.',
      50: 'At the very top there are two chairs, facing the place where the sun used to come up. One of them is very small. The arm of the big one has been worn smooth, on the side where somebody would hold out a hand.',
    },
  };
  // FOR TESTERS ONLY, never in the version for the shops (js/screens.js, gift): every save gets these once, on its first page. Another number in id, and everybody gets them again. Take it out, and nobody does.
  S.TRY = { id: 1, gem: 100000 };
  // NIM'S JARS: what sunstones are for. Every jar holds a firefly, and every firefly has something with it.
  // odds: out of a hundred, and they are shown in the game exactly as they are here. sure: at the latest after so many jars there is a hero in one. An event (heroes who are only in these jars for a while) adds: event: { id, name, text, heroes: ['lark', ...], odds: 4, sure: 50 }; whoever you wish for is the one who comes when the event is sure.
  S.JARS = { after: '1-5', price: 100, ten: 1000, sure: 20, again: 100, odds: { hero: 6, gear: 24, tome: 26, silk: 20, seal: 12, coin: 12 }, gives: { tome: 6, silk: 6, seal: 1, coin: 1500 }, event: { id: 'lastday', name: 'The Last Day', text: 'On the last day there ever was, three people took hold of a piece of it, and did not let go. One has the morning, one has the noon, and one has the evening. Fireflies like all three of them.', heroes: ['lark', 'rowan', 'marisol'], odds: 4, sure: 50 } };
})(typeof window !== 'undefined' ? window : globalThis);
