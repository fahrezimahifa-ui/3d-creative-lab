"""Cuts real free music to the film. python tools/mix.py NAME  -> cache/mus/NAME.wav (60.000 s, 48 kHz) and a check. No generated sound at all.
Every plan: file, tempo, film start in the track, splices (film time, track seconds skipped), first part gain dB, end fade start."""
import os,sys,json,subprocess,numpy as np
sys.path.insert(0,'tools'); from music import *
PLAN=dict(
 escape=dict(f='audio/EscapeVelocity.mp3',bpm=120,a0=142.0,cut=[(44.0,32.0)],g=[0,0],fade=57.0,drop=20.0),)
os.makedirs('cache/mus',exist_ok=True)
def ff(*a,**k): return subprocess.run(['ffmpeg','-v','error','-y','-threads','2',*a],creationflags=NW,capture_output=True,**(k or dict(stdin=subprocess.DEVNULL)))
def build(n):
    P=PLAN[n]; x=load(P['f']).astype('f8'); N=60*SR; y=np.zeros((N,2)); off=0.; t0=0.; seg=[]
    for (tc,sk),g in zip(P['cut']+[(60.,0)],P['g']): seg.append((t0,tc,P['a0']+off,g)); off+=sk; t0=tc
    X=int(.045*SR); E=int(.004*SR)      # equal power blend, finished 4 ms before the first beat of the new part
    for i,(a,b,o,g) in enumerate(seg):
        s,e=int(round(a*SR)),int(round(b*SR)); lo=s-(X+E if i else 0); hi=e-(E if i<len(seg)-1 else 0); src=int(round(o*SR)); w=x[src+lo:src+hi]*10**(g/20); w=np.pad(w,((0,hi-lo-len(w)),(0,0)))
        if i: r=np.sin(np.linspace(0,np.pi/2,X))[:,None]; w[:X]*=r
        if i<len(seg)-1: r=np.cos(np.linspace(0,np.pi/2,X))[:,None]; w[-X:]*=r
        y[lo:hi]+=w
    k=int(.03*SR); y[:k]*=np.linspace(0,1,k)[:,None]**2; q=int(P['fade']*SR); r=np.linspace(0,1,N-q); y[q:]*=(np.cos(r*np.pi/2)**1.5)[:,None]; y[-1]=0
    raw=f'cache/mus/{n}_raw.wav'; ff('-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',raw,input=y.astype('<f4').tobytes()); _,m=loud(raw); g=-14-m['I']
    r=ff('-i',raw,'-af',f'volume={g:.3f}dB,aresample=192000,alimiter=limit=0.841:attack=4:release=120:level=false,aresample=48000','-c:a','pcm_s24le',f'cache/mus/{n}.wav'); assert r.returncode==0,r.stderr
    S,m2=loud(f'cache/mus/{n}.wav'); z=load(f'cache/mus/{n}.wav'); B=bands(spec(z)); o=onset(B); hits=[]
    for c in CUTS: w=o[int(c*100)-12:int(c*100)+13]; j=int(w.argmax()); hits.append((c,(j-12)*10,round(float(w.max()),1)))
    hf=np.abs(np.diff(z.mean(1),2)); base=np.array([hf[int(t*SR)-2400:int(t*SR)].max() for t in np.arange(1,59,.25)]); sp=[(round(c,2),round(float(hf[int(c*SR)-2400:int(c*SR)-100].max()/np.median(base)),2)) for c,_ in P['cut']]
    d=P['drop']; e=lambda a,b:10*np.log10((z[int(a*SR):int(b*SR)]**2).mean()+1e-12)
    print(n,json.dumps(dict(samples=len(z),gain=round(g,1),before_limit_peak=round(m['peak']+g,1),I=m2['I'],LRA=m2['LRA'],true_peak=m2['peak'],drop_step_db=round(float(e(d,d+4)-e(d-4,d)),1),cuts_ms_strength=hits,splice_click_vs_median=sp,level_per_shot=[round(float(e(a,b)),1) for a,b in zip([0]+CUTS,CUTS+[60])],last_half_s=round(float(e(59.5,60)),1))),flush=True)
if __name__=='__main__': [build(n) for n in sys.argv[1:] or PLAN]
