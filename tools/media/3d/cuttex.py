"""A sawn face of roof concrete: stones of many sizes in sandy cement. Writes tex/cut_a.png and tex/cut_h.png (500 x 150 mm)."""
import numpy as np, cv2, math
PM = 5.0; WM, HM = 500, 150; W, H = int(WM * PM), int(HM * PM); r = np.random.default_rng(12)
def noise(cell, seed, o=3):
    g = np.random.default_rng(seed); a = np.zeros((H, W), np.float32); k = 1.0
    for i in range(o):
        c = max(cell / 2 ** i, 1.0); n = g.normal(0, 1, (int(H / c) + 3, int(W / c) + 3)).astype(np.float32); a += k * cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC); k *= 0.55
    return (a - a.mean()) / a.std()
base = np.array([0.665, 0.635, 0.580], np.float32)                      # sRGB, warm grey cement
im = np.ones((H, W, 3), np.float32) * base; im *= (1 + 0.050 * noise(60, 1) + 0.035 * noise(9, 2) + 0.045 * noise(2.2, 3, 2))[..., None]; hgt = 0.5 + 0.02 * noise(6, 4) + 0.02 * noise(2, 5, 1)
tones = [((0.50, 0.485, 0.46), 4), ((0.41, 0.405, 0.395), 4), ((0.62, 0.59, 0.54), 3), ((0.52, 0.455, 0.385), 2.4), ((0.335, 0.335, 0.34), 1.8), ((0.68, 0.655, 0.61), 1.4), ((0.47, 0.43, 0.40), 2)]
tw = np.array([t[1] for t in tones]); tw = tw / tw.sum(); placed = []
def stone(R):
    for _ in range(60):
        x, y = r.uniform(-4, WM + 4), r.uniform(-4, HM + 4)
        if all((x - a) ** 2 + (y - b) ** 2 > (0.98 * (R + c) + 0.7) ** 2 for a, b, c in placed): placed.append((x, y, R)); return x, y
    return None
# coarse stones first, then finer ones in the gaps
sizes = np.concatenate([r.uniform(6.5, 9.5, 46), r.uniform(4.2, 6.5, 120), r.uniform(2.4, 4.2, 330), r.uniform(1.2, 2.4, 900)])
for R in sizes:
    q = stone(R)
    if not q: continue
    x, y = q; n = 26; A = r.normal(0, 1, 5) * np.array([0.0, 0.10, 0.07, 0.045, 0.03]); F = r.uniform(0, 6.28, 5); el = r.uniform(0.72, 1.0); th = r.uniform(0, 3.14); P = []
    for k in range(n):
        a = 2 * math.pi * k / n; rr = R * (1 + sum(A[i] * math.sin((i + 1) * a + F[i]) for i in range(5))); u, v = rr * math.cos(a), el * rr * math.sin(a); P.append((x + u * math.cos(th) - v * math.sin(th), y + u * math.sin(th) + v * math.cos(th)))
    P = np.int32(np.array(P) * PM * 16); x0, x1 = max(0, int((x - 1.6 * R) * PM)), min(W, int((x + 1.6 * R) * PM) + 2); y0, y1 = max(0, int((y - 1.6 * R) * PM)), min(H, int((y + 1.6 * R) * PM) + 2)
    if x1 <= x0 or y1 <= y0: continue
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [P - np.array([x0, y0]) * 16], 255, cv2.LINE_AA, 4); m = cv2.GaussianBlur(m, (0, 0), 0.7).astype(np.float32)[..., None] / 255
    c = np.array(tones[r.choice(len(tones), p=tw)][0], np.float32) * r.uniform(0.92, 1.08) * 1.12; c = base * 0.52 + c * 0.48; s = (slice(y0, y1), slice(x0, x1)); g = np.random.default_rng(int(r.integers(1e9))); hh, ww = m.shape[:2]
    t = cv2.resize(g.normal(0, 1, (max(3, hh // 7), max(3, ww // 7))).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC) * 0.045 + g.normal(0, 0.030, (hh, ww)).astype(np.float32); t = cv2.GaussianBlur(t, (0, 0), 0.7)
    rim = cv2.GaussianBlur(m[..., 0], (0, 0), 1.6); edge = np.clip(1 - np.abs(rim - 0.5) * 2.4, 0, 1)[..., None]
    im[s] = im[s] * (1 - m) + (c * (1 + t[..., None])) * m; im[s] *= 1 - 0.13 * edge; hgt[s] = hgt[s] * (1 - m[..., 0]) + (0.53 + 0.3 * t) * m[..., 0]
# a few air holes
for i in range(60):
    x, y, R = r.uniform(0, WM), r.uniform(0, HM), r.uniform(0.25, 0.9); cv2.circle(im, (int(x * PM * 16), int(y * PM * 16)), int(R * PM * 16), tuple(float(v) * 0.42 for v in base), -1, cv2.LINE_AA, 4); h8 = np.zeros((H, W), np.uint8)
sat = im.mean(2, keepdims=True); im = sat + (im - sat) * 1.0
cv2.imwrite('tex/cut_a.png', (np.clip(im[..., ::-1], 0, 1) * 255 + 0.5).astype(np.uint8)); cv2.imwrite('tex/cut_h.png', (np.clip(cv2.GaussianBlur(hgt.astype(np.float32), (0, 0), 0.8), 0, 1) * 65535).astype(np.uint16)); print(len(placed), 'stones')
cv2.imwrite('/tmp/cut.jpg', (np.clip(im[..., ::-1], 0, 1) * 255).astype(np.uint8)[:, :1250])
