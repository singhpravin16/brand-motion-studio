"""Synthesised sound design: no samples, so nothing to license."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
def t_(d): return np.arange(int(d*SR))/SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x, axis=0)
    return x
class Mix:
    def __init__(s, d, seed=1): s.b = np.zeros((int(d*SR), 2)); s.r = np.random.default_rng(seed); s.d = d
    def add(s, x, at=0, g=1, pan=0):
        if x.ndim == 1: x = np.stack([x*np.sqrt((1-pan)/2), x*np.sqrt((1+pan)/2)], 1)*1.414
        i = int(at*SR); n = min(len(x), len(s.b)-i); 
        if n > 0: s.b[i:i+n] += g*x[:n]
    def reverb(s, x, dec=2.5, wet=.4, hi=6000):
        if x.ndim == 1: x = np.stack([x, x], 1)
        n = int(dec*1.3*SR); ir = s.r.normal(0, 1, (n, 2))*np.exp(-6.9*np.arange(n)/SR/dec)[:, None]; ir = filt(ir, 150, hi); ir /= np.sqrt((ir**2).sum(0))
        x = np.pad(x, ((0, n), (0, 0))); return x*(1-wet)+wet*np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
def pad(freqs, d, a=1.5, r=1.5, bright=1200, seed=0):
    g = np.random.default_rng(seed); t = t_(d); out = np.zeros((len(t), 2))
    for f in freqs:
        for c in (0, 1):
            for det in (-.0035, 0, .0035):
                for h in range(1, 7): out[:, c] += np.sin(2*np.pi*f*h*(1+det+g.normal(0, .0006))*t+g.random()*6.28)/h**1.6/(1+(f*h/bright)**2)
    e = np.minimum(1, t/a)*np.minimum(1, (d-t)/r); return out*(e**1.5)[:, None]/len(freqs)/3
def chime(f, d=3, dec=1.2):
    t = t_(d); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k/dec) for m, a, k in ((1, 1, 1), (2.01, .5, 1.8), (3.02, .22, 3), (5.4, .1, 6)))*np.minimum(1, t/.004)
def plink(f0=620, f1=1500):   # water drop: bubble resonance rising in pitch
    t = t_(.35); f = f0+(f1-f0)*(1-np.exp(-t*22)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*20)*np.minimum(1, t/.002)
def boom(d=3): t = t_(d); f = 38+46*np.exp(-t*9); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.7)*np.minimum(1, t/.01)
def whoosh(d, seed=0, lo=300, hi=5000):
    x = np.random.default_rng(seed).normal(0, 1, (int(d*SR), 2)); t = t_(d)/d; e = np.sin(np.pi*t**1.6)**2; return filt(x, lo, hi)*e[:, None]*.3
