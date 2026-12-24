"""The 3 kW set: two frames, one purlin length, up to six panels. python plant3.py <full|bare|panels> <w> <h> <spp> <out.png>"""
import sys, os, json, time
sys.path.insert(0, '/home/claude/work/render')
import bpy
from lib import *
import parts as P
kind, w, h, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
P.BLOCK = (125.0, 130.0, 130.0)
reset(); sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
M = P.materials(1, far=True)
# the roof and the civil blocks must not look like the same thing: a darker, warmer roof and light new cement on it
M['slabtop'] = mat_concrete('slabtop2', (0.375, 0.352, 0.318), scale=6.0, contrast=0.12, bump=0.25)
M['slabcut'] = mat_concrete('slabcut2', (0.33, 0.315, 0.29), scale=40.0, contrast=0.14, bump=0.3, pebbles=0.75)
M['grout'] = mat_concrete('grout2', (0.66, 0.655, 0.635), scale=55.0, contrast=0.10, bump=0.35)
HALF = 1090.0; LINE = 3630.0; PX, PY0, PY1 = [float(v) for v in os.environ.get('PLINTH', '2000,-800,3450').split(',')]
if kind != 'panels':
    P.structure(M, frames=((-HALF, 1), (HALF, -1)), line=LINE, pieces=1)
    P.plinth(M, x=PX, y0=PY0, y1=PY1)
if kind != 'bare':
    P.panels(M, n=3, skip=tuple(tuple(int(v) for v in s.split('.')) for s in os.environ.get('SKIP','0.1').split(',') if s))
world_sky(az=float(os.environ.get('SUN_AZ', 235)), el=float(os.environ.get('SUN_EL', 46)), strength=0.05)
pts = P.table_bounds(n=3, line=LINE) + [(-PX, PY0, -170), (PX, PY0, -170), (PX, PY1, -170), (-PX, PY1, -170)]
co = camera(float(os.environ.get('CAM_AZ', 30)), float(os.environ.get('CAM_EL', 17)), float(os.environ.get('LENS', 62)), pts, margin=0.035, aspect=w / h)
t0 = time.time(); render(out, w, h, spp, exposure=float(os.environ.get('EXPO', 0)))
json.dump({'col': project(co, (-HALF, 0, 900)), 'top': project(co, (HALF, 2732, 2400)), 'purlin': project(co, (0, *P.at(2500, 70))), 'panel': project(co, (0, *P.at(3200, 101)))}, open(out.replace('.png', '.json'), 'w'))
print('done', kind, round(time.time() - t0, 1), 's')
