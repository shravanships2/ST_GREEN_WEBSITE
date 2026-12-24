"""One shot for the scroll film: the structure of a 3 kW plant, the camera flies to its front pillar, a Pre-GI pillar is set down
beside it. One scene, one light, linear light throughout (OpenEXR), so every picture follows the one before without a cut.
  python one.py still <dir> <spp> <full|bare|panels> <px>     the wide picture, square: what the page shows before the film
  python one.py fly   <dir> <spp> <n> <i,i,...>               the flight, n pictures from the wide view to the pillar
  python one.py guest <dir> <spp>                             the Pre-GI pillar: the picture with it, without it, and where it stands
  python one.py pass  <dir> <spp> <pass,pass,...>             both pillars, every light by itself: S00..S23, A, O, OW, and W... on white
Sizes in mm. World: the pillar's 160 mm face looks at -Y. The structure (parts.py) is turned a quarter so that its right-hand front
pillar is that pillar. Pre-GI: lipped C 75 x 40 x 15 x 1.5. Magsure: C 160 x 60 x 2. Blocks 250 x 260 x 130."""
import bpy, sys, os, json, math, time
sys.path.insert(0, '/home/claude/work/render')
import numpy as np, bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
from lib import MM, reset, new_obj, box, prism, cyl, sec_c, boolean, mat_metal, mat_plain, mat_concrete, camera
import parts as P

OUT = os.path.abspath(sys.argv[2]); HERE = '/home/claude/work/render/z4'; os.chdir(HERE); sys.path.insert(0, HERE)
import story as ST
E = lambda k, d: float(os.environ.get(k, d))
MODE, SPP = sys.argv[1], int(sys.argv[3]); ARG = sys.argv[4:]
os.makedirs(OUT, exist_ok=True)
NS = 24
MAPS = '/home/claude/work/render/zam/maps_v/'
L = json.load(open(MAPS + 'layout.json')); TX = json.load(open('tex.json'))
ZT = 530.0; BH = 130.0; SEP = 165.0
RW, RH = 960, 1200                                 # the film's full picture; the page gets 760 x 880 pieces of it
FW_, FH_ = 760, 880
T0 = 0.11                                          # the moment of the film whose light the still pictures and the flight have
reset()
sc = bpy.context.scene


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
    foot = g.mr(z, 0.0, 34.0, 0.78, 1.0)
    st = g.n('ShaderNodeTexNoise'); st.inputs['Scale'].default_value = 1.0; st.inputs['Detail'].default_value = 3.0
    g.l(g.vec(g.math('MULTIPLY', x, 0.085), g.math('MULTIPLY', y, 0.085), g.math('MULTIPLY', z, 0.004)), st.inputs['Vector'])
    runs = g.math('MULTIPLY', g.mr(st.outputs[0], 0.50, 0.72), g.mr(z, 20.0, 128.0, 0.10, 0.34))
    a = g.mix(E('CCALM', 0.45), a, (0.3377, 0.3307, 0.3136))
    col = g.mix(1.0, a, g.math('MULTIPLY', foot, g.math('SUBTRACT', 1.0, g.math('MULTIPLY', runs, 0.6))), 'MULTIPLY')
    col = g.mix(1.0, col, (E('CB', 1.72), E('CB', 1.72) * 1.03, E('CB', 1.72) * 1.18), 'MULTIPLY')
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
    # damp, dark dirt gathers round the blocks
    def near(cx):
        dx = g.math('MAXIMUM', g.math('SUBTRACT', g.math('ABSOLUTE', g.math('SUBTRACT', x, cx)), 125.0), 0.0); dy = g.math('MAXIMUM', g.math('SUBTRACT', g.math('ABSOLUTE', y), 130.0), 0.0)
        return g.math('SQRT', g.math('ADD', g.math('MULTIPLY', dx, dx), g.math('MULTIPLY', dy, dy)))
    nd = near(SEP); n2 = g.n('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 0.03; n2.inputs['Detail'].default_value = 4.0; g.l(g.pv, n2.inputs['Vector'])
    dirt = g.mr(g.math('ADD', nd, g.math('MULTIPLY', g.math('SUBTRACT', n2.outputs[0], 0.5), 60.0)), 0.0, 60.0, 0.74, 1.0)
    a = g.mix(E('FCALM', 0.62), a, (0.2847, 0.2720, 0.2392))              # fewer stains: from far it is one calm surface
    col = g.mix(1.0, a, dirt, 'MULTIPLY')
    col = g.mix(1.0, col, (E('FR', 1.13), E('FG', 1.13), E('FB', 1.33)), 'MULTIPLY')
    b = g.n('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.0; b.inputs['Distance'].default_value = TX['floor'] * MM * 0.8
    g.l(h, b.inputs['Height'])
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
COOL = (0.930, 0.995, 1.085)


def steel(name, base, face_cx, map_cx, half, rough, spangle, scale, ext='EXTEND'):
    """The web that faces us carries the painted maps; the rest is the same coating without them."""
    g = G(name); x, y, z = g.pos(); p = g.p
    um = g.math('ADD', x, map_cx - face_cx); vm = g.math('SUBTRACT', z, ZT - L_YT)
    v = g.vec(g.math('DIVIDE', g.math('SUBTRACT', um, L['x0']), L['x1'] - L['x0']), g.math('DIVIDE', g.math('SUBTRACT', vm, L['y0']), L['y1'] - L['y0']))
    col = g.img(MAPS + 'clean_col.png', v, False, 0, ext); orm = g.img(MAPS + 'clean_orm.png', v, True, 0, ext); nrm = g.img(MAPS + 'clean_nrm.png', v, True, 0, ext)
    nn = g.n('ShaderNodeSeparateXYZ'); g.l(g.geo.outputs['True Normal'], nn.inputs[0])
    front = g.math('MULTIPLY', g.mr(nn.outputs[1], -0.90, -0.985), g.mr(g.math('ABSOLUTE', g.math('SUBTRACT', x, face_cx)), half, half - 1.5))
    # the other faces
    vor = g.n('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = scale; tc = g.n('ShaderNodeTexCoord'); g.l(tc.outputs['Object'], vor.inputs['Vector'])
    side = g.mix(1.0, base, g.mr(vor.outputs['Color'], 0.0, 1.0, 1.0 - spangle, 1.0 + 0.4 * spangle, False), 'MULTIPLY')
    lift = g.mr(z, 130.0, 530.0, 0.91, 1.09, False)
    g.l(g.mix(1.0, g.mix(1.0, g.mix(front, side, col), COOL, 'MULTIPLY'), lift, 'MULTIPLY'), p.inputs['Base Color'])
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
KIND = ARG[0] if MODE == 'still' else 'bare'
PRE = steel('pregi', (0.72, 0.75, 0.78), -SEP, -57.5, 33.5, 0.33, 0.07, 190.0)
ZAM = steel('zam', (0.585, 0.60, 0.615), SEP, 100.0, 74.7, 0.40, 0.0, 60.0, 'MIRROR')
WHITE = mat_plain('white', (0.8, 0.8, 0.8), rough=1.0, spec=0.0)

# ---------------------------------------------------------------- the structure, built by parts.py and turned into place
M = P.materials(1, far=True); P.BLOCK = (125.0, 130.0, 130.0)
M['zam'] = mat_metal('zam2', tuple(a * b for a, b in zip((0.565, 0.58, 0.595), COOL)), rough=0.42, bump=0.10)
HALF = 1090.0; LINE = 3630.0; PX, PY0, PY1 = 2000.0, -800.0, 3450.0
TURN = Matrix.Translation(Vector((SEP, -1120.0, 0)) * MM) @ Matrix.Rotation(math.radians(90), 4, 'Z')          # (x, y) of the structure -> (165 - y, x - 1120)
if KIND != 'panels':
    P.structure(M, frames=((-HALF, 1), (HALF, -1)), line=LINE, pieces=1, blocks=False)
    M['slabcut'] = mat_concrete('slabcut2', (0.35, 0.325, 0.305), scale=40.0, contrast=0.14, bump=0.3, pebbles=0.75)
    box('slab', (-PX, PY0, -170), (PX, PY1, -1), M['slabcut'])
if KIND in ('full', 'panels'): P.panels(M, n=3, skip=((0, 1),))
pts = P.table_bounds(n=3, line=LINE) + [(-PX, PY0, -170), (PX, PY0, -170), (PX, PY1, -170), (-PX, PY1, -170)]
co0 = camera(24.0, 21.0, 58.0, pts, margin=0.035, aspect=1.0); start = TURN @ co0.matrix_world.copy(); bpy.data.objects.remove(co0, do_unlink=True)
for ob in list(sc.objects): ob.matrix_world = TURN @ ob.matrix_world
main = sc.objects.get('colF1')
if main: main.data.materials[0] = ZAM
pillars = [(main, ZAM)] if main else []
if KIND != 'panels':
    x0, x1, y0, y1 = SEP - PY1, SEP - PY0, -PX - 1120.0, PX - 1120.0
    new_obj('slabtop', [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [[0, 1, 2, 3]], floor_mat(), fix=False)
    new_obj('rim', [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, -1), (x1, y0, -1), (x1, y1, -1), (x0, y1, -1)], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], M['slabcut'], fix=False)


def block(nm, npz, cx, cy, off, turn=0.0):
    d = np.load(npz); me = bpy.data.meshes.new(nm); v = d['v'] * MM; c, s = math.cos(turn), math.sin(turn); v = np.column_stack([v[:, 0] * c - v[:, 1] * s + cx * MM, v[:, 0] * s + v[:, 1] * c + cy * MM, v[:, 2]])
    me.from_pydata(v.tolist(), [], d['f'].tolist()); me.update()
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new(nm, me); sc.collection.objects.link(ob); me.materials.append(concrete('c_' + nm, off, None, cx)); return ob


if KIND != 'panels':
    block('bmain', 'block_b.npz', SEP, 0.0, (90.0, 640.0, 415.0))
    block('b2', 'block_a.npz', SEP, -2240.0, (700.0, 220.0, 900.0), math.pi / 2); block('b3', 'block_b.npz', SEP - 2732.0, 0.0, (1500.0, 90.0, 60.0), math.pi / 2); block('b4', 'block_a.npz', SEP - 2732.0, -2240.0, (40.0, 1700.0, 330.0), math.pi)
guest = []
if MODE in ('land', 'pass', 'guest'):
    ob = prism('pregi', sec_c(75, 40, 1.5, lip=15), ZT - 90.0, (-SEP, -20.0, 90.0), (0, 0, 1), (1, 0, 0), (0, 1, 0), PRE)
    boolean(ob, [cyl('h', (-SEP + hx, -32, ZT + hz), (0, 1, 0), 24.0, 6.5, None, 40) for hx, hz in ((0, -34), (0, -84))]); pillars.append((ob, PRE)); guest = [ob, block('bguest', 'block_a.npz', -SEP, 0.0, (311.0, 127.0, 40.0))]
if KIND != 'panels':                                                       # a little grit round the feet
    rg = np.random.default_rng(8); gm = mat_plain('grit', (0.30, 0.275, 0.24), rough=0.95)
    for i in range(110):
        r = float(rg.uniform(1.0, 3.2)); px_ = float(rg.uniform(-620, 620)); py_ = float(rg.uniform(-620, 700))
        if any(abs(px_ - c) < 146 and abs(py_) < 150 for c in (-SEP, SEP)): continue
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * MM)
        for vv in bm.verts: vv.co *= 1 + float(rg.normal(0, 0.16))
        me = bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free(); g_ = bpy.data.objects.new('g', me); sc.collection.objects.link(g_); me.materials.append(gm)
        g_.location = (px_ * MM, py_ * MM, r * 0.45 * MM); g_.scale = (1, float(rg.uniform(0.7, 1.2)), 0.7); g_.rotation_euler = (0, 0, float(rg.uniform(0, 6)))
# what the steel sees behind the camera: only in its reflections
for ob in (box('backwall', (-14000, -5200, 0), (14000, -5080, 950), wall_mat('bwall', (0.9, 0.88, 0.82))), box('town_s', (-30000, -15000, -9000), (30000, -11500, 1900), mat_plain('town_s', (0.13, 0.125, 0.115), rough=0.95, spec=0.1))):
    ob.visible_camera = False; ob.visible_shadow = False; ob.visible_diffuse = False

# ---------------------------------------------------------------- camera
D = 1250.0; AZ = math.radians(18.0); HC = 285.0; FW = 706.0; HOR = 0.56; CX = 6.0
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36.0; cd.clip_start = 0.02; cd.clip_end = 400; LENS = 36.0 * D / FW
FOOT = np.array([SEP, -30.0, 320.0])                                       # the camera flies to this point of the pillar: the middle of the scratch to come
CROP = (640.0 - 600.0) / RW                                                # the page's piece of the picture hangs 40 px lower than its middle


def frame_size(w, h): sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
def axes(yaw, pitch):
    """Level camera: right, up, back."""
    f = np.array([-math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)]); r = np.array([math.cos(yaw), math.sin(yaw), 0.0]); return r, np.cross(r, f), -f
def screen(c, yaw, pitch, lens, shift, p):
    r, u, b = axes(yaw, pitch); v = np.array(p) - c; z = -v @ b; return np.array([lens / 36 * (v @ r) / z, lens / 36 * (v @ u) / z - shift]), z
def aim(c, lens, shift, p, want, yaw, pitch):
    """Yaw and pitch that put p at `want` (shares of the picture's width from its middle, right and up)."""
    for _ in range(30):
        s, _z = screen(c, yaw, pitch, lens, shift, p); e = want - s
        if np.abs(e).max() < 1e-9: break
        h = 1e-5; a = (screen(c, yaw + h, pitch, lens, shift, p)[0] - s) / h; b = (screen(c, yaw, pitch + h, lens, shift, p)[0] - s) / h; d = np.linalg.solve(np.column_stack([a, b]), e); yaw += d[0]; pitch += d[1]
    return yaw, pitch
def place(c, yaw, pitch, lens, shift, focus=None):
    r, u, b = axes(yaw, pitch); m = Matrix(((r[0], u[0], b[0], c[0] * MM), (r[1], u[1], b[1], c[1] * MM), (r[2], u[2], b[2], c[2] * MM), (0, 0, 0, 1))); cam.matrix_world = m; cd.lens = lens; cd.shift_x = 0; cd.shift_y = shift
    cd.dof.use_dof = True; cd.dof.focus_distance = (focus if focus else np.linalg.norm(np.array(c) - FOOT)) * MM; cd.dof.aperture_fstop = 4.0; bpy.context.view_layer.update()


C1 = np.array([CX + math.sin(AZ) * D, -math.cos(AZ) * D, HC]); S1 = (HOR - 0.5) * RH / RW
C0 = np.array(start.translation) / MM; f0 = -np.array(start.to_3x3().col[2]); YAW0 = math.atan2(-f0[0], f0[1]); PIT0 = math.asin(f0[2])
open('/home/claude/work/render/z6/start.txt', 'w').write(repr([C0.tolist(), YAW0, PIT0]))
def film_view(): frame_size(RW, RH); place(C1, AZ, 0.0, LENS, S1, D - 40)
def flight(n):
    """The path: distance, bearing and height change evenly to the eye, the pillar slides to its place in the picture, the horizon comes level."""
    q0, z0 = screen(C0, YAW0, PIT0, 58.0, 0.0, FOOT); q1, z1 = screen(C1, AZ, 0.0, LENS, S1 - CROP, FOOT); sph = lambda c: (lambda v: (np.linalg.norm(v), math.atan2(v[0], -v[1]), math.asin(v[2] / np.linalg.norm(v))))(np.array(c) - FOOT); a, b = sph(C0), sph(C1); out = []; yaw, pit = YAW0, PIT0
    for i in range(n):
        u = i / (n - 1.0); w = u * u * (3 - 2 * u); r = math.exp(math.log(a[0]) * (1 - u) + math.log(b[0]) * u); th = a[1] + (b[1] - a[1]) * (0.45 * u + 0.55 * w); el = a[2] + (b[2] - a[2]) * (0.45 * u + 0.55 * w)
        c = FOOT + r * np.array([math.sin(th) * math.cos(el), -math.cos(th) * math.cos(el), math.sin(el)]); lens = 58.0 + (LENS - 58.0) * u; sh = (S1 - CROP) * w; want = q0 + (q1 - q0) * w; yaw, pit = aim(c, lens, sh, FOOT, want, yaw, pit); s, z = screen(c, yaw, pit, lens, sh, FOOT)
        k = (z1 / LENS) / (z / lens)                                        # how large the pillar stands, 1 at the end
        out.append({'c': c, 'yaw': yaw, 'pitch': pit, 'lens': lens, 'shift': sh, 'cam': [k, 0.71438 - s[0] / k, 0.64714 + s[1] / k]})
    return out


# ---------------------------------------------------------------- light
sl = bpy.data.lights.new('Sun', 'SUN'); sl.angle = math.radians(E('SUNSIZE', 7.0 if MODE == 'pass' else 2.2)); so = bpy.data.objects.new('Sun', sl); sc.collection.objects.link(so)
W = bpy.data.worlds.new('W'); sc.world = W; W.use_nodes = True; wn = W.node_tree; bg = wn.nodes['Background']
tc = wn.nodes.new('ShaderNodeTexCoord'); sp = wn.nodes.new('ShaderNodeSeparateXYZ'); cr = wn.nodes.new('ShaderNodeValToRGB'); wn.links.new(tc.outputs['Generated'], sp.inputs[0]); wn.links.new(sp.outputs[2], cr.inputs[0]); wn.links.new(cr.outputs[0], bg.inputs['Color'])


def world(kind, k=1.0):
    el = cr.color_ramp.elements
    while len(el) > 1: el.remove(el[-1])
    stops = {'clear': [(0.0, (0.30, 0.27, 0.23)), (0.005, (0.92, 0.86, 0.76)), (0.12, (0.74, 0.77, 0.78)), (0.40, (0.42, 0.56, 0.72)), (1.0, (0.20, 0.34, 0.56))],
             'cloud': [(0.0, (0.16, 0.16, 0.155)), (0.005, (0.46, 0.48, 0.49)), (0.30, (0.68, 0.71, 0.73)), (1.0, (1.0, 1.03, 1.05))]}.get(kind)
    if stops is None: bg.inputs['Strength'].default_value = 0.0; return
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
    for q, c in stops[1:]: e = el.new(q); e.color = (*c, 1)
    bg.inputs['Strength'].default_value = k


def sun_at(k):
    u = k / (NS - 1.0); th = math.radians(102.0 - 204.0 * u); el = math.radians(5.0 + 53.0 * math.sin(math.pi * u) ** 0.85); return th, el
def sun(k, s=1.0, col=(1, 1, 1)):
    if k is None: sl.energy = 0.0; return
    th, el = sun_at(k); d = Vector((math.sin(th) * math.cos(el), -math.cos(th) * math.cos(el), math.sin(el))); so.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sl.energy = 8.0 * s; sl.color = col
def light0():
    q = ST.light(T0); sun(q['k'], q['s'], [float(v) for v in q['sc']]); world('clear', float(q['a'])); return q


# ---------------------------------------------------------------- render
sc.render.engine = 'CYCLES'; c = sc.cycles
c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = MODE == 'pass'; c.adaptive_threshold = 0.02; c.seed = 3; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 0.6
sc.render.use_persistent_data = True; sc.render.film_transparent = True
im = sc.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGBA'; im.color_depth = '16'; im.exr_codec = 'ZIP'
def shot(name):
    t0 = time.time(); sc.render.filepath = os.path.join(OUT, name + '.tmp.exr'); bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, os.path.join(OUT, name + '.exr')); print('done', name, round(time.time() - t0, 1), 's'); sys.stdout.flush()


def px(x, y, z):
    v = world_to_camera_view(sc, cam, Vector((x, y, z)) * MM); return [round(float(v.x) * RW, 3), round(float(1 - v.y) * RH, 3)]
def quad(cx, half, y, z0, z1): return [px(cx - half, y, z1), px(cx + half, y, z1), px(cx + half, y, z0), px(cx - half, y, z0)]
def info():
    HI = 900.0                                                              # our pillar goes on above the picture
    return {'w': RW, 'h': RH, 'ZT': ZT, 'BH': BH,
        'pregi': {'web': quad(-SEP, 37.5, -20, BH, ZT), 'side': [px(-SEP + 37.5, -20, ZT), px(-SEP + 37.5, 20, ZT), px(-SEP + 37.5, 20, BH), px(-SEP + 37.5, -20, BH)],
                  'top': [px(-SEP - 125, 130, BH), px(-SEP + 125, 130, BH), px(-SEP + 125, -130, BH), px(-SEP - 125, -130, BH)], 'front': quad(-SEP, 125, -130, 0, BH),
                  'floor': [px(-SEP - 125, -130, 0), px(-SEP + 125, -130, 0), px(-SEP + 125, -330, 0), px(-SEP - 125, -330, 0)]},
        'zam': {'web': quad(SEP, 80, -30, BH, HI), 'side': [px(SEP + 80, -30, HI), px(SEP + 80, 30, HI), px(SEP + 80, 30, BH), px(SEP + 80, -30, BH)],
                'top': [px(SEP - 125, 130, BH), px(SEP + 125, 130, BH), px(SEP + 125, -130, BH), px(SEP - 125, -130, BH)], 'front': quad(SEP, 125, -130, 0, BH)},
        'slab': [px(-900, 880, 0), px(965, 880, 0)], 'cam': {'D': D, 'az': math.degrees(AZ), 'h': HC, 'fw': FW, 'hor': HOR, 'cx': CX}}


if MODE == 'still':
    n = int(ARG[1]); frame_size(n, n); light0(); place(C0, YAW0, PIT0, 58.0, 0.0); shot('w_' + KIND)
elif MODE == 'fly':
    n = int(ARG[0]); path = flight(n); json.dump([p['cam'] for p in path], open(os.path.join(OUT, 'fly%d.json' % n), 'w')); light0(); frame_size(FW_, FH_)
    for i in ([int(v) for v in ARG[1].split(',')] if len(ARG) > 1 and ARG[1] != 'all' else range(n)):
        if os.path.exists(os.path.join(OUT, 'f%03d.exr' % i)): continue
        p = path[i]; place(p['c'], p['yaw'], p['pitch'], p['lens'], p['shift']); shot('f%03d' % i)
elif MODE == 'guest':
    film_view(); light0(); shot('g_with')
    for ob in guest: ob.hide_render = True
    shot('g_without')
    for ob in guest: ob.hide_render = False
    for ob in sc.objects:
        if ob.type == 'MESH' and ob not in guest: ob.visible_camera = False
    shot('g_mask')
elif MODE == 'pass':
    film_view(); J = info(); json.dump(J, open(os.path.join(OUT, 'scene.json'), 'w'))
    xs = [q[0] for k in ('web', 'side') for q in J['pregi'][k]]; ys = [q[1] for k in ('web', 'side') for q in J['pregi'][k]]
    for name in ARG[0].split(','):
        if not name or os.path.exists(os.path.join(OUT, name + '.exr')): continue
        white = name[0] == 'W'; nm = name[1:] if white else name
        for ob, mat in pillars: ob.data.materials[0] = WHITE if white else mat
        for v in WETS: v.outputs[0].default_value = 1.0 if nm == 'OW' else 0.0
        if nm[0] == 'S': sun(float(nm[1:])); world(None)
        elif nm == 'A': sun(None); world('clear')
        elif nm in ('O', 'OW'): sun(None); world('cloud')
        r = sc.render; r.use_border = white; r.use_crop_to_border = False
        if white: r.border_min_x = max(0, (min(xs) - 6) / RW); r.border_max_x = min(1, (max(xs) + 6) / RW); r.border_min_y = max(0, 1 - (max(ys) + 14) / RH); r.border_max_y = min(1, 1 - (min(ys) - 6) / RH)
        shot(name)
