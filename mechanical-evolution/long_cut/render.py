"""Render the film.
  python render.py preview            800x450 at 30 fps, quick
  python render.py assemble-preview   joins it with the soundtrack -> work/preview.mp4
  python render.py final              1920x1080, 60 fps, resumable (--size 3840 for 4K)
  python render.py assemble           checks, scores and encodes -> LONG_CUT_1080p60.mp4 (--size 3840 for 4K; give the same --tall or --fps30 as the render)
  --tall     1080x1350, reframed shot by shot for phones
  --fps30    30 frames a second with its own, longer motion blur
  options: --shots a,b  --size W  --spp N  --sub N  --out DIR  --part i/n
Every shot is written as short visually lossless segments; finished segments are skipped, so an interrupted render resumes."""
import argparse, os, shutil, subprocess, sys, threading, queue, time
import numpy as np, imageio_ffmpeg
TALL = "--tall" in sys.argv; FPS_OUT = 30 if "--fps30" in sys.argv or "preview" in " ".join(sys.argv[1:2]) else 60
os.environ["EVO_TALL"] = "1" if TALL else "0"; os.environ["EVO_STEP"] = str(60 // FPS_OUT); os.environ["EVO_SHUTTER"] = ".5" if FPS_OUT == 60 else "1.0"     # half the frame time either way; set before the workers start
from film import Film, CUTS as SHOTS, FPS
from stage import Stager
FF = imageio_ffmpeg.get_ffmpeg_exe(); SEG = 60


def writer(path, w, h, crf, preset, fps):
    return subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
                             "-g", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", path], stdin=subprocess.PIPE)


def seglist(out, st=1):
    return [(f"{out}/{k:05d}.mp4", len(range(k, min(k + SEG, round(q["b"] * FPS)), st))) for q in SHOTS for k in range(round(q["a"] * FPS), round(q["b"] * FPS), SEG)]


def frames(p):
    e = subprocess.run([FF, "-hide_banner", "-i", p, "-map", "0:v:0", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True).stderr; return int(e.rsplit("frame=", 1)[1].split()[0]) if "frame=" in e else 0


def assemble(out, dst, st, final):
    """Check every segment, synthesise the soundtrack, join both."""
    L = seglist(out, st); bad = [p for p, n in L if not os.path.exists(p) or frames(p) != n]
    if bad: raise SystemExit("missing or incomplete segments, render again: " + ", ".join(bad))
    from evo import audio as audio
    fps = FPS // st; t0 = sum(n for _, n in L) / fps - .2      # the camera is at rest here: dissolve to the opening frame so the loop has no seam
    loop = ["-i", L[0][0], "-filter_complex", f"[2:v]trim=end_frame=1,loop=loop=-1:size=1:start=0,setpts=N/({fps}*TB),format=yuva420p,fade=t=in:st={t0:.4f}:d={.2 - 1 / fps:.4f}:alpha=1[o];[0:v][o]overlay=shortest=1:format=yuv420:enable='gte(t,{t0:.4f})'[v]", "-map", "[v]"]
    audio.render("work/score.wav"); open(out + "/list.txt", "w").writelines(f"file '{os.path.basename(p)}'\n" for p, _ in L); src = [FF, "-y", "-loglevel", "error", "-stats", "-f", "concat", "-safe", "0", "-i", out + "/list.txt", "-i", "work/score.wav", *(loop if final else ["-map", "0:v"]), "-map", "1:a"]; bt = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]; aac = ["-c:a", "aac", "-b:a", "320k"]; run = lambda *a: subprocess.run([*src, *a], check=True)
    if not final: run("-c:v", "copy", *aac, dst); return
    if "2160" in dst: run("-c:v", "libx265", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-tag:v", "hvc1", "-x265-params", "log-level=error:aq-mode=3:colorprim=bt709:transfer=bt709:colormatrix=bt709", *bt, *aac, dst)
    else: run("-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", *bt, *aac, dst)


def gentle():
    """Stay out of the way of everything else on this computer: low priority, and wait while memory or disk is short."""
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)      # below normal, inherited by ffmpeg
    class M(ctypes.Structure): _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ("tot", "free", "ptot", "pfree", "vtot", "vfree", "x")]
    def free(): m = M(); m.n = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.free
    return free


def main():
    p = argparse.ArgumentParser(); p.add_argument("mode"); p.add_argument("--tall", action="store_true"); p.add_argument("--fps30", action="store_true"); p.add_argument("--shots"); p.add_argument("--size", type=int); p.add_argument("--spp", type=int); p.add_argument("--sub", type=int); p.add_argument("--out"); p.add_argument("--part", default="0/1"); p.add_argument("--step", type=int); p.add_argument("--workers", type=int, default=5); a = p.parse_args()
    fin = a.mode == "final"; st = a.step or 60 // FPS_OUT; W = a.size or ((480 if TALL else 800) if "preview" in a.mode else 1080 if TALL else 1920); H = W * 5 // 4 if TALL else W * 9 // 16; tag = "_tall" * TALL + "_30" * (FPS_OUT == 30); spp = a.spp or (24 if fin else 8); sub = a.sub or (24 if fin else 8); out = a.out or ("work/preview" + "_tall" * TALL if "preview" in a.mode else f"work/cut{H}{tag}"); os.makedirs(out, exist_ok=True); crf, preset = (11, "veryfast") if fin else (17, "veryfast")
    if a.mode == "assemble": return assemble(out, "LONG_CUT_" + (f"{W}x{H}_4x5" if TALL else f"{H}p") + ("_" * TALL) + f"{FPS_OUT}.mp4", st, True)
    if a.mode == "assemble-preview": return assemble(out, f"work/preview{'_tall' * TALL}.mp4", 2, False)
    f = None; segs = []; free = gentle()
    for q in SHOTS:
        n0, n1 = round(q["a"] * FPS), round(q["b"] * FPS)
        for k in range(n0, n1, SEG): segs.append((q, k, min(k + SEG, n1), k == n0))
    i, n = map(int, a.part.split("/")); segs = [s for j, s in enumerate(segs) if not a.shots or s[0]["name"] in a.shots.split(";" if ";" in a.shots else ",")]; L = len(segs); segs = segs[L * i // n:L * (i + 1) // n]; t0 = time.time(); done = 0
    segs = [s for s in segs if not os.path.exists(f"{out}/{s[1]:05d}.mp4")]; S = None; planned = -1; waited = 0.
    follows = lambda j: j > 0 and segs[j - 1][0] is segs[j][0] and segs[j - 1][2] == segs[j][1]                  # the previous segment ran straight into this one
    todo = lambda j: range(segs[j][1] - (0 if segs[j][3] or follows(j) else 6), segs[j][2], st)                  # after a gap the temporal filter warms up over six unseen frames
    for j, (q, k0, k1, first) in enumerate(segs):
        path = f"{out}/{k0:05d}.mp4"
        while shutil.disk_usage(".").free < (3e9 if fin else 5e8) or free() < 2.5e9: print("memory or disk nearly full, waiting", flush=True); time.sleep(20)
        f = f or Film(W, H); S = S or Stager(a.workers, 2); wr = writer(path + ".part.mp4", W, H, crf, preset, FPS // st); Q = queue.Queue(4); bad = []
        def pump():
            while (b := Q.get()) is not None:
                try:
                    if not bad: wr.stdin.write(b)
                except OSError as e: bad.append(str(e))      # keep draining, the main thread reports it
        f.ready(q["world"])
        while planned < j or planned + 1 < len(segs) and planned < j + 1 and segs[planned + 1][0]["world"] == q["world"] and (follows(planned + 1) or segs[planned + 1][3]): planned += 1; S.plan(todo(planned), (f.lib, f.static, f.dyn))     # look past the end of this segment
        th = threading.Thread(target=pump, daemon=True); th.start()
        for i, m in enumerate(todo(j)):
            t1 = time.time()
            try: sc = S.get(m)
            except SystemExit: Q.put(None); wr.kill(); raise
            waited += time.time() - t1; sc["cut"] = i == 0 and not follows(j); im = f.e.render(sc, m, spp, sub)
            if m >= k0: Q.put(im.tobytes()); done += 1
        Q.put(None); th.join(); wr.stdin.close()
        if wr.wait() or bad: raise SystemExit(f"encoding {path} failed ({bad or 'see ffmpeg message'}); the segment is not kept, run again to resume")
        for k in range(60):                              # a virus scanner may hold the new file for a moment
            try: os.replace(path + ".part.mp4", path); break
            except PermissionError:
                if k == 59: raise
                time.sleep(.5)
        print(f"{q['name']:<24}{k0 / FPS:6.2f}s  {done} frames  {(time.time() - t0) / max(done, 1):.2f} s/frame  (GPU waited {waited / max(done, 1):.2f})", flush=True)
    if S: S.close()


def supervise():
    """Run the render in a child process and start it again if the graphics driver drops it; finished segments are kept."""
    fails = 0; t = time.time()
    while (r := subprocess.run([sys.executable, *sys.argv], env={**os.environ, "EVO_CHILD": "1"}).returncode) == 75 and fails < 12:
        fails = 1 if time.time() - t > 600 else fails + 1; t = time.time() + 30; print(f"graphics device lost, resuming in 30 s ({fails})", flush=True); time.sleep(30)
    sys.exit(r)


if __name__ == "__main__":
    if sys.argv[1:2] != ["final"]: main()
    elif not os.environ.get("EVO_CHILD"): supervise()
    else:
        try: main()
        except RuntimeError:                              # a lost device can hang the normal shutdown, so leave at once
            import traceback, multiprocessing
            traceback.print_exc(); sys.stderr.flush(); sys.stdout.flush()
            for c in multiprocessing.active_children(): c.terminate()
            os._exit(75)
