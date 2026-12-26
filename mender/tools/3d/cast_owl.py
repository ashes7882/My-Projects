# The Hushwing: a shadow owl with the night sky on its wings. Parts: body, near wing (wa), far wing (wb).
import json
SKB, EYE, HORN = flat('skb', (0.006, 0.005, 0.009), 0.7), emit((1.0, 0.3, 0.014), 2.3), flat('horn', (0.3, 0.28, 0.34), 0.4)
def body(p):
    q = sy(p); d = su(ellip(p, (-1, 0, 24), (10.5, 11.2, 15)), ellip(p, (3.5, 0, 42), (11, 13, 10.2)), 5); d = su(d, ellip(q, (1.5, 4.6, 11.5), (5, 4.2, 6)), 2.5); d = su(d, caps(p, (-7, 0, 14), (-15, 0, 2), 6.0, 3.2) , 3)
    d = su(d, ellip(q, (11.4, 5.4, 49.0), (3.6, 5.2, 1.7)), 1.8); return ss(d, ellip(q, (15.4, 5.8, 43.4), (4.4, 5.0, 5.2)), 1.2)
sc('bod', body, (-21, -16, -2), (18, 16, 56), 0.5, SKB)
for s in (-1, 1): sc('tuf', lambda p, s=s: caps(p, (4, s * 7.5, 49), (0.5, s * 15.5, 62), 3.4, 0.4), (-5, s * 11 - 9, 44), (10, s * 11 + 9, 64), 0.42, SKB); bal((11.0, s * 5.6, 43.6), 4.7, EYE, (0.75, 1, 1.04)); [tb([(4 + 0.6 * k, s * 4.6 + (k - 1) * 2.1, 6.5), (8.5 + 0.5 * k, s * 4.9 + (k - 1) * 2.9, 5.0), (10.4 + 0.5 * k, s * 5.0 + (k - 1) * 3.1, 1.6)], [1.5, 1.2, 0.2], HORN, 12) for k in range(3)]
tb([(12.4, 0, 43.0), (15.8, 0, 41.2), (17.4, 0, 38.0), (16.4, 0, 35.2)], [2.3, 2.1, 1.2, 0.2], HORN, 20)
W = {-1: [(-1, -8, 34), (-4, -20, 47), (-7, -33, 52), (-10, -47, 46)], 1: [(-1, 8, 34), (-4, 20, 47), (-7, 33, 52), (-10, 47, 46)]}
for s, nm in ((-1, 'wa'), (1, 'wb')):
    P = [Vector(v) for v in W[s]]; R_ = (4.6, 4.2, 3.2, 1.2); wf = lambda p, P=P: np.minimum.reduce([caps(p * np.array((1.6, 1, 1)), P[i] * 1 if 0 else Vector((P[i].x * 1.6, P[i].y, P[i].z)), Vector((P[i + 1].x * 1.6, P[i + 1].y, P[i + 1].z)), R_[i], R_[i + 1]) for i in range(3)]) / 1.3
    ys = sorted((P[0].y, P[-1].y)); sc(nm, wf, (-16, ys[0] - 6, 26), (6, ys[1] + 6, 60), 0.5, SKB)
json.dump({'wa': W[-1], 'wb': W[1], 'head': [3.5, 0, 42], 'beak': [15, 0, 40], 'eyes': [[11.0, -5.6, 43.6], [11.0, 5.6, 43.6]]}, open(out + '.cub.json', 'w')); CAM.update(az=-30, el=6); LIGHT.update(rim=560, key=250)
