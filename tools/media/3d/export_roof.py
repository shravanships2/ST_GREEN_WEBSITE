"""The 3D design's pictures for the page.  python3 export_roof.py [build|spin|sun|home]"""
import sys, os, glob, shutil
from PIL import Image
SITE = '/home/claude/st_green_website/'; REELS = SITE + 'src/reels/'; PICS = SITE + 'public/img/roof/'
def out(src, dst, w, q):                      # dst: the whole path
    im = Image.open(src).convert('RGBA')
    if im.width != w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True); im.save(dst, 'WEBP', quality=q, method=6, alpha_quality=80, exact=False); return os.path.getsize(dst)
def run(name, files, fmt, w, q):
    t = [out(f, fmt % i, w, q) for i, f in enumerate(files)]
    if t: print(name, len(t), 'pictures, %d KB, largest %d KB' % (sum(t) / 1024, max(t) / 1024))
want = sys.argv[1:] or ['build', 'spin', 'sun', 'home']
def all_of(d, n):                             # while the renders are still coming in, a missing picture is its neighbour before it
    o = []
    for i in range(n): p = '%s/%03d.png' % (d, i); o.append(p if os.path.exists(p) else o[-1] if o else None)
    miss = sum(1 for i in range(n) if not os.path.exists('%s/%03d.png' % (d, i))); print(d, 'missing', miss) if miss else None; return o
if 'build' in want: run('build', all_of('rb', 44), REELS + 'build/%02d.webp', 960, 60)
if 'spin' in want: run('spin', all_of('rs', 60), REELS + 'spin/%02d.webp', 960, 60)
if 'sun' in want:
    run('sun', sorted(glob.glob('rsun/*.png')), REELS + 'day/%02d.webp', 1120, 68)
    for i in (0, 6, 12): shutil.copy(REELS + 'day/%02d.webp' % i, PICS + 'd%02d.webp' % i)      # the PDF page shows these three
if 'home' in want:
    f = sorted(glob.glob('rhome/*.png')) or sorted(glob.glob('rsun/*.png'))[6:7]
    print('home', out(f[0], PICS + 'home-800.webp', 800, 76) // 1024, out(f[0], PICS + 'home-1400.webp', 1400, 74) // 1024, 'KB from', f[0])
