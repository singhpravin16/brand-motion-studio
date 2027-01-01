"""Reusable Indian-market props: diya, marigold, laddoo, mango, ice, droplets, paper trees..."""
from kit.studio import *
def marigold(c1='#ff9a12', c2='#ffc21a', r=.1):
    """Ruffled pompom head as one instanceable mesh."""
    ms = [mat('mg1', c1, .6, sss=.3, sss_r=(1, .35, .05)), mat('mg2', c2, .6, sss=.3, sss_r=(1, .5, .05))]
    ps = []
    for ring in range(8):
        t = ring/7; n = int(26-16*t)
        for i in range(n):
            p = petal('p', .62+.1*random.random(), .36, ms[(ring+i) % 2], curl=.3, cup=.5, n=5, tip=1.5, ruffle=.05)
            tilt = -.25+1.55*t+random.uniform(-.12, .12); a = TAU*(i+ring*.5)/n+random.uniform(-.08, .08)
            p.matrix_world = Matrix.Translation((0, 0, .12+.28*t)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Scale(1-.25*t, 4); ps.append(p)
    o = join(ps, 'marigold'); o.data.transform(Matrix.Scale(r*1.5, 4)); return o
def diya(clay, ghee, flame, wick, lit=6):
    """Clay lamp with pinched spout. Returns joined object; add point light separately."""
    prof = fillet([(0, 0), (.16, 0), (.3, .14), (.315, .2), (.285, .2), (.2, .1), (0, .07)], .03, 4); seg = 64; v, f = [], []
    for r, z in prof:
        for i in range(seg):
            a = TAU*i/seg; k = max(0, math.cos(a))**10*(z/.2)**2; q = max(0, math.cos(a+math.pi/2)) * 0
            rr = r*(1+.38*k); v.append((rr*math.sin(a), -rr*math.cos(a), z+.025*k))
    for j in range(len(prof)-1):
        for i in range(seg): a, b = j*seg+i, j*seg+(i+1) % seg; f.append((a, b, b+seg, a+seg))
    b = mesh('d', v, f, clay); g = lathe('g', [(.001, .165), (.262, .165)], ghee)
    w = tube('w', [(0, -.1, .17), (0, -.25, .19), (0, -.33, .215), (0, -.345, .25)], .014, wick)
    def fl(p): t = (p.z+1)/2; k = (1-t)**.55*t**.35*1.55; return Vector((p.x/max(1e-5, math.hypot(p.x, p.y))*k*.3 if abs(p.z) < .9999 else 0, p.y/max(1e-5, math.hypot(p.x, p.y))*k*.3 if abs(p.z) < .9999 else 0, t*1.75))
    fo = sphere('f', .15, flame, (0, -.345, .235), 32, fl)
    return join([b, g, w, fo], 'diya')
def laddoo(r=.1):
    m = mat('ladd', '#f2930f', .42, color2='#ffb52b', mix_scale=30, sss=.35, sss_r=(1, .4, .1), coat=.25)
    bits = [sphere('l', r*.93, m, seg=24)]; n = 420
    for i in range(n):
        z = 1-2*(i+.5)/n; a = i*2.39996; q = math.sqrt(1-z*z)
        bits.append(sphere('b', r*random.uniform(.085, .115), m, (r*.94*q*math.cos(a), r*.94*q*math.sin(a), r*.94*z), 8))
    return join(bits, 'laddoo')
def mango_shape(p):
    x, y, z = p; s = 1-.16*z; x = x*s*.86+.16*(z*z)*(1 if z > 0 else .55)-.06; return Vector((x, y*s*.74, z*1.14))
def mango_mat(name='mango'):
    m = mat(name, rough=.42, coat=.25, sss=.03, sss_r=(1, .6, .2), bump=.12, bump_scale=90); nt = m.node_tree; N, L = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 3
    sp = N('ShaderNodeSeparateXYZ'); ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .38; rp = N('ShaderNodeValToRGB')
    L(tc.outputs['Object'], n.inputs[0]); L(tc.outputs['Object'], sp.inputs[0]); L(sp.outputs['Z'], ad.inputs[0]); L(n.outputs['Fac'], ad.inputs[2]); L(ad.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements; e[0].position = .1; e[0].color = hexc('#c9a016'); e[1].position = .95; e[1].color = hexc('#a83a12')
    e.new(.5).color = hexc('#e8a50c'); e.new(.72).color = hexc('#dd8a10')
    vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 38; lt = N('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .13
    mc = N('ShaderNodeMixRGB'); mc.inputs[2].default_value = hexc('#f3c65c'); fa = N('ShaderNodeMath'); fa.operation = 'MULTIPLY'; fa.inputs[1].default_value = .55
    L(tc.outputs['Object'], vo.inputs['Vector']); L(vo.outputs['Distance'], lt.inputs[0]); L(lt.outputs[0], fa.inputs[0]); L(fa.outputs[0], mc.inputs[0]); L(rp.outputs[0], mc.inputs[1])
    L(mc.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); return m
def leaf(L=.9, W=.26, m=None):
    return petal('leaf', L, W, m or mat('leaf', '#2f7a2a', .35, color2='#3f9434', coat=.3), curl=-.25, cup=.9, n=12, tip=.8)
def droplets(pos_fn, n, m, lo=.006, hi=.022):
    """Condensation: pos_fn(rand u, rand v)->(point, normal)."""
    base = sphere('drop', 1, m, seg=16); base.location = (0, 0, -50)
    for i in range(n):
        p, nr = pos_fn(random.random(), random.random()); s = lo+(hi-lo)*random.random()**4
        c = copy(base, p, scale=(s, s*random.uniform(1, 1.25), s*.55)); q = Vector(nr).to_track_quat('Z', 'Y'); c.rotation_euler = q.to_euler()
    return base
