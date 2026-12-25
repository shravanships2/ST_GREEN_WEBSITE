"""The living film, from pictures to the page:  python3 export7.py
Puts the dry pictures in place of the rainy ones, packs the loops of drifting clouds (soft pictures and one sharp mask each) and tells the page
where it rains, where the drops burst and which places have a loop."""
import os, sys, json, glob
os.environ['NORAIN'] = '1'; os.environ.setdefault('MAIN', '/home/claude/work/render/z6/main'); os.chdir('/home/claude/work/render/z6'); sys.path.insert(0, '.')
import numpy as np, cv2
from PIL import Image
import cam6 as K, comp6 as C
os.chdir('/home/claude/work/render/z6'); T, J = C.T, C.J; F = 54
PUB = '/home/claude/st_green_website/public/img/'; REELS = '/home/claude/st_green_website/src/reels/'; OUT = REELS + 'film/'; DATA = '/home/claude/st_green_website/src/data/film.json'
SHY = np.array([2, 1, 0], np.uint8)
s0 = s1 = 0
for p in sorted(glob.glob('dry/*.png')):
    i = int(os.path.basename(p)[:3]) + F; o = OUT + '%03d.webp' % i; s0 += os.path.getsize(o); f = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); f = np.maximum(f, SHY) - SHY; Image.fromarray(f).save(o, 'WEBP', quality=62, method=6); s1 += os.path.getsize(o)
print('rainy pictures: %d KB, dry: %d KB' % (s0 / 1024, s1 / 1024))
os.makedirs(PUB + 'sky', exist_ok=True)
for i in '123': os.makedirs(REELS + 'sky' + i, exist_ok=True)
loops = []
for name, t in (('l1', 3.0), ('l2', 4.62), ('l3', 7.0)):
    i = min(range(len(K.TIMES)), key=lambda j: abs(K.TIMES[j] - t)); base = cv2.imread('weather/%03d.png' % i).astype(np.float32); fr = [cv2.imread(p).astype(np.float32) for p in sorted(glob.glob('loop/%s/*.png' % name))]; n = len(fr)
    d = np.max([np.abs(f - fr[0]).max(2) for f in fr[1:]], 0); m = (cv2.GaussianBlur(d, (0, 0), 1.0) > 1.6).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4); m = np.isin(lab, [j for j in range(1, k) if st[j, 4] > 260]).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.9); w = cv2.erode(m, np.ones((5, 5), np.uint8)).astype(np.float32)[..., None]
    tot = 0
    for j, f in enumerate(fr):                       # where the pillars stand the sky runs on softly: it is never seen, and it packs small
        g = cv2.GaussianBlur(f * w, (0, 0), 14) / np.maximum(cv2.GaussianBlur(w, (0, 0), 14), 1e-4)[..., None]; g2 = cv2.GaussianBlur(f * w, (0, 0), 90) / np.maximum(cv2.GaussianBlur(w, (0, 0), 90), 1e-6)[..., None]; near = np.clip(cv2.GaussianBlur(w, (0, 0), 14) * 8, 0, 1)[..., None]; g = g * near + g2 * (1 - near); q = f * w + g * (1 - w)
        q = cv2.resize(q, (380, 440), interpolation=cv2.INTER_AREA); o = REELS + 'sky%s/%02d.webp' % (name[1], j); Image.fromarray(np.clip(q[..., ::-1] + 0.5, 0, 255).astype(np.uint8)).save(o, 'WEBP', quality=66, method=6); tot += os.path.getsize(o)
    A = np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8); o = PUB + 'sky/%s-mask.webp' % name[1]; Image.fromarray(np.dstack([np.zeros_like(A)] * 3 + [A]), 'RGBA').save(o, 'WEBP', quality=30, method=6, alpha_quality=80); print(name, i, 'n', n, 'share %.2f' % (m.mean()), 'loop %d KB, mask %.1f KB' % (tot / 1024, os.path.getsize(o) / 1024)); loops.append([i + F, n])
    cv2.imwrite('/tmp/loop_%s.jpg' % name, np.hstack([base, np.repeat(a[..., None] * 255, 3, 2), base * (1 - a[..., None]) + fr[12] * a[..., None]]).astype(np.uint8)[:, ::1], [1, 85])
M = json.load(open(DATA)); r5 = lambda v: round(float(v), 5)
M['rain'] = [F] + [round(float(T.rain(t)), 2) for t in K.TIMES]
M['ring'] = [[[r5(c.c[0] / 960), r5(c.c[1] / 960)] for c in C.CL], r5((C.RAD + 2) / 960)] + [[F + min(i for i, t in enumerate(K.TIMES) if C.circle_state(t)[2] > 0.5), F + max(i for i, t in enumerate(K.TIMES) if C.circle_state(t)[2] > 0.5)]]
M['tops'] = [[[r5(x / 960), r5(y / 960)] for x, y in J[w]['top']] for w in ('pregi', 'zam')]; M['roof'] = [r5(v / 960) for v in (J['slab'][0][1], J['slab'][1][1])]; M['loops'] = loops
json.dump(M, open(DATA, 'w'), separators=(',', ':')); print({k: M[k] for k in ('ring', 'tops', 'roof', 'loops')})
