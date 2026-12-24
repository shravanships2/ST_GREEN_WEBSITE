"""Lays the year's sunlight map (sunmap.py) on the floor of the bare roof render, in the picture's own perspective.
usage: python mapimg.py [out.png]"""
import sys, json
import numpy as np
from PIL import Image, ImageFilter

R = '/home/claude/work/render/h2/'
out = sys.argv[1] if len(sys.argv) > 1 else R + 'final/map.png'
d = np.load(R + 'map.npz'); J = json.load(open(R + 'map.json'))
acc = np.nanmean(d['acc'], axis=0) if False else (d['acc'][0] + d['acc'][1]) / 2      # the two heights of the glass, averaged
ny, nx = acc.shape

# the part under the stair room's roof has no value: take the nearest one, so the edge of the map is clean under the wall
bad = np.isnan(acc)
if bad.any():
    yy, xx = np.nonzero(~bad); val = acc[~bad]
    for j, i in zip(*np.nonzero(bad)):
        k = np.argmin((yy - j) ** 2 + (xx - i) ** 2); acc[j, i] = val[k]

# a smooth texture of the floor, 10 mm a pixel
K = 15
tex = np.array(Image.fromarray((acc * 65535).astype(np.uint16).astype(np.int32), mode='I').resize((nx * K, ny * K), Image.BICUBIC)).astype(float) / 65535.0
tex = np.clip(tex, 0, 1)

LO = 0.55
t = np.clip((tex - LO) / (1 - LO), 0, 1) ** 2.2
STOPS = [(0.00, (52, 80, 108)), (0.30, (88, 122, 124)), (0.60, (170, 172, 118)), (0.84, (232, 196, 106)), (1.00, (246, 200, 92))]
def ramp(t):
    o = np.zeros(t.shape + (3,))
    for (a, ca), (b, cb) in zip(STOPS[:-1], STOPS[1:]):
        m = (t >= a) & (t <= b); f = ((t - a) / (b - a))[m]
        for c in range(3): o[..., c][m] = ca[c] + (cb[c] - ca[c]) * f
    return o
heat = ramp(t)                                           # (H, W, 3), row 0 is the south edge

# the picture's perspective: floor corner -> pixel
bare = np.array(Image.open(R + 'final/bare.png').convert('RGBA')).astype(float)
Hh, Ww = bare.shape[:2]
src = np.array([[0, 0], [nx * K, 0], [nx * K, ny * K], [0, ny * K]], float)                  # (-LX,-LY), (LX,-LY), (LX,LY), (-LX,LY)
dst = np.array([[p[0] * Ww, p[1] * Hh] for p in J['floor']], float)
A = []
for (x, y), (u, v) in zip(dst, src):                    # picture -> texture
    A.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
_, _, Vt = np.linalg.svd(np.array(A)); Hm = Vt[-1].reshape(3, 3)
gx, gy = np.meshgrid(np.arange(Ww) + 0.5, np.arange(Hh) + 0.5)
w = Hm[2, 0] * gx + Hm[2, 1] * gy + Hm[2, 2]
u = (Hm[0, 0] * gx + Hm[0, 1] * gy + Hm[0, 2]) / w; v = (Hm[1, 0] * gx + Hm[1, 1] * gy + Hm[1, 2]) / w
ui = np.clip(u, 0, nx * K - 1.001); vi = np.clip(v, 0, ny * K - 1.001)
i0 = ui.astype(int); j0 = vi.astype(int); fu = (ui - i0)[..., None]; fv = (vi - j0)[..., None]
warp = (heat[j0, i0] * (1 - fu) + heat[j0, i0 + 1] * fu) * (1 - fv) + (heat[j0 + 1, i0] * (1 - fu) + heat[j0 + 1, i0 + 1] * fu) * fv

mask = np.array(Image.open(R + 'final/floor-mask.png').convert('L')).astype(float) / 255.0
inside = ((u > 0) & (u < nx * K) & (v > 0) & (v < ny * K)).astype(float)          # the floor inside the parapet only, not the slab's edge
mask = mask * np.array(Image.fromarray((inside * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(float) / 255.0
rgb = bare[..., :3]
lum = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2])
ref = np.median(lum[mask > 0.9])
ln = np.clip(lum / ref, 0.45, 1.12)[..., None]
KEEP = 0.07                                               # how much of the floor's own light and joints stays in the map
painted = warp * ((1 - KEEP) + KEEP * ln)
m = mask[..., None]
res = bare.copy(); res[..., :3] = rgb * (1 - m) + painted * m
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), 'RGBA').save(out)
print('map picture', out, 'floor share %.3f' % mask.mean())
