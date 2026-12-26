"""Frames to video. python tools/encode.py full | phone   frames from out/frames (or SRC=...), sound from cache/mus/escape.wav (made by tools/mix.py)."""
import os,subprocess,sys
SRC=os.environ.get('SRC','out/frames'); N=1440; F=N/24; T=os.environ.get('THREADS','4')
TAG=os.environ.get('TAG',''); OUT=dict(full=f'out/city_after_dark{TAG}_1080p.mp4',phone=f'out/city_after_dark{TAG}_phone.mp4')
def miss(): return [k for k in range(N) if not os.path.exists(f'{SRC}/f{k:05d}.png')]
def ff(*a): print(' '.join(a)[:400],flush=True); return subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','warning','-threads',T,*a],creationflags=0x08000000|0x4000,stdin=subprocess.DEVNULL).returncode   # never opens a window, runs behind other programs
COL=['-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']; IN=['-framerate','24','-i',f'{SRC}/f%05d.png','-i','cache/mus/escape.wav']; VF=f'fade=t=out:st={F-.6:.3f}:d=0.6,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p'; AU=['-c:a','aac','-ar','48000']
if __name__=='__main__':
    m=miss(); print(N,'frames, missing',len(m),m[:8]); assert not m; k=sys.argv[1]
    if k=='full': r=ff(*IN,'-vf',VF,'-c:v','libx264','-preset','slow','-crf','13','-threads',T,'-profile:v','high','-level','4.2','-x264-params','aq-mode=3:deblock=-2,-2:psy-rd=1.0,0.15',*COL,*AU,'-b:a','320k','-movflags','+faststart','-t',f'{F:.3f}',OUT[k])
    else:   # two passes at the highest rate that still fits a 30 MB message
        b=['-c:v','libx264','-preset','slow','-b:v','3650k','-maxrate','9000k','-bufsize','9000k','-threads',T,'-profile:v','high','-level','4.2','-x264-params','aq-mode=3:deblock=-1,-1',*COL]
        r=ff(*IN,'-vf',VF,*b,'-pass','1','-passlogfile','cache/v2pass'+TAG,'-an','-f','null','NUL') or ff(*IN,'-vf',VF,*b,'-pass','2','-passlogfile','cache/v2pass'+TAG,*AU,'-b:a','160k','-movflags','+faststart','-t',f'{F:.3f}',OUT[k])
    print('return',r,os.path.getsize(OUT[k])/1e6,'MB'); sys.exit(r)
