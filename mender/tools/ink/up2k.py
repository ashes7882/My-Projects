"""A drawing that was ordered at 1.5K, enlarged to 2K (1760 wide): up2k.py <in.png> <out.png>. The ink is redrawn by the same little model as in enlarge.py; the clear ground goes its own way, so that no halo comes round the figure. Needs ncnn and esr/models next to enlarge.py (ENLARGE: another copy of it; NCNN: the python that has ncnn)."""
import sys, os, subprocess, tempfile, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
src, out = sys.argv[1:3]; im = Image.open(src); W = 1760; a = None
if im.mode == 'RGBA':
    A = np.asarray(im); a = im.getchannel('A'); solid = A[..., 3] > 200; ix = distance_transform_edt(~solid, return_distances=False, return_indices=True); im = Image.fromarray(A[..., :3][ix[0], ix[1]]) # the colour of the nearest ink runs on into the clear ground
H = round(im.height * W / im.width); t = tempfile.mkdtemp(); im.convert('RGB').save(t + '/a.png'); subprocess.run([os.environ.get('NCNN', sys.executable), os.environ.get('ENLARGE', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'enlarge.py')), t + '/a.png', t + '/b.png'], check=True)
big = Image.open(t + '/b.png').resize((W, H), Image.LANCZOS)
if a is not None: big = big.convert('RGBA'); big.putalpha(a.resize((W, H), Image.LANCZOS))
big.save(out); print(out, big.size, big.mode)
