"""The four pictures of "Why families choose ST Green": python why8.py <units|home|storm|wash> <w> <h> <spp> <out.png>"""
import sys, os, math, time
sys.path.insert(0, '/home/claude/work/render')
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from lib import *
import parts as P
if len(sys.argv) > 6: os.environ['XB'] = sys.argv[6]
kind, w, h, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
E = lambda k, d: float(os.environ.get(k, d))
reset(); sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
P.BLOCK = (125.0, 130.0, 130.0)


def look_at(loc, tgt, lens, fstop=0, focus=None, sensor=36.0):
    cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.sensor_fit = 'VERTICAL'; cd.sensor_height = sensor; cd.lens = lens; cd.clip_start = 0.01; cd.clip_end = 2000
    cam.location = Vector(loc) * MM; cam.rotation_euler = (Vector(tgt) * MM - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = (Vector(focus or tgt) - Vector(loc)).length * MM
    return cam


def shoot(exposure=0.0, look='AgX - Medium High Contrast', sky=True):
    import lib, inspect
    src = inspect.getsource(lib.render).replace('def render(', 'def rr(').replace('sc.render.film_transparent = True', 'sc.render.film_transparent = %s' % (not sky)).replace("c.caustics_reflective = False", "c.sample_clamp_indirect = 6.0; c.caustics_reflective = False")
    ns = dict(lib.__dict__); exec(src, ns); t0 = time.time(); ns['rr'](out, w, h, spp, look=look, exposure=exposure); print('done', kind, round(time.time() - t0, 1), 's', flush=True)


def world_nodes():
    W = bpy.data.worlds.new('W'); sc.world = W; W.use_nodes = True; nt = W.node_tree; return nt, nt.nodes['Background']


def sun_lamp(az, el, power, size, color=(1, 1, 1)):      # az: 0 = +Y (behind the picture), 90 = +X
    ld = bpy.data.lights.new('Sun', 'SUN'); ld.energy = power; ld.angle = math.radians(size); ld.color = color; lo = bpy.data.objects.new('Sun', ld); sc.collection.objects.link(lo)
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); lo.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); return d


def grad_sky(nt, bg, stops, strength=1.0, glow=None):
    """a sky from its colours by height (sine of the elevation); glow: (direction, colour, sharpness, amount) round the sun"""
    N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); cr = N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'], sp.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -0.2; mr.inputs[2].default_value = 1.0; L.new(sp.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0])
    el = cr.color_ramp.elements; q = lambda z: (z + 0.2) / 1.2
    el[0].position, el[0].color = q(stops[0][0]), (*stops[0][1], 1); el[1].position, el[1].color = q(stops[-1][0]), (*stops[-1][1], 1)
    for z, c in stops[1:-1]: e = el.new(q(z)); e.color = (*c, 1)
    last = cr.outputs[0]
    for d, c, sh, am in (glow or []):
        dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; nm = N.new('ShaderNodeVectorMath'); nm.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nm.inputs[0]); L.new(nm.outputs[0], dt.inputs[0]); dt.inputs[1].default_value = d
        cl = N.new('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0.0; L.new(dt.outputs['Value'], cl.inputs[0])
        pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = sh; L.new(cl.outputs[0], pw.inputs[0])
        ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = am; L.new(pw.outputs[0], ml.inputs[0])
        ad = N.new('ShaderNodeMixRGB'); ad.blend_type = 'ADD'; ad.inputs['Color2'].default_value = (*c, 1); L.new(ml.outputs[0], ad.inputs['Fac']); L.new(last, ad.inputs['Color1']); last = ad.outputs[0]
    L.new(last, bg.inputs['Color']); bg.inputs['Strength'].default_value = strength; return last


# ================================================================ guaranteed units: the last sun of the day on the glass
def flat(name, col, k=1.0):                     # a far thing in haze: one even colour
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0]); return m


def town(z0, tone=(0.10, 0.075, 0.055), dist=60000.0, side=-1, seed=3, lo=1500, hi=6000, trees=True, big=1.0, wide=(4000, 9000)):
    rs = np.random.default_rng(seed); dk = flat('town', tone); x = -90000.0
    while x < 90000:
        wd = float(rs.uniform(*wide)); hh = float(rs.uniform(lo, hi)); a, b = sorted((side * dist, side * (dist + 5000))); box('b', (x, a, -9000), (x + wd, b, z0 + hh), dk)
        if rs.random() < 0.45: tx = x + float(rs.uniform(0.15, 0.8)) * wd; box('stair', (tx, a, z0), (tx + 2600, b, z0 + hh + 2300), dk)
        if rs.random() < 0.5: tx = x + float(rs.uniform(0.15, 0.85)) * wd; cyl('tk', (tx, side * (dist - 200), z0 + hh), (0, 0, 1), 1700, 620, dk, 16)
        x += wd + float(rs.uniform(-500, 2500))
    if not trees: return
    gr = flat('trees', (tone[0] * 0.80, tone[1] * 0.86, tone[2] * 0.86))
    for i in range(60):
        tx, dp, r = float(rs.uniform(-60000, 60000)), side * float(rs.uniform(dist * 0.55, dist * 0.95)), float(rs.uniform(1800, 4200)) * big
        for k in range(9):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r * float(rs.uniform(0.4, 0.75)) * MM)
            for vv in bm.verts: vv.co *= 1 + float(rs.normal(0, 0.08))
            me = bpy.data.meshes.new('tree'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('tree', me); sc.collection.objects.link(ob); me.materials.append(gr); ob.location = ((tx + float(rs.uniform(-r, r))) * MM, dp * MM, (z0 - 1500 + float(rs.uniform(-0.3, 0.8)) * r) * MM)


if kind == 'units':
    M = P.materials(4, far=False); q = M['glass'].node_tree.nodes['Principled BSDF']; q.inputs['Coat Weight'].default_value = E('CW', 0.42); q.inputs['Coat Roughness'].default_value = E('CR', 0.085); q.inputs['Roughness'].default_value = 0.42; q.inputs['Specular IOR Level'].default_value = 0.15
    for l in list(q.inputs['Base Color'].links): im = l.from_node.image; mxn = M['glass'].node_tree.nodes.new('ShaderNodeMixRGB'); mxn.blend_type = 'MULTIPLY'; mxn.inputs['Fac'].default_value = 1.0; mxn.inputs['Color2'].default_value = (1.8, 2.6, 5.0, 1); M['glass'].node_tree.links.new(l.from_socket, mxn.inputs['Color1']); M['glass'].node_tree.links.new(mxn.outputs[0], q.inputs['Base Color'])
    P.structure(M); P.panels(M, n=7)
    box('floor', (-9000, -2600, -60), (9000, 9000, 0), M['slabtop']); box('land', (-200000, -200000, -9100), (200000, 200000, -9000), flat('land', (0.30, 0.13, 0.055)))
    nt, bg = world_nodes(); az, el = E('AZ', 188), E('EL', 9.0); d = sun_lamp(az, el, E('SUNP', 3.6), 1.0, (1.0, 0.60, 0.26))
    grad_sky(nt, bg, [(-0.2, (0.55, 0.25, 0.10)), (-0.01, (0.62, 0.29, 0.11)), (0.01, (1.05, 0.42, 0.10)), (0.09, (1.0, 0.50, 0.17)), (0.22, (0.72, 0.48, 0.30)), (0.42, (0.30, 0.40, 0.56)), (1.0, (0.10, 0.24, 0.52))], E('SKY', 0.8),
             [(d, (1.0, 0.42, 0.08), 14.0, 0.9), (d, (1.0, 0.55, 0.16), 70.0, 0.9), (d, (1.0, 0.66, 0.26), 420.0, 1.6), (d, (1.0, 0.82, 0.5), 2600.0, 5.0), (d, (1.0, 0.86, 0.6), 16000.0, 60.0)])
    top = P.at(4400, 101); town(E('TWZ', -2200), (0.62, 0.28, 0.105), 95000.0, -1, 3, 0, 5200); town(E('TWZ', -2200) - 1500, (0.36, 0.155, 0.060), 52000.0, -1, 8, 0, 2600)
    look_at((E('CXX', -500), top[0] + E('BACK', 700), top[1] + E('UPP', 560)), (E('TX', -900), top[0] - 6000, top[1] + 560 - E('DOWN', 1450)), E('LENS', 27), 0)
    shoot(E('EXPO', 0.0), os.environ.get('LOOK', 'AgX - Punchy'))


# ================================================================ storm-ready: the 3 kW structure on a wet roof under a monsoon sky
def clouds(nt, bg, strength, scale=0.55, off=(3.1, 1.7), lowc=(0.40, 0.46, 0.50), dark=(0.030, 0.038, 0.046), light=(0.30, 0.345, 0.375), gap=(0.80, 0.84, 0.82)):
    N, L = nt.nodes, nt.links
    def m(op, a, b=None, cl=False):
        x = N.new('ShaderNodeMath'); x.operation = op; x.use_clamp = cl
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L.new(v, x.inputs[i])
        return x.outputs[0]
    def ss(v, a, b, c=0.0, d=1.0):
        x = N.new('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP'; L.new(v, x.inputs[0])
        for i, q in enumerate((a, b, c, d)): x.inputs[i + 1].default_value = q
        return x.outputs[0]
    def mx(f, a, b):
        x = N.new('ShaderNodeMixRGB')
        for i, v in enumerate((f, a, b)):
            if isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: L.new(v, x.inputs[i])
        return x.outputs[0]
    tc = N.new('ShaderNodeTexCoord'); nm = N.new('ShaderNodeVectorMath'); nm.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nm.inputs[0]); sp = N.new('ShaderNodeSeparateXYZ'); L.new(nm.outputs[0], sp.inputs[0])
    z = m('MAXIMUM', sp.outputs[2], 0.0); inv = m('DIVIDE', 1.0, m('ADD', z, 0.14))
    def nz(k, det, rough, dist, o):
        c = N.new('ShaderNodeCombineXYZ'); L.new(m('ADD', m('MULTIPLY', m('MULTIPLY', sp.outputs[0], inv), k), o[0]), c.inputs[0]); L.new(m('ADD', m('MULTIPLY', m('MULTIPLY', sp.outputs[1], inv), k), o[1]), c.inputs[1]); c.inputs[2].default_value = o[0] * 0.37
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.0; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; L.new(c.outputs[0], n.inputs['Vector']); return n.outputs[0]
    big = nz(scale, 9.0, 0.56, 0.55, off); fine = nz(scale * 2.6, 9.0, 0.62, 0.9, (off[0] + 5, off[1] - 3))
    v = m('ADD', m('MULTIPLY', big, 0.70), m('MULTIPLY', fine, 0.30))
    col = mx(ss(v, 0.36, 0.60), dark, light); col = mx(ss(v, 0.585, 0.68), col, gap)
    col = mx(ss(sp.outputs[2], E('FADE', 0.25), 0.0, 0.0, 0.95), col, lowc); L.new(col, bg.inputs['Color']); bg.inputs['Strength'].default_value = strength


def wet_floor(name, col=(0.17, 0.158, 0.142), pud=0.5):
    m, nt, p = lib_nodes(name); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord')
    def noise(sc_, det, rough): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; L.new(tc.outputs['Object'], n.inputs['Vector']); return n.outputs[0]
    def ss(v, a, b, c=0.0, d=1.0):
        x = N.new('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP'; L.new(v, x.inputs[0])
        for i, q in enumerate((a, b, c, d)): x.inputs[i + 1].default_value = q
        return x.outputs[0]
    pool = ss(noise(0.55, 4.0, 0.5), pud, pud + 0.045); tone = noise(3.0, 8.0, 0.62)
    c1 = N.new('ShaderNodeMixRGB'); c1.inputs[1].default_value = (col[0] * 0.72, col[1] * 0.72, col[2] * 0.72, 1); c1.inputs[2].default_value = (col[0] * 1.25, col[1] * 1.25, col[2] * 1.25, 1); L.new(tone, c1.inputs[0])
    c2 = N.new('ShaderNodeMixRGB'); c2.inputs[2].default_value = (col[0] * 0.36, col[1] * 0.36, col[2] * 0.36, 1); L.new(pool, c2.inputs[0]); L.new(c1.outputs[0], c2.inputs[1]); L.new(c2.outputs[0], p.inputs['Base Color'])
    r = N.new('ShaderNodeMapRange'); r.inputs[3].default_value = 0.30; r.inputs[4].default_value = 0.025; L.new(pool, r.inputs[0]); L.new(r.outputs[0], p.inputs['Roughness'])
    b = N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = 0.004; L.new(noise(26.0, 9.0, 0.66), b.inputs['Height']); k = N.new('ShaderNodeMapRange'); k.inputs[3].default_value = 0.42; k.inputs[4].default_value = 0.012; L.new(pool, k.inputs[0]); L.new(k.outputs[0], b.inputs['Strength']); L.new(b.outputs[0], p.inputs['Normal'])
    p.inputs['Specular IOR Level'].default_value = 0.5; p.inputs['Coat Weight'].default_value = 0.35; p.inputs['Coat Roughness'].default_value = 0.10; return m


from lib import _nodes as lib_nodes
if kind == 'storm':
    M = P.materials(2, far=False)
    for k in ('zam', 'hdg', 'galvalume', 'alu', 'plate', 'ss'): q = M[k].node_tree.nodes['Principled BSDF']; q.inputs['Coat Weight'].default_value = 0.6; q.inputs['Coat Roughness'].default_value = 0.08
    M['grout'] = mat_concrete('groutw', (0.30, 0.295, 0.28), scale=55.0, contrast=0.12, bump=0.3); M['grout'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.45
    HALF, LINE = 1090.0, 3630.0
    P.structure(M, frames=((-HALF, 1), (HALF, -1)), line=LINE, pieces=1); P.panels(M, n=3, skip=((0, 1),))
    fl = wet_floor('wet', pud=E('PUD', 0.50)); new_obj('floor', [(-16000, -9000, 0), (16000, -9000, 0), (16000, 7000, 0), (-16000, 7000, 0)], [[0, 1, 2, 3]], fl, fix=False)
    wl = mat_concrete('wetwall', (0.20, 0.185, 0.16), scale=2.2, contrast=0.22, bump=0.3); wl.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.5
    box('par', (-16000, 7000, 0), (16000, 7230, 950), wl); box('cop', (-16000, 6960, 950), (16000, 7270, 1010), wl)
    nt, bg = world_nodes(); clouds(nt, bg, E('SKY', 1.0), scale=E('CS', 0.55), off=(E('OX', 3.1), E('OY', 1.7)), lowc=(0.66, 0.68, 0.64), dark=(0.016, 0.022, 0.028), light=(0.24, 0.285, 0.31), gap=(0.95, 0.98, 0.94))
    ld = sun_lamp(E('LAZ', -62), E('LEL', 24), E('LP', 1.1), 14.0, (0.82, 0.92, 1.0))
    town(900, (0.40, 0.43, 0.42), 78000.0, 1, 5, -500, 4600, False); town(-200, (0.20, 0.225, 0.225), 42000.0, 1, 9, -1400, 1900, True, 0.42, (5000, 11000))
    a = math.radians(E('CAZ', 33)); dist = E('DIST', 6900); tgt = (E('TX', 60), 1250, E('TGZ', 1650))
    look_at((tgt[0] - math.sin(a) * dist, tgt[1] - math.cos(a) * dist, E('CH', 1050)), tgt, E('LENS', 42), 0)
    shoot(E('EXPO', 0.0), os.environ.get('LOOK', 'AgX - Medium High Contrast'))


# ================================================================ hassle-free: the finished home in the evening, its lights on
if kind == 'home':
    import house as H
    M = H.mats(); H.house(M); o = H.PT
    for n in ('next', 'nextp'): bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    for n in ('pEc', 'pWc'): bpy.data.objects[n].location.z = -1.5 * MM
    off = H.table_offset(); before = set(bpy.data.objects); P.structure(M); P.panels(M)
    for b in set(bpy.data.objects) - before: b.location = (off[0] * MM, off[1] * MM, 0.0)
    M['wall'] = M['wall']; lit = flat('lit', (1.0, 0.56, 0.20), E('LIT', 5.0)) if E('LIT', 5.0) else M['glassd']; dim = flat('dim', (1.0, 0.60, 0.26), E('LIT', 5.0) * 0.45) if E('LIT', 5.0) else M['glassd']
    lam = lambda n, loc, p, r=120, c=(1.0, 0.62, 0.30): (lambda ld, lo: (setattr(ld, 'energy', p * E('LAMP', 1.0)), setattr(ld, 'shadow_soft_size', r * MM), setattr(ld, 'color', c), sc.collection.objects.link(lo), setattr(lo, 'location', Vector(loc) * MM)))(*(lambda ld: (ld, bpy.data.objects.new(n, ld)))(bpy.data.lights.new(n, 'POINT')))
    for n in ('wS0', 'wS1', 'wE0', 'wE1'): bpy.data.objects[n].data.materials[0] = lit if n != 'wE1' else dim
    for i, x in enumerate((-1800.0, 2600.0)):               # curtains and bars, so that a lit window reads as one
        for k in range(1, 4): box('barS%d%d' % (i, k), (x - 700 + k * 350 - 9, -H.LY - o - 26, -2300), (x - 700 + k * 350 + 9, -H.LY - o - 15, -1000), M['door'])
        box('chS%d' % i, (x - 900, -H.LY - o - 420, -760), (x + 900, -H.LY - o, -680), M['cap']); lam('lS%d' % i, (x, -H.LY - o - 700, -1700), 9)
    for i, y in enumerate((-2100.0, 1700.0)):
        for k in range(1, 4): box('barE%d%d' % (i, k), (H.LX + o + 15, y - 700 + k * 350 - 9, -2300), (H.LX + o + 26, y - 700 + k * 350 + 9, -1000), M['door'])
        box('chE%d' % i, (H.LX + o, y - 900, -760), (H.LX + o + 420, y + 900, -680), M['cap']); lam('lE%d' % i, (H.LX + o + 700, y, -1700), 9 if i == 0 else 4)
    box('fdoor', (-150, -H.LY - o - 16, -3040), (950, -H.LY - o, -900), M['door']); box('fdoorf', (-230, -H.LY - o - 8, -3040), (1030, -H.LY - o + 1, -820), M['cap']); box('fstep', (-450, -H.LY - o - 620, -3200), (1250, -H.LY - o, -3040), M['cap']); box('fch', (-450, -H.LY - o - 620, -700), (1250, -H.LY - o, -610), M['cap'])
    lam('porch', (400, -H.LY - o - 420, -820), 26, 60); lam('roof', (-H.LX + H.MW + 260, -H.LY + 1800, 2350), 60, 60)
    gd = mat_concrete('yard', (0.30, 0.285, 0.26), scale=1.4, contrast=0.2, bump=0.2); box('yard', (-60000, -60000, -3260), (60000, 60000, -3200), gd)
    box('road', (-60000, -21000, -3199), (60000, -13500, -3190), mat_plain('road', (0.055, 0.055, 0.06), rough=0.75))
    bw = mat_plain('bwall', (0.42, 0.38, 0.32), rough=0.9)
    box('b1', (-11500, -9000, -3200), (-1200, -8850, -2000), bw); box('b2', (2000, -9000, -3200), (11500, -8850, -2000), bw); box('b3', (11350, -9000, -3200), (11500, 9000, -2000), bw)
    for x in (-1200, 2000): box('gp%d' % x, (x - 160, -9080, -3200), (x + 160, -8760, -1500), bw)
    gr = mat_plain('leaf', (0.035, 0.070, 0.022), rough=0.9, spec=0.2); tr = mat_plain('trunk', (0.09, 0.06, 0.04), rough=0.9); rs = np.random.default_rng(12)
    for (tx, ty, r, hh) in ((-9400, -5200, 1100, 2600),):
        cyl('tr', (tx, ty, -3200), (0, 0, 1), hh * 0.8, 110 if r > 900 else 30, tr, 12)
        for k in range(60 if r > 900 else 26):
            d = rs.normal(size=3); d = d / np.linalg.norm(d) * r * float(rs.uniform(0.35, 1.0)); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * float(rs.uniform(0.16, 0.34)) * MM)
            for vv in bm.verts: vv.co *= 1 + float(rs.normal(0, 0.16))
            me = bpy.data.meshes.new('leaf'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('leaf', me); sc.collection.objects.link(ob); me.materials.append(gr); ob.location = ((tx + d[0]) * MM, (ty + d[1]) * MM, (-3200 + hh + d[2] * 0.8) * MM)
    DAY = E('DAY', 0) > 0; far3 = ((0.60, 0.66, 0.72), (0.50, 0.56, 0.62), (0.42, 0.47, 0.50)) if DAY else ((0.40, 0.20, 0.135), (0.20, 0.115, 0.105), (0.085, 0.060, 0.070))
    if DAY:
        nt, bg = world_nodes(); grad_sky(nt, bg, [(-0.2, (0.50, 0.49, 0.46)), (-0.005, (0.66, 0.69, 0.70)), (0.02, (0.80, 0.85, 0.88)), (0.12, (0.62, 0.74, 0.86)), (0.40, (0.30, 0.47, 0.72)), (1.0, (0.13, 0.28, 0.56))], E('SKY', 0.9)); sun_lamp(E('SAZ', 205), E('SEL', 44), E('SP', 3.6), 0.7, (1.0, 0.94, 0.84))
    else:
        nt, bg = world_nodes(); d = (math.sin(math.radians(E('AZ', -38))), math.cos(math.radians(E('AZ', -38))), 0.02)
        grad_sky(nt, bg, [(-0.2, (0.20, 0.11, 0.08)), (-0.005, (0.55, 0.27, 0.15)), (0.015, (0.95, 0.42, 0.16)), (0.07, (0.72, 0.38, 0.24)), (0.17, (0.30, 0.27, 0.36)), (0.36, (0.090, 0.135, 0.27)), (1.0, (0.022, 0.050, 0.13))], E('SKY', 0.75), [(d, (1.0, 0.42, 0.12), 9.0, 0.55), (d, (1.0, 0.55, 0.2), 60.0, 0.6)])
    pre = set(bpy.data.objects); town(-3200, far3[0], 90000.0, 1, 5, 500, 6500, False); town(-4600, far3[1], 60000.0, 1, 9, 0, 3600, False, 0.7, (5000, 11000)); 
    rn = np.random.default_rng(int(E('NS', 4))); wm = flat('farlit', (1.0, 0.55, 0.20), 3.2); x = -42000.0; nw = [mat_plain('nb%d' % i, c, rough=0.95) for i, c in enumerate(((0.36, 0.30, 0.25), (0.30, 0.27, 0.25), (0.40, 0.34, 0.27)))]
    while x < 42000:                                     # the neighbours across the lane, a light on here and there
        wd, y0 = float(rn.uniform(6500, 11000)), float(rn.uniform(19000, 24000)); top = -3200 + float(rn.choice([3300, 3300, 6400])); m = nw[rn.integers(0, 3)]
        box('nb', (x, y0, -3200), (x + wd, y0 + 9000, top), m); box('nbp', (x - 60, y0 - 60, top), (x + wd + 60, y0 + 120, top + 800), m); box('nbs', (x - 120, y0 - 160, top - 90), (x + wd + 120, y0, top + 30), M['cap'])
        if rn.random() < 0.7: cyl('nbt', (x + wd * float(rn.uniform(0.2, 0.8)), y0 + 2500, top + 60), (0, 0, 1), 1500, 560, M['tank'], 20)
        for fl_ in range(int((top + 3200) // 3100)):
            for k in range(int(wd // 2400)):
                wx, wz = x + 700 + k * 2400, -2300 + fl_ * 3100; box('nbw', (wx, y0 - 12, wz), (wx + 1100, y0 - 2, wz + 1150), wm if rn.random() < 0.42 and not DAY else M['glassd'])
        x += wd + float(rn.uniform(300, 2600))
    rot = Matrix.Rotation(-math.radians(E('CAZ', -40)), 4, 'Z')
    for b in set(bpy.data.objects) - pre: b.matrix_world = rot @ b.matrix_world
    if not DAY: sun_lamp(E('AZ', -38), 5, E('LP', 0.35), 6.0, (1.0, 0.52, 0.25))
    tgt = (E('TX', 500), 0, E('TGZ', 700)); a, dist, ch = math.radians(E('CAZ', -40)), E('DIST', 27500), E('CH', 9500)
    look_at((tgt[0] - math.sin(a) * dist, tgt[1] - math.cos(a) * dist, ch), tgt, E('LENS', 52), 0)
    shoot(E('EXPO', 0.6), os.environ.get('LOOK', 'AgX - Punchy'))


# ================================================================ reliable service: the brush crosses a dusty panel and leaves it shining
if kind == 'wash':
    M = P.materials(4, far=False); rg = np.random.default_rng(6)
    q = M['glass'].node_tree; pr = q.nodes['Principled BSDF']; N, L = q.nodes, q.links
    base = pr.inputs['Base Color'].links[0].from_socket
    # where the brush has been: x left of its line, with a ragged wet edge; world millimetres
    g = N.new('ShaderNodeNewGeometry'); sv = N.new('ShaderNodeVectorMath'); sv.operation = 'SCALE'; sv.inputs['Scale'].default_value = 1000.0; L.new(g.outputs['Position'], sv.inputs[0]); sp = N.new('ShaderNodeSeparateXYZ'); L.new(sv.outputs[0], sp.inputs[0])
    def m(op, a, b=None):
        x = N.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L.new(v, x.inputs[i])
        return x.outputs[0]
    def ss(v, a, b, c=0.0, d=1.0):
        x = N.new('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP'; L.new(v, x.inputs[0])
        for i, k in enumerate((a, b, c, d)): x.inputs[i + 1].default_value = k
        return x.outputs[0]
    def nz(scale, det, rough, vec=None): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; L.new(vec or g.outputs['Position'], n.inputs['Vector']); return n.outputs[0]
    XB, HY = E('XB', 40), 235.0                          # the brush: its middle across, half of its length
    YB = E('YB', 0.0)
    edge = m('ADD', sp.outputs[0], m('MULTIPLY', m('SUBTRACT', nz(22.0, 5.0, 0.6), 0.5), 46.0))
    dust_x = ss(edge, XB - 8, XB + 16)                   # 0 behind the brush, 1 ahead of it
    ay = m('ABSOLUTE', m('ADD', m('SUBTRACT', sp.outputs[1], YB), m('MULTIPLY', m('SUBTRACT', nz(16.0, 5.0, 0.62), 0.5), 60.0)))
    lane = ss(ay, HY - 6, HY + 16)                       # beside the lane it has not been yet
    dust = m('MAXIMUM', dust_x, lane)
    grain = m('MULTIPLY', ss(nz(9.0, 9.0, 0.68), 0.25, 0.75, 0.62, 1.0), ss(nz(160.0, 3.0, 0.6), 0.2, 0.8, 0.78, 1.0)); amount = m('MULTIPLY', dust, m('MULTIPLY', grain, E('DUST', 0.88)))
    mx = N.new('ShaderNodeMixRGB'); L.new(amount, mx.inputs[0]); L.new(base, mx.inputs[1]); mx.inputs[2].default_value = (0.42, 0.315, 0.205, 1); L.new(mx.outputs[0], pr.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); L.new(amount, rr.inputs[0]); rr.inputs[3].default_value = 0.16; rr.inputs[4].default_value = 0.95; L.new(rr.outputs[0], pr.inputs['Roughness'])
    cw = N.new('ShaderNodeMapRange'); L.new(m('MULTIPLY', dust, 1.0), cw.inputs[0]); cw.inputs[1].default_value = 0.0; cw.inputs[2].default_value = 0.6; cw.inputs[3].default_value = 1.0; cw.inputs[4].default_value = 0.0; L.new(cw.outputs[0], pr.inputs['Coat Weight']); pr.inputs['Coat Roughness'].default_value = 0.015; pr.inputs['Coat IOR'].default_value = 1.4
    # the panels lie flat here: the camera makes the slope
    zt = 28.5
    for i in range(-2, 3):
        for j in range(-1, 2): panel_o = (i * (P.PW + P.GAP) - 420.0, j * (P.PL + P.GAP) - 1290.0, 0.0); P.panel('w%d%d' % (i, j), panel_o, M, ey=(0, 1, 0), ez=(0, 0, 1), back=False)
    box('under', (-9000, -9000, -900), (9000, 9000, -880), mat_plain('under', (0.10, 0.095, 0.085), rough=0.9))
    # drops on the clean glass, more of them close behind the brush
    wm, wnt, wp = lib_nodes('water'); wp.inputs['Transmission Weight'].default_value = 1.0; wp.inputs['IOR'].default_value = 1.33; wp.inputs['Roughness'].default_value = 0.0; wp.inputs['Base Color'].default_value = (0.97, 0.99, 1.0, 1)
    vv, ff = [], []; seg, rin = 14, 6
    ALLX = [(-820.0 + 1300.0 * rg.random()) for k in range(int(E('DROPS', 2700)))]
    for k in range(int(E('DROPS', 2700))):
        x = ALLX[k]; y = YB + float(rg.uniform(-HY + 4, HY - 4)); r = float(np.clip(rg.lognormal(0.75, 0.55), 0.9, 7.5)); hgt = r * float(rg.uniform(0.38, 0.55)); sx, sy = (float(rg.uniform(0.85, 1.35)), float(rg.uniform(0.85, 1.1))); b0 = len(vv); gone = XB - 26 - x
        if gone <= 0 or rg.random() > (1.0 if gone < 260 else max(0.30, 1.0 - (gone - 260) / 700.0)): continue
        r *= min(1.0, 0.45 + gone / 60.0)
        for a in range(rin):
            t = a / float(rin) * math.pi / 2
            for s_ in range(seg): p_ = 2 * math.pi * s_ / seg; vv.append((x + r * sx * math.cos(t) * math.cos(p_), y + r * sy * math.cos(t) * math.sin(p_), zt + 0.02 + hgt * math.sin(t)))
        vv.append((x, y, zt + 0.02 + hgt)); tip = len(vv) - 1
        for a in range(rin - 1):
            for s_ in range(seg): s2 = (s_ + 1) % seg; ff.append((b0 + a * seg + s_, b0 + a * seg + s2, b0 + (a + 1) * seg + s2, b0 + (a + 1) * seg + s_))
        for s_ in range(seg): ff.append((b0 + (rin - 1) * seg + s_, b0 + (rin - 1) * seg + (s_ + 1) % seg, tip))
        ff.append(tuple(b0 + s_ for s_ in range(seg))[::-1])
    ob = new_obj('drops', vv, ff, wm)
    for pl in ob.data.polygons: pl.use_smooth = len(pl.vertices) < 6
    # the brush: a green body, its bristles, a long aluminium pole
    body = mat_plain('body', (0.012, 0.115, 0.022), rough=0.34, coat=0.6); z1 = zt + 62.0
    prism('bbody', rounded_rect(74, 34, 12, 6), 2 * HY + 10, (XB, YB - HY - 5, z1 + 17), (0, 1, 0), (1, 0, 0), (0, 0, 1), body)
    prism('bstrip', rounded_rect(62, 10, 3, 3), 2 * HY + 2, (XB, YB - HY - 1, z1 - 3), (0, 1, 0), (1, 0, 0), (0, 0, 1), mat_plain('strip', (0.75, 0.42, 0.05), rough=0.5))
    br = mat_plain('bristle', (0.62, 0.72, 0.74), rough=0.45, spec=0.4); bv, bf = [], []; nb = int(E('BR', 5200))
    for k in range(nb):
        x0, y0 = XB + float(rg.uniform(-27, 27)), YB + float(rg.uniform(-HY, HY)); fan = (x0 - XB) / 27.0; x1 = x0 + fan * 15 + 9 + float(rg.normal(0, 3.2)); y1 = y0 + float(rg.normal(0, 4.5)); w_ = 0.42; b0 = len(bv)
        for t in (0.0, 0.5, 1.0):
            x = x0 + (x1 - x0) * t ** 1.7; y = y0 + (y1 - y0) * t; z = z1 - 8 + (zt + 0.4 - z1 + 8) * t
            for a in range(3): bv.append((x + w_ * math.cos(a * 2.094), y + w_ * math.sin(a * 2.094), z))
        for s_ in range(2):
            for a in range(3): a2 = (a + 1) % 3; bf.append((b0 + s_ * 3 + a, b0 + s_ * 3 + a2, b0 + (s_ + 1) * 3 + a2, b0 + (s_ + 1) * 3 + a))
    new_obj('bristles', bv, bf, br, fix=False)
    pd = unit((0.62, 0.30, 0.52)); cyl('pole', (XB + 6, YB, z1 + 30), pd, 2600.0, 15.5, M['alu'], 40); cyl('sock', (XB + 2, YB - 2, z1 + 22), pd, 120.0, 21.0, mat_plain('sock', (0.03, 0.03, 0.035), rough=0.5), 32)
    # a sheet of water in front of the bristles, where the dirt runs off
    nt, bg = world_nodes(); az, el = E('AZ', -28), E('EL', 27); d = sun_lamp(az, el, E('SUNP', 4.2), 0.8, (1.0, 0.86, 0.66))
    grad_sky(nt, bg, [(-0.2, (0.20, 0.17, 0.13)), (0.0, (0.95, 0.80, 0.62)), (0.10, (0.86, 0.84, 0.80)), (0.35, (0.38, 0.55, 0.78)), (1.0, (0.12, 0.28, 0.58))], E('SKY', 0.85), [(d, (1.0, 0.85, 0.6), 60.0, 0.8), (d, (1.0, 0.9, 0.7), 900.0, 4.0)])
    look_at((E('CX', -330), YB - E('CD', 760), E('CH', 430)), (E('TX', 10), YB + E('TY', 20), 40), E('LENS', 44), E('FS', 7.0), (XB - 60, YB - 120, zt))
    shoot(E('EXPO', 0.0), os.environ.get('LOOK', 'AgX - Medium High Contrast'))
