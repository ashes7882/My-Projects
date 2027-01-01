"""The near ground of a place and what is behind it, as two pictures, so that the ground can pass faster: python stroll.py   ->   art3d/room/frostpond-near.webp and -far.webp
It is cut along the bank of the pond, and ends before the two big trees: js/scene.js puts it next to its own mirror picture, over and over.
"""
import os, numpy as np, cv2
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art3d/room/'); I = cv2.imread(R + 'frostpond.webp'); X0, X1, Y0 = 136, 1078, 860; g = cv2.GaussianBlur(cv2.cvtColor(I, cv2.COLOR_BGR2GRAY), (0, 0), 2).astype(np.float32)
bank = np.array([870 + int(np.argmin(g[870:935, x])) for x in range(X0, X1)], np.float32); bank = np.array([np.median(bank[max(0, i - 40):i + 41]) for i in range(len(bank))]); bank = cv2.GaussianBlur(bank[None], (0, 0), 24)[0]
P = I[Y0:, X0:X1]; y = np.arange(P.shape[0])[:, None] + Y0; a = np.clip((y - (bank[None] - 7)) / 5, 0, 1); Image.fromarray(cv2.cvtColor(np.dstack([P, (a * 255).astype(np.uint8)]), cv2.COLOR_BGRA2RGBA)).save(R + 'frostpond-near.webp', quality=84, method=6); 
# behind: down to just below the bank. The moon is taken out: it would come past again and again, and a moon does not do that
F = I[:960].astype(np.float32); yy, xx = np.mgrid[:960, :1200]; disc = (np.hypot(xx - 678, yy - 238) < 112); pale = (F.min(-1) > 118) & (F.max(-1) - F.min(-1) < 74); m = cv2.dilate((disc & pale).astype(np.uint8), np.ones((7, 7))) * disc; sky = np.float32([168, 76, 58]) * (0.80 + 0.35 * (yy / 400).clip(0, 1))[..., None]; soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None]; F = F * (1 - soft) + sky * soft; F = cv2.resize(F, (900, 720), interpolation=cv2.INTER_AREA)
Image.fromarray(cv2.cvtColor(F.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).save(R + 'frostpond-far.webp', quality=82, method=6); print([os.path.getsize(R + 'frostpond-%s.webp' % n) // 1024 for n in ('near', 'far')], 'KB')
