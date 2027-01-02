"""A painted place for a fight: python arena_paint.py <folder with the paintings> <out folder> [place ...]   ->   <place>.json and <place>.webp, for arena_book.py
The painting is a portrait (3:4), empty in the middle, seen from high up, with straight lines on the floor that run to one point. js/arena.js lays it onto the floor and the walls of a simple room.
What has to be read off the painting, as parts of its height and width: hor: the row where the lines of the floor would meet (it may be above the top edge: less than 0), vx: and in which column. base: the row where the end wall stands on the floor. side: [row, left, right], where the side walls stand on the floor at that row. foe: the row for the enemies.
The lamps in it are found by themselves: every small, warm, bright spot gets a glow that flickers.
"""
import sys, json, numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as G, label, center_of_mass, sum as total
PLACES = {
 'loft': dict(pic='loft2', hor=-0.039, vx=0.488, base=0.312, side=[0.60, 0.02, 0.97], foe=0.395),
 'hall': dict(pic='hall2', hor=-0.20, vx=0.485, base=0.262, side=[0.60, 0.05, 0.97], foe=0.385),
 'cellar': dict(pic='cellar1', hor=0.198, vx=0.497, base=0.262, side=[0.60, 0.02, 0.98], foe=0.420, flow=1),
 'lamp': dict(pic='lamp1', hor=0.18, vx=0.501, base=0.306, side=[0.47, 0.0, 1.0], foe=0.440),
 # chapter 2
 'wood': dict(pic='wood', hor=0.12, vx=0.50, base=0.235, side=[0.60, 0.05, 0.95], foe=0.395),
 'den': dict(pic='den', hor=0.06, vx=0.50, base=0.375, side=[0.60, 0.05, 0.95], foe=0.415),
 'pondside': dict(pic='pondside', hor=0.125, vx=0.505, base=0.185, side=[0.60, 0.0, 1.0], foe=0.372),
 'storm': dict(pic='storm', hor=0.035, vx=0.50, base=0.40, side=[0.60, 0.16, 0.84], foe=0.430),
 'thinice': dict(pic='thinice', hor=0.16, vx=0.50, base=0.265, side=[0.60, 0.0, 1.0], foe=0.410),
 'camp': dict(pic='camp', hor=0.10, vx=0.50, base=0.385, side=[0.60, 0.03, 0.97], foe=0.415),
 'hollow': dict(pic='hollow', hor=0.15, vx=0.50, base=0.36, side=[0.60, 0.07, 0.93], foe=0.400),
 # chapter 3
 'village': dict(pic='village', hor=0.20, vx=0.505, base=0.305, side=[0.60, 0.0, 0.97], foe=0.415),
 'forge': dict(pic='forge', hor=-0.08, vx=0.50, base=0.315, side=[0.60, 0.05, 0.93], foe=0.390, flow=0.4),
 'pass': dict(pic='pass', hor=0.27, vx=0.50, base=0.37, side=[0.60, 0.0, 1.0], foe=0.418),
 'road': dict(pic='queenroad', hor=0.21, vx=0.50, base=0.31, side=[0.60, 0.08, 0.92], foe=0.425),
 'lake': dict(pic='lake', hor=0.16, vx=0.51, base=0.215, side=[0.60, 0.0, 1.0], foe=0.405),
 'street': dict(pic='street', hor=0.17, vx=0.50, base=0.255, side=[0.60, 0.02, 0.95], foe=0.410),
 'stairs': dict(pic='stairs', hor=0.16, vx=0.495, base=0.265, side=[0.60, 0.0, 1.0], foe=0.405),
 'throne': dict(pic='throne', hor=0.08, vx=0.50, base=0.395, side=[0.60, 0.17, 0.82], foe=0.425),
 # chapter 4
 'grass': dict(pic='grass', hor=0.14, vx=0.51, base=0.225, side=[0.60, 0.0, 1.0], foe=0.400),
 'square': dict(pic='square', hor=0.14, vx=0.50, base=0.275, side=[0.60, 0.0, 1.0], foe=0.400),
 'bridge': dict(pic='bridge', hor=0.18, vx=0.50, base=0.285, side=[0.60, 0.22, 0.78], foe=0.410),
 'under': dict(pic='under', hor=0.22, vx=0.50, base=0.435, side=[0.60, 0.19, 0.82], foe=0.446),
 'rooftop': dict(pic='rooftop', hor=0.09, vx=0.50, base=0.395, side=[0.60, 0.22, 0.79], foe=0.405),
 'laundry': dict(pic='laundry', hor=0.05, vx=0.50, base=0.265, side=[0.60, 0.11, 0.88], foe=0.400),
 'mirrors': dict(pic='mirrors', hor=0.23, vx=0.50, base=0.345, side=[0.60, 0.0, 1.0], foe=0.400),
 'lamproom': dict(pic='lamproom_empty', hor=0.17, vx=0.50, base=0.405, side=[0.60, 0.03, 0.97], foe=0.411),
 'towertop': dict(pic='towertop_light', hor=0.13, vx=0.505, base=0.28, side=[0.60, 0.07, 0.97], foe=0.41),
 'cells': dict(pic='cells', hor=0.05, vx=0.50, base=0.225, side=[0.60, 0.03, 0.97], foe=0.395),
 # chapter 5
 'tideroad': dict(pic='tideroad', hor=0.09, vx=0.50, base=0.165, side=[0.60, 0.0, 1.0], foe=0.385),
 'harbour': dict(pic='harbour', hor=0.08, vx=0.50, base=0.315, side=[0.60, 0.25, 0.75], foe=0.435),
 'wreck': dict(pic='wreck', hor=0.28, vx=0.50, base=0.385, side=[0.60, 0.0, 1.0], foe=0.455),
 'listening': dict(pic='listening', hor=0.09, vx=0.505, base=0.365, side=[0.60, 0.20, 0.79], foe=0.440, lamps=[(.323, .398), (.293, .432), (.276, .455), (.233, .490), (.210, .561), (.146, .638), (.681, .396), (.707, .432), (.730, .462), (.767, .492), (.768, .560), (.844, .655)]), # only the candles: the brass shines as well
 'church': dict(pic='church2', hor=0.03, vx=0.508, base=0.315, side=[0.60, 0.14, 0.87], foe=0.415), # church_floor.py
 'breakwater': dict(pic='breakwater', hor=0.12, vx=0.505, base=0.255, side=[0.60, 0.03, 0.97], foe=0.400),
 'bellbridge': dict(pic='bellbridge', hor=0.215, vx=0.503, base=0.275, side=[0.60, 0.0, 1.0], foe=0.420, lamps=[(.045, .305), (.13, .275), (.93, .188), (.855, .275), (.26, .266), (.818, .26)]),
 'choir': dict(pic='choir', hor=0.13, vx=0.505, base=0.365, side=[0.60, 0.04, 0.97], foe=0.455, lamps=[(.218, .336), (.26, .365), (.07, .515), (.782, .333), (.733, .36), (.936, .515)]),
 'seagate': dict(pic='seagate', hor=0.13, vx=0.50, base=0.255, side=[0.60, 0.05, 0.95], foe=0.410, lamps=[(.5, .206)]),
 'deep': dict(pic='deep', hor=0.08, vx=0.50, base=0.205, side=[0.60, 0.02, 0.98], foe=0.405, lamps=[(.307, .192), (.736, .199), (.818, .33), (.022, .555), (.905, .453)]),
}
if __name__ == '__main__':
    SRC, OUT = [q.rstrip('/') + '/' for q in sys.argv[1:3]]
    for n in sys.argv[3:] or PLACES:
        P = dict(PLACES[n]); own = P.pop('lamps', None); im = Image.open(SRC + P.pop('pic') + '.png').convert('RGB'); P['asp'] = round(im.width / im.height, 4); im = im.resize((1248, round(1248 / P['asp'])), Image.LANCZOS); im.save(OUT + n + '.webp', quality=80, method=6)
        a = np.asarray(im.resize((624, round(624 / P['asp'])), Image.LANCZOS), np.float32) / 255; h, w = a.shape[:2]; l = a @ (0.3, 0.59, 0.11); hot = G(((l > 0.74) & (a[..., 0] - a[..., 2] > 0.20)).astype(np.float32), 1.0) > 0.4; m, k = label(hot); size = total(hot, m, range(1, k + 1)); C = center_of_mass(hot, m, range(1, k + 1)); L = []
        for i in np.argsort(-size)[:60]:
            y, x = C[i]; r = (size[i] / 3.14) ** 0.5
            if size[i] < 5 or (y / h > P['base'] and l[int(y), int(x)] < 0.8 and size[i] > 900): continue # shine on the floor is no lamp
            if any(abs(x / w - q[0]) + abs(y / h - q[1]) < 0.02 for q in L): continue
            L.append([round(x / w, 4), round(y / h, 4), round(min(0.10, 0.012 + 3.0 * r / h), 4), round(float(min(0.42, 0.16 + r / 40)), 3)])
        if own: L = [[x, y, 0.020, 0.215] for x, y in own]
        json.dump(dict(paint=P, spots=L[:36]), open(OUT + n + '.json', 'w')); print(n, len(L), 'lamps', os.path.getsize(OUT + n + '.webp') // 1024, 'KB')
