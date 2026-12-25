"""The anchoring sequence for the page: one picture of the empty slab, and for every step only what differs from it.  python3 export_anc.py [n]"""
import sys, os, glob, numpy as np, cv2
from PIL import Image
SITE = '/home/claude/st_green_website/'; OUT = SITE + 'src/reels/anchor/'; os.makedirs(OUT, exist_ok=True); n = int(sys.argv[1]) if len(sys.argv) > 1 else 64
rd = lambda p: np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
B = rd('anc/-02.png'); ba = B[..., 3]; tot = 0; big = 0
def save(rgb, a, o, q): Image.fromarray(np.dstack([np.clip(rgb + 0.5, 0, 255), np.clip(a + 0.5, 0, 255)]).astype(np.uint8), 'RGBA').save(o, 'WEBP', quality=q, method=6, alpha_quality=80); return os.path.getsize(o)
print('slab', save(B[..., :3], ba, SITE + 'public/img/anchor/slab.webp', 70))
for f in glob.glob(OUT + '[0-9]*.webp'): os.remove(f)
for i in range(n):
    p = 'anc/%03d.png' % i
    if not os.path.exists(p): continue
    F = rd(p); fa = F[..., 3] / 255; d = np.abs(F[..., :3] - B[..., :3]).max(2) * np.minimum(fa, ba / 255); d = cv2.GaussianBlur(d, (0, 0), 1.2)
    m = np.clip((d - 3.0) / 4.0, 0, 1); hard = cv2.dilate((m > 0.5).astype(np.uint8), np.ones((3, 3), np.uint8)); k, lab, st, _ = cv2.connectedComponentsWithStats(hard, connectivity=8); keep = np.isin(lab, [j for j in range(1, k) if st[j, 4] > 90]); m *= cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.0); m = np.maximum(m, cv2.GaussianBlur((keep & (m > 0.7)).astype(np.float32), (0, 0), 0.7))
    a = np.where(ba > 250, np.clip(m, 0, 1) * 255, F[..., 3]); a = np.where((ba > 0) & (ba <= 250), np.maximum(F[..., 3], 0), a)      # over the slab: only what changed; beside it: what stands there
    a[a < 6] = 0; rgb = F[..., :3].copy(); see = (a > 0).astype(np.float32)[..., None]; fill = cv2.GaussianBlur(rgb * see, (0, 0), 9) / np.maximum(cv2.GaussianBlur(see, (0, 0), 9)[..., None] if see.ndim == 2 else cv2.GaussianBlur(see[..., 0], (0, 0), 9)[..., None], 1e-3); rgb = np.where(a[..., None] > 0, rgb, np.where(cv2.GaussianBlur(see[..., 0], (0, 0), 9)[..., None] > 0.02, fill, 120))
    s = save(rgb, a, OUT + '%02d.webp' % i, 62); tot += s; big = max(big, s)
    if i % 9 == 4:
        ov = a[..., None] / 255; c = B[..., :3] * (ba[..., None] / 255); r = c * (1 - ov) + rgb * ov; t = F[..., :3] * fa[..., None]; print(i, s, 'share %.2f' % (a > 0).mean(), 'worst', np.abs(r - t).max().round(1), 'mean %.3f' % np.abs(r - t).mean())
print('total %d KB, largest %d KB' % (tot / 1024, big / 1024))
