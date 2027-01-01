"""Festival campaign Reel still, 9:16. Diyas, marigolds, sweets box, jharokha arch. Headline sits inside the Reels safe area."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit.studio import *; from kit.props import *; from kit.finish import finish
Q = float(sys.argv[1]) if len(sys.argv) > 1 else 1
reset(1080, 1920, 260 if Q == 1 else 48, Q, world='#1c1030', world_s=.35); random.seed(11)
wallm = mat('wall', '#5a1236', .75, bump=.25, bump_scale=14, color2='#6d1840', mix_scale=2)
plaster = mat('plaster', '#8c2148', .6, bump=.15, bump_scale=18); gold = mat('gold', '#e0a548', .25, 1, bump=.1, bump_scale=60)
floor = mat('floor', '#1d0d14', .16, bump=.06, bump_scale=5, color2='#33131f', mix_scale=2.2, coat=.3)
plane('floor', 14, 10, floor, (0, 1, 0))
# scalloped (multifoil) arch cut through two wall layers
def arch(w, spring, rise, lobes=7, d=.07):
    P = [(-w, .0), (-w, spring)]; N = lobes*14
    for i in range(N+1):
        a = math.pi*(1-i/N); k = 1-d*abs(math.sin(lobes*a*1.0))/1; pt = 1+.16*math.exp(-((a-math.pi/2)/.16)**2)
        P.append((w*k*math.cos(a), spring+rise*k*pt*math.sin(a)))
    return P+[(w, spring), (w, 0)]
def wall(w, sp, ri, y, m, d, trim):
    A = arch(w, sp, ri); out = [(-5, -.5), (5, -.5), (5, 8), (-5, 8)]
    hole = [(x, max(z, -.4) if z else -.4) for x, z in A]; cutout('w', out, m, d, (0, y, 0), holes=[hole], bevel=.02)
    tube('t', [(x, y-d/2-.02, z) for x, z in A], trim, gold)
wall(1.42, 2.15, 1.3, 1.5, plaster, .25, .03); wall(1.17, 2.05, 1.08, 2.0, wallm, .25, .022)
# night beyond the arch
plane('sky', 16, 12, gradient('sky', [(0, '#ff8a4a'), (.22, '#a83a6a'), (.5, '#35205f'), (1, '#0e0d33')], 'Y', -5.2, .2, emit=.55), (0, 9, 4.2), (math.pi/2, 0, 0))
for i in range(90):   # distant town lights
    sphere('b', random.uniform(.02, .045), glow('tl', random.choice(['#ffb347', '#ffd27a', '#ff7a3a', '#ff5a4a']), random.uniform(3, 14)), (random.uniform(-3, 3), 8.5, random.gauss(-.35, .28)), 10)
for i in range(23):   # string-light bokeh
    k = i % 23; x = -2.6+5.2*k/22; z = (2.9 if i < 23 else 2.15)-.5*(1-(x/2.6)**2)+random.uniform(-.04, .04)
    sphere('b', .03, glow('b', random.choice(['#ffb347', '#ffc25a', '#ff8a3a']), 9), (x, 5.2+(i > 22)*.7, z), 12)
# marigold garlands on the arch
mg = marigold(); mg.location = (0, 0, -9); mg2 = marigold('#e8540c', '#ff7d12'); mg2.location = (1, 0, -9)
def toran(pts, r=.72):
    for i, (x, y, z) in enumerate(pts): copy(mg if (i//3) % 2 else mg2, (x, y, z), (math.pi/2+random.uniform(-.5, .5), random.uniform(-.5, .5), random.random()*6), r*random.uniform(.9, 1.1))
for s in (-1, 1):
    toran([(s*(1.36-.02*math.sin(i)), 1.28, 2.2-i*.108) for i in range(19)], 1.0)
    toran([(s*1.33*(1-t), 1.26, 2.33+.98*t-.62*math.sin(math.pi*t)*.9) for t in [i/21 for i in range(22)]], 1.0)
toran([(0, 1.22, 3.3-i*.1) for i in range(5)], 1.05)
# scattered petals instead of graphic shapes; polished stone floor carries the reflections
# gift box of sweets, lid leaning behind
card = mat('card', '#0e6b6a', .5, bump=.05, bump_scale=200); inner = mat('inner', '#f4dfb8', .7)
BX = (0, .2, 0); w, d, h = 1.3, .9, .2
box('base', (w, d, .03), card, (0, .2, .025), bevel=.008)
for sx, sy, lx, ly in ((0, -1, w, .035), (0, 1, w, .035), (-1, 0, .035, d), (1, 0, .035, d)): box('side', (lx, ly, h), card, (sx*w/2, .2+sy*d/2, h/2+.01), bevel=.008)
tube('edge', [(-w/2, .2-d/2, h+.012), (w/2, .2-d/2, h+.012), (w/2, .2+d/2, h+.012), (-w/2, .2+d/2, h+.012)], .012, gold, True)
box('tray', (w-.05, d-.05, .02), inner, (0, .2, .06), bevel=0)
for x in (-.215, .215): box('div', (.012, d-.05, .15), inner, (x, .2, .13), bevel=0)
lad = laddoo(.1); lad.location = (0, 0, -9)
for i in range(2):
    for j in range(4): copy(lad, (-.53+i*.205, -.12+j*.205, .165), (random.random()*6, random.random()*6, 0)); copy(lad, (.33+i*.205, -.12+j*.205, .165), (random.random()*6, random.random()*6, 0))
barfi = mat('barfi', '#f3e3c4', .6, sss=.3, bump=.2, bump_scale=50); pista = mat('pista', '#6f9a35', .7); leafm = mat('silver', '#e9e9ee', .3, 1, bump=.5, bump_scale=30)
for j in range(5):
    for x in (-.1, .1):
        y = -.13+j*.165; box('bf', (.165, .135, .11), barfi, (x, y, .125), (0, 0, .02), .012); box('lf', (.14, .11, .004), leafm, (x, y, .182), bevel=0)
        for q in range(7): box('p', (.03, .014, .012), pista, (x+random.uniform(-.055, .055), y+random.uniform(-.04, .04), .19), (random.random(), 0, random.random()*6), .002)
LR = (math.radians(74), 0, 0); lid = box('lid', (w+.06, d+.06, .07), card, (0, 1.02, .46), LR, .01)
def onlid(x, y, z=.04): return Matrix.Translation((0, 1.02, .46)) @ Matrix.Rotation(LR[0], 4, 'X') @ Vector((x, y, z))
for n, r, L, W in ((8, .03, .15, .085), (16, .2, .1, .055)):
    for i in range(n):
        a = TAU*i/n; p = [(math.sin(math.pi*t)*W/2*s, r+L*t) for s, rg in ((1, range(13)), (-1, range(11, 0, -1))) for t in [q/12 for q in rg]]
        c, s_ = math.cos(a), math.sin(a); cutout('m', [(x*c-y*s_, x*s_+y*c) for x, y in p], gold, .006, onlid(0, 0), LR, .002)
tube('lidring', [tuple(onlid(.335*math.cos(TAU*i/90), .335*math.sin(TAU*i/90))) for i in range(90)], .006, gold, True)
tube('lidedge', [tuple(onlid(x, y)) for x, y in ((-.64, -.44), (.64, -.44), (.64, .44), (-.64, .44))], .005, gold, True)
# diyas
clay = mat('clay', '#a8481f', .7, bump=.35, bump_scale=35); ghee = mat('ghee', '#ffcf5a', .08, trans=.5, sss=.4, coat=.6)
dy = diya(clay, ghee, flame_mat(), mat('wick', '#f5e6c8', .9)); dy.location = (0, 0, -9)
for x, y, s, r in ((-.98, -.72, 1.15, .35), (.98, -.78, 1.15, -.35), (0, -1.05, 1.0, 0), (-1.5, .25, 1, .7), (1.5, .2, 1, -.7), (-1.22, 1.05, .95, .5), (1.22, 1.05, .95, -.5), (-.5, 2.9, .9, 0), (.5, 2.9, .9, 0)):
    copy(dy, (x, y, .008), (0, 0, r), s); fx, fy = x+.345*s*math.sin(r), y-.345*s*math.cos(r); point((fx, fy, .36*s), 7*s, '#ff8f35', .05)
# loose marigolds and petals
for x, y, s in ((-.6, -.95, 1.25), (-.38, -.62, 1), (.55, -.98, 1.15), (.72, -.55, .9), (-1.3, -.35, 1), (1.32, -.38, 1.1), (-1.05, .62, 1.1), (1.05, .6, 1.1)):
    copy(mg if random.random() > .4 else mg2, (x, y, .03), (random.uniform(-.3, .3), random.uniform(-.3, .3), random.random()*6), s)
lp = petal('lp', .11, .075, bpy.data.materials['mg1'], curl=.4, cup=.5, tip=1.3); lp.location = (0, 0, -9)
for i in range(150): a = random.random()*TAU; r = random.uniform(.85, 2.6); copy(lp, (r*math.cos(a), .1+r*math.sin(a)*.9, .015), (random.uniform(-.2, .2), random.uniform(-.2, .2), random.random()*6), random.uniform(.7, 1.1))
area((-3, -3.2, 4.2), (0, .3, .5), 1.6, 150, '#ffc58a'); area((3.2, -1, 3), (0, .8, 1), 1.2, 65, '#c77bff'); area((0, 4.5, 3.6), (0, 1, .5), 2, 110, '#ff8a5a')
area((0, -3.6, 3.3), (0, .2, .2), 1.2, 60, '#ffe2bd'); area((0, -.5, 5), (0, 1.5, 2.2), 1.5, 45, '#ff9f6a')
camera((0, -6.3, 2.35), (0, .6, 1.36), 47, 1.4, (0, -.25, .2))
if __name__ == '__main__':
    out = f'{ROOT}/out/festival'; render(out+'.png')
    T = [('Some lights', 'fraunces-400-normal.ttf', .042, .5, .405, '#fff1d6', 'm', 0), ('travel home.', 'fraunces-400-italic.ttf', .042, .5, .448, '#ffd58a', 'm', 0)]
    print(finish(out+'.png', out+'.jpg', bloom=.4, vignette=.3, text=T))
