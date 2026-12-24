// Chapters, stages and dialogue. Lines are [speaker, text]; a null speaker is the narrator.
(function (g) {
  const CHAPTERS = [{
    id: 1, name: 'The Keep', stages: [
      {
        name: 'The Shut Gate', place: 'yard', waves: [['rat'], ['rat', 'rat']], k: 1.3, turns: 5, power: 230, sets: ['quilt', 'eye'],
        blurb: 'Something is scratching behind the gate.',
        before: [
          [null, 'Three winters ago, the sky tore.'],
          [null, 'People called it the Rip. Whatever it touched came loose: walls, roads, names.'],
          [null, 'On the first night, the lord of the Keep dropped his gate. It has not opened since.'],
          ['wren', 'This is it? I pictured it bigger.'],
          ['odo', "It is bigger. You're looking at the part that hasn't sunk."],
          ['wren', 'You told me you knew a way in.'],
          ['odo', 'I told you I knew the gate.'],
          ['wren', 'And?'],
          ['odo', "And it's shut."],
          ['wren', 'Every cloth has a loose end, Odo. We just have to get past the rats.'],
        ],
        after: [
          ['wren', "Look at this hinge. It isn't broken. It's been unpicked. You can see the holes."],
          ['odo', "Hinges don't have stitches."],
          ['wren', 'Everything has stitches. You only notice when they come out.'],
          [null, 'She threads a needle, and the gate remembers how to open. A little.'],
        ],
      },
      {
        name: 'Weeds in the Yard', place: 'yard', waves: [['slime', 'rat'], ['slime', 'slime']], k: 1.75, turns: 7, power: 290, sets: ['quilt', 'dye'],
        blurb: 'This used to be the kitchen garden.',
        before: [
          ['odo', 'This was the kitchen garden. Onions, mostly.'],
          ['wren', 'And now?'],
          ['odo', 'Not onions.'],
        ],
        after: [
          ['wren', 'My mother came here every autumn, to trade thread. She was on the road the night of the Rip.'],
          ['odo', '...'],
          ['wren', "You've gone quiet."],
          ['odo', "I'm always quiet."],
          ['wren', 'Not like that, you\'re not.'],
        ],
      },
      {
        name: 'The Cellar Door', place: 'cellar', waves: [['bat', 'rat'], ['bat', 'bat']], k: 2.1, turns: 6, power: 330, sets: ['eye', 'dye'], joins: 2,
        blurb: 'There is a light on down there.',
        before: [
          ['wren', "There's a light under the door."],
          ['odo', "Can't be. There's been nobody down there for three years."],
          ['wren', 'Then nobody has very steady hands.'],
        ],
        after: [
          ['moth', "You can put the needle down, girl. If I were one of them, I'd have better teeth."],
          ['odo', 'Moth? The lamplighter?'],
          ['moth', "Somebody had to stay. A keep with no lamps is just a hole with opinions."],
          ['wren', 'You kept one lamp lit for three winters?'],
          ['moth', "It kept me lit. We take turns. Come on, then. You'll want light where you're going."],
          [null, 'Moth joins you.'],
        ],
      },
      {
        name: 'Lamps Out', place: 'cellar', waves: [['spider', 'bat'], ['slime', 'spider'], ['bat', 'slime', 'rat']], k: 1.7, turns: 10, power: 480, sets: ['quilt', 'bobbin'],
        blurb: 'Every lamp but one has been put out on purpose.',
        before: [
          ['moth', 'Mind the walls. The spiders pull the threads out of things. Shoes. Sentences.'],
          ['wren', 'How do you fight something like that?'],
          ['moth', 'The way the old song says. Ember burns Thorn. Thorn drinks Tide. Tide drowns Ember.'],
          ['odo', "That's a nursery rhyme."],
          ['moth', "It's instructions. They only made it rhyme so soldiers would remember."],
        ],
        after: [
          ['wren', 'Somebody blew these lamps out by hand. All of them, in order.'],
          ['moth', 'Aye. Same steps every night, up there. Back and forth. Whoever it is, he likes the dark.'],
        ],
      },
      {
        name: 'Something in the Chest', place: 'cellar', waves: [['spider', 'rat'], ['mimic']], k: 2.5, turns: 12, power: 530, sets: ['eye', 'bobbin'], elite: true,
        blurb: 'A treasure chest, alone, in the middle of a corridor.',
        before: [
          ['wren', 'A treasure chest. Just sitting there.'],
          ['odo', "Don't."],
          ['wren', 'I was only going to say it looks lonely.'],
          ['odo', 'Chests that look lonely have usually eaten their friends.'],
        ],
        after: [
          [null, 'Among the splinters: buttons, teeth, and a spool of red thread.'],
          ['wren', "This knot, here, at the end. That's how my mother finishes a spool. Nobody else does it like that."],
          ['moth', 'Nobody came in after the gate fell. I would have heard.'],
          ['wren', 'Then she was already inside.'],
          ['odo', '...Wren. When we get upstairs, there is something I have to tell you.'],
        ],
      },
      {
        name: 'The Empty Barracks', place: 'hall', waves: [['bones', 'rat'], ['bones', 'ghost'], ['bones', 'bones']], k: 2.1, turns: 10, power: 580, sets: ['thorn', 'quilt'], trap: true,
        blurb: 'The guards never left. The people inside the armour did.',
        before: [
          ['odo', 'I slept in that bunk for eleven years.'],
          ['moth', 'Your friends are still at their posts, Odo. In a manner of speaking.'],
          ['odo', "That's Harl's helmet. He owed me four coins."],
          ['wren', 'Is there anyone in there?'],
          ['odo', 'No. Just the habit.'],
        ],
        after: [
          [null, 'Odo sets the helmet down on the bunk, and puts four coins beside it.'],
          ['odo', 'Up the stairs. Quickly, before I think about it.'],
        ],
      },
      {
        name: 'The Last Squire', place: 'hall', waves: [['bones', 'bat'], ['squire']], k: 3.1, turns: 13, power: 620, sets: ['thorn', 'loose'], elite: true, joins: 3,
        blurb: 'One guard is still alive, and still following orders.',
        before: [
          ['pell', 'Halt! By order of the Castellan, this hall is closed.'],
          ['odo', 'Pell? You were as tall as a bucket.'],
          ['pell', 'Warden Odo? They said you ran.'],
          ['odo', 'I walked. Quickly.'],
          ['pell', "I'm sorry. I have to stop you. I'm the only one left who does what he's told."],
        ],
        after: [
          ['pell', "He doesn't eat. He doesn't sleep. He sits in the great hall with a needle, and he sews."],
          ['wren', 'What does he sew?'],
          ['pell', 'Himself. Shut.'],
          ['moth', 'Oh, that poor stupid man.'],
          ['pell', "I took an oath to protect this Keep. I think I've been protecting the wrong part. Let me come with you."],
          [null, 'Pell joins you.'],
        ],
      },
      {
        name: "The Hexers' Hall", place: 'hall', waves: [['hexer', 'ghost'], ['hexer', 'spider', 'hexer'], ['ghost', 'hexer', 'bones']], k: 2.25, turns: 11, power: 660, sets: ['bobbin', 'dye'],
        blurb: 'They have been chanting the same word since the gate fell.',
        before: [
          ['pell', 'The hexers sit in there day and night. We were told they were cursing the Keep.'],
          ['wren', 'What are they saying?'],
          ['moth', 'One word. "Hold." Over and over.'],
        ],
        after: [
          ['wren', "They weren't cursing anything. They were holding the walls up."],
          ['pell', 'From what?'],
          [null, 'Somewhere above, something heavy leans against the ceiling. The dust comes down in black and white.'],
        ],
      },
      {
        name: 'The Long Stair', place: 'hall', waves: [['bones', 'ghost', 'bat'], ['ogre']], k: 2.8, turns: 11, power: 710, sets: ['loose', 'thorn'], elite: true, trap: true,
        blurb: 'A Cyclops guards the stair. Odo has run out of excuses.',
        before: [
          ['pell', 'Does she know?'],
          ['wren', 'Do I know what?'],
          ['odo', 'After the stairs.'],
          ['wren', 'Odo.'],
          ['odo', 'After the stairs. Please.'],
        ],
        after: [
          ['odo', 'I was the gate warden. He gave the order, and I pulled the pin.'],
          ['odo', 'There were people on the road, running for it. I heard them knocking.'],
          ['wren', 'How long?'],
          ['odo', 'Until morning.'],
          [null, 'Nobody says anything for eleven steps.'],
          ['wren', "You'll carry that hammer to the top of these stairs. Then we'll see what you are."],
        ],
      },
      {
        name: 'The Castellan', place: 'hall', waves: [['castellan']], k: 3.1, turns: 16, power: 750, sets: ['loose', 'eye'], boss: true,
        blurb: 'He has been waiting for someone to relieve him.',
        before: [
          ['castellan', 'Warden. You are three years late for your shift.'],
          ['odo', 'I know, my lord.'],
          ['castellan', 'You think I closed the gate to keep it out. It was already in. It came in through me.'],
          ['castellan', 'I have held it shut with my own two hands. If I come undone, so does everything.'],
          ['wren', "Let me see your stitches. ...You've pulled them too tight. It was always going to tear."],
          ['castellan', 'Then I shall need more thread.'],
        ],
        after: [
          [null, 'The Castellan folds, slowly, like cloth that has been stood up too long.'],
          ['castellan', 'A woman came through here. Red thread. She asked me to hold it open until she was back.'],
          ['castellan', 'I am sorry. I held it shut.'],
          [null, 'Behind the throne is a tear in the wall. Beyond it, everything is black and white.'],
          [null, 'A single red thread is tied to the edge, and runs off into the dark.'],
          ['wren', "That's her knot. She went in."],
          ['odo', "I'll go first. I owe somebody a door held open."],
          [null, 'End of Chapter 1.'],
        ],
      },
    ],
  }];
  g.STORY = { CHAPTERS, NEXT: { name: 'The Ink', text: 'Chapter 2 is not written yet. It is a world drawn in black and white, where you only see what your light touches.' } };
})(typeof window !== 'undefined' ? window : globalThis);
