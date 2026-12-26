"""Real music for the film. python tools/music.py look FILE...  measures tempo, loudness curve, best 60 s window for the cuts and draws a picture per track.
The cuts sit on a 0.5 s grid, so at 120 bpm every cut falls on a beat."""
import os,sys,subprocess,json
import numpy as np, cv2
SR=48000; HOP=480; CUTS=[7,13.5,20,26.5,33.5,40,46.5,53]; NW=0x08000000|0x4000
def load(p,sr=SR,af=None):
    a=['ffmpeg','-v','error','-threads','2','-i',p,'-vn']+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(sr),'-']
    r=subprocess.run(a,stdin=subprocess.DEVNULL,capture_output=True,creationflags=NW); assert r.returncode==0,r.stderr[-300:]
    return np.frombuffer(r.stdout,np.float32).reshape(-1,2).copy()
def spec(x,n=2048):
    m=np.pad(x.mean(1),(n//2,n)); k=(len(m)-n)//HOP; w=np.hanning(n).astype('f4'); out=np.empty((k,n//2+1),'f4')
    for i in range(0,k,4000):
        j=min(k,i+4000); ix=np.arange(i,j)[:,None]*HOP+np.arange(n)[None]; out[i:j]=np.abs(np.fft.rfft(m[ix]*w,axis=1))
    return out
def bands(S,nb=40,n=2048):
    f=np.fft.rfftfreq(n,1/SR); e=np.geomspace(30,16000,nb+1); return np.stack([S[:,(f>=a)&(f<max(b,a+24))].mean(1) if ((f>=a)&(f<max(b,a+24))).any() else np.zeros(len(S),'f4') for a,b in zip(e[:-1],e[1:])],1)
def onset(B):
    L=np.log1p(200*B/ (B.max()+1e-9)*5); d=np.maximum(L[2:]-L[:-2],0).mean(1); d=np.r_[0,d,0]; loc=np.convolve(d,np.ones(80)/80,'same'); d=np.maximum(d-loc,0); return d/(d.std()+1e-9)
def tempo(o):   # autocorrelation over the whole track, refined on long lags so that the tempo is right to about 0.05 bpm
    n=len(o); F=np.fft.rfft(o-o.mean(),2*n); ac=np.fft.irfft(F*np.conj(F))[:n]/np.arange(n,0,-1); best=[]
    for bpm in np.arange(60,180,.05):
        p=6000/bpm; lags=p*np.arange(1,33); lags=lags[lags<n-2]; v=np.interp(lags,np.arange(n),ac); w=np.exp(-.5*(np.log2(bpm/115)/.7)**2); best.append((v.mean()*w,bpm))
    best.sort(reverse=True); top=[best[0]]
    for s,b in best:
        if all(abs(b/c-1)>.03 for _,c in top): top.append((s,b))
        if len(top)==3: break
    return [(round(float(b),2),round(float(s/ac[0]),3)) for s,b in top]
def loud(p):   # EBU R128 from ffmpeg, momentary/short term every 0.1 s
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-threads','2','-i',p,'-vn','-af','ebur128=peak=true','-f','null','-'],stdin=subprocess.DEVNULL,capture_output=True,text=True,errors='replace',creationflags=NW).stderr
    S=[]; 
    for l in r.split('\n'):
        if 'S:' in l and 't:' in l:
            try: S.append(float(l.split('S:')[1].split()[0]))
            except: pass
    t=r[r.rfind('Summary'):]; g=lambda k:float(t.split(k)[1].split()[0]); return np.array(S),dict(I=g('I:'),LRA=g('LRA:'),peak=g('Peak:'))
def look(p):
    x=load(p); B=bands(spec(x)); o=onset(B); T=tempo(o); S,sm=loud(p); L=len(x)/SR; name=os.path.splitext(os.path.basename(p))[0]
    sm['bpm']=T; sm['len']=round(L,1); g=np.convolve(o,np.array([.5,1,.5]),'same'); K=np.array(CUTS)*100; res=[]
    if L>61:
        for s in range(0,int((L-60)*100),2):
            hit=np.array([g[int(s+k)-3:int(s+k)+4].max() for k in K.astype(int)]); st=S[min(len(S)-1,s//10+20):s//10+600]; 
            if len(st)<300: continue
            rise=st[-250:].mean()-st[:100].mean(); lvl=st.mean()-sm['I']; res.append((np.minimum(hit,6).mean()+.12*np.clip(rise,-6,10)+.25*np.clip(lvl,-6,3),s/100,round(float(np.minimum(hit,6).mean()),2),round(float(rise),1),round(float(lvl),1)))
        res.sort(reverse=True); top=[]
        for r in res:
            if all(abs(r[1]-q[1])>8 for q in top): top.append(r)
            if len(top)==4: break
        sm['windows']=[dict(start=a[1],hit=a[2],rise=a[3],lvl=a[4]) for a in top]; sm['hit_mean']=round(float(np.minimum(g,6).mean()),2)
    W=1800; im=np.zeros((520,W,3),'u1'); b=cv2.resize(np.log1p(B/B.max()*300).T[::-1],(W,300),interpolation=cv2.INTER_AREA); b/=b.max(); im[:300]=cv2.applyColorMap((b*255).astype('u1'),cv2.COLORMAP_MAGMA)
    sx=np.linspace(0,W-1,len(S)); y=np.clip(500-(S+45)*4.6,305,515); cv2.polylines(im,[np.stack([sx,y],1).astype(np.int32)],False,(120,255,160),2,cv2.LINE_AA)
    for t in range(0,int(L)+1,10): X=int(t/L*W); cv2.line(im,(X,300),(X,306 if t%60 else 520),(110,110,110),1); cv2.putText(im,str(t),(X+2,318),0,.38,(200,200,200),1,cv2.LINE_AA)
    cv2.putText(im,f"{name}  {T[0][0]} bpm  {sm['I']} LUFS  LRA {sm['LRA']}",(10,22),0,.62,(255,255,255),2,cv2.LINE_AA); cv2.imwrite(f'cache/music_{name}.png',im); return name,sm
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    def one(p):
        try: return look(p)
        except Exception as e: return p,dict(error=repr(e))
    with ThreadPoolExecutor(3) as ex:
        for n,s in ex.map(one,sys.argv[2:]): print(n,json.dumps(s),flush=True)
