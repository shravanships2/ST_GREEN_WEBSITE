"""Surya Kavach: the shield. A gold rim, a face of solar cells behind glass and the sun set in its middle.
  python shield8.py <w> <h> <spp> <out dir> <first> <last> [step]      picture f of N turns it from -A to +A degrees"""
import sys, os, math, time
sys.path.insert(0, '/home/claude/work/render')
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
from lib import *
import lib, inspect
exec(inspect.getsource(lib.render).replace('def render(', 'def render2(').replace("sc.view_settings.view_transform = 'AgX'", "sc.view_settings.view_transform = os.environ.get('VT', 'Khronos PBR Neutral')").replace("sc.view_settings.look = look", "sc.view_settings.look = look if os.environ.get('VT') == 'AgX' else 'None'"))
w, h, spp, out, f0, f1 = [int(v) if i != 3 else v for i, v in enumerate(sys.argv[1:7])]; step = int(sys.argv[7]) if len(sys.argv) > 7 else 1
N, A = int(os.environ.get('N', 36)), float(os.environ.get('A', 24))
reset(); sc = bpy.context.scene

# ---- the outline (1 unit = 1 m): a gently peaked top, straight shoulders, sides that run into the point
def outline():
    p = []
    for t in np.linspace(0, 1, 40): p.append((1.0 * t, 1.17 - 0.17 * (1 - (1 - t) ** 2.0) * 1.0 + 0.0))       # from the peak to the shoulder
    for t in np.linspace(0, 1, 30)[1:]: p.append((1.0, 1.0 - 0.95 * t))
    for t in np.linspace(0, 1, 90)[1:]: a = t * math.pi / 2; p.append((1.0 * max(0.0, math.cos(a)) ** 0.92, 0.05 - 1.42 * math.sin(a) ** 1.06))
    r = p[:-1] + [(0.0, p[-1][1])]; l = [(-x, y) for x, y in reversed(p[1:-1])]
    return Polygon(r + l).buffer(-0.10, join_style=1, quad_segs=24).buffer(0.10, join_style=1, quad_segs=24)
BASE = outline(); K = 720


def ring(d):                                     # the outline drawn in by d, always K points, starting under the peak
    g = BASE.buffer(-d, join_style=1, quad_segs=24); g = max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g
    e = g.exterior; L = e.length
    pts = np.array([e.interpolate(L * i / 4000.0).coords[0] for i in range(4000)])
    top = np.argmax(pts[:, 1] - 10 * np.abs(pts[:, 0])); pts = np.roll(pts, -top, 0)
    if pts[60, 0] < pts[0, 0]: pts = np.roll(pts[::-1], 1, 0)
    q = np.vstack([pts, pts[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, s[-1], K, endpoint=False)
    return np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]


def loft(name, rings, mat, cap0=False, cap1=False, uv=None):
    v = []; f = []
    for (p, z) in rings: v += [(x, -z, y) for x, y in p]           # it stands up: y is up, the front looks to -Y
    n = len(rings)
    for a in range(n - 1):
        for i in range(K): j = (i + 1) % K; f.append((a * K + i, a * K + j, (a + 1) * K + j, (a + 1) * K + i))
    if cap0: f.append(tuple(range(K)))
    if cap1: f.append(tuple((n - 1) * K + i for i in range(K)))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if uv:
        l = me.uv_layers.new(name='UVMap')
        for lp in me.loops: c = me.vertices[lp.vertex_index].co; l.data[lp.index].uv = uv(c.x, c.z)
    for pl in me.polygons: pl.use_smooth = True
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob


# ---- what it is made of
gold = mat_metal('gold', (1.0, 0.57, 0.14), rough=0.20); gold.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0.35
goldm = mat_metal('goldm', (1.0, 0.58, 0.15), rough=0.32)
green = mat_plain('green', (0.010, 0.095, 0.020), rough=0.22, coat=1.0, spec=0.6)
back = mat_plain('back', (0.008, 0.06, 0.014), rough=0.4)


def cells(path, S=1800):
    im = Image.new('RGB', (S, int(S * 1.3)), (150, 162, 176)); d = ImageDraw.Draw(im); c = S / 6.0; rg = np.random.RandomState(4)
    for r in range(9):
        for k in range(7):
            x0, y0 = k * c - c / 2, r * c * 0.98 - c * 0.35; j = int(rg.randint(-2, 3)); g = c * 0.018
            d.rounded_rectangle([x0 + g, y0 + g, x0 + c - g, y0 + c * 0.98 - g], radius=c * 0.07, fill=(8 + j, 24 + j, 66 + 2 * j))
            for b in range(10): xb = x0 + c * (b + 0.5) / 10; d.line([xb, y0 + g, xb, y0 + c * 0.98 - g], fill=(96, 112, 142), width=max(1, int(S / 900)))
    im.save(path); return path


face = mat_image('face', cells('/home/claude/work/render/z8/shield_cells.png'), rough=0.26, coat=float(os.environ.get('COAT', 0.7)), spec=0.5); fp = face.node_tree.nodes['Principled BSDF']; fp.inputs['Coat IOR'].default_value = 1.45; fp.inputs['Coat Roughness'].default_value = 0.10

# ---- the parts, from the outside in
arc = lambda o0, o1, z0, dz, n=14: [(ring(o0 + (o1 - o0) * (0.5 - 0.5 * math.cos(math.pi * i / (n - 1)))), z0 + dz * max(0.0, math.sin(math.pi * i / (n - 1))) ** 0.62) for i in range(n)]
rim = [(ring(0.030), -0.24), (ring(0.008), -0.225), (ring(0.0), -0.19), (ring(0.0), 0.02)] + arc(0.0, 0.135, 0.02, 0.075)[1:] + [(ring(0.135), -0.05)]
loft('rim', rim, gold, cap0=True)
loft('groove', [(ring(0.130), -0.02), (ring(0.150), -0.012), (ring(0.158), 0.012), (ring(0.200), 0.030), (ring(0.214), 0.026), (ring(0.222), -0.02)], green)
loft('inner', [(ring(0.214), -0.02), (ring(0.214), 0.030)] + arc(0.214, 0.240, 0.030, 0.012, 8)[1:] + [(ring(0.240), -0.02)], gold)
p0 = ring(0.236); cen = p0.mean(0); cen[1] = 0.02
dome = lambda s: 0.012 + 0.105 * (1 - s ** 2.2)
loft('face', [(cen + (p0 - cen) * s, dome(s)) for s in np.linspace(1, 0.004, 44)], face, uv=lambda x, y: ((x + 0.9) / 1.8, (y + 1.24) / 2.34))
zc = dome(0) - 0.012


def disc(name, prof, mat, seg=160):                # a turned part round the middle of the face: (radius, height)
    v = [(cen[0] + r * math.cos(2 * math.pi * i / seg), -z, cen[1] + r * math.sin(2 * math.pi * i / seg)) for r, z in prof for i in range(seg)]
    f = [(a * seg + i, a * seg + (i + 1) % seg, (a + 1) * seg + (i + 1) % seg, (a + 1) * seg + i) for a in range(len(prof) - 1) for i in range(seg)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob


R = 0.335
sun = mat_metal('sunball', (1.0, 0.50, 0.05), rough=0.20); q = sun.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1.0, 0.42, 0.02, 1); q.inputs['Emission Strength'].default_value = float(os.environ.get('EMI', 0.7)); q.inputs['Coat Weight'].default_value = 1.0
disc('sun', [(R * math.sin(a), zc - 0.05 + R * 0.62 * math.cos(a)) for a in np.linspace(0.004, math.pi / 2, 48)], sun)
disc('sunring', [(R + 0.052 + 0.020 * math.cos(a), zc - 0.004 + 0.026 * math.sin(a)) for a in np.linspace(-0.4, math.pi + 0.4, 18)], gold)
for i in range(12):                                # its rays: gold wedges, raised a little
    a = 2 * math.pi * i / 12 + math.pi / 12 * 0; r0, r1 = R + 0.112, R + (0.330 if i % 2 == 0 else 0.255)
    n = 22; v, f = [], []; ca, sa = math.cos(a), math.sin(a)
    prof = [(math.cos(t), max(0.0, math.sin(t)) ** 0.8) for t in np.linspace(0, math.pi, 13)]
    for k in range(n):
        u = k / (n - 1.0); r = r0 + (r1 - r0) * u; wd = 0.047 * (1 - 0.88 * u) * min(1.0, (u / 0.10) ** 0.5 if u < 0.10 else 1.0) * min(1.0, ((1 - u) / 0.05) ** 0.5 if u > 0.95 else 1.0) + 1e-4; hz = 0.026 * (0.45 + 0.55 * wd / 0.047)
        zb = dome(min(1.0, r / 0.93)) + 0.003
        for (sx, sz) in prof: v.append((cen[0] + ca * r - sa * sx * wd, -(zb + sz * hz), cen[1] + sa * r + ca * sx * wd))
    m = len(prof)
    for k in range(n - 1):
        for j in range(m - 1): f.append((k * m + j, k * m + j + 1, (k + 1) * m + j + 1, (k + 1) * m + j))
    me = bpy.data.meshes.new('ray'); me.from_pydata(v, [], f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    me.materials.append(gold); ob = bpy.data.objects.new('ray', me); sc.collection.objects.link(ob)

piv = bpy.data.objects.new('piv', None); sc.collection.objects.link(piv)
for ob in list(sc.collection.objects):
    if ob is not piv: ob.parent = piv

# ---- light: a bright room with a warm window on the left and a cool one on the right
world(os.environ.get('HDRI', 'studio.exr'), strength=float(os.environ.get('WS', 0.75)), rot=float(os.environ.get('ROT', 40)))
area_light('key', (-3000, -3400, 2600), (0, 0, 0), 3200, 300, (1.0, 0.92, 0.80)); area_light('side', (3800, -900, 700), (0, 0, 0), 2000, 210, (0.90, 0.96, 1.0)); area_light('left', (-3800, 300, 200), (0, 0, 0), 2200, 260, (1.0, 0.84, 0.58)); area_light('top', (300, 900, 3600), (0, 0, 300), 2200, 260, (1.0, 0.90, 0.72))
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 85; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; D = 6.75; cam.location = (0, -D, 0.42); cam.rotation_euler = (Vector((0, 0, -0.115)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
os.makedirs(out, exist_ok=True)
for f in range(f0, f1 + 1, step):
    p = '%s/%03d.png' % (out, f)
    if os.path.exists(p) and not os.environ.get('AGAIN'): continue
    a = -A + 2 * A * f / (N - 1.0); piv.rotation_euler = (math.radians(-3.0), 0, math.radians(a)); t0 = time.time()
    render2(p, w, h, spp, look=os.environ.get('LOOK', 'AgX - Punchy'), exposure=float(os.environ.get('EXPO', 0.0))); print('done shield', f, round(time.time() - t0, 1), 's', flush=True)
