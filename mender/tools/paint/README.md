# Painted characters

Nim is a set of paintings that move (`js/living.js`). The first three pictures are in `nim/src`: 2 = standing, 3 = portrait, 4 = Firefly Jar.
They were painted with Canva's AI image tool from one chosen portrait, so check Canva's current AI terms before release.

```
pip install numpy scipy pillow matplotlib opencv-python-headless
python3 cut.py nim      # cuts the standing picture out of its plain grey background -> nim/stand.png
python3 maps.py nim     # marks what may move -> nim/*-map.png (red = hair, green = coat, blue = breath)
```

Save the results as WebP in `art3d/nim2/` (maps lossless). Eye and jar positions are at the top of `js/living.js`.
The painted Nim only shows when the page is opened with `#painted` and served over http; opened straight from disk she holds still.

`node tools/film.js <outdir>` films a short fight frame by frame (serve the folder on port 8137 first), then
`ffmpeg -framerate 30 -i <outdir>/%04d.jpg -c:v libx264 -crf 19 -pix_fmt yuv420p fight.mp4`.
