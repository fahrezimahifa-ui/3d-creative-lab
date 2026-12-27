"""Stages film frames ahead of the GPU in several worker processes. The arithmetic is that of Film.scene; only where it runs differs."""
import os, sys, pickle, queue, threading
import multiprocessing as mp
from multiprocessing import shared_memory as shm


THREADS = "NUMBA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"


def _work(tasks, done):
    if sys.platform == "win32":
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
    from film import Film, FPS
    f = Film.__new__(Film); f.last = None; f.world = None; held = {}; f.ready = lambda w: None
    while (job := tasks.get()) is not None:
        n, slot, (f.lib, f.static, f.dyn) = job
        try:
            sc, q = f.scene(n / FPS); bufs = []; head = pickle.dumps(sc, protocol=5, buffer_callback=bufs.append); raw = [b.raw() for b in bufs]; size = sum(r.nbytes + 64 for r in raw) + 64
            m = held.get(slot)
            if m is None or m.size < size:
                if m is not None: m.close()
                gen = held.get(("g", slot), 0) + 1; held["g", slot] = gen; m = held[slot] = shm.SharedMemory(create=True, size=int(size * 1.3) + 4096, name=f"evo{os.getpid()}_{slot}_{gen}")
            at = 0; spans = []
            for r in raw: m.buf[at:at + r.nbytes] = r; spans.append((at, r.nbytes)); at = (at + r.nbytes + 63) & ~63
            done.put((n, head, m.name, spans, None)); del raw, bufs, sc
        except Exception as e:
            import traceback; done.put((n, None, None, None, f"{e}\n{traceback.format_exc()}"))
    for k, m in held.items():
        if not isinstance(k, tuple): m.close()


class Stager:
    """get(n) returns the scene of frame n; plan(frames, bank) says what comes next. A result stays valid until the next-but-one get."""
    def __init__(s, workers=5, threads=2, ahead=2):
        env = {k: os.environ.get(k) for k in THREADS}; os.environ.update({k: str(threads) for k in THREADS})     # read by the maths libraries when a worker starts
        c = mp.get_context("spawn"); s.done = c.Queue(); s.q = [c.Queue() for _ in range(workers)]; s.p = [c.Process(target=_work, args=(q, s.done), daemon=True) for q in s.q]; [p.start() for p in s.p]; [os.environ.pop(k) if v is None else os.environ.__setitem__(k, v) for k, v in env.items()]
        s.ahead = ahead; s.free = [(w, (w, k)) for k in range(ahead) for w in range(workers)]; s.todo = []; s.at = {}; s.ready = {}; s.maps = {}; s.use = []
    def plan(s, frames, bank): s.todo += [(n, bank) for n in frames]; s._feed()
    def _feed(s):
        while s.free and s.todo: n, b = s.todo.pop(0); w, slot = s.free.pop(0); s.at[n] = (w, slot); s.q[w].put((n, slot[1], b))
    def get(s, n):
        while len(s.use) > 1: s.free.append(s.at.pop(s.use.pop(0))); s._feed()
        while n not in s.ready:
            try: r = s.done.get(timeout=5)
            except queue.Empty:
                if any(not p.is_alive() for p in s.p): raise SystemExit("a staging worker stopped, run again to resume")
                continue
            s.ready[r[0]] = r[1:]
        head, name, spans, err = s.ready.pop(n)
        if err: raise SystemExit(f"frame {n} cannot be staged: {err}")
        w = s.at[n]; m = s.maps.get(w)
        if m is None or m.name != name: m = s.maps[w] = shm.SharedMemory(name=name)
        s.use.append(n); return pickle.loads(head, buffers=[m.buf[a:a + b] for a, b in spans])
    def close(s): [q.put(None) for q in s.q]; [p.join(10) for p in s.p]; [p.terminate() for p in s.p if p.is_alive()]
