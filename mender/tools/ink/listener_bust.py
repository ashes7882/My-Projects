"""The Listener, close up: python listener_bust.py <folder with listener.png (2K)>   ->   art3d/nim3/listenerf*.webp. Head, fins and chest as one picture; what the water moves is in the map, what turns with the head in the bone."""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import folk as F
from PIL import Image
d = F.WHO['listener']; im = cv2.imread(sys.argv[1].rstrip('/') + '/listener.png', -1); h, w = im.shape[:2]; im[..., 3] = F.lone(im[..., 3], 220); im = F.rim(F.light(im, 0.84), 'listener'); x0, y0, x1, y1, k = 330, 0, 1470, 930, 0.80; Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
a = im[..., 3].astype(np.float32); fade = np.clip((930 - Y) / 190, 0, 1) * np.clip((X - 330) / 120, 0, 1) * np.clip((1470 - X) / 120, 0, 1); im[..., 3] = (a * fade).astype(np.uint8); F.save(F.small(im[y0:y1, x0:x1], k), F.D + 'listenerf', 90)
cloth = np.zeros((h, w), np.float32)
for P, c, r0, r1, m in [([(980, 0), (1470, 0), (1470, 660), (1000, 640)], (880, 320), 120, 520, 1.0), ([(480, 440), (720, 470), (720, 700), (480, 700)], (790, 430), 60, 260, .9), ([(430, 240), (760, 240), (760, 480), (560, 480)], (800, 380), 60, 380, .35), ([(700, 20), (1000, 20), (1000, 260), (700, 260)], (860, 300), 70, 280, .8)]: cloth = np.maximum(cloth, F.soft(P, (h, w), 14) * np.clip((np.hypot(X - c[0], Y - c[1]) - r0) / (r1 - r0), 0, 1) ** 1.2 * m)
skull = F.soft(d['skull'], (h, w), 20) * np.clip((np.hypot(X - 830, Y - 540) - 40) / 160, 0, 1); W, H = round((x1 - x0) * k), round((y1 - y0) * k); z = np.zeros((H // 4, W // 4), np.float32); s4 = lambda q: cv2.resize(q[y0:y1, x0:x1], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
for q, v in (('-map', (z, s4(cloth), z)), ('-bone', (s4(skull), z, z))): Image.fromarray((np.dstack(v) * 255).clip(0, 255).astype(np.uint8)).save(F.D + 'listenerf' + q + '.webp', lossless=True)
print(W, H, 'neck', round((830 - x0) * k), round(540 * k), 'splinter', round((808 - x0) * k), round(640 * k), os.path.getsize(F.D + 'listenerf.webp') // 1024, 'KB')
