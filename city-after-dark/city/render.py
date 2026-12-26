"""Final frame renderer of the second film. python city/render.py OUTDIR W H SPP SHOT [SHOT...]   Resumable: finished frames are skipped, files appear atomically.
Load rules: one process, 4 CPU threads, normal priority, pauses while free memory is below 6 GB. Exits with 3 when its own memory is too high, so the caller restarts it (integrated GPU memory is system memory)."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ.setdefault(k,'4')
import sys,time,json; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); os.chdir(ROOT); sys.path[:0]=[HERE,os.path.join(HERE,'kit')]
import film,mem
ORDER=['S01','S02','S03','S04','S05','S06','S07','S08','S09']
def frames(name): return round(film.S[name].dur*film.FPS)
def start(name): return sum(frames(n) for n in ORDER[:ORDER.index(name)])
def total(): return sum(frames(n) for n in ORDER)
def run(R,out,w,h,spp,names,step=1,lo=0,hi=99999,free=None,rss=None,log=print,**kw):
    """renders what is missing; returns True when all frames exist"""
    from concurrent.futures import ThreadPoolExecutor; from PIL import Image
    os.makedirs(out,exist_ok=True); fn=lambda k:os.path.join(out,f'f{k:05d}.png'); todo=[(n,i) for n in names for i in range(0,frames(n),step) if lo<=i<hi and not os.path.exists(fn(start(n)+i))]; log(len(todo),'frames to do',flush=True); pool=ThreadPoolExecutor(2); jobs=[]
    def save(px,f): Image.fromarray(px).save(f+'.tmp',format='PNG',compress_level=1); os.replace(f+'.tmp',f)
    for q,(n,i) in enumerate(todo):
        if os.path.exists('cache/live/stop'): break
        while free and free()<6e9: log('low memory, waiting',flush=True); time.sleep(20)
        mem.polite(); k=start(n)+i; t=time.time(); px=R.still(n,i/film.FPS,w=w,h=h,spp=spp,seed=1000+k,**kw); jobs.append(pool.submit(save,px.copy(),fn(k)))
        while len(jobs)>4: jobs.pop(0).result()
        log(f'{n} {i} frame {k} {time.time()-t:.1f}s ({R.tt}) mem {rss()/1e9 if rss else 0:.1f}',flush=True)
        if rss and rss()>13e9: [j.result() for j in jobs]; return False
    [j.result() for j in jobs]; return all(os.path.exists(fn(start(n)+i)) for n in names for i in range(0,frames(n),step) if lo<=i<hi)
if __name__=='__main__':
    out,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]); names=sys.argv[5:] or ORDER
    import numpy as np, cv2; cv2.setNumThreads(3)
    from gpu import Gpu; import rig,mem
    ok=run(rig.Rig(Gpu()),out,w,h,spp,names,free=mem.free,rss=mem.rss); os._exit(0 if ok else 3)
