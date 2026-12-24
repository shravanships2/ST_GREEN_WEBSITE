"""Render one shot. usage: python shots.py <shot> <width> <height> <samples> <out.png> [ppm]"""
import sys, json, time, math, os
sys.path.insert(0, '/home/claude/work/render')
import bpy
import numpy as np
from lib import *
import parts as P


def dim(co, pid, p1, p2, off, ext=True):
    """A dimension line: object points p1, p2 and the line itself, moved off by the vector off (mm)."""
    p1 = np.array(p1, float); p2 = np.array(p2, float); off = np.array(off, float)
    return {'id': pid, 'a': project(co, p1 + off), 'b': project(co, p2 + off), 'pa': project(co, p1), 'pb': project(co, p2)}


def spot(co, pid, p):
    return {'id': pid, 'p': project(co, p)}


def shot_plant(bare=False, ppm=1, view='hero'):
    M = P.materials(ppm, far=True)
    P.structure(M)
    if not bare:
        P.panels(M)
    P.plinth(M)
    world_sky(az=SUN[0], el=SUN[1], strength=SUN[2])
    pts = P.table_bounds() + [(-3300, -1250, -170), (3300, -1250, -170), (3300, 3950, -170), (-3300, 3950, -170)]
    co = camera(float(os.environ.get('CAM_AZ', 30)), float(os.environ.get('CAM_EL', 19)), 62, pts, margin=0.04, aspect=ASPECT)
    A = []
    xl = -2250.0 - 60.0
    A.append(dim(co, 'colF', (xl, -80, P.PLATE), (xl, -80, P.PLATE + 1800), (-420, 0, 0)))
    A.append(dim(co, 'colB', (xl, P.COL_BACK_Y - 80, P.PLATE), (xl, P.COL_BACK_Y - 80, P.PLATE + 2400), (-420, 0, 0)))
    A.append(dim(co, 'width', (-2975, -1150, 0), (2975, -1150, 0), (0, 0, 0)))
    y0, z0 = P.at(0, 0); y1, z1 = P.at(4000, 0)
    A.append(dim(co, 'rafter', (2250 + 40, y0, z0), (2250 + 40, y1, z1), (520, 0, 0)))
    A.append(spot(co, 'colTop', (-2250, 0, P.PLATE + 1800)))
    A.append(spot(co, 'purlin', (-1100, *P.at(100, 70))))
    A.append(spot(co, 'block', (-2280, -125, 70)))
    return co, A


def rz(v, ang):
    c, s_ = math.cos(ang), math.sin(ang)
    return np.array([c * v[0] - s_ * v[1], s_ * v[0] + c * v[1], v[2]])


def shot_panel(ppm=2, corner=False):
    M = P.materials(ppm)
    yaw = math.radians(-26.0); pit = math.radians(float(os.environ.get('PITCH', 16.0)))
    ex = rz((1, 0, 0), yaw); ey = rz((0, math.sin(pit), math.cos(pit)), yaw); ez = rz((0, -math.cos(pit), math.sin(pit)), yaw)
    C = np.array([0.0, 0.0, 1400.0])
    O = C - ex * P.PW / 2 - ey * P.PL / 2 - ez * P.PT / 2
    P.panel('pan', O, M, ex, ey, ez)
    pw = lambda x, y, z: O + ex * x + ey * y + ez * z
    world_sky(az=SUN[0], el=SUN[1], strength=SUN[2])
    A = []
    if not corner:
        pts = [pw(x, y, z) for x in (-160, P.PW + 60) for y in (-160, P.PL + 40) for z in (0, P.PT)]
        co = camera(0, 3, 80, pts, margin=0.03, aspect=ASPECT)
        A.append(dim(co, 'len', pw(0, 0, P.PT), pw(0, P.PL, P.PT), -ex * 120))
        A.append(dim(co, 'wid', pw(0, 0, P.PT), pw(P.PW, 0, P.PT), -ey * 120))
        A.append(dim(co, 'thk', pw(P.PW, P.PL, 0), pw(P.PW, P.PL, P.PT), ey * 0))
        A.append(spot(co, 'cells', pw(P.PW * 0.58, P.PL * 0.66, P.PT)))
        A.append(spot(co, 'frame', pw(P.PW, P.PL * 0.36, P.PT / 2)))
    else:
        pts = [pw(x, y, z) for x in (P.PW - 300, P.PW + 30) for y in (-30, 270) for z in (0, P.PT)]
        d = ex * 0.50 - ey * 0.42 + ez * 0.72
        co = camera(0, 0, 80, pts, margin=0.03, aspect=ASPECT, dirv=tuple(d))
        A.append(dim(co, 'thk', pw(P.PW, 40, 0), pw(P.PW, 40, P.PT), ex * 22))
        A.append(spot(co, 'cell', pw(P.PW - 9 - 8.6 - 91, 9 + 10.4 + 52 + 106, 28.5)))
        A.append(spot(co, 'glass', pw(P.PW - 13, 150, 28.5)))
        A.append(spot(co, 'frame', pw(P.PW - 5, 210, P.PT)))
    return co, A


def shot_joint(ppm=1):
    M = P.materials(ppm, far=True)
    P.structure(M); P.plinth(M)
    world_sky(az=SUN[0], el=SUN[1], strength=SUN[2])
    pts = [(x, y, z) for x in (-2335, -2150) for y in (-610, 150) for z in (1560, 1880)]
    co = camera(0, 0, 70, pts, margin=0.03, aspect=ASPECT, dirv=(-0.62, -0.58, 0.52))
    A = []
    zt = P.PLATE + 1800
    # the two section sizes are drawn on the column's own faces, 250 mm below its top
    A.append(dim(co, 'web', (-2310, -80, zt - 250), (-2310, 80, zt - 250), (0, 0, 0)))
    A.append(dim(co, 'flange', (-2310, -80, zt - 250), (-2250, -80, zt - 250), (0, 0, 0)))
    y, z = P.at(600 - 32, -37.5)
    A.append(spot(co, 'nut', (-2256, y, z)))
    A.append(spot(co, 'purlin', (-2420, *P.at(100, 70))))
    A.append(spot(co, 'pbolt', (-2230, *P.at(100 - 38, 8))))
    A.append(spot(co, 'rafter', (-2230, *P.at(330, 0))))
    A.append(spot(co, 'col', (-2310, -80, 1700)))
    return co, A


def shot_anchor(cut=False):
    M = P.materials(1)
    P.anchor(M, cut)
    world_sky(az=SUN[0], el=SUN[1], strength=SUN[2])
    pts = [(x, y, z) for x in (-250, 250) for y in (-250, 250) for z in (-150, 0)] + [(-30, -80, 400), (30, 80, 400), (160, -160, 0)]
    co = camera(0, 0, 75, pts, margin=0.05, aspect=ASPECT, dirv=(0.74, -0.60, 0.36))
    A = []
    A.append(dim(co, 'bw', (-125, -125, 0), (125, -125, 0), (0, -70, 0)))
    A.append(dim(co, 'bd', (125, -125, 0), (125, 125, 0), (70, 0, 0)))
    A.append(dim(co, 'bh', (125, 125, 0), (125, 125, 140), (0, 60, 0)))
    A.append(dim(co, 'plate', (100, -100, 0), (100, 100, 0), (150, 0, 0)))
    A.append(spot(co, 'rod', (79, -75, -58)))
    A.append(spot(co, 'resin', (76, 82, -72)))
    A.append(spot(co, 'nut', (80, -75, 12)))
    A.append(spot(co, 'plateS', (100, 20, 2.5)))
    A.append(spot(co, 'slab', (75, 190, -60)))
    A.append(spot(co, 'rebar', (75, 190, -122)))
    A.append(spot(co, 'block', (125, 30, 80)))
    A.append(spot(co, 'col', (0, -80, 300)))
    return co, A


def shot_cable():
    M = P.materials(1)
    d1 = np.array([0.93, 0.36, 0.0]); d2 = np.array([0.80, 0.60, 0.0])
    P.cable('pc', (-6, -10, 2.9), d1, M, (0.02, 0.02, 0.022), 'POLYCAB   4 SQ MM   COPPER')
    P.cable('hv', (2, 12, 2.9), d2, M, (0.62, 0.035, 0.03), 'HAVELLS   4 SQ MM   COPPER')
    catcher(0)
    world_sky(az=SUN[0], el=SUN[1], strength=SUN[2], sun_size=7.0)
    pts = [(-8, -14, 0), (-8, 16, 6), (95, 20, 0), (95, 80, 6), (60, 8, 0)]
    co = camera(0, 0, 90, pts, margin=0.05, aspect=ASPECT, dirv=(-0.50, -0.72, 0.48), clip=(0.001, 20))
    A = [spot(co, 'cu', (0, -7.6, 3.2)), spot(co, 'cu2', (8, 15, 3.2)), spot(co, 'ins', (60, 15.5, 5.8)), spot(co, 'ins2', (52, 49, 5.8))]
    return co, A


def shot_inverter():
    M = P.materials(1)
    P.inverter(M)
    world_sky(az=SUN[0], el=SUN[1], strength=SUN[2], sun_size=6.0)
    pts = [(x, y, z) for x in (-180, 180) for y in (-128, 0) for z in (-42, 263)]
    co = camera(0, 0, 75, pts, margin=0.06, aspect=ASPECT, dirv=(0.46, -0.86, 0.14))
    A = [spot(co, 'display', (102, -129, 52)), spot(co, 'dcsw', (-118, -85, -20)), spot(co, 'ac', (110, -85, -30)),
         spot(co, 'sink', (181, -30, 150)), spot(co, 'body', (-60, -129, 180))]
    return co, A


SHOTS = {
    'panel': lambda ppm: shot_panel(ppm),
    'panel_corner': lambda ppm: shot_panel(ppm, True),
    'joint': lambda ppm: shot_joint(ppm),
    'anchor_ext': lambda ppm: shot_anchor(False),
    'anchor_cut': lambda ppm: shot_anchor(True),
    'cable': lambda ppm: shot_cable(),
    'inverter': lambda ppm: shot_inverter(),

    'plant_full': lambda ppm: shot_plant(False, ppm),
    'plant_bare': lambda ppm: shot_plant(True, ppm),
}

if __name__ == '__main__':
    name, w, h, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    ppm = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    ASPECT = w / h
    SUN = (float(os.environ.get('SUN_AZ', 235)), float(os.environ.get('SUN_EL', 50)), float(os.environ.get('SUN_ST', 0.05)))
    reset()
    # the frame size must be set before any point is projected: the projection reads the scene's aspect
    bpy.context.scene.render.resolution_x = w; bpy.context.scene.render.resolution_y = h
    bpy.context.scene.render.resolution_percentage = 100
    t0 = time.time()
    co, ann = SHOTS[name](ppm)
    if not os.environ.get('JSON_ONLY'):
        render(out, w, h, spp, exposure=float(os.environ.get('EXPO', 0)))
    json.dump({'shot': name, 'w': w, 'h': h, 'ann': ann}, open(out.replace('.png', '.json'), 'w'))
    print('done', name, round(time.time() - t0, 1), 's')
