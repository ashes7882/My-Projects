# 3D renders for the cut-ins

Characters are sculpted and lit in Blender by script, rendered to still images, and played by `js/cutin3d.js`.

```
uv venv --python 3.13 v && uv pip install --python v/bin/python bpy scikit-image numpy pillow
v/bin/python odo.py out.png 1200 72 strike     # poses: wind, strike, guard, raise
v/bin/python pack.py out.png ../../art3d/odo-strike.webp
```

- `kit3d.py`: sculpting, hair and fur strands, materials and studio lights
- `odo.py`: Odo, and the poses his three skills use
