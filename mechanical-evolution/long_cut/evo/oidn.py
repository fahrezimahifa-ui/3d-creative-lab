"""Minimal ctypes binding for Open Image Denoise, sharing Vulkan memory with its HIP/CUDA device."""
import ctypes as C, os, importlib.util

_root = os.path.join(os.path.dirname(importlib.util.find_spec("pyoidn").origin), "oidn", "bin")
os.add_dll_directory(_root)
L = C.CDLL(os.path.join(_root, "OpenImageDenoise.dll"))
P, S, I, F, B, CS = C.c_void_p, C.c_size_t, C.c_int, C.c_float, C.c_bool, C.c_char_p
for name, res, args in [
    ("oidnNewDeviceByID", P, [I]), ("oidnCommitDevice", None, [P]), ("oidnGetDeviceError", I, [P, C.POINTER(CS)]),
    ("oidnGetDeviceInt", I, [P, CS]), ("oidnSetDeviceInt", None, [P, CS, I]),
    ("oidnNewSharedBufferFromWin32Handle", P, [P, I, P, P, S]), ("oidnNewBuffer", P, [P, S]),
    ("oidnNewFilter", P, [P, CS]), ("oidnSetFilterImage", None, [P, CS, P, I, S, S, S, S, S]),
    ("oidnSetFilterBool", None, [P, CS, B]), ("oidnSetFilterInt", None, [P, CS, I]), ("oidnSetFilterFloat", None, [P, CS, F]),
    ("oidnCommitFilter", None, [P]), ("oidnExecuteFilter", None, [P]), ("oidnSyncDevice", None, [P]),
    ("oidnGetNumPhysicalDevices", I, []), ("oidnGetPhysicalDeviceString", CS, [I, CS]),
    ("oidnReleaseBuffer", None, [P]), ("oidnReleaseFilter", None, [P]),
]:
    f = getattr(L, name); f.restype = res; f.argtypes = args

FLOAT3, HALF3 = 3, 259


class Denoiser:
    """Beauty + albedo + normal, all tightly described by (buffer, pixel stride)."""

    def __init__(self, gpu_name):
        ids = [i for i in range(L.oidnGetNumPhysicalDevices()) if L.oidnGetPhysicalDeviceString(i, b"name").decode() == gpu_name]
        self.dev = L.oidnNewDeviceByID(ids[0] if ids else 0)
        L.oidnCommitDevice(self.dev)
        self.check()

    def check(self):
        m = CS()
        if L.oidnGetDeviceError(self.dev, C.byref(m)):
            raise RuntimeError("OIDN: " + (m.value or b"?").decode())

    def share(self, handle, size):
        for flag in (1 << 2, 1 << 6, 1 << 7):     # opaque win32, d3d12 heap, d3d12 resource
            b = L.oidnNewSharedBufferFromWin32Handle(self.dev, flag, handle, None, size)
            m = CS()
            if L.oidnGetDeviceError(self.dev, C.byref(m)) == 0 and b:
                return b
        raise RuntimeError("OIDN cannot import the shared buffer: " + (m.value or b"").decode())

    def filter(self, w, h, color, albedo, normal, out, stride=16, quality=6, clean_aux=False):
        f = L.oidnNewFilter(self.dev, b"RT")
        for n, b in ((b"color", color), (b"albedo", albedo), (b"normal", normal), (b"output", out)):
            L.oidnSetFilterImage(f, n, b, FLOAT3, w, h, 0, stride, stride * w)
        L.oidnSetFilterBool(f, b"hdr", True)
        L.oidnSetFilterInt(f, b"maxMemoryMB", 1500)     # tiles internally: 4K then fits beside other GPU programs
        L.oidnSetFilterBool(f, b"cleanAux", clean_aux)
        L.oidnSetFilterInt(f, b"quality", quality)
        L.oidnCommitFilter(f)
        self.check()
        return f

    def run(self, f):
        L.oidnExecuteFilter(f)
        self.check()
