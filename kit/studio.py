"""Library of Untold Stories - Brand Motion & Advertising Studio: reusable render kit.
Original code. Runs on Blender's Python module (pip install bpy==4.5.18), Cycles CPU.
"""
import bpy, math, random, os, sys
from mathutils import Vector, Matrix, noise
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAU = math.tau

def hexc(h, a=1.0):
    """sRGB hex -> linear RGBA."""
    h = h.lstrip('#'); v = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in v) + (a,)

# ---------- scene ----------
def reset(w, h, samples=200, scale=1.0, look='AgX - Medium High Contrast', exposure=0.0, view='AgX', world='#000000', world_s=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; r = s.render
    r.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = samples; c.adaptive_threshold = .015
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 14; c.transmission_bounces = 12; c.transparent_max_bounces = 16; c.glossy_bounces = 6; c.diffuse_bounces = 4
    c.sample_clamp_indirect = 6; c.blur_glossy = .5
    r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = int(100*scale)
    s.view_settings.view_transform = view; s.view_settings.look = look if view == 'AgX' else 'None'; s.view_settings.exposure = exposure
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True
    b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = hexc(world); b.inputs[1].default_value = world_s
    return s

def render(path):
    r = bpy.context.scene.render
    r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'; r.filepath = path
    bpy.ops.render.render(write_still=True)

def camera(loc, target, lens=50, fstop=None, focus=None, shift_y=0):
    cd = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', cd); link(o)
    o.location = loc; look(o, target); cd.lens = lens; cd.shift_y = shift_y; cd.sensor_fit = 'AUTO'
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = (Vector(focus or target)-Vector(loc)).length
    bpy.context.scene.camera = o; return o

def link(o): bpy.context.scene.collection.objects.link(o); return o
def look(o, t): o.rotation_euler = (Vector(t)-Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()

# ---------- lights ----------
def area(loc, target, size, power, color='#ffffff', size_y=None, cam=False, spread=180):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.color = hexc(color)[:3]; l.size = size; l.spread = math.radians(spread)
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    o = link(bpy.data.objects.new('a', l)); o.location = loc; look(o, target); o.visible_camera = cam; return o
def point(loc, power, color='#ffffff', r=.05):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.color = hexc(color)[:3]; l.shadow_soft_size = r
    o = link(bpy.data.objects.new('p', l)); o.location = loc; o.visible_camera = False; return o
def sun(rot_from, target, power, color='#ffffff', angle=1.0):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = power; l.color = hexc(color)[:3]; l.angle = math.radians(angle)
    o = link(bpy.data.objects.new('s', l)); o.location = rot_from; look(o, target); return o

# ---------- materials ----------
def mat(name, color='#888888', rough=.5, metal=0, trans=0, ior=1.5, emit=None, emit_s=0, sss=0, sss_r=(1, .4, .2), coat=0, sheen=0,
        bump=0, bump_scale=40, bump_detail=4, color2=None, mix_scale=5, clear_shadow=False, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = hexc(color); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    I['Transmission Weight'].default_value = trans; I['IOR'].default_value = ior; I['Coat Weight'].default_value = coat
    I['Coat Roughness'].default_value = .06; I['Sheen Weight'].default_value = sheen; I['Specular IOR Level'].default_value = spec
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = sss_r; I['Subsurface Scale'].default_value = .08
    if emit: I['Emission Color'].default_value = hexc(emit); I['Emission Strength'].default_value = emit_s
    N, L = nt.nodes.new, nt.links.new
    if bump or color2:
        tc = N('ShaderNodeTexCoord')
        if bump:
            n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bump_scale; n.inputs['Detail'].default_value = bump_detail
            bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
            L(tc.outputs['Object'], n.inputs['Vector']); L(n.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], I['Normal'])
        if color2:
            n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = mix_scale; n2.inputs['Detail'].default_value = 5
            rp = N('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .35; rp.color_ramp.elements[1].position = .65
            rp.color_ramp.elements[0].color = hexc(color); rp.color_ramp.elements[1].color = hexc(color2)
            L(tc.outputs['Object'], n2.inputs['Vector']); L(n2.outputs['Fac'], rp.inputs[0]); L(rp.outputs[0], I['Base Color'])
    if clear_shadow:  # glass that lets light through without caustic noise
        lp = N('ShaderNodeLightPath'); t = N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = hexc(color)
        mx = N('ShaderNodeMixShader'); L(lp.outputs['Is Shadow Ray'], mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(t.outputs[0], mx.inputs[2])
        L(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m

def glow(name, color, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = hexc(color); e.inputs[1].default_value = s
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m

def gradient(name, stops, axis='Z', lo=0, hi=1, emit=0, rough=.8):
    """Vertical/horizontal colour ramp in object space. stops=[(pos,hex)...]"""
    m = mat(name, rough=rough); nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; I = nt.nodes['Principled BSDF'].inputs
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); mr = N('ShaderNodeMapRange'); rp = N('ShaderNodeValToRGB')
    mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi
    L(tc.outputs['Object'], sp.inputs[0]); L(sp.outputs[axis], mr.inputs[0]); L(mr.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], hexc(stops[0][1]); e[1].position, e[1].color = stops[-1][0], hexc(stops[-1][1])
    for p, c in stops[1:-1]: e.new(p).color = hexc(c)
    L(rp.outputs[0], I['Base Color'])
    if emit: L(rp.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = emit
    return m

# ---------- geometry ----------
def mesh(name, v, f, m=None, smooth=True, sub=0, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.validate(); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = rot; o.scale = (scale,)*3 if isinstance(scale, (int, float)) else scale
    if m: me.materials.append(m)
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o
def copy(o, loc, rot=(0, 0, 0), scale=1):
    c = link(bpy.data.objects.new(o.name, o.data)); c.location = loc; c.rotation_euler = rot; c.scale = (scale,)*3 if isinstance(scale, (int, float)) else scale
    for md in o.modifiers:
        if md.type == 'SUBSURF': n = c.modifiers.new('s', 'SUBSURF'); n.levels = n.render_levels = md.levels
    return c

def loft(name, sections, m=None, seg=96, closed=(True, True), **k):
    """Stack of superellipse rings: (z, rx, ry, n). n=2 round, n=6 rounded box. The core shape for bottles, jars, caps."""
    v, f = [], []
    for z, rx, ry, n in sections:
        for i in range(seg):
            a = TAU*i/seg; c, s = math.cos(a), math.sin(a)
            r = (abs(c)**n+abs(s)**n)**(-1/n); v.append((rx*r*c, ry*r*s, z))
    for j in range(len(sections)-1):
        for i in range(seg): a, b = j*seg+i, j*seg+(i+1) % seg; f.append((a, b, b+seg, a+seg))
    if closed[0]: f.append(tuple(reversed(range(seg))))
    if closed[1]: q = (len(sections)-1)*seg; f.append(tuple(range(q, q+seg)))
    return mesh(name, v, f, m, **k)
def lathe(name, prof, m=None, seg=96, closed=(False, False), **k):
    """prof=[(r,z)...]"""
    return loft(name, [(z, max(r, 1e-4), max(r, 1e-4), 2) for r, z in prof], m, seg, closed, **k)
def fillet(pts, r=.05, n=5):
    """Round the inner corners of a 2D polyline."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        A, B, C = Vector(a), Vector(b), Vector(c); d1, d2 = (A-B), (C-B); q = min(r, d1.length*.49, d2.length*.49)
        p, s = B+d1.normalized()*q, B+d2.normalized()*q
        out += [tuple((1-t)**2*p+2*t*(1-t)*B+t*t*s) for t in [i/n for i in range(n+1)]]
    return out+[pts[-1]]
def box(name, size, m=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.02, seg=4):
    x, y, z = [s/2 for s in size]
    v = [(a*x, b*y, c*z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, loc=loc, rot=rot)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg
    return o
def sphere(name, r, m=None, loc=(0, 0, 0), seg=48, fn=None, **k):
    """UV sphere; fn(Vector unit)->Vector lets you sculpt it (fruit, sweets, droplets)."""
    v, f = [], []; R = seg//2
    for j in range(R+1):
        t = math.pi*j/R
        for i in range(seg):
            p = Vector((math.sin(t)*math.cos(TAU*i/seg), math.sin(t)*math.sin(TAU*i/seg), -math.cos(t))); v.append(tuple((fn(p) if fn else p)*r))
    for j in range(R):
        for i in range(seg): a, b = j*seg+i, j*seg+(i+1) % seg; f.append((a, b, b+seg, a+seg))
    return mesh(name, v, f, m, loc=loc, **k)
def plane(name, sx, sy, m=None, loc=(0, 0, 0), rot=(0, 0, 0), nx=1, ny=1, fn=None):
    v = []; f = []
    for j in range(ny+1):
        for i in range(nx+1):
            x, y = (i/nx-.5)*sx, (j/ny-.5)*sy; v.append((x, y, fn(x, y) if fn else 0))
    for j in range(ny):
        for i in range(nx): a = j*(nx+1)+i; f.append((a, a+1, a+nx+2, a+nx+1))
    return mesh(name, v, f, m, loc=loc, rot=rot)
def cutout(name, pts, m, depth=.03, loc=(0, 0, 0), rot=(math.pi/2, 0, 0), bevel=.004, holes=()):
    """Paper-craft layer: 2D outline -> thin card standing up. The base of the studio's 2.5D look."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth/2; cu.bevel_depth = bevel; cu.bevel_resolution = 1
    for P in (pts, *holes):
        s = cu.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u = True
        for q, (x, y) in zip(s.points, P): q.co = (x, y, 0, 1)
    cu.materials.append(m); o = link(bpy.data.objects.new(name, cu)); o.location = loc; o.rotation_euler = rot; return o
def tube(name, pts, r, m, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4
    s = cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u = cyclic
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    cu.materials.append(m); return link(bpy.data.objects.new(name, cu))
def join(objs, name='j'):
    """Bake modifiers/transforms and merge, so a prop can be instanced with copy()."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); v, f, mi, ms = [], [], [], []
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); b = len(v); M = o.matrix_world.copy()
        v += [tuple(M @ p.co) for p in me.vertices]
        idx = []
        for mm in o.data.materials:
            if mm not in ms: ms.append(mm)
            idx.append(ms.index(mm))
        for p in me.polygons: f.append(tuple(b+i for i in p.vertices)); mi.append(idx[p.material_index] if idx else 0)
        e.to_mesh_clear()
    for o in objs: bpy.data.objects.remove(o)
    n = mesh(name, v, f)
    for mm in ms: n.data.materials.append(mm)
    n.data.polygons.foreach_set('material_index', mi[:len(n.data.polygons)]); return n
def fbm(x, y=0, z=0, o=4): return noise.fractal(Vector((x, y, z)), 1.0, 2.0, o)
def petal(name, L, W, m, curl=.3, cup=.15, n=6, tip=.6, ruffle=0):
    """Single curved petal/leaf growing along +Y."""
    v, f = [], []
    for j in range(n+1):
        t = j/n; w = W*math.sin(math.pi*min(1, t**tip*.93+.05)); 
        for i in range(5):
            u = i/2-1; v.append((u*w/2, L*t, curl*L*t*t+cup*w*u*u+ruffle*math.sin(i*3+j*2)*t))
    for j in range(n):
        for i in range(4): a = j*5+i; f.append((a, a+1, a+6, a+5))
    return mesh(name, v, f, m, sub=1)

def flame_mat(name='flame', h=.27):
    """Oil-lamp flame: blue-ish transparent base, white-gold heart, orange tip, soft edges."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; inv = N('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
    pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.3
    rp = N('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].color = hexc('#ff5a10'); e[1].color = hexc('#ffe2a0'); e.new(.45).color = hexc('#ff9a30')
    em = N('ShaderNodeEmission'); em.inputs[1].default_value = 5; t = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); o = N('ShaderNodeOutputMaterial')
    L(lw.outputs['Facing'], inv.inputs[1]); L(inv.outputs[0], pw.inputs[0]); L(pw.outputs[0], rp.inputs[0]); L(rp.outputs[0], em.inputs[0])
    L(pw.outputs[0], mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m

def wrap_image(o, m, path, z0, z1, front=.5, span=1.0):
    """Wrap a flat label image around a lathed object. front=.5 puts the image centre facing camera (-Y)."""
    me = o.data; uv = me.uv_layers.new(name='label')
    for p in me.polygons:
        us = []
        for li in p.loop_indices:
            x, y, z = me.vertices[me.loops[li].vertex_index].co; us.append([(math.atan2(x, -y)/TAU/span+front), (z-z0)/(z1-z0)])
        if max(u for u, _ in us)-min(u for u, _ in us) > .5/span: us = [[u+1/span if u < front else u, v] for u, v in us]
        for li, t in zip(p.loop_indices, us): uv.data[li].uv = t
    nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(path)); t.extension = 'EXTEND' if span >= 1 else 'CLIP'
    u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'label'; nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
