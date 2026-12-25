"""z8: the same house seen whole, on a plinth, for the phone.
The sample roof as a model that turns: it is built up while the camera goes round it, the finished design from every side, and its day.
The house stands free here (no neighbour), with windows on all four walls. Same roof, table, sun and light as house.py.
  python roof7.py <build|spin|sun|bare> <w> <h> <spp> <out dir> <first> <last> [step]
build: 44 pictures, the camera comes round from the north-east to its home; spin: 60 pictures, 6 degrees apart, noon; sun: 13 pictures, 9 AM to 3 PM"""
import sys, os, math, time, json
sys.path.insert(0, '/home/claude/work/render')
import bpy
import numpy as np
from mathutils import Vector
from lib import *
import parts as P
import house as H
what, w, h, spp, out, f0, f1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], int(sys.argv[6]), int(sys.argv[7])
step = int(sys.argv[8]) if len(sys.argv) > 8 else 1
NB, NS = 64, 60
TIMES = ['0900', '0930', '1000', '1030', '1100', '1130', '1200', '1230', '1300', '1330', '1400', '1430', '1500']
reset(); sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100

# ---- the house, free-standing
M = H.mats(); H.house(M); o = H.PT
for n in ('next', 'nextp'): bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
for n in ('pEc', 'pWc'): bpy.data.objects[n].location.z = -1.5 * MM      # the coping meets without two faces in one plane
for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1))):
    xs, ys = sorted((sx * (H.LX - 28), sx * (H.LX + o + 27))), sorted((sy * (H.LY - 28), sy * (H.LY + o + 27))); box('cc%d' % i, (xs[0], ys[0], H.PH - 3), (xs[1], ys[1], H.PH + 47), M['cap'])
for i, x in enumerate((-2900.0, 1900.0)):
    box('wN%d' % i, (x - 700, H.LY + o, -2300), (x + 700, H.LY + o + 14, -1000), M['glassd']); box('wNf%d' % i, (x - 760, H.LY + o - 1, -2360), (x + 760, H.LY + o + 8, -940), M['cap'])
for i, y in enumerate((-2100.0, 1700.0)):
    box('wW%d' % i, (-H.LX - o - 14, y - 700, -2300), (-H.LX - o, y + 700, -1000), M['glassd']); box('wWf%d' % i, (-H.LX - o - 8, y - 760, -2360), (-H.LX - o + 1, y + 760, -940), M['cap'])

# ---- what the closer pictures never showed: the plinth it stands on, the front door, canopies over the windows
from lib import rounded_rect
M['plinth'] = mat_plain('plinth', (0.47, 0.465, 0.43), rough=0.85, spec=0.2)
PX, PY = H.LX + o + 1250.0, H.LY + o + 1250.0
prism('plinth', rounded_rect(2 * PX, 2 * PY, 900, 10), 260.0, (0, 0, -3460.0), (0, 0, 1), (1, 0, 0), (0, 1, 0), M['plinth'])
box('fdoor', (-150, -H.LY - o - 16, -3040), (950, -H.LY - o, -900), M['door']); box('fdoorf', (-230, -H.LY - o - 8, -3040), (1030, -H.LY - o + 1, -820), M['cap'])
box('fstep', (-450, -H.LY - o - 620, -3200), (1250, -H.LY - o, -3040), M['cap'])
for i, (x0, x1) in enumerate(((-2700, -900), (1700, 3500), (-450, 1250))): box('chS%d' % i, (x0, -H.LY - o - 420, -760), (x1, -H.LY - o, -680), M['cap'])
for i, y in enumerate((-2100.0, 1700.0)):
    box('chE%d' % i, (H.LX + o, y - 900, -760), (H.LX + o + 420, y + 900, -680), M['cap']); box('chW%d' % i, (-H.LX - o - 420, y - 900, -760), (-H.LX - o, y + 900, -680), M['cap'])
for i, x in enumerate((-2900.0, 1900.0)): box('chN%d' % i, (x - 900, H.LY + o, -760), (x + 900, H.LY + o + 420, -680), M['cap'])

# ---- the table on it, every part with a moment of its own
off = H.table_offset(); before = set(bpy.data.objects); P.structure(M); P.panels(M); table = [b for b in bpy.data.objects if b not in before]
parts = []
def ramp(a, b, u): return max(0.0, min(1.0, (u - a) / float(b - a)))
def out3(u): return 1 - (1 - u) ** 3
def long_axis(v):
    c = v - v.mean(0); _, _, vt = np.linalg.svd(c, full_matrices=False); d = vt[0]; return d if d[2] > 1e-3 or (abs(d[2]) <= 1e-3 and d[0] + d[1] > 0) else -d
for b in table:
    b.location = (off[0] * MM, off[1] * MM, 0.0); n = b.name.split('.')[0]; me = b.data
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); q = {'ob': b, 'v': v}
    k = int(''.join(c for c in n if c.isdigit())[-1:] or 0)
    if n.startswith('block'): t = 0.10 + 0.035 * k + (0.05 if 'B' in n else 0); q.update(kind='up', a=t, b=t + 0.06)
    elif n.startswith('plate'): t = 0.13 + 0.035 * k + (0.05 if 'B' in n else 0); q.update(kind='show', a=t)
    elif n.startswith('col'): t = 0.14 + 0.035 * k + (0.05 if 'B' in n else 0); q.update(kind='up', a=t, b=t + 0.13)
    elif n.startswith('rafter'): t = 0.31 + 0.03 * k; q.update(kind='grow', a=t, b=t + 0.11)
    elif n.startswith('sbr'): t = 0.41 + 0.02 * k; q.update(kind='grow', a=t, b=t + 0.08)
    elif n.startswith('rear'): t = 0.43 + 0.03 * k; q.update(kind='grow', a=t, b=t + 0.09)
    elif n.startswith('purlin'): li, si = int(n[6]), int(n[8]); t = 0.49 + 0.022 * li + 0.05 * si; q.update(kind='grow', a=t, b=t + 0.10)
    elif n.startswith('rb'): q.update(kind='show', a=0.45)
    elif n.startswith('sb'): q.update(kind='show', a=0.52)
    elif n.startswith('rrb'): q.update(kind='show', a=0.55)
    elif n.startswith('pb'): q.update(kind='show', a=0.63)
    elif n[0] == 'p' and n[1].isdigit(): r, i = int(n[1]), int(n[3]); t = 0.62 + 0.029 * (r * 5 + i); q.update(kind='land', a=t, b=t + 0.115)
    else: print('??', n); q.update(kind='show', a=0.0)
    if q['kind'] == 'grow': d = long_axis(v); q['d'] = d; q['s0'] = (v @ d).min()
    parts.append(q)
cent = {}
for q in parts:
    if q['kind'] == 'land': cent.setdefault(q['ob'].name[:4], []).append(q['v'])
cent = {k: np.concatenate(v).mean(0) for k, v in cent.items()}
EZ = np.array(P.EZ)


def assemble(u):
    for q in parts:
        b, v = q['ob'], q['v']; k = q['kind']
        if k == 'show': b.hide_render = u < q['a']; continue
        t = ramp(q['a'], q['b'], u); b.hide_render = t <= 0.0
        if t <= 0: continue
        e = out3(t)
        if k == 'up': n = v * np.array([1, 1, max(e, 0.004)])
        elif k == 'grow': s = v @ q['d'] - q['s0']; n = v - np.outer(s * (1 - max(e, 0.004)), q['d'])
        else: c = cent[b.name[:4]]; n = c + (v - c) * (0.25 + 0.75 * min(1.0, out3(min(1.0, t / 0.55)))) + EZ * (1.5 * (1 - e))      # a panel comes down on its purlins
        b.data.vertices.foreach_set('co', n.astype(np.float32).ravel()); b.data.update()


# ---- the camera goes round the middle of the roof, always as far away and as high
R0c = math.hypot(PX - 260, PY - 260)
ring = [(R0c * math.cos(a), R0c * math.sin(a), z) for z in (-3460.0, -3200.0) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
ring += [(5700.0 * math.cos(a), 5700.0 * math.sin(a), 4100.0) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
D0 = Vector((0.60, -0.64, float(os.environ.get('UP', 0.60)))).normalized(); co = camera(0, 0, 60, ring, margin=0.012, aspect=w / h, dirv=D0)
home = co.matrix_world.copy(); from mathutils import Matrix


def turn(deg): co.matrix_world = Matrix.Rotation(math.radians(deg), 4, 'Z') @ home


def light(t):
    az, el = H.sun_at(t); lift = 0.45 * max(0.0, (39.3 - el) / 18.6); world_sky(az=az, el=el, strength=0.05, sun_size=1.6); return lift


if __name__ == '__main__':
    os.makedirs(out, exist_ok=True); lift = light('1200'); assemble(1.0)
    for f in range(f0, f1 + 1, step):
        p = '%s/%s.png' % (out, TIMES[f] if what == 'sun' else '%03d' % f)
        if os.path.exists(p) and not os.environ.get('AGAIN'): continue
        t0 = time.time()
        if what == 'sun': lift = light(TIMES[f])
        elif what == 'spin': turn(360.0 * f / NS)
        elif what == 'build': u = f / (NB - 1.0); assemble(u); turn(112.0 * (1 - u) ** 1.28)
        elif what == 'bare': assemble(-1.0)
        bpy.context.view_layer.update(); render(p, w, h, spp, exposure=lift); print('done', what, f, round(time.time() - t0, 1), 's', flush=True)
