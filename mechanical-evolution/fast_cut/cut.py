"""python cut.py OUTDIR [--w 1920] [--shots a,b] [--workers 3] : renders the edit from the full quality clips, one file per shot, then joins it."""
import sys, os, argparse, subprocess, time, numpy as np, numba as nb, imageio_ffmpeg as iio
import edl
FF = iio.get_ffmpeg_exe()
LUT = ((np.arange(256) / 255.) ** 2.2).astype(np.float32); ENC = (255 * np.linspace(0, 1, 16385) ** (1 / 2.2)).astype(np.float32)
@nb.njit(parallel=True, fastmath=True, cache=True)
def mix(fr, w, L):
    n, H, W, _ = fr.shape; o = np.zeros((H, W, 3), np.float32)
    for y in nb.prange(H):
        for k in range(n):
            if w[k] > 0:
                for x in range(W):
                    for c in range(3): o[y, x, c] += w[k] * L[fr[k, y, x, c]]
    return o
def taps(n, z, c, off):
    """Catmull-Rom weights for a crop of size n/z around c (pixels)"""
    p = (np.arange(n) + .5 - n / 2) / z + c + off - .5; i = np.floor(p).astype(np.int64); f = p - i; w = np.stack([-.5 * f + f * f - .5 * f ** 3, 1 - 2.5 * f * f + 1.5 * f ** 3, .5 * f + 2 * f * f - 1.5 * f ** 3, -.5 * f * f + .5 * f ** 3], 1).astype(np.float32); return np.clip(i[:, None] + np.arange(-1, 3), 0, n - 1), w
@nb.njit(parallel=True, fastmath=True, cache=True)
def warp(a, ix, wx, iy, wy, o, g):
    H, W, _ = a.shape; t = np.empty((H, W, 3), np.float32)
    for y in nb.prange(H):
        for x in range(W):
            for c in range(3): t[y, x, c] = a[y, ix[x, 0], c] * wx[x, 0] + a[y, ix[x, 1], c] * wx[x, 1] + a[y, ix[x, 2], c] * wx[x, 2] + a[y, ix[x, 3], c] * wx[x, 3]
    for y in nb.prange(H):
        for x in range(W):
            for c in range(3): o[y, x, c] += g * (t[iy[y, 0], x, c] * wy[y, 0] + t[iy[y, 1], x, c] * wy[y, 1] + t[iy[y, 2], x, c] * wy[y, 2] + t[iy[y, 3], x, c] * wy[y, 3])
@nb.njit(parallel=True, fastmath=True, cache=True)
def finish(a, sh, gain, E, out):
    H, W, _ = a.shape
    for y in nb.prange(H):
        y0, y1 = max(y - 1, 0), min(y + 1, H - 1)
        for x in range(W):
            x0, x1 = max(x - 1, 0), min(x + 1, W - 1)
            for c in range(3):
                v = a[y, x, c]
                if sh > 0:
                    m = (a[y0, x, c] + a[y1, x, c] + a[y, x0, c] + a[y, x1, c]) * .25; d = (v - m) * sh; q = .25 * v + .004; v += min(max(d, -q), q)
                v *= gain; v = v if v < .82 else .82 + .18 * (1 - np.exp(-(v - .82) / .18)) if gain > 1 else v
                out[y, x, c] = np.uint8(E[int(min(max(v, 0.), 1.) * 16384)] + .5)
def reader(a, b, W, H):
    for f, s, k in edl.I['clips']:
        lo, hi = max(a, s), min(b, s + k)
        if lo >= hi: continue
        p = subprocess.Popen([FF, '-v', 'error', '-threads', '3', '-i', edl.os.path.join(os.path.dirname(os.path.abspath(edl.__file__)), f), '-vf', f"trim=start_frame={lo - s}:end_frame={hi - s}" + (f",scale={W}:{H}:flags=area" if W != 1920 else ''), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        for q in range(lo, hi):
            d = p.stdout.read(W * H * 3)
            if len(d) != W * H * 3: raise RuntimeError(f'short read {f} {q}')
            yield q, np.frombuffer(d, np.uint8).reshape(H, W, 3)
        p.stdout.close(); p.terminate(); p.wait()
def frames(s, W, i0, i1):
    """linear light pictures i0..i1 of a shot; past its end the tape simply runs on (for the melts)"""
    H = W * 9 // 16; n = s['n']; tp = lambda x: s['tape'](min(x, n)) + max(x - n, 0) * (s['tape'](n) - s['tape'](n - 1)); c = np.array([float(tp(x)) for x in range(i0, i1 + 1)]); rd = reader(int(np.floor(c[0] + 1e-6)), int(np.ceil(c[-1] - 1e-6)), W, H); buf = {}; kicks = [(np.interp(f, s['tape'](np.arange(n + 1)), np.arange(n + 1)), g) for nm, f, g in edl.KICK if nm == s['name']]
    for i in range(i0, i1):
        lo, hi = c[i - i0], c[i - i0 + 1]; fs = list(range(int(np.floor(lo + 1e-6)), max(int(np.ceil(hi - 1e-6)), int(np.floor(lo + 1e-6)) + 1)))
        while fs[-1] not in buf: q, fr = next(rd); buf[q] = fr
        for q in [q for q in buf if q < fs[0]]: del buf[q]
        w = np.array([max(min(q + 1, hi) - max(q, lo), 0) for q in fs], np.float32); w /= w.sum(); im = mix(np.stack([buf[q] for q in fs]), w, LUT)
        z0, z1 = [edl.zoom(s, x) + max(x - n, 0) * (edl.zoom(s, n) - edl.zoom(s, n - 1)) for x in (i, i + 1)]; K = int(np.clip(np.ceil(abs(z1[0] / z0[0] - 1) * W / 2 / 2.5), 1, 9)); dx = dy = 0.; gain = 1.; kz = 0.
        for tk, g in kicks:
            u = i - tk
            if u >= 0: d = np.exp(-u / 7.) * g; dx += np.sin(u * 1.9) * d * .0085 * W; dy += np.cos(u * 2.3) * d * .0075 * W; gain += .45 * g * np.exp(-u / 2.6); kz += .028 * g * np.exp(-u / 12.)
        o = np.zeros((H, W, 3), np.float32)
        for j in range(K):
            z = z0 + (z1 - z0) * ((j + .5) / K); m = z[0] * (1 + kz); cx, cy = [np.clip(v, .5 / m, 1 - .5 / m) if m > 1 else .5 for v in z[1:]]; px = np.clip(cx * W + dx, .5 * W / m, W - .5 * W / m); py = np.clip(cy * H + dy, .5 * H / m, H - .5 * H / m); warp(im, *taps(W, m, px, 0.), *taps(H, m, py, 0.), o, 1. / K)
        yield o, gain, float(np.clip((z1[0] - 1) * 2.2, 0, .55))
def shot(s, W, out, crf):
    H = W * 9 // 16; n = s['n']; dst = f"{out}/{s['a']:05d}.mp4"
    if os.path.exists(dst): return 0
    e = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', dst + '.part.mp4'], stdin=subprocess.PIPE)
    X = edl.MELT.get(s['name'], 0); prev = edl.SHOTS[edl.SHOTS.index(s) - 1]; tail = frames(prev, W, prev['n'], prev['n'] + X) if X else None
    for i, (o, gain, sh) in enumerate(frames(s, W, 0, n)):
        if i < X: u = (i + 1) / (X + 1); u = u * u * (3 - 2 * u); o = (o ** (1 / 2.2) * u + np.maximum(next(tail)[0], 0) ** (1 / 2.2) * (1 - u)) ** 2.2 if o.min() >= 0 else (np.maximum(o, 0) ** (1 / 2.2) * u + np.maximum(next(tail)[0], 0) ** (1 / 2.2) * (1 - u)) ** 2.2; o = o.astype(np.float32)
        out8 = np.empty((H, W, 3), np.uint8); fade = np.clip((n - i) / 60., 0, 1) ** 1.6 if s is edl.SHOTS[-1] else np.clip((i + 1) / 24., 0, 1) if s is edl.SHOTS[0] else 1.
        finish(o, sh if W == 1920 else 0., float(gain * fade), ENC, out8); e.stdin.write(out8.tobytes())
    e.stdin.close(); assert e.wait() == 0; os.replace(dst + '.part.mp4', dst); return n
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('out'); p.add_argument('--w', type=int, default=1920); p.add_argument('--shots'); p.add_argument('--part', default='0/1'); p.add_argument('--threads', type=int, default=4); p.add_argument('--crf', type=int, default=11); a = p.parse_args()
    nb.set_num_threads(a.threads); os.makedirs(a.out, exist_ok=True); i, k = map(int, a.part.split('/')); L = [s for s in edl.SHOTS if not a.shots or s['name'] in a.shots.split(',')][i::k]; t0 = time.time(); n = sum(shot(s, a.w, a.out, a.crf) for s in L); print(f'part {a.part}: {len(L)} shots, {n} frames, {time.time() - t0:.0f} s', flush=True)
