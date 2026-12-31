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

## Arenas with real depth (a demo so far, not in the game)
`arena_tex.py <out>/tex` paints the surfaces, `arena3d.py <out> 32` builds the Lantern Market and lets Blender work out the light for every corner, `tools/ink/backs.py <out>/fig` paints Nim, Soot and Vera from behind. `js/arena.js` draws it live in WebGL2: the place with ink lines and haze, the hand-drawn figures standing in it with their shadows, sparks, blur for what is close, and a camera that can go anywhere. `tools/demo/arena_demo.js` is the 18-second demo: `ArenaDemo.make(host, base)` and then `frame(T)`.

What makes a fight feel deep: a wide, mostly empty floor with a pattern that shrinks with distance; a high camera behind our side, so that we are about twice as tall as they are; layers behind (stalls, houses, tower, hills, sky); a camera that never quite stands still, drops low behind the team for an attack, and cuts to the front for the big ones.

Before it can go into the game: lighter geometry (300,000 triangles and 15 MB now), a try on real phones, proper drawings from behind for every hero, and one such place for every scene of the story.
