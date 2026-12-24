"""The foot of a pillar from straight in front, the roof slab opened through the two front anchors.
Plate 50 mm up on its bolts, Fischer chemical filling each hole and spilled over round each rod. mm.
  python anchor5.py <w> <h> <spp> <out.png>"""
import sys, os, json, time, math
sys.path.insert(0, '/home/claude/work/render')
import bpy, bmesh
import numpy as np
from lib import *
import parts as P
w, h, spp, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
E = lambda k, d: float(os.environ.get(k, d))
reset(); sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
T5 = '/home/claude/work/render/z5/tex/'
SX, SB, TH = 300.0, 230.0, 150.0            # slab: half width, how far it runs back, thickness
YC = -75.0                                  # the slab is opened on the plane through the front anchors
HR, HD = 12.0, 108.0                        # hole radius and depth
PZ, PT = 50.0, 6.0                          # underside of the plate above the slab, plate thickness
RT = PZ + PT + 2.5 + 10.0 + 14.0            # top of the rods


def lathe(name, prof, c, mat, seg=48, smooth=True, warp=None, front=1.0):
    """Turns the outline prof [(r, z)] round the upright axis through c. warp(angle, r, z) -> (r, z) roughens it."""
    vs, fs = [], []; n = len(prof)
    for k in range(seg):
        a = 2 * math.pi * k / seg
        for (r, z) in prof:
            if warp: r, z = warp(a, r, z)
            yy = r * math.sin(a)
            if yy < -6.0: yy = -6.0 + (yy + 6.0) * front          # the half in front of the opened face stays close to it
            vs.append((c[0] + r * math.cos(a), c[1] + yy, c[2] + z))
    for k in range(seg):
        k2 = (k + 1) % seg
        for i in range(n - 1): fs.append([k * n + i, k2 * n + i, k2 * n + i + 1, k * n + i + 1])
    ob = new_obj(name, vs, fs, mat)
    if smooth:
        for p in ob.data.polygons: p.use_smooth = True
    return ob


def rod(name, x, y, z0, z1, mat, R=6.0, pitch=1.75, dep=0.95):
    """M12 threaded rod: the thread as rings, chamfered ends."""
    prof = [(0.0, z0), (R - 1.4, z0), (R - 0.4, z0 + 1.2)]; z = z0 + 1.2
    while z < z1 - 1.8:
        prof += [(R - dep, z + pitch * 0.42), (R - dep, z + pitch * 0.58), (R, z + pitch * 0.94), (R, z + pitch * 1.06)]; z += pitch
    prof += [(R - 1.4, z1), (0.0, z1)]
    return lathe(name, prof, (x, y, 0), mat, 40, smooth=False)


def nut(name, x, y, z, mat, H=10.0, AF=19.0, turn=0.0):
    """Hex nut with its corners turned down."""
    r = AF / math.sqrt(3); ob = prism(name, [(r * math.cos(math.pi / 3 * k + turn), r * math.sin(math.pi / 3 * k + turn)) for k in range(6)], H, (x, y, z), (0, 0, 1), (1, 0, 0), (0, 1, 0), mat)
    k = [(0.0, -0.5), (AF / 2 - 0.2, -0.5), (AF / 2 - 0.2, 0.0), (r + 0.4, 1.35), (r + 0.4, H - 1.35), (AF / 2 - 0.2, H), (AF / 2 - 0.2, H + 0.5), (0.0, H + 0.5)]
    cut = lathe('c', k, (x, y, z), None, 48); boolean(ob, [cut], 'INTERSECT'); return ob


def noise1(seed, n=7):
    r = np.random.default_rng(seed); A = r.normal(0, 1, n) / np.arange(1, n + 1) ** 0.8; F = r.uniform(0, 2 * math.pi, n)
    return lambda a: float(sum(A[i] * math.sin((i + 1) * a + F[i]) for i in range(n)))


# ---------------------------------------------------------------- materials
def img_mat(name, col, hgt=None, rough=0.85, dist=0.4, spec=0.3, coat=0.0, scale=(1, 1), off=(0, 0), axes='xz', tone=(1, 1, 1)):
    m, nt, p = bpy.data.materials.new(name), None, None; m.use_nodes = True; nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0]); cmb = nt.nodes.new('ShaderNodeCombineXYZ')
    for i, a in enumerate(axes):
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; nt.links.new(sep.outputs['xyz'.index(a)], mu.inputs[0]); mu.inputs[1].default_value = 1000.0 / scale[i]; mu.inputs[2].default_value = off[i]; nt.links.new(mu.outputs[0], cmb.inputs[i])
    def tex(path, data):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.extension = 'MIRROR'; t.interpolation = 'Cubic'
        if data: t.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(cmb.outputs[0], t.inputs[0]); return t
    c = tex(col, False); mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0; mx.inputs[2].default_value = (*tone, 1); nt.links.new(c.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = spec; p.inputs['Coat Weight'].default_value = coat
    if hgt:
        t = tex(hgt, True); b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.0; b.inputs['Distance'].default_value = dist * MM; nt.links.new(t.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
    return m


M = P.materials(1)
Z4 = '/home/claude/work/render/z4/'
top_m = img_mat('roof', Z4 + 'floor_a.png', Z4 + 'floor_h.png', rough=0.9, dist=1.1, scale=(1200, 1500), off=(0.31, 0.42), axes='xy', tone=(0.98, 0.95, 0.90))
cut_m = img_mat('cut', T5 + 'cut_a.png', T5 + 'cut_h.png', rough=0.82, dist=0.5, scale=(500.0, TH), off=(0.5, 1.0), axes='xz')
side_m = mat_concrete('side', (0.40, 0.385, 0.36), scale=40.0, contrast=0.14, bump=0.3, pebbles=0.6)
ss = mat_metal('rod', (0.80, 0.80, 0.79), rough=0.24)
res = mat_plain('resin', (E('RR', 0.105), E('RG', 0.120), E('RB', 0.127)), rough=0.34, coat=0.55, spec=0.5)
plate_m = mat_metal('plate5', (0.62, 0.64, 0.66), rough=0.36, spangle=0.10, scale=150.0, bump=0.10)
# the pillar carries the same steel as in the film
col_m = img_mat('mag', Z4 + 'mm_zam_clean_col.png', None, rough=0.42, scale=(430, 430), off=(0.5, 0.2), axes='xz', tone=(1.12, 1.12, 1.12)); col_m.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value = 1.0

# ---------------------------------------------------------------- the slab, opened
holes = lambda: [cyl('hole', (sx * 75.0, sy * 75.0, -HD), (0, 0, 1), HD + 4, HR, None, 48) for sx in (-1, 1) for sy in (-1, 1)]
slab = box('slab', (-SX, YC, -TH), (SX, SB, 0), side_m)
me = slab.data; me.materials.append(top_m); me.materials.append(cut_m)
for f in me.polygons:
    if f.normal.z > 0.9: f.material_index = 1
    elif f.normal.y < -0.9: f.material_index = 2
boolean(slab, holes())
# the drilled wall behind the chemical never shows; the chemical fills the hole to the brim
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 75.0, sy * 75.0; sd = 20 + (sx > 0) + 2 * (sy > 0)
        r = cyl('res', (x, y, -HD + 0.05), (0, 0, 1), HD - 0.05, HR - 0.03, res, 64)
        cutters = [cyl('rc', (x, y, -HD + 9.0), (0, 0, 1), HD + 4, 5.6, None, 40)]
        if sy < 0: cutters.append(box('cb', (x - 30, YC - 40, -HD - 5), (x + 30, YC, 5), None))
        boolean(r, cutters)
        for p in r.data.polygons: p.use_smooth = False
        rod('rod', x, y, -HD + 10.0, RT, ss)
        # what spilled over: a soft, uneven ring that climbs the rod a little
        n1, n2, n3 = noise1(sd), noise1(sd + 40), noise1(sd + 80)
        big = E('SP', 27.0)
        prof = [(5.2, 12.5), (6.6, 11.2), (8.2, 9.4), (11.0, 8.2), (14.5, 7.6), (18.5, 6.6), (22.0, 5.0), (24.6, 3.0), (25.8, 1.2), (26.0, -0.4)]
        def warp(a, r_, z_, n1=n1, n2=n2, n3=n3):
            u = min(max((r_ - 6.0) / 20.0, 0.0), 1.0); k = 1 + u * (0.10 * n1(a) + 0.02 * n3(2 * a)); return (r_ * k * (1 + (big / 26.0 - 1) * u), z_ * (1 + 0.10 * n2(a) * (0.4 + 0.6 * u)) + 0.35 * n3(a + r_ * 0.12) * (1 - u) * u * 4 if z_ > 0 else z_)
        lathe('spill', prof, (x, y, 0), res, 96, warp=warp, front=0.30 if sy < 0 else 1.0)
        # washers and nuts: one set under the plate that levels it, one above that clamps it
        t1, t2 = 0.35 + 0.5 * sd, 0.9 + 0.8 * sd
        nut('n1', x, y, PZ - 2.5 - 10.0, ss, turn=t1); cyl('w1', (x, y, PZ - 2.5), (0, 0, 1), 2.5, 12.0, ss, 48)
        cyl('w2', (x, y, PZ + PT), (0, 0, 1), 2.5, 12.0, ss, 48); nut('n2', x, y, PZ + PT + 2.5, ss, turn=t2)

# ---------------------------------------------------------------- plate and pillar
def soft(ob, wd=0.8, seg=3):
    b = ob.modifiers.new('bev', 'BEVEL'); b.width = wd * MM; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35); return ob
pl = prism('plate', rounded_rect(200, 200, 4, 6), PT, (0, 0, PZ), (0, 0, 1), (1, 0, 0), (0, 1, 0), plate_m); soft(pl)
CT = E('CT', 520.0)
col = prism('col', sec_c(160, 60, 2.0), CT, (0, -30, PZ + PT), (0, 0, 1), (1, 0, 0), (0, 1, 0), col_m)
# the weld along the foot
rg = np.random.default_rng(4); pts = []; xs = np.linspace(-79, 79, 160); vs, fs = [], []
for i, x in enumerate(xs):
    rr = 2.6 + 0.35 * math.sin(i * 1.9) + float(rg.normal(0, 0.10))
    for k in range(7):
        a = math.pi / 2 * k / 6; vs.append((x, -30 - rr * math.cos(a), PZ + PT + rr * math.sin(a)))
for i in range(len(xs) - 1):
    for k in range(6): fs.append([i * 7 + k, (i + 1) * 7 + k, (i + 1) * 7 + k + 1, i * 7 + k + 1])
wd = new_obj('weld', vs, fs, plate_m)
for p in wd.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- light, camera
world_sky(az=E('SUN_AZ', 215), el=E('SUN_EL', 46), strength=0.05, sun_size=3.0, ground=(0.42, 0.40, 0.36))
W2 = E('W2', 236.0); BOT, TOPZ = E('BOT', -160.0), E('TOPZ', 240.0)
pts = [(-W2, YC, BOT), (W2, YC, BOT), (-W2, YC, TOPZ), (W2, YC, TOPZ)]
co = camera(0, 0, E('LENS', 85), pts, margin=0.0, aspect=w / h, dirv=(E('DX', 0.0), -1.0, E('DZ', 0.17)), clip=(0.05, 50))
t0 = time.time(); render(out, w, h, spp, exposure=E('EXPO', 0.0))
json.dump({'resL': project(co, (-75, YC, -62)), 'resR': project(co, (75, YC, -62)), 'botL': project(co, (-75, YC, -100)), 'botR': project(co, (75, YC, -100)), 'spillR': project(co, (96, YC, 4)), 'plate': project(co, (100, -100, PZ)), 'colL': project(co, (-80, -30, 150)), 'slabB': project(co, (0, YC, -TH))}, open(out.replace('.png', '.json'), 'w'))
print('done anchor5', round(time.time() - t0, 1), 's')
