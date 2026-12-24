"""Which moments of the film become frames, and where the camera stands at each: close to the two tops while the edge rusts,
back out as the circles open, and a slow move in on the last day. All in pixels of the 960 x 1200 picture."""
import numpy as np, cv2
OW, OH = 760, 880; W0 = 960.0
PART = [(0.11, 1.45, 10), (1.45, 3.62, 28), (3.62, 4.06, 12), (4.06, 4.80, 24), (4.80, 7.10, 26), (7.10, 7.70, 19), (7.70, 9.50, 13)]
TIMES = [round(float(a + (b - a) * k / n), 4) for a, b, n in PART for k in range(n)] + [9.50]
KEYS = [(0.11, 1.00, 480, 640), (0.60, 1.00, 480, 640), (1.35, 1.04, 480, 632), (2.55, 1.36, 482, 520), (3.45, 1.36, 482, 545), (4.02, 1.30, 480, 590), (4.80, 1.06, 474, 632), (7.10, 1.06, 474, 632), (7.75, 1.00, 480, 640), (9.50, 1.10, 484, 672)]


def cam(t):
    """Smooth between the keys: no speed at a key, so every move eases out and in."""
    for (a, *p), (b, *q) in zip(KEYS, KEYS[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a); u = u * u * u * (u * (6 * u - 15) + 10); z = float(np.exp(np.log(p[0]) * (1 - u) + np.log(q[0]) * u)); return [z, p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u]
    return list(KEYS[-1][1:])


def shoot(f, c):
    z, cx, cy = c; w = W0 / z; h = w * OH / OW; cx = min(max(cx, w / 2), 960 - w / 2); cy = min(max(cy, h / 2), 1200 - h / 2); s = OW / w; M = np.float32([[s, 0, OW / 2 - s * cx], [0, s, OH / 2 - s * cy]])
    g = cv2.GaussianBlur(f, (0, 0), 0.42 * (1 / s - 0.55)) if s < 1 else f; o = cv2.warpAffine(g, M, (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(o, 1.30, cv2.GaussianBlur(o, (0, 0), 1.1), -0.30, 0)


def cuts():
    """Where the circles grow or shrink from one frame to the next: there the page changes frames without blending, or their rings would show twice."""
    def ring(t):
        a, b, c, d = 4.12, 4.78, 7.10, 7.66; g = lambda t, p, q: (lambda u: u * u * (3 - 2 * u))(min(max((t - p) / (q - p), 0), 1)); op = g(t, a + 0.24, b) * (1 - g(t, c, d - 0.04)); dr = g(t, a, a + 0.26) * (1 - g(t, d - 0.02, d + 0.14)); return op, dr
    f = [i for i in range(len(TIMES) - 1) if max(abs(p - q) for p, q in zip(ring(TIMES[i]), ring(TIMES[i + 1]))) > 0.004]; out = []
    for i in f:
        if out and out[-1][1] == i: out[-1][1] = i + 1
        else: out.append([i, i + 1])
    return out


def meta():
    """What the page needs: the camera of every frame as (zoom, middle x, middle y), the middle as a share of the full picture's width."""
    out = []
    for t in TIMES:
        z, cx, cy = cam(t); w = W0 / z; h = w * OH / OW; cx = min(max(cx, w / 2), 960 - w / 2); cy = min(max(cy, h / 2), 1200 - h / 2); out.append([round(z, 4), round(cx / W0, 5), round(cy / W0, 5)])
    return {'n': len(TIMES), 'cam': out, 't': TIMES, 'cut': cuts()}


if __name__ == '__main__': print(len(TIMES), [(i, t) for i, t in enumerate(TIMES) if i % 8 == 0])
