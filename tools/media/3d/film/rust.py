"""How rust grows. All patterns are laid down in millimetres on the steel, so the wide picture and the circles agree.
Each source gives a crust (opaque rust, with relief) and a run (rusty water drying on the zinc), and the moment each point is reached."""
import numpy as np, ctypes, cv2
from scipy.special import ndtr
from mmaps import s_d, hw, TH, SL
fx = ctypes.CDLL('./fx.so'); FP = ctypes.POINTER(ctypes.c_float)


def fbm(x, y, cx, cy=None, o=3, g=0.5, seed=1):
    x = np.ascontiguousarray(x, np.float32); y = np.ascontiguousarray(np.broadcast_to(y, x.shape), np.float32); out = np.empty(x.shape, np.float32)
    fx.fbm(x.ctypes.data_as(FP), y.ctypes.data_as(FP), out.ctypes.data_as(FP), ctypes.c_long(x.size), ctypes.c_float(cx), ctypes.c_float(cy or cx), ctypes.c_int(o), ctypes.c_float(g), ctypes.c_uint32(seed)); return out
def U(*a, **k): return ndtr(fbm(*a, **k)).astype(np.float32)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t


def columns(x, y, seed, cell=4.2):
    """Runs of water down the face: which columns carry one, and how long each gets. x wanders a little on the way down."""
    z = np.zeros_like(x); w = 1.5 * fbm(z, y, 60.0, o=2, seed=seed + 1) + 0.35 * fbm(z, y, 11.0, o=2, seed=seed + 2); xw = x + w
    r = np.clip(1.55 * U(xw, y * 0.002, cell, o=3, g=0.6, seed=seed + 3) - 0.42, 0, 1) ** 1.35; L = 0.35 + 0.65 * U(xw, y * 0.002, 2.1 * cell, o=2, seed=seed + 4)
    return r, L, 0.72 + 0.56 * U(xw, y, 1.1, 26.0, o=2, seed=seed + 5)


def scratch(u, v, fine):
    """u right, v up, mm from the middle of the scratch."""
    s, d = s_d(u, v); w = hw(s); ad = np.abs(d); e = ad - w; ends = np.abs(s) < SL - 0.2
    nuc = np.min(np.stack([np.abs(s - q) for q in (-17.5, -10.0, -3.5, 4.0, 11.0, 18.0)]), 0); nn = U(u, v, 1.4, o=3 if fine else 2, seed=12)
    grow = 0.45 + 2.7 * U(u, v, 3.4, o=3, seed=11) ** 1.6 + 0.35 * nn; over = np.where(e > 0, e / grow, 0.0) + np.where(ends, 0.0, 9.0)
    k = ss(1.12, 0.86, over); T = 0.03 + 0.25 * np.clip(nuc / 5.0, 0, 1) + np.where(e > 0, 0.16 + 0.52 * np.clip(over, 0, 1.3), 0.12 * np.clip(ad / np.maximum(w, 1e-3), 0, 1)) + 0.10 * (nn - 0.5)
    ct, tn = np.cos(TH), np.tan(TH); sl = u / ct; cl = 0.24 * np.sin(2 * np.pi * sl / 31.0 + 0.6) + 0.07 * np.sin(2 * np.pi * sl / 9.7 + 2.1) + 0.0016 * sl * sl
    bel = u * tn + cl / ct - hw(sl) / ct - v; b0 = np.clip(bel, 0, None); edg = 1.3 * fbm(u * 0, v, 12.0, o=3, seed=50); ins = ss(-21.2, -16.0, u + edg) * ss(21.2, 16.5, u + edg)
    r, L, m = columns(u, v, 40, 3.0); q = 2.3 * r ** 0.55 * np.exp(-b0 / (10.0 + 78.0 * r * L)) * ss(0.02, 0.30, r ** 0.5 - 0.35 * np.clip(b0 / 190.0, 0, 1))
    wash = 1.5 * np.exp(-b0 / (3.5 + 11.0 * U(u, v * 0.05, 2.4, o=2, seed=47))) * (0.45 + 0.55 * U(u, v, 1.3, 7.0, o=2, seed=48))
    q = np.maximum(q, wash) * m
    if fine:                                                                    # close up: many thin threads, darker where a thread dried, broken by the grain of the zinc
        w2 = 0.5 * fbm(u * 0, v, 16.0, o=3, seed=51); th = U(u + w2, v * 0.03, 0.62, o=3, g=0.7, seed=52); gate = ss(0.10, 0.62, U(u + w2, v * 0.10, 2.0, o=2, seed=53) + 0.30 - 0.010 * b0); ln = np.exp(-((th - 0.55) / 0.055) ** 2)
        q = q * (0.22 + 1.25 * th ** 1.4) * gate * (0.70 + 0.60 * U(u, v, 0.45, o=2, seed=54)) + 0.55 * ln * np.clip(q, 0, 1.2) * gate + 0.35 * ss(1.5, 2.3, fbm(u, v, 0.7, o=2, seed=55)) * np.exp(-b0 / 14.0)
    q = q * ins * ss(-0.2, 0.3, bel) + 1.0 * np.exp(-np.clip(e, 0, None) / 0.8) * (e > 0) * ends * (0.4 + 0.6 * nn)
    Tq = 0.17 + 0.83 * np.clip(b0 / 188.0, 0, 1) ** 0.70 + 0.06 * (U(u, v, 2.0, 9.0, o=2, seed=49) - 0.5) + 0.10 * np.clip(nuc / 5.0, 0, 1) * (b0 < 12)
    return k * np.ones_like(u), T, q, Tq


HOLES = [(0.0, 34.0), (0.0, 84.0)]


def edges(x, y):
    """x across the face (the fold is at 37.5, the side goes on to 77.5), y down from the cut end, mm; the face is 400 mm high."""
    one = U(x, y * 0.0, 6.5, o=2, seed=61); ext = 2.6 + 15.0 * U(x, y, 5.2, o=3, seed=62) ** 1.8 * (0.35 + 1.0 * one); c = y / ext
    ks = [ss(1.12, 0.86, c)]; Ts = [0.02 + 0.46 * np.clip(c, 0, 1.3)]
    r, L, m = columns(x, y, 70, 4.6); q = 2.4 * r ** 0.55 * np.exp(-y / (16.0 + 190.0 * r * L)) * ss(0.02, 0.30, r ** 0.5 - 0.42 * np.clip(y / 330.0, 0, 1))
    q = np.maximum(q, 1.55 * np.exp(-y / (7.0 + 34.0 * U(x, y * 0.03, 7.0, o=2, seed=77) ** 1.5)) * (0.45 + 0.55 * U(x, y, 2.2, 16.0, o=2, seed=78))) * m
    Tq = 0.08 + 0.88 * np.clip(y / 330.0, 0, 1) ** 0.72 + 0.07 * (U(x, y, 3.0, 14.0, o=2, seed=79) - 0.5)
    for i, (hx, hy) in enumerate(HOLES):
        rr = np.hypot(x - hx, y - hy) - 6.5; eh = 0.8 + 3.6 * U(x, y, 3.2, o=3, seed=81 + i) ** 1.5; ks.append(ss(1.12, 0.86, rr / eh) * (rr > -1.0)); Ts.append(0.10 + 0.5 * np.clip(rr / eh, 0, 1.3) + 0.08 * i)
        yy = np.clip(y - hy - 5.0, 0, None); w = ss(8.4, 5.2, np.abs(x - hx + 0.8 * fbm(x * 0, y, 30.0, o=2, seed=85 + i))); qh = 1.9 * np.exp(-yy / (16.0 + 58.0 * U(x, y * 0.004, 2.6, o=2, seed=87 + i))) * w * (y > hy) * m
        nq = np.maximum(q, qh); Tq = np.where(qh > q, 0.22 + 0.08 * i + 0.7 * np.clip(yy / 170.0, 0, 1) ** 0.75, Tq); q = nq
    f = 400.0 - y; ef = 1.5 + 13.0 * U(x, y, 6.0, o=3, seed=91) ** 2.0; ks.append(ss(1.12, 0.86, f / ef)); Ts.append(0.60 + 0.25 * U(x, y * 0.0, 9.0, o=2, seed=97) + 0.2 * np.clip(f / ef, 0, 1.2)); q = q + 0.7 * np.exp(-f / 9.0) * U(x, y, 5.0, o=2, seed=92); 
    sp = fbm(x, y, 2.6, o=2, seed=95); th = 2.55 - 1.05 * np.exp(-y / 85.0); ks.append(0.85 * ss(th, th + 0.35, sp)); Ts.append(0.22 + 0.6 * U(x, y, 11.0, o=2, seed=96) + 0.0006 * y)
    return ks, Ts, q, Tq


def colours(x, y, fine):
    """Albedo of settled rust, of young rust, and its relief (mm)."""
    a = U(x, y, 2.1, o=4, g=0.6, seed=101); b = U(x, y, 0.9 if fine else 1.6, o=3 if fine else 1, g=0.6, seed=102); c = U(x, y, 0.32, o=2, seed=103) if fine else 0.5 + 0 * a
    D, M, O = (np.array(q, np.float32) for q in ((0.058, 0.023, 0.013), (0.205, 0.068, 0.025), (0.46, 0.170, 0.045)))
    old = lerp(D, M, ss(0.05, 0.60, a)[..., None]); old = lerp(old, O, (0.85 * ss(0.62, 0.97, b))[..., None]) * (0.72 + 0.56 * c)[..., None]
    young = lerp(np.array([0.50, 0.200, 0.055], np.float32), M, (0.45 * a)[..., None]) * (0.80 + 0.40 * c)[..., None]
    h = 0.34 * a + 0.22 * b + (0.13 * c + 0.05 * U(x, y, 0.15, o=1, seed=104) if fine else 0.0)
    return old, young, h


def shade(h, res, L):
    """Relief under light from L = (right, up, out of the face): brighter where it faces the light, darker in the hollows."""
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / (8 * res); gy = -cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / (8 * res); n = 1.0 / np.sqrt(1 + gx * gx + gy * gy)
    lo = max(L[2], 0.12); return np.clip((-gx * L[0] - gy * L[1] + lo) * n / lo, 0.12, 2.3)


STQ = np.array([0.34, 0.84, 1.75], np.float32)


def cover(k, q, old, young, age, rel):
    """What the rust does to the steel under it: out = metal * Tm + light * Ra (light: what a white card would show, over 0.8)."""
    q = np.clip(q, 0, 3.2); tint = np.exp(-q[..., None] * STQ); cm = 1 - np.exp(-0.95 * q); st = lerp(np.array([0.375, 0.205, 0.098], np.float32), np.array([0.205, 0.074, 0.028], np.float32), np.clip(q / 1.9, 0, 1)[..., None])
    al = lerp(young, old, age[..., None]) * rel[..., None]; k1 = (1 - k)[..., None]
    return tint * (1 - cm)[..., None] * k1, (st * cm[..., None] * k1 + al * k[..., None]) / 0.8
