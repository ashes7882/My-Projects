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
