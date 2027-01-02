"""The Tide Stalker was as grey as the road it stands on. This gives it the colour of deep water, darker shadows and brighter edges: python stalker_tone.py <folder with the pictures as they were>   ->   art3d/nim3/stalker*.webp and art3d/who/stalker.webp. Then pack.py's book()."""
import sys, os, numpy as np
from PIL import Image
from matplotlib.colors import rgb_to_hsv, hsv_to_rgb
SRC = sys.argv[1].rstrip('/') + '/'; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art3d/')
for f in sorted(os.listdir(SRC)):
    im = Image.open(SRC + f).convert('RGBA'); A = np.asarray(im).astype(np.float32) / 255; h, s, v = np.moveaxis(rgb_to_hsv(A[..., :3]), -1, 0); warm = ((h < 0.14) | (h > 0.95)) & (s > 0.35) # its eyes and the sea shells stay as they are
    t = np.clip((v - 0.10) / 0.62, 0, 1); t = t * t * (3 - 2 * t); v2 = 0.04 + 0.86 * (0.35 * np.clip(v * 1.25, 0, 1) + 0.65 * t); s2 = np.clip(0.30 + s * 1.15, 0, 0.82) * (1 - 0.55 * np.clip((v2 - 0.72) / 0.28, 0, 1)); h2 = 0.475 + 0.045 * (1 - v2)
    C = hsv_to_rgb(np.dstack([np.where(warm, h, h2), np.where(warm, s, s2), np.where(warm, v, v2)]).clip(0, 1)); C = C * 0.74 + A[..., :3] * 0.26; Image.fromarray((np.dstack([C, A[..., 3]]).clip(0, 1) * 255).round().astype(np.uint8)).save(R + ('who/' if f.startswith('who-') else 'nim3/') + f.replace('who-', ''), quality=89, method=6); print(f, im.size)
