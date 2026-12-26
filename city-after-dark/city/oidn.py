"""Open Image Denoise through ctypes, using the DLLs that ship with Blender 5.x. Set OIDN_DIR to use another copy."""
import ctypes as C, glob, os, numpy as np
DIR=os.environ.get("OIDN_DIR") or next(iter(sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.shared"),reverse=True)),"")
class Oidn:
    def __init__(s,w,h,dev=4):
        if not os.path.exists(os.path.join(DIR,"OpenImageDenoise.dll")): raise SystemExit("OpenImageDenoise.dll not found. Install Blender 5.x or set OIDN_DIR to the bin folder of an OIDN 2 release.")
        os.add_dll_directory(DIR); L=C.WinDLL(os.path.join(DIR,'OpenImageDenoise.dll')); s.L=L; P=C.c_void_p
        for n,r,a in (('oidnNewDevice',P,[C.c_int]),('oidnCommitDevice',None,[P]),('oidnGetDeviceError',C.c_int,[P,C.POINTER(C.c_char_p)]),('oidnNewBuffer',P,[P,C.c_size_t]),('oidnWriteBuffer',None,[P,C.c_size_t,C.c_size_t,P]),('oidnReadBuffer',None,[P,C.c_size_t,C.c_size_t,P]),('oidnNewFilter',P,[P,C.c_char_p]),('oidnSetFilterImage',None,[P,C.c_char_p,P,C.c_int,C.c_size_t,C.c_size_t,C.c_size_t,C.c_size_t,C.c_size_t]),('oidnSetFilterBool',None,[P,C.c_char_p,C.c_bool]),('oidnSetFilterInt',None,[P,C.c_char_p,C.c_int]),('oidnCommitFilter',None,[P]),('oidnExecuteFilter',None,[P])):
            f=getattr(L,n); f.restype=r; f.argtypes=a
        s.dev=None
        for d in (dev,1):
            D=L.oidnNewDevice(d); L.oidnCommitDevice(D); e=C.c_char_p(); c=L.oidnGetDeviceError(D,C.byref(e))
            if c==0: s.dev=D; s.kind={4:'HIP',1:'CPU'}[d]; break
            print('oidn device',d,'failed:',e.value)
        s.w,s.h=w,h; n=w*h*12; s.b=[L.oidnNewBuffer(s.dev,n) for _ in range(4)]; s.f=L.oidnNewFilter(s.dev,b'RT')
        for k,b in zip((b'color',b'albedo',b'normal',b'output'),s.b): L.oidnSetFilterImage(s.f,k,b,3,w,h,0,0,0)
        L.oidnSetFilterBool(s.f,b'hdr',True); L.oidnCommitFilter(s.f); s.err()
    def err(s):
        e=C.c_char_p(); c=s.L.oidnGetDeviceError(s.dev,C.byref(e))
        if c: raise RuntimeError(e.value)
    def __call__(s,col,alb,nrm):
        for b,a in zip(s.b,(col,alb,nrm)):
            a=np.ascontiguousarray(a,np.float32); s.L.oidnWriteBuffer(b,0,a.nbytes,a.ctypes.data)
        s.L.oidnExecuteFilter(s.f); o=np.empty((s.h,s.w,3),np.float32); s.L.oidnReadBuffer(s.b[3],0,o.nbytes,o.ctypes.data); s.err(); return o
class OidnHalf(Oidn):
    """same network and settings, input and output as half4 rows (8 bytes per pixel), so nothing is converted on the CPU"""
    def __init__(s,w,h,dev=4):
        Oidn.__init__(s,w,h,dev); L=s.L; L.oidnReleaseFilter.argtypes=[C.c_void_p]; L.oidnReleaseBuffer.argtypes=[C.c_void_p]; L.oidnReleaseFilter(s.f); [L.oidnReleaseBuffer(b) for b in s.b]
        s.b=[L.oidnNewBuffer(s.dev,w*h*8) for _ in range(4)]; s.f=L.oidnNewFilter(s.dev,b'RT')
        for k,b in zip((b'color',b'albedo',b'normal',b'output'),s.b): L.oidnSetFilterImage(s.f,k,b,259,w,h,0,8,w*8)
        L.oidnSetFilterBool(s.f,b'hdr',True); L.oidnCommitFilter(s.f); s.err()
    def __call__(s,col,alb,nrm):
        for b,a in zip(s.b,(col,alb,nrm)): a=np.ascontiguousarray(a); s.L.oidnWriteBuffer(b,0,a.nbytes,a.ctypes.data)
        s.L.oidnExecuteFilter(s.f); o=np.ones((s.h,s.w,4),np.float16); s.L.oidnReadBuffer(s.b[3],0,o.nbytes,o.ctypes.data); s.err(); return o

class OidnClean(OidnHalf):
    """first cleans the two helper pictures (colour and direction of the surfaces), then tells the main filter that they are exact: keeps thin lines and texture sharp"""
    def __init__(s,w,h,dev=4):
        OidnHalf.__init__(s,w,h,dev); L=s.L; L.oidnReleaseFilter(s.f); s.pre=[]; s.c=[L.oidnNewBuffer(s.dev,w*h*8) for _ in range(2)]
        for name,i in ((b'albedo',1),(b'normal',2)):
            f=L.oidnNewFilter(s.dev,b'RT'); L.oidnSetFilterImage(f,name,s.b[i],259,w,h,0,8,w*8); L.oidnSetFilterImage(f,b'output',s.c[i-1],259,w,h,0,8,w*8); L.oidnCommitFilter(f); s.pre.append(f); s.err()
        s.f=L.oidnNewFilter(s.dev,b'RT')
        for k,b in zip((b'color',b'albedo',b'normal',b'output'),(s.b[0],s.c[0],s.c[1],s.b[3])): L.oidnSetFilterImage(s.f,k,b,259,w,h,0,8,w*8)
        L.oidnSetFilterBool(s.f,b'hdr',True); L.oidnSetFilterBool(s.f,b'cleanAux',True); L.oidnCommitFilter(s.f); s.err()
    def __call__(s,col,alb,nrm):
        for b,a in zip(s.b,(col,alb,nrm)): a=np.ascontiguousarray(a); s.L.oidnWriteBuffer(b,0,a.nbytes,a.ctypes.data)
        for f in s.pre: s.L.oidnExecuteFilter(f)
        s.L.oidnExecuteFilter(s.f); o=np.ones((s.h,s.w,4),np.float16); s.L.oidnReadBuffer(s.b[3],0,o.nbytes,o.ctypes.data); s.err(); return o
