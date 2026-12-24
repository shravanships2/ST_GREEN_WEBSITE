"""Inside the circles: the same scene and camera as roof.py, zoomed on the scratch of one pillar.
  python macro4.py <pregi|zam> <size px> <spp> <outdir> <state,state> <pass,pass,...>     states: clean, fresh

The roof scene of the ZAM loop: two pillars on their civil blocks, one fixed camera. Every light is rendered by itself
(linear light, OpenEXR), so that the compositor can run days, clouds and rain at will.
  python roof.py <w> <h> <spp> <outdir> <pass,pass,...>
passes: S00..S23 the sun alone at 24 places of its path (right to left behind the camera), A clear sky alone, O overcast dry, OW overcast wet,
        T a test mix (sun + sky). A leading W (WS03, WA, WO) renders the pillars as plain white, to read the light that falls on them.
Sizes in mm. Pre-GI: lipped C 75 x 40 x 15 x 1.5. ZAM: C 160 x 60 x 2. Blocks 250 x 260 x 130."""
import bpy, sys, os, json, math, time
sys.path.insert(0, '/home/claude/work/render')
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from lib import MM, reset, new_obj, box, prism, cyl, sec_c, boolean, mat_metal, mat_plain

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
E = lambda k, d: float(os.environ.get(k, d))
WHO, MS, SPP, OUT, STATES, PASSES = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split(','), sys.argv[6].split(',')
RW, RH = 960, 1200; PXMM = 7.5; ZC = 320.0
os.makedirs(OUT, exist_ok=True)
NS = 24
MAPS = '/home/claude/work/render/zam/maps_v/'
L = json.load(open(MAPS + 'layout.json')); TX = json.load(open('tex.json'))
ZT = 530.0; BH = 130.0; SEP = 165.0
reset()
sc = bpy.context.scene
sc.render.resolution_x = RW; sc.render.resolution_y = RH; sc.render.resolution_percentage = 100


# ---------------------------------------------------------------- small node helpers
class G:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.nt = s.m.node_tree; s.N = s.nt.nodes; s.p = s.N.get('Principled BSDF')
    def n(s, t, **kw):
        x = s.N.new(t)
        for k, v in kw.items(): setattr(x, k, v)
        return x
    def l(s, a, b): s.nt.links.new(a, b)
    def math(s, op, a, b=None, clamp=False):
        x = s.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.l(v, x.inputs[i])
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('ShaderNodeMixRGB', blend_type=mode)
        for i, v in enumerate((f, a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v if i == 0 else (v, v, v, 1)
            elif isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: s.l(v, x.inputs[i])
        return x.outputs[0]
    def img(s, path, vec, data=True, box=0.0, ext='REPEAT'):
        t = s.n('ShaderNodeTexImage'); im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; t.image = im; t.interpolation = 'Cubic' if not box else 'Linear'; t.extension = ext
        if box: t.projection = 'BOX'; t.projection_blend = box
        s.l(vec, t.inputs['Vector']); return t.outputs['Color']
    def pos(s):
        g = s.n('ShaderNodeNewGeometry'); sp = s.n('ShaderNodeSeparateXYZ'); sv = s.n('ShaderNodeVectorMath', operation='SCALE'); sv.inputs['Scale'].default_value = 1 / MM
        s.l(g.outputs['Position'], sv.inputs[0]); s.l(sv.outputs[0], sp.inputs[0]); s.geo = g; s.pv = sv.outputs[0]
        return sp.outputs[0], sp.outputs[1], sp.outputs[2]
    def vec(s, x, y, z=0.0):
        c = s.n('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)):
            if isinstance(v, (int, float)): c.inputs[i].default_value = v
            else: s.l(v, c.inputs[i])
        return c.outputs[0]
    def mr(s, v, a, b, c=0.0, d=1.0, smooth=True):
        x = s.n('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'
        for i, q in enumerate((v, a, b, c, d)):
            if isinstance(q, (int, float)): x.inputs[i].default_value = q
            else: s.l(q, x.inputs[i])
        return x.outputs[0]


# ---------------------------------------------------------------- concrete, floor, wall
WETS = []                                   # (principled, dry values, wet values, mix nodes)


def wet_switch(g, col, rough, dark, wet_rough, coat, mask=None):
    """Adds a dry/wet switch: one value node per material, 0 dry, 1 wet."""
    v = g.n('ShaderNodeValue'); v.outputs[0].default_value = 0.0; WETS.append(v); w = v.outputs[0]
    dk = g.mix(1.0, col, dark, 'MULTIPLY') if mask is None else g.mix(mask, g.mix(1.0, col, dark, 'MULTIPLY'), g.mix(1.0, col, (dark[0] * 0.72, dark[1] * 0.72, dark[2] * 0.72), 'MULTIPLY'))
    g.l(g.mix(w, col, dk), g.p.inputs['Base Color'])
    wr = wet_rough if mask is None else g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', 1.0, mask), wet_rough), 0.03)
    r = g.n('ShaderNodeMix'); r.data_type = 'FLOAT'; g.l(w, r.inputs[0])
    for i, q in ((2, rough), (3, wr)):
        if isinstance(q, (int, float)): r.inputs[i].default_value = q
        else: g.l(q, r.inputs[i])
    g.l(r.outputs[0], g.p.inputs['Roughness'])
    g.l(g.math('MULTIPLY', w, coat), g.p.inputs['Coat Weight']); g.p.inputs['Coat Roughness'].default_value = 0.12; g.p.inputs['Coat IOR'].default_value = 1.33
    return w


def concrete(name, off, label=None, cx=0.0):
    g = G(name); x, y, z = g.pos()
    o = g.vec(off[0], off[1], off[2]); ad = g.n('ShaderNodeVectorMath', operation='ADD'); g.l(g.pv, ad.inputs[0]); g.l(o, ad.inputs[1])
    sv = g.n('ShaderNodeVectorMath', operation='SCALE'); sv.inputs['Scale'].default_value = 1 / 1000.0; g.l(ad.outputs[0], sv.inputs[0]); v = sv.outputs[0]
    a = g.img('conc_a.png', v, False, 0.12); h = g.img('conc_h.png', v, True, 0.12)
    # rain and dust have marked it: darker towards the foot, thin runs from the top edge, a little lighter on top
    foot = g.mr(z, 0.0, 34.0, 0.66, 1.0)
    st = g.n('ShaderNodeTexNoise'); st.inputs['Scale'].default_value = 1.0; st.inputs['Detail'].default_value = 3.0
    g.l(g.vec(g.math('MULTIPLY', x, 0.085), g.math('MULTIPLY', y, 0.085), g.math('MULTIPLY', z, 0.004)), st.inputs['Vector'])
    runs = g.math('MULTIPLY', g.mr(st.outputs[0], 0.50, 0.72), g.mr(z, 20.0, 128.0, 0.10, 0.34))
    col = g.mix(1.0, a, g.math('MULTIPLY', foot, g.math('SUBTRACT', 1.0, runs)), 'MULTIPLY')
    col = g.mix(1.0, col, (E('CB', 1.12), E('CB', 1.12) * 1.0, E('CB', 1.12) * 1.0), 'MULTIPLY')
    if label:
        u = g.math('DIVIDE', g.math('SUBTRACT', x, cx - 125.0), 250.0); vv = g.math('DIVIDE', z, 130.0)
        nn = g.n('ShaderNodeSeparateXYZ'); g.l(g.geo.outputs['True Normal'], nn.inputs[0])
        front = g.mr(nn.outputs[1], -0.55, -0.8)
        mk = g.math('MULTIPLY', g.img(label, g.vec(u, vv), True, 0, 'CLIP'), front)
        wear = g.n('ShaderNodeTexNoise'); wear.inputs['Scale'].default_value = 0.16; wear.inputs['Detail'].default_value = 7.0; wear.inputs['Roughness'].default_value = 0.68; g.l(g.pv, wear.inputs['Vector'])
        mk = g.math('MULTIPLY', mk, g.mr(wear.outputs[0], 0.33, 0.47, 0.30, 0.94))
        col = g.mix(mk, col, (E('LR', 0.035), E('LG', 0.115), E('LB', 0.035)))
    b = g.n('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.0; b.inputs['Distance'].default_value = TX['conc'] * MM * E('CBUMP', 0.9); g.l(h, b.inputs['Height']); g.l(b.outputs[0], g.p.inputs['Normal'])
    g.p.inputs['Specular IOR Level'].default_value = 0.35
    wet_switch(g, col, 0.88, (0.50, 0.49, 0.47), 0.32, 0.45)
    return g.m


def floor_mat():
    g = G('floor'); x, y, z = g.pos()
    v = g.vec(g.math('DIVIDE', g.math('ADD', x, 1250.0), 2400.0), g.math('DIVIDE', g.math('ADD', y, 1500.0), 3000.0))
    a = g.img('floor_a.png', v, False, 0, 'MIRROR'); h = g.img('floor_h.png', v, True, 0, 'MIRROR'); lo = g.img('floor_low.png', v, True, 0, 'MIRROR')
    # construction joints in the screed, filled with dirt
    def joint(c, at, wd=5.0):
        nz = g.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.05; g.l(g.pv, nz.inputs['Vector'])
        d = g.math('ABSOLUTE', g.math('ADD', g.math('SUBTRACT', c, at), g.math('MULTIPLY', g.math('SUBTRACT', nz.outputs[0], 0.5), 5.0)))
        return g.mr(d, wd, wd * 0.45)
    j = g.math('MAXIMUM', joint(y, 262.0), g.math('MAXIMUM', joint(x, -560.0), joint(y, 1660.0)))
    # damp, dark dirt gathers round the blocks
    def near(cx):
        dx = g.math('MAXIMUM', g.math('SUBTRACT', g.math('ABSOLUTE', g.math('SUBTRACT', x, cx)), 125.0), 0.0); dy = g.math('MAXIMUM', g.math('SUBTRACT', g.math('ABSOLUTE', y), 130.0), 0.0)
        return g.math('SQRT', g.math('ADD', g.math('MULTIPLY', dx, dx), g.math('MULTIPLY', dy, dy)))
    nd = g.math('MINIMUM', near(-SEP), near(SEP)); n2 = g.n('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 0.03; n2.inputs['Detail'].default_value = 4.0; g.l(g.pv, n2.inputs['Vector'])
    dirt = g.mr(g.math('ADD', nd, g.math('MULTIPLY', g.math('SUBTRACT', n2.outputs[0], 0.5), 60.0)), 0.0, 60.0, 0.62, 1.0)
    col = g.mix(1.0, g.mix(g.math('MULTIPLY', j, 0.72), a, (0.055, 0.050, 0.042)), dirt, 'MULTIPLY')
    col = g.mix(1.0, col, (E('FR', 0.92), E('FG', 0.90), E('FB', 0.88)), 'MULTIPLY')
    b = g.n('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.0; b.inputs['Distance'].default_value = TX['floor'] * MM * 0.8
    hh = g.math('SUBTRACT', h, g.math('MULTIPLY', j, 0.25)); g.l(hh, b.inputs['Height'])
    w = wet_switch(g, col, 0.90, (0.46, 0.45, 0.43), 0.30, 0.6, mask=lo)
    # standing water lies flat
    flat = g.n('ShaderNodeMix'); flat.data_type = 'VECTOR'; g.l(g.math('MULTIPLY', w, lo), flat.inputs[0]); g.l(b.outputs[0], flat.inputs[4]); g.l(g.geo.outputs['True Normal'], flat.inputs[5]); g.l(flat.outputs[1], g.p.inputs['Normal'])
    g.p.inputs['Specular IOR Level'].default_value = 0.4
    return g.m


def wall_mat(name='wall', tone=(1.0, 1.0, 1.0), sx=4000.0, z0=0.0, hz=900.0):
    g = G(name); x, y, z = g.pos()
    a = g.img('wall_a.png', g.vec(g.math('DIVIDE', g.math('ADD', x, y), sx), g.math('DIVIDE', g.math('SUBTRACT', z, z0), hz)), False, 0, 'MIRROR')
    col = g.mix(1.0, a, tone, 'MULTIPLY'); wet_switch(g, col, 0.9, (0.66, 0.65, 0.63), 0.5, 0.15); return g.m


# ---------------------------------------------------------------- steel
def steel(name, base, face_cx, map_cx, half, rough, spangle, scale):
    """The web that faces us carries the painted maps; the rest is the same coating without them."""
    g = G(name); x, y, z = g.pos(); p = g.p
    um = g.math('ADD', x, map_cx - face_cx); vm = g.math('SUBTRACT', z, ZT - L_YT)
    v = g.vec(g.math('DIVIDE', g.math('SUBTRACT', um, L['x0']), L['x1'] - L['x0']), g.math('DIVIDE', g.math('SUBTRACT', vm, L['y0']), L['y1'] - L['y0']))
    col = g.img(MAPS + 'clean_col.png', v, False, 0, 'EXTEND'); orm = g.img(MAPS + 'clean_orm.png', v, True, 0, 'EXTEND'); nrm = g.img(MAPS + 'clean_nrm.png', v, True, 0, 'EXTEND')
    nn = g.n('ShaderNodeSeparateXYZ'); g.l(g.geo.outputs['True Normal'], nn.inputs[0])
    front = g.math('MULTIPLY', g.mr(nn.outputs[1], -0.90, -0.985), g.mr(g.math('ABSOLUTE', g.math('SUBTRACT', x, face_cx)), half, half - 1.5))
    # the other faces
    vor = g.n('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = scale; tc = g.n('ShaderNodeTexCoord'); g.l(tc.outputs['Object'], vor.inputs['Vector'])
    side = g.mix(1.0, base, g.mr(vor.outputs['Color'], 0.0, 1.0, 1.0 - spangle, 1.0 + 0.4 * spangle, False), 'MULTIPLY')
    g.l(g.mix(front, side, col), p.inputs['Base Color'])
    so = g.n('ShaderNodeSeparateColor'); g.l(orm, so.inputs[0])
    r = g.n('ShaderNodeMix'); r.data_type = 'FLOAT'; g.l(front, r.inputs[0]); r.inputs[2].default_value = rough; g.l(so.outputs[1], r.inputs[3])
    v0 = g.n('ShaderNodeValue'); v0.outputs[0].default_value = 0.0; WETS.append(v0); w = v0.outputs[0]
    g.l(g.math('MULTIPLY', r.outputs[0], g.math('SUBTRACT', 1.0, g.math('MULTIPLY', w, 0.32))), p.inputs['Roughness'])
    g.l(g.math('MULTIPLY', w, 0.7), p.inputs['Coat Weight']); p.inputs['Coat Roughness'].default_value = 0.06; p.inputs['Coat IOR'].default_value = 1.33
    p.inputs['Metallic'].default_value = 1.0
    # tangent normal of the map -> world: x stays x, up the map is up the pillar, out of the map is towards us
    sn = g.n('ShaderNodeSeparateColor'); g.l(nrm, sn.inputs[0]); f = lambda q: g.math('SUBTRACT', g.math('MULTIPLY', q, 2.0), 1.0)
    wn = g.vec(f(sn.outputs[0]), g.math('MULTIPLY', f(sn.outputs[2]), -1.0), f(sn.outputs[1]))
    mx = g.n('ShaderNodeMix'); mx.data_type = 'VECTOR'; g.l(front, mx.inputs[0]); g.l(g.geo.outputs['Normal'], mx.inputs[4]); g.l(wn, mx.inputs[5])
    nl = g.n('ShaderNodeVectorMath', operation='NORMALIZE'); g.l(mx.outputs[1], nl.inputs[0]); g.l(nl.outputs[0], p.inputs['Normal'])
    return g.m


L_YT = 180.0
PRE = steel('pregi', (0.72, 0.75, 0.78), -SEP, -57.5, 33.5, 0.33, 0.07, 190.0)
ZAM = steel('zam', (0.585, 0.60, 0.615), SEP, 100.0, 74.7, 0.40, 0.0, 60.0)
WHITE = mat_plain('white', (0.8, 0.8, 0.8), rough=1.0, spec=0.0)
pillars = []
for nm, sec, cx, yw, mat, holes in (('pregi', sec_c(75, 40, 1.5, lip=15), -SEP, -20.0, PRE, [(0, -34), (0, -84)]),
                                    ('zam', sec_c(160, 60, 2), SEP, -30.0, ZAM, [(-40, -34), (40, -34), (-40, -84), (40, -84)])):
    ob = prism(nm, sec, ZT - 90.0, (cx, yw, 90.0), (0, 0, 1), (1, 0, 0), (0, 1, 0), mat)
    boolean(ob, [cyl('h', (cx + hx, yw - 12, ZT + hz), (0, 1, 0), 24.0, 6.5, None, 40) for hx, hz in holes])
    pillars.append((ob, mat))
for nm, cx, off in (('a', -SEP, (311.0, 127.0, 40.0)), ('b', SEP, (90.0, 640.0, 415.0))):
    d = np.load('block_%s.npz' % nm); lab = 'label_%s.png' % nm
    me = bpy.data.meshes.new('block_' + nm); v = d['v'] * MM; v[:, 0] += cx * MM
    me.from_pydata(v.tolist(), [], d['f'].tolist()); me.update()
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new('block_' + nm, me); sc.collection.objects.link(ob)
    me.materials.append(concrete('conc_' + nm, off, lab if os.path.exists(lab) and E('LABEL', 1) else None, cx))
FL = floor_mat()
new_obj('floor', [(-14000, -6000, 0), (14000, -6000, 0), (14000, 9000, 0), (-14000, 9000, 0)], [[0, 1, 2, 3]], FL, fix=False)
# grit lying about
rg = np.random.default_rng(8); import bmesh
gm = mat_plain('grit', (0.24, 0.22, 0.19), rough=0.95)
for i in range(150):
    r = float(rg.uniform(1.2, 4.2)) * (1.0 if rg.random() < 0.9 else 1.8); px = float(rg.uniform(-620, 620)); py = float(rg.uniform(-620, 700))
    if any(abs(px - c) < 140 and abs(py) < 146 for c in (-SEP, SEP)): continue
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * MM)
    for vv in bm.verts: vv.co *= 1 + float(rg.normal(0, 0.16))
    me = bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('g', me); sc.collection.objects.link(ob); me.materials.append(gm)
    ob.location = (px * MM, py * MM, r * 0.45 * MM); ob.scale = (1, float(rg.uniform(0.7, 1.2)), 0.7); ob.rotation_euler = (0, 0, float(rg.uniform(0, 6)))

# ---------------------------------------------------------------- the rest of the roof and the town behind it (out of focus)
WY = 7600.0
box('wall', (-14000, WY, 0), (14000, WY + 120, 900), wall_mat('wall', (0.98, 0.95, 0.90)))
box('coping', (-14000, WY - 30, 900), (14000, WY + 150, 950), wall_mat('cop', (0.72, 0.70, 0.66), 4000.0, 880.0, 900.0))
box('backwall', (-14000, -5200, 0), (14000, -5080, 950), wall_mat('bwall', (0.9, 0.88, 0.82)))
box('town_s', (-30000, -15000, -9000), (30000, -11500, E('BACKH', 1900)), mat_plain('town_s', (0.13, 0.125, 0.115), rough=0.95, spec=0.1))   # behind us, seen in the steel
T = lambda a, b, c: mat_plain('t%.2f%.2f' % (a, b), (a, b, c), rough=0.95, spec=0.1)
tones = [T(0.52, 0.47, 0.38), T(0.44, 0.43, 0.41), T(0.50, 0.40, 0.31), T(0.58, 0.55, 0.48), T(0.38, 0.36, 0.33), T(0.55, 0.50, 0.36)]
dark = T(0.05, 0.055, 0.06); tank = T(0.02, 0.022, 0.026); green = T(0.055, 0.085, 0.030)
rs = np.random.default_rng(int(E('TOWN', 4))); xb = -16000.0
while xb < 15000.0:                                                       # houses across the street, 16 to 30 m away
    wd = float(rs.uniform(2600, 5200)); dp = float(rs.uniform(16000, 27000)); hb = float(rs.uniform(-200, 2300)) * dp / 20000.0 + 700.0
    m = tones[rs.integers(0, len(tones))]; box('house', (xb, dp, -9000), (xb + wd, dp + 5000, hb), m)
    box('par', (xb - 80, dp - 80, hb), (xb + wd + 80, dp + 40, hb + 160), tones[rs.integers(0, len(tones))])
    for k in range(int(wd // 1500)):
        for f in range(2):
            wx = xb + 500 + k * 1500; box('win', (wx, dp - 30, hb - 1500 - f * 3000), (wx + 700, dp - 5, hb - 500 - f * 3000), dark)
    if rs.random() < 0.5:
        tx = xb + float(rs.uniform(500, wd - 900)); cyl('tank', (tx, dp + 900, hb + 150), (0, 0, 1), 1250, 540, tank, 20)
    if rs.random() < 0.35:
        tx = xb + float(rs.uniform(200, wd - 1500)); box('stair', (tx, dp + 1500, hb), (tx + 1700, dp + 3500, hb + 2100), tones[rs.integers(0, len(tones))])
    xb += wd + float(rs.uniform(-300, 900))
for i in range(26):                                                       # trees between them
    tx = float(rs.uniform(-15000, 15000)); dp = float(rs.uniform(13500, 24000)); r = float(rs.uniform(900, 1900)); zc = float(rs.uniform(-1200, 500))
    for k in range(7):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * float(rs.uniform(0.4, 0.75)) * MM)
        for vv in bm.verts: vv.co *= 1 + float(rs.normal(0, 0.10))
        me = bpy.data.meshes.new('tree'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('tree', me); sc.collection.objects.link(ob); me.materials.append(green)
        ob.location = ((tx + float(rs.uniform(-r, r)) * 0.8) * MM, dp * MM, (zc + float(rs.uniform(-0.5, 0.6)) * r) * MM)

# ---------------------------------------------------------------- camera: a time-lapse camera standing low on the roof, uprights kept upright
D = E('DIST', 1250.0); AZ = math.radians(E('AZ', 18.0)); HC = E('HC', 285.0); FW = E('FW', 706.0); HOR = E('HOR', 0.56); CX = E('CX', 6.0)
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36.0; cd.lens = 36.0 * D / FW; cd.clip_start = 0.02; cd.clip_end = 400
cam.location = ((CX + math.sin(AZ) * D) * MM, -math.cos(AZ) * D * MM, HC * MM)
cam.rotation_euler = (math.pi / 2, 0, AZ)
cd.shift_y = (HOR - 0.5) * RH / RW                                         # horizon HOR of the way down the picture
cd.dof.use_dof = E('DOF', 1) > 0; cd.dof.focus_distance = (D - 40) * MM; cd.dof.aperture_fstop = E('FSTOP', 4.0)
bpy.context.view_layer.update()

# ---------------------------------------------------------------- light
sl = bpy.data.lights.new('Sun', 'SUN'); sl.angle = math.radians(E('SUNSIZE', 7.0)); so = bpy.data.objects.new('Sun', sl); sc.collection.objects.link(so)
W = bpy.data.worlds.new('W'); sc.world = W; W.use_nodes = True; wn = W.node_tree; bg = wn.nodes['Background']
tc = wn.nodes.new('ShaderNodeTexCoord'); sp = wn.nodes.new('ShaderNodeSeparateXYZ'); cr = wn.nodes.new('ShaderNodeValToRGB'); wn.links.new(tc.outputs['Generated'], sp.inputs[0]); wn.links.new(sp.outputs[2], cr.inputs[0]); wn.links.new(cr.outputs[0], bg.inputs['Color'])


def world(kind):
    el = cr.color_ramp.elements
    while len(el) > 1: el.remove(el[-1])
    stops = {'clear': [(0.0, (0.30, 0.27, 0.23)), (0.005, (0.92, 0.86, 0.76)), (0.12, (0.74, 0.77, 0.78)), (0.40, (0.42, 0.56, 0.72)), (1.0, (0.20, 0.34, 0.56))],
             'cloud': [(0.0, (0.16, 0.16, 0.155)), (0.005, (0.46, 0.48, 0.49)), (0.30, (0.68, 0.71, 0.73)), (1.0, (1.0, 1.03, 1.05))]}.get(kind)
    if stops is None: bg.inputs['Strength'].default_value = 0.0; return
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
    for q, c in stops[1:]: e = el.new(q); e.color = (*c, 1)
    bg.inputs['Strength'].default_value = 1.0


def sun_at(k):
    u = k / (NS - 1.0); th = math.radians(102.0 - 204.0 * u); el = math.radians(5.0 + 53.0 * math.sin(math.pi * u) ** 0.85)
    return th, el


def sun(k):
    if k is None: sl.energy = 0.0; return
    th, el = sun_at(k); d = Vector((math.sin(th) * math.cos(el), -math.cos(th) * math.cos(el), math.sin(el)))
    so.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sl.energy = 8.0


# ---------------------------------------------------------------- render
sc.render.engine = 'CYCLES'; c = sc.cycles
c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.seed = 3; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 0.6
sc.render.use_persistent_data = True; sc.render.film_transparent = True
im = sc.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGBA'; im.color_depth = '16'; im.exr_codec = 'ZIP'


def px(x, y, z):
    v = world_to_camera_view(sc, cam, Vector((x, y, z)) * MM); return [round(float(v.x) * RW, 3), round(float(1 - v.y) * RH, 3)]


# where things are in the picture
def patch(state):
    g = G('patch_' + state); x, y, z = g.pos(); p = g.p; cx = -SEP if WHO == 'pregi' else SEP
    v = g.vec(g.math('ADD', g.math('DIVIDE', g.math('SUBTRACT', x, cx), 64.0), 0.5), g.math('ADD', g.math('DIVIDE', g.math('SUBTRACT', z, ZC), 64.0), 0.5))
    n = 'mm_%s_%s' % (WHO, state); col = g.img(n + '_col.png', v, False, 0, 'EXTEND'); orm = g.img(n + '_orm.png', v, True, 0, 'EXTEND'); nrm = g.img(n + '_nrm.png', v, True, 0, 'EXTEND')
    g.l(col, p.inputs['Base Color']); so = g.n('ShaderNodeSeparateColor'); g.l(orm, so.inputs[0]); w0 = g.n('ShaderNodeValue'); w0.outputs[0].default_value = 0.0; WETS.append(w0); w = w0.outputs[0]
    g.l(so.outputs[0], p.inputs['Metallic']); g.l(g.math('MULTIPLY', so.outputs[1], g.math('SUBTRACT', 1.0, g.math('MULTIPLY', w, 0.32))), p.inputs['Roughness'])
    g.l(g.math('MULTIPLY', w, 0.7), p.inputs['Coat Weight']); p.inputs['Coat Roughness'].default_value = 0.06; p.inputs['Coat IOR'].default_value = 1.33
    sn = g.n('ShaderNodeSeparateColor'); g.l(nrm, sn.inputs[0]); f = lambda q: g.math('SUBTRACT', g.math('MULTIPLY', q, 2.0), 1.0)
    nl = g.n('ShaderNodeVectorMath', operation='NORMALIZE'); g.l(g.vec(f(sn.outputs[0]), g.math('MULTIPLY', f(sn.outputs[2]), -1.0), f(sn.outputs[1])), nl.inputs[0]); g.l(nl.outputs[0], p.inputs['Normal'])
    return g.m


cx, yw = (-SEP, -20.0) if WHO == 'pregi' else (SEP, -30.0)
u0, v0 = px(cx, yw, ZC); a = px(cx - 20, yw, ZC); b = px(cx, yw, ZC - 20); k = abs(b[1] - v0) / 20.0             # main picture px per mm at the scratch
PM = patch(STATES[0]); q = new_obj('patch', [(cx - 32, yw - 0.05, ZC - 32), (cx + 32, yw - 0.05, ZC - 32), (cx + 32, yw - 0.05, ZC + 32), (cx - 32, yw - 0.05, ZC + 32)], [[0, 1, 2, 3]], PM, fix=False)
WM = MS / PXMM * k                                                        # how much of the main picture the circle's square covers
sc.render.resolution_x = MS; sc.render.resolution_y = MS; cd.lens = cd.lens * RW / WM; cd.shift_x = (u0 - RW / 2) / WM; cd.shift_y = (HOR * RH - v0) / WM; cd.dof.use_dof = False
RW = RH = MS; bpy.context.view_layer.update()
info = {'size': MS, 'pxmm': PXMM, 'mag': MS / WM, 'main_centre': [u0, v0], 'main_k': k, 'centre': px(cx, yw, ZC), 'quad': [px(cx - 32, yw, ZC + 32), px(cx + 32, yw, ZC + 32), px(cx + 32, yw, ZC - 32), px(cx - 32, yw, ZC - 32)]}
json.dump(info, open(os.path.join(OUT, WHO + '.json'), 'w')); print(info)
mats = {s: patch(s) for s in STATES}
for state in STATES:
    q.data.materials[0] = mats[state]
    for name in PASSES:
        t0 = time.time()
        for v in WETS: v.outputs[0].default_value = 1.0 if name == 'OW' else 0.0
        if name[0] == 'S': sun(float(name[1:])); world(None)
        elif name == 'A': sun(None); world('clear')
        else: sun(None); world('cloud')
        fp = os.path.join(OUT, '%s_%s_%s' % (WHO, state, name)); sc.render.filepath = fp + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(fp + '.tmp.exr', fp + '.exr'); print('done', WHO, state, name, round(time.time() - t0, 1), 's'); sys.stdout.flush()
