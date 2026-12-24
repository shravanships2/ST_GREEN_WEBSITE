"""Lays the supplied Sungrow wordmark on the inverter's front, in its own colour, in the picture's perspective.  python3 invlogo.py in.png out.png"""
import sys, json, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32); H, W = im.shape[:2]; m = np.asarray(Image.open('/home/claude/work/render/z5/tex/sungrow_mask.png').convert('L')).astype(np.float32) / 255
q = np.float32([[x * W, y * H] for x, y in json.load(open(src.replace('.png', '.json')))['logo']]); S = 4; h, w = m.shape; K = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q * S)
k = w / (np.linalg.norm(q[1] - q[0]) * S); mm = cv2.GaussianBlur(m, (0, 0), 0.45 * k) if k > 1 else m
a = cv2.warpPerspective(mm, K, (W * S, H * S), flags=cv2.INTER_LINEAR); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)[..., None]
lum = im[..., :3].mean(-1, keepdims=True); c = q.mean(0).astype(int); ref = np.median(lum[c[1] - 40:c[1] + 40, c[0] - 40:c[0] + 40]); sh = np.clip(cv2.GaussianBlur(lum[..., 0], (0, 0), 3)[..., None] / ref, 0.85, 1.1)
col = np.array([254, 121, 0], np.float32); im[..., :3] += (np.clip(col * sh, 0, 255) - im[..., :3]) * a; Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)).save(out); print('logo %d px wide' % np.linalg.norm(q[1] - q[0]))
