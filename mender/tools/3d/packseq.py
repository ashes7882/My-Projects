# Packs an animation. Usage: packseq.py frames_dir ../../art3d/name
import sys, glob, os
from PIL import Image
os.makedirs(sys.argv[2], exist_ok=True); n = 0
for f in sorted(glob.glob(sys.argv[1] + '/*.png')): p = os.path.join(sys.argv[2], os.path.basename(f)[:-4] + '.webp'); Image.open(f).convert('RGBA').save(p, 'WEBP', quality=80, alpha_quality=85, method=6); n += os.path.getsize(p)
print(sys.argv[2], round(n / 1e6, 2), 'MB')
