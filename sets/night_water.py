"""The studio's signature set: product on a wet stone in dark water, glowing sun behind.
Any product is scaled to a standard size and centred, so the lighting and camera moves always fit."""
from kit.studio import *
import numpy as np
H, MAXW = 2.12, 2.3           # standard product size in set units
PAL = dict(deep='#04141c', shade='#0a2a33', mid='#123b44', haze='#4a5046', edge='#c97a40', glow='#f59a4c', core='#ffc27a', water='#04141a', warm='#ffb25c', rim='#bfe6ee')

def bounds(objs):
    bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in objs if o.type in ('MESH', 'CURVE', 'FONT') and o.location.z > -40 for c in o.bound_box]
    return [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]

class NightWater:
    def __init__(s, builder, pc, palette, mesh=(900, 800)):
        c = {**PAL, **palette}; before = set(bpy.data.objects); info = builder(pc); objs = [o for o in bpy.data.objects if o not in before]
        lo, hi = bounds(objs); k = min(H/(hi[2]-lo[2]), MAXW/max(1e-6, hi[0]-lo[0]), MAXW/max(1e-6, hi[1]-lo[1]))
        rig = link(bpy.data.objects.new('product', None))
        for o in objs:
            if o.parent is None: o.parent = rig
        rig.scale = (k,)*3; rig.location = (-k*(lo[0]+hi[0])/2, -k*(lo[1]+hi[1])/2, -k*lo[2]); s.rig = rig; s.top = k*(hi[2]-lo[2])
        hw, hd = k*(hi[0]-lo[0])/2, k*(hi[1]-lo[1])/2; s.front = -hd
        s.detail = info['detail_at']*s.top if 'detail_at' in info else k*(info['detail_z']-lo[2]); s.label = info['label_at']*s.top if 'label_at' in info else k*(info['label_z']-lo[2])
        # wet stone, sized to the product
        sx, sy = hw+.15, hd+.12; n = 3
        loft('stone', [(-.35, sx+.15, sy+.14, n), (-.06, sx+.07, sy+.07, n), (-.02, sx+.05, sy+.05, n), (-.005, sx+.03, sy+.03, n), (0, sx, sy, n)], mat('stone', '#16211f', .35, bump=.6, bump_scale=9), 96)
        s.drop = (min(.5, hw*.8), -(sy+.52)); s.rf = max(.3, hw*.5)
        # water
        wm = mat('water', c['water'], .035, spec=.9); wm.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.6
        s.water = plane('water', 16, 14, wm, (0, 3, -.045), nx=mesh[0], ny=mesh[1]); me = s.water.data
        s.co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', s.co); s.co = s.co.reshape(-1, 3); s.X, s.Y = s.co[:, 0].copy(), s.co[:, 1].copy()+3
        s.ball = sphere('fall', .034, mat('drop', '#ffffff', 0, trans=1, ior=1.33, clear_shadow=True), (0, 0, -9), 32); s.set_water(1.9)
        # sun
        m = bpy.data.materials.new('sun'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
        tc, mp, g, rp, s.sun, o = [N('ShaderNode'+t) for t in ('TexCoord', 'Mapping', 'TexGradient', 'ValToRGB', 'Emission', 'OutputMaterial')]
        g.gradient_type = 'SPHERICAL'; mp.inputs['Scale'].default_value = (.145,)*3
        for a, b in ((tc.outputs['Object'], mp.inputs[0]), (mp.outputs[0], g.inputs[0]), (g.outputs[0], rp.inputs[0]), (rp.outputs[0], s.sun.inputs[0]), (s.sun.outputs[0], o.inputs[0])): L(a, b)
        e = rp.color_ramp.elements; e[0].color = hexc(c['deep']); e[1].position = 1; e[1].color = hexc(c['core'])
        for p, k_ in ((.3, 'shade'), (.5, 'mid'), (.66, 'haze'), (.76, 'edge'), (.84, 'glow')): e.new(p).color = hexc(c[k_])
        s.sun.inputs[1].default_value = 1.15; s.wall = plane('wall', 40, 24, m, (0, 7.5, 1.75), (math.pi/2, 0, 0))
        # lights
        fr = [area((0, -7.5, 4.6), (0, 0, .8), 2.6, 130, '#ffe9cc'), area((0, -1.5, 4.2), (0, 0, .9), 1.6, 70, '#ffe9cf'),
              area((-.8, -4.5, 1.6), (0, 0, 1), .9, 26, '#fff0dd', .9), area((1.1, -3.6, .1), (0, -.3, .75), 1.1, 24, '#ffdca6')]
        s.L = area((-3.2, .3, 1.5), (0, 0, 1), .5, 130, c['rim'], 3.4); s.R = area((3.0, -.5, 1.6), (0, 0, 1), .35, 85, '#ffe1b8', 3.2); s.l0 = tuple(s.L.location)
        bk = area((.3, 2.6, .9), (0, 0, .7), 1.3, 110, c['warm']); bk.visible_transmission = False; bk.visible_glossy = False
        # front softboxes light metal, paper and stone but never glass, so the glass stays clean
        col = bpy.data.collections.new('lit'); lit = info['lit']
        for ob in bpy.data.objects:
            if ob.type in ('MESH', 'CURVE', 'FONT') and (ob.name.split('.')[0] == 'stone' or (ob in objs and (lit == 'all' or ob.name.split('.')[0] in lit))): col.objects.link(ob)
        for f in fr: f.light_linking.receiver_collection = col
        s.cam = camera((0, -7.4, 1.3), (0, 0, 1.06), 52, 2.6, (0, s.front, .8)); r = bpy.context.scene.render; s.zoom = 1.22 if r.resolution_y > r.resolution_x*1.5 else 1.1 if r.resolution_y >= r.resolution_x else 1

    def set_water(s, T, drop_t=None):
        X, Y = s.X, s.Y; r = np.hypot(X, Y); z = .017*np.sin(r*15-T*5.2)*np.exp(-r*.62)*np.clip((r-s.rf)*2, 0, 1)
        z += .0035*np.sin(X*3.1+Y*1.7+T*1.3)+.003*np.sin(-X*1.9+Y*4.3+T*1.7)+.002*np.sin(X*7.3+Y*5.1-T*2.3)
        if drop_t is not None and drop_t > 0:
            d = np.hypot(X-s.drop[0], Y-s.drop[1]); f = .85*drop_t; env = np.exp(-((d-f*.6)/(.05+.24*drop_t))**2)*np.clip((f+.06-d)*18, 0, 1)
            z += .05*np.exp(-drop_t*1.5)*env*np.sin(46*(d-f))/(1+2.2*d); z += .10*np.exp(-drop_t*7)*np.sin(drop_t*17)*np.exp(-(d/.055)**2)
        s.co[:, 2] = z; s.water.data.vertices.foreach_set('co', s.co.ravel()); s.water.data.update()
        s.ball.location = (0, 0, -9)
        if drop_t is not None and drop_t < 0: s.ball.location = (*s.drop, -.045+.784*drop_t*drop_t); s.ball.scale = (1, 1, 1.12)

    def aim(s, loc, tgt, lens, fs, foc):
        c = s.cam; c.location = loc; look(c, tgt); c.data.lens = lens*s.zoom; c.data.dof.aperture_fstop = fs; c.data.dof.focus_distance = (Vector(foc)-Vector(loc)).length

    def hero(s): s.set_water(1.9); s.aim((0, -7.4, 1.3), (0, 0, 1.06), 52, 2.6, (0, s.front, .8))

    # ---- the signature three-shot film, 24 fps
    SHOTS = (60, 64, 126); FPS = 24; HIT = .8
    def film(s, fr):
        ease = lambda t: t*t*(3-2*t); mix = lambda a, b, t: tuple(x+(y-x)*t for x, y in zip(a, b)); A, B, C = s.SHOTS
        s.wall.location.z = 1.75; s.sun.inputs[1].default_value = 1.15; s.L.location = s.l0; dz = s.detail-1.75; lz = s.label-.72; dy = s.front+.34
        if fr < A:                       # 1: close on the detail, light sweeps across
            t = fr/(A-1); s.set_water(fr/s.FPS); s.aim(mix((-1.25, -2.75+dy, 1.62+dz), (-.35, -2.95+dy, 1.98+dz), ease(t)), mix((-.02, 0, 1.62+dz), (.02, 0, 1.72+dz), t), 62, 2.2, (0, s.front*.75, s.detail))
            a = -2.5+2.3*t; s.L.location = (3*math.sin(a), -3*math.cos(a), 2.2); s.wall.location.z = .9; s.sun.inputs[1].default_value = .35+.45*t; look(s.L, (0, 0, s.detail-.15))
        elif fr < A+B:                   # 2: a drop falls, rings cross the reflection
            k = fr-A; t = k/(B-1); s.set_water(k/s.FPS, k/s.FPS-s.HIT); look(s.L, (0, 0, 1)); s.wall.location.z = 1.2
            s.aim(mix((1.0, -3.7+dy, .74), (.7, -3.55+dy, .84), t), mix((.2, -.4+dy, .27+lz*.5), (.14, -.4+dy, .33+lz*.5), t), 46, 3.2, (.2, s.front-.2, .3))
        else:                            # 3: the sun rises, the camera eases back to the hero frame
            k = fr-A-B; t = min(1, k/(C-22)); q = 1-(1-t)**2.6; s.set_water(k/s.FPS+1.9); look(s.L, (0, 0, 1))
            s.aim(mix((-.55, -5.0, .62), (0, -7.4, 1.3), q), mix((0, 0, .98), (0, 0, 1.06), q), 52, 2.6, (0, s.front, .8)); s.wall.location.z = -2.6+4.35*q; s.sun.inputs[1].default_value = .45+.7*q
