"""The sample roof for the design software section: a terrace with parapet, stair room, water tank and a taller
house next door, with the 10 panel table on it. One camera for every picture; the sun stands where it does over
Agra on 21 December at the given clock time.
usage: python house.py <bare|HHMM> <width> <height> <samples> <out.png>      (JSON_ONLY=1: points only)"""
import sys, json, math, os, time
sys.path.insert(0, '/home/claude/work/render')
import bpy
import numpy as np
from mathutils import Vector
from lib import *
import parts as P

LX, LY = 6000.0, 4500.0          # half sizes of the roof inside the parapet: 12,000 x 9,000 mm
PT, PH = 230.0, 900.0            # parapet thickness and height
MW, MD, MH = 3000.0, 3600.0, 2700.0   # stair room: width (X), depth (Y), height
NB_H = 3000.0                    # the house next door stands this much higher than our roof
LAT, LON = 27.18, 78.0           # Agra


def sun_at(hhmm):
    """Compass azimuth (0 north, 90 east) and elevation of the sun over Agra on 21 December at IST hhmm."""
    ist = int(hhmm[:2]) * 60 + int(hhmm[2:])
    solar = ist + 4 * (LON - 82.5) + 2.0
    H = math.radians(15 * (solar / 60 - 12)); lat = math.radians(LAT); dec = math.radians(-23.44)
    el = math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(H))
    az = math.degrees(math.atan2(-math.sin(H) * math.cos(dec), math.sin(dec) * math.cos(lat) - math.cos(dec) * math.sin(lat) * math.cos(H))) % 360
    return az, math.degrees(el)


def table_offset():
    """Where the table stands: its back edge 300 mm inside the north parapet, its east edge 325 mm inside the east one."""
    b = P.table_bounds()
    ymax = max(p[1] for p in b); xmax = max(p[0] for p in b)
    return (LX - 325.0 - xmax, LY - 300.0 - ymax)


def mats():
    M = P.materials(1, far=True)
    M['wall'] = mat_plain('wall', (0.60, 0.58, 0.535), rough=0.9, spec=0.2)
    M['cap'] = mat_plain('cap', (0.68, 0.665, 0.62), rough=0.85, spec=0.2)
    M['floor'] = mat_concrete('floor', (0.47, 0.455, 0.425), scale=30.0, contrast=0.10, bump=0.25)
    M['joint'] = mat_plain('joint', (0.30, 0.29, 0.275), rough=0.9, spec=0.1)
    M['door'] = mat_plain('door', (0.23, 0.15, 0.10), rough=0.6)
    M['glassd'] = mat_plain('glassd', (0.07, 0.10, 0.12), rough=0.15, spec=0.6)
    M['tank'] = mat_plain('tank', (0.025, 0.025, 0.028), rough=0.42)
    M['next'] = mat_plain('next', (0.66, 0.65, 0.63), rough=0.95, spec=0.1)
    return M


def house(M):
    o = PT
    box('body', (-LX - o, -LY - o, -3200), (LX + o, LY + o, -160), M['wall'])
    box('slab', (-LX - o - 220, -LY - o - 220, -160), (LX + o + 220, LY + o + 220, -20), M['cap'])
    box('floor', (-LX - o, -LY - o, -20), (LX + o, LY + o, 0), M['floor'])
    for k in range(1, 10):                                   # floor joints every 1,200 mm, for scale
        x = -LX + k * 1200.0
        box('jx%d' % k, (x - 4, -LY, 0), (x + 4, LY, 1.5), M['joint'])
    for k in range(1, 8):
        y = -LY + k * 1125.0
        box('jy%d' % k, (-LX, y - 4, 0), (LX, y + 4, 1.5), M['joint'])
    # parapet with a coping
    for nm, lo, hi in (('pS', (-LX + MW, -LY - o, 0), (LX + o, -LY, PH)), ('pN', (-LX - o, LY, 0), (LX + o, LY + o, PH)),
                       ('pE', (LX, -LY, 0), (LX + o, LY, PH)), ('pW', (-LX - o, -LY + MD, 0), (-LX, LY, PH))):       # the stair room takes the place of the parapet in its corner
        box(nm, lo, hi, M['wall'])
        box(nm + 'c', (lo[0] - (0 if nm == 'pS' else 25), lo[1] - (0 if nm == 'pW' else 25), PH), (hi[0] + 25, hi[1] + 25, PH + 45), M['cap'])
    # stair room in the south-west corner, with a door and a water tank on its roof
    x0, y0 = -LX - o, -LY - o; x1, y1 = -LX + MW, -LY + MD
    box('mumty', (x0, y0, 0), (x1, y1, MH), M['wall'])
    box('mroof', (x0 - 120, y0 - 120, MH), (x1 + 150, y1 + 150, MH + 120), M['cap'])
    box('door', (x1, -LY + 1350, 0), (x1 + 12, -LY + 2300, 2100), M['door'])
    box('doorf', (x1, -LY + 1290, 0), (x1 + 6, -LY + 2360, 2160), M['cap'])
    tc = (-LX + 1250.0, -LY + 1550.0); tz = MH + 120.0
    cyl('tankstand', (tc[0], tc[1], tz), (0, 0, 1), 60.0, 640.0, M['cap'], seg=48)
    cyl('tank', (tc[0], tc[1], tz + 60), (0, 0, 1), 1180.0, 560.0, M['tank'], seg=64)
    for z in (300.0, 620.0, 940.0):
        cyl('rib%d' % z, (tc[0], tc[1], tz + 60 + z), (0, 0, 1), 34.0, 574.0, M['tank'], seg=64)
    cyl('tanktop', (tc[0], tc[1], tz + 1240), (0, 0, 1), 70.0, 430.0, M['tank'], seg=64)
    cyl('lid', (tc[0], tc[1], tz + 1310), (0, 0, 1), 50.0, 215.0, M['tank'], seg=48)
    # windows on the two walls the camera sees
    for i, x in enumerate((-1800.0, 2600.0)):
        box('wS%d' % i, (x - 700, -LY - o - 14, -2300), (x + 700, -LY - o, -1000), M['glassd'])
        box('wSf%d' % i, (x - 760, -LY - o - 8, -2360), (x + 760, -LY - o + 1, -940), M['cap'])
    for i, y in enumerate((-2100.0, 1700.0)):
        box('wE%d' % i, (LX + o, y - 700, -2300), (LX + o + 14, y + 700, -1000), M['glassd'])
        box('wEf%d' % i, (LX + o - 1, y - 760, -2360), (LX + o + 8, y + 760, -940), M['cap'])
    # the taller house next door, on the west side
    nx1 = -LX - o - 30.0
    box('next', (nx1 - 9000, -LY - o - 2200, -3200), (nx1, LY + o + 600, NB_H), M['next'])
    box('nextp', (nx1 - 9000, -LY - o - 2200, NB_H), (nx1, LY + o + 600, NB_H + 60), M['cap'])


def build(with_table):
    M = mats()
    off = table_offset()
    if with_table:
        before = set(bpy.data.objects)
        P.structure(M); P.panels(M)
        for ob in set(bpy.data.objects) - before:
            ob.location = (off[0] * MM, off[1] * MM, 0.0)
    house(M)
    return off


def panel_points(off):
    """A grid of points 10 mm above the glass of every panel (for the shade check)."""
    pts = []
    for c in P.ROWS:
        y, z = P.at(c - P.PL / 2, 71.0)
        for i in range(5):
            x0 = (i - 2) * (P.PW + P.GAP) - P.PW / 2
            for u in (0.06, 0.35, 0.65, 0.94):
                for v in (0.04, 0.2, 0.4, 0.6, 0.8, 0.96):
                    p = np.array((x0 + u * P.PW, y, z)) + v * P.PL * np.array(P.EY) + (P.PT + 10.0) * np.array(P.EZ)
                    pts.append((p[0] + off[0], p[1] + off[1], p[2]))
    return pts


def shade_share(off, az, el):
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    a = math.radians(az); e = math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    pts = panel_points(off); hit = 0
    for p in pts:
        if sc.ray_cast(dg, Vector(p) * MM, d)[0]: hit += 1
    return hit / len(pts)


def cam():
    o = PT
    pts = [(sx * (LX + o), sy * (LY + o), z) for sx in (-1, 1) for sy in (-1, 1) for z in (-1500.0, PH)]
    pts += [(-LX - o, -LY - o, MH + 1500.0), (-LX + MW, -LY + MD, MH + 1500.0), (-LX - o - 1500.0, LY + o, NB_H)]
    return camera(0, 0, 55, pts, margin=0.03, aspect=ASPECT, dirv=(0.60, -0.64, 0.52))


def points(co, off):
    def dim(pid, p1, p2, o=(0, 0, 0)):
        p1 = np.array(p1, float); p2 = np.array(p2, float); o = np.array(o, float)
        return {'id': pid, 'a': project(co, p1 + o), 'b': project(co, p2 + o), 'pa': project(co, p1), 'pb': project(co, p2)}
    spot = lambda pid, p: {'id': pid, 'p': project(co, p)}
    b = P.table_bounds(); xs = [p[0] + off[0] for p in b]; ys = [p[1] + off[1] for p in b]
    ztop = max(p[2] for p in b)
    A = [dim('lenX', (-LX, LY - 420, 3), (LX, LY - 420, 3)),
         dim('lenY', (LX - 420, -LY, 3), (LX - 420, LY, 3)),
         dim('par', (LX + PT, -LY - PT, 0), (LX + PT, -LY - PT, PH), (260, -260, 0)),
         dim('mum', (-LX + MW, -LY + MD, 0), (-LX + MW, -LY + MD, MH), (330, 250, 0)),
         spot('tank', (-LX + 1250, -LY + 1550 - 560, MH + 120 + 700)),
         spot('stair', (-LX + MW, -LY + 2600, 1500)),
         spot('next', (-LX - PT - 30, 1500, NB_H - 500)),
         spot('floor', (1500, -1500, 0)),
         spot('table', ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, ztop - 300)),
         spot('gapN', (max(xs) - 1200, LY - 150, PH)),
         spot('gapE', (LX - 160, max(ys) - 1500, PH)),
         spot('low', (min(xs) + 600, min(ys), 1800))]
    return A


if __name__ == '__main__':
    what, w, h, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    ASPECT = w / h
    reset()
    bpy.context.scene.render.resolution_x = w; bpy.context.scene.render.resolution_y = h
    bpy.context.scene.render.resolution_percentage = 100
    t0 = time.time()
    off = build(what != 'bare')
    hhmm = '1200' if what == 'bare' else what
    az, el = sun_at(hhmm)
    # low sun is weaker: lift the exposure a little so the morning and afternoon frames stay readable
    lift = float(os.environ.get('LIFT', 0.45)) * max(0.0, (39.3 - el) / 18.6)
    world_sky(az=az, el=el, strength=float(os.environ.get('SUN_ST', 0.05)), sun_size=1.6)
    co = cam()
    if os.environ.get('CHECK'):
        bpy.context.view_layer.update()
        res = {}
        for hh in range(9, 15):
            for mm in (0, 10, 20, 30, 40, 50):
                k = '%02d%02d' % (hh, mm); a2, e2 = sun_at(k); res[k] = round(shade_share(off, a2, e2), 4)
        a2, e2 = sun_at('1500'); res['1500'] = round(shade_share(off, a2, e2), 4)
        print('SHADE', json.dumps(res)); print('worst', max(res.values()))
    if os.environ.get('JSON_ONLY'):
        json.dump({'shot': what, 'w': w, 'h': h, 'off': off, 'sun': [az, el], 'ann': points(co, off)}, open(out.replace('.png', '.json'), 'w'))
    else:
        render(out, w, h, spp, exposure=float(os.environ.get('EXPO', 0)) + lift)
    print('done', what, 'sun az %.1f el %.1f' % (az, el), round(time.time() - t0, 1), 's')
