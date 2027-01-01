"""Luxury watch macro still, 16:9. Original, unbranded automatic-style watch on dark slate."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit.studio import *; from kit.finish import finish
Q = float(sys.argv[1]) if len(sys.argv) > 1 else 1
reset(1920, 1080, 260 if Q == 1 else 48, Q, world='#10161c', world_s=.6, look='AgX - High Contrast', exposure=.2); random.seed(3)
pol = mat('pol', '#d9d6d0', .07, 1); bru = mat('bru', '#b9b6b0', .3, 1, bump=.1, bump_scale=300); rose = mat('rose', '#e0a67c', .09, 1); rosb = mat('rosb', '#d99d72', .26, 1)
bru.node_tree.nodes['Principled BSDF'].inputs['Anisotropic'].default_value = .7
parts = []; A = parts.append
def rod(pts, r, m): A(tube('r', pts, r, m))
def ringp(prof, m, seg=192, **k): o = lathe('ring', prof, m, seg, **k); A(o); return o
# case, bezel, chapter ring (unit: case radius 1)
ringp(fillet([(.0, -.16), (.82, -.16), (.98, -.1), (1.0, .0), (1.0, .1), (.965, .16), (.9, .165)], .03), bru)
ringp(fillet([(.97, .15), (.965, .2), (.9, .262), (.83, .268), (.815, .2), (.80, .12)], .018, 6), rose)
ringp([(.815, .2), (.77, .135), (.765, .10)], mat('reh', '#0b1c2c', .3, .6))
# sunburst dial: radial brushing via bump on angle
dial = mat('dial', '#0d3350', .3, .85); nt = dial.node_tree; N, L = nt.nodes.new, nt.links.new
tc = N('ShaderNodeTexCoord'); g = N('ShaderNodeTexGradient'); g.gradient_type = 'RADIAL'; n = N('ShaderNodeTexNoise'); n.noise_dimensions = '1D'; n.inputs['Scale'].default_value = 260; n.inputs['Detail'].default_value = 3
bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .22; bp.inputs['Distance'].default_value = .01
L(tc.outputs['Object'], g.inputs[0]); L(g.outputs['Fac'], n.inputs['W']); L(n.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
DZ = .1; d_ = lathe('dial', [(.0001, DZ), (.4, DZ), (.775, DZ)], dial, 256)
lume = mat('lume', '#f2efdf', .5); blk = mat('blk', '#0a1118', .4)
def pol_(r, a): return r*math.sin(a), r*math.cos(a)   # a clockwise from 12
for i in range(60):
    a = TAU*i/60; x, y = pol_(.742, a); box('mt', (.006 if i % 5 else .012, .034, .004), lume, (x, y, DZ+.002), (0, 0, -a), 0)
for i in range(12):
    if i in (3, 6): continue
    a = TAU*i/12
    for off in ((-.022, .022) if i == 0 else (0,)):
        x, y = pol_(.6, a); x += off*math.cos(a); y -= off*math.sin(a)
        box('ix', (.034, .2 if i % 3 else .22, .03), rose, (x, y, DZ+.017), (0, 0, -a), .009, 2); box('il', (.010, .15, .004), lume, (x, y, DZ+.0335), (0, 0, -a), 0)
# date window at three, sub-seconds at six
box('dw', (.15, .11, .012), rose, (.60, 0, DZ+.006), bevel=.006); box('di', (.125, .086, .004), lume, (.60, 0, DZ+.0115), bevel=0)
def txt(s, size, loc, m, rot=0):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .0008; c.font = bpy.data.fonts.load(f'{ROOT}/fonts/poppins-500-normal.ttf'); c.materials.append(m); o = link(bpy.data.objects.new('t', c)); o.location = loc; o.rotation_euler = (0, 0, rot); return o
txt('8', .085, (.60, .001, DZ+.0145), blk); txt('AUTOMATIC', .036, (0, .30, DZ+.002), lume)
lathe('sub', [(.0, DZ+.0012), (.175, DZ+.0012)], mat('subd', '#082338', .35, .8), 96, loc=(0, -.33, 0)); lathe('subr', fillet([(.172, DZ), (.172, DZ+.008), (.184, DZ+.008), (.184, DZ)], .003), rose, 128, loc=(0, -.33, 0))
for i in range(12): x, y = pol_(.15, TAU*i/12); box('st', (.005, .026, .002), lume, (x, y-.33, DZ+.003), (0, 0, -TAU*i/12), 0)
# hands at ten past ten: faceted dauphine
def hand(Lh, w, a, z, m, tail=.1, c=(0, 0)):
    v = [(0, -tail, 0), (-w, 0, 0), (0, Lh, 0), (w, 0, 0), (0, 0, w*.42), (0, Lh*.98, .002), (0, -tail*.95, .002)]
    o = mesh('hand', v, [(1, 4, 5, 2), (4, 3, 2, 5), (0, 6, 4, 1), (6, 0, 3, 4)], m, smooth=False, loc=(c[0], c[1], z), rot=(0, 0, -a)); return o
hand(.42, .042, TAU*(10+9/60)/12, DZ+.05, rose); hand(.645, .034, TAU*9/60, DZ+.068, rose)
hand(.135, .009, TAU*.62, DZ+.012, rose, .04, (0, -.33)); lathe('hubs', [(.0, DZ+.02), (.014, DZ+.02), (.014, DZ)], rose, 32, loc=(0, -.33, 0))
lathe('hub', fillet([(.0, DZ+.1), (.036, DZ+.1), (.036, DZ+.04)], .01), rose, 48)
# sapphire crystal
cr = mat('cr', '#ffffff', 0, trans=1, ior=1.5, clear_shadow=True, spec=.25)
for nn in cr.node_tree.nodes:
    if nn.type == 'BSDF_PRINCIPLED': nn.inputs['IOR'].default_value = 1.18   # anti-reflective coating look
xtal = lathe('crystal', [(.0001, .305), (.3, .303), (.6, .296), (.79, .285), (.815, .262), (.81, .24), (.6, .258), (.3, .266), (.0001, .268)], cr, 192)
# crown with coin edge
v, f, seg = [], [], 240
for k, (r, z) in enumerate([(.0, .17), (.085, .17), (.1, .155), (.1, .02), (.085, .0), (0, 0)]):
    for i in range(seg): a = TAU*i/seg; q = r*(1-(.06*(math.cos(a*30) > 0) if 1 < k < 4 else 0)); v.append((max(q, 1e-4)*math.cos(a), max(q, 1e-4)*math.sin(a), z))
for j in range(5):
    for i in range(seg): a, b = j*seg+i, j*seg+(i+1) % seg; f.append((a, b, b+seg, a+seg))
mesh('crown', v, f, rose, smooth=False, loc=(1.015, 0, .01), rot=(0, math.pi/2, 0))
# lugs: curved, bevelled, polished flank
for sx in (-1, 1):
    for sy in (-1, 1):
        prof = [(0, .13), (.16, .125), (.34, .05), (.46, -.09), (.47, -.17), (.40, -.19), (.26, -.1), (.0, -.14)]
        o = cutout('lug', [(x, z) for x, z in prof], bru if 0 else pol, .17, (sx*.60, sy*.80, 0), (math.pi/2, 0, math.pi/2 if sy > 0 else -math.pi/2), .018)
# leather strap with padding, edge stitching, following a curve around a stand
lea = mat('lea', '#4a2413', .42, bump=.55, bump_scale=34, bump_detail=8, color2='#33170b', mix_scale=6, coat=.12); thd = mat('thd', '#d8b98a', .8)
def strap(sy):
    path = []; x, z, ang = .93, -.02, -.25
    for i in range(61): path.append((x, z, ang)); ang -= .021*(1 if i > 3 else .2); ang = max(ang, -1.5); x += .034*math.cos(ang); z += .034*math.sin(ang)
    v, f = [], []; M = 24
    for i, (y, z_, an) in enumerate(path):
        w = .49-.085*i/60; nx, nz = -math.sin(an), math.cos(an)
        for j in range(M):
            a = TAU*j/M; c, s_ = math.cos(a), math.sin(a); r = (abs(c)**5+abs(s_)**5)**(-1/5); u = r*c; h = r*s_*.05
            if s_ > 0: h += .035*max(0, 1-(abs(u)/.72)**4)
            v.append((u*w, sy*(y+nx*h), z_+nz*h))
    for i in range(60):
        for j in range(M): a, b = i*M+j, i*M+(j+1) % M; f.append((a, b, b+M, a+M) if sy > 0 else (a, a+M, b+M, b))
    f += [tuple(range(M)) if sy < 0 else tuple(reversed(range(M)))]; mesh('strap', v, f, lea)
    for side in (-1, 1):
        for i in range(2, 56, 1):
            y, z_, an = path[i]; y2, z2, _ = path[i+1]; w = .49-.085*i/60; nx, nz = -math.sin(an), math.cos(an); h = .054
            p = [Vector((side*w*.87, sy*(y+(y2-y)*t+nx*(h+b)), z_+(z2-z_)*t+nz*(h+b))) for t, b in ((.05, -.008), (.2, .004), (.6, .005), (.75, -.008))]; tube('sti', [tuple(q) for q in p], .0062, thd)
strap(1); strap(-1)
# tilt the whole watch as one, rest it on a slate wedge
E_ = bpy.data.objects.new('rig', None); link(E_)
for o in list(bpy.data.objects):
    if o is not E_ and o.parent is None: o.parent = E_
E_.rotation_euler = (math.radians(40), math.radians(-7), math.radians(17)); E_.location = (.28, 0, 1.18)
slate = mat('slate', '#101315', .5, bump=.9, bump_scale=3.2, bump_detail=10, color2='#1a1e21', mix_scale=2.5)
def rough(x, y): return .09*fbm(x*.55, y*.55, 2)+.03*fbm(x*2.2, y*2.2, 5)
plane('slate', 22, 18, slate, (0, 3, -.02), nx=380, ny=320, fn=rough)
random.seed(12)
for i in range(9):   # broken stones around and behind
    x = random.choice((-1, 1))*random.uniform(1.7, 4.2); y = random.uniform(.4, 3.5); r = random.uniform(.35, .95); sd = random.random()*50
    sphere('rock', r, slate, (x, y, r*.25), 90, lambda p, sd=sd: p*(1+.35*fbm(p.x*1.1+sd, p.y*1.1, p.z*1.1)+.06*fbm(p.x*6+sd, p.y*6, p.z*6)), scale=(1.25, 1, .72))
sphere('prop', .8, slate, (.28, .5, .2), 90, lambda p: p*(1+.25*fbm(p.x+3, p.y, p.z)), scale=(1.1, 1, .85))
# water beads on the slate
dm = mat('drop', '#ffffff', 0, trans=1, ior=1.33, clear_shadow=True)
for i in range(140):
    x, y = random.uniform(-2.8, 3.0), random.uniform(-2.2, .2); s = .008+.03*random.random()**4; sphere('bd', s, dm, (x, y, rough(x, y-3)-.018), 14, scale=(1, 1, .6))
plane('back', 40, 20, gradient('back', [(0, '#1a2a33'), (.35, '#15242d'), (1, '#05090c')], 'Y', -8, 8, emit=.35), (0, 9, 4), (math.pi/2, 0, 0))
# studio lighting: big soft overhead gradient, warm rim, cool kicker
T = (.28, 0, 1.2)
area((-1.9, .2, 5.6), (-.9, 0, 1.2), 3.4, 420, '#eaf3ff', 3.4); area((2.6, .8, 5.4), T, .8, 150, '#ffe2c0', 2.6); area((3.9, .6, 2.6), T, .6, 240, '#ffc48c', 2.6); area((-4.0, -1.0, 1.6), T, .6, 160, '#a9d4ff', 2.6); area((.6, -4.6, 4.4), T, 2.4, 190, '#fff3e2', 1.2)
area((0, 5, 2.2), (0, 2, .5), 3, 90, '#ffb070', .7)
# keep softbox shapes off the crystal, like a polarised product shot; the side strips still trace its edge
col = bpy.data.collections.new('nocrystal')
for ob in bpy.data.objects:
    if ob.type in ('MESH', 'CURVE', 'FONT') and ob is not xtal: col.objects.link(ob)
for l_ in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.size > .7]: l_.light_linking.receiver_collection = col
camera((.1, -6.5, 2.75), (.16, 0, 1.12), 62, 4.0, (.28, -.15, 1.35))
if __name__ == '__main__':
    out = f'{ROOT}/out/watch'; render(out+'.png'); print(finish(out+'.png', out+'.jpg', bloom=.2, vignette=.3))
