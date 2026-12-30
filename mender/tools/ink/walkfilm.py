"""Somebody walking on the spot in a film, cut out of its plain background, one picture for each frame of one stride.
    python walkfilm.py frames/f%03d.png first count out_folder [x,y,r of a mark that lies over the picture]
The background is one light grey. A pixel's cover is worked out from how far it is from that grey, but only near the edge of the figure; inside, everything is solid. Loose things on the background (sparkles, marks) are not joined to the figure and fall away.
"""
import sys, os, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
src, first, count, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; spot = [int(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else None; os.makedirs(out, exist_ok=True)
def one(k):
    I = cv2.imread(src % (first + k + 1)).astype(np.float32); h, w = I.shape[:2]; plain = np.abs(I - np.median(I[:60].reshape(-1, 3), 0)).max(-1) < 9
    y, x = np.mgrid[:h, :w].astype(np.float32); q = np.stack([np.ones_like(x), x / w, y / h, (x / w) ** 2, (y / h) ** 2, x * y / w / h], -1); far = cv2.erode(plain.astype(np.uint8), np.ones((9, 9))) > 0; pick = far.ravel().nonzero()[0][::37]; B = np.stack([(q.reshape(-1, 6) @ np.linalg.lstsq(q.reshape(-1, 6)[pick], I[..., c].ravel()[pick], rcond=None)[0]).reshape(h, w) for c in range(3)], -1) # the grey is not quite even
    d = np.abs(I - B).max(-1); solid = d > 60; n, l, st, _ = cv2.connectedComponentsWithStats((d > 34).astype(np.uint8), connectivity=8); body = l == st[1:, 4].argmax() + 1
    # holes in the figure that are background stay open; light things inside it (the scarf, the shine on the armour) are closed
    n, l, st, _ = cv2.connectedComponentsWithStats((~body).astype(np.uint8), connectivity=4); pale = (I.min(-1) > 172) & (I.max(-1) - I.min(-1) < 26); part = np.bincount(l.ravel(), pale.ravel()) / np.maximum(st[:, 4], 1); fill = body | np.isin(l, [i for i in range(1, n) if st[i, 4] < 60000 and part[i] < 0.5])
    fill &= ~(pale & (cv2.dilate((pale & ~body).astype(np.uint8), np.ones((3, 3))) > 0)) # the halo round a hole goes with the hole
    inside = cv2.erode(fill.astype(np.uint8), np.ones((5, 5))) > 0; reach = cv2.dilate(fill.astype(np.uint8), np.ones((3, 3))) > 0
    if spot: # a mark that lies over the picture in one place: where it covers something dark it is painted over from round about
        sx, sy, r = spot; m = np.zeros((h, w), np.uint8); lum = I.max(-1); loc = cv2.medianBlur(lum.astype(np.uint8), 41).astype(np.float32); box = (np.abs(x - sx) < r) & (np.abs(y - sy) < r); m[box & inside & (lum > 62)] = 255
        if m.any(): m = cv2.dilate(m, np.ones((5, 5), np.uint8)) & (inside * 255).astype(np.uint8); I = cv2.inpaint(I.clip(0, 255).astype(np.uint8), m, 5, cv2.INPAINT_TELEA).astype(np.float32)
    # the colour of the ink line or cloth beside each edge pixel: the pixel furthest from the grey within three
    kk = np.ones((5, 5), np.uint8); dmax = cv2.dilate(d * fill, kk); a = np.where(inside, 1, np.where(reach, np.clip(d / np.maximum(np.minimum(dmax, 150), 40), 0, 1), 0)).astype(np.float32); a[a < 0.06] = 0
    F = np.where(a[..., None] > 0.02, (I - B * (1 - a[..., None])) / np.maximum(a[..., None], 0.02), I); F = np.clip(F, 0, 255); O = np.dstack([F, a * 255]).round().astype(np.uint8); cv2.imwrite(os.path.join(out, 'c%02d.png' % k), O); ys, xs = np.where(a > 0.3); return xs.min(), ys.min(), xs.max(), ys.max()
cv2.setNumThreads(1)
with ThreadPoolExecutor(3) as P: R = np.array(list(P.map(one, range(count))))
print('box', R[:, 0].min(), R[:, 1].min(), R[:, 2].max(), R[:, 3].max()); print('lowest', R[:, 3].tolist())
