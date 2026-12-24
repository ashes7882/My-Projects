# The Mender (working title)

A turn-based card roguelite for phones. Lead three heroes, merge matching cards, weave combos, and reach the boss.

**Play it:** open `index.html` in a browser. There is nothing to install or build.

| File | What it holds |
|---|---|
| `js/data.js` | Heroes, enemies, patches and events. Change numbers here to tune the game. |
| `js/battle.js` | Combat rules |
| `js/run.js` | Map, rewards, shop, events |
| `js/ui.js`, `css/style.css` | Everything on screen |
| `js/cutin.js` | The attack animations shown when a card is played |
| `js/sound.js` | Sound effects, made in code |
| `tools/sim.js` | `node tools/sim.js 1000` plays 1000 runs with bots and prints win rates |
| `tools/shots.js` | Plays the real page in a browser and saves screenshots (needs Playwright) |
| `tools/features.js`, `tools/boss.js` | Browser checks for the hero panel, ultimates, cut-ins and the boss |
| `tools/pack-art.js` | Rebuilds `js/art-data.js` after changing sprites |

## Credits and licences
- Art: Tiny Dungeon by Kenney (kenney.nl), CC0. Licence in `art/kenney-tiny-dungeon/`.
- Fonts: Jersey 10 and Nunito, SIL Open Font License. Licences in `fonts/`.
