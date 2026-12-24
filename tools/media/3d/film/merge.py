"""Puts the repainted front of the right-hand block into every light pass of the film."""
import OpenEXR, numpy as np, cv2, json, os, shutil, glob
A='/home/claude/work/render/z4/main/'; B='/home/claude/work/render/z5/lab/'; C='/home/claude/work/render/z5/main/'; os.makedirs(C, exist_ok=True)
J=json.load(open(A+'scene.json')); q=np.array(J['zam']['front']); print(q.tolist())
def rd(p):
    f=OpenEXR.File(p); ch=f.channels(); return (ch['RGBA'].pixels if 'RGBA' in ch else np.stack([ch[k].pixels for k in 'RGBA'],-1)).astype(np.float32)
H,W=1200,960; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(q*16)],255,cv2.LINE_AA,4); m=cv2.erode(m,np.ones((9,9),np.uint8)); m=cv2.GaussianBlur(m,(0,0),3.0).astype(np.float32)[...,None]/255
for p in sorted(glob.glob(A+'*.exr')):
    n=os.path.basename(p)
    if n[0]=='W': shutil.copy(p,C+n); continue
    a=rd(p); b=rd(B+n); assert a.shape==b.shape,(n,a.shape,b.shape); o=a.copy(); o[...,:3]=a[...,:3]*(1-m)+b[...,:3]*m
    if n in('A.exr','S12.exr'):
        r=(slice(890,1160),slice(450,880)); g=m[r][...,0]>0.99; ra=a[r][...,:3].mean(-1); rb=b[r][...,:3].mean(-1); print(n,'old/new brightness on the face %.4f %.4f'%(ra[g].mean(),rb[g].mean()),'alpha',b[r][...,3].min())
    OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGBA':o.astype(np.float16)}).write(C+n)
shutil.copy(A+'scene.json',C+'scene.json'); print(len(os.listdir(C)),'files')
