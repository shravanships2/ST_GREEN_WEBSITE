"""Two flat pieces of steel, straight from the front, for the steel test: Pre-GI and JSW Magsure ZAM, from the film's own close-up maps.
  python plate7.py <pregi|zam> <w> <h> <spp> <out.png>"""
import sys, os, math, time
sys.path.insert(0, '/home/claude/work/render')
import bpy
from lib import *
who, w, h, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
E = lambda k, d: float(os.environ.get(k, d)); Z = '/home/claude/work/render/z4/mm_%s_clean_' % who
reset(); sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
m = bpy.data.materials.new('steel'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
def img(s, data):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(Z + s + '.png'); t.interpolation = 'Cubic'; t.extension = 'MIRROR'
    if data: t.image.colorspace_settings.name = 'Non-Color'
    return t
c, o, n = img('col', False), img('orm', True), img('nrm', True); nt.links.new(c.outputs[0], p.inputs['Base Color'])
so = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs[0], so.inputs[0]); nt.links.new(so.outputs[0], p.inputs['Metallic'])
ro = nt.nodes.new('ShaderNodeMath'); ro.operation = 'ADD'; ro.inputs[1].default_value = E('ROUGH', 0.0); nt.links.new(so.outputs[1], ro.inputs[0]); nt.links.new(ro.outputs[0], p.inputs['Roughness'])
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = E('NRM', 1.0); nt.links.new(n.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], p.inputs['Normal'])
S = 32.0; pl = new_obj('plate', [(-S, 0, -S), (S, 0, -S), (S, 0, S), (-S, 0, S)], [[0, 1, 2, 3]], m, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], fix=False)
# daylight all round, one large soft window high on the left and a dark floor: the steel shows its grain and a slow change of light from top to bottom
world('courtyard.exr' if os.path.exists(os.path.join(HDRI_DIR, 'courtyard.exr')) else os.listdir(HDRI_DIR)[0], strength=E('ENV', 0.55), rot=E('ROT', 200))
area_light('win', (-150, -260, 230), (0, 0, 6), 260, E('WIN', 1.5), (1.0, 0.98, 0.95)); area_light('fill', (190, -240, -40), (0, 0, 0), 200, E('FILL', 0.28), (0.92, 0.96, 1.0))
hw = S * 0.985 * w / h; co = camera(0, 0, 120, [(-hw, 0, -S * 0.985), (hw, 0, -S * 0.985), (-hw, 0, S * 0.985), (hw, 0, S * 0.985)], margin=0.0, aspect=w / h, dirv=(0.0, -1.0, 0.0), clip=(0.01, 5))
t0 = time.time(); render(out, w, h, spp, exposure=E('EXPO', 0.0)); print('done plate', who, round(time.time() - t0, 1), 's')
