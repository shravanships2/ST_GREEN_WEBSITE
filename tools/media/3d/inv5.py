"""The inverter, brighter and softly lit; the place for the Sungrow wordmark goes to the json (it is laid on afterwards, in its own colour).
  python inv5.py <w> <h> <spp> <out.png>"""
import sys, os, json, time
sys.path.insert(0, '/home/claude/work/render')
import bpy
from lib import *
import parts as P
w, h, spp, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
E = lambda k, d: float(os.environ.get(k, d))
reset(); sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
M = P.materials(1)
M['white'] = mat_plain('white5', (0.93, 0.93, 0.925), rough=0.42, coat=0.18); M['dark'] = mat_plain('dark5', (0.030, 0.033, 0.037), rough=0.22, coat=0.6)
P.inverter(M)
for ob in list(bpy.data.objects):
    if ob.name.startswith(('inv_shell', 'inv_face')):
        b = ob.modifiers.new('bev', 'BEVEL'); b.width = (5.0 if 'shell' in ob.name else 1.2) * MM; b.segments = 5; b.limit_method = 'ANGLE'; b.angle_limit = 0.9
        for p in ob.data.polygons: p.use_smooth = True
        me = ob.data
        try: me.set_sharp_from_angle(angle=0.6)
        except Exception as ex: print(ex)
world_sky(az=E('SUN_AZ', 215), el=E('SUN_EL', 38), strength=E('SKY', 0.040), sun_size=9.0, sun_intensity=E('SI', 0.55), ground=(0.52, 0.50, 0.46))
area_light('key', (-900, -1300, 900), (0, -60, 120), 900, E('KEY', 9.0), (1.0, 0.985, 0.95))
area_light('rim', (1100, -500, 500), (60, -60, 130), 500, E('RIM', 4.0), (0.93, 0.97, 1.0))
pts = [(x, y, z) for x in (-180, 180) for y in (-128, 0) for z in (-42, 263)]
co = camera(0, 0, 75, pts, margin=0.06, aspect=w / h, dirv=(E('DX', 0.40), -0.89, E('DZ', 0.12)))
t0 = time.time(); render(out, w, h, spp, exposure=E('EXPO', 0.35))
cx, cz, lw = E('LX', -6.0), E('LZ', 170.0), E('LW', 150.0); lh = lw * 260 / 1570.0; y = -125.5 - 2.2 - 0.05
json.dump({'logo': [project(co, (cx + sx * lw / 2, y, cz + sz * lh / 2)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]}, open(out.replace('.png', '.json'), 'w'))
print('done inv5', round(time.time() - t0, 1), 's')
