# The Mender (working title)

A story-driven, turn-based card RPG for phones. Merge matching cards, use type advantages, level up your heroes and climb the Keep one stage at a time.

**Play it:** open `index.html` in a browser. There is nothing to install or build. Progress is saved in that browser.

| File | What it holds |
|---|---|
| `js/story.js` | Chapters, stages, enemy waves, difficulty and all dialogue. **Edit this to write more story.** |
| `js/data.js` | Heroes, enemies, types and gear sets |
| `js/battle.js` | Combat rules |
| `js/game.js` | The save: levels, ascension, skills, gear, stars, rewards |
| `js/auto.js` | The player behind the Auto button |
| `js/fight.js` | The battle screen |
| `js/screens.js` | Title, story map, dialogue, stage prep, results, heroes, gear |
| `js/cutin.js` | Attack animations |
| `js/doll.js`, `js/foes.js` | The characters: a small pixel-art engine, the heroes and their poses, then enemies and story characters |
| `js/hd.js` | The card illustrations: the same characters, painted smooth at full screen resolution |
| `js/kit.js`, `js/art.js`, `js/sound.js` | Shared helpers, sprites and icons, sound effects made in code |
| `tools/sim.js` | `node tools/sim.js 150 hard` plays the campaign with simulated players and prints a difficulty table |
| `tools/check.js` | Plays the real page in a browser (needs Playwright). The parts are listed at the top of the file. |
| `tools/pack-art.js` | Rebuilds `js/art-data.js` after changing sprites |

## Making it easier or harder
Change `DIFFICULTY` at the top of `js/game.js`. It is set so a team faces about 25% of the damage it did in the first Chapter 2 version. `{ hp: 1, dmg: 1 }` brings the old difficulty back.

## Chapters so far
1. **The Keep:** ten stages. Teaches merging, weaves, types and spikes.
2. **The Ink:** ten stages in black and white. Enemies start in the dark: they hide their moves and take 30% less damage until a hit, or any Ember card, lights them.

The earlier roguelite version is in the git history, at commit `a61395e`.

## Credits and licences
- Characters: drawn for this game, in code.
- Rooms, scenery and chests: Tiny Dungeon and 1-Bit Pack by Kenney (kenney.nl), CC0. Licences in `art/kenney-tiny-dungeon/` and `art/kenney-1-bit/`.
- Fonts: Jersey 10, Nunito and Lilita One, SIL Open Font License. Licences in `fonts/`.
