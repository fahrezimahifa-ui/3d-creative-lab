"""Renders the film from nothing but code.

python render_film.py                          all nine shots, 1920x1080, into out/frames (finished frames are skipped, so you can stop and continue)
python render_film.py --shots S05 S06          only these shots
python render_film.py --still S05:1.5          one picture, 1.5 seconds into shot 5, into out/stills
python render_film.py --size 960 540 --spp 16  faster and rougher
"""
import argparse, os, sys
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'): os.environ.setdefault(k, '4')
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT); sys.path[:0] = [os.path.join(ROOT, 'city'), os.path.join(ROOT, 'city', 'kit')]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--shots', nargs='+'); p.add_argument('--still', nargs='+', metavar='SHOT:SECONDS')
    p.add_argument('--size', nargs=2, type=int, default=(1920, 1080)); p.add_argument('--spp', type=int, default=48); p.add_argument('--adapt', type=float, help='noise target of the adaptive sampling, smaller is cleaner')
    a = p.parse_args(); os.makedirs('cache', exist_ok=True); os.makedirs('out/stills', exist_ok=True)
    import film, mem, render, sky
    stills = [(q.split(':')[0], float(q.split(':')[1])) for q in a.still or []]; shots = [n for n, _ in stills] or a.shots or render.ORDER
    for mood in dict.fromkeys(film.S[n].sky for n in shots):
        if not os.path.exists(f'cache/sky_{mood}.npy'): print('computing the sky', mood, flush=True); sky.bake(mood)
    from gpu import Gpu
    import rig
    R = rig.Rig(Gpu()); w, h = a.size; env = lambda n: dict(adapt=a.adapt or (.026 if n in ('S05', 'S06') else .022)); ok = True
    for n, u in stills: R.still(n, u, w=w, h=h, spp=a.spp, env=env(n), out=f'out/stills/{n}_{u:.1f}.jpg')
    if not stills:
        for n in shots: ok &= render.run(R, 'out/frames', w, h, a.spp, [n], free=mem.free, rss=mem.rss, env=env(n))
    print('done' if ok else 'stopped before the end, start again to continue', flush=True); os._exit(0 if ok else 3)


if __name__ == '__main__': main()
