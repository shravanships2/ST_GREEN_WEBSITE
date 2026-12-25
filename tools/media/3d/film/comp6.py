"""Puts the pillar scene of the scroll film together: light, weather, rust, scratch, circles. As comp5.py, with the structure's own pillar, the page's
ivory behind it, and a sky that comes in with the clouds.
  python3 comp.py still out.jpg t[,t...] [scale]      frames to look at
  python3 comp.py video out.mp4 [crf]                 the whole loop, once"""
import os, sys, json, math, ctypes, subprocess, glob, numpy as np, cv2, OpenEXR
from PIL import Image, ImageDraw, ImageFont
HERE = '/home/claude/work/render/z4'; os.chdir(HERE); sys.path.insert(0, HERE)
import story as T, rust as R
from rust import ss, lerp, U, fbm
fx = ctypes.CDLL('./fx.so'); FP = ctypes.POINTER(ctypes.c_float); BP = ctypes.POINTER(ctypes.c_uint8)
W, H = 960, 1200; IV = np.array([229, 240, 244], np.float32); INK = (27, 35, 23); DEEP = (32, 94, 27); LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)
EV, CON, SAT = -0.20, 1.42, 1.26; LIFT = np.array([0.018, 0.020, 0.020], np.float32); GAIN = np.array([1.035, 1.012, 0.965], np.float32)
MAIN = os.environ.get('MAIN', '/home/claude/work/render/z6/main'); MAC = 'mac'


def rd(p):
    ch = OpenEXR.File(p).channels(); a = ch['RGBA'].pixels if 'RGBA' in ch else np.stack([ch[k].pixels for k in 'RGBA'], -1); return a.astype(np.float32)
def ptr(a): return a.ctypes.data_as(FP)


def mix(layers, weights, out):
    n = len(layers); L = (FP * n)(*[ptr(l) for l in layers]); w = np.ascontiguousarray(np.array(weights, np.float32).reshape(n, 3)); fx.mixn(ptr(out), L, ptr(w), ctypes.c_int(n), ctypes.c_long(out.shape[0] * out.shape[1])); return out


def film(lin, ev=EV, con=CON, sat=SAT):
    lin = np.ascontiguousarray(lin, np.float32); o = np.empty(lin.shape, np.uint8); fx.film(ptr(lin), o.ctypes.data_as(BP), ctypes.c_long(lin.shape[1]), ctypes.c_long(lin.shape[0]), ctypes.c_float(ev), ctypes.c_float(con), ctypes.c_float(sat), ptr(LIFT), ptr(GAIN)); return o


# ---------------------------------------------------------------- the light passes
class Passes:
    """A set of renders of one view: the sun at some places of its path, clear sky, overcast dry and wet."""
    def __init__(s, pre, crop=None):
        g = lambda n: rd(pre + n + '.exr') if crop is None else rd(pre + n + '.exr')[crop]
        s.ks = [k for k in range(T.NS) if os.path.exists('%sS%02d.exr' % (pre, k))]; s.S = {}
        for k in s.ks: s.S[k] = np.ascontiguousarray(g('S%02d' % k)[..., :3])
        a = g('A'); s.al = np.clip(np.ascontiguousarray(a[..., 3]), 0, 1); s.A = np.ascontiguousarray(a[..., :3]); s.O = np.ascontiguousarray(g('O')[..., :3])
        s.OW = np.ascontiguousarray(g('OW')[..., :3]) if os.path.exists(pre + 'OW.exr') else s.O; s.buf = np.empty(s.A.shape, np.float32)
        r = cv2.GaussianBlur((s.OW @ LUM), (0, 0), 1.2) / np.maximum(cv2.GaussianBlur((s.O @ LUM), (0, 0), 1.2), 1e-4); s.rw = np.clip(r, 0.42, 1.0)[..., None]
    def sun_w(s, k):
        ks = np.array(s.ks, float); st = max(1.0, (ks[-1] - ks[0]) / max(len(ks) - 1, 1)); w = np.maximum(0, 1 - np.abs(ks - k) / (1.18 * st)); 
        if w.sum() < 1e-6: w[np.argmin(np.abs(ks - k))] = 1
        return w / w.sum()
    def at(s, q, wt):
        L = []; w = []
        for k, v in zip(s.ks, s.sun_w(q['k'])):
            if v > 0.002 and q['s'] > 0.002: L.append(s.S[k]); w.append(q['s'] * v * q['sc'])
        L.append(s.A); w.append(q['a'] * q['ac']); o = mix(L, w, s.buf)
        if wt > 0.01: o *= 1 - wt * (1 - s.rw)
        if q['o'] > 0.002: o += s.O * np.float32(q['o'] * (1 - wt)) + s.OW * np.float32(q['o'] * wt)
        return o.copy()


J = json.load(open(MAIN + '/scene.json')); P0 = Passes(MAIN + '/'); pg = J['pregi']
qs = np.array(pg['web'] + pg['side']); x0, x1 = int(qs[:, 0].min()) - 5, int(qs[:, 0].max()) + 6; y0, y1 = int(qs[:, 1].min()) - 5, int(qs[:, 1].max()) + 6; ROI = (slice(y0, y1), slice(x0, x1))
PW = Passes(MAIN + '/W', ROI)

# ---------------------------------------------------------------- rust on the Pre-GI pillar, in the wide picture
RES = 0.3; _x = np.arange(-37.5, 77.5, RES, np.float32) + RES / 2; _y = np.arange(0, 400, RES, np.float32) + RES / 2; FX, FY = np.meshgrid(_x, _y)
ks, Ts, qE, TqE = R.edges(FX, FY); kS, TS, qS, TqS = R.scratch(FX, 210.0 - FY, False); OLD, YOUNG, HR = R.colours(FX, FY, False); KS = np.stack(ks); TSK = np.stack(Ts); TMIN = np.min(np.where(KS > 0.3, TSK, 9.0), 0)
SS2 = 2
_df = lambda a, b: np.abs(b @ LUM - a[ROI] @ LUM) / np.maximum(a[ROI] @ LUM, 1e-3)          # where the white pillar differs from the steel one: exactly the steel we can see
ONP = (np.maximum(np.maximum(_df(P0.A, PW.A), _df(P0.O, PW.O)), _df(P0.S[12], PW.S[12])) > 0.65).astype(np.uint8); _n, _l, _st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(ONP, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)), connectivity=4)
ONP = (_l == 1 + int(np.argmax(_st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8); _sd = np.zeros_like(ONP); cv2.fillPoly(_sd, [np.int32((np.array(pg['side']) - [x0, y0]) * 16)], 1, cv2.LINE_8, 4); _sd = cv2.dilate(_sd, np.ones((3, 5), np.uint8)); _sd[-70:] = 0
ONP = cv2.GaussianBlur(np.maximum(ONP, _sd).astype(np.float32), (0, 0), 0.6)[..., None]
def warp_face(layer, border):
    """Face space -> the picture around the pillar, both visible faces, finely sampled then averaged."""
    h, w = (y1 - y0) * SS2, (x1 - x0) * SS2; out = np.full((h, w, layer.shape[2]), border, np.float32); ws = int(round(75 / RES))
    for quad, a, b in ((pg['side'], ws, layer.shape[1]), (pg['web'], 0, ws)):
        src = np.float32([[a, 0], [b, 0], [b, layer.shape[0]], [a, layer.shape[0]]]); dst = (np.float32(quad) - np.float32([x0, y0])) * SS2; M = cv2.getPerspectiveTransform(src, dst)
        m = cv2.warpPerspective(np.ones(layer.shape[:2], np.uint8), M, (w, h), flags=cv2.INTER_NEAREST) > 0; r = cv2.warpPerspective(layer[..., :3], M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); out[m] = r[m]
    return cv2.resize(out, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)


def sun_vec(q):
    th, el = q['th'], q['el']; return np.array([math.sin(th) * math.cos(el), math.sin(el), math.cos(th) * math.cos(el)])          # right, up, towards us
def rel_mix(h, res, q):
    """Relief under this moment's light: the sun's part and the soft part of the sky."""
    sv = sun_vec(q); s = q['s'] * 8.0 * max(sv[2], 0.0); a = 1.7 * q['a'] + 2.2 * q['o']; w = s / (s + a + 1e-6); return w * R.shade(h, res, sv) + (1 - w) * R.shade(h, res, (0.0, 0.55, 0.83))


def rust_wide(lin, q, t):
    p, ps = T.rust_edge(t), T.rust_scr(t)
    if p <= -0.06: return
    K = 1 - np.prod(1 - KS * ss(-0.05, 0.05, p - TSK), 0); K = 1 - (1 - K) * (1 - kS * ss(-0.05, 0.05, ps - TS)); Q = qE * ss(-0.05, 0.05, p - TqE) + qS * ss(-0.05, 0.05, ps - TqS)
    age = np.clip(np.maximum((p - TMIN) / 0.30, (ps - TS) / 0.35 * kS), 0, 1); Tm, Ra = R.cover(K, Q, OLD, YOUNG, age, rel_mix(HR, RES, q))
    E = PW.at(q, 0.0); L0 = lin[ROI]; lin[ROI] = L0 + (L0 * warp_face(Tm.astype(np.float32), 1.0) + E * warp_face(Ra.astype(np.float32), 0.0) - L0) * ONP


# ---------------------------------------------------------------- rusty water on the block and the roof below it
def plane(layer, quad):
    h, w = layer.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(quad)); return cv2.warpPerspective(layer, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def stain_maps():
    r = 0.5; u, v = np.meshgrid(np.arange(-125, 125, r, np.float32), np.arange(130, -130, -r, np.float32)); f = np.clip((-20 - v) / 110.0, 0, 1)          # top of the block: v runs to the front edge
    c = R.columns(u, v, 140, 9.0); w = 34 + 20 * f; a = 0.95 * c[0] ** 0.6 * ss(w + 9, w - 12, np.abs(u)) * (v < -18) + 0.9 * np.exp(-((v + 25) / 8.0) ** 2) * ss(50, 34, np.abs(u)); a *= 0.5 + 0.8 * U(u, v, 9.0, o=3, seed=141)
    top = np.dstack([a, 0.05 + 0.40 * f]).astype(np.float32)
    u, z = np.meshgrid(np.arange(-125, 125, r, np.float32), np.arange(0, 130, r, np.float32)); c = R.columns(u, z - 130, 140, 9.0); L = 22 + 120 * c[0] * c[1]
    a = 1.25 * c[0] ** 0.6 * np.exp(-z / L) * ss(60, 40, np.abs(u)) * (0.55 + 0.7 * U(u, z, 5.0, 16.0, o=3, seed=143)); fr = np.dstack([a, 0.42 + 0.5 * z / 130.0]).astype(np.float32)
    A = plane(top, pg['top']); B = plane(fr, pg['front']); m = B[..., 0] > A[..., 0]; A[m] = B[m]; hole = np.zeros((H, W), np.uint8)
    for k in ('web', 'side'): cv2.fillPoly(hole, [np.int32(np.array(pg[k]) * 16)], 255, cv2.LINE_AA, 4)
    A[..., 0] *= 1 - hole / 255.0; ys, xs = np.where(A[..., 0] > 0.004); s = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); return s, A[s]
ST, SA = stain_maps()
_f = np.zeros((H, W), np.uint8); cv2.fillPoly(_f, [np.int32(np.array(pg['front']) * 16)], 255, cv2.LINE_AA, 4); _f = cv2.GaussianBlur(cv2.dilate(_f, np.ones((5, 5), np.uint8)), (0, 0), 1.5); _yy, _xx = np.where(_f > 2); FR = (slice(_yy.min(), _yy.max() + 1), slice(_xx.min(), _xx.max() + 1)); FRM = _f[FR].astype(np.float32) / 255
COOL = np.array([0.930, 0.995, 1.085], np.float32)
def plain_name(lin):
    """The name on the Pre-GI block is in dark site paint; only ZAM carries the brand green."""
    r = lin[FR]; r[..., 1] -= np.maximum(0, r[..., 1] - 1.03 * 0.5 * (r[..., 0] + r[..., 2])) * FRM
def stain(lin, t):
    p = float(np.interp(t, [5.6, 6.6, 9.3], [-0.1, 0.42, 1.05]))
    if p <= -0.05: return
    lin[ST] *= np.exp(-(SA[..., 0] * ss(-0.06, 0.06, p - SA[..., 1]))[..., None] * np.array([0.30, 0.92, 1.45], np.float32) * 0.72)


# ---------------------------------------------------------------- the scratch and the two circles
class Close:
    def __init__(s, who):
        j = json.load(open('%s/%s.json' % (MAC, who))); s.j = j; s.who = who; s.n = j['size']; s.mag = j['mag']; s.c = np.array(j['main_centre']); s.F = Passes('%s/%s_fresh_' % (MAC, who)); s.C = Passes('%s/%s_clean_' % (MAC, who)) if who == 'zam' else None
        k = 1.5; n = int(s.n * k); g = (np.arange(n, dtype=np.float32) + 0.5) / k; M = cv2.getPerspectiveTransform(np.float32(j['quad']), np.float32([[-32, 32], [32, 32], [32, -32], [-32, -32]])); X, Y = np.meshgrid(g, g)
        d = M[2, 0] * X + M[2, 1] * Y + M[2, 2]; s.u = ((M[0, 0] * X + M[0, 1] * Y + M[0, 2]) / d).astype(np.float32); s.v = ((M[1, 0] * X + M[1, 1] * Y + M[1, 2]) / d).astype(np.float32); s.res = 1 / (j['pxmm'] * k); s.k = k
        sd, dd = R.s_d(s.u, s.v); hw = R.hw(sd); s.au = np.abs(dd) / hw; s.ends = np.abs(sd) < R.SL + 0.3; dn = lambda a: cv2.resize(a.astype(np.float32), (s.n, s.n), interpolation=cv2.INTER_AREA)
        s.mask = dn(ss(1.9, 1.15, s.au) * s.ends + 0.85 * ss(4.4, 3.4, np.abs(dd)) * (np.abs(sd) < 17) * (s.au > 1)); s.mask = np.clip(s.mask, 0, 1); s.core = dn(ss(1.1, 0.8, s.au) * s.ends); s.sweep = dn((sd + R.SL) / (2 * R.SL))
        if who == 'pregi': s.k0, s.T0, s.q0, s.Tq0 = R.scratch(s.u, s.v, True); s.old, s.young, s.h = R.colours(s.u, s.v, True)
        else:                                                       # the coating closes over the cut: in from both edges, and from both ends to the middle
            nn = U(s.u, s.v, 1.7, o=3, seed=201); fine = U(s.u, s.v, 0.5, o=3, seed=202); s.T0 = dn(0.10 + 0.42 * np.clip(1 - s.au, 0, 1) + 0.30 * (1 - np.clip(np.abs(sd) / R.SL, 0, 1)) + 0.16 * (nn - 0.5)); hal = ss(2.6, 1.0, s.au + 0.5 * (nn - 0.5)) * s.ends
            df = np.abs(s.F.O - s.C.O).sum(-1) / np.maximum(s.C.O.sum(-1), 1e-3); s.film = np.maximum(dn(hal), cv2.GaussianBlur(cv2.dilate(ss(0.03, 0.10, df).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 0.8)); s.tex = dn(0.88 + 0.24 * fine); s.line = dn(np.exp(-(dd / 0.30) ** 2) * s.ends * (0.35 + 0.65 * nn))
        s.dr = Drops(s.n, j['pxmm'], 11 if who == 'pregi' else 23)
    def lin(s, q, t, wt, E):
        a = s.F.at(q, wt) * COOL
        if s.C is not None:
            p = T.heal(t)
            if p > -0.05:
                c = s.C.at(q, wt) * COOL; m = (s.film * ss(-0.10, 0.10, p - s.T0))[..., None]; yg = np.clip((p - s.T0 - 0.08) / 0.42, 0, 1)[..., None]                          # young film is pale and dull, then it settles into the coating
                mat = (0.60 * c + 0.40 * E * 0.86 * s.tex[..., None]) * (1.06 - 0.05 * s.line[..., None]); set_ = c * (0.975 - 0.10 * s.line[..., None]); a = a * (1 - m) + (mat * (1 - yg) + set_ * yg) * m
        else:
            p = T.rust_scr(t)
            if p > -0.05:
                K = s.k0 * ss(-0.045, 0.045, p - s.T0); Q = s.q0 * ss(-0.05, 0.05, p - s.Tq0); age = np.clip((p - s.T0) / 0.30, 0, 1) ** 0.8; Tm, Ra = R.cover(K, Q, s.old, s.young, age, rel_mix(s.h * cv2.GaussianBlur(K.astype(np.float32), (0, 0), 2.0), s.res, q))
                dn = lambda z: cv2.resize(z.astype(np.float32), (s.n, s.n), interpolation=cv2.INTER_AREA); a = a * dn(Tm) + E * dn(Ra)
        return a


class Drops:
    """Rain on the steel inside a circle: drops that land, hang, run down and dry."""
    def __init__(s, n, pm, seed):
        s.n = n; s.pm = pm; r = np.random.default_rng(seed); s.d = []; a, b = T.RAINS[1][0] + 0.10, T.RAINS[1][1] - 0.10
        for i in range(210): s.d.append((r.uniform(a, b), r.uniform(0, n), r.uniform(0, n), r.uniform(0.32, 0.95) * pm, 0.0, r.uniform(0.8, 1.2), r.uniform(b + 0.05, b + 0.55), 0))
        for i in range(15): s.d.append((r.uniform(a, b - 0.15), r.uniform(0.06 * n, 0.94 * n), r.uniform(-0.1, 0.55) * n, r.uniform(1.0, 1.55) * pm, r.uniform(420, 900), 1.25, b + r.uniform(0.0, 0.3), r.uniform(0, 6)))
        s.yy, s.xx = np.mgrid[0:n, 0:n].astype(np.float32)
    def field(s, t):
        h = np.zeros((s.n, s.n), np.float32); any_ = False
        for (t0, x, y, r, v, el, te, ph) in s.d:
            if t < t0 or t > te: continue
            g = min(1.0, (t - t0) / 0.07) * min(1.0, (te - t) / 0.30) ** 0.5; rr = r * g
            if v: y = y + v * (t - t0) * (1 + 0.25 * math.sin(9 * (t - t0) + ph)); x = x + 2.0 * math.sin(7 * (t - t0) + ph)
            if rr < 1.2 or y > s.n + 3 * r: continue
            for (dx, dy, k) in ((0, 0, 1.0),) + (((0.6 * math.sin(ph), -3.4 * r, 0.42), (-0.5 * math.sin(2 * ph), -5.6 * r, 0.30), (0.4, -7.4 * r, 0.22)) if v else ()):
                R1 = rr * k; X, Y = x + dx, y + dy; ya, yb, xa, xb = int(max(0, Y - R1 * 1.6 - 1)), int(min(s.n, Y + R1 * 1.6 + 2)), int(max(0, X - R1 - 1)), int(min(s.n, X + R1 + 2))
                if ya >= yb or xa >= xb or R1 < 1: continue
                d2 = ((s.xx[ya:yb, xa:xb] - X) / R1) ** 2 + ((s.yy[ya:yb, xa:xb] - Y) / (R1 * el * (1.25 if v and k == 1 else 1))) ** 2; c = 0.62 * R1 * np.sqrt(np.clip(1 - d2, 0, 1)); h[ya:yb, xa:xb] = np.maximum(h[ya:yb, xa:xb], c); any_ = True
        return h if any_ else None
    def wet(s, img, t, bright):
        h = s.field(t)
        if h is None: return img
        h = cv2.GaussianBlur(h, (0, 0), 0.9); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8; m = np.clip(h * 1.1, 0, 1); sh = cv2.GaussianBlur(m, (0, 0), 2.2); sh = np.roll(sh, 3, 0)
        o = cv2.remap(img, s.xx - gx * 9.0, s.yy - gy * 9.0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32); base = img.astype(np.float32) * (1 - 0.22 * (sh * (1 - m))[..., None])
        lit = 1 + 0.42 * np.clip(-gy, -1, 1) * -1.0 - 0.10; nz = 1 / np.sqrt(1 + gx * gx + gy * gy); sp = np.clip((gx * 0.42 + gy * 0.60 + 0.68) * nz, 0, 1) ** 42; rim = np.clip(np.hypot(gx, gy) - 0.55, 0, 1)
        o = o * (lit - 0.30 * rim * (gy > 0))[..., None] + 215.0 * bright * sp[..., None]; m3 = m[..., None]; return np.clip(base * (1 - m3) + o * m3, 0, 255).astype(np.uint8)


CL = [Close('pregi'), Close('zam')] if os.path.exists(MAC + '/zam_clean_OW.exr') else []
RAD = 205.0; RING0 = 46.0
def circle_state(t):
    """Radius of the circles, how much of the ring is drawn, and the zoom inside."""
    a, b, c, d = T.LENS; dr = T.seg(t, a, a + 0.26) * (1 - T.seg(t, d - 0.02, d + 0.14)); op = T.seg(t, a + 0.24, b) * (1 - T.seg(t, c, d - 0.04)); return RING0 + (RAD - RING0) * op, dr, op


def fresh_wide(lin, q, t, wt, lins):
    """The scratch in the wide picture: the close view, made small."""
    g = T.scratch(t)
    if g <= 0: return
    for c, L in zip(CL, lins):
        if L is None: L = c.lin(q, t if c.who == 'zam' else 0.0, wt, 0.0)
        ref = c.C.at(q, wt) * COOL if c.C is not None else (L * (c.mask < 0.02)[..., None]).sum((0, 1)) / max((c.mask < 0.02).sum(), 1); L = np.clip((L + 1e-3) / (ref + 1e-3), 0.2, 4.0) ** (2.3 - 0.9 * np.clip(T.heal(t), 0, 1))         # how the scratch differs from the sound steel round it
        m = c.mask * ss(-0.04, 0.0, g * 1.05 - c.sweep); n = c.n / c.mag; s = 1 / c.mag; k = int(math.ceil(n)) + 2; ox, oy = c.c - n / 2; ix, iy = int(math.floor(ox)), int(math.floor(oy)); fxm = np.float32([[s, 0, ox - ix], [0, s, oy - iy]])
        blur = lambda z: cv2.GaussianBlur(z, (0, 0), 0.42 / s); wp = lambda z: cv2.warpAffine(blur(z), fxm, (k, k), flags=cv2.INTER_LINEAR); mm = wp(m)[..., None]; col = wp(L * m[..., None]) / np.maximum(mm, 1e-3); sl = (slice(iy, iy + k), slice(ix, ix + k)); lin[sl] *= 1 - mm + col * mm; hot = math.exp(-max(0.0, t - T.T_SCR[1]) / 0.11) * (1 if g < 1 else 1.0)
        if hot > 0.02: lin[sl] += (wp(m * np.exp(-((c.sweep - min(g * 1.05, 1.0)) / (0.30 if g < 1 else 9.0)) ** 2).astype(np.float32) * (c.core > 0.3))[..., None] * hot * 1.15) * np.array([1.0, 0.90, 0.70], np.float32)
        if g < 1:                                               # the point that cuts
            x = c.c + np.array([(g - 0.5) * 2 * R.SL * math.cos(R.TH), -(g - 0.5) * 2 * R.SL * math.sin(R.TH)]) * 1.32; yy, xx = np.mgrid[-14:15, -14:15].astype(np.float32); X, Y = int(x[0]), int(x[1]); d = np.hypot(xx, yy); lin[Y - 14:Y + 15, X - 14:X + 15] += (np.exp(-(d / 1.8) ** 2) * 5.0 + np.exp(-d / 3.2) * 0.8)[..., None] * np.array([1.0, 0.86, 0.60], np.float32)


# ---------------------------------------------------------------- rain, mist, splashes
FG = np.zeros((H, W), np.uint8)
for w_ in ('pregi', 'zam'):
    for k_ in ('web', 'side', 'front', 'top'): cv2.fillPoly(FG, [np.int32(np.array(J[w_][k_]) * 16)], 255, cv2.LINE_AA, 4)
FG = cv2.GaussianBlur(FG, (0, 0), 1.2).astype(np.float32) / 255; _r = np.arange(H, dtype=np.float32) / H; HAZE = (np.interp(_r, [0, 0.40, 0.55, 0.62, 0.78, 1.0], [0.10, 0.26, 0.34, 0.26, 0.05, 0.0]).astype(np.float32)[:, None] * (1 - FG))[..., None]
def rainfall(img, t, k, q):
    if k <= 0.01: return img
    r = np.random.default_rng(int(round(t * T.FPS)) + 900); lum = 150 + 45 * q['dn']; f = img.astype(np.float32); f += (np.array([lum * 1.01, lum, lum * 0.985], np.float32) - f) * HAZE * k
    if os.environ.get('NORAIN'): return np.clip(f, 0, 255).astype(np.uint8)      # mist and wet steel only: the page lets the rain itself fall
    tot = np.zeros((H, W), np.float32)
    for n, L, w, al, bl in ((900, (18, 46), 1, 0.13, 0.55), (420, (46, 100), 1, 0.17, 0.75), (120, (90, 170), 2, 0.12, 1.3), (22, (170, 320), 5, 0.10, 3.6)):
        m = np.zeros((H, W), np.uint8); m_ = int(n * k); X = r.uniform(-60, W + 160, m_); Y = r.uniform(-200, H, m_); LL = r.uniform(*L, m_); A = r.uniform(0.45, 1.0, m_)
        for i in range(m_): cv2.line(m, (int(X[i] * 8), int(Y[i] * 8)), (int((X[i] - 0.115 * LL[i]) * 8), int((Y[i] + LL[i]) * 8)), int(255 * A[i]), w, cv2.LINE_AA, 3)
        tot += cv2.GaussianBlur(m, (0, 0), bl).astype(np.float32) / 255 * al * 1.3
    sp = np.zeros((H, W), np.uint8)
    for w_, nn in (('pregi', 26), ('zam', 30)):                         # drops bursting on the tops of the blocks
        a = np.array(J[w_]['top']); 
        for i in range(int(nn * k)):
            u, v = r.random(), r.random(); p = (a[0] * (1 - u) + a[1] * u) * (1 - v) + (a[3] * (1 - u) + a[2] * u) * v; 
            for _ in range(5): an = r.uniform(-2.7, -0.45); s = r.uniform(1.5, 8.0); cv2.circle(sp, (int((p[0] + s * math.cos(an)) * 8), int((p[1] + s * math.sin(an)) * 8)), int(r.uniform(0.35, 0.95) * 8), int(r.uniform(90, 230)), -1, cv2.LINE_AA, 3)
    for i in range(int(150 * k)):                                       # and on the roof
        v = r.random() ** 0.8; x = r.uniform(0, W); y0_ = np.interp(x, [J['slab'][0][0], J['slab'][1][0]], [J['slab'][0][1], J['slab'][1][1]]) + 5; y = y0_ + (1190 - y0_) * v; s = 1.0 + 2.8 * v; c = int(r.uniform(40, 130) * (1 - FG[int(min(y, H - 1)), int(min(x, W - 1))]))
        if c > 8:
            if r.random() < 0.35: a0 = r.uniform(0, 360); cv2.ellipse(sp, (int(x * 8), int(y * 8)), (int(s * 2.6 * 8), int(s * 0.6 * 8)), 0, a0, a0 + r.uniform(90, 210), c // 2, 1, cv2.LINE_AA, 3)
            for _ in range(3): cv2.circle(sp, (int((x + r.normal(0, 1.6 * s)) * 8), int((y - abs(r.normal(0, 1.8 * s))) * 8)), int(r.uniform(0.3, 0.8) * 8), c, -1, cv2.LINE_AA, 3)
    tot = np.clip(tot + cv2.GaussianBlur(sp, (0, 0), 0.6).astype(np.float32) / 255 * 0.5, 0, 0.75)[..., None]; f += (np.array([lum * 1.30, lum * 1.29, lum * 1.27], np.float32) - f) * tot * (0.55 + 0.45 * k); return np.clip(f, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- sky
def make_sky(frames, w=400):
    h = int(round(w * J['cam']['hor'] * H / W)); P = T.sky_params(frames); a_, b_ = '/tmp/sp%d.f32' % os.getpid(), '/tmp/so%d.f32' % os.getpid(); P.tofile(a_); subprocess.run(['./sky', str(w), str(h), a_, b_, str(len(frames)), str(J['cam']['hor']), str(H / W)], check=True)
    return np.fromfile(b_, np.float32).reshape(len(frames), h, w, 3)
HZ = int(round(max(J['slab'][0][1], J['slab'][1][1]) + 14))                # the sky comes down to the far edge of the roof piece
def sky_full(s):
    a = cv2.GaussianBlur(cv2.resize(np.array(s), (W, HZ), interpolation=cv2.INTER_CUBIC), (0, 0), 2.6); o = np.empty((H, W, 3), np.float32); o[:HZ] = np.maximum(a, 0); o[HZ:] = o[HZ - 1:HZ]; return o


# ---------------------------------------------------------------- words
F = lambda s, w=600: ImageFont.truetype('../zam/fonts/poppins-%d.ttf' % w, s)
def tmask(txt, font, tr):
    x = 0.0; adv = []
    for i in range(len(txt)): adv.append(x); x += font.getlength(txt[:i + 1]) - font.getlength(txt[:i]) + tr * font.size
    a, d = font.getmetrics(); im = Image.new('L', (int(math.ceil(x)) + 12, a + d + 12), 0); dr = ImageDraw.Draw(im)
    for c, ax in zip(txt, adv): dr.text((6 + ax, 6), c, font=font, fill=255)
    return np.asarray(im, np.float32) / 255
LINES = [(0.10, 3.62, 'Withstands more.'), (3.80, 9.75, 'Heals its own scratches.')]
SMALL = tmask('ZAM steel', F(34), -0.01); BIG = [tmask(l[2], F(69), -0.034) for l in LINES]
_y = np.arange(H, dtype=np.float32); TOPF = np.interp(_y, [0, 110, 185, 250, 310, 380], [1.0, 0.97, 0.84, 0.46, 0.15, 0.0]).astype(np.float32); TOPF = cv2.GaussianBlur(TOPF[:, None], (1, 1), 0)[:, None, None].reshape(H, 1, 1)
def blit(f, m, col, x, y, op):
    if op <= 0.004: return
    h, w = m.shape; x, y = int(round(x)), int(round(y)); a = (m * op)[..., None]; r = f[y:y + h, x:x + w]; r += (np.array(col, np.float32) - r) * a[:r.shape[0], :r.shape[1]]
def words(f, t):
    blit(f, SMALL, DEEP, 58, 48, 1.0)
    for (a, b, _), m in zip(LINES, BIG): op = T.seg(t, a, a + 0.26) * (1 - T.seg(t, b - 0.18, b)); blit(f, m, INK, 55, 88 + 10 * (1 - T.seg(t, a, a + 0.30)), op)


# ---------------------------------------------------------------- what stands behind the pillars
def sky_in(t): return T.seg(t, 0.40, 1.30) * (1 - T.seg(t, 8.60, 9.25))
_ea = (P0.al < 0.999); _er = np.where(_ea.any(1))[0]; ER = slice(0, int(_er.max()) + 2)                       # the rows where something of it is seen
AL3 = P0.al[ER][..., None]
def behind(lin, sky, k):
    L = lin.copy()
    if k > 0.002: fx.under(ptr(L), ptr(P0.al), ptr(sky_full(sky)), ctypes.c_long(W * H))
    img = film(L)
    if k < 0.998:
        c = film(lin[ER] / np.maximum(AL3, 1e-3)).astype(np.float32); iv = c * AL3 + IV * (1 - AL3); img[ER] = np.clip(iv * (1 - k) + img[ER].astype(np.float32) * k + 0.5, 0, 255) if k > 0.002 else np.clip(iv + 0.5, 0, 255)
    return img


# ---------------------------------------------------------------- one frame
_g = np.mgrid[0:H, 0:W].astype(np.float32)
def frame(t, sky, text=True):
    q = T.light(t); wt = T.wet(t); lin = P0.at(q, wt); lins = [None, None]
    cy, cx = [int(v) for v in (625 - y0, 258 - x0)]; E = PW.at(q, 0.0)[cy - 12:cy + 12, cx - 12:cx + 12].reshape(-1, 3).mean(0) if T.scratch(t) > 0 else None
    r, dr, op = circle_state(t)
    if CL and T.scratch(t) > 0: lins = [c.lin(q, t, wt, E) for c in CL] if dr > 0.01 else [CL[0].F.at(q, wt) * COOL, CL[1].lin(q, t, wt, E)]
    if CL: fresh_wide(lin, q, t, wt, [CL[0].F.at(q, wt) * COOL if T.scratch(t) > 0 else None, lins[1]])
    rust_wide(lin, q, t); stain(lin, t); img = behind(lin, sky, sky_in(t)); rk = T.rain(t); img = rainfall(img, t, rk, q); f = img.astype(np.float32)
    if CL and dr > 0.01:
        f *= 1 - 0.20 * op
        for c, L in zip(CL, lins):
            m = 1 + (c.mag - 1) * (op ** 1.25); X, Y = c.c; R1 = r; b = int(R1 + 26); x_, y_ = int(round(X)) - b, int(round(Y)) - b; n = 2 * b; M = np.float32([[m, 0, X - x_ - m * X], [0, m, Y - y_ - m * Y]]); big = cv2.warpAffine(img, M, (n, n), flags=cv2.INTER_CUBIC if m > 1.3 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
            if op > 0.02:
                z = film(L); z = c.dr.wet(z, t, 0.45 + 0.55 * q['dn']); s = m / c.mag; N = np.float32([[s, 0, X - x_ - s * c.n / 2], [0, s, Y - y_ - s * c.n / 2]]); zz = cv2.GaussianBlur(z, (0, 0), 0.40 / s) if s < 0.75 else z; mac = cv2.warpAffine(zz, N, (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
                e = np.zeros((c.n, c.n), np.float32); e[14:-14, 14:-14] = 1; e = cv2.GaussianBlur(e, (0, 0), 7); em = cv2.warpAffine(e, N, (n, n), flags=cv2.INTER_LINEAR)[..., None] * T.seg(op, 0.04, 0.45); big = big * (1 - em) + mac * em
            gy, gx = np.mgrid[0:n, 0:n].astype(np.float32); d = np.hypot(gx - (X - x_), gy - (Y - y_)); disc = np.clip(R1 - d + 0.5, 0, 1)[..., None] * min(1.0, op * 6); sh = np.exp(-(np.clip(np.hypot(gx - (X - x_), gy - (Y - y_) - 6 * op) - R1, 0, None) / 10.0) ** 2)[..., None] * 0.34 * op; roi = f[y_:y_ + n, x_:x_ + n]; roi *= 1 - sh * (1 - disc); roi += (big - roi) * disc
            an = (np.degrees(np.arctan2(gx - (X - x_), -(gy - (Y - y_)))) + 360) % 360; w = 2.0 + 1.6 * op; ring = np.clip(w - np.abs(d - R1 + w * 0.5) + 0.5, 0, 1) * np.clip((dr * 372 - an) / 8.0, 0, 1); roi += (np.array([240, 249, 252], np.float32) - roi) * ring[..., None]
    f += (IV - f) * TOPF
    if text: words(f, t)
    v = T.ivory(t)
    if v > 0: f += (IV - f) * v
    return np.clip(f + 0.5, 0, 255).astype(np.uint8)


