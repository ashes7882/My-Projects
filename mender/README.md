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
| `js/kit.js`, `js/art.js`, `js/sound.js` | Shared helpers, sprites and icons, sound effects made in code |
| `tools/sim.js` | `node tools/sim.js 150 hard` plays the campaign with simulated players and prints a difficulty table |
| `tools/check.js` | Plays the real page in a browser (needs Playwright). The parts are listed at the top of the file. |
| `tools/pack-art.js` | Rebuilds `js/art-data.js` after changing sprites |

The earlier roguelite version is in the git history, at commit `a61395e`.

## Credits and licences
- Art: Tiny Dungeon by Kenney (kenney.nl), CC0. Licence in `art/kenney-tiny-dungeon/`.
- Fonts: Jersey 10 and Nunito, SIL Open Font License. Licences in `fonts/`.
