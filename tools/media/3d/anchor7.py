"""How a pillar gets its hold, from straight in front, the roof slab opened through the two front anchors: the holes are drilled,
Fischer chemical fills them from the bottom, the rods go in and push it over the brim, the pillar comes down on them, the nuts close.
Same scene, light and camera as the still of the finished foot (anchor5.py). mm.
  python anchor7.py <w> <h> <spp> <out dir> <first> <last> [step]      frames of N"""
import sys, os, json, time, math
sys.path.insert(0, '/home/claude/work/render')
import bpy, bmesh
import numpy as np
from lib import *
import parts as P
w, h, spp, out, f0, f1 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
step = int(sys.argv[7]) if len(sys.argv) > 7 else 1
N = 64
E = lambda k, d: float(os.environ.get(k, d))
reset(); sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
T5 = '/home/claude/work/render/z5/tex/'; Z4 = '/home/claude/work/render/z4/'
SX, SB, TH = 300.0, 230.0, 150.0            # slab: half width, how far it runs back, thickness
YC = -75.0                                  # the slab is opened on the plane through the front anchors
HR, HD = 12.0, 108.0                        # hole radius and depth
PZ, PT = 50.0, 6.0                          # underside of the plate above the slab, plate thickness
RT = PZ + PT + 2.5 + 10.0 + 14.0            # top of the rods
POS = [(sx * 75.0, sy * 75.0) for sx in (-1, 1) for sy in (-1, 1)]
L0 = -15.0                                  # how high the chemical stands before the rod goes in


def lathe(name, prof, c, mat, seg=48, smooth=True, warp=None, front=1.0, clip=None):
    vs, fs = [], []; n = len(prof)
    for k in range(seg):
        a = 2 * math.pi * k / seg
        for (r, z) in prof:
            if warp: r, z = warp(a, r, z)
            yy = r * math.sin(a)
            if yy < -6.0: yy = -6.0 + (yy + 6.0) * front
            if clip is not None and yy < -clip: yy = -clip
            vs.append((c[0] + r * math.cos(a), c[1] + yy, c[2] + z))
    for k in range(seg):
        k2 = (k + 1) % seg
        for i in range(n - 1): fs.append([k * n + i, k2 * n + i, k2 * n + i + 1, k * n + i + 1])
    ob = new_obj(name, vs, fs, mat)
    if smooth:
        for p in ob.data.polygons: p.use_smooth = True
    return ob


def rod(name, z0, z1, mat, R=6.0, pitch=1.75, dep=0.95):
    prof = [(0.0, z0), (R - 1.4, z0), (R - 0.4, z0 + 1.2)]; z = z0 + 1.2
    while z < z1 - 1.8:
        prof += [(R - dep, z + pitch * 0.42), (R - dep, z + pitch * 0.58), (R, z + pitch * 0.94), (R, z + pitch * 1.06)]; z += pitch
    prof += [(R - 1.4, z1), (0.0, z1)]
    return lathe(name, prof, (0, 0, 0), mat, 40, smooth=False)


def nut(name, mat, H=10.0, AF=19.0):
    r = AF / math.sqrt(3); ob = prism(name, [(r * math.cos(math.pi / 3 * k), r * math.sin(math.pi / 3 * k)) for k in range(6)], H, (0, 0, 0), (0, 0, 1), (1, 0, 0), (0, 1, 0), mat)
    k = [(0.0, -0.5), (AF / 2 - 0.2, -0.5), (AF / 2 - 0.2, 0.0), (r + 0.4, 1.35), (r + 0.4, H - 1.35), (AF / 2 - 0.2, H), (AF / 2 - 0.2, H + 0.5), (0.0, H + 0.5)]
    cut = lathe('c', k, (0, 0, 0), None, 48); boolean(ob, [cut], 'INTERSECT'); return ob


def noise1(seed, n=7):
    r = np.random.default_rng(seed); A = r.normal(0, 1, n) / np.arange(1, n + 1) ** 0.8; F = r.uniform(0, 2 * math.pi, n)
    return lambda a: float(sum(A[i] * math.sin((i + 1) * a + F[i]) for i in range(n)))


def img_mat(name, col, hgt=None, rough=0.85, dist=0.4, spec=0.3, coat=0.0, scale=(1, 1), off=(0, 0), axes='xz', tone=(1, 1, 1), space='world'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); cmb = nt.nodes.new('ShaderNodeCombineXYZ')
    if space == 'world': g = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'], sep.inputs[0])
    else: g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], sep.inputs[0])      # the picture travels with the part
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
top_m = img_mat('roof', Z4 + 'floor_a.png', Z4 + 'floor_h.png', rough=0.9, dist=1.1, scale=(1200, 1500), off=(0.31, 0.42), axes='xy', tone=(0.98, 0.95, 0.90))
cut_m = img_mat('cut', T5 + 'cut_a.png', T5 + 'cut_h.png', rough=0.82, dist=0.5, scale=(500.0, TH), off=(0.5, 1.0), axes='xz')
side_m = mat_concrete('side', (0.40, 0.385, 0.36), scale=40.0, contrast=0.14, bump=0.3, pebbles=0.6)
dust_m = mat_concrete('dust', (0.60, 0.565, 0.51), scale=90.0, contrast=0.10, bump=0.8)
ss = mat_metal('rod', (0.80, 0.80, 0.79), rough=0.24)
bit_m = mat_metal('bit', (0.56, 0.53, 0.49), rough=0.34)
tip_m = mat_metal('tip', (0.42, 0.40, 0.38), rough=0.24)
noz_m = mat_plain('nozzle', (0.80, 0.80, 0.78), rough=0.28, coat=0.5, spec=0.5)
res = mat_plain('resin', (0.105, 0.120, 0.127), rough=0.34, coat=0.55, spec=0.5)
plate_m = mat_metal('plate5', (0.62, 0.64, 0.66), rough=0.36, spangle=0.10, scale=150.0, bump=0.10)
col_m = img_mat('mag', Z4 + 'mm_zam_clean_col.png', None, rough=0.42, scale=(430, 430), off=(0.5, 0.2), axes='xz', tone=(1.12, 1.12, 1.12), space='object'); col_m.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value = 1.0

# ---- the slab, opened, with its four holes
slab = box('slab', (-SX, YC, -TH), (SX, SB, 0), side_m)
me = slab.data; me.materials.append(top_m); me.materials.append(cut_m)
for f in me.polygons:
    if f.normal.z > 0.9: f.material_index = 1
    elif f.normal.y < -0.9: f.material_index = 2
boolean(slab, [cyl('hole', (x, y, -HD), (0, 0, 1), HD + 4, HR, None, 48) for (x, y) in POS])


def half(name, x, z0, z1, r, mats, seg=48):          # what fills an opened hole from z0 to z1: flat on the opened face, round behind it
    poly = [(r * math.cos(math.pi * k / seg), r * math.sin(math.pi * k / seg)) for k in range(seg + 1)]
    ob = prism(name, poly, z1 - z0, (x, YC, z0), (0, 0, 1), (1, 0, 0), (0, 1, 0), mats[0])
    for m in mats[1:]: ob.data.materials.append(m)
    if len(mats) > 1:
        for f in ob.data.polygons: f.material_index = 1 if f.normal.y < -0.9 else 2 if f.normal.z > 0.9 and len(mats) > 2 else 0
    return ob


# ---- the tools and parts, each at home round the axis of its hole
def soft(ob, wd=0.8, seg=3):
    b = ob.modifiers.new('bev', 'BEVEL'); b.width = wd * MM; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35); return ob


def drill(name):
    R, L, tw, st = 11.7, 330.0, 46.0, 1.6; seg = 56; vs, fs = [], []
    n = int(L / st) + 1
    for i in range(n):
        z = 9.0 + i * st; a0 = 2 * math.pi * z / tw
        for k in range(seg):
            a = 2 * math.pi * k / seg; u = abs(math.sin(a)); r = R * (0.60 + 0.40 * min(1.0, max(0.0, (u - 0.42) / 0.16)))      # two lands, two grooves
            vs.append((r * math.cos(a + a0), r * math.sin(a + a0), z))
    for i in range(n - 1):
        for k in range(seg): fs.append([i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k])
    c = len(vs); vs.append((0, 0, 2.5))
    for k in range(seg): fs.append([c, (k + 1) % seg, k])
    b = new_obj(name, vs, fs, bit_m)
    for p in b.data.polygons: p.use_smooth = True
    b.data.set_sharp_from_angle(angle=math.radians(38))
    t = prism(name + 't', [(-12.0, 5.0), (0.0, 0.0), (12.0, 5.0), (12.0, 13.0), (-12.0, 13.0)], 4.6, (0, -2.3, 0), (0, 1, 0), (1, 0, 0), (0, 0, 1), tip_m)
    t.parent = b; return b


def nozzle(name):
    o = lathe(name, [(0.0, 0.0), (2.7, 0.0), (3.3, 0.6), (3.8, 30.0), (4.6, 34.0), (4.6, 320.0), (0.0, 320.0)], (0, 0, 0), noz_m, 36)
    o.data.set_sharp_from_angle(angle=math.radians(30))
    for k in range(9):                               # the mixing ribs inside show as rings
        r = lathe(name + 'r%d' % k, [(4.55, 0.0), (5.0, 0.5), (5.0, 1.5), (4.55, 2.0)], (0, 0, 40.0 + k * 9.0), noz_m, 36); r.parent = o
    return o


bits = [drill('bit%d' % i) for i in range(4)]
nozs = [nozzle('noz%d' % i) for i in range(4)]
rods, uppers = [], []
for i, (x, y) in enumerate(POS):
    sd = 20 + (x > 0) + 2 * (y > 0); t1, t2 = 0.35 + 0.5 * sd, 0.9 + 0.8 * sd
    r = rod('rod%d' % i, -HD + 10.0, RT, ss)
    a = nut('n1_%d' % i, ss); a.location.z = (PZ - 2.5 - 10.0) * MM; a.rotation_euler.z = t1; a.parent = r
    b = cyl('w1_%d' % i, (0, 0, PZ - 2.5), (0, 0, 1), 2.5, 12.0, ss, 48); b.parent = r
    rods.append(r)
    u = bpy.data.objects.new('up%d' % i, None); sc.collection.objects.link(u)
    c = cyl('w2_%d' % i, (0, 0, PZ + PT), (0, 0, 1), 2.5, 12.0, ss, 48); c.parent = u
    n2 = nut('n2_%d' % i, ss); n2.location.z = (PZ + PT + 2.5) * MM; n2.rotation_euler.z = t2; n2.parent = u
    uppers.append(u)

foot = bpy.data.objects.new('foot', None); sc.collection.objects.link(foot)
pl = prism('plate', rounded_rect(200, 200, 4, 6), PT, (0, 0, PZ), (0, 0, 1), (1, 0, 0), (0, 1, 0), plate_m)
boolean(pl, [cyl('ph', (x, y, PZ - 3), (0, 0, 1), PT + 6, 7.0, None, 40) for (x, y) in POS]); soft(pl); pl.parent = foot
CT = 520.0
col = prism('col', sec_c(160, 60, 2.0), CT, (0, -30, PZ + PT), (0, 0, 1), (1, 0, 0), (0, 1, 0), col_m); col.parent = foot
rg = np.random.default_rng(4); xs = np.linspace(-79, 79, 160); vs, fs = [], []
for i, x in enumerate(xs):
    rr = 2.6 + 0.35 * math.sin(i * 1.9) + float(rg.normal(0, 0.10))
    for k in range(7):
        a = math.pi / 2 * k / 6; vs.append((x, -30 - rr * math.cos(a), PZ + PT + rr * math.sin(a)))
for i in range(len(xs) - 1):
    for k in range(6): fs.append([i * 7 + k, (i + 1) * 7 + k, (i + 1) * 7 + k + 1, i * 7 + k + 1])
wd = new_obj('weld', vs, fs, plate_m); wd.parent = foot
for p in wd.data.polygons: p.use_smooth = True

# ---- light, camera: as in the still
world_sky(az=215, el=46, strength=0.05, sun_size=3.0, ground=(0.42, 0.40, 0.36))
W2, BOT, TOPZ = 236.0, -160.0, 240.0
co = camera(0, 0, 85, [(-W2, YC, BOT), (W2, YC, BOT), (-W2, YC, TOPZ), (W2, YC, TOPZ)], margin=0.0, aspect=w / h, dirv=(0.0, -1.0, 0.17), clip=(0.05, 50))

# ---------------------------------------------------------------- the moves, frame by frame
def ramp(a, b, f): return max(0.0, min(1.0, (f - a) / float(b - a)))
def ease(u): return u * u * (3 - 2 * u)
def out3(u): return 1 - (1 - u) ** 3
def in2(u): return u * u
def mix(a, b, u): return a + (b - a) * u


def state(f):
    s = {}
    s['bit'] = mix(300.0, 6.0, out3(ramp(-2, 5, f))) if f < 5 else mix(6.0, -HD, ramp(5, 17, f)) if f <= 17 else mix(-HD, 330.0, in2(ramp(17, 23, f)))      # where its tip is
    s['deep'] = HD * ramp(5.2, 17, f)                                        # how deep the hole is
    s['dust'] = ease(ramp(6, 16, f)) * (1 - ease(ramp(19.5, 22.5, f)))       # what comes out of it, blown away before the chemical goes in
    lv = mix(-HD, L0, ramp(26, 36, f)); s['noz'] = mix(330.0, -HD + 3.0, out3(ramp(20.5, 26, f))) if f <= 26 else max(-HD + 3.0, lv - 7.0) if f <= 36 else mix(L0 - 7.0, 330.0, in2(ramp(36, 41, f)))
    s['rod'] = mix(330.0, 0.0, ease(ramp(37, 49, f)))                        # how far the rods are above their place
    zt = -HD + 10.0 + s['rod']                                               # the rod's tip: it pushes the chemical up, then over the brim
    if zt < lv: lv = (452.4 * L0 - 113.1 * zt) / 339.3
    s['spill'] = max(0.0, min(1.0, lv / ((452.4 * L0 + 113.1 * (HD - 10.0)) / 339.3))) if lv > 0 else 0.0
    s['level'] = min(lv, 0.0)
    s['foot'] = mix(430.0, 0.0, 1 - (1 - ramp(47, 57.5, f)) ** 2.4)
    s['nut'] = mix(260.0, 0.0, ease(ramp(54, 63, f)))
    return s


warps = []
for i, (x, y) in enumerate(POS):
    sd = 20 + (x > 0) + 2 * (y > 0); warps.append((noise1(sd), noise1(sd + 40), noise1(sd + 80), noise1(sd + 120)))
SPILL = [(5.2, 12.5), (6.6, 11.2), (8.2, 9.4), (11.0, 8.2), (14.5, 7.6), (18.5, 6.6), (22.0, 5.0), (24.6, 3.0), (25.8, 1.2), (26.0, -0.4)]
DUST = [(12.05, -0.5), (12.3, 2.6), (14.5, 5.2), (18.5, 5.0), (24.0, 3.0), (30.0, 1.2), (36.0, 0.25), (39.0, -0.6)]
made = []


def pose(f):
    for o in made: bpy.data.objects.remove(o, do_unlink=True)
    made.clear(); s = state(f)
    for i, (x, y) in enumerate(POS):
        fr = y < 0
        bits[i].location = (x * MM, y * MM, s['bit'] * MM); bits[i].rotation_euler.z = -f * 1.35 + i * 0.7
        nozs[i].location = (x * MM, y * MM, s['noz'] * MM)
        rods[i].location = (x * MM, y * MM, s['rod'] * MM); rods[i].rotation_euler.z = -s['rod'] / 330.0 * 2 * math.pi * 1.4
        uppers[i].location = (x * MM, y * MM, s['nut'] * MM); uppers[i].rotation_euler.z = s['nut'] / 260.0 * 2 * math.pi * 1.25
        if s['deep'] < HD - 0.05:                      # what is still to be drilled
            z1 = -s['deep'] if s['deep'] > 0.02 else 0.0
            if fr: made.append(half('plug', x, -HD, z1, HR, [side_m, cut_m, top_m] if z1 == 0 else [side_m, cut_m]))
            else: made.append(cyl('plug', (x, y, -HD), (0, 0, 1), HD + z1, HR, top_m if z1 == 0 else side_m, 48))
        if s['level'] > -HD + 0.3:
            if fr: made.append(half('resin', x, -HD + 0.05, s['level'], HR - 0.03, [res]))
            else: made.append(cyl('resin', (x, y, -HD + 0.05), (0, 0, 1), s['level'] + HD - 0.05, HR - 0.03, res, 48))
        n1, n2, n3, n4 = warps[i]
        if s['spill'] > 0.01:
            q = s['spill']; g = 0.30 + 0.70 * q ** 0.55; hh = q ** 0.45
            def warp(a, r_, z_):
                u = min(max((r_ - 6.0) / 20.0, 0.0), 1.0); k = 1 + u * (0.10 * n1(a) + 0.02 * n3(2 * a)) * q
                rr = r_ * k * (1 + (27.0 / 26.0 - 1) * u); rr = 5.2 + (rr - 5.2) * g
                zz = (z_ * (1 + 0.10 * n2(a) * (0.4 + 0.6 * u)) + 0.35 * n3(a + r_ * 0.12) * (1 - u) * u * 4) * hh if z_ > 0 else z_
                return rr, zz
            made.append(lathe('spill', SPILL, (x, y, 0), res, 96, warp=warp, front=0.30 if fr else 1.0))
        if s['dust'] > 0.02:
            q = s['dust']
            def dw(a, r_, z_): return 12.0 + (r_ - 12.0) * (0.35 + 0.65 * q) * (1 + 0.16 * n4(a) + 0.05 * n3(3 * a)), z_ * q * (1 + 0.14 * n2(a) + 0.08 * n1(3 * a + r_)) if z_ > 0 else z_
            d = lathe('dust', DUST, (x, y, 0), dust_m, 120, warp=dw, clip=0.15 if fr else None); made.append(d)
    foot.location.z = s['foot'] * MM
    # out of the frame: not in the picture and not in its light either
    top = 330.0
    def show(o, v):
        o.hide_render = not v
        for c in o.children: show(c, v)
    for i in range(4):
        show(bits[i], s['bit'] < top - 30); show(nozs[i], s['noz'] < top - 20); show(rods[i], s['rod'] < 325.0); show(uppers[i], s['nut'] < 215.0)
    show(foot, s['foot'] < 300.0)
    return s


if __name__ == '__main__':
    os.makedirs(out, exist_ok=True)
    for f in range(f0, f1 + 1, step):
        p = '%s/%03d.png' % (out, f)
        if os.path.exists(p) and not os.environ.get('AGAIN'): continue
        t0 = time.time(); s = pose(f); render(p, w, h, spp)
        print('done', f, round(time.time() - t0, 1), 's', {k: round(v, 1) for k, v in s.items()}, flush=True)
    pose(N - 1); bpy.context.view_layer.update()
    json.dump({'resL': project(co, (-75, YC, -62)), 'resR': project(co, (75, YC, -62)), 'n': N}, open(out + '/pts.json', 'w'))
