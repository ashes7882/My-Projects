# Trims nothing, so every pose keeps the same framing. Usage: pack.py in.png out.webp
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGBA'); im.save(sys.argv[2], 'WEBP', quality=86, alpha_quality=92, method=6); print(sys.argv[2], im.size)
