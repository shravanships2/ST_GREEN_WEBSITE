"""Stills and frames of the film for the site.  MAIN=<passes> python3 film5.py still out.jpg t,t,...  |  frames <outdir>"""
import os, sys, json, math
os.environ.setdefault('MAIN', '/home/claude/work/render/z5/main')
import numpy as np, cv2
sys.path.insert(0, '/home/claude/work/render/z5'); OUT = os.getcwd()
import comp5 as C
T = C.T
C.TOPF = C.TOPF * 0                      # the page melts the picture into the ivory itself
C.T.ivory = lambda t: 0.0
def pic(t, sk): return C.frame(t, sk, text=False)
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        ts = [float(x) for x in sys.argv[3].split(',')]; k = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5; sk = C.make_sky([t * T.FPS for t in ts])
        cv2.imwrite(os.path.join(OUT, sys.argv[2]), np.hstack([cv2.resize(pic(t, sk[i]), None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for i, t in enumerate(ts)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
    if sys.argv[1] in ('plan', 'frames', 'cam'):
        import cam5 as K
        ts = K.TIMES; cams = [K.cam(t) for t in ts]
        if sys.argv[1] == 'plan': print(len(ts)); print(json.dumps(K.meta())); sys.exit()
        if sys.argv[1] == 'cam':                      # look: a few of the frames as the page will get them
            ids = [int(v) for v in sys.argv[3].split(',')]
        else:                                         # film5.py frames outdir part parts
            os.makedirs(sys.argv[2], exist_ok=True); p, n = int(sys.argv[3]), int(sys.argv[4]); ids = [i for i in range(len(ts)) if not os.path.exists(os.path.join(sys.argv[2], '%03d.png' % i))][p::n]
        sk = C.make_sky([ts[i] * T.FPS for i in ids]) if sys.argv[1] == 'cam' else None
        if sk is None:
            os.system('true'); h = None
        ims = []
        for j, i in enumerate(ids):
            s = sk[j] if sk is not None else C.make_sky([ts[i] * T.FPS])[0]
            f = K.shoot(pic(ts[i], s), cams[i])
            if sys.argv[1] == 'cam': ims.append(f)
            else:
                cv2.imwrite(os.path.join(sys.argv[2], '%03d.png' % i), f, [cv2.IMWRITE_PNG_COMPRESSION, 1])
                if j % 10 == 0: print(j, len(ids)); sys.stdout.flush()
        if ims: cv2.imwrite(os.path.join(OUT, sys.argv[2]), np.hstack([cv2.resize(f, None, fx=0.55, fy=0.55, interpolation=cv2.INTER_AREA) for f in ims]), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print('done frames', len(ids))
