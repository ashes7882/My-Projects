# Painted characters

Nim is a set of paintings cut into parts and moved by joints and springs (`js/living.js`). The paintings are in `nim/src`:
2 = standing, 3 = portrait, 4 = Firefly Jar, 5 = Sleight. They were made with Canva's AI image tool from one chosen portrait,
so check Canva's current AI terms before release.

```
pip install numpy scipy pillow opencv-python-headless rembg onnxruntime
mkdir -p nim/rig
python3 cut.py nim        # the standing picture, out of its grey background
python3 matte.py nim      # the attack pictures, out of the dark
python3 rig.py nim        # splits her into parts, builds the whole-body attack poses, bakes the maps
python3 beast_rig.py nim  # the Fib and the Whopper (rendered by tools/3d/cast3d.py fibfox | whopbeast, 900 px, 34 samples)
python3 two.py nim        # Mr Pruett and the stranger, from nim/two/pruett.webp and stranger.webp (or the small previews until those exist)
python3 pack.py nim       # writes art3d/nim3, art3d/who and js/kept/art.js
```

Maps: `-map` red = hair and tails (0 root, 1 tip), green = coat, blue = face; `-bone` red = head, green = arm, tail or jaw.
Joints and the acts (what moves when) are at the top of `js/living.js`. `pack.py` also writes the art into
`js/kept/art.js`, because browsers will not hand separate picture files to the graphics chip on some pages.

`node tools/film_story.js <outdir> <start of a line> <lines> <seconds each>` films part of the story. `node tools/film.js <outdir>` films a short fight frame by frame (serve this folder on port 8137 first), then
`ffmpeg -framerate 30 -i <outdir>/%04d.jpg -c:v libx264 -crf 20 -pix_fmt yuv420p fight.mp4`.
