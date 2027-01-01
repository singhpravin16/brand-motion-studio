"""Soundtrack for the three-shot film, timed to its cuts. Fully synthesised, mixed to about -14 LUFS."""
from kit.sound import *; from scipy.io import wavfile
def make(path):
    S2, S3, D = 60/24, 124/24, 250/24
    m = Mix(D)
    m.add(pad([55, 82.4, 110], D, 1.8, 1.6, 500, 1), 0, .30)                                  # low bed
    m.add(pad([220, 329.6, 440, 554.4], D-S3+.6, 2.6, 1.9, 1700, 2), S3-.6, .20)              # warm chord opens with the sun
    wat = filt(m.r.normal(0, 1, (len(m.b), 2)), 200, 900); tt = t_(D)[:len(wat)]; m.add(wat*(.5+.5*np.sin(tt*1.7+.6)**2)[:, None]*np.minimum(1, tt/2)[:, None], 0, .022)  # water
    m.add(m.reverb(whoosh(2.2, 3, 900, 9000), 2, .5), .1, .16)                                # light sweeping the gold
    for i, f in enumerate((1318.5, 1760, 2217.5)): m.add(m.reverb(chime(f, 2.5, .8), 2.5, .6), .9+i*.16, .035, (-.4, 0, .4)[i])
    HIT = S2+.8; m.add(m.reverb(np.concatenate([plink(), np.zeros(SR)]), 3, .45), HIT, .55, .2); m.add(m.reverb(plink(900, 2100)*.5, 3, .6), HIT+.16, .3, .3)
    m.add(m.reverb(boom(2)*.5, 2, .3), HIT, .25)
    rise = whoosh(1.7, 5, 150, 3500)*np.linspace(.2, 1, int(1.7*SR))[:, None]**2; m.add(rise, S3-1.5, .4); m.add(m.reverb(boom(), 3, .25), S3, .62)
    for i, f in enumerate((440, 554.4, 659.3, 880, 1108.7)): m.add(m.reverb(chime(f, 3.5, 1.4), 3, .5), S3+1.5+i*.34, .055, (-.5, .4, -.2, .5, 0)[i])
    x = m.b; n = int(.9*SR); x[-n:] *= np.cos(np.linspace(0, np.pi/2, n))[:, None]; x[:2400] *= np.linspace(0, 1, 2400)[:, None]
    x = np.tanh(x/np.abs(x).max()*1.5); x *= .64/np.abs(x).max(); wavfile.write(path, SR, (x*32767).astype(np.int16))
