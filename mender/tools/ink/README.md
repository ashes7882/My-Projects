# The ink look

Everything on screen shares one style: bold ink outlines, flat tones, gold and blue edge light. `WORK` is a scratch folder
holding `nim/anime` (figures), `nim/rig` (the painted parts from `tools/paint`), `b3d` (the scripts in `tools/3d`) and `b3d/lines`.

| Script | What it draws |
| --- | --- |
| `stand.py`, `attacks.py` | Nim: cuts the drawings in `src` into parts, bakes the joint maps, joins the attack poses to her legs. Uses `src/steal.webp` and `src/throw.webp` (full size) when they exist, else the small previews enlarged |
| `wrist.py` | Her raised hand, close up, for the scene where the sun mark burns into her cuff |
| `toon.py` | Mr Pruett and the stranger: the approved paintings redrawn as flat tones and ink lines |
| `beasts.py` | The Nightfox and the Gloomhorn: form from the 3D shapes, fur drawn as layered brush tufts |
| `cub.py` | Soot, the shadow fox cub, in the three designs shown to choose from (Ember, `soota`, won; shapes from `tools/3d/cast_cub.py`, rendered as `soota`, `sootb`, `sootc` at 1900). `soot-designs.jpg` shows them side by side |
| `brush.py` | Soot (sitting, pouncing, glowing, close-up) and the Hushwing, with their moving parts on separate layers and their joints baked. Shapes: `tools/3d/cast_cub.py`, `cast_owl.py`; `ONLY=tl` or `ONLY=-tl` renders one part by itself |
| `suit.py` | The Lamplighter (`lampa`, the Lantern, was chosen from the three in `lamplighter-designs.jpg`) his servant the Coldwick (`wick`) and the Bailiff (`bail`, inked in three layers so the key can swing: `suit.py bail a b-baila`, `b b-bailb`, `k b-bailk`): clothes, brass, wax, glass and painted fire. With a layer and an output name it leaves the glass empty, because `js/living.js` draws the fire and its faces live. Shapes: `tools/3d/cast_lamp.py`, `cast_wick.py`, `cast_bail.py` (`ONLY=karm`, `ONLY=kkey`, `ONLY=-karm,kkey` render the layers). His close-up for the boss fight is `zlampa` (`HEAD=1.72 HSIZE=1.35 HX=0`, layers `h` and `b`) |
| `wolf.py` | Mother Dusk, the great shadow wolf of chapter 2, in the three versions to choose from (`a` the sun in her ribs, `b` in a crown of branches, `c` as her one eye). Shapes: `tools/3d/cast_wolf.py`, rendered as `wolfa`, `wolfb`, `wolfc` at 2300. `wolf-designs.jpg` shows them side by side. For the game: `wolf.py a sun`, `a hot`, `d sun`, `d out` (guarding, the sun breaking out, calm, and the sun gone), trimmed, with joints; then `pack.py dusk` |
| `smudge.py` | Smudge, in the three versions to choose from (`a`, `b`, `c`; `b`, the Little King, won) and then in layers for the game: `b` sits, `d` leaps, `e` curls up without the crown. Shapes: `tools/3d/cast_smudge.py`, rendered as `smudb`, `smudd`, `smude` at 1900, plus one file per layer (`smudb_notlcrw` with `ONLY=-tl,crw`, `_tl`, `_crw`, `smudd_nocrw`). `smudge-designs.jpg` shows the three side by side |
| `stick.py` | The stick fox in three layers (`body`, `head`, `tail`). Shapes: `tools/3d/cast_twig.py`, rendered as `twig`, `twig_body` (`ONLY=bod`), `twig_head` (`ONLY=hed,Sphere`), `twig_tail` (`ONLY=tl`) at 1500 |
| `den.py` | The Empty Den (`den`) and the counting wall close up (`scratch`, whose last row is drawn live). Uses the brush from `wood.py`. `pack.py den` adds Smudge, the stick fox, the den and the wall to the game without touching anything else |
| `deer.py` | The shadow deer of chapter 2, stage 3, in the three versions to choose from (`a` clear as glass, `b` with holes for spots, `c` coming apart in the wind). Shapes: `tools/3d/cast_deer.py`, rendered as `deera` at 2500, `deerb` at 1800, `deerc` at 2300, and once more with `FAR=1 ONLY=zfar` as `deera_far` and so on, for the legs that show through. `deer-designs.jpg` shows them side by side. The Old Stag won: for the game `deer.py a thin`, `a full`, `d thin`, `d full` draw it standing (`a`) and bowing (`d`), as glass and as it used to be, all rendered at 1900 |
| `thin.py` | Turns a finished beast into one that has nearly faded away (`thin.py fib thinfox`) |
| `pond.py` | The pond past the den, with the moon in it. `pack.py fade` adds the stag, the faded fox and the pond to the game |
| `girls.py` | Tess and Neve, from the two approved drawings (`$WORK/girls/tess.png`, `neve.png`, and `-4x.png` made with `enlarge.py in out 60 0 900 800`): cuts them out, takes off the painted magic so that the game can draw it live, puts the raised arm on its own layer and bakes the joints. `girls.py tess stand`, `bust`, `face` |
| `frostpond.py` | The same pond, frozen over in a storm. `pack.py girls` adds both women and this place to the game |
| `hunter.py` | The Huntmaster, from the approved drawing (`$WORK/hunt/hunt.png`, and `-4x.png` made with `enlarge.py in out 100 0 860 780`), cut out and jointed the same way: `stand`, `bust`, `face` |
| `cutout.py` | Takes a drawn person out of a painted background (the anime cut-out model from the rembg project, then matting) |
| `smith.py` | Bram, from the approved drawing (`$WORK/nim/bram/cut.png` from `cutout.py`, and `cut-4x.png` made with `enlarge.py`): the raised hand and the hammer on layers of their own, and the joints. `stand`, `bust`, `face` |
| `outfit.py` | Outfits to choose from: the heroes' drawings in other colours, on one sheet. The chosen ones are worked out live in the game by `js/dye.js`, from `js/kept/outfits.js` |
| `hound.py` | The Lamp Hound, drawn facet by facet |
| `camp.py` | The hunters' camp, before and `after` the lamps burst. `pack.py hunt` adds all three to the game |
| `hollow.py` | Where the pack sleeps, by night and (`day`) on the first morning the wood ever had |
| `woodsketch.py` | A quick sketch of the Whispering Wood, to stand new characters in |
| `wood.py` | The Whispering Wood itself: `wood` for stories and fights, `woodmap` for the chapter map, `woodnear` for the trunks in front. Writes where the eyes, mouths and mushrooms are, which `js/scene.js` moves (`PLACES.wood`) |
| `root.py` | The Mutterling in three parts (`body`, `wa`, `wb`). Shapes: `tools/3d/cast_mutt.py`, rendered as `mutt`, `mutt-b` (`ONLY=-wa,wb`), `mutt-wa`, `mutt-wb` at 1400. Its mouths and eyes are drawn live in `js/living.js`. `pack.py mutt` adds it to the game without touching anything else |
| `ink.py` | The market, the alley, the city, Nim's loft, the Lamplighter's hall (`gallery`, and `gallery2` with every bottle empty), his cellar (`vault`) and the city on its first morning (`hockday`, rendered with `DAY=1 rooms3d.py hock`): true outlines from the 3D shapes, flat tones from the finished picture, a clean night sky |
| `cutout.py`, `icehand.py`, `iva.py` | Iva out of her drawing (`src/iva.webp`): the figure, her fingers of ice, and then her layers and joints (`stand`, `bust`, `face`). Her ring is drawn live in `js/living.js` (`ringOf`) |
| `cel.py`, `storm.py`, `road.py` | The brush for clean cel drawings; what is out in the blizzard; and who stands along the Queen's road (`guard`, `lund`, `lancer`) with the tops of the village (`roofs`) |
| `blizzard.py`, `iceroad.py`, `rink.py` | The edge of the forest, the Queen's road and the black lake. `village.py` also draws the village with every fire lit (`lit`) and with none (`dark`) |
| `queencut.py`, `queen.py` | The Cold Queen out of her drawing (`src/queen.webp`), and then her layers and joints (`stand`, `bust`, `face`). Her roses are drawn live in `js/living.js` (`rose9`, `vine9`) |
| `folk.py` | The hearth cat, Bram's father and Pip |
| `stairs.py`, `throne.py` | The glass stairs, and the throne hall by night and with the village alight (`lit`). `forge.py` also draws the forge with its fire out (`cold`), and `village.py` the first morning (`day`) |
| `cutout.py`, `vera.py` | Vera out of her drawing (`src/vera.webp`), taken apart: braids, raised arm, body, and the forearm with the spear (`stand`, `bust`, `face`), and her falcon with two wings of its own (`falcon`). Packed with `pack.py watch` |
| `flats.py` | Who lives in the Flats: `peeper`, `watch`, `whistler`, `tibb`, each with two arms or wings on layers of their own |
| `paper.py`, `latch.py` | Mr Latch out of his painting (`src/latch.webp`): `paper.py` cuts along the black outline, because the coat is as dark as the shadows; `latch.py` takes the raised arm with the great key off him (`stand`, `bust`, `face`). Packed with `pack.py latch` |
| `lampfolk.py` | The Looking Glass, the Winder and the great lamp (chapter 4, stages 8 and 9): takes the arms off at a joint and prints the measurements for `js/living.js`; the lamp is cut out of the painting of its room, and `empty()` paints the room without it for the fight |
| `commander.py` | Commander Rook from the approved drawing: body, spear arm and the clockwork crow, in three sizes. Needs the drawing enlarged four times first (`enlarge.py`) |
| `grassday.py` | The Flats on the morning after, out of the picture of the same place by night |
| `underlamp.py` | Who lives at the foot of the tower: `shutter` (two shutters and a boxing glove on layers of their own), `rook`, `catcher`, `starch`, `mangle` (its wheel turns), `dot` and `padlock` (two arms). Packed with `pack.py underlamp` |
| `../3d/tavern3d.py`, `../3d/tavern3d_room.py`, `tavern_paint.py` | The Early Bird, the tavern on the home page: a real room, built and lit in Blender (`pip install bpy`), and then inked and painted over like everybody in it. In layers: the room (the window is a hole), the city outside, the table in front, an empty stool. `js/tavern.js` puts people in it by how far away they are. Packed with `pack.py tavern` |
| `sunbreak.py` | Breaks the sun into ten pieces: the mark of the game (see `../../LOOK.md`) |
| `sit.py`, `sit_iva.py` | The six heroes on their stools (`src/sit-*.webp`), for the tavern: `paper.py`'s cut-out, the paper between the legs taken out, glow kept as glow, and the joints. `sit_iva.py` gives Iva two arms, one of them ice. Packed with `pack.py sit` |
| `flatland.py` | The long grass, Lower Tilling, the toll bridge, Underlamp (`under`), its rooftops (`roofs`) and the laundry (`laundry`). The light from the tower is not painted: `js/scene.js` turns it (`beam`) |
| `enlarge.py` | Enlarges line art four times (Real-ESRGAN anime model, BSD licence, run with ncnn) |
| `pack.py` | Writes `art3d/nim3`, `art3d/who` and `js/kept/art.js` |

Shapes come from `LINES=1 python rooms3d.py market lines/market.exr 1500 3` and `LINES=1 python cast3d.py fibfox lines/fibfox.exr 2100 4`.

Nim's drawings were made with Canva's AI image tool: check Canva's current AI terms before release.
Inside the code the Nightfox is still `fib` and the Gloomhorn `whopper`.

## Walking in the tavern
There are two ways, and `Scene.walks(id)` in `js/living.js` knows who has which.

- **From a film** (Vera; the better way). A short clip of the hero walking on the spot, side on, facing right, whole figure, on one plain light colour. Take it apart with `ffmpeg -i clip.mp4 -fps_mode passthrough f%03d.png`, find the frames where one stride (two steps) meets itself again, then `walkfilm.py f%03d.png first count $WORK/nim/film/<id> [x,y,r]` cuts them out, and `pack.py walk` packs them. The last argument is for a mark that lies over the picture in one place. Then a line in `FILM`: `px` pixels to a metre, `foot` the spot on the floor, `stride` how far the planted foot slides back in one round, `from` a frame with both feet flat (there must be another one half a round later). They move on only when the picture does, so the planted foot stays put.
- **From one drawing** (Nim). `walk.py` cuts it into a body, a leg in three pieces and two forearms, and `WALK` says where the joints are. For somebody on a plain grey background in the middle of a step (Tess, Neve, Bram, Iva): `flatcut.py <id>` takes the background away, `walk4.py <id>` takes them apart and prints the boxes for `WALK`, then `pack.py walk`. With a skirt or an apron the body hangs over both legs; with trousers the near thigh turns in a round hip on top of the body. `tall` has to give the same height as their standing drawing in the tavern (`stand` and `up` in `js/tavern.js`).

An outfit needs an entry in `js/kept/outfits.js`: `film<id>` for a film (one entry for all of its frames), `walk<id>...` for the pieces.

## Skins: a hero in a whole new drawing

An outfit (`js/kept/outfits.js`) is the same drawing in other colours. A skin is another drawing, with measurements of its own: Black Ice (Iva), Winter Gala (Neve), Summer Storm (Tess), from the author's pictures. They are free for whoever has the hero (`look: 2` in the save; 1 is the outfit).

1. Enlarge the picture four times (`enlarge.py in.png <name>4.png x0 y0 x1 y1`), and write down the corner it was cut at (`off`).
2. `skins.py <folder> <name> --look` cuts the figure off its ground; look at the edges and at the holes between arm and body.
3. In `WHO`: where the head, the elbow, the palm and the feet are, the eyes, which part is hair, which is cloth, and how big she stands in the three layouts (`at`). The eyes of `b` and `f` lie where they lie in the hero's own drawing, so that cards and close-ups frame her the same way. Nothing in the raised hand: `virtual`, a place in the air beside her.
4. `skins.py <folder> <name>` writes `art3d/skins/`, `skins.json` and `js/kept/skins.js`. The page fetches that file only when somebody wears a skin; the phone app carries it.
5. A name in `SKINS` (`js/kept/outfits.js`). `node tools/check_kept.js <out> <page> skins`.

In the tavern a skin stands, because it has no drawings for sitting and walking. From behind each skin has a drawing of its own as well (`backs_drawn.py <folder> skiniva ...`, then `skins.py x --book`). A skin without one makes the whole team turn round to us (`canBack` in `js/living.js`).

## From behind

`backs.py` painted Nim, Soot and Vera from behind. Tess, Neve, Bram and Iva are drawings the author ordered: `backs_drawn.py <folder>` cleans them and says what moves, `pack.py back` packs them. `mir`: painted the wrong way round; whatever is in a hand has to be on the side where it is in front. `palm`: where the power stands. An outfit needs its colours from behind too (`back...` in `js/kept/outfits.js`).

## Neve walks from a film (0.31.1, 1 January 2027)
The walk on her own page and in the tavern is one stride of a short film (29 pictures, 24 a second), made from her walking picture with ElevenLabs (Seedance 2.0 Mini, 4 s, 480p, the same picture first and last: 1,038 credits). How the pictures were made: the figure was cut out with isnet-anime, the film's colours were matched back to the drawing colour by colour (the first picture of the film is the drawing, so the two can be compared), her shadow was taken off the floor, the pictures were enlarged, and the whole stride with the quietest join was kept (pictures 16 to 44). They are `art3d/nim3/filmneve00..28.webp`, `FILM.neve` in `js/living.js`. `Scene.stroller` plays them on the page; `Scene.passing` (js/scene.js) lets the place go by, the ground at exactly the speed of her feet.

Since 0.31.2 all six walk on their own pages: Neve and Vera from their films, Nim, Tess, Bram and Iva with the joints they have in the tavern (`S.walking`), also in their second outfit; in a skin they stand. Each has a place of their own, `art3d/room/walk-<hero>.webp`, made by `stroll.py` from the arena paintings: the far part as it is painted, a wall or a bank of snow at the edge, and the floor laid out flat so that it can slide past sideways.

## The enemies of chapters 1 to 4, redrawn (0.32.0, 1 January 2027)
Eighteen drawings (folk-orders.txt) took the place of the household things: no more padlocks, washing machines, coats with nobody in them. The short names in the code stayed the same (padlock is the Gaoler, mangle the Scald, starch the Oathbound, shutter the Lurker, watch the Night Watchman, whistler the Hornblower, rook the Iron Raven, catcher the Fowler, peeper the Watcher, coat the Frost Wraith, post the Last Postman, draught the Gale Wraith, guard the Glass Guard, cat the Ash Lynx, twig the Thornfox). `folk.py` cuts them up (arms, wings, doors, tails, paws turn at their joints), brightens them and puts a thin edge of light round them, because they stand in the dark; `folk_in.py` writes the measurements into `js/living.js`. There, one table (`MV`) says how each of them moves, `moveFolk` moves them, and `glowFolk` lights their eyes. The Drift has new films (`dr_roll`, `dr_fall`, `dr_half`). A new enemy needs a line in WHO (folk.py), one in MV, a size in FIGS, and its rules in `js/kept/data.js`.

The same day four people of the story were redrawn the same way (0.32.1): Dot, Constable Tibb, Bram's dad and Pip. They go through `folk.py` too (`calm`: less light at the edge, because they stand in lit places); `talk` in `MV` is what their hands do while they speak.

## The places behind the talks (0.33.0, 1 January 2027)
Since 0.33.0 the story is told in the same painted places where the fights are. `places.py` makes `art3d/room/<place>.webp` (1200 x 1600) from the arenas' paintings. Seven places come in a second light, painted there: the village lit, and at sunrise; the hollow in autumn sun; the grass road by day, without its tower (by then it has fallen); the throne room in warm light; the forge and the camp with everything out. Underlamp has a house that smiles. What moves in them is in `PLACES` (`js/scene.js`, `art: 1`): lamps, smoke, snow, the beam of the tower, eyes in the dark, and `lids`, the faces in the bark that open their eyes when the wood whispers. Without a painting, and still the older pictures: the alley, the market, the city by day and by night.

## The people in the memories

`memories.py` makes the faceless people of the backstories (`art3d/who/mem-*.webp`) out of the outlines of painted figures: dark inside, with the light behind them and one thing in colour. What moves on them is drawn by `js/memory.js`.
