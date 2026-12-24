"""Paints the surfaces of the roof scene: cast concrete (blocks), weathered cement terrace (floor), old painted plaster (wall).
Each set: <name>_a.png colour (sRGB), <name>_h.png height, 16 bit, <name>_r.png roughness.   python3 tex.py"""
import numpy as np, cv2, sys

rng = np.random.default_rng(5)


def nz(h, w, cell, seed, ax=1.0, ay=1.0):
    cw = int(np.ceil(w / (cell * ax))) + 3; ch = int(np.ceil(h / (cell * ay))) + 3
    r = np.random.default_rng(seed)
    if cw >= w or ch >= h:
        a = r.standard_normal((h, w)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=max(0.5, cell * ax * 0.45), sigmaY=max(0.5, cell * ay * 0.45))
    else:
        a = cv2.resize(r.standard_normal((ch, cw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    return (a - a.mean()) / (a.std() + 1e-9)


def fbm(h, w, cell, seed, o=4, g=0.55, ax=1.0, ay=1.0):
    out = 0; t = 0; a = 1.0
    for i in range(o):
        out = out + a * nz(h, w, max(cell / 2 ** i, 1.0), seed + 37 * i, ax, ay); t += a * a; a *= g
    return out / np.sqrt(t)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def discs(h, w, n, rmin, rmax, power, seed, soft=0.7):
    """Mask of n small round-ish pits, sizes by a power law (pixels)."""
    r = np.random.default_rng(seed); m = np.zeros((h, w), np.uint8)
    u = r.random(n); rad = (rmin ** (-power) + u * (rmax ** (-power) - rmin ** (-power))) ** (-1 / power)
    X = r.uniform(0, w, n); Y = r.uniform(0, h, n); e = r.uniform(0.7, 1.0, n); an = r.uniform(0, 180, n)
    for i in range(n):
        cv2.ellipse(m, (int(X[i] * 16), int(Y[i] * 16)), (int(rad[i] * 16), int(rad[i] * e[i] * 16)), an[i], 0, 360, 255, -1, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m, (0, 0), soft).astype(np.float32) / 255.0


def cracks(h, w, n, seed, length, step=9.0, width=1):
    r = np.random.default_rng(seed); m = np.zeros((h, w), np.uint8)
    for i in range(n):
        x, y = r.uniform(0, w), r.uniform(0, h); a = r.uniform(0, 6.28); L = r.uniform(0.4, 1.0) * length; pts = [(x, y)]
        a0 = a; dev = 0.0
        while L > 0:
            dev = 0.86 * dev + r.normal(0, 0.24); a0 += r.normal(0, 0.02); a = a0 + dev
            x += step * np.cos(a); y += step * np.sin(a); L -= step; pts.append((x, y))
            if r.random() < 0.015 and len(pts) > 6:
                b = a + r.choice([-1, 1]) * r.uniform(0.5, 1.1); q = [(x, y)]; bx, by = x, y
                for _ in range(int(r.uniform(6, 26))):
                    b += r.normal(0, 0.3); bx += step * np.cos(b); by += step * np.sin(b); q.append((bx, by))
                cv2.polylines(m, [np.int32(np.array(q) * 16)], False, 150, width, cv2.LINE_AA, 4)
        cv2.polylines(m, [np.int32(np.array(pts) * 16)], False, 255, width, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m, (0, 0), 0.6).astype(np.float32) / 255.0


def save(name, col, hgt, rough):
    c = np.clip(col, 0, 1); s = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)
    cv2.imwrite(name + '_a.png', (s[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    lo, hi = float(hgt.min()), float(hgt.max())
    cv2.imwrite(name + '_h.png', ((hgt - lo) / (hi - lo) * 65535).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    cv2.imwrite(name + '_r.png', (np.clip(rough, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print(name, col.shape, 'height range mm %.3f' % (hi - lo), 'mean', col.reshape(-1, 3).mean(0).round(3)); sys.stdout.flush()
    return hi - lo


R = {}
# ---------------------------------------------------------------- cast concrete, 1000 x 1000 mm at 0.25 mm
h = w = 4000
big = fbm(h, w, 520, 1, 3); mid = fbm(h, w, 130, 2, 4); fine = fbm(h, w, 26, 3, 4); sand = nz(h, w, 2.2, 4); sand2 = nz(h, w, 3.6, 5)
lait = ss(0.35, 1.5, fbm(h, w, 260, 6, 5))                      # lighter cement skin
wet = ss(0.5, 1.7, fbm(h, w, 420, 7, 4))                        # darker, denser patches
grain_d = ss(1.9, 2.6, nz(h, w, 3.0, 8)); grain_l = ss(2.0, 2.7, nz(h, w, 2.6, 9))
pores = np.maximum(discs(h, w, 11000, 0.9, 4.0, 2.6, 10), discs(h, w, 620, 3.0, 8.5, 2.4, 11, 1.0))
hair = cracks(h, w, 26, 12, 1500)
form = nz(h, w, 3.0, 13, ax=60.0, ay=1.0) * ss(0.0, 1.2, nz(h, w, 900, 14))
L = 0.330 * (1 + 0.10 * big + 0.075 * mid + 0.055 * fine + 0.060 * sand + 0.035 * sand2 + 0.025 * form)
L = L * (1 + 0.20 * lait) * (1 - 0.17 * wet) * (1 - 0.40 * grain_d) * (1 + 0.32 * grain_l)
L = L * (1 - 0.55 * pores) * (1 - 0.45 * hair)
tint = np.stack([1.02 + 0.018 * mid, 1.0 + 0 * mid, 0.95 - 0.022 * mid], -1)
col = L[..., None] * tint
hgt = 0.10 * mid + 0.09 * fine + 0.050 * sand + 0.040 * sand2 + 0.02 * form - 0.75 * pores - 0.25 * hair + 0.05 * grain_l - 0.05 * grain_d
R['conc'] = save('conc', col, hgt, 0.86 - 0.10 * lait + 0.05 * pores)

# ---------------------------------------------------------------- weathered terrace, 2400 x 3000 mm at 0.6 mm (y runs away from the camera)
w, h = 4000, 5000
big = fbm(h, w, 900, 21, 4); mid = fbm(h, w, 220, 22, 5); fine = fbm(h, w, 40, 23, 4); sand = nz(h, w, 1.6, 24); sand2 = nz(h, w, 3.4, 25)
worn = ss(0.2, 1.6, fbm(h, w, 640, 26, 5)); algae = ss(0.35, 1.5, fbm(h, w, 520, 27, 6)); alg2 = ss(0.9, 1.9, fbm(h, w, 90, 28, 4))
drops = discs(h, w, 420, 6.0, 26.0, 1.6, 29, 3.0)               # old splashes of cement and paint
grit_d = ss(2.0, 2.7, nz(h, w, 2.4, 30)); grit_l = ss(2.1, 2.8, nz(h, w, 2.2, 31))
crk = np.maximum(cracks(h, w, 9, 32, 3400, 12.0, 2), 0.6 * cracks(h, w, 30, 33, 900, 9.0, 1))
trow = nz(h, w, 14, 34, ax=9.0, ay=1.0) * 0.6 + nz(h, w, 22, 35, ax=1.0, ay=8.0) * 0.4
L = 0.285 * (1 + 0.10 * big + 0.09 * mid + 0.06 * fine + 0.075 * sand + 0.045 * sand2 + 0.03 * trow)
L = L * (1 + 0.26 * worn) * (1 - 0.40 * algae) * (1 - 0.20 * alg2) * (1 - 0.35 * grit_d) * (1 + 0.40 * grit_l) * (1 + 0.16 * drops) * (1 - 0.62 * crk)
tint = np.stack([1.045 + 0.02 * mid, 1.0 + 0 * mid, 0.885 - 0.02 * mid - 0.03 * algae], -1)
col = L[..., None] * tint
hgt = 1.6 * big + 0.45 * mid + 0.16 * fine + 0.05 * sand + 0.05 * sand2 + 0.05 * trow - 1.0 * crk + 0.25 * drops + 0.08 * grit_l
R['floor'] = save('floor', col, hgt, 0.90 - 0.08 * worn)
cv2.imwrite('floor_low.png', (ss(-0.1, -1.0, 1.6 * big + 0.45 * mid + 0.16 * fine) * 255).astype(np.uint8))   # hollows that hold water

# ---------------------------------------------------------------- old painted plaster, 4000 x 1000 mm at 2 mm (blurred in the picture)
w, h = 2000, 500
big = fbm(h, w, 260, 41, 4); mid = fbm(h, w, 60, 42, 4); run = fbm(h, w, 9, 43, 3, ax=1.0, ay=40.0)
yy = (np.arange(h) / h)[:, None].astype(np.float32)
streak = ss(0.1, 1.8, run) * np.exp(-yy / 0.42) * ss(-0.9, 1.0, big)
damp = ss(0.72, 1.02, yy + 0.09 * mid) * 0.8
L = 0.56 * (1 + 0.05 * big + 0.05 * mid) * (1 - 0.55 * streak) * (1 - 0.38 * damp)
col = L[..., None] * np.stack([1.03 + 0 * mid, 0.98 - 0.02 * streak, 0.86 - 0.05 * damp], -1)
R['wall'] = save('wall', col, 0.3 * mid, 0.9 + 0 * mid)
import json; json.dump({k: float(v) for k, v in R.items()}, open('tex.json', 'w'))
