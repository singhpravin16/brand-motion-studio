"""Glass drink bottle with crown cap and wraparound paper label."""
from kit.studio import *
from kit.props import droplets

def build(cfg, Z=0):
    """cfg: liquid, liquid2, cap, label_bg, label_image (flat PNG/JPG of the client's approved label), droplets (count)"""
    g = mat('glass', '#ffffff', 0, trans=1, ior=1.45, clear_shadow=True)
    juice = mat('juice', cfg.get('liquid', '#d27a00'), .3, coat=.3, color2=cfg.get('liquid2', cfg.get('liquid', '#dd8a04')), mix_scale=3)
    o_ = fillet([(.0, 0), (.36, 0), (.4, .08), (.4, 1.22), (.34, 1.5), (.17, 1.82), (.155, 2.12), (.155, 2.2)], .12, 8)
    def rad(z):
        for (r1, z1), (r2, z2) in zip(o_[1:], o_[2:]):
            if z1 <= z <= z2 and z2 > z1: return r1+(r2-r1)*(z-z1)/(z2-z1)
        return .4
    lathe('bottle', o_+[(.12, 2.2)]+[(max(.0, rad(z)-.035), z) for z in [2.1-i*.05 for i in range(41)]]+[(0, .08)], g, 128, loc=(0, 0, Z))
    lathe('juice', [(0, .085)]+[(max(.0, rad(z)-.037), z) for z in [.1+i*.045 for i in range(38)]]+[(0, 1.77)], juice, 128, loc=(0, 0, Z))
    # crown cap
    v, f, seg = [], [], 168; pr = [(.0, .1), (.13, .1), (.165, .07), (.19, -.03), (.183, -.035)]
    for k, (r, z) in enumerate(pr):
        for i in range(seg): a = TAU*i/seg; q = r*(1+(.05*math.cos(a*21) if k > 2 else 0)); v.append((max(q, 1e-4)*math.cos(a), max(q, 1e-4)*math.sin(a), z))
    for j in range(4):
        for i in range(seg): a, b = j*seg+i, j*seg+(i+1) % seg; f.append((a, b, b+seg, a+seg))
    mesh('crown', v, f, mat('crown', cfg.get('cap', '#e8432a'), .3, .6, coat=.6), sub=1, loc=(0, 0, Z+2.17))
    # wrap label with a graphic sun and mango leaf, no lettering
    R = .4035; lab = mat('lab', cfg.get('label_bg', '#fff3d8'), .6)
    label = lathe('label', [(R, .36), (R, 1.1)], lab, 128, loc=(0, 0, Z))
    if cfg.get('label_image'): wrap_image(label, lab, cfg['label_image'], .36, 1.1)
    else:
        def onlabel(pts, col, r=R+.0015, y0=.73):
            vs = [(0, -r, y0+Z)]; vs = []
            for x, z in pts: a = x/R; vs.append((r*math.sin(a), -r*math.cos(a), y0+Z+z))
            cx = sum(x for x, _ in pts)/len(pts); cz = sum(z for _, z in pts)/len(pts); vs.append((r*math.sin(cx/R), -r*math.cos(cx/R), y0+Z+cz)); n = len(pts)
            mesh('art', vs, [(i, (i+1) % n, n) for i in range(n)], mat('art', col, .6), smooth=False)
        for i in range(14):
            a = TAU*i/14; onlabel([(.2*math.cos(a+d)*k, .2*math.sin(a+d)*k) for d, k in ((-.1, 1), (0, 1.02), (.1, 1), (.04, 1.45), (-.04, 1.45))], '#ff8a1f')
        onlabel([(.165*math.cos(TAU*i/48), .165*math.sin(TAU*i/48)) for i in range(48)], '#ffb21e')
        onlabel([(.1*math.cos(t)*(1-.15*math.sin(t))+.015*math.sin(t)**2, .118*math.sin(t)-.02) for t in [TAU*i/40 for i in range(40)]], '#f0491f', R+.003)
        onlabel([(.01+.13*t, .09+.06*t+s*.032*math.sin(math.pi*t)) for s, rg in ((1, range(13)), (-1, range(11, 0, -1))) for t in [q/12 for q in rg]], '#2f8a3a', R+.0045)
        for z in (.4, 1.06): lathe('band', [(R+.0015, z-.014), (R+.0015, z+.014)], mat('band', '#2f8a3a', .6), 128, loc=(0, 0, Z))
    # condensation
    dm = mat('drop', '#ffffff', 0, trans=1, ior=1.33, clear_shadow=True)
    def dp(u, v_):
        a = -math.pi/2+(u-.5)*3.4; z = v_*1.75+.05
        if .34 < z < 1.12: z = z*.25+.02 if z < .7 else 1.12+(z-.7)*1.3
        r = rad(z)+.001; return (r*math.cos(a), r*math.sin(a), Z+z), (math.cos(a), math.sin(a), 0)
    droplets(dp, cfg.get('droplets', 620), dm)
    return dict(lit=('label', 'art', 'band', 'crown', 'juice'), detail_z=2.05, label_z=.73)
