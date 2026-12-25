"""The new pictures for the site. python3 export8.py [pop] [popday] [shield] [wash] [home] [how]"""
import sys, os, glob
from PIL import Image
Z, S = '/home/claude/work/render/z8/', '/home/claude/st_green_website/'
want = sys.argv[1:]
def reel(name, files, w, q, aq=80, mode='RGBA'):
    d = S + 'src/reels/' + name; os.makedirs(d, exist_ok=True)
    for f in glob.glob(d + '/*.webp'): os.remove(f)
    n = 0
    for i, f in enumerate(files):
        im = Image.open(f).convert(mode); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width != w else im
        im.save('%s/%02d.webp' % (d, i), 'WEBP', quality=q, method=6, **({'alpha_quality': aq} if mode == 'RGBA' else {})); n += os.path.getsize('%s/%02d.webp' % (d, i))
    print(name, len(files), 'pictures', n // 1024, 'KB')
have = lambda d: sorted(glob.glob(Z + d + '/[0-9]*.png'))
if 'pop' in want: f = have('pop'); reel('pop', f if len(f) == 64 else [x for x in f if int(os.path.basename(x)[:3]) % 2 == 0] + [Z + 'pop/063.png'], 760, 60)
if 'popday' in want: reel('popday', have('popsun'), 760, 62)
if 'shield' in want: reel('shield', have('shield'), 540, 56, 66)
if 'wash' in want: reel('wash', have('wash'), 560, 58, mode='RGB')
if 'home' in want: Image.open(Z + 'why/home-off.png').convert('RGB').resize((480, 600), Image.LANCZOS).save(S + 'public/img/why/home-off.webp', 'WEBP', quality=72, method=6)
if 'shieldpic' in want: f = have('shield'); im = Image.open(f[len(f) // 2]).convert('RGBA'); im.save(S + 'public/img/shield-600.webp', 'WEBP', quality=84, method=6, alpha_quality=92); print(os.path.getsize(S + 'public/img/shield-600.webp') // 1024, 'KB')
if 'how' in want:
    for a, b in (('day', 'on-grid'), ('eve', 'hybrid')): Image.open(Z + 'how/%s.png' % a).convert('RGB').save(S + 'public/img/how/%s.webp' % b, 'WEBP', quality=78, method=6); print(b, os.path.getsize(S + 'public/img/how/%s.webp' % b) // 1024, 'KB')
