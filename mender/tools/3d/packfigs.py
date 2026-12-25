# Packs standing figures and close-ups, and writes their sizes into the game. Usage: packfigs.py figures_dir busts_dir odo.png moth.png
import sys, os, re, json
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = here + '/../..'; figs, busts, odo, moth = sys.argv[1:5]
# k: how tall it stands beside a hero; face: centre and width of the portrait crop, against the picture
INFO = dict(odo=(1.0, (0.56, 0.16, 0.5)), moth=(1.12, (0.4, 0.15, 0.5)), wren=(0.96, (0.52, 0.25, 0.46)), pell=(0.98, (0.62, 0.2, 0.52)), quill=(1.12, (0.62, 0.285, 0.46)), quill0=(1.12, (0.62, 0.285, 0.46)),
  nim=(1.12, (0.5, 0.13, 0.42)), fib=(0.8, (0.5, 0.6, 0.9)), whopper=(1.05, (0.5, 0.62, 0.8)), pruett=(1.06, (0.5, 0.18, 0.5)), stranger=(0.8, (0.5, 0.2, 0.5)),
  rat=(0.58, (0.78, 0.36, 0.44)), slime=(0.72, (0.5, 0.55, 0.8)), bat=(0.5, (0.5, 0.42, 0.34)), spider=(0.66, (0.6, 0.42, 0.44)), ghost=(1.0, (0.5, 0.26, 0.62)), bones=(1.12, (0.42, 0.28, 0.44)), hexer=(1.08, (0.5, 0.24, 0.5)), mimic=(0.82, (0.55, 0.3, 0.9)), ogre=(1.0, (0.62, 0.25, 0.5)), castellan=(1.12, (0.56, 0.2, 0.44)), castellan2=(1.14, (0.62, 0.27, 0.46)), chest=(0.74, (0.5, 0.5, 1.02)), chestOpen=(0.86, (0.5, 0.55, 1.05)), grave=(0.78, (0.5, 0.45, 0.8)),
  inkling=(0.78, (0.5, 0.62, 0.7)), comma=(0.8, (0.6, 0.3, 0.7)), foldbat=(0.5, (0.5, 0.3, 0.3)), hatch=(0.68, (0.55, 0.45, 0.42)), squid=(0.94, (0.48, 0.42, 0.66)), footnote=(0.86, (0.62, 0.72, 0.5)), copygate=(1.0, (0.5, 0.45, 0.8)), proof=(1.12, (0.45, 0.24, 0.6)), bookworm=(1.12, (0.46, 0.22, 0.56)), copyist=(1.18, (0.53, 0.27, 0.42)), copyist2=(1.18, (0.53, 0.27, 0.42)), linnet=(0.98, (0.5, 0.18, 0.5)), traveller=(1.02, (0.5, 0.2, 0.55)))
def trim(p): a = Image.open(p).convert('RGBA'); return a.crop(Image.fromarray(((np.array(a)[..., 3] > 8) * 255).astype(np.uint8)).getbbox())
os.makedirs(root + '/art3d/who', exist_ok=True); os.makedirs(root + '/art3d/bust', exist_ok=True); rows, total = [], 0
for n, (k, face) in INFO.items():
    p = odo if n == 'odo' else moth if n == 'moth' else '%s/%s.png' % (figs, n)
    if not os.path.exists(p): print('missing', n); continue
    a = trim(p)
    if n == 'odo': # a dwarf's legs are short: the picture is squeezed below the belt
        cut = int(a.height * 0.56); low = a.crop((0, cut, a.width, a.height)); low = low.resize((a.width, int(low.height * 0.7)), Image.LANCZOS); b = Image.new('RGBA', (a.width, cut + low.height)); b.paste(a.crop((0, 0, a.width, cut)), (0, 0)); b.paste(low, (0, cut)); a = b
    s = min(1, 640 / a.height, 620 / a.width); a = a.resize((round(a.width * s), round(a.height * s)), Image.LANCZOS) if s < 1 else a; out = '%s/art3d/who/%s.webp' % (root, n); a.save(out, 'WEBP', quality=86, alpha_quality=90, method=6); total += os.path.getsize(out); rows.append("    %s: { h: %.3f, k: %s, face: %s }," % (n, a.height / a.width, k, json.dumps(face)))
p = root + '/js/scene.js'; s = open(p).read(); s = re.sub(r'/\*FIGS\*/.*?/\*END\*/', lambda m: '/*FIGS*/{\n' + '\n'.join(rows) + '\n  }/*END*/', s, count=1, flags=re.S); open(p, 'w').write(s)
# close-ups: where the face is, and how large to show it
BUST = dict(wren=((0.5, 0.42), 1.75, 1), pell=((0.55, 0.36), 1.75, 1), quill=((0.55, 0.4), 1.75, 1), castellan=((0.5, 0.36), 1.75, 1), castellan2=((0.5, 0.42), 1.85, 1), copyist=((0.5, 0.42), 1.85, 1), copyist2=((0.5, 0.42), 1.85, 1)); fr = []
if os.path.exists(here + '/busts.json'): BUST.update({k: (tuple(v[0]), v[1], v[2]) for k, v in json.load(open(here + '/busts.json')).items()})
for n, (f, size, look) in BUST.items():
    p = '%s/%s.png' % (busts, n)
    if not os.path.exists(p): print('missing close-up', n); continue
    a = trim(p); out = '%s/art3d/bust/%s.webp' % (root, n); a.save(out, 'WEBP', quality=86, alpha_quality=90, method=6); total += os.path.getsize(out); fr.append("    %s: { face: [%s, %s], size: %s, look: %s }," % (n, f[0], f[1], size, look))
p = root + '/js/cutin3d.js'; s = open(p).read(); s = re.sub(r'/\*FACES\*/.*?/\*END\*/', lambda m: '/*FACES*/{\n' + '\n'.join(fr) + '\n  }/*END*/', s, count=1, flags=re.S); open(p, 'w').write(s); print(len(rows), 'figures,', len(fr), 'close-ups,', round(total / 1e6, 2), 'MB')
