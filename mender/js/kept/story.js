// DAYBREAK THIEVES, chapter 1. Lines are [speaker, text]; a null speaker is the narrator. A third entry can change the place or show a scene.
(function (g) {
  const CHAPTERS = [{
    id: 1, name: 'The Lantern Market', stages: [
      {
        name: 'Real Sunlight', place: 'alley', waves: [['fib'], ['fib', 'fib'], ['whopper']], k: 2.7, turns: 6, power: 230, sets: ['quilt', 'eye'], elite: true,
        blurb: 'A firefly, an angry customer, and the last piece of daylight in the city.',
        before: [
          [null, 'Twenty years ago, somebody stole the sun.', { place: 'market' }],
          [null, 'It has been night ever since.'],
          ['nim', 'Real sunlight, sir! Last jar in the city. Feel how warm that is.'],
          ['pruett', "It's blinking."],
          ['nim', "That's how you know it's fresh."],
          ['pruett', 'It has LEGS.'],
          ['nim', 'Sunbeams have legs. Everybody knows that.'],
          ['pruett', 'This is a firefly! You sold my wife one last week. It died on Thursday!'],
          ['nim', 'So it set. Suns do that.'],
          ['pruett', 'GUARDS!', { shake: 1 }],
          ['nim', 'Lovely doing business with you.'],
          [null, 'She takes the back alleys. Her jars are glowing, and something in the dark has noticed.', { place: 'alley', clear: 1 }],
          ['fib', 'Hhhrrrrr...'],
          [null, 'Nightfoxes. Shadow beasts hunt anything that shines.'],
          ['nim', "Shoo. It's only fireflies. You can't even eat them."],
        ],
        after: [
          [null, 'At the end of the alley, an old man is sitting against the wall. There is light leaking out of his coat.', { place: 'alley' }],
          ['nim', 'You all right, grandad?'],
          ['stranger', "They're coming. Take it."],
          ['nim', 'Take what?'],
          ['stranger', 'The sun. A piece of it.'],
          ['nim', 'I sell those, grandad. They\'re fireflies.'],
          ['stranger', 'Not this one.'],
          [null, 'He opens his hand. The whole alley turns gold.', { light: 'stranger' }],
          ['nim', '...Oh.'],
          ['stranger', 'There are nine more. Find them, and it will be morning again.'],
          ['nim', "You want somebody brave. I'm a thief."],
          ['stranger', 'Good. It was stolen. Steal it back.'],
          [null, 'He presses the light into her hand. Then he is gone.', { rest: 'stranger' }],
          [null, 'It burns itself into her wrist.', { scene: 'nim-thread' }],
          ['nim', 'Ow. Ow! Get it off! Hey. Grandad? Wake up.'],
          ['nim', "I don't want it! I'm not even a good thief!"],
          [null, 'All over the city, every shadow beast turns its head.'],
        ],
      },
    ],
  }];
  const TIPS = { '1-1': [['Tap a card to read it', 'Tap it again to play it. You get 3 actions a turn.'], ['Matching cards merge', 'Drag a card next to its twin to make a stronger one. Moving costs 1 action.'], ['Steal their shield', "Sleight takes an enemy's shield and gives it to Nim. Wait for them to use Dark Coat."], ['Three in a row', "Nim's third card each turn is 50% stronger. Save your best for last."]] };
  g.STORY = {
    CHAPTERS, TIPS, SAVE: 'daybreak.save', WHO: { pruett: ['Mr Pruett', 'pruett', '#7a2436'], stranger: ['A stranger', 'stranger', '#46506a'], fib: ['Nightfox', 'fib', '#3b3f7a'] },
    TITLE: { small: 'Daybreak', big: 'Thieves', place: 'hock', cast: [['nim', 8.6]], text: 'A king stole the sun. She is going to steal it back.', thread: '#ffc24a' },
    WEAVE: ['On a roll', 'All together'], HARD: false, MAP: { 1: 'hock' }, HOME: { nim: 'market' }, SOON: 'Afraid of the Dark',
    NEXT: { name: 'Afraid of the Dark', text: 'Stage 2 is being written into the game. Something small and frightened has followed Nim home.' },
  };
})(typeof window !== 'undefined' ? window : globalThis);
