"""From light to the page:  python3 export6.py stills | guest | fly <n> | join <n> <quality>
stills: the wide pictures the film starts from, with nothing behind them. guest: the Pre-GI pillar with its shadow, on nothing.
fly: the flight on the page's ivory. join: numbers all film pictures in one row, writes them as WebP and what the page needs to know."""
import sys, os, json, glob, numpy as np, cv2
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
os.chdir('/home/claude/work/render/z6'); sys.path.insert(0, '.')
import tone
PUB = '/home/claude/st_green_website/public/img/'; DATA = '/home/claude/st_green_website/src/data/film.json'; OUT = '/home/claude/st_green_website/src/reels/film/'; PIC = PUB + 'pillar/'
SHY = np.array([2, 1, 0], np.uint8)
def sharp(f, k): return cv2.addWeighted(f, 1 + k, cv2.GaussianBlur(f, (0, 0), 1.0), -k, 0)
def rgba(c, a): return Image.fromarray(np.dstack([np.clip(c[..., ::-1] + 0.5, 0, 255), np.clip(a * 255 + 0.5, 0, 255)]).astype(np.uint8), 'RGBA')
what = sys.argv[1]
if what == 'stills':
    for k in sys.argv[2:] or ('full', 'bare', 'panels'):
        c, a = tone.cut(*(lambda r: (r[..., :3], r[..., 3]))(tone.calm(tone.rd('still/w_%s.exr' % k)))); p = c * a[..., None]
        for w, q in ((640, 82), (1000, 80), (1600, 74)):
            f = lambda z: cv2.resize(z, (w, w), interpolation=cv2.INTER_AREA) if w != a.shape[0] else z
            aa = f(a.astype(np.float32)); cc = f(p.astype(np.float32)) / np.maximum(aa, 1e-3)[..., None]
            if w < 1600: cc = np.clip(cc + 0.25 * (cc - cv2.GaussianBlur(cc, (0, 0), 0.9)) * (aa > 0.98)[..., None], 0, 255)
            o = PUB + 'kw3b-%s-%d.webp' % (k, w); rgba(cc, aa).save(o, 'WEBP', quality=q, method=6, alpha_quality=92); print(o[len(PUB):], os.path.getsize(o))
if what == 'guest':
    W0 = 960.0; g = {k: tone.rd('guest/g_%s.exr' % k) for k in ('with', 'without', 'mask')}; m = np.clip(tone.calm(g['mask'])[..., 3], 0, 1)
    A, B = tone.on_ivory(tone.calm(g['with'])), tone.on_ivory(tone.calm(g['without'])); lum = lambda z: z @ np.array([0.0722, 0.7152, 0.2126], np.float32)
    r = cv2.GaussianBlur(lum(A), (0, 0), 1.0) / np.maximum(cv2.GaussianBlur(lum(B), (0, 0), 1.0), 1); sh = np.clip(1 - r - 0.02, 0, 0.9) / 0.98; slab = np.clip(g['without'][..., 3], 0, 1); sh *= slab
    far = cv2.dilate((m > 0.02).astype(np.uint8), np.ones((3, 3), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(((sh > 0.04) | (far > 0)).astype(np.uint8), connectivity=8); keep = lab == lab[int(np.argmax(m.max(1) > 0.9)) + 4, int(np.argmax(m[int(np.argmax(m.max(1) > 0.9)) + 4]))]; sh *= cv2.GaussianBlur(cv2.dilate(keep.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5)
    hard = (m > 0.995).astype(np.float32)[..., None]; near = cv2.GaussianBlur(A.astype(np.float32) * hard, (0, 0), 1.6) / np.maximum(cv2.GaussianBlur(hard[..., 0], (0, 0), 1.6), 1e-3)[..., None]; obj = A * hard + near * (1 - hard)
    dark = (A[(sh > 0.3) & (m < 0.01)].mean(0) - B[(sh > 0.3) & (m < 0.01)].mean(0) * (1 - sh[(sh > 0.3) & (m < 0.01)].mean())) / sh[(sh > 0.3) & (m < 0.01)].mean(); dark = np.clip(dark, 0, 60); print('shadow colour', dark.round(1), 'strongest', sh.max().round(2))
    al = m + (1 - m) * sh; col = (obj * m[..., None] + dark * ((1 - m) * sh)[..., None]) / np.maximum(al, 1e-3)[..., None]
    ys, xs = np.where(al > 0.012); y0, y1, x0, x1 = ys.min(), ys.max() + 1, max(xs.min() - 1, 0), xs.max() + 2
    k = 760 / W0; w, h = int(round((x1 - x0) * k)), int(round((y1 - y0) * k)); aa = cv2.resize(al[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_AREA); cc = cv2.resize((col * al[..., None])[y0:y1, x0:x1].astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) / np.maximum(aa, 1e-3)[..., None]
    os.makedirs(OUT, exist_ok=True); os.makedirs(PIC, exist_ok=True); rgba(cc, aa).save(PIC + 'pre-gi.webp', 'WEBP', quality=84, method=6, alpha_quality=90); json.dump([round(v / W0, 5) for v in (x0, y0, x1 - x0, y1 - y0)], open('guest.json', 'w')); print('pre-gi.webp', (w, h), os.path.getsize(OUT + 'pre-gi.webp'), open('guest.json').read())
    t = B.copy(); t = t * (1 - al[..., None]) + col * al[..., None]; cv2.imwrite('/tmp/guest.jpg', np.hstack([A, t, 128 + 4 * (t - A)]).clip(0, 255).astype(np.uint8), [1, 88])
if what == 'fly':
    n = int(sys.argv[2]); os.makedirs('ff', exist_ok=True)
    for i in range(n): cv2.imwrite('ff/%03d.png' % i, np.clip(sharp(tone.on_ivory(tone.calm(tone.rd('fly/f%03d.exr' % i))).astype(np.float32), 0.18) + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
if what == 'join':
    import cam6 as K
    n, q = int(sys.argv[2]), int(sys.argv[3]); M = K.meta(); cams = [[round(v, 5) for v in c] for c in json.load(open('fly/fly%d.json' % n))]
    src = ['ff/%03d.png' % i for i in range(n)] + ['weather/%03d.png' % i for i in range(M['n'])]
    for f in glob.glob(OUT + '[0-9]*.webp'): os.remove(f)
    def one(a):
        i, p = a; o = OUT + '%03d.webp' % i; f = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); f = np.maximum(f, SHY) - SHY; Image.fromarray(f).save(o, 'WEBP', quality=q if i >= n else q - 2, method=6); return os.path.getsize(o)          # a hair darker: the format can give 242 239 229 back exactly, 244 240 229 it cannot; the page adds the missing 2 1 0, so the film has no edge on the page
    with ThreadPoolExecutor(2) as ex: s = list(ex.map(one, enumerate(src)))
    json.dump({'w': 760, 'h': 880, 'fly': n, 'eye': [0.71438, 0.64714], 'names': [0.215, 0.695, 1.0333], 'guest': json.load(open('guest.json')), 'from': 0.62, 'cam': cams + M['cam'], 't': [-1] * n + M['t'], 'cut': [[a + n, b + n] for a, b in M['cut']]}, open(DATA, 'w'), separators=(',', ':'))
    print(len(s), 'pictures', sum(s), 'bytes; flight', sum(s[:n]), 'largest', max(s))
import shutil; shutil.copy(OUT + '000.webp', PIC + '000.webp')      # the film's opening picture is also fetched on its own, ahead of the rest
