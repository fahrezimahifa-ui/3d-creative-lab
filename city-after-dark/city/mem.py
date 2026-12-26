"""Free system memory, own memory, and polite scheduling without extra packages (Windows)."""
import ctypes
class _MS(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(q,ctypes.c_ulonglong) for q in ('tot','avail','a','b','c','d','e')]
class _PM(ctypes.Structure): _fields_=[('cb',ctypes.c_ulong),('pf',ctypes.c_ulong)]+[(q,ctypes.c_size_t) for q in ('peak','ws','a','b','c','d','pagefile','peakpf')]
class _LI(ctypes.Structure): _fields_=[('cb',ctypes.c_uint),('t',ctypes.c_uint)]
def free(): m=_MS(); m.n=ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail
def rss():
    p=_PM(); p.cb=ctypes.sizeof(p); k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=ctypes.c_void_p; f=k.K32GetProcessMemoryInfo; f.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_ulong]; f(k.GetCurrentProcess(),ctypes.byref(p),p.cb); return max(p.ws,p.pagefile)
def idle():
    """seconds since the last key press or mouse move of the person at the machine"""
    l=_LI(); l.cb=ctypes.sizeof(l); ctypes.windll.user32.GetLastInputInfo(ctypes.byref(l)); return ((ctypes.windll.kernel32.GetTickCount()-l.t)&0xffffffff)/1000.
_state=[None]
def polite(away=240.):
    """This process only. Nobody at the keyboard: this thread and its graphics work go slightly ahead of idle web pages. Somebody working: back to normal. Returns the state."""
    k=ctypes.windll.kernel32; g=ctypes.windll.gdi32; a=idle()>away
    if a!=_state[0]:
        k.GetCurrentThread.restype=ctypes.c_void_p; k.GetCurrentProcess.restype=ctypes.c_void_p; k.SetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()),1 if a else 0)
        f=g.D3DKMTSetProcessSchedulingPriorityClass; f.argtypes=[ctypes.c_void_p,ctypes.c_int]; f.restype=ctypes.c_long; r=f(k.GetCurrentProcess(),3 if a else 2); _state[0]=a; print('nobody at the PC: render goes slightly ahead' if a else 'somebody at the PC: render at normal priority','(status %x)'%(r&0xffffffff),flush=True)
    return a
