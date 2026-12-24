"""Pictures for the page: cut to size and saved as WebP with their transparency.  python3 webp.py in.png name w1,w2,w3 [quality]"""
import sys, numpy as np
from PIL import Image
src, name, ws, q = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(',')], int(sys.argv[4]) if len(sys.argv) > 4 else 82
im = Image.open(src).convert('RGBA'); a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; pm = Image.fromarray(np.clip(np.dstack([a[..., :3] * al, a[..., 3]]) + 0.5, 0, 255).astype('uint8'))
for w in ws:
    h = round(im.height * w / im.width); r = np.asarray(pm.resize((w, h), Image.LANCZOS)).astype(np.float32); A = r[..., 3:] / 255; c = np.where(A > 0.004, r[..., :3] / np.maximum(A, 0.004), 0); o = Image.fromarray(np.clip(np.dstack([c, r[..., 3]]) + 0.5, 0, 255).astype('uint8'), 'RGBA')
    p = '/home/claude/st_green_website/public/img/%s-%d.webp' % (name, w); o.save(p, 'WEBP', quality=q, method=6, alpha_quality=90, exact=False)
    import os; print(p.split('/')[-1], (w, h), os.path.getsize(p))
