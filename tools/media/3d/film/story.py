"""The timeline of the loop: 10 seconds, one shot, days racing by. Everything else reads its cues from here."""
import numpy as np, math
FPS = 30; DUR = 10.0; N = int(FPS * DUR); NS = 24
AZ = math.radians(18.0)


def ramp(t, a, b): return min(max((t - a) / (b - a), 0.0), 1.0)
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seg(t, a, b): return ease(ramp(t, a, b))
def bump(t, a, b, c, d): return seg(t, a, b) * (1 - seg(t, c, d))


# ---- days: how many have passed at time t. Starts gently, runs, slows into the last evening.
_ts = np.linspace(0, DUR, 2001)
_v = np.array([0.42 + 0.46 * seg(t, 0.2, 1.5) - 0.70 * seg(t, 8.35, 9.15) - 0.42 * bump(t, 3.95, 4.20, 4.75, 5.05) - 0.50 * bump(t, 6.05, 6.35, 7.40, 7.75) for t in _ts])
_D = np.concatenate([[0], np.cumsum((_v[1:] + _v[:-1]) / 2 * np.diff(_ts))])
D0 = 0.23
def day(t): return D0 + float(np.interp(t, _ts, _D))
NIGHT = 0.15                                    # share of a day that is dark
def phase(t): return day(t) % 1.0

# ---- weather
RAINS = [(1.45, 2.60, 1.0), (4.95, 6.05, 1.0), (7.75, 8.35, 0.8)]
def rain(t): return max(k * bump(t, a, a + 0.22, b - 0.22, b) for a, b, k in RAINS)
def cloud(t): return max(k ** 0.5 * bump(t, a - 0.50, a + 0.05, b - 0.12, b + 0.34) for a, b, k in RAINS)
def wet(t):
    w = 0.0
    for a, b, k in RAINS: w = max(w, seg(t, a + 0.02, a + 0.30) * (1 - seg(t, b + 0.12, b + 0.85)))
    return w

# ---- the sun: where it is on its path, how strong, what colour
def sun_dir(u):
    th = math.radians(102.0 - 204.0 * u); el = math.radians(5.0 + 53.0 * math.sin(math.pi * u) ** 0.85); return th, el


def light(t):
    """kappa: place on the sun's path (0..NS-1); s: sun; a: clear sky; o: overcast sky; colours."""
    f = phase(t); u = f / (1 - NIGHT)
    if u <= 1: th, el = sun_dir(u); e = math.degrees(el); k = u * (NS - 1); up = min(1.0, max(0.0, (min(u, 1 - u)) / 0.10))
    else: k = NS - 1 if u < 1 + NIGHT / (1 - NIGHT) / 2 else 0; th, el = sun_dir(0.0 if k == 0 else 1.0); e = 5.0; up = 0.0
    c = cloud(t); w = np.clip((e - 5) / 32.0, 0, 1)
    col = np.array([1.04, 0.62 + 0.33 * w ** 0.6, 0.30 + 0.48 * w ** 0.55])
    fl = 0.86 + 0.14 * math.sin(2 * math.pi * (1.9 * t + 0.25 * math.sin(3.1 * t)))        # thin clouds crossing the sun
    s = 1.22 * (0.62 + 0.38 * w) * ease(up) * (1 - c) ** 1.6 * fl
    dn = 0.80 + 0.20 * ease(min(1.0, (min(u, 1 - u) if u <= 1 else 0.0) / 0.10))            # evenings and nights are dimmer, never black
    ac = np.array([1.0, 1.0, 1.0]) * dn + np.array([-0.05, 0.0, 0.10]) * (1 - dn)
    a = (0.60 + 0.42 * (1 - ease(up))) * (1 - c); o = (1.40 + 0.16 * math.sin(5.1 * t)) * c * (0.74 + 0.26 * dn)
    return {'k': k, 's': s, 'sc': col, 'a': a, 'ac': ac, 'o': o, 'el': el, 'th': th, 'dn': dn, 'c': c, 'u': u, 'w': w, 'up': up}


# ---- rust, scratch, circles
T_SCR = (3.72, 3.98)                            # the scratch is drawn on both
LENS = (4.12, 4.78, 7.10, 7.66)                 # circles open together, close together
def lens(t): return seg(t, LENS[0], LENS[1]) * (1 - seg(t, LENS[2], LENS[3]))
def scratch(t): return ramp(t, *T_SCR)
def rust_edge(t): return float(np.interp(t, [1.55, 2.6, 3.7, 5.0, 7.7, 9.3], [0.0, 0.34, 0.52, 0.64, 0.84, 1.0])) if t > 1.55 else -0.2
def rust_scr(t): return float(np.interp(t, [5.05, 5.6, 6.3, 7.0, 7.7, 9.2], [0.0, 0.20, 0.46, 0.62, 0.74, 1.0])) if t > 5.05 else -0.2
def heal(t): return float(np.interp(t, [5.05, 6.75], [0.0, 1.0])) if t > 5.05 else -0.2
FADE_IN = 0.34; FADE_OUT = (9.62, 10.0)
def ivory(t): return max(1 - seg(t, 0.0, FADE_IN), seg(t, *FADE_OUT))


def sky_params(frames):
    P = np.zeros((len(frames), 24), np.float32)
    for i, n in enumerate(frames):
        t = n / FPS; q = light(t); th, el = q['th'], q['el']
        d = np.array([math.sin(th) * math.cos(el), -math.cos(th) * math.cos(el), math.sin(el)])
        r = np.array([math.cos(AZ), math.sin(AZ), 0]); f = np.array([-math.sin(AZ), math.cos(AZ), 0])
        c = q['c']; dn = q['dn']; w = q['w']; low = 1 - w
        s = np.array([d @ r, d @ f, max(d[2], 0.03)])
        sc = q['sc'] * (0.70 + 0.30 * w) * ease(q['up']) * (1 - 0.80 * c) * 1.0
        amb = (np.array([0.46, 0.53, 0.62]) * (1 - c) + np.array([0.42, 0.445, 0.47]) * c) * (0.42 + 0.58 * dn)
        hz = (np.array([0.98, 0.94, 0.84]) * (1 - c) + np.array([0.72, 0.73, 0.72]) * c) * (0.42 + 0.58 * dn); hz = hz * (1 + low * (1 - c) * np.array([0.10, -0.10, -0.30]))
        zn = (np.array([0.24, 0.44, 0.70]) * (1 - c) + np.array([0.45, 0.48, 0.505]) * c) * (0.42 + 0.58 * dn); zn = zn * (1 + low * (1 - c) * np.array([0.10, -0.06, -0.10]))
        cov = 0.335 + 0.035 * math.sin(1.7 * t) + 0.55 * c; D = day(t)
        P[i, 0:3] = s; P[i, 3:6] = sc; P[i, 6:9] = amb; P[i, 9:12] = hz; P[i, 12:15] = zn
        P[i, 15] = cov; P[i, 16] = 0.0100 + 0.004 * c; P[i, 17] = 0.60 + 0.30 * c
        P[i, 18] = 1500.0 * D; P[i, 19] = -4300.0 * D; P[i, 20] = 900.0 * D; P[i, 21] = 1.0; P[i, 22] = 30000.0 - 10000.0 * c; P[i, 23] = 26.0
    return P


if __name__ == '__main__':
    print('days in the loop: %.2f' % (day(DUR) - D0))
    for t in np.arange(0, 10.01, 0.4): q = light(t); print('%.1f  day %.2f  phase %.2f  k %4.1f  sun %.2f  clear %.2f  cloudy %.2f  rain %.2f  wet %.2f  lens %.2f  edge %.2f' % (t, day(t), phase(t), q['k'], q['s'], q['a'], q['o'], rain(t), wet(t), lens(t), rust_edge(t)))
