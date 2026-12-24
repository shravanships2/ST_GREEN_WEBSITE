import cv2, glob, os, sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
q=int(sys.argv[1]); O='/home/claude/st_green_website/public/img/film/'; os.makedirs(O,exist_ok=True)
def one(p):
    o=O+os.path.basename(p).replace('.png','.webp'); Image.fromarray(cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)).save(o,'WEBP',quality=q,method=6); return os.path.getsize(o)
with ThreadPoolExecutor(2) as ex: s=list(ex.map(one,sorted(glob.glob('frames/*.png'))))
print(len(s),'frames',sum(s),'bytes, largest',max(s),'average',sum(s)//len(s))
