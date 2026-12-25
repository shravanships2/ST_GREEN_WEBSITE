"""A tile of rust for the steel test: colour with its own light, seamless.  -> rust.png (512)"""
import numpy as np, cv2
N = 512
def nz(cells, seed):
    r = np.random.default_rng(seed); a = r.standard_normal((cells, cells)).astype(np.float32); a = np.tile(a, (3, 3)); a = cv2.resize(a, (N * 3, N * 3), interpolation=cv2.INTER_CUBIC)[N:2 * N, N:2 * N]; return (a - a.mean()) / a.std()
def fbm(c, seed, o=5, g=0.55): return sum(g ** i * nz(min(c * 2 ** i, 256), seed + i) for i in range(o)) / sum(g ** i for i in range(o))
def wrap(f, k): p = np.pad(f, 40, mode='wrap'); return cv2.GaussianBlur(p, (0, 0), k)[40:-40, 40:-40]
h = 0.55 * fbm(9, 1) + 0.45 * np.abs(fbm(16, 11)) * 1.3 + 0.30 * fbm(48, 21, 4); pits = np.clip(-fbm(26, 31, 4) - 0.55, 0, None); h = h - 1.1 * pits; h = wrap(h.astype(np.float32), 0.7)
gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
lit = np.clip(1 - 1.9 * gx * -0.55 - 1.9 * gy * -0.80, 0.35, 1.9)
t = np.clip((h - np.percentile(h, 4)) / (np.percentile(h, 97) - np.percentile(h, 4)), 0, 1); q = np.clip(0.5 + 0.28 * fbm(6, 51, 4), 0, 1)
stops = [(0.0, (46, 21, 11)), (0.28, (92, 41, 17)), (0.52, (150, 70, 22)), (0.74, (186, 95, 32)), (1.0, (214, 132, 62))]
u = np.clip(t * 0.75 + q * 0.25, 0, 1); col = np.stack([np.interp(u, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], -1)
col *= lit[..., None] ** 0.85; col *= (1 + 0.05 * nz(200, 61))[..., None]
cv2.imwrite('rust.png', np.clip(col[..., ::-1], 0, 255).astype(np.uint8))
