"""What the living film adds: the rainy frames without their rain (the page draws it), and at each resting place a loop of drifting clouds.
  python3 film7.py dry <outdir>   |   python3 film7.py loop <outdir> <t> <frames> <days a frame>"""
import os, sys, json
os.environ['NORAIN'] = '1'; os.environ.setdefault('MAIN', '/home/claude/work/render/z6/main')
import numpy as np, cv2, subprocess
sys.path.insert(0, '/home/claude/work/render/z6'); OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
import film6 as F, cam6 as K
C, T = F.C, F.T
if sys.argv[1] == 'dry':
    ids = [i for i, t in enumerate(K.TIMES) if T.rain(t) > 0.005]; print(len(ids), ids)
    for i in ids:
        p = '%s/%03d.png' % (OUT, i)
        if os.path.exists(p): continue
        t = K.TIMES[i]; s = C.make_sky([t * T.FPS])[0]; cv2.imwrite(p, K.shoot(F.pic(t, s), K.cam(t)), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print('rain', json.dumps([round(float(T.rain(t)), 2) for t in K.TIMES])); print('done dry')
else:
    i = min(range(len(K.TIMES)), key=lambda j: abs(K.TIMES[j] - float(sys.argv[3]))); t = K.TIMES[i]; n = int(sys.argv[4]); dd = float(sys.argv[5]); x = n // 3      # x: how many are blended from the end into the start
    P = T.sky_params([t * T.FPS] * (n + x))
    for j in range(n + x): P[j, 18] += 1500.0 * dd * j; P[j, 19] += -4300.0 * dd * j; P[j, 20] += 900.0 * dd * j
    old = T.sky_params; T.sky_params = lambda frames: P; C.T.sky_params = T.sky_params; sk = C.make_sky([t * T.FPS] * (n + x)); T.sky_params = old
    f = [K.shoot(F.pic(t, sk[j]), K.cam(t)).astype(np.float32) for j in range(n + x)]
    for j in range(x): u = (j + 0.5) / x; u = u * u * (3 - 2 * u); f[j] = f[n + j] * (1 - u) + f[j] * u
    for j in range(n): cv2.imwrite('%s/%02d.png' % (OUT, j), np.clip(f[j] + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print('done loop', i, t, n)
