"""Web pictures of the sample roof: the bare roof and the noon frame in two sizes, the day's frames in one."""
import os, sys
from PIL import Image
OUT = '/home/claude/work/site/img/'; SRC = 'h2/final/'
TIMES = ['0900', '0930', '1000', '1030', '1100', '1130', '1200', '1230', '1300', '1330', '1400', '1430', '1500']
have = [t for t in TIMES if os.path.exists(SRC + t + '.png')]
def nearest(t): return min(have, key=lambda h: abs(int(h[:2]) * 60 + int(h[2:]) - int(t[:2]) * 60 - int(t[2:])))
def save(src, name, w, q):
    im = Image.open(SRC + src + '.png').convert('RGBA'); h = round(im.size[1] * w / im.size[0])
    (im if w == im.size[0] else im.resize((w, h), Image.LANCZOS)).save(OUT + name, 'WEBP', quality=q, method=6, alpha_quality=88)
    return os.path.getsize(OUT + name) / 1024
tot = 0
for w in (800, 1400):
    tot += save('bare', 'roof-bare-%d.webp' % w, w, 80); tot += save(nearest('1200'), 'roof-1200-%d.webp' % w, w, 80)
    tot += save('map', 'roof-map-%d.webp' % w, w, 80)
for t in TIMES:
    kb = save(nearest(t), 'sun-%s.webp' % t, 1000, 74); tot += kb
print('have', have, 'missing', [t for t in TIMES if t not in have], 'total %.0f KB' % tot, 'frame %.0f KB' % kb)
