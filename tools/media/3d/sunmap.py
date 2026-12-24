"""The year's sunlight over the sample roof, at the height of the panels, and where a table of ten panels gets the
most of it. The same house as house.py, with no table on it.
usage: python sunmap.py map            -> h2/map.npz  (the grid, the search, the corner points of the best place)
       python sunmap.py mask <w> <h>   -> h2/final/floor-mask.png  (where the roof floor shows in the picture)"""
import sys, json, math, os, time
sys.path.insert(0, '/home/claude/work/render')
import bpy
import numpy as np
from mathutils import Vector
from lib import *
import parts as P
import house as H

LX, LY, PT, MW, MD = H.LX, H.LY, H.PT, H.MW, H.MD
STEP = 150.0
Z_LO, Z_HI = 2000.0, 3000.0


def sun_on(n, ist_min):
    """Compass azimuth and elevation over Agra on day n of the year at IST minutes."""
    B = 2 * math.pi * (n - 81) / 364.0
    eot = 9.87 * math.sin(2 * B) - 7.53 * math.cos(B) - 1.5 * math.sin(B)
    solar = ist_min + 4 * (H.LON - 82.5) + eot
    hr = math.radians(15 * (solar / 60 - 12)); lat = math.radians(H.LAT)
    dec = math.radians(23.44 * math.sin(2 * math.pi * (284 + n) / 365.0))
    el = math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(hr))
    az = math.degrees(math.atan2(-math.sin(hr) * math.cos(dec), math.sin(dec) * math.cos(lat) - math.cos(dec) * math.sin(lat) * math.cos(hr))) % 360
    return az, math.degrees(el)


def suns():
    """The 21st of every month, every half hour with the sun 3 degrees up or more: direction and weight (the direct
    light that reaches a panel at our tilt)."""
    nrm = np.array(P.EZ, float); nrm /= np.linalg.norm(nrm)
    out = []
    for n in (21, 52, 80, 111, 141, 172, 202, 233, 264, 294, 325, 355):
        for m in range(300, 1200, 30):
            az, el = sun_on(n, m)
            if el < 3: continue
            a, e = math.radians(az), math.radians(el)
            d = np.array((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
            am = 1.0 / (math.sin(e) + 0.50572 * (el + 6.07995) ** -1.6364)
            w = 0.7 ** (am ** 0.678) * max(0.0, float(d @ nrm))
            if w > 0: out.append((d, w))
    return out


def glass():
    """The glass of the table on plan, about its own origin: x0, x1, y of the low edge, y of the top edge, and their heights."""
    w = (5 * (P.PW + P.GAP) - P.GAP) / 2
    y0, z0 = P.at(P.ROWS[0] - P.PL / 2, 101.0); y1, z1 = P.at(P.ROWS[1] + P.PL / 2, 101.0)
    return -w, w, y0, y1, z0, z1


if __name__ == '__main__':
    what = sys.argv[1]
    reset()
    M = H.mats(); H.house(M)
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    if what == 'map':
        t0 = time.time()
        dg = bpy.context.evaluated_depsgraph_get()
        S = suns(); wsum = sum(w for _, w in S)
        xs = np.arange(-LX + STEP / 2, LX, STEP); ys = np.arange(-LY + STEP / 2, LY, STEP)
        acc = np.zeros((2, len(ys), len(xs)))
        for k, z in enumerate((Z_LO, Z_HI)):
            for j, y in enumerate(ys):
                for i, x in enumerate(xs):
                    if x < -LX + MW + 150 and y < -LY + MD + 150: acc[k, j, i] = np.nan; continue      # under the stair room's roof
                    o = Vector((x, y, z)) * MM; got = 0.0
                    for d, w in S:
                        if not sc.ray_cast(dg, o, Vector(d))[0]: got += w
                    acc[k, j, i] = got / wsum
        print('grid', acc.shape, 'suns', len(S), 'min %.4f max %.4f' % (np.nanmin(acc), np.nanmax(acc)), round(time.time() - t0, 1), 's')

        # the search: the glass keeps 300 from the inside of the parapet and from the stair room
        gx0, gx1, gy0, gy1, gz0, gz1 = glass()
        def value(ox, oy):
            tot = 0.0; n = 0
            for u in np.linspace(0.04, 0.96, 12):
                for v in np.linspace(0.04, 0.96, 10):
                    x = ox + gx0 + u * (gx1 - gx0); y = oy + gy0 + v * (gy1 - gy0); z = gz0 + v * (gz1 - gz0)
                    i = min(len(xs) - 1, max(0, int((x + LX) / STEP))); j = min(len(ys) - 1, max(0, int((y + LY) / STEP)))
                    a, b = acc[0, j, i], acc[1, j, i]
                    if np.isnan(a): return None
                    t = (z - Z_LO) / (Z_HI - Z_LO); tot += a + (b - a) * t; n += 1
            return tot / n
        best = None; vals = {}
        for ox in np.arange(-LX + 300 - gx0, LX - 300 - gx1 + 1, 50.0):
            for oy in np.arange(-LY + 300 - gy0, LY - 300 - gy1 + 1, 50.0):
                if ox + gx0 < -LX + MW + 150 + 300 and oy + gy0 < -LY + MD + 150 + 300: continue
                v = value(ox, oy)
                if v is None: continue
                vals[(ox, oy)] = v
                if best is None or v > best[0]: best = (v, ox, oy)
        off = H.table_offset(); cur = value(off[0], off[1])
        print('places tried', len(vals), 'best %.5f at' % best[0], best[1:], 'ours %.5f at' % cur, [round(c, 1) for c in off],
              'short of the best by %.3f%%' % (100 * (best[0] - cur) / best[0]))
        within = [k for k, v in vals.items() if v >= best[0] * 0.999]
        print('places within 0.1%% of the best: %d; x %.0f to %.0f, y %.0f to %.0f' % (len(within), min(k[0] for k in within), max(k[0] for k in within), min(k[1] for k in within), max(k[1] for k in within)))
        worst = min(vals.items(), key=lambda kv: kv[1]); print('lowest place %.5f at' % worst[1], worst[0])
        sc.render.resolution_x = 1400; sc.render.resolution_y = 1050; H.ASPECT = 1400 / 1050
        co = H.cam(); bpy.context.view_layer.update()
        foot = [(off[0] + gx0, off[1] + gy0, 0), (off[0] + gx1, off[1] + gy0, 0), (off[0] + gx1, off[1] + gy1, 0), (off[0] + gx0, off[1] + gy1, 0)]
        corners = [(-LX, -LY, 0), (LX, -LY, 0), (LX, LY, 0), (-LX, LY, 0)]
        np.savez('h2/map.npz', acc=acc, xs=xs, ys=ys)
        json.dump({'best': best, 'ours': cur, 'off': off, 'foot': [project(co, p) for p in foot], 'floor': [project(co, p) for p in corners],
                   'footmm': foot, 'min': float(np.nanmin(acc)), 'max': float(np.nanmax(acc))}, open('h2/map.json', 'w'))
        print('saved', round(time.time() - t0, 1), 's')
    elif what == 'pts':                                  # a few more points of the picture, for labels
        sc.render.resolution_x = 1400; sc.render.resolution_y = 1050; H.ASPECT = 1400 / 1050
        co = H.cam(); bpy.context.view_layer.update()
        J = json.load(open('h2/map.json'))
        d = np.load('h2/map.npz'); acc = (d['acc'][0] + d['acc'][1]) / 2
        P3 = {'less': (-2600.0, -1900.0, 0.0), 'lessW': (-5600.0, 2600.0, 0.0)}
        J['pts'] = {k: project(co, v) for k, v in P3.items()}
        J['val'] = {k: float(acc[int((v[1] + LY) / STEP), int((v[0] + LX) / STEP)]) for k, v in P3.items()}
        f = J['footmm']; c = (sum(q[0] for q in f) / 4, sum(q[1] for q in f) / 4, 0.0); J['pts']['centre'] = project(co, c)
        json.dump(J, open('h2/map.json', 'w')); print(J['pts'], J['val'])
    else:
        w, h = int(sys.argv[2]), int(sys.argv[3]); H.ASPECT = w / h
        sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
        H.cam()
        def emit(name, v):
            m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (v, v, v, 1); e.inputs[1].default_value = 1.0
            o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
        white, black = emit('white', 1.0), emit('black', 0.0)
        for ob in bpy.data.objects:
            if ob.type != 'MESH': continue
            ob.data.materials.clear(); ob.data.materials.append(white if (ob.name == 'floor' or ob.name.startswith('jx') or ob.name.startswith('jy')) else black)
        wd = bpy.data.worlds.new('w'); wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); sc.world = wd
        sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = 24; c.use_adaptive_sampling = False; c.use_denoising = False; c.max_bounces = 0
        sc.render.film_transparent = False
        sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'BW'; sc.render.image_settings.color_depth = '8'
        sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0
        sc.render.filepath = 'h2/final/floor-mask.png'
        bpy.ops.render.render(write_still=True)
        print('mask done')
