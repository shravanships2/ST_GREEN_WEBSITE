import sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
bg = tuple(int(sys.argv[3][i:i+2], 16) for i in (0, 2, 4)) if len(sys.argv) > 3 else (244, 240, 229)
im = Image.open(src).convert('RGBA')
base = Image.new('RGBA', im.size, bg + (255,))
base.alpha_composite(im)
base.convert('RGB').save(out, quality=90)
print(im.size)
