"""Grade + typography + JPG export. finish(png, jpg, text=[...])"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255
def finish(src, dst, bloom=.25, thresh=.75, vignette=.25, grain=.006, sat=1.0, text=()):
    """text items: (string, font file, size as fraction of height, x frac, y frac, hex, anchor, tracking em)"""
    a = load(src); h, w = a.shape[:2]
    hi = np.clip(a-thresh, 0, 1)/(1-thresh)
    b = sum(gaussian_filter(hi, (h*s, h*s, 0)) for s in (.006, .02, .06))/3
    a = 1-(1-a)*(1-np.clip(b*bloom*1.6, 0, 1))
    g = a.mean(2, keepdims=True); a = g+(a-g)*sat
    y, x = np.mgrid[-1:1:h*1j, -1:1:w*1j]; a *= (1-vignette*np.clip((x*x+y*y)/2, 0, 1)**1.3)[..., None]
    a += np.random.default_rng(7).normal(0, grain, (h, w, 1))
    im = Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)); d = ImageDraw.Draw(im)
    for s, font, sz, fx, fy, col, anchor, tr in text:
        f = ImageFont.truetype(f'{ROOT}/fonts/{font}', int(sz*h)); t = tr*sz*h
        W = sum(f.getlength(c) for c in s)+t*(len(s)-1) if tr else f.getlength(s)
        X = fx*w-{'l': 0, 'm': W/2, 'r': W}[anchor]
        if tr:
            for c in s: d.text((X, fy*h), c, font=f, fill=col, anchor='ls'); X += f.getlength(c)+t
        else: d.text((X, fy*h), s, font=f, fill=col, anchor='ls')
    im.save(dst, quality=94, subsampling=0); return im.size
