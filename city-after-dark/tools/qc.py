"""Checks finished frames per shot. usage: qc.py DIR [SHOT...]   Reports missing/bad frames, frozen or jumping frames, brightness steps."""
import sys,os; sys.path[:0]=['tools','city','city/kit']
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
N=['S01','S02','S03','S04','S05','S06','S07','S08','S09']; L=[168,156,156,156,168,156,156,156,168]; cv2.setNumThreads(1)
D=sys.argv[1]; want=sys.argv[2:] or N; k=0; bad=0
def rd(j):
    p=f'{D}/f{j:05d}.png'
    if not os.path.exists(p): return j,None
    i=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_4)
    return j,(None if i is None or i.shape!=(270,480,3) else i.astype(np.float32))
for n,c in zip(N,L):
    a=k; k+=c
    if n not in want: continue
    with ThreadPoolExecutor(3) as ex: R=dict(ex.map(rd,range(a,a+c)))
    miss=[j for j in R if R[j] is None]
    if miss: print(n,'MISSING/BAD',len(miss),miss[:12]); bad+=1; continue
    m=np.array([R[j].mean() for j in range(a,a+c)]); d=np.array([np.abs(R[j+1]-R[j]).mean() for j in range(a,a+c-1)]); r=d/np.median(d)
    j=int(r.argmax()); dm=np.abs(np.diff(m)); flag=''
    if r.max()>1.8: flag+=f' JUMP at {a+j+1}'
    if r.min()<.35: flag+=f' FREEZE at {a+int(r.argmin())+1}'
    if dm.max()>1.2: flag+=f' FLASH at {a+int(dm.argmax())+1}'
    bad+=bool(flag); print(f'{n} {c} frames ok | level {m.min():.1f}-{m.max():.1f} | frame step median {np.median(d):.2f}, range {r.min():.2f}x-{r.max():.2f}x | biggest brightness step {dm.max():.2f}{flag or " | clean"}',flush=True)
print('problems:',bad)
