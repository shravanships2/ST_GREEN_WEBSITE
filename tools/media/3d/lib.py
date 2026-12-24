"""Small helpers for building the ST Green plant in Blender, true to size (all inputs in mm)."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix

MM = 0.001
HDRI_DIR = os.path.join(bpy.utils.system_resource('DATAFILES'), 'studiolights', 'world')


def reset():
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights,
                 bpy.data.cameras, bpy.data.curves, bpy.data.worlds):
        for b in list(coll):
            coll.remove(b)


def unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def new_obj(name, verts, faces, mat=None, uvs=None, fix=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(float(c) * MM for c in v) for v in verts], [], faces)
    if fix:
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
    if uvs is not None:
        uv = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                uv.data[li].uv = uvs[vi]
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    return ob


def box(name, lo, hi, mat, O=(0, 0, 0), ex=(1, 0, 0), ey=(0, 1, 0), ez=(0, 0, 1)):
    O = np.array(O, float); ex = unit(ex); ey = unit(ey); ez = unit(ez)
    vs = []
    for z in (lo[2], hi[2]):
        for (x, y) in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])):
            vs.append(O + ex * x + ey * y + ez * z)
    fs = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return new_obj(name, vs, fs, mat)


def prism(name, poly, L, O, ex, eu, ev, mat):
    """Polygon poly [(u, v)] in the plane (eu, ev) at O, extruded L along ex."""
    O = np.array(O, float); ex = unit(ex); eu = unit(eu); ev = unit(ev)
    n = len(poly)
    v0 = [O + eu * p[0] + ev * p[1] for p in poly]
    v1 = [q + ex * L for q in v0]
    faces = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    faces.append(list(range(n - 1, -1, -1))); faces.append(list(range(n, 2 * n)))
    return new_obj(name, v0 + v1, faces, mat)


def fillet(pts, r, seg=4):
    """Round the inner corners of an open polyline with centre-line radius r."""
    out = [tuple(pts[0])]
    for i in range(1, len(pts) - 1):
        P = np.array(pts[i], float); A = np.array(pts[i - 1], float); B = np.array(pts[i + 1], float)
        v1 = A - P; l1 = np.linalg.norm(v1); v1 /= l1
        v2 = B - P; l2 = np.linalg.norm(v2); v2 /= l2
        ang = math.acos(max(-1.0, min(1.0, float(np.dot(v1, v2)))))
        if ang > math.pi - 1e-3:
            out.append(tuple(P)); continue
        d = min(r / math.tan(ang / 2), l1 * 0.45, l2 * 0.45)
        rr = d * math.tan(ang / 2)
        T1 = P + v1 * d; T2 = P + v2 * d
        bis = unit(v1 + v2)
        C = P + bis * (rr / math.sin(ang / 2))
        a1 = math.atan2(T1[1] - C[1], T1[0] - C[0]); a2 = math.atan2(T2[1] - C[1], T2[0] - C[0])
        da = a2 - a1
        while da > math.pi: da -= 2 * math.pi
        while da < -math.pi: da += 2 * math.pi
        for k in range(seg + 1):
            a = a1 + da * k / seg
            out.append((C[0] + rr * math.cos(a), C[1] + rr * math.sin(a)))
    out.append(tuple(pts[-1]))
    return out


def ribbon(pts, t):
    """Closed outline of a sheet of thickness t whose centre line is the open polyline pts."""
    P = [np.array(p, float) for p in pts]
    n = len(P)
    left, right = [], []
    for i in range(n):
        if i == 0: d = unit(P[1] - P[0]); nrm = np.array([-d[1], d[0]]); k = 1.0
        elif i == n - 1: d = unit(P[-1] - P[-2]); nrm = np.array([-d[1], d[0]]); k = 1.0
        else:
            d1 = unit(P[i] - P[i - 1]); d2 = unit(P[i + 1] - P[i])
            n1 = np.array([-d1[1], d1[0]]); n2 = np.array([-d2[1], d2[0]])
            nrm = unit(n1 + n2); k = 1.0 / max(0.3, float(np.dot(nrm, n1)))
        left.append(tuple(P[i] + nrm * t / 2 * k)); right.append(tuple(P[i] - nrm * t / 2 * k))
    return left + right[::-1]


def sec_c(D, B, t, lip=0):
    """C channel, web along u from -D/2 to D/2 at v = 0 (outer face), flanges to +v. Lipped when lip > 0."""
    h = t / 2
    pts = [(-D / 2 + h, B - h), (-D / 2 + h, h), (D / 2 - h, h), (D / 2 - h, B - h)]
    if lip:
        pts = [(-D / 2 + lip, B - h)] + pts + [(D / 2 - lip, B - h)]
    return ribbon(fillet(pts, 2 * t), t)


def sec_hat(H=70, A=40, Bf=56, F=20, lip=6, t=0.9):
    """Hat (omega) section, feet on v = 0, top at v = H, centred on u = 0, lips turned up."""
    h = t / 2
    pts = [(-(Bf / 2 + F) + h, lip), (-(Bf / 2 + F) + h, h), (-Bf / 2, h), (-A / 2, H - h), (A / 2, H - h), (Bf / 2, h),
           (Bf / 2 + F - h, h), (Bf / 2 + F - h, lip)]
    return ribbon(fillet(pts, 2.2 * t, 3), t)


def sec_angle(a=32, t=3):
    h = t / 2
    return ribbon(fillet([(a, h), (h, h), (h, a)], 1.6 * t, 3), t)


def cyl(name, p0, axis, L, r, mat, seg=24, cap=True):
    p0 = np.array(p0, float); ax = unit(axis)
    ref = np.array([0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.array([1.0, 0, 0])
    eu = unit(np.cross(ax, ref)); ev = np.cross(ax, eu)
    poly = [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    return prism(name, poly, L, p0, ax, eu, ev, mat)


def bolt(name, p, axis, mat, d=10, head=6.4, washer=True, nut_side=None, grip=0):
    """Hex head (and washer) sitting on the surface at p, head pointing along axis."""
    af = {8: 13, 10: 16, 12: 19}[d]
    obs = []
    ax = unit(axis); p = np.array(p, float)
    z = 0.0
    if washer:
        obs.append(cyl(name + '_w', p, ax, 1.8, d * 1.05, mat, 20)); z = 1.8
    obs.append(cyl(name + '_h', p + ax * z, ax, head, af / math.sqrt(3), mat, 6))
    if nut_side is not None:  # nut and washer on the far side, grip mm away
        q = p - ax * grip
        obs.append(cyl(name + '_nw', q - ax * 1.8, ax, 1.8, d * 1.05, mat, 20))
        obs.append(cyl(name + '_n', q - ax * (1.8 + d * 0.8), ax, d * 0.8, af / math.sqrt(3), mat, 6))
        obs.append(cyl(name + '_s', q - ax * (1.8 + d * 0.8 + 4), ax, 4, d / 2, mat, 14))
    return obs


# ---------------------------------------------------------------- materials
def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes.get('Principled BSDF')


def mat_metal(name, col, rough=0.4, spangle=0.0, scale=60.0, bump=0.0):
    m, nt, p = _nodes(name)
    p.inputs['Metallic'].default_value = 1.0
    p.inputs['Roughness'].default_value = rough
    p.inputs['Base Color'].default_value = (*col, 1)
    if spangle > 0:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = scale
        ramp = nt.nodes.new('ShaderNodeMapRange')
        ramp.inputs['From Min'].default_value = 0.0; ramp.inputs['From Max'].default_value = 1.0
        ramp.inputs['To Min'].default_value = 1.0 - spangle; ramp.inputs['To Max'].default_value = 1.0 + spangle * 0.4
        mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs['Fac'].default_value = 1.0
        mix.inputs['Color1'].default_value = (*col, 1)
        nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
        nt.links.new(vor.outputs['Color'], ramp.inputs['Value'])
        nt.links.new(ramp.outputs['Result'], mix.inputs['Color2'])
        nt.links.new(mix.outputs['Color'], p.inputs['Base Color'])
        rr = nt.nodes.new('ShaderNodeMapRange')
        rr.inputs['To Min'].default_value = rough - 0.08; rr.inputs['To Max'].default_value = rough + 0.08
        nt.links.new(vor.outputs['Distance'], rr.inputs['Value'])
        nt.links.new(rr.outputs['Result'], p.inputs['Roughness'])
    if bump > 0:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0; nz.inputs['Detail'].default_value = 3.0
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.0002
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m


def mat_plain(name, col, rough=0.6, metallic=0.0, coat=0.0, spec=0.5):
    m, nt, p = _nodes(name)
    p.inputs['Base Color'].default_value = (*col, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Specular IOR Level'].default_value = spec
    return m


def mat_concrete(name, col, scale=45.0, contrast=0.16, bump=0.5, pebbles=0.0):
    m, nt, p = _nodes(name)
    p.inputs['Roughness'].default_value = 0.92
    p.inputs['Specular IOR Level'].default_value = 0.25
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 8.0; nz.inputs['Roughness'].default_value = 0.62
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = 1.0 - contrast; mr.inputs['To Max'].default_value = 1.0 + contrast
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs['Fac'].default_value = 1.0
    mix.inputs['Color1'].default_value = (*col, 1)
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mix.inputs['Color2'])
    last = mix.outputs['Color']
    if pebbles > 0:   # aggregate showing in a cut face
        vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 95.0
        vor.inputs['Randomness'].default_value = 1.0
        cr = nt.nodes.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position = 0.18; cr.color_ramp.elements[0].color = (0.50, 0.47, 0.42, 1)
        cr.color_ramp.elements[1].position = 0.32; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
        hue = nt.nodes.new('ShaderNodeMixRGB'); hue.blend_type = 'MULTIPLY'; hue.inputs['Fac'].default_value = pebbles
        nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
        nt.links.new(vor.outputs['Distance'], cr.inputs['Fac'])
        nt.links.new(last, hue.inputs['Color1']); nt.links.new(cr.outputs['Color'], hue.inputs['Color2'])
        last = hue.outputs['Color']
    nt.links.new(last, p.inputs['Base Color'])
    if bump > 0:
        n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale * 9; n2.inputs['Detail'].default_value = 6.0
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.0015
        nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
        nt.links.new(n2.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m


def mat_image(name, path, rough=0.1, coat=1.0, spec=0.5, metallic=0.0, strength=1.0):
    m, nt, p = _nodes(name)
    img = bpy.data.images.load(path)
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Cubic'
    nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Coat Roughness'].default_value = 0.03
    p.inputs['Coat IOR'].default_value = 1.33
    p.inputs['Specular IOR Level'].default_value = spec
    p.inputs['Metallic'].default_value = metallic
    return m


# ---------------------------------------------------------------- world, camera, render
def world(hdri='courtyard.exr', strength=1.0, rot=0.0, sun=None):
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(os.path.join(HDRI_DIR, hdri))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    if sun:
        az, el, power, ang = sun
        ld = bpy.data.lights.new('Sun', 'SUN'); ld.energy = power; ld.angle = math.radians(ang)
        lo = bpy.data.objects.new('Sun', ld); bpy.context.scene.collection.objects.link(lo)
        d = Vector((math.cos(math.radians(el)) * math.sin(math.radians(az)),
                    math.cos(math.radians(el)) * math.cos(math.radians(az)), math.sin(math.radians(el))))
        lo.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return w


def world_sky(az=212.0, el=52.0, strength=0.14, sun_size=2.2, sun_intensity=1.0, aerosol=1.0, ground=(0.36, 0.34, 0.31)):
    """Daylight: the sky with its sun (az: where the sun stands, 180 = in front of the table, 270 = to its left)."""
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    sky = nt.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True; sky.sun_size = math.radians(sun_size); sky.sun_intensity = sun_intensity
    sky.sun_elevation = math.radians(el); sky.sun_rotation = math.radians(az)
    sky.aerosol_density = aerosol
    # below the horizon: a soft ground colour, so undersides are lit as on a real roof
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.06; mr.inputs['From Max'].default_value = 0.0
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs['Color1'].default_value = (ground[0] * 6, ground[1] * 6, ground[2] * 6, 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mix.inputs['Fac'])
    desat = nt.nodes.new('ShaderNodeMixRGB'); desat.inputs['Fac'].default_value = float(os.environ.get('SKY_WHITE', 0.42))
    desat.inputs['Color2'].default_value = (3.2, 3.2, 3.2, 1)
    nt.links.new(sky.outputs['Color'], desat.inputs['Color1'])
    nt.links.new(desat.outputs['Color'], mix.inputs['Color2'])
    nt.links.new(mix.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return w


def area_light(name, loc, target, size, power, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size * MM; ld.color = color
    lo = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(lo)
    lo.location = Vector(loc) * MM
    lo.rotation_euler = (Vector(target) * MM - lo.location).to_track_quat('-Z', 'Y').to_euler()
    return lo


def catcher(z, size=60000):
    ob = box('catcher', (-size, -size, z - 1), (size, size, z), None)
    ob.is_shadow_catcher = True
    return ob


def camera(az, el, lens, pts, margin=0.06, aspect=1.0, roll=0.0, shift=(0, 0), dirv=None, clip=(0.01, 500)):
    """Perspective camera looking from azimuth az (deg, 0 = from -Y towards +Y, 90 = from -X) and elevation el,
    placed so that all pts (mm) fit the frame with the given margin."""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new('Cam'); cd.lens = lens; cd.sensor_width = 36
    cd.clip_start, cd.clip_end = clip
    co = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(co); sc.camera = co
    P = [Vector(p) * MM for p in pts]
    c = sum(P, Vector()) / len(P)
    a = math.radians(az); e = math.radians(el)
    d = Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))   # from target to camera
    if dirv is not None:
        d = Vector(dirv).normalized()
    co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    R = co.matrix_world.to_3x3()
    right = R @ Vector((1, 0, 0)); up = R @ Vector((0, 1, 0))
    if aspect >= 1.0:
        tanx = 18.0 / lens; tany = tanx / aspect
    else:
        tany = 18.0 / lens; tanx = tany * aspect
    dist = 10.0
    for _ in range(40):
        cam = c + d * dist
        xs, ys = [], []
        for p in P:
            v = p - cam; depth = -v.dot(d)
            xs.append(v.dot(right) / depth / tanx); ys.append(v.dot(up) / depth / tany)
        cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
        ext = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
        c = c + right * (cx * tanx * dist) + up * (cy * tany * dist)
        dist *= ext / (1.0 - margin)
    co.location = c + d * dist
    cd.shift_x, cd.shift_y = shift
    bpy.context.view_layer.update()
    return co


def project(co, p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(bpy.context.scene, co, Vector(p) * MM)
    return [round(float(v.x), 5), round(float(1 - v.y), 5)]


def render(path, w, h, samples=32, look='AgX - Medium High Contrast', exposure=0.0, denoise=True):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.015
    c.use_denoising = denoise
    if denoise:
        c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 6; c.transparent_max_bounces = 8
    c.caustics_reflective = False; c.caustics_refractive = False
    sc.render.film_transparent = True
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '8'; sc.render.image_settings.compression = 30
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = look
    except Exception as ex: print('look', ex)
    sc.view_settings.exposure = exposure
    sc.render.filepath = path
    sc.render.threads_mode = 'AUTO'
    bpy.ops.render.render(write_still=True)


def boolean(ob, cutters, op='DIFFERENCE'):
    """Apply boolean cutters to ob and remove them."""
    bpy.context.view_layer.update()
    for i, c in enumerate(cutters):
        md = ob.modifiers.new('b%d' % i, 'BOOLEAN'); md.operation = op; md.object = c; md.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    for m in old.materials:
        if m.name not in [x.name for x in me.materials if x]: me.materials.append(m)
    for c in cutters:
        bpy.data.objects.remove(c, do_unlink=True)
    return ob


def rounded_rect(w, h, r, seg=6):
    pts = []
    for (cx, cy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def tube_uv(name, p0, axis, L, r, mat, seg=40, urep=1.0):
    """Cylinder side with UVs: u along the length, v around."""
    p0 = np.array(p0, float); ax = unit(axis)
    ref = np.array([0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.array([1.0, 0, 0])
    eu = unit(np.cross(ax, ref)); ev = np.cross(ax, eu)
    vs, uvs, fs = [], [], []
    for k in range(seg + 1):
        a = 2 * math.pi * k / seg
        o = eu * (r * math.cos(a)) + ev * (r * math.sin(a))
        vs.append(p0 + o); uvs.append((0.0, k / seg))
        vs.append(p0 + o + ax * L); uvs.append((urep, k / seg))
    for k in range(seg):
        fs.append([2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1])
    return new_obj(name, vs, fs, mat, uvs=uvs, fix=False)


def strand(name, pts, r, mat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r * MM; cu.bevel_resolution = 2
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0] * MM, p[1] * MM, p[2] * MM, 1.0)
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(mat)
    return ob
