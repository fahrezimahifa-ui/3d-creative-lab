"""Maps every film frame (0..13045) to the full quality clip that holds it, and lists where each shot starts."""
import os,sys,re,json,subprocess,imageio_ffmpeg as i
from concurrent.futures import ThreadPoolExecutor
FF=i.get_ffmpeg_exe(); W='../long_cut/work/'
P=[('cut1080',0,13046)]
def cnt(f):
    e=subprocess.run([FF,'-v','error','-stats','-i',f,'-map','0:v','-c','copy','-f','null','-'],capture_output=True,text=True).stderr; return int(re.findall(r'frame=\s*(\d+)',e)[-1])
if __name__=='__main__':
    C=[]
    for d,a,b in P: C+=[(f'{W}{d}/{f}',int(f[:5]),b) for f in sorted(os.listdir(W+d)) if re.fullmatch(r'\d{5}\.mp4',f) and a<=int(f[:5])<b]
    with ThreadPoolExecutor(8) as ex: n=list(ex.map(lambda c:cnt(c[0]),C))
    out=[]; N=0
    for (f,s,b),k in zip(C,n): k=min(k,b-s); out.append((f,N,k)); N+=k
    sys.path.insert(0,'../long_cut'); src=open('../long_cut/evo/edit.py').read(); ns={}
    exec(src[src.index('CUT = ['):src.index('def build')],ns); shots=[]; q=0
    for nm,sec,*_ in ns['CUT']: k=round(sec*60); shots.append((nm,q,k)); q+=k
    json.dump(dict(clips=out,shots=shots,total=N),open('index.json','w'),indent=0); print(N,q,len(out)); [print(f'{a:6d} {a/60:7.2f}s {k:4d}  {nm}') for nm,a,k in shots]
