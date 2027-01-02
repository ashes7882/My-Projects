# 3D renders for the cut-ins

Characters are sculpted and lit in Blender by script, rendered to still images, and played by `js/cutin3d.js`.

```
uv venv --python 3.13 v && uv pip install --python v/bin/python bpy scikit-image numpy pillow
v/bin/python odo.py out.png 1200 72 strike     # poses: wind, strike, guard, raise
v/bin/python pack.py out.png ../../art3d/odo-strike.webp
```

- `kit3d.py`: sculpting, hair and fur strands, materials and studio lights
- `odo.py`: Odo, and the poses his three skills use

Attacks are animated. `anim.py` rigs the same model and renders a swing with motion blur, then `packseq.py` packs it:

```
v/bin/python anim.py bash seq/bash 900 34 0 28 1     # moves: bash (29 frames), gate (30 frames)
python3 packseq.py seq/bash ../../art3d/odo-bash
```


Moth is one script for all three moves: `moth.py` sculpts and rigs, `moth_moves.py` holds the poses and effects, `moth_play.py` animates and renders.
Each run also writes `track.json`, the lantern's place on screen, which `js/cutin3d.js` uses for its glow.

```
v/bin/python moth.py heart seq/mheart 1200 40    # one still
v/bin/python moth.py flame seq/mflame 900 28     # 29 frames
v/bin/python moth.py sun seq/msun 900 28         # 30 frames
```

## Places and characters

```
v/bin/python rooms3d.py hall out/hall.png 900 30       # places: title road yard hall cellar library paper page
python3 packrooms.py out                               # packs them, writes flame positions into js/scene.js
v/bin/python cast3d.py wren figs/wren.png 760 32       # a standing figure (cast_folk, cast_hero and cast_ink hold the models)
HEAD=0.70 HSIZE=0.66 v/bin/python cast3d.py wren busts/wren.png 1000 30   # a close-up, for cards and cut-ins
v/bin/python anim.py idle i_odo 700 34 0 0             # Odo and Moth stand from their own rigs
v/bin/python moth.py idle i_moth 700 34 0 0
python3 packfigs.py figs busts i_odo/00.png i_moth/00.png
```

`busts.json` says where the face is in each close-up and how large to show it.

Nim (`nim.py`, `nim_moves.py`, `nim_play.py`) works like Moth: one rig, many moves. `cast_kept.py` holds the Fib, the Whopper and the people of Hock; `rooms_kept.py` holds the market, the alley and the skyline.

```
v/bin/python nim.py idle out 760 34        # also: bust, face, needle (29 frames), jar (29), burst (30), thread (34)
```

## Arenas with real depth
The Lantern Market (stage 1-1, `arena: 'market'` in `js/kept/story.js`) is a 3D place that the phone draws live.

1. `arena_tex.py <out>/tex [name]` paints the surfaces: they repeat, and are inked like the characters.
2. `arena3d.py <out> 32 market` builds the place and lets Blender work out how much light falls on every corner (about a minute). It writes `market.json` and `market.bin`: 0.8 MB, every corner as squeezed differences.
3. `arena_book.py <out> market` puts it into `js/kept/arena-1.js`, in small pieces.
4. `tools/ink/backs.py` and `pack.py back` make the heroes from behind (`BACK` in `js/living.js`). A fight shows the team from behind only if everybody in it has such a drawing; since 0.30.0 all seven have one.

`js/arena.js` has the floor of each place (`FLOORS`: a new design every time, see LOOK.md), the camera, and `Arena.stage(field, o)`, which puts a real fight on the place: the figures stay what they are on the page, and the stage tells them where they stand and how big they are. On a slow phone the picture gets smaller, and in the end it stands still; without WebGL 2 the fight has the old flat picture.

What makes it feel deep: a wide, mostly empty floor with a pattern that shrinks with distance; a high camera behind our side, so that we are about twice as tall as they are; layers behind (stalls, houses, tower, hills, sky); a camera that never quite stands still, and looks over the hero's shoulder for an attack.

### Painted places
All places after the market are one painting each (portrait, 3:4, ordered at **1.5K** since 2 January 2027 (the author: it costs a quarter less, 121 instead of 164 credits) and enlarged to 2K here with `tools/ink/enlarge.py`, made with an image model from a description of ours; nothing in it may come from another game).

1. Ask for: high angle, about 4.5 m above the floor, one-point perspective, exactly centred, the floor in the lower two thirds and empty, everything else against the edges, the far end in the upper quarter, no railing in front, bold ink, flat shading, no text, no circle and no star on the floor. Then what the place is, a floor design that no other place has, and the light.
2. Read five things off the painting and write them into `PLACES` in `arena_paint.py`: where the lines of the floor meet, where the end wall and the side walls stand, and on which row the enemies stand.
3. `arena_paint.py <paintings> <out>` makes `<place>.webp` and `<place>.json` and finds the lamps by itself. `arena_book.py <out> market loft hall ...` (all of them, every time) writes `js/kept/arena.js`, which knows every place (21 KB, loaded at the start), and one file of pictures a chapter (`arena-1.js` ... about 250 KB a place), which the game fetches while the story is being told. A new place also goes into `CHAPTER` in `arena_book.py`. The phone app carries all of them. If a file does not come, that fight has the old flat picture (`check_kept.js ... arenalate`).
4. `arena: '<place>'` in the stage. `node tools/check_kept.js <out> <page> places1` (places2 ...: six at a time) looks at every one of them.
