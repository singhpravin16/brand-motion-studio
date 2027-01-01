"""Cold drink Instagram ad, 4:5. Unbranded mango bottle in hard summer sun."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit.studio import *; from kit.props import *; from kit.finish import finish; from products import drink_bottle
Q = float(sys.argv[1]) if len(sys.argv) > 1 else 1
reset(1080, 1350, 260 if Q == 1 else 48, Q, world='#fff0d8', world_s=.42, view='Khronos PBR Neutral', exposure=-.3); random.seed(8)
bg = mat('bg', '#1d4a38', .85, bump=.35, bump_scale=6, bump_detail=10, color2='#1f5039', mix_scale=1.2)
v, f = [], []; prof = [(-5, 0), (1.6, 0)]+[(1.6+1.4*math.sin(a), 1.4-1.4*math.cos(a)) for a in [math.pi/2*i/16 for i in range(1, 17)]]+[(3, 9)]
for y, z in prof: v += [(-8, y, z), (8, y, z)]
mesh('cyc', v, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(prof)-1)], bg)
coral = mat('stone', '#8d7c66', .75, bump=.7, bump_scale=12, bump_detail=10, color2='#a89579', mix_scale=5); cream = mat('stone2', '#c9bda6', .7, bump=.6, bump_scale=14, bump_detail=10, color2='#b3a58b', mix_scale=6)
lathe('p1', fillet([(0, .34), (1.18, .34), (1.18, 0)], .05), coral); lathe('p2', fillet([(0, .6), (.72, .6), (.72, .34)], .04), cream, loc=(0, 0, 0))
Z = .6
drink_bottle.build({}, Z)
# mangoes: whole, and a hedgehog-cut half
mm = mango_mat(); mg = sphere('mango', .42, mm, seg=72, fn=mango_shape); mg.location = (-.84, .2, .34+.33); mg.rotation_euler = (math.radians(78), .2, math.radians(62))
copy(mg, (.98, .5, .34+.4), (math.radians(12), math.radians(-8), 2.6), .95); copy(mg, (1.42, -.62, .33), (math.radians(80), .1, math.radians(-50)), .98)
stem = mat('stem', '#5a3a1c', .8); lm = mat('leaf', '#2c7a2c', .35, color2='#43983a', coat=.3)
def leafat(loc, rot, s=1): l = leaf(.85, .24, lm); l.location = loc; l.rotation_euler = rot; l.scale = (s,)*3; return l
for loc, rot, s in (((.98, .5, 1.14), (.5, .2, 2.4), .8), ((.98, .5, 1.14), (.35, -.2, .9), .72), ((-.5, .55, .36), (.25, 0, .9), 1), ((-.95, -.55, .02), (.14, .1, 2.0), 1.0), ((1.7, -.15, .03), (.2, 0, -1.2), .9)): leafat(loc, rot, s)
tube('stm', [(.98, .5, 1.1), (1.0, .5, 1.2)], .016, stem)
# cut cheek: skin shell with diced flesh
def cheek(loc, rot, s):
    fl = mat('flesh', '#f79a08', .22, sss=.08, sss_r=(1, .6, .2), coat=.6, bump=.35, bump_scale=55, color2='#fbb020', mix_scale=14); parts = []
    parts.append(sphere('sk', .4, mm, seg=56, fn=lambda p: Vector((p.x*.78, p.y*1.1, min(p.z, 0)*.5))))
    n = 5
    for i in range(-n, n+1):
        for j in range(-n-1, n+2):
            x, y = i*.072, j*.072; q = (x/.3)**2+(y/.42)**2
            if q > .93: continue
            h = .15+.07*(1-q); parts.append(box('c', (.066, .066, h), fl, (x*1.05+random.uniform(-.004, .004), y*1.05+random.uniform(-.004, .004), h/2-.03+random.uniform(-.012, .012)), (-y*.75+random.uniform(-.05, .05), x*.75+random.uniform(-.05, .05), random.uniform(-.08, .08)), .009, 3))
    o = join(parts, 'cheek'); o.location = loc; o.rotation_euler = rot; o.scale = (s,)*3
cheek((.42, -1.12, .2), (math.radians(28), math.radians(-6), .5), 1.05)
# ice
ice = mat('ice', '#f4fbff', .04, trans=1, ior=1.31, clear_shadow=True, bump=.25, bump_scale=7)
for x, y, z, s, r in ((-.42, -1.24, .135, .27, .3), (-.80, -1.16, .12, .24, .9), (-.60, -1.17, .375, .22, .6), (-.35, -.52, .46, .2, .2), (.5, -.72, .44, .19, .8)): box('ice', (s,)*3, ice, (x, y, z), (.05, .04, r), .035, 5)
pud = mat('pud', '#fff6e0', 0, trans=1, ior=1.33, clear_shadow=True)
for i in range(26): x, y = random.uniform(-1.15, -.05), random.uniform(-1.5, -1.25); s = .012+.05*random.random()**3; sphere('pd', s, pud, (x, y, .004), 16, scale=(1, 1, .4))
# hard sun through leaves: gobo cards out of frame
sun((-4.2, -4.0, 6.2), (0, 0, .8), 3.1, '#fff0cf', 1.2)
for i in range(11):
    l = petal('gobo', 2.0, .34, lm, curl=.05, cup=.2, n=10, tip=.8); t = i/10; l.location = (-4.1+1.3*t, -1.3+.5*t, 5.1+.8*t); l.rotation_euler = (.5, .4, -2.6+2.6*t); l.visible_camera = False
area((1.6, 1.6, 2.6), (0, 0, 1.6), .5, 60, '#fff2d0', 2.6); area((-1.6, 1.6, 2.4), (-.3, 0, 1.2), .5, 60, '#fff2d0', 2.6); area((3.2, -2, 3), (0, 0, 1.4), 1.6, 70, '#ffd9a0'); area((1.7, .9, 2.3), (0, 0, 1.6), .5, 30, '#ffffff', 2.4); area((-1.8, -1.5, 2.2), (0, 0, 1.7), .35, 22, '#ffffff', 2.4); area((0, .95, 1.6), (0, 0, 1.5), .7, 22, '#ffcf70').visible_transmission = False
camera((0, -7.2, 1.95), (0, 0, 1.64), 54, 4, (0, -.4, 1.3))
if __name__ == '__main__':
    out = f'{ROOT}/out/mango'; render(out+'.png')
    print(finish(out+'.png', out+'.jpg', bloom=.1, thresh=.85, vignette=.1, text=[('April to June, on ice.', 'fraunces-600-normal.ttf', .047, .5, .088, '#fff0cf', 'm', 0)]))
