"""Glass perfume / attar / serum flacon with metal cap."""
from kit.studio import *
from kit.props import droplets

def build(cfg):
    """cfg: liquid, metal, emblem_color (hex), emblem ('flower' | 'none'), droplets (count)"""
    random.seed(4)
    glass = mat('glass', '#ffffff', .0, trans=1, ior=1.47, clear_shadow=True)
    oil = mat('oil', cfg.get('liquid', '#f0a23a'), .0, trans=1, ior=1.36, clear_shadow=True)
    gold = mat('gold', cfg.get('metal', '#e2b063'), .16, 1)
    # bottle: heavy-base rounded square flacon
    W, D, n = .62, .34, 5.5
    def shoulder(z0, h, rx, ry, r1, r2, n0, n1, p=2.7, N=22):
        out = []
        for i in range(1, N+1):
            s_ = math.sin(math.pi/2*i/N); k = max(0, 1-s_**p)**(1/p); out.append((z0+h*s_, r1+(rx-r1)*k, r2+(ry-r2)*k, n0+(n1-n0)*s_**4))
        return out
    foot = [(.05*math.sin(a), 1-.1*(1-math.sin(a))) for a in [math.pi/2*i/6 for i in range(7)]]
    S = [(z, W*k, D*k, n) for z, k in foot]+[(1.2, W, D, n)]+shoulder(1.2, .29, W, D, .175, .175, n, 2)
    S += [(1.52, .17, .17, 2), (1.62, .16, .16, 2)]
    inner = [(1.62, .11, .11, 2)]+list(reversed(shoulder(1.19, .25, .535, .262, .115, .115, 5, 2)))+[(1.19, .535, .262, 5), (.26, .535, .262, 5), (.225, .525, .252, 5), (.205, .5, .235, 5)]
    bottle = loft('bottle', S+inner, glass, 128)
    loft('oil', [(.208, .497, .232, 5), (.227, .522, .249, 5), (.262, .532, .259, 5), (1.0, .532, .259, 5), (1.004, .52, .25, 5)], oil, 128)
    # collar, cap with fluting, dip tube
    lathe('collar', fillet([(.0, 1.54), (.21, 1.54), (.21, 1.66), (0, 1.66)], .02), gold)
    v, f, seg = [], [], 192
    prof = fillet([(.02, 1.67), (.27, 1.67), (.27, 2.12), (.0, 2.14)], .035)
    for r, z in prof:
        for i in range(seg):
            a = TAU*i/seg; fl = 1-.035*abs(math.sin(a*16))*(1 if 1.72 < z < 2.07 else 0); v.append((r*fl*math.cos(a), r*fl*math.sin(a), z))
    for j in range(len(prof)-1):
        for i in range(seg): a, b = j*seg+i, j*seg+(i+1) % seg; f.append((a, b, b+seg, a+seg))
    mesh('cap', v, f, gold)
    tube('dip', [(0, 0, 1.6), (.02, .0, .8), (.05, 0, .25)], .016, mat('dip', '#fff4de', .1, trans=.9, clear_shadow=True))
    emb = mat('emb', cfg.get('emblem_color', '#f0bd68'), .38, 1, bump=.1, bump_scale=200)
    if cfg.get('emblem', 'flower') == 'flower':
        # embossed gold emblem: eight-petal flower, no lettering, so no brand is implied
        for i in range(8):
            a = TAU*i/8; pts = [(.115*math.sin(math.pi*t)*.34*s, .03+.115*t) for s, rng in ((1, range(0, 13)), (-1, range(12, -1, -1))) for t in [q/12 for q in rng]]
            c, s_ = math.cos(a), math.sin(a); cutout('e', [(x*c-y*s_, x*s_+y*c) for x, y in pts], emb, .008, (0, -D-.004, .72), bevel=.003)
        tube('ring', [(.185*math.cos(TAU*i/96), -D-.004, .72+.185*math.sin(TAU*i/96)) for i in range(96)], .005, emb, True)
    dm = mat('drop', '#ffffff', 0, trans=1, ior=1.33, clear_shadow=True)
    def bead(u, v_):
        while True:
            a = -math.pi*u; c, s_ = math.cos(a), math.sin(a); r = (abs(c)**n+abs(s_)**n)**(-1/n); x, y = r*c, r*s_; z = .07+1.08*v_**1.5
            if math.hypot(x*W, z-.72) > .2 or abs(x) > .95: break
            u, v_ = random.random(), random.random()
        N = Vector((abs(x)**(n-1)*math.copysign(1, x)/W, abs(y)**(n-1)*math.copysign(1, y)/D, 0)).normalized()
        return (x*W, y*D, z), N
    droplets(bead, cfg.get('droplets', 420), dm, .0035, .016)
    return dict(lit=('e', 'ring', 'cap', 'collar'), detail_z=1.75, label_z=.72)
