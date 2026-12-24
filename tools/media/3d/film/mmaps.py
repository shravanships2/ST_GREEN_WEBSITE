"""Close surface maps round the scratch, 64 x 64 mm at 0.04 mm, centred on it: pregi_fresh, zam_fresh, zam_clean, pregi_clean
(<name>_col sRGB, _orm metal/rough/aniso, _nrm tangent normal, 16 bit).  python3 mmaps.py"""
import numpy as np, cv2, json, sys
RES = 0.04; HALF = 32.0; W = H = int(2 * HALF / RES)
xs = (-HALF + (np.arange(W) + 0.5) * RES).astype(np.float32); ys = (HALF - (np.arange(H) + 0.5) * RES).astype(np.float32)
X, Y = np.meshgrid(xs, ys)
TH = np.radians(24.0); SL = 23.0                       # the scratch rises to the right by 24 degrees, 46 mm long


def s_d(X, Y):
    s = X * np.cos(TH) + Y * np.sin(TH); d = -X * np.sin(TH) + Y * np.cos(TH)
    c = 0.24 * np.sin(2 * np.pi * s / 31.0 + 0.6) + 0.07 * np.sin(2 * np.pi * s / 9.7 + 2.1) + 0.0016 * s * s
    return s, d - c
def hw(s):
    t = np.sqrt(np.clip(1 - np.abs(s / SL) ** 3.2, 0, 1)); return np.maximum((1.02 + 0.13 * np.sin(2 * np.pi * s / 17.0 + 1.3) + 0.06 * np.sin(2 * np.pi * s / 5.3 + 0.4)) * t, 1e-3)


HAIRS = [(-2.1, -15, 9, 0.17), (2.0, -4, 17, 0.20), (2.75, 2, 15, 0.11), (-3.0, -8, 2, 0.10), (3.6, 6, 13, 0.08)]     # finer lines beside the main one: offset, from, to, half width


def nz(cell, seed, ax=1.0, ay=1.0):
    cw = int(np.ceil(2 * HALF / (cell * ax))) + 3; ch = int(np.ceil(2 * HALF / (cell * ay))) + 3; r = np.random.default_rng(seed)
    a = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), max(0.6, cell / RES * 0.5)) if cw >= W or ch >= H else cv2.resize(r.standard_normal((ch, cw)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return (a - a.mean()) / (a.std() + 1e-9)
def fbm(cell, seed, o=4, g=0.5, ax=1.0, ay=1.0):
    out = 0; t = 0; a = 1.0
    for i in range(o): out = out + a * nz(cell / 2 ** i, seed + 101 * i, ax, ay); t += a; a *= g
    return out / t
def n01(a, lo=1, hi=99): p0, p1 = np.percentile(a[::8, ::8], [lo, hi]); return np.clip((a - p0) / (p1 - p0), 0, 1).astype(np.float32)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return (t * t * (3 - 2 * t)).astype(np.float32)


def cells(step, seed):
    im = np.full((H, W), 255, np.uint8); r = np.random.default_rng(seed); pts = []
    for gy in np.arange(-HALF - step, HALF + step, step):
        for gx in np.arange(-HALF - step, HALF + step, step):
            px = gx + r.uniform(-0.46, 0.46) * step; py = gy + r.uniform(-0.46, 0.46) * step; c = int((px + HALF) / RES); q = int((HALF - py) / RES)
            if 0 <= c < W and 0 <= q < H: im[q, c] = 0; pts.append((q, c))
    _, lab = cv2.distanceTransformWithLabels(im, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); return lab, pts


# ---------------------------------------------------------------- the two coatings
def pregi():
    lab0, pts = cells(5.2, 3); n = int(lab0.max()) + 1; cx = np.zeros(n, np.float32); cy = np.zeros(n, np.float32)
    for q, c in pts: cx[lab0[q, c]] = xs[c]; cy[lab0[q, c]] = ys[q]
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    lab = cv2.remap(lab0.astype(np.float32), gx + (nz(1.6, 21) * 0.16 + nz(0.35, 22) * 0.07) / RES, gy + (nz(1.6, 23) * 0.16 + nz(0.35, 24) * 0.07) / RES, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT).astype(np.int32)
    r = np.random.default_rng(5); tx = r.normal(0, 0.034, n).astype(np.float32); ty = r.normal(0, 0.034, n).astype(np.float32); gl = r.uniform(0, 1, n).astype(np.float32); br = r.uniform(0, 1, n).astype(np.float32)
    th = r.uniform(0, np.pi / 3, n).astype(np.float32); lm = r.uniform(0.15, 0.26, n).astype(np.float32); ph = r.uniform(0, 6.28, n).astype(np.float32); fa = r.uniform(0.022, 0.060, n).astype(np.float32)
    dx = X - cx[lab]; dy = Y - cy[lab]; phi = np.arctan2(dy, dx) + 0.30 * nz(1.3, 25) + 0.10 * nz(0.4, 26); t0 = th[lab]; k = np.round((phi - t0) / (np.pi / 3)); pq = t0 + k * (np.pi / 3); ax, ay = np.cos(pq), np.sin(pq)
    wq = -dx * ay + dy * ax; lq = dx * ax + dy * ay; side = np.tanh(wq / 0.12); f = fa[lab] * (0.45 + 0.9 * np.abs(np.sin(k * 12.9898 + lab * 78.233))) * (0.75 + 0.35 * nz(1.1, 27))
    sx = tx[lab] + f * side * (-ay); sy = ty[lab] + f * side * ax; vein = np.cos(2 * np.pi * (np.abs(wq) * 0.5 - lq * 0.866) / lm[lab] + ph[lab])
    sx += 0.016 * vein * (-ax * 0.866 + np.sign(wq) * (-ay) * 0.5); sy += 0.016 * vein * (-ay * 0.866 + np.sign(wq) * ax * 0.5); feather = vein * 0.6 + side * 0.4
    col = np.array([0.74, 0.77, 0.80], np.float32)[None, None] * ((0.915 + 0.11 * br[lab] + 0.02 * feather) * (0.97 + 0.06 * SLOW))[..., None]
    return col, 0.23 + 0.17 * gl[lab] + 0.02 * feather + 0.04 * SLOW, sx + 0.016 * GR, sy + 0.016 * nz(0.06, 47)


def zam():
    lab, _ = cells(0.8, 9); n = int(lab.max()) + 1; r = np.random.default_rng(15); B = lambda a, s: cv2.GaussianBlur(a.astype(np.float32)[lab], (0, 0), s)
    tx, ty, br = B(r.normal(0, 0.016, n), 2.0), B(r.normal(0, 0.016, n), 2.0), B(r.uniform(0, 1, n), 3.0); roll = n01(fbm(1.2, 44, 3, ax=0.08, ay=14.0)); satin = nz(0.05, 49, 0.7, 9.0)
    col = np.array([0.585, 0.60, 0.615], np.float32)[None, None] * ((0.985 + 0.03 * br) * (0.975 + 0.05 * SLOW) * (0.985 + 0.03 * roll))[..., None]
    return col, 0.365 + 0.03 * br + 0.035 * SLOW + 0.035 * roll, tx + 0.020 * GR + 0.030 * satin, ty + 0.020 * nz(0.06, 48)


GR = nz(0.05, 41) * 0.6 + nz(0.11, 42) * 0.4; SLOW = n01(fbm(9.0, 43, 3))


def save(name, col, met, rough, an, sx, sy):
    c = np.clip(col, 0, 1); s = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055); P = [cv2.IMWRITE_PNG_COMPRESSION, 1]
    cv2.imwrite(f'mm_{name}_col.png', (s[..., ::-1] * 65535 + 0.5).astype(np.uint16), P)
    cv2.imwrite(f'mm_{name}_orm.png', (np.stack([np.clip(an, 0, 1), np.clip(rough, 0.04, 1), np.clip(met, 0, 1)], -1) * 65535 + 0.5).astype(np.uint16), P)
    nzv = 1 / np.sqrt(1 + sx * sx + sy * sy); cv2.imwrite(f'mm_{name}_nrm.png', ((np.stack([nzv, -sy * nzv, -sx * nzv], -1) * 0.5 + 0.5) * 65535 + 0.5).astype(np.uint16), P); print('saved', name); sys.stdout.flush()


if __name__ == '__main__':
    S, D = s_d(X, Y); HW = hw(S); AU = np.abs(D) / HW; ON = np.abs(S) < SL; INS = ss(1.05, 0.93, AU) * ON; ONE = np.ones((H, W), np.float32)
    prof = -0.17 * np.power(np.clip(1 - np.power(np.minimum(AU, 1), 2.3), 0, 1), 0.9) * np.clip(HW, 0, 1)
    rk = np.random.default_rng(23); st = 0; wob = 0.05 * nz(6.0, 51)
    for k in range(9): lam = rk.uniform(0.07, 0.34); st = st + rk.uniform(0.4, 1.0) * lam * np.sin(2 * np.pi * (D + wob) / lam + rk.uniform(0, 6.28))
    st = st * 0.0115; chat = 0.0035 * np.sin(2 * np.pi * S / 0.82 + 2.5 * nz(3.0, 52)) * n01(nz(2.4, 53))
    burr = 0.032 * np.exp(-((AU - 1.13) / 0.11) ** 2) * (0.35 + 1.0 * n01(nz(0.45, 54)) * n01(nz(1.7, 55))) * ON * np.clip(HW, 0, 1)
    hr = np.zeros((H, W), np.float32); hh = np.zeros((H, W), np.float32)
    for o, a, b, w in HAIRS:
        t = np.sqrt(np.clip((S - a) * (b - S) / ((b - a) / 2) ** 2, 0, 1)); q = np.clip(1 - np.abs(D - o - 0.10 * np.sin(S / 3.1 + o)) / np.maximum(w * t, 1e-3), 0, 1) * (t > 0.02); hr = np.maximum(hr, ss(0.0, 0.35, q)); hh = np.minimum(hh, -0.045 * q)
    h = prof + (st + chat) * INS + burr + hh; gx = np.gradient(h, axis=1) / RES; gy = -np.gradient(h, axis=0) / RES
    BU = np.clip(burr / 0.03, 0, 1); scuff = np.exp(-((AU - 1.0) / 0.42) ** 2) * (1 - INS) * ON
    steel = np.array([0.66, 0.665, 0.675], np.float32)[None, None] * (0.93 + 0.10 * n01(st, 2, 98))[..., None]; bare = np.maximum(INS, hr)
    for nm, fn in (('pregi', pregi), ('zam', zam)):
        col, ro, sx, sy = fn(); save(nm + '_clean', col, ONE, ro, 0 * ONE, sx, sy)
        c2 = col * (1 - bare)[..., None] + steel * bare[..., None]; c2 = c2 * (1 + 0.10 * BU * (1 - INS))[..., None]
        r2 = ro * (1 - bare) + (0.18 + 0.10 * n01(nz(0.2, 56))) * bare - 0.12 * scuff - 0.10 * BU * (1 - INS)
        save(nm + '_fresh', c2, ONE, r2, 0.72 * INS, sx * (1 - INS) + gx, sy * (1 - INS) + gy)
