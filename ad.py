#!/usr/bin/env python3
"""Make an ad from an ad file.

  python ad.py still ads/perfume.json                     full-size JPG (16x9)
  python ad.py still ads/perfume.json --format 9x16       Reel / Story
  python ad.py still ads/perfume.json --preview           small, quick check
  python ad.py film  ads/perfume.json --format 9x16       10-second film with sound
Film frames already rendered are kept, so a stopped render resumes. Use --fresh after changing an ad file."""
import argparse, importlib, json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
FORMATS = {'16x9': (1920, 1080), '9x16': (1080, 1920), '4x5': (1080, 1350), '1x1': (1080, 1080)}
TEXT_Y = {'16x9': .115, '9x16': .145, '4x5': .12, '1x1': .11}; TEXT_S = {'16x9': .062, '9x16': .036, '4x5': .05, '1x1': .056}
FILM_N = 250

def load(path):
    if not os.path.exists(path): raise SystemExit(f'No ad file at {path}')
    ad = json.load(open(path)); base = os.path.dirname(os.path.abspath(path)); p = ad.get('product', {})
    if 'type' not in p or not os.path.exists(f"{ROOT}/products/{p['type']}.py"): raise SystemExit(f"product.type must be one of: {', '.join(sorted(f[:-3] for f in os.listdir(ROOT+'/products') if f.endswith('.py') and f != '__init__.py'))}")
    for k in ('file', 'label_image'):
        if p.get(k):
            p[k] = os.path.join(base, p[k])
            if not os.path.exists(p[k]): raise SystemExit(f'Missing product file: {p[k]}')
    ad['name'] = os.path.splitext(os.path.basename(path))[0]; return ad
def stage(ad, size, samples, film):
    from kit.studio import reset; from sets.night_water import NightWater
    sc = reset(*size, samples, world='#06121a', world_s=.35, look='AgX - High Contrast', exposure=.25+ad.get('exposure', 0))
    s = NightWater(importlib.import_module('products.'+ad['product']['type']).build, ad['product'], ad.get('palette', {}), (560, 480) if film else (900, 800))
    if film:
        c = sc.cycles; c.adaptive_threshold = .03; c.max_bounces = c.transmission_bounces = c.transparent_max_bounces = 10; c.diffuse_bounces = 2; c.glossy_bounces = 4; sc.render.use_persistent_data = True
    return sc, s
def headline(ad, fmt):
    if not ad.get('headline'): return []
    return [(ad['headline'], 'fraunces-400-normal.ttf', TEXT_S[fmt]*ad.get('headline_scale', 1), .5, TEXT_Y[fmt], ad.get('headline_color', '#fff1d6'), 'm', 0)]
def scaled(fmt, k): return tuple(2*round(x*k/2) for x in FORMATS[fmt])

def grade(a):
    from kit.finish import finish; from PIL import Image
    i, src, dst, text, n = a; A = 124+55; k = max(0, min(1, (i-A)/18)); finish(src, dst, bloom=.22, vignette=.28, grain=.0045)
    if text and k:
        finish(src, dst+'.t.png', bloom=.22, vignette=.28, grain=.0045, text=text); Image.blend(Image.open(dst), Image.open(dst+'.t.png'), k).save(dst); os.remove(dst+'.t.png')
    f = min(1, (i+1)/20, (n-i)/16)
    if f < 1: im = Image.open(dst); Image.blend(Image.new('RGB', im.size), im, f).save(dst)

def main():
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    P.add_argument('kind', choices=('still', 'film')); P.add_argument('ad'); P.add_argument('--format', choices=FORMATS, default='16x9'); P.add_argument('--preview', action='store_true')
    P.add_argument('--scale', type=float); P.add_argument('--samples', type=int); P.add_argument('--frames', help='film test frames as JPG, e.g. 30,90,240'); P.add_argument('--fresh', action='store_true'); P.add_argument('--worker', help=argparse.SUPPRESS)
    a = P.parse_args(); ad = load(a.ad); k = a.scale or (.4 if a.preview else 1); n = ad['name']; os.makedirs(f'{ROOT}/out', exist_ok=True)
    from kit.finish import finish
    if a.kind == 'still':
        from kit.studio import render
        _, s = stage(ad, scaled(a.format, k), a.samples or (48 if a.preview else 260), False); s.hero(); t = f'{ROOT}/out/{n}-{a.format}'; render(t+'.png')
        finish(t+'.png', t+'.jpg', bloom=.22, vignette=.3, text=headline(ad, a.format)); os.remove(t+'.png'); print('Saved', t+'.jpg'); return
    size = scaled(a.format, k); D = f'{ROOT}/out/{n}-{a.format}-{size[0]}x{size[1]}'
    if a.fresh and not a.worker: shutil.rmtree(D, ignore_errors=True)
    os.makedirs(D, exist_ok=True); spp = a.samples or (12 if a.preview else 32)
    if a.frames or a.worker:
        from kit.studio import render
        w, nw = map(int, (a.worker or '0/1').split('/')); sc, s = stage(ad, size, spp, True); sc.render.threads_mode = 'FIXED'; sc.render.threads = max(1, (os.cpu_count() or 4)//nw)
        for f in ([int(x) for x in a.frames.split(',')] if a.frames else range(FILM_N)[w::nw]):
            o = f'{D}/f{f:04d}.png'
            if a.worker and os.path.exists(o): continue
            s.film(f); sc.cycles.seed = f; render(D+f'/tmp{w}.png'); os.replace(D+f'/tmp{w}.png', o)
            if a.frames: finish(o, o[:-4]+'.jpg', bloom=.22, vignette=.28); os.remove(o); print('Saved', o[:-4]+'.jpg')
        return
    nw = 2; base = [sys.executable, os.path.abspath(__file__), 'film', a.ad, '--format', a.format, '--scale', str(k), '--samples', str(spp)]
    ps = [subprocess.Popen(base+['--worker', f'{w}/{nw}'], stdout=subprocess.DEVNULL) for w in range(nw)]
    if any([p.wait() for p in ps]): raise SystemExit('A render worker failed; run the same command again to resume.')
    from concurrent.futures import ProcessPoolExecutor; from kit.film_sound import make
    G = D+'/graded'; os.makedirs(G, exist_ok=True)
    with ProcessPoolExecutor() as e: list(e.map(grade, [(i, f'{D}/f{i:04d}.png', f'{G}/g{i:04d}.png', headline(ad, a.format), FILM_N) for i in range(FILM_N)]))
    make(D+'/sound.wav'); out = f'{ROOT}/out/{n}-{a.format}.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '24', '-i', G+'/g%04d.png', '-i', D+'/sound.wav', '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(FILM_N/24), '-movflags', '+faststart', out], check=True); print('Saved', out)
if __name__ == '__main__': main()
