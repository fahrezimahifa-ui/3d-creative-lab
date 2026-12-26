"""River surface: two FFT wave tiles (wind chop + capillary), slopes only. slopes(t) -> two (512,512,4) float32 arrays (sx,sy,h,1)."""
import numpy as np
from scipy import fft as sf
N=512; G=9.81
class Waves:
    def __init__(s,seed=3,wind=5.2,dirdeg=200.,rms=(.052,.060)):
        rng=np.random.default_rng(seed); s.t=[]; d=np.array([np.cos(np.radians(dirdeg)),np.sin(np.radians(dirdeg))])
        for (L,lo,hi),r in zip(((83.,83.,.55),(6.1,2.2,.022)),rms):
            k=np.fft.fftfreq(N,1/N)*2*np.pi/L; kx,ky=np.meshgrid(k,k); K=np.hypot(kx,ky); K[0,0]=1; Lp=wind**2/G*.42; ph=np.exp(-1/(K*Lp)**2)/K**(4 if L>20 else 3.6); c=(kx*d[0]+ky*d[1])/K; ph*=(.12+.88*c**2)*np.where(c<0,.25,1.); ph*=(K>2*np.pi/lo*.99)*(np.exp(-(K*hi/2/np.pi)**2)); ph[0,0]=0
            z=(rng.standard_normal((N,N))+1j*rng.standard_normal((N,N)))*np.sqrt(ph/2); w=np.sqrt(G*K*(1+(K/364.)**2)); T=20*np.pi; w=np.round(w*T/2/np.pi)*2*np.pi/T   # loops every T s
            zm=np.conj(np.roll(np.flip(z),(1,1),(0,1))); sl=s._sl(z,zm,w,kx,ky,0.); q=r/np.sqrt((sl[...,0]**2+sl[...,1]**2).mean()); s.t.append((z*q,zm*q,w,kx,ky))
    @staticmethod
    def _sl(z,zm,w,kx,ky,t):
        h=z*np.exp(1j*w*t)+zm*np.exp(-1j*w*t); a=sf.ifft2(1j*kx*h-ky*h,workers=8)*N*N; o=np.ones((N,N,4),np.float32); o[...,0]=a.real; o[...,1]=a.imag; o[...,2]=sf.ifft2(h,workers=8).real*N*N; return o
    def __call__(s,t): return [s._sl(*q,t) for q in s.t]
