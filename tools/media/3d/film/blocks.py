"""Cast concrete blocks as they look on a real roof: worn and chipped edges, a hand-trowelled top that falls away from the
pillar, faces that are not quite flat, a little slurry spread at the foot. Built as a distance field and meshed.
  python3 blocks.py            writes block_a.npz (under the Pre-GI pillar) and block_b.npz (under the ZAM pillar), mm, origin at the foot centre
"""
import numpy as np, sys
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes

VOX = 1.4
HX, HY, H = 125.0, 130.0, 130.0


def lattice(shape_mm, cell, seed):
    n = [int(np.ceil(s / cell)) + 4 for s in shape_mm]
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def smooth(shape, org, cell, seed):
    """Smooth 3D noise (about unit variance) with features of `cell` mm on the voxel grid."""
    dims = [s * VOX for s in shape]
    L = lattice(dims, cell, seed)
    ax = [np.arange(s, dtype=np.float32) * VOX / cell + 1.0 for s in shape]
    # separable cubic B-spline style interpolation through repeated 1-D resampling
    out = L
    for a in range(3):
        c = ax[a]; i = np.floor(c).astype(int); f = c - i
        w = [(1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6, (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6]
        acc = None
        for k in range(4):
            t = np.take(out, np.clip(i - 1 + k, 0, out.shape[a] - 1), axis=a)
            sh = [1, 1, 1]; sh[a] = len(c)
            t = t * w[k].reshape(sh).astype(np.float32)
            acc = t if acc is None else acc + t
        out = acc
    return (out - out.mean()) / out.std()


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def section_distance(x, y, D, B, lip, y0):
    """Distance in plan to the C section (web at y = y0, open to +y)."""
    segs = [((-D / 2, y0), (D / 2, y0)), ((-D / 2, y0), (-D / 2, y0 + B)), ((D / 2, y0), (D / 2, y0 + B))]
    if lip:
        segs += [((-D / 2, y0 + B), (-D / 2 + lip, y0 + B)), ((D / 2, y0 + B), (D / 2 - lip, y0 + B))]
    d = None
    for (ax, ay), (bx, by) in segs:
        vx, vy = bx - ax, by - ay; L2 = vx * vx + vy * vy
        t = np.clip(((x - ax) * vx + (y - ay) * vy) / L2, 0, 1)
        q = np.hypot(x - ax - t * vx, y - ay - t * vy)
        d = q if d is None else np.minimum(d, q)
    return d


def block(seed, sec):
    lo = np.array([-HX - 26, -HY - 26, -8.0]); hi = np.array([HX + 26, HY + 26, H + 16.0])
    shape = tuple(int(np.ceil((hi[i] - lo[i]) / VOX)) for i in range(3))
    x = (lo[0] + np.arange(shape[0]) * VOX).astype(np.float32)[:, None, None]
    y = (lo[1] + np.arange(shape[1]) * VOX).astype(np.float32)[None, :, None]
    z = (lo[2] + np.arange(shape[2]) * VOX).astype(np.float32)[None, None, :]
    N = lambda cell, s: smooth(shape, lo, cell, seed * 100 + s)
    n90, n40, n22, n10, n5 = N(90, 1), N(40, 2), N(22, 3), N(10, 4), N(5, 5)
    # the hand-trowelled top: falls away from the pillar, a few passes of the trowel still visible
    ds = section_distance(x, y, *sec)
    fall = 1.8 * np.clip(np.maximum(np.abs(x) / HX, np.abs(y) / HY), 0, 1.2) ** 1.6
    ang = 0.5 * seed
    trowel = 0.45 * np.sin((x * np.cos(ang) + y * np.sin(ang)) / 13.0 + 1.3 * n40) * np.clip(0.6 + 0.5 * n90, 0, 1)
    collar = 3.6 * np.exp(-(np.clip(ds, 0, None) / 7.0) ** 2) * np.clip(0.75 + 0.35 * n22, 0.2, 1.4)
    ztop = H + 1.6 - fall + 1.0 * n90 + 0.5 * n40 + trowel + collar
    zz = z - (ztop - H) * np.clip(z / H, 0, 1)
    # faces lean in a little towards the top and bulge a little in the middle
    k = np.clip(z / H, 0, 1)
    ex = HX - 2.2 * k + 1.0 * np.sin(np.pi * k) + 0.8 * n90; ey = HY - 2.2 * k + 1.0 * np.sin(np.pi * k) + 0.8 * n40
    r = np.clip(3.4 + 2.2 * n40 + 1.6 * n22 + 2.2 * k, 1.6, 13.0)
    qx = np.abs(x) - (ex - r); qy = np.abs(y) - (ey - r); qz = np.abs(zz - H / 2) - (H / 2 - r)
    d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - r
    # chipped edges
    rng = np.random.default_rng(seed)
    for i in range(34):
        e = rng.integers(0, 3); R = float(rng.uniform(5, 15)) * (1.5 if rng.random() < 0.15 else 1.0); dep = float(rng.uniform(1.0, 3.6)) * (R / 10.0) ** 0.5
        sx, sy = rng.choice([-1, 1]), rng.choice([-1, 1])
        if e == 0: c = np.array([rng.uniform(-HX, HX), sy * HY, H]); out = np.array([0, sy, 1.0])
        elif e == 1: c = np.array([sx * HX, rng.uniform(-HY, HY), H]); out = np.array([sx, 0, 1.0])
        else: c = np.array([sx * HX, sy * HY, rng.uniform(10, H)]); out = np.array([sx, sy, 0.25])
        out = out / np.linalg.norm(out); c = c - out * 3.0 + out * (R - dep)
        i0 = np.maximum(((c - R - 3 - lo) / VOX).astype(int), 0); i1 = np.minimum(((c + R + 3 - lo) / VOX).astype(int) + 1, shape)
        if np.any(i1 <= i0): continue
        sl = tuple(slice(a, b) for a, b in zip(i0, i1))
        s = np.sqrt((x[sl[0]] - c[0]) ** 2 + (y[:, sl[1]] - c[1]) ** 2 + (z[:, :, sl[2]] - c[2]) ** 2) - R + 1.1 * n10[sl] + 0.6 * n5[sl]
        d[sl] = np.maximum(d[sl], -s)
    # slurry at the foot
    spread = 7.0 + 6.0 * np.clip(n40, -1, 2) + 3.0 * n22
    qx = np.abs(x) - (HX + spread); qy = np.abs(y) - (HY + spread); qz = z - 2.2 - 0.6 * n22
    sk = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz * 1.0, 0) ** 2) + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0)
    d = smin(d, sk, 5.0)
    # the skin of the concrete
    d = d + 0.34 * n22 + 0.22 * n10 + 0.12 * n5
    # some bigger air holes on the sides
    for i in range(30):
        f = rng.integers(0, 4); R = float(rng.uniform(0.9, 2.3))
        u = rng.uniform(-0.92, 0.92); w = rng.uniform(8, H - 10)
        c = {0: (u * HX, -HY + 0.5, w), 1: (u * HX, HY - 0.5, w), 2: (HX - 0.5, u * HY, w), 3: (-HX + 0.5, u * HY, w)}[int(f)]
        c = np.array(c); i0 = np.maximum(((c - R - 2 - lo) / VOX).astype(int), 0); i1 = np.minimum(((c + R + 2 - lo) / VOX).astype(int) + 1, shape)
        sl = tuple(slice(a, b) for a, b in zip(i0, i1))
        s = np.sqrt((x[sl[0]] - c[0]) ** 2 + (y[:, sl[1]] - c[1]) ** 2 + (z[:, :, sl[2]] - c[2]) ** 2) - R
        d[sl] = np.maximum(d[sl], -s)
    v, f, nrm, _ = marching_cubes(d, 0.0, spacing=(VOX, VOX, VOX))
    v = v + lo[None]
    return v.astype(np.float32), f.astype(np.int32)


if __name__ == '__main__':
    for name, seed, sec in (('a', 3, (75, 40, 15, -20.0)), ('b', 7, (160, 60, 0, -30.0))):
        v, f = block(seed, sec)
        np.savez('block_%s.npz' % name, v=v, f=f); print(name, v.shape, f.shape, v.min(0), v.max(0)); sys.stdout.flush()
