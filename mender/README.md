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
| `js/cutin.js` | Painted attack animations |
| `index.html`, `js/kept/` | **Daybreak Thieves**, the current game: its heroes, shadow beasts, script and settings. The story outline is `story/stolen-sun.md` |
| `mender.html` | The earlier game, The Mender, on the same engine |
| `tools/check_kept.js`, `tools/sim_kept.js` | Plays the stages of Daybreak Thieves in a browser, and simulates them for balance |
| `js/scene.js`, `js/cards3d.js` | The 3D look: places with living light, character figures, battle sparks and card faces |
| `js/cutin3d.js`, `art3d/` | Cinematic cut-ins made from 3D renders, for heroes that have them (Odo and Moth so far). Sources in `tools/3d/` |
| `js/doll.js`, `js/foes.js` | The characters, described as shapes and poses: heroes, then enemies, story characters and props |
| `js/hd.js` | Paints the characters smoothly at screen resolution, and the cards they appear on |
| `js/rooms.js` | Paints the seven backgrounds |
| `js/kit.js`, `js/art.js` | Shared helpers, portraits and icons |
| `js/sound.js` | Every sound, made in code. Each hero move has two: `cut` for its close-up and `hit` for landing in the fight, written to the same moments as the pictures |
| `js/voice.js`, `js/kept/voices.js` | What everybody says when they attack, and who says which line when. Recordings go in `tools/voice/given/`, the script is `tools/voice/lines.json`, and `python tools/voice/make.py` puts them in the game with nothing changed but the volume. A line without a recording is shown, not heard. An ultimate takes its pace from the voice |
| `js/ultimates.js` | The four ultimates, each a five-second film over the whole phone. `Ultimate.frame` draws any moment of one |
| `tools/sim.js` | `node tools/sim.js 150 hard` plays the campaign with simulated players and prints a difficulty table |
| `tools/check.js` | Plays the real page in a browser (needs Playwright). The parts are listed at the top of the file. |

## Making it easier or harder
Change `DIFFICULTY` at the top of `js/game.js`. It is set so a team faces about 25% of the damage it did in the first Chapter 2 version. `{ hp: 1, dmg: 1 }` brings the old difficulty back.

## Chapters so far
1. **The Keep:** ten stages. Teaches merging, weaves, types and spikes.
2. **The Ink:** ten stages in black and white. Enemies start in the dark: they hide their moves and take 30% less damage until a hit, or any Ember card, lights them.

The earlier roguelite version is in the git history, at commit `a61395e`.

## Credits and licences
- All art, sound and animation is made for this game. No outside art packs are used. Voices: made with elevenlabs.io (Nim so far).
- **Before the game is sold:** the voices so far were made on the free ElevenLabs plan, which does not allow commercial use, and upgrading later does not cover them. Make every line again during a paid subscription, put the files in `tools/voice/given/` under the same names and run `python tools/voice/make.py`. Mention AI voices wherever a store asks.
- Fonts: Nunito and Lilita One, SIL Open Font License. Licences in `fonts/`.
