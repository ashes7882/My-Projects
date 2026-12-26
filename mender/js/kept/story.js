// KEPT, Part 1. Lines are [speaker, text]; a null speaker is the narrator. A third entry can change the place or show a scene.
(function (g) {
  const CHAPTERS = [{
    id: 1, name: 'The Purse', stages: [
      {
        name: 'The Purse', place: 'alley', waves: [['fib'], ['fib', 'fib'], ['whopper']], k: 2.7, turns: 6, power: 230, sets: ['quilt', 'eye'], elite: true,
        blurb: 'A firefly, an angry customer, and a very nice purse.',
        before: [
          [null, 'In Hock you can buy bread, boots and other people\'s promises.', { place: 'market' }],
          [null, 'The promises are kept in jars. They glow. The good ones are warm to touch.'],
          ['nim', 'Genuine promise of good luck, sir. One previous owner. Feel how warm that is.'],
          ['pruett', "It's blinking."],
          ['nim', "That's the luck."],
          ['pruett', 'It has legs.'],
          ['nim', 'Luck gets about.'],
          ['pruett', 'This is a firefly. You sold my wife one last week. It died on Thursday!'],
          ['nim', 'And has anything bad happened since Thursday?'],
          ['pruett', 'GUARDS!', { shake: 1 }],
          ['nim', 'Lovely doing business with you.'],
          [null, 'She takes the back alleys. Something small is giggling in the dark.', { place: 'alley', clear: 1 }],
          ['nim', "Oh, not you lot. Go home. Haven't you got a playground to haunt?"],
          ['fib', '...pinky swear?'],
          [null, 'Fibs. When a child breaks a pinky promise, one of these climbs out of it.'],
        ],
        after: [
          [null, "At the end of the alley, a man is sitting against the wall. His coat is good. His breathing isn't.", { place: 'alley' }],
          ['nim', 'You all right, grandad?'],
          ['stranger', 'What time is it?'],
          ['nim', "Late. That's a nice purse. You should be careful with that, round here."],
          ['stranger', 'I looked everywhere for him. I was only gone an hour.'],
          ['nim', 'Mm. Awful. Let me just move this out of your way.'],
          [null, "His hand closes on hers. He's much stronger than he looks."],
          ['stranger', 'Somebody has to do it. Promise me.'],
          ['nim', 'Do what?'],
          ['stranger', 'Bring back the morning. Promise me.'],
          ['nim', 'Sure. Whatever you like.'],
          ['stranger', 'Say it.'],
          ['nim', "I promise I'll bring back the morning. There. Can I have my hand back?"],
          [null, 'He smiles like a man putting down something heavy. Then he is gone.', { rest: 'stranger' }],
          [null, 'A gold thread burns itself around her wrist.', { scene: 'nim-thread' }],
          ['nim', 'Ow. Ow! What did you do? Hey. Hey, wake up.'],
          ['nim', 'I take it back!'],
          [null, 'That night was one minute longer than it should have been. Only the baker noticed.'],
        ],
      },
    ],
  }];
  const TIPS = { '1-1': [['Tap a card to read it', 'Tap it again to play it. You get 3 actions a turn.'], ['Matching cards merge', 'Drag a card next to its twin to make a stronger one. Moving costs 1 action.'], ['Steal their shield', "Sleight takes an enemy's shield and gives it to Nim. Wait for Fingers Crossed."], ['Three in a row', "Nim's third card each turn is 50% stronger. Save your best for last."]] };
  g.STORY = {
    CHAPTERS, TIPS, SAVE: 'kept.save', WHO: { pruett: ['Mr Pruett', 'pruett', '#7a2436'], stranger: ['A stranger', 'stranger', '#46506a'], fib: ['A Fib', 'fib', '#8a5a1c'] },
    TITLE: { small: '', big: 'Kept', place: 'hock', cast: [['nim', 8.6]], text: 'Every promise is real. She has never kept one.', thread: '#ffc24a' },
    WEAVE: ['On a roll', 'All together'], HARD: false, MAP: { 1: 'hock' }, HOME: { nim: 'market' }, SOON: 'One Minute Late',
    NEXT: { name: 'One Minute Late', text: 'Stage 2 is being written into the game. The sun was late this morning, and something small is following Nim.' },
  };
})(typeof window !== 'undefined' ? window : globalThis);
