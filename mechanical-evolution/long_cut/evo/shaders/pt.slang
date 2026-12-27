#include "common.slang"
// Path tracer: hardware ray queries, GGX + diffuse + thin translucency, sun/sphere-light NEE, marched participating media.
RaytracingAccelerationStructure tlas;
StructuredBuffer<Vertex> verts; StructuredBuffer<uint> indices;
StructuredBuffer<Inst> insts; StructuredBuffer<MeshInfo> meshes;
StructuredBuffer<Light> lights; StructuredBuffer<Puff> puffs;
Texture2D<float4> env; Texture2D<float4> viewEnv; Texture2D<float4> waterA; Texture2D<float4> waterB;
RWStructuredBuffer<float4> accC; RWStructuredBuffer<float4> accA; RWStructuredBuffer<float4> accN; RWStructuredBuffer<float4> accM;

struct Cam { float3 p; float focus; float3 x; float aperture; float3 y; float tanX; float3 z; float tanY; };
struct Frame {
    Cam c0, c1, prev;                 // shutter open, shutter close, previous frame (for reprojection)
    uint2 res; uint frame; uint spp;
    uint sampleBase; float subTime; uint nLights; uint nPuffs;
    float3 fogCol; float fogD;
    float3 fogAmb; float fogH;
    float3 wind; float fogY;
    float fogNoise; float fogScale; float fogG; float fogMax;
    float underwater; float waterY; float shutter; float clampI;
    float3 waterAbs; float caustic;
    float3 deep; float wetY;
    float3 sandCol; float ripple;
    float time; uint bounces; float tileA; float foamAmt; float tileB; float3 wake;
    float puffShade; float marchN; float2 spare; float4 storm0; float4 storm1;      // dust that shades itself; steps through the air (0: the usual 14)
};
ConstantBuffer<Frame> F; ConstantBuffer<Sky> sky;

static const uint M_PORC = 0, M_BRASS = 1, M_GUN = 2, M_CHROME = 3, M_ORANGE = 4, M_COPPER = 5, M_RUBBER = 6, M_CORNEA = 7, M_IRIS = 8, M_GRAIN = 9,
    M_ROCK = 10, M_DUNE = 11, M_BEACH = 12, M_OCEAN = 13, M_BASALT = 14, M_TPORC = 15, M_TSTEEL = 16, M_DROP = 17, M_MOSS = 18, M_EMIT = 19,
    M_SAIL = 20, M_SEABED = 21, M_TSAIL = 22, M_FOAM = 23, M_TBRASS = 24, M_BUBBLE = 25, M_TORANGE = 26, M_LAMP = 27, M_RUST = 28, M_SURGE = 29, M_BED = 30, M_MIRROR = 31;

struct Surf { float3 alb; float metal; float3 n; float rough; float3 emit; float trans; float f0; uint delta; };

float2 envUV(float3 d) { float u = atan2(d.x, d.z) / (2 * PI); float y = sign(d.y) * sqrt(abs(d.y)); return float2(frac(u + 1), (1 - y) * .5); }
float3 skyRad(float3 d, bool primary, bool disc) {
    float4 e = 0; bool done = false;
    if (primary) { float3 q = float3(dot(d, F.c0.x), dot(d, F.c0.y), dot(d, F.c0.z)); if (q.z > 0) { float2 s = float2(q.x / F.c0.tanX, -q.y / F.c0.tanY) / q.z / 1.12; if (all(abs(s) < .998)) { e = viewEnv.SampleLevel(clampS, s * .5 + .5, 0); done = true; } } }
    if (!done) e = env.SampleLevel(wrapS, envUV(d), 0);
    float3 c = e.rgb;
    if (sky.moonR > 0) c += e.a * moonShade(sky, d);
    if (disc) { float s = dot(d, sky.sunDir); float cs = cos(sky.sunSize); if (s > cs) c += e.a * sky.sunCol / (2 * PI * (1 - cs)); }
    return c;
}

float3 gradN(float3 p, float f) { float e = .012 / f; float a = N(p * f).r; return float3(N((p + float3(e, 0, 0)) * f).r - a, N((p + float3(0, e, 0)) * f).r - a, N((p + float3(0, 0, e)) * f).r - a) / e; }
float3 gradG(float3 p, float f) { float e = .006 / f; float a = N(p * f).g; return float3(N((p + float3(e, 0, 0)) * f).g - a, N((p + float3(0, e, 0)) * f).g - a, N((p + float3(0, 0, e)) * f).g - a) / e; }
float3 bump(float3 n, float3 g, float k) { return normalize(n - k * (g - n * dot(g, n))); }

// Machined panel seams, access hatches and fasteners laid over the dominant face plane.
float4 panels(float3 p, float3 n, float s, float seed) {   // xy = tangent-space slope on the plane, z = seam darkness, w = plate id
    float3 a = abs(n); float2 q = a.x > a.y && a.x > a.z ? p.zy : (a.y > a.z ? p.xz : p.xy); q = q * s + seed * 17.3;
    float2 slope = 0; float dark = 0; float id = 0; float amp = 1;
    for (int o = 0; o < 3; o++) {
        float row = floor(q.y); float wd = 1 + floor(h11(row * 7.7 + o * 3.1 + seed) * 2.6); float qx = q.x / wd + h11(row * 3.3 + o + seed) * 5; float2 c = float2(floor(qx), row); float2 f = float2(frac(qx) * wd, frac(q.y)); float h = h21(c + o * 19 + seed * 3);
        float2 e2 = min(f, float2(wd, 1) - f); float w = .022;
        float sx = smoothstep(w, 0, e2.x), sy = smoothstep(w, 0, e2.y); float g = max(sx, sy);
        if (o == 0 || h > .52) { dark = max(dark, g * amp); slope += float2(f.x < wd * .5 ? -sx : sx, f.y < .5 ? -sy : sy) * .55 * amp; if (o < 2) id = frac(id + h * (o == 0 ? 1 : .6)); }
        if (h > .6 && o < 2) { float2 fr = frac(q * 6) - .5; float edge = step(min(e2.x, e2.y), .16) * step(.05, min(e2.x, e2.y)); float r = length(fr); slope += fr * smoothstep(.3, .2, r) * smoothstep(.02, .15, r) * edge * 1.6; }
        q = q * 2.7 + 5.1; amp *= .7;
    }
    return float4(slope, dark, id);
}
float3 planeBump(float3 n, float2 s) { float3 a = abs(n); float3 g = a.x > a.y && a.x > a.z ? float3(0, s.y, s.x) : (a.y > a.z ? float3(s.x, 0, s.y) : float3(s.x, s.y, 0)); return normalize(n + g - n * dot(g, n)); }

// ---- stone, soil and sand ----------------------------------------------------------------------------------------------
// Detail is a stack of octaves; each one leaves as soon as its features approach a pixel, so nothing crawls. fc = cycles per unit.
float fad(float fw, float fc) { return saturate(1.45 - 2.6 * fw * fc); }
float3 relief(float3 n, float3 p, float f, float slope, float fw) { float a = fad(fw, f * 26); return a <= 0 ? n : bump(n, gradG(p, f) / (f * 14), slope * a); }
float3 reliefN(float3 n, float3 p, float f, float slope) { return bump(n, gradN(p, f) / (f * 5), slope); }
float g01(float x) { return saturate(x * .5 + .5); }
float gd(float3 p, float f, float fw) { float a = fad(fw, f * 26); return a <= 0 ? 0 : (N(p * f).g - .5) * 2 * a; }   // zero-mean grain, -1..1
float crackle(float3 p, float f, float w, float fw) { float a = saturate(1.6 - fw * f * 60); if (a <= 0) return 0; float3 q = p * f; float v = abs(N(q).a - .5) + .20 * abs(N(q * 3.1 + 4).a - .5); return smoothstep(w, w * .15, v) * a; }

// Mineralogy by a per-stone number: granite, bedded sandstone, limestone, ironstone, basalt, quartz.
void mineral(float h, float3 p, float fw, inout Surf s, inout float3 ln, out float porous) {
    float a = N(p * .43).r, m = gd(p, 1.15, fw), g = gd(p + 3, 3.1, fw); porous = .6; float b = frac(h * 7.31), tone = .82 + .36 * frac(h * 23.7);
    if (h < .24) { // granite: feldspar, quartz and mica that have grown into one another
        float k = m * .9 + g * .5; float3 fe = lerp(float3(.52, .48, .43), float3(.56, .33, .25), b); s.alb = lerp(fe, float3(.31, .30, .295), smoothstep(.02, .16, k)); float mi = smoothstep(.10, .24, gd(p + 9, 1.7, fw)); s.alb = lerp(s.alb, float3(.085, .078, .074), mi * .62); s.rough = lerp(.72, .42, mi); ln = relief(ln, p, 2.1, .22, fw); }
    else if (h < .50) { // sandstone: beds a finger thick, grains you can count
        float3 ax = normalize(float3(b - .5, 1.2, frac(h * 13.7) - .5)); float y = dot(p, ax) + .35 * (a - .5); float bd = N(float3(y * .55, h * 9, .3)).r, fi = N(float3(y * 2.3, h * 5, .6)).g; s.alb = lerp(lerp(float3(.47, .30, .16), float3(.42, .20, .12), step(.6, b)), float3(.62, .51, .36), smoothstep(.34, .64, bd)); s.alb = lerp(s.alb, float3(.33, .165, .085), smoothstep(.57, .70, fi) * .55 * fad(fw, 40)); s.alb *= 1 + .30 * g + .16 * m; s.rough = .88; ln = relief(ln, p, 3.4, .34, fw); porous = 1; }
    else if (h < .66) { // limestone: chalky, veined with calcite, stained along the seams
        s.alb = lerp(float3(.64, .62, .57), float3(.46, .44, .40), smoothstep(.35, .65, a)); float v = crackle(p + h * 31, .42, .035, fw); s.alb = lerp(s.alb, float3(.70, .68, .63), v * .8); s.alb *= 1 + .10 * g; s.alb = lerp(s.alb, float3(.36, .26, .16), smoothstep(.53, .66, N(p * .9 + 2).r) * .45); s.rough = .78; ln = relief(ln, p, 1.6, .20, fw); ln = relief(ln, p, 4.2, .16, fw); }
    else if (h < .79) { // ironstone: oxidised rind over a darker heart
        float rn = smoothstep(.36, .62, a + .12 * m); s.alb = lerp(float3(.15, .058, .032), float3(.42, .150, .055), rn); s.alb = lerp(s.alb, float3(.50, .29, .13), smoothstep(.12, .30, m) * .5); s.alb *= 1 + .25 * g; s.rough = .84; ln = relief(ln, p, 1.9, .34, fw); ln = relief(ln, p, 4.0, .22, fw); porous = .9; }
    else if (h < .93) { // basalt: fine and dark, pocked with gas bubbles, some of them filled
        s.alb = lerp(float3(.075, .078, .086), float3(.13, .145, .125), step(.7, b)) * (.75 + .6 * a) * (1 + .3 * g); float vs = N(p * .7 + 8).r; float ve = fad(fw, 14) * smoothstep(.12, .0, N(p * 1.7 + (N(p * 2.6).r - .5) * .16).b - .02 - .42 * max(vs - .40, 0)); s.alb *= 1 - .65 * ve * step(.35, b); s.alb = lerp(s.alb, float3(.45, .44, .41), ve * step(b, .35) * .55); s.rough = .66; ln = relief(ln, p, 1.7, .26, fw); }
    else { // quartz: the only one that lets light in
        s.alb = lerp(float3(.70, .66, .60), float3(.60, .46, .36), smoothstep(.45, .7, a)); s.alb *= 1 - .35 * crackle(p, .6, .04, fw); s.rough = .30 + .25 * a; s.trans = .14; ln = relief(ln, p, .8, .12, fw); porous = .1; }
    s.alb *= tone;
}

// Packed sand, grain by grain: jittered cells, each with its own size, height, mineral and broken face, shading its neighbour from the low sun. Fixed to the world; gone before a grain is two pixels wide.
float3 mineralOf(float h) { return h < .60 ? lerp(float3(.86, .84, .80), float3(1.10, 1.06, 1.0), h / .60) : (h < .77 ? float3(1.30, 1.42, 1.58) : (h < .895 ? float3(.90, .64, .50) : (h < .965 ? float3(.26, .22, .22) : float3(1.36, 1.58, 1.86)))); }
void grains(inout float3 col, inout float3 n, inout float rough, float2 x, float cell, float dens, float rel, float fw, float sunlit, float minPx = 2.2) {
    float px = cell / fw, k = saturate((px - minPx) / (minPx * 1.2 + .4)); if (k <= 0) return; float2 q = x / cell, i0 = floor(q), sh = normalize(sky.sunDir.xz + 1e-5); float tn = max(sky.sunDir.y, .12) / max(length(sky.sunDir.xz), .1); float best = 0, id = 0, shd = 0; float2 bv = 0; float br = 1;
    for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) { float2 c = i0 + float2(a, b); float2 h = h22(c + 11.3); float h3 = frac(h.x * 57.31 + h.y * 113.7); if (h3 > dens) continue; float r = lerp(.34, .68, frac(h3 * 91.7)); float2 v = q - c - .12 - .76 * h; float d2 = dot(v, v), z = r * r - d2; if (z > 0) { z = sqrt(z) + .30 * h.x; if (z > best) { best = z; id = frac(h.y * 43.7 + h.x * 7.1); bv = v; br = r; } } float t = -dot(v, sh), sd = abs(v.x * sh.y - v.y * sh.x); shd = max(shd, (r + .30 * h.x) * smoothstep(r, r * .6, sd) * step(0, t) * smoothstep(min(r * 1.1 / tn, 1.5), r * .5, t)); }
    if (best > 0) { float2 f = h22(float2(id * 517.0, id * 93.0)) - .5; float2 sl = bv / br; float3 gn = float3(sl.x * .95 + f.x * .75, 1, sl.y * .95 + f.y * .75); gn = normalize(gn); float3 m = lerp(1, mineralOf(id), rel); float lit = 1 - .52 * sunlit * smoothstep(best * .75, best * 1.25 + .08, shd); col = lerp(col, col * m * lit * (.86 + .30 * best / (br + .3)), k); n = normalize(lerp(n, normalize(n + (gn - float3(0, 1, 0)) * .85), k * .9)); rough = lerp(rough, id > .985 ? .20 : (id < .60 ? .78 : .66), k * smoothstep(3, 7, px)); }
    else col *= 1 - k * (dens > .9 ? .50 : .34 * sunlit * smoothstep(.1, .5, shd));
}

// What time adds to any of them: dark seams, pale worn edges, dust lying on whatever faces up.
void weather(inout Surf s, inout float3 ln, float3 p, float3 wn, float cav, float porous, float dust, float3 dustCol, float fw) {
    float lo = N(p * .17 + 6).r; float hol = saturate(-cav), ex = saturate(cav); s.alb *= lerp(1, float3(.34, .29, .25), hol * .85); s.alb = lerp(s.alb, s.alb * 1.35 + .035, ex * .55 * smoothstep(.35, .6, N(p * .8 + 1).r)); s.alb *= .80 + .40 * lo;
    float d = dust * smoothstep(.30, .95, wn.y + (lo - .5) * 1.5 + hol * .5 + .18 * gd(p, 1.9, fw)); s.alb = lerp(s.alb, dustCol * (1 + .22 * gd(p, 4.3, fw)), d); s.rough = lerp(s.rough, .95, saturate(d + hol)); s.trans *= 1 - d;
}

float2 waveSlope(float2 x) { float2 s = waterA.SampleLevel(wrapS, x / F.tileA, 0).xy; s += waterB.SampleLevel(wrapS, x / F.tileB, 0).xy; return s; }

float3 beachRipple(float2 x) { // returns height, dh/dx, dh/dz
    float2 e = float2(.02, 0); float3 r = 0;
    float w = N(float3(x * .013, .3)).r * 9 + N(float3(x * .05, .7)).r * 2.2; float ph = x.x * .35 + x.y * 1.5 + w * 2.2; r.x = .5 + .5 * sin(ph); return r;
}

bool worldMat(uint m) { return (m >= M_GRAIN && m <= M_BEACH) || m == M_BASALT || m == M_MOSS || m == M_SEABED; }   // seen by scattered light, ground needs no grain
Surf shade(uint mat, float3 op, float3 on, float3 wp, float3 n, float edge, float uv, float seed, float4 tint, float fw, float3x3 rot, float3 V, bool front) {
    Surf s; s.metal = 0; s.rough = .5; s.emit = 0; s.trans = 0; s.f0 = .04; s.delta = 0; s.n = n; s.alb = .5;
    float ds = tint.w; float3 p = op * ds + seed * 3.7; float3 ln = on;
    switch (mat) {
    case M_PORC: case M_ORANGE: {
        float a = N(p * .31).r, b = N(p * 1.7).g, c = N(p * .9 + 3).b;
        s.alb = mat == M_PORC ? float3(.82, .765, .665) : float3(.80, .175, .035);
        s.alb *= .90 + .2 * a; float gr = smoothstep(.55, .28, N(p * .62 + 1).r); s.alb = lerp(s.alb, s.alb * float3(.55, .45, .35), gr * .55);
        float crack = smoothstep(.022, .0, abs(N(p * .43 + 7).r - .5)) * smoothstep(.45, .65, N(p * .17).r); float craz = crackle(p + 11, 1.9, .030, fw) * smoothstep(.35, .62, a); s.alb *= 1 - craz * .30;
        s.rough = .16 + .22 * a + .25 * gr; s.f0 = .05;
        float w = edge * smoothstep(.50, .60, N(p * .55 + 9).r + (b - .5) * .30); w = max(w, smoothstep(.745, .765, b) * smoothstep(.5, .62, a) * .7);
        s.alb = lerp(s.alb, float3(.23, .17, .11), w); s.metal = w * .9; s.rough = lerp(s.rough, .38, w);
        if (mat == M_PORC) { float k = smoothstep(.45, .62, N(p * .17).r); float d_ = abs(N(p * .43 + 7).r - .5); float seam = smoothstep(.016, .011, d_) * k; s.alb = lerp(s.alb * (1 - .30 * smoothstep(.024, .014, d_) * k), float3(1.0, .70, .26), seam); s.metal = lerp(s.metal, .45, seam); s.rough = lerp(s.rough, .34, seam); float gz = pow(1 - saturate(dot(n, V)), 3); s.alb = lerp(s.alb, s.alb * float3(1.05, .86, .70), gz * (1 - s.metal) * .6); }      // broken once, and mended with gold
        ln = bump(ln, gradG(p, .9), .0007 + .003 * w); break; }
    case M_BRASS: case M_COPPER: {
        float a = N(p * .5).r, b = N(p * 2.1).g; s.metal = 1;
        s.alb = mat == M_BRASS ? float3(.86, .61, .26) : float3(.83, .43, .27); float t = smoothstep(.42, .66, a + (b - .5) * .4 - edge * .22);
        s.alb = lerp(s.alb, s.alb * float3(.36, .29, .24), t * .75); float sc = N(p * float3(.6, 7.5, .6)).g, sd2 = N(p * float3(6.5, .5, 6.5) + 5).g; s.rough = .115 + .10 * b + .30 * t + .10 * abs(sc - .5) + .08 * abs(sd2 - .5); float vd = smoothstep(.60, .74, N(p * .8 + 21).r + (b - .5) * .3) * t; s.alb = lerp(s.alb, float3(.10, .20, .165), vd * .32); s.metal = 1 - vd * .6; ln = bump(ln, gradG(p, 2.6), .00035 + .0009 * t); break; }
    case M_GUN: {
        float a = N(p * .6).r, b = N(p * 2.3).g; s.metal = 1; s.alb = float3(.155, .158, .17) * (.8 + .5 * a); float w = smoothstep(.55, .9, edge * .8 + (b - .5) * .9); s.alb = lerp(s.alb, float3(.52, .50, .47), w);
        s.rough = .30 + .2 * b - .08 * w; ln = bump(ln, gradG(p, 3.1), .0005); break; }
    case M_RUST: { // a century of sand: scale, pitting, bleeding iron, drifts on every ledge
        float a = NS(p * .035 + seed).r, b = N(p * .16).g, c = N(p * .55).r, d = N(p * 2.2).g; float ru = smoothstep(.34, .58, a * .6 + b * .3 + c * .2 + edge * .12);
        float3 rc = lerp(float3(.050, .026, .018), float3(.185, .078, .034), smoothstep(.3, .7, a * .4 + c * .45 + d * .15)); rc = lerp(rc, float3(.27, .135, .058), smoothstep(.56, .74, b) * .5);
        s.alb = lerp(float3(.16, .14, .125), rc, ru); s.metal = .8 * (1 - ru); s.rough = lerp(.42, .92, ru) + .1 * (d - .5);
        float st = smoothstep(.48, .72, N(float3(wp.x * .35, wp.y * .03, wp.z * .35)).r); s.alb *= 1 - .65 * st * saturate(1.2 - abs(n.y)); float pit = smoothstep(.36, .22, N(p * .9 + 4).b); s.alb *= 1 - .6 * pit;
        ln = bump(ln, gradN(p, .30) * .6 + gradG(p, .9) * .35, .055 * ru); ln = bump(ln, gradG(p, 2.6), .012);
        float sd = smoothstep(.35, .75, n.y + (b - .5) * .9); float3 sa = F.sandCol * (.85 + .3 * d); s.alb = lerp(s.alb, sa, sd); s.metal *= 1 - sd; s.rough = lerp(s.rough, .85, sd); s.alb = lerp(s.alb, sa * .8, .16 * c); break; }
    case M_CHROME: { float b = N(p * float3(2, .2, 2)).g; s.metal = 1; s.alb = float3(.78, .77, .75); s.rough = .09 + .09 * b; break; }
    case M_RUBBER: { s.alb = .025; s.rough = .55 + .2 * N(p * 2).g; break; }
    case M_CORNEA: s.delta = 1; s.alb = 1; s.rough = 0; break;
    case M_DROP: s.delta = 2; s.alb = 1; s.rough = 0; break;
    case M_BUBBLE: s.delta = 3; s.alb = 1; s.rough = 0; break;
    case M_IRIS: {
        float r = length(op.xy); float th = atan2(op.y, op.x);
        float f = N(float3(cos(th) * 1.1, sin(th) * 1.1, r * .35 + seed)).g; float f2 = N(float3(cos(th) * .5, sin(th) * .5, r * .2)).r;
        float ring = smoothstep(.0, .55, r) * smoothstep(1.02, .72, r); float pup = smoothstep(.30, .36, r); float k = ring * (.25 + 1.6 * pow(f, 2.2) * 1.8) * pup;
        k += .55 * smoothstep(.40, .355, r) * smoothstep(.30, .35, r); k += 2.6 * smoothstep(.10, .03, r);
        s.emit = tint.rgb * k * (.65 + .7 * f2) * lerp(float3(1, .55, .28), float3(1, 1.05, 1.1), saturate(k * .55)); s.alb = float3(.05, .025, .01); s.rough = .35; s.metal = .0; break; }
    case M_EMIT: s.emit = tint.rgb; s.alb = 0; break;
    case M_LAMP: s.emit = tint.rgb * (.55 + .45 * abs(dot(n, V))); s.alb = .02; s.rough = .2; break;
    case M_GRAIN: { // loose stone, from grit to boulders you could lean on
        float h = frac(h11(uv * 917.3 + seed) + .0001), po; mineral(h, p + h * 40, fw, s, ln, po); weather(s, ln, p, n, edge, po, .30, float3(.42, .30, .18), fw);
        if (F.wetY < .05 && fw < .12) { // crusts of lichen: ochre and sage, thick in the middle, broken at the rim; mica in the clean stone
            float l0 = N(p * .30 + 31).r, l1 = N(p * 1.6 + 3).g - .5, l2 = N(p * .24 + 57).r; float hv = smoothstep(-.35, .45, n.y + l1); float oc = smoothstep(.590, .620, l0 + l1 * .16) * hv, sg = smoothstep(.565, .595, l2 + l1 * .18) * hv; float gr2 = .72 + .56 * N(p * 5.3).g; s.alb = lerp(s.alb, float3(.52, .235, .035) * gr2, oc * .85); s.alb = lerp(s.alb, float3(.33, .375, .255) * gr2, sg * (1 - oc) * .80); s.rough = lerp(s.rough, .9, max(oc, sg)); s.trans *= 1 - max(oc, sg); ln = bump(ln, gradG(p, 2.2) / 31, .5 * max(oc, sg) * fad(fw, 57));
            float mi = step(.86, N(floor(p * 34) * .173).g) * fad(fw, 34) * (1 - max(oc, sg)); s.metal = max(s.metal, mi * .8); s.rough = lerp(s.rough, .16, mi); s.alb = lerp(s.alb, float3(.75, .68, .58), mi * .6); }
        if (F.wetY > .05 && F.wetY < .5) { float l = dot(s.alb, float3(.3, .55, .15)); s.alb = lerp(l * float3(.92, .95, 1.0), s.alb, .30) * .52; s.rough = lerp(s.rough, .22, .65 * smoothstep(.35, .6, N(wp * .21).r + .1)); s.trans = 0; }      // sea-washed: grey, dark and shining
        s.alb *= tint.rgb; s.f0 = .035; break; }
    case M_MOSS: { // living tissue: edge = which part and how far along it, uv = across it
        float part = floor(edge * .5 + .001), v = frac(edge), pl = N(p * .035).r; float m = gd(p, 1.3, fw), g = gd(p, 4.1, fw);
        if (part < .5) { // leaf: midrib, slanting laterals, cells, a dry and bitten margin
            float u = abs(uv - .5) * 2; float rib = smoothstep(.10, .02, u) * saturate(2.2 - fw * 40); float la = abs(frac(v * 13 - u * 2.4 + pl) - .5) * 2; float lv = smoothstep(.78, .98, la) * smoothstep(.02, .2, u) * saturate(1.7 - fw * 60); float age = smoothstep(.45, .75, pl + v * .28 + .25 * (N(p * .5).r - .5));
            s.alb = lerp(float3(.075, .150, .028), float3(.20, .235, .050), age); s.alb *= (1 + .22 * m + .25 * g); s.alb = lerp(s.alb, float3(.25, .30, .11), saturate(rib + lv * .5) * .65); float dry = smoothstep(.62, 1.02, max(u * .92, v) + .28 * (N(p * .9 + 2).r - .5) + age * .12); s.alb = lerp(s.alb, float3(.27, .155, .060), dry * .85); s.alb *= 1 - .7 * smoothstep(.60, .66, N(p * 1.1 + 5).r) * age;
            s.trans = lerp(.52, .22, saturate(rib + dry * .6)); s.rough = .50 + .20 * dry; ln = bump(ln, gradG(p, 2.4) / 34, .16 * fad(fw, 60)); }
        else if (part < 1.5) { // capsule: ribbed skin, blushing towards the light, under a papery hood
            float hood = smoothstep(.715, .73, v), ring = smoothstep(.022, .006, abs(v - .715)); float fib = N(float3(p.x, p.y * .10, p.z) * 2.2).g - .5; float ri = smoothstep(.40, .66, v + uv * .35 + .35 * (N(p * .6).r - .5)); s.alb = lerp(float3(.165, .205, .045), float3(.36, .185, .050), ri); s.alb *= 1 + .7 * fib * fad(fw, 40) + .2 * g; s.alb = lerp(s.alb, float3(.13, .045, .018), smoothstep(.57, .68, N(p * 1.7 + 3).g) * .5 * fad(fw, 45));
            s.alb = lerp(s.alb, float3(.42, .285, .135) * (1 + 1.1 * fib) * (.8 + .4 * pl), hood); s.alb *= 1 - .65 * ring; s.trans = lerp(.30, .42, hood); s.rough = lerp(.46, .78, hood); ln = bump(ln, gradG(p * float3(1, .12, 1), 2.2) * float3(1, .12, 1) / 31, .30 * fad(fw, 45)); }
        else { // stalk: twisted fibres, green at the foot, russet higher up
            float fib = N(float3(p.x, p.y * .06, p.z) * 3.1).g - .5; s.alb = lerp(float3(.10, .145, .030), float3(.27, .105, .038), smoothstep(.15, .85, v + (pl - .5) * 1.1)); s.alb *= 1 + 1.0 * fib * fad(fw, 60); s.alb *= .82 + .36 * N(p * .6).r; s.trans = .18; s.rough = .52; ln = bump(ln, gradG(p * float3(1, .08, 1), 3.1) * float3(1, .08, 1) / 43, .30 * fad(fw, 60)); }
        s.alb *= tint.rgb; s.f0 = .032; break; }
    case M_ROCK: { // sedimentary country rock and the soil lying on it; uv > 0 marks a separate boulder
        float a = NS(p * .021).r, b = N(p * .13).r, c = N(p * .53).r; float m = gd(p, .9, fw), g = gd(p, 3.0, fw); float up = n.y, tone = uv > 0 ? .80 + .4 * frac(uv * 13.1) : 1;
        float y = wp.y + .06 * wp.x * (uv > 0 ? 2.5 * (uv - .5) : 1) + 1.3 * (a - .5) + .25 * (b - .5); float bd = N(float3(y * .115, uv * 7, .35)).r, fi = N(float3(y * .52, uv * 3 + wp.x * .004, .7)).r, la = (N(float3(y * 1.9, wp.x * .02, wp.z * .02)).g - .5) * fad(fw, 55);
        float3 col = lerp(float3(.250, .165, .105), float3(.475, .365, .250), smoothstep(.34, .64, bd)); col = lerp(col, float3(.54, .47, .37), smoothstep(.54, .68, fi) * .7); col = lerp(col, float3(.29, .125, .062), smoothstep(.45, .34, fi) * .65); col *= 1 + .55 * la * (1 - abs(up));
        col *= (.70 + .60 * c) * (1 + .20 * m + .24 * g) * tone;
        float st = smoothstep(.50, .70, N(float3(wp.x * .19, wp.y * .012, wp.z * .19)).r + .10 * m) * saturate(1.1 - abs(up) * 1.4); col = lerp(col, col * float3(.36, .30, .27), st * .75);            // desert varnish running down the faces
        float cr = max(crackle(p, .115, .026, fw), .75 * crackle(p + 7, .37, .030, fw)); s.alb = col; s.rough = .86; ln = reliefN(ln, p, .30, .26); ln = reliefN(ln, p, 1.0, .24 * fad(fw, 22)); ln = relief(ln, p, 3.3, .30, fw);
        float cav = clamp(edge - cr * .9, -1, 1); weather(s, ln, p, n, cav, 1, uv > 0 ? .55 : 0, float3(.40, .305, .205), fw);
        float so = uv > 0 ? 0 : smoothstep(.52, .86, up + .5 * (c - .5) + .15 * m); if (so > 0) { // soil: silt, damp hollows, a scatter of gravel pressed into it
            float3 sc = lerp(float3(.235, .165, .105), float3(.42, .32, .215), smoothstep(.36, .62, b + .3 * (c - .5))) * (1 + .20 * m + .30 * g); float vf = fad(fw, 13); if (vf > 0) { float3 q = float3(wp.x, wp.y * .4, wp.z) * 1.45 + 2; q += .35 * (float3(N(q * .9).r, 0, N(q * .9 + 5).r) - .5); float w = N(q).b, gs = N(q * .23 + 1).g; float cell = smoothstep(.36, .25, w + 1.1 * abs(gs - .5)) * smoothstep(.46, .62, N(p * .33 + 4).r) * vf; float3 e = float3(.012, 0, 0); float3 gw = float3(N(q + e.xyy).b - w, 0, N(q + e.yyx).b - w) / .012; ln = normalize(lerp(ln, normalize(ln + gw * .16), cell)); sc = lerp(sc * (1 - .16 * vf * smoothstep(.24, .36, w) * smoothstep(.50, .38, w)), lerp(float3(.40, .325, .24), float3(.20, .14, .105), step(.5, gs)) * (1 + .3 * g), cell); }
            s.alb = lerp(s.alb, sc, so); s.rough = .93; }
        float ln1 = N(p * .19 + 5).r, le = N(p * 1.3 + 2).g - .5; float li = smoothstep(.585, .615, ln1 + le * .16 * fad(fw, 30)) * saturate(.55 + up * .6) * (1 - so); float ring = smoothstep(.03, .0, abs(ln1 + le * .16 - .605)); float3 lc = lerp(float3(.36, .375, .27), float3(.50, .265, .055), step(.52, N(p * .031 + 2).r)); s.alb = lerp(s.alb, lc * (.75 + .5 * c) * (1 + .5 * g) * (1 - .4 * ring), li * .72); ln = relief(ln, p, 2.2, .30 * li, fw);
        s.alb *= tint.rgb; s.f0 = .03; break; }
    case M_DUNE: { // uv: 0-1 open country (ripples drawn here), 2-3 the modelled strip (ripples are geometry; edge = crest or trough); its fraction is bare hardpan
        float2 x = wp.xz;
        if (uv > 3.5) { float h = frac(uv), h2 = frac(uv * 37.7); s.alb = saturate(F.sandCol * mineralOf(h) * (.82 + .36 * h2)); if (F.storm1.z > 0) s.alb = lerp(s.alb, F.sandCol * (.75 + .4 * h2), F.storm1.z * .5); s.trans = h > .975 ? .25 : 0; s.rough = h > .985 ? .20 : .60 + .25 * h2; float2 f = h22(floor(on.xz * 2.2 + on.y * 1.7) + uv * 91) - .5; ln = normalize(ln + float3(f.x, 0, f.y) * .55); s.f0 = .045; break; }       // a real grain, with its own broken faces
        bool strip = uv > 1.5; float pan = saturate(strip ? (uv - 2) / .98 : uv); float w = 0, w2 = N(float3(x * .11, .6)).r, big = N(float3(x * .0065, .45)).r, mid = N(float3(x * .031, .9)).r; float fine = F.storm1.z, slip = smoothstep(lerp(.905, .885, fine), lerp(.845, .80, fine), n.y), shade_ = strip ? saturate((-edge - 1) ) : 0, rel = max(edge, -1); float g1 = gd(wp, .75, fw), g2 = gd(wp + 5, 2.6, fw), g3 = gd(wp + 2, 6.5, fw);
        if (!strip) { // far ground: the same wind, seen from further off
            w = N(float3(x * .0105, .1)).a * 5; float m = smoothstep(.40, .60, w2), sw = N(float3(x * .055, .6)).a, ph = x.y * 5.2 + x.x * 1.2 + w * 5.5 + sw * 2.4, pb = x.y * 6.6 - x.x * .7 + w * 5.9; float2 ca = lerp(float2(cos(ph), sin(ph)), float2(cos(pb), sin(pb)), m); float am = length(ca), q = atan2(ca.y, ca.x); float fade = exp(-fw * 3.2) * F.ripple * saturate(n.y * 3 - 1.9) * (1 - slip) * (1 - .8 * pan) * am * lerp(.35, 1.25, smoothstep(.36, .62, mid));
            ln = bump(ln, float3(1.2, 0, 5.4) * (cos(q) * (1 + .55 * cos(q)) + .1) * .052, fade); rel = sin(q) * fade; ln = bump(ln, gradN(float3(x.x * .5, 0, x.y * 1.4), .045) * float3(.5, 0, 1.4), .22 * (1 - slip)); }
        float f2 = exp(-fw * 12) * (1 - slip) * (1 - pan); float ph2 = x.y * 19 - x.x * 4 + N(float3(x * .02, .15)).a * 60 + (N(float3(x * .21, .35)).r - .5) * 6; if (f2 > .05) ln = bump(ln, float3(-4, 0, 19) * cos(ph2 + .5 * sin(ph2)) * lerp(.0060, .0115, fine), f2 * smoothstep(lerp(.44, .36, fine), lerp(.62, .50, fine), N(float3(x * .05, .83)).r));
        if (fine > 0) { float f3 = fine * exp(-fw * 5.5) * (1 - slip) * (1 - pan) * smoothstep(.34, .52, N(float3(x * .027, .37)).r); float p3 = x.y * 8.3 + x.x * 1.3 + N(float3(x * .016, .55)).a * 34 + (N(float3(x * .12, .75)).r - .5) * 5; ln = bump(ln, float3(1.3, 0, 8.3) * (cos(p3) + .45 * cos(2 * p3 + .6)) * .021, f3); ln = relief(ln, wp, 1.7, .20 * fine, fw); ln = relief(ln, wp, 5.1, .30 * fine, fw); }
        // iron-red, ochre and pale sand sorted by the wind; heavy black grains left in the troughs, coarse pale ones on the crests
        float3 col = F.sandCol * lerp(float3(.90, .76, .66), float3(1.03, 1.02, 1.00), smoothstep(.36, .56, big * .6 + mid * .4)); col = lerp(col, F.sandCol * float3(1.16, 1.36, 1.62), smoothstep(.54, .68, mid * .55 + w2 * .45) * .45); float tr = saturate(-rel), cr = saturate(rel);
        float mg = smoothstep(.47, .62, N(float3(x.x * .034 + 4, x.y * .075, .27)).r + .08 * g1); col = lerp(col, col * float3(.36, .30, .29), mg * (.14 + .70 * tr) * (1 - slip)); col = lerp(col, col * float3(1.18, 1.22, 1.27), cr * .7); col *= 1 - .20 * tr;
        col *= 1 + .16 * g1 + (.24 + .30 * cr) * g2 + .30 * g3;
        if (slip > 0) { // small slides: a few loose tongues, uneven, dying out down the face
            float2 y = x + float2(9, 5) * (N(float3(x * .017, .31)).r - .5); float at = slip * smoothstep(.46, .66, N(float3(x * float2(.030, .021), .57)).r); float to = N(float3(y.x * .085, y.y * .017, .2)).r, e = .10; float gx = (N(float3((y.x + e) * .085, y.y * .017, .2)).r - to) / e; ln = bump(ln, float3(gx * lerp(.30, .16, fine), 0, 0), at * exp(-fw * 1.5)); col *= lerp(1, .95 + lerp(.20, .08, fine) * (to - .45), at); }
        if (fine > 0) col *= 1 + fine * (.22 * g3 + .16 * g2);
        s.rough = .84; float sg = 1;
        if (pan > .02) { // hardpan: pale silt baked into plates, gravel standing on it
            float hp = (1 - slip) * smoothstep(.28, .62, pan + .14 * (N(wp * .23).r - .5) + .05 * g1); float3 q = float3(x.x, 0, x.y) * .105 + .10 * (N(float3(x * .11, .4)).r - .5); float cl = N(q).b, c2 = N(q * 2.7 + 3).b; float ck = max(smoothstep(.50, .62, cl + .14 * c2), .55 * smoothstep(.52, .66, c2)) * saturate(1.5 - fw * 9); float3 hc = lerp(float3(.40, .27, .165), float3(.56, .43, .29), smoothstep(.36, .6, mid + .12 * g1)) * (1 + .14 * g2 + .18 * g3);
            hc *= 1 - .62 * ck; float lip = hp * (1 - hp) * 4; col = lerp(col, hc, hp) * (1 - .38 * lip * smoothstep(.40, .62, c2 + .1 * g1)); ln = reliefN(ln, wp, .34, .20 * hp); sg = 1 - hp; }
        // Coarse wind-winnowed grit lies only where the lens comes down to it (20-21.5 s); elsewhere fine sand, and the ripples carry the surface.
        float grit = smoothstep(10.5, 6, length(x - float2(0, 64.5))), nearby = smoothstep(.0062, .0032, fw), ride = smoothstep(82, 92, x.y) * smoothstep(188, 176, x.y);
        ln = relief(ln, wp, .26, .24 * grit * nearby, fw); ln = relief(ln, wp, .85, .26 * grit * nearby, fw); ln = relief(ln, wp, 2.3, lerp(.30, .26, grit) * (1 - .6 * ride), fw); ln = relief(ln, wp, 7.0, .30 * (1 - grit) * (1 - .6 * ride), fw);
        col *= 1 - lerp(.20, .50, grit * nearby) * (1 - ride) * shade_; float sl_ = (1 - shade_) * lerp(.45, 1, grit), cz = saturate(.55 + .45 * cr + .5 * (N(wp * .16).r - .5) * 3); float3 c0 = col, n0 = ln; float r0 = s.rough;
        float2 wq = (float2(N(float3(x * .9, .2)).r, N(float3(x * .9, .7)).r) - .5) * .11; float2 xa = float2(x.x * .857 - x.y * .515, x.x * .515 + x.y * .857) + wq, xb = float2(x.x * .438 + x.y * .899, x.y * .438 - x.x * .899) - wq;
        grains(col, ln, s.rough, xa + 3.1, .0068, 1.0, .70, fw, sl_); if (grit > .02) { grains(col, ln, s.rough, xb, .0155, .94 * grit, .95 * sg, fw, sl_, 3.0); if (cz > .45) grains(col, ln, s.rough, xa + 7.7, .036, .42 * grit * saturate(cz * 1.6 - .7), .8, fw, sl_, 6.5); }
        float fa = .46 * (1 - grit) * (1 - ride); if (fa > .01) { float3 c1 = c0, n1 = n0; float r1 = r0; grains(c1, n1, r1, xb * 1.07 + 1.7, .027, .92, .8 * sg, fw, sl_, 2.4); col = lerp(col, c1, fa); ln = normalize(lerp(ln, n1, fa)); }      // faint grain close to any lens
        float ga = lerp(.75, 1, grit) * (1 - .7 * ride); col = lerp(c0, col, ga); ln = normalize(lerp(n0, ln, ga)); s.rough = lerp(r0, s.rough, ga);
        if (F.storm1.w > 0) { // sand running before the wind in thin snakes, thickest seen along the ground
            float tw = F.storm0.w; float2 y = x + float2((N(float3(x * .021, tw * .05)).r - .5) * 26, 0); float a1 = N(float3(y.x * .085, (y.y - tw * 30) * .0105, tw * .10)).r, a2 = N(float3(y.x * .26 + 2, (y.y - tw * 38) * .026, tw * .16 + .4)).r; float gz = pow(1 - saturate(abs(dot(n, V))), 1.5);
            float k = saturate(smoothstep(.46, .66, a1 * .62 + a2 * .38) * (.30 + 1.0 * gz) * F.storm1.w * (1 - slip)); col = lerp(col, float3(.80, .54, .32), k * .85); ln = normalize(lerp(ln, n, k * .85)); s.rough = lerp(s.rough, .95, k); }
        s.f0 = .03; if (F.spare.y > 0) { // the shore: damp sand, a mirror where the last wave lay, its lace of foam, a line of wrack
            float hy = wp.y - F.waterY, j1 = N(float3(x * .031, .15)).r - .5, j2 = N(float3(x * .13, .45)).r - .5; float run = .42 + .26 * sin(F.time * .8 + x.x * .021 + 7 * j1) + .9 * j1 + .22 * j2; float wet = smoothstep(2.0, .8, hy + 1.6 * j1 + .5 * j2), film = smoothstep(run + .34, run + .02, hy);
            float band = smoothstep(9, 3, hy); col = lerp(col, lum(col) * float3(1.22, 1.06, .84), band * .55); col *= lerp(1, float3(.40, .41, .45), wet); s.rough = lerp(s.rough, .34, wet); s.rough = lerp(s.rough, .05, film); s.f0 = lerp(.03, .024, film); ln = normalize(lerp(ln, n, .5 * wet + .48 * film));
            float ce = N(float3(x * .16, .3 + F.time * .01)).r, fi = N(float3(x * .75, .6)).g; float edge_ = exp(-pow((hy - run) / .055, 2)), lace = smoothstep(.13, .02, abs(ce - .5) + (fi - .5) * .25) * smoothstep(run + .02, run - .35, hy); float fo = saturate(edge_ * (.55 + .8 * fi) + lace * .75); col = lerp(col, .80, fo); s.rough = lerp(s.rough, .8, fo);
            float wr = exp(-pow((hy - 1.75 - 1.3 * j1 - .5 * j2) / .10, 2)) * smoothstep(.45, .62, N(float3(x * .9, .2)).g); col = lerp(col, float3(.045, .034, .022), wr * .8); }
        s.alb = col; break; }
    case M_SEABED: { // uv = 0 sand; uv > 0 stones crusted with life; edge >= 2 the garden itself
        float a = N(wp * .04).r, c = N(wp * .7).g, m = gd(wp, .5, fw), g = gd(wp, 1.7, fw); s.rough = .85; s.f0 = .025;
        if (edge >= 1.99) { // coral, sponge, fan: polyps in rows, pale where they are growing
            float k = floor(edge + .002), t = saturate(edge - k); float h = frac(uv * 17.3); if (F.spare.x > 1.5) { if (5.5 > k) h = seed; } float3 c0 = h < .28 ? float3(.42, .115, .085) : (h < .5 ? float3(.46, .27, .075) : (h < .7 ? float3(.30, .115, .27) : (h < .86 ? float3(.15, .26, .13) : float3(.50, .40, .27))));
            float po = smoothstep(.36, .20, N(wp * 1.1 + uv * 9).b) * fad(fw, 9); if (F.spare.x > 1.5) { // living colour: neighbours on a wheel of eight
                static const float3 W[8] = { float3(.52, .095, .045), float3(.58, .20, .045), float3(.52, .32, .085), float3(.34, .30, .10), float3(.15, .22, .065), float3(.045, .20, .20), float3(.17, .11, .33), float3(.50, .075, .17) };
                float hh = frac(h) * 8; int i0 = int(hh) & 7; c0 = lerp(W[i0], W[(i0 + 1) & 7], smoothstep(.3, .7, hh - floor(hh))) * (.55 + .55 * N(wp * .31 + 3).r); }
            s.alb = lerp(c0 * .55, c0 * 1.25, smoothstep(.0, .8, t)) * (1 + .25 * m + .25 * g); s.alb = lerp(s.alb, float3(.66, .56, .46), smoothstep(.72, 1., t) * .55 * step(k, 2.5)); s.alb = lerp(s.alb, s.alb * 1.7 + .03, po * .7); s.alb *= lerp(.35, 1, smoothstep(0, .25, t));
            s.trans = k > 4.5 ? .40 : .18; ln = relief(ln, wp, .9, .35, fw); s.rough = .7; if (F.spare.x > 1.5 && 5.5 > k) { float pit = smoothstep(.40, .24, N(wp * 1.9 + 5).b) * fad(fw, 15), blo = N(wp * .62 + 2).g; s.alb *= lerp(.55, 1.2, blo) * (1 - .55 * pit); ln = relief(ln, wp, 2.6, .55, fw); ln = relief(ln, wp, 7.5, .45, fw); s.rough = .8; } float dw = length(wp - F.wake); s.emit = c0 * float3(.5, 1.1, 1.9) * po * exp(-pow(dw / 34, 2)) * (.6 + .4 * sin(dw * .35 - F.time * 9)) * .55; if (k > 5.5) { // kelp: leather, gold where the light comes through it
                float v_ = N(float3(uv * 40, wp.y * .22, h * 9)).r; s.alb = lerp(float3(.16, .115, .022), float3(.44, .33, .060), t) * (.55 + .9 * v_) * lerp(.8, 1.2, h); s.trans = .62; s.rough = .38; s.f0 = .035; s.emit = 0; if (F.spare.x > 1.5) { s.alb *= lerp(float3(.40, .62, .50), float3(.80, .90, .75), v_); if (k > 6.5) { s.alb = lerp(float3(.030, .075, .016), float3(.16, .34, .050), t) * lerp(.7, 1.3, frac(seed * 7)); s.trans = .45; } } } break; }
        if (uv > 0) { // rock: turf on top, coralline crust and sponge below, silt in every hollow
            s.alb = lerp(float3(.115, .105, .092), float3(.21, .185, .15), a) * (1 + .3 * m + .3 * g); ln = reliefN(ln, wp, .45, .35); ln = relief(ln, wp, 1.3, .35, fw); float t = N(wp * .19 + uv * 3).r, u = N(wp * .27 + 5).r;
            s.alb = lerp(s.alb, float3(.36, .13, .17) * (.7 + .7 * c), smoothstep(.52, .60, t) * .8); s.alb = lerp(s.alb, float3(.40, .20, .05) * (.7 + .6 * c), smoothstep(.60, .65, u) * .85); s.alb = lerp(s.alb, float3(.060, .095, .030) * (1 + .7 * g), saturate(n.y * 1.3) * smoothstep(.40, .56, u + .12 * m) * .85);
            s.alb *= 1 - .7 * saturate(-edge); s.alb = lerp(s.alb, float3(.30, .275, .215), smoothstep(.72, .98, n.y + .5 * (t - .5)) * (F.spare.x > 1.5 ? .22 : .6)); if (F.spare.x > 1.5) { // old reef: every hand's breadth is taken by something else
                float a1 = N(wp * .11 + uv * 5).g, a2 = N(wp * .085 + 11).r + .10 * (c - .5), a3 = N(wp * .23 + 4).g, a4 = N(wp * .060 + 17).r + .12 * (c - .5); float3 b0 = lerp(float3(.085, .070, .060), float3(.25, .19, .13), a) * (.6 + .8 * c);
                b0 = lerp(b0, float3(.30, .085, .125) * (.6 + .8 * a3), smoothstep(.55, .59, a2) * .9); b0 = lerp(b0, float3(.36, .17, .045) * (.6 + .8 * a1), smoothstep(.60, .635, a4) * .92); b0 = lerp(b0, float3(.150, .085, .175) * (.7 + .6 * a3), smoothstep(.58, .61, 1 - a2) * .85); b0 = lerp(b0, float3(.34, .27, .10) * (.6 + .7 * c), smoothstep(.62, .68, a3) * .6);
                b0 = lerp(b0, float3(.055, .115, .030) * (1 + .8 * g), saturate(n.y * 1.4 - .2) * smoothstep(.50, .60, a1) * .85); float cup = smoothstep(.34, .22, N(wp * .8 + uv).b) * fad(fw, 7); b0 = lerp(b0, b0 * 1.6 + .02, cup * .6); s.alb = b0 * (1 + .3 * m + .35 * g) * (1 - .78 * saturate(-edge * 1.4)); ln = reliefN(ln, wp, .8, .45); ln = relief(ln, wp, 3.1, .45, fw); ln = relief(ln, wp, 8., .35, fw); } break; }
        float2 x = wp.xz; float w = NS(float3(x * .012, .3)).r * 13 + NS(float3(x * .06, .7)).r * 4; float ph = x.y * 2.3 + x.x * .7 + w * 2, fade = exp(-fw * 2.2) * smoothstep(.34, .56, N(float3(x * .017, .11)).r); float cr = cos(ph + .4 * sin(ph));      // swell ripples, cut by smoother ground
        ln = bump(ln, float3(.7, 0, 2.3) * cr * .11, fade); ln = reliefN(ln, wp, .25, .28); ln = relief(ln, wp, 1.2, .24, fw); s.alb = lerp(float3(.185, .165, .130), float3(.36, .325, .25), a) * (.72 + .5 * c) * (1 + .15 * m + .22 * g) * (1 + .16 * sin(ph) * fade);
        float hash = smoothstep(.60, .74, N(wp * .9 + 3).g) * smoothstep(.48, .62, N(wp * .07 + 1).r) * fad(fw, 22); s.alb = lerp(s.alb, float3(.60, .56, .48), hash * .8); if (F.spare.x > 1.5) { s.alb *= lerp(float3(.44, .40, .33), float3(1.12, .90, .60), smoothstep(.35, .68, N(wp * .021 + 4).r * .6 + N(wp * .087 + 1).r * .4)); float sh_ = smoothstep(.66, .70, N(wp * 3.1 + 9).b) * fad(fw, 26); s.alb = lerp(s.alb, float3(.80, .74, .64), sh_ * .6); 
            float rw = NS(float3(x * .09, .6)).r * 5.5 + NS(float3(x * .37, .2)).r * 1.3, rp = x.x * 2.1 + x.y * 5.6 + rw * 2.2, rf = fad(fw, 7) * smoothstep(.30, .55, N(wp * .063 + 8).r), rc = cos(rp + .5 * sin(rp)); ln = bump(ln, float3(2.1, 0, 5.6) * rc * .055, rf); s.alb *= lerp(1, .80 + .34 * smoothstep(-.7, .9, sin(rp)), rf);
            ln = relief(ln, wp, 6.5, .42, fw); ln = relief(ln, wp, 19., .30, fw); s.alb *= .74 + .52 * lerp(.5, N(wp * 7.3).g, fad(fw, 14)); } float gr = smoothstep(.50, .66, N(wp * .13 + 2).r + .10 * m) * (F.spare.x > 1.5 ? .28 : 1); s.alb = lerp(s.alb, float3(.060, .085, .036) * (1 + .6 * g), gr * .75); s.alb = lerp(s.alb, s.alb * float3(.55, .52, .50), smoothstep(-.5, -1, sin(ph)) * fade * .5); break; }
    case M_BEACH: { // tide flat: standing film, damp sand that has just let go of it, drying ridges, and the line of scum between
        float2 x = wp.xz; float w = N(float3(x * .006, .3)).r * 26 + N(float3(x * .031, .7)).r * 7; float ph = x.y * .62 * F.ripple + x.x * .11 * F.ripple + w; float fade = exp(-fw * 1.1 * F.ripple);
        float hgt = (.5 + .5 * sin(ph)) * .5 * fade + .25 * (1 - fade) + (N(float3(x * .009, .5)).r - .5) * 3.4 + (N(float3(x * .08, .2)).r - .5) * .9; float ex = hgt - F.wetY, wet = smoothstep(.34, .14, ex), damp = smoothstep(1.05, .30, ex);
        float c = N(wp * .9).g, m = gd(wp, .8, fw), g = gd(wp, 2.9, fw), sp = gd(wp + 9, 6.1, fw); float3 dry = lerp(float3(.185, .160, .132), float3(.255, .225, .185), N(float3(x * .021, .6)).r); s.alb = lerp(dry, float3(.105, .092, .080), damp) * (.72 + .55 * c) * (1 + .14 * m + .24 * g + .22 * sp * (1 - wet));
        s.alb = lerp(s.alb, s.alb * float3(.42, .40, .42), smoothstep(.54, .68, N(float3(x * .055, .37)).r + .10 * m) * .6 * (1 - wet));      // drifts of black basalt sand
        s.rough = lerp(lerp(.82, .36 + .2 * c, damp), .035, wet); s.f0 = lerp(.035, .021, wet);
        float2 rx = x; float rp = rx.y * 9.5 + rx.x * 2.2 + NS(float3(x * .025, .15)).a * 30; float rf = exp(-fw * 8) * smoothstep(.36, .56, N(float3(x * .037, .82)).r); float3 rg = float3(2.2, 0, 9.5) * (cos(rp + .5 * sin(rp)) * .019 * rf); s.alb *= 1 + .12 * sin(rp) * rf * (1 - wet);
        ln = bump(ln, float3(.11, 0, .62) * cos(ph) * .32 * fade + rg, 1 - wet); ln = relief(ln, wp, 1.1, .22 * (1 - wet), fw); ln = relief(ln, wp, 3.7, .30 * (1 - wet), fw);
        float fl = N(wp * 2.3 + 1).g; float sh = smoothstep(.70, .78, fl) * smoothstep(.50, .62, N(float3(x * .11, .77)).r) * fad(fw, 55); s.alb = lerp(s.alb, float3(.52, .47, .41), sh * (1 - wet) * .85);                 // shell crumbs
        float ed = ex - .27 + .10 * (N(float3(x * .35, .5)).r - .5); float lace = smoothstep(.055, .0, abs(ed)) * smoothstep(.40, .62, N(float3(x * .60, .2)).b + .25 * c) * saturate(1.3 - fw * 6) * smoothstep(.42, .58, N(float3(x * .026, .33)).r); s.alb = lerp(s.alb, float3(.60, .60, .57), lace * .7); s.rough = lerp(s.rough, .6, lace); 
        float wr = smoothstep(.07, .0, abs(ex - .92 + .30 * (N(float3(x * .17, .6)).r - .5))) * smoothstep(.50, .60, N(wp * .8 + 6).g + .12 * m) * saturate(1.4 - fw * 8); s.alb = lerp(s.alb, float3(.040, .032, .020), wr * .85);        // wrack
        float2 wv = (waterB.SampleLevel(wrapS, x / 61.0, 0).xy) * .10; ln = normalize(ln + float3(-wv.x, 0, -wv.y) * wet * (1 - lace)); s.alb *= lerp(1, .55, wet); break; }
    case M_BASALT: { // edge: worn arrises above zero, joints and hollows below; uv: which column
        float a = N(p * .11).r, b = N(p * .37).r, c = N(p * .9).g; float m = gd(p, .55, fw), g = gd(p, 2.1, fw); float cav = clamp(edge, -1, 1), hol = saturate(-cav), up = n.y, sea = F.waterY > -9e4 ? F.waterY : 0, big = tint.w > 2 ? 0 : 1; float y = wp.y - sea;
        float3 col = lerp(float3(.046, .047, .052), float3(.105, .100, .096), smoothstep(.30, .68, a)) * lerp(.72, 1.30, frac(uv * 7.7)); col = lerp(col, float3(.150, .098, .062), smoothstep(.54, .70, b + .10 * m) * .55);              // iron coming out of the rock
        col *= (.72 + .56 * c) * (1 + .22 * m + .26 * g); float ve = smoothstep(.20, .10, N(p * .83).b) * fad(fw, 7); col *= 1 - .5 * ve;
        float st = N(wp * float3(.30, .016, .30)).g, st2 = N(wp * float3(.085, .008, .085) + 3).r; col *= .62 + .76 * st; float cr = max(crackle(p * float3(1, .55, 1), .075, .022, fw), .7 * crackle(p + 5, .26, .026, fw)); hol = saturate(hol + cr * .8); col *= lerp(1, .28, hol); col = lerp(col, col * 1.7 + .018, saturate(cav) * .55 * smoothstep(.35, .6, c));
        s.rough = .74; ln = reliefN(ln, p * float3(1, .55, 1), .23, .30); ln = reliefN(ln, p, .8, .26 * fad(fw, 16)); ln = relief(ln, p, 1.9, .30, fw); s.f0 = .04;
        if (F.underwater < .5) { // zones, from the water up: weed, barnacles, black lichen, then guano and orange lichen where birds sit
            float ws = F.wetY > .5 ? 3.4 : (F.waterY > -9e4 ? 2 : .55); float yy = (y + (a - .5) * 7 * ws * .5 + (b - .5) * 2.5) / ws; float wt = smoothstep(9, .5, yy);
            float al = smoothstep(2.6, .8, yy) * smoothstep(.30, .50, b + .12 * m); col = lerp(col, float3(.030, .048, .016) * (1 + .6 * g), al * .85); float ba = smoothstep(1.2, 2.2, yy) * smoothstep(4.6, 3.0, yy); float bc = smoothstep(.30, .16, N(p * 1.25).b) * fad(fw, 11); col = lerp(col, float3(.36, .345, .31), ba * lerp(.32, bc, fad(fw, 11)) * smoothstep(.40, .58, b) * .8); col = lerp(col, float3(.020, .021, .020), smoothstep(3.6, 4.6, yy) * smoothstep(7.5, 5.4, yy) * .6);
            s.rough = lerp(s.rough, .22, wt * (1 - ba * .7) * smoothstep(.62, .35, a)); col *= lerp(1, .62, wt * (1 - ba));
            float hi = smoothstep(5, 10, yy) * big; float gu = hi * smoothstep(.50, .66, st2 + (up > .5 ? .16 : 0) + .16 * (st - .5)) * smoothstep(-.4, .15, up); col = lerp(col, float3(.36, .35, .315) * (.8 + .4 * c), gu * .62); float li = hi * smoothstep(.605, .66, N(p * .19 + 8).r + .14 * m) * smoothstep(.42, .60, st2) * (1 - gu); col = lerp(col, float3(.30, .185, .070) * (.6 + .8 * c), li * .5);
            float sd = smoothstep(.70, .95, up + .3 * (b - .5)) * (1 - wt); col = lerp(col, float3(.23, .205, .17) * (1 + .2 * g), sd * .45); s.rough = lerp(s.rough, .88, saturate(gu + sd)); }
        else { // growth on the ruins answers whatever passes
            float gr = smoothstep(.44, .60, N(wp * .045 + 3).r); float po = smoothstep(.34, .12, N(wp * .33).b), t = N(wp * .085 + 6).r, u = N(wp * .16 + 1).r;
            float3 tu = lerp(float3(.075, .110, .040), float3(.14, .13, .05), b) * (1 + .6 * g), crs = lerp(float3(.33, .115, .15), float3(.42, .20, .055), step(.5, N(wp * .031 + 2).r)) * (.7 + .7 * c); col = lerp(col, crs, smoothstep(.53, .59, t + .05 * m) * .85 * (1 - .5 * saturate(up))); col = lerp(col, tu, max(gr * .75, saturate(up * 1.3) * .8) * smoothstep(.36, .54, u + .1 * m)); col = lerp(col, float3(.45, .37, .20) * (.8 + .4 * c), smoothstep(.625, .655, u) * .8);
            col = lerp(col, float3(.27, .25, .195), smoothstep(.70, .97, up + .4 * (b - .5)) * .65); ln = relief(ln, wp, .5, .45 * gr, fw); ln = relief(ln, wp, 1.1, .30, fw); s.rough = .82;
            if (F.spare.x > 1.5) { // crusts with frayed edges, pitted, one over the other
                float fr = .16 * (N(wp * .71 + 3).g - .5) + .12 * (c - .5) + .05 * m, q1 = N(wp * .12 + 6).r + fr, q2 = N(wp * .19 + 21).r + fr, q3 = N(wp * .31 + 33).r + fr, pt_ = smoothstep(.40, .22, N(wp * 1.3 + 2).b) * fad(fw, 10);
                float3 k0 = lerp(float3(.12, .095, .080), float3(.26, .21, .16), st) * (.6 + .8 * c); k0 = lerp(k0, float3(.40, .13, .17) * (.55 + .9 * c), smoothstep(.50, .62, q1) * .85); k0 = lerp(k0, float3(.48, .25, .065) * (.55 + .9 * c), smoothstep(.54, .66, q2) * .85); k0 = lerp(k0, float3(.24, .13, .29) * (.6 + .8 * c), smoothstep(.56, .68, q3) * .75);
                k0 = lerp(k0, float3(.085, .16, .045) * (1 + .7 * g), saturate(up * 1.2 + .1) * smoothstep(.42, .60, N(wp * .15 + 9).g + fr) * .8); col = k0 * (1 + .3 * m + .35 * g) * (1 - .5 * pt_) * lerp(1, .40, hol); ln = reliefN(ln, wp, .62, .5); ln = relief(ln, wp, 2.4, .5, fw); ln = relief(ln, wp, 6.5, .4, fw); }
            float dw = length(wp - F.wake); float wv = exp(-pow(dw / 42, 2)) * (.65 + .35 * sin(dw * .35 - F.time * 9)); float vn = abs(N(wp * .021 + 5).r - .5) + .35 * abs(N(wp * .075 + 2).r - .5); float ve2 = smoothstep(.016, .0, vn), au = exp(-vn * 18); float sz = N(wp * .11 + 8).g; s.emit += (float3(.03, .62, 1.0) * (ve2 * 3.4 + .32 * exp(-vn * 24)) + lerp(float3(.05, .8, 1.), float3(.55, .25, 1.), smoothstep(.45, .6, sz)) * po * au * smoothstep(.35, .6, sz) * 3.) * wv; }
        s.alb = col; break; }
    case M_OCEAN: { if (F.spare.y > 0) { // the sea seen from the air. edge: metres from the shore / 100, uv: foam that something made
            float2 x = wp.xz; float T = F.time, d = edge * 100, far = exp(-fw * .22); float gu = N(float3(x * .0023, .3)).r * .6 + N(float3(x * .0090, .7)).r * .4; float gust = smoothstep(.36, .62, gu); float2 xr = float2(.79 * x.x - .61 * x.y, .61 * x.x + .79 * x.y); float2 a = waterA.SampleLevel(wrapS, xr / (F.tileA * 2.37), 0).xy; a = float2(.79 * a.x + .61 * a.y, -.61 * a.x + .79 * a.y); float2 b = waterB.SampleLevel(wrapS, xr.yx / (F.tileB * .43), 0).yx; b = float2(.79 * b.x + .61 * b.y, -.61 * b.x + .79 * b.y);
            float2 sl = (waveSlope(x) * .62 + a * .45 + b * .35 * far) * lerp(.50, 1.05, gust);
            float w = d + 26 * (N(float3(x * .0085, .2)).r - .5) + 9 * (N(float3(x * .043, .6)).r - .5), ph = (w + T * 4.6) / 25., n_ = floor(ph), q = ph - n_, sh = smoothstep(120, 25, d) * smoothstep(-6, 3, d); float br = smoothstep(.46, .56, N(float3(x.x * .011 + n_ * 5.31, n_ * .73, .2)).r + .16 * exp(-max(d, 0) / 28)); sl.y += sh * .34 * cos(2 * PI * q + .4) * (.4 + .6 * br);
            float2 y = x + 5 * (float2(N(float3(x * .03, .7)).r, N(float3(x * .03, .1)).r) - .5); float2 yr = float2(.6 * y.x - .8 * y.y, .8 * y.x + .6 * y.y); float ce = .5 + (N(float3(y * .061, .33 + T * .01)).r + N(float3(yr * .0437, .13)).r - 1) * .72, fi = .5 + (N(float3(y * .33, .77)).g + N(float3(yr * .197, .5)).g - 1) * .7, g2 = N(float3(y * 1.1, .12)).g; float lace = smoothstep(.13, .015, abs(ce - .5) * .85 + (fi - .5) * .22);
            float roll_ = br * sh * saturate(exp(-q * 9) * 1.5), trail = br * sh * smoothstep(.85, .1, q), wc = smoothstep(.60, .67, N(float3(x.x * .0137 + T * .006, x.y * .0059, T * .012)).r * .50 + N(float3(xr.x * .0241, xr.y * .0113, .4 + T * .016)).r * .50) * smoothstep(.35, .6, N(float3(xr * .037, .2)).g) * gust * smoothstep(60, 140, d) * exp(-fw * .8);
            float hill_ = step(uv, -2.); float made = saturate(uv + 4 * hill_); float foam = saturate(max(max(roll_ * (.55 + .8 * g2), trail * lace * .85), max(wc * (.3 + .9 * g2) * .75, max(saturate(made * 1.7 - .7) * (.15 + .95 * smoothstep(.36, .60, fi * .55 + g2 * .45)), smoothstep(.05, .5, made) * max(lace, smoothstep(.5, .75, fi + .5 * made - .1)))))); foam = saturate(foam);
            float dep = max(d, 0) * .050 * (.62 + .8 * N(float3(x * .0062, .5)).r) + .15 + 60 * smoothstep(95, 300, d); float3 body = lerp(float3(.0065, .040, .078), float3(.020, .150, .175), exp(-dep * .22)); body = lerp(body, float3(.075, .34, .32), exp(-dep * .62)); body = lerp(body, F.sandCol * float3(.62, .74, .80) * .62, exp(-dep * 1.9)); body *= .84 + .34 * gu; body *= clamp(1 + 2.6 * dot(sl + float2(on.x, on.z) * -1.2, float2(-.42, .90)), .45, 1.9);
            float hg_ = wp.y - F.waterY - 1.55, th = smoothstep(1.5, 4.2, hg_ * saturate(dep)); if (hill_ > 0) { float2 dn = normalize(on.xz + 1e-4); float ac = dot(x, float2(-dn.y, dn.x)); float s1 = N(float3(x.x * .031, wp.y * .012 + T * .05, x.y * .010)).r, s2_ = N(float3(x.x * .13, wp.y * .030 + T * .12, x.y * .04)).g, s3 = N(float3(x.x * .42, wp.y * .07 + T * .2, .4)).g;      // thick below, thin and lit above, running down in cords
                float t_ = smoothstep(3., 24., hg_ + 26 * (s1 - .5) + 8 * (s2_ - .5)); th = t_ * clamp(.10 + 1.5 * (s1 * .5 + s2_ * .35 + s3 * .35 - .28), .0, 1.25); body *= lerp(1, .45 + 1.1 * s2_ * (.5 + s3), smoothstep(2., 9., hg_)); } body = lerp(body, float3(.045, .27, .27), th * .75); s.emit = body * (F.fogAmb * .85 + sky.sunCol * sky.sunDir.y * .30) * (1 - foam); s.alb = foam * float3(.80, .84, .86);
            ln = normalize(on + float3(-sl.x, 0, -sl.y)); s.f0 = .021 * (1 - .8 * foam); s.rough = lerp(lerp(.24, .05, far), .85, saturate(foam * 4)); if (foam > .05) ln = bump(ln, gradG(wp, .45) * .10, .12 * foam); break; }
        float2 sl = waveSlope(wp.xz + F.wind.xz * 0); float far = exp(-fw * .22); ln = normalize(on + float3(-sl.x, 0, -sl.y) * lerp(.35, 1, far) * tint.y);
        float steep = smoothstep(.75, .35, abs(on.y)); if (steep > 0) { // a standing face carries its ripples along itself, drawn upward
            float2 q = float2(wp.x, wp.y * .55 + F.time * 9); float2 s2 = waveSlope(q) * .8 + waveSlope(q * 2.7 + 31) * .45 + waveSlope(float2(q.x * .33, q.y * .12) + 7) * 1.1; float3 tx = normalize(cross(float3(0, 1, 0), on) + 1e-5), ty = cross(on, tx); ln = normalize(lerp(ln, normalize(on - (tx * s2.x + ty * s2.y) * .9), steep)); } s.f0 = .021; s.rough = lerp(.20, .045, far);
        float ft = N(float3(wp.xz * .045, .2)).r * .55 + N(float3(wp.xz * .23, F.time * .02)).g * .35 + (1 - N(float3(wp.xz * .06, F.time * .015 + .4)).b) * .35; float jac = waterA.SampleLevel(wrapS, wp.xz / F.tileA, 0).w;
        float foam = saturate(uv * 1.5 + jac * F.foamAmt - (1 - ft) * 1.05 + uv * .5); foam = foam * foam * (3 - 2 * foam); foam *= smoothstep(-.02, .10, uv + jac * F.foamAmt);
        { float2 q = wp.xz + 3.0 * (float2(N(float3(wp.xz * .035, .7)).r, N(float3(wp.xz * .035, .1)).r) - .5) / .2; float ce = N(float3(q * .052, .33 + F.time * .01)).r, fi = N(float3(q * .21, .77)).g, g2 = N(float3(q * .8, .12)).g; float lace = 1 - smoothstep(.0, .16, abs(ce - .5) * .8 + (fi - .5) * .22); float body = smoothstep(.50, .80, fi * .5 + g2 * .28 + ce * .30 + (foam - .8) * .5);
          foam *= saturate(max(lace * .85, body)); foam *= lerp(.72, 1.0, g2); }
        float th = saturate(edge); float up = saturate(on.y * .5 + .5); float bs = pow(saturate(dot(-V, sky.sunDir) * .5 + .5), 3);
        s.alb = F.deep * (.35 + .65 * up); s.emit = F.deep * F.fogAmb * .9 * up + F.deep * float3(.9, 1.7, 1.5) * sky.sunCol * th * bs * .20; if (steep > 0) { float2 q = float2(wp.x, wp.y + F.time * 9); float a1 = NS(float3(q.x * .030, q.y * .0035, .3)).r, a2 = NS(float3(q.x * .16, q.y * .012, .6)).g, a3 = NS(float3(q.x * .009, q.y * .006, .1)).r; // light through water of uneven thickness, drawn upward into fine cords
            s.emit *= lerp(1, clamp(.30 + 1.5 * (a1 * .45 + a2 * .25 + a3 * .45), .45, 1.7), steep); }
        foam *= 1 - .92 * steep; if (steep > 0) { // foam caught in the rising water: long torn strands, gathered into veils, with clear green between
            float2 q = float2(wp.x + 5 * (N(float3(wp.xy * .02, .8)).r - .5), wp.y + F.time * 9); float ve = N(float3(q.x * .016, q.y * .0065, .45)).r, s1 = N(float3(q.x * .11, q.y * .011, .15)).g, s2 = N(float3(q.x * .42, q.y * .045, .65)).r, br = N(float3(q * .09, .25)).g;
            float strand = smoothstep(.50, .66, s1 * .50 + ve * .34 + s2 * .18) * smoothstep(.30, .62, s2 * .6 + br * .45); foam = max(foam, .62 * strand * steep); s.emit *= lerp(1, .62 + .5 * smoothstep(.35, .65, ve), steep); }
        s.alb = lerp(s.alb, lerp(float3(.80, .84, .86), float3(.42, .66, .68), steep), foam); s.emit = lerp(s.emit * (1 - foam), s.emit + F.deep * sky.sunCol * bs * float3(.5, .55, .6) * .5, foam * steep); s.rough = lerp(s.rough, .85, saturate(foam * 5)); s.f0 *= 1 - .8 * saturate(foam * 3);
        if (foam > .05) ln = bump(ln, gradG(wp, .12) * .3 + gradG(wp, .45) * .10, .12 * foam); break; }
    case M_SURGE: { // the great wave. edge: how thin the water is; uv: foam. Its own face, drawn upward, lit from behind
        bool fr_ = uv > 1.5; float seam = fr_ ? saturate(edge) : 0; if (fr_) uv -= 2; bool cutw = edge > 4; float th = saturate(cutw ? edge - 8 : edge), T = F.time, hg_ = wp.y - F.waterY, far = exp(-fw * .55), face = smoothstep(.93, .60, abs(on.y)); float2 q = float2(wp.x, wp.y * .8 + T * 13.); if (cutw) { if (abs(on.x) > abs(on.z) * 1.1 + (N(wp * .06).r - .5) * 1.2) q = float2(wp.z * .9 + wp.y * .22 + T * 20., wp.y * .7 + T * 24.); } if (fr_) th = .30 * seam;
        float2 s2 = waveSlope(float2(q.x, q.y * .6)) * .55 * far + waveSlope(q * float2(2.7, 1.3) + 31) * .35 * far + waveSlope(float2(q.x * .33, q.y * .10) + 7) * .9; float3 tx = normalize(cross(float3(0, 1, 0), on) + 1e-5), ty = cross(on, tx); ln = normalize(on - (tx * s2.x + ty * s2.y) * lerp(.55, .75, face));
        float a1 = NS(float3(q.x * .030, q.y * .0045, .3)).r, a2 = NS(float3(q.x * .17, q.y * .016, .6)).g, a3 = NS(float3(q.x * .009, q.y * .006, .1)).r, a4 = NS(float3(q.x * .60, q.y * .05, .8)).r; float cord = a1 * .38 + a2 * .27 + a3 * .20 + a4 * .15 * far + .075 * (1 - far);
        float bs = pow(saturate(dot(-V, sky.sunDir) * .5 + .5), 2.5), thin = saturate(th * (.45 + 1.1 * cord)); float3 deep = float3(.0045, .040, .060), mid = float3(.012, .135, .150), hi = float3(.055, .245, .225); float3 body = lerp(lerp(deep, mid, smoothstep(.0, .45, thin)), hi, smoothstep(.42, 1.05, thin));
        body *= clamp(.34 + 1.35 * cord, .4, 1.7); s.emit = body * (F.fogAmb * 1.35 + sky.sunCol * (.030 + .30 * thin * bs)); s.alb = body * .25;
        float ve = N(float3(q.x * .016, q.y * .0065, .45)).r, s1 = N(float3(q.x * .11, q.y * .011, .15)).g, s3 = N(float3(q.x * .42, q.y * .045, .65)).r, br = N(float3(q * .09, .25)).g, fi = N(float3(q.x * .9, q.y * .16, .35)).g; float strand = smoothstep(.50, .64, s1 * .50 + ve * .34 + s3 * .18) * smoothstep(.30, .62, s3 * .6 + br * .45) * lerp(.7, smoothstep(.30, .62, fi), far);
        float3 fp = float3(wp.x, wp.y + T * 6, wp.z); float g1 = N(fp * .055).r, g2 = N(fp * .21).g, g3 = N(fp * .8).g, made = saturate(uv); float lace = smoothstep(.17, .02, abs(N(float3(q.x * .055, q.y * .028, .33)).r - .5) * .8 + (g2 - .5) * .24);
        float cl_ = 1 - .80 * smoothstep(.060, .022, fw), fr2 = far * cl_; g3 = lerp(.5, g3, cl_); g2 = lerp(N(fp * .06 + .3).g, g2, cl_); if (fr_) made = lerp(saturate(made * 1.5 + .12), made, cl_); float g4 = N(fp * 2.3 + .4).r, lo_ = g1 * .30 + g2 * .34 + g3 * .22 * far + g4 * .14 * fr2 + .07 * (far - fr2) + .18 * (1 - far), cav = lerp(1, smoothstep(.30, .66, lo_), lerp(.45, 1, cl_));      // clumps with shade between them
        float solid = smoothstep(.34, .84, made + (g1 - .5) * .85 + (g2 - .5) * .62 + (g3 - .5) * .20 * far + (g4 - .5) * .06 * far); float foam = saturate(max(solid, max(strand * .62 * face * lerp(.3, 1, cl_), lace * smoothstep(.12, .45, made) * .8 * cl_)));
        s.alb = lerp(s.alb, lerp(float3(.40, .55, .58), float3(.95, .97, .97), cav) * lerp(.72, 1.06, smoothstep(.30, .70, g2 * .5 + g3 * .5)), foam); s.alb *= lerp(1, .34, seam * foam); float upl = saturate(on.y * .62 + .38) * lerp(1, .42, seam); s.emit = lerp(s.emit, (F.fogAmb * float3(.20, .235, .245) * (.05 + 1.75 * upl * upl) + sky.sunCol * float3(.030, .034, .032) * bs * (.4 + th)) * lerp(float3(.30, .46, .50), 1.1, cav), foam * .85); s.f0 = .021 * (1 - .85 * foam); s.rough = lerp(lerp(.26, .07, far), .85, saturate(foam * 4)); s.trans = .35 * foam;
        if (foam > .05) ln = normalize(lerp(ln, bump(on, gradG(fp, .10) * .45 + gradG(fp, .38) * .42 * far * lerp(.08, 1, cl_) + gradG(fp, 1.3) * .10 * fr2, .20), foam)); break; }
    case M_MIRROR: { // what a dome of glass shows of the world in front of it: beach, the line of the wave, sky. uv: x + 4 * size, edge: y (both -1..1 on the glass). Lets the rest through.
        float K = floor((uv + 2) / 4), T = F.time, hh = K / 250; float2 q = float2(uv - 4 * K, edge * 2 - 1); float r2 = dot(q, q), r = sqrt(r2); float2 g = q / max(1 - .42 * r2, .3);      // straight lines bow outward, as on any ball
        float hor = -.26, crown = hh * (1 - .10 * g.x * g.x) * (1 + .16 * (N(float3(g.x * .16, T * .05, .3)).r - .5) + .10 * (N(float3(g.x * .7, T * .12, .6)).g - .5)), y = g.y - hor, k = y / max(crown, 1e-3), soft = .012 + .02 * r2;
        float3 sk = lerp(float3(.95, .80, .60), float3(.20, .36, .62), smoothstep(0, 1.1, y)); sk += float3(1.6, 1.1, .6) * exp(-dot(g - float2(.42, .30), g - float2(.42, .30)) * 14); float cl = smoothstep(.52, .70, N(float3(g.x * .22, g.y * .6, .7)).r); sk = lerp(sk, float3(1, .90, .78), cl * .5);
        float st = N(float3(g.x * 1.6, k * .16 - T * .10, .4)).r; float3 wv = lerp(float3(.02, .15, .19), float3(.10, .52, .48), smoothstep(.25, .95, k + (st - .5) * .5)); wv = lerp(wv, 1.0, saturate(smoothstep(.86, .99, k + (st - .5) * .16) + smoothstep(.30, .02, k + (st - .5) * .5) * .85));
        float3 gd_ = lerp(float3(.42, .27, .15), float3(.80, .58, .34), smoothstep(-.7, 0, y)) * (.8 + .5 * (N(float3(g.x * .5, y * 3, .2)).g - .5));
        float over_ = smoothstep(-soft, soft, y), inw = over_ * smoothstep(soft, -soft, y - crown); float3 pic = lerp(gd_, sk, over_); pic = lerp(pic, wv, inw);
        float edge_ = smoothstep(1.0, .72, r), fr = lerp(.20, .55, smoothstep(.25, 1, r)), a = edge_ * lerp(fr, .80, inw * smoothstep(.02, .25, hh + .1));
        s.delta = 4; s.emit = pic * a * .85; s.alb = 1 - a * .80; break; }
    case M_BED: { // the sea floor with the sea gone. uv: depth of the water left standing (m), edge: 0 low and soaked .. 1 high and draining
        float2 x = wp.xz; float far = exp(-fw * .9), nr = exp(-fw * 7); float big = N(float3(x * .0061, .4)).r, md = N(float3(x * .029, .8)).r, sm = N(float3(x * .23, .3)).g; float g1 = gd(wp, .75, fw), g2 = gd(wp + 5, 2.6, fw), g3 = gd(wp + 9, 8., fw);
        float w = N(float3(x * .012, .1)).a * 6, ph = x.y * 5.6 + x.x * .9 + w * 4 + N(float3(x * .07, .6)).a * 3; float flat_ = smoothstep(.40, .58, N(float3(x * .021, .27)).r), rp = nr * (1 - .75 * flat_); ln = bump(ln, float3(.9, 0, 5.6) * (cos(ph) + .4 * cos(2 * ph + .7)) * .030, rp); float cr = sin(ph) * rp;
        float phb = (x.y + 14 * md) * .52 + x.x * .06; ln = bump(ln, float3(.06, 0, .52) * cos(phb) * .22, far * .7);
        float3 col = F.sandCol * lerp(float3(.52, .47, .42), float3(.80, .74, .65), saturate(edge * .7 + (md - .5) * 1.1 + .2)); col *= 1 + .14 * g1 + .22 * g2 + .22 * g3 + .22 * cr; col = lerp(col, float3(.105, .100, .070), smoothstep(.56, .72, big * .5 + md * .5 + .06 * g1) * .55); // silt
        float weed = smoothstep(.60, .70, N(float3(x * .047, .9)).r * .55 + sm * .32 + big * .18) * (1 - .5 * saturate(edge)); col = lerp(col, lerp(float3(.035, .060, .018), float3(.11, .085, .025), sm), weed * .8);
        float film = saturate(.95 - edge * .55 + (N(float3(x * .055, .15)).r - .5) * 1.6 - .5 * weed); float dep = max(uv, 0) + .10 * smoothstep(.60, .66, N(float3(x * .041, .55)).r * .6 + md * .4) * (1 - weed); float pool = smoothstep(.004, .035, dep);
        float lc = N(float3(x * .13, .33 + F.time * .002)).r, lace = smoothstep(.09, .012, abs(lc - .5) * .8 + (sm - .5) * .16) * smoothstep(.50, .66, N(float3(x * .017, .7)).r) * (.35 + .65 * g01(g2)) * lerp(.35, 1, far);
        s.alb = col * lerp(1, .72, film); s.rough = lerp(.62, .20, film); s.f0 = lerp(.03, .022, film); if (nr > .05) ln = relief(ln, wp, 3.1, .25 * (1 - pool), fw);
        float3 wat = lerp(float3(.075, .105, .085), float3(.018, .072, .080), smoothstep(.05, .9, dep)); s.alb = lerp(s.alb, s.alb * .45 + wat * .6, pool); s.rough = lerp(s.rough, .035, pool); float2 rs = waveSlope(x * 2.3) * .05 + waveSlope(x * .7) * .03; ln = normalize(lerp(ln, normalize(float3(-rs.x, 1, -rs.y)), pool));
        s.alb = lerp(s.alb, float3(.80, .80, .76), lace * .72); s.rough = lerp(s.rough, .8, lace); break; }
    case M_FOAM: s.alb = float3(.95, .97, .98); s.rough = .12; s.trans = .62; break;
    case M_SAIL: case M_TSAIL: {
        float2 q = op.xy * ds; float v = smoothstep(.10, .02, abs(frac(q.y * 1.4 + N(p * .1).r * 1.5) - .5)); float a = N(p * .4).r; float w = N(p * 1.4).g; bool big = mat == M_TSAIL;
        s.alb = lerp(float3(.80, .60, .33), float3(.84, .70, .50), a) * (.82 + .35 * w); s.alb = lerp(s.alb, float3(.25, .14, .06), v * .65); s.trans = lerp(.55, .30, v); s.rough = .28 + .2 * w;
        if (big) { float4 pn = panels(op * ds, on, .9, seed); s.alb = lerp(float3(.70, .63, .53), float3(.80, .58, .36), a * .7) * (.7 + .45 * w); s.alb *= 1 - .6 * pn.z; s.alb *= .82 + .3 * pn.w; ln = planeBump(ln, pn.xy * .5); s.trans = .38; s.rough = .35; float st = smoothstep(.52, .7, N(float3(op.x * ds * 1.3, op.y * ds * .07, seed)).r); s.alb = lerp(s.alb, s.alb * float3(.45, .36, .30), st * .7); }
        s.alb = lerp(s.alb, float3(.12, .11, .10), edge * .8); break; }
    case M_TPORC: case M_TORANGE: case M_TSTEEL: case M_TBRASS: {
        float3 q = op * ds; float4 pn = panels(q, on, .55, seed); float a = N(q * .06 + seed).r, b = N(q * .5).g, c = N(q * .23).r; bool st = mat == M_TSTEEL, br = mat == M_TBRASS;
        s.alb = mat == M_TPORC ? float3(.74, .69, .60) : (st ? float3(.17, .17, .18) : (br ? float3(.80, .55, .24) : float3(.72, .15, .03))); s.metal = st || br ? 1 : 0; s.rough = st ? .36 : (br ? .28 : (mat == M_TSTEEL ? .36 : .24));
        s.alb *= (.86 + .24 * pn.w) * (.82 + .36 * a); s.rough += (pn.w - .5) * .16 + (b - .5) * .2; ln = planeBump(ln, pn.xy * (st ? .8 : .6)); s.alb *= 1 - .72 * pn.z;
        float3 dq = float3(wp.x * .9, wp.y * .07, wp.z * .9) * ds * .085; float streak = smoothstep(.50, .74, NS(dq).r + (c - .5) * .3) * saturate(1.2 - abs(n.y)); s.alb = lerp(s.alb, s.alb * float3(.42, .33, .26), streak * (st ? .35 : .42));
        float grime = smoothstep(.52, .30, c); s.alb = lerp(s.alb, s.alb * float3(.55, .5, .45), grime * .6); s.rough = saturate(s.rough + grime * .22 + streak * (st ? .05 : .16));
        if (!st && !br) { // fired glaze: warm body, fine craquelure stained by salt water, thinning to clay at the edges
            float cf = exp(-fw * ds * 5); float k1 = abs(NS(q * .55 + seed * 5).r - .5), k2 = abs(NS(q * 1.5 + 11).g - .5); float ck = max(smoothstep(.016, .002, k1), .55 * smoothstep(.020, .003, k2) * smoothstep(.45, .60, a)) * cf;
            s.alb *= 1 - .55 * ck; s.rough = lerp(s.rough, .6, ck); s.alb = lerp(s.alb, s.alb * float3(1.08, .98, .84), smoothstep(.4, .65, NS(q * .11 + 3).r)); s.f0 = .055; }
        float w = smoothstep(.6, .85, edge * .75 + (b - .5) * 1.0); s.alb = lerp(s.alb, st ? float3(.46, .44, .42) : float3(.24, .20, .16), w * .8); s.metal = max(s.metal, w * .8);
        ln = bump(ln, gradG(q, .8), .003); float wet = smoothstep(26, 0, wp.y - F.waterY) * F.wetY; s.rough = lerp(s.rough, .12, wet * .7); s.alb *= lerp(1, .55, wet); break; }
    }
    s.n = mat == M_SURGE || mat == M_BED || mat == M_DUNE || mat == M_BEACH || mat == M_SEABED || mat == M_OCEAN ? ln : normalize(mul(rot, ln));
    if (mat == M_GRAIN && F.storm1.z > 0) { float du = F.storm1.z * (.35 + .5 * smoothstep(-.1, .7, n.y)); s.alb = lerp(s.alb, F.sandCol * .95, du); s.rough = lerp(s.rough, .92, du); }      // desert stones wear the desert's dust
    if (mat != M_GRAIN && mat != M_IRIS && mat != M_EMIT && mat != M_LAMP && mat < 28 && mat != M_ROCK && mat != M_MOSS && mat != M_OCEAN) s.alb *= tint.rgb;
    s.rough = clamp(s.rough, .035, 1); if (dot(s.n, V) < .02) s.n = normalize(s.n + V * (.03 - dot(s.n, V)));
    return s;
}

struct Hit { bool ok; float t; uint inst; uint prim; float2 bc; bool front; };
Hit trace(float3 o, float3 d, float tmin, float tmax, uint mask) {
    RayQuery<RAY_FLAG_FORCE_OPAQUE> q; RayDesc r; r.Origin = o; r.Direction = d; r.TMin = tmin; r.TMax = tmax; q.TraceRayInline(tlas, 0, mask, r); q.Proceed();
    Hit h; h.ok = q.CommittedStatus() == COMMITTED_TRIANGLE_HIT; h.t = h.ok ? q.CommittedRayT() : tmax; h.inst = q.CommittedInstanceID(); h.prim = q.CommittedPrimitiveIndex(); h.bc = q.CommittedTriangleBarycentrics(); h.front = q.CommittedTriangleFrontFace(); return h;
}
bool occluded(float3 o, float3 d, float tmin, float tmax) {
    RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_ACCEPT_FIRST_HIT_AND_END_SEARCH> q; RayDesc r; r.Origin = o; r.Direction = d; r.TMin = tmin; r.TMax = tmax; q.TraceRayInline(tlas, 0, 1, r); q.Proceed();
    return q.CommittedStatus() == COMMITTED_TRIANGLE_HIT;
}
float causticAt(float3 p) { // light focused by the surface above
    if (F.underwater < .5) return 1; float3 q = p + sky.sunDir * (F.waterY - p.y) / max(.2, sky.sunDir.y); float2 x = q.xz * .016; float t = F.time * .045;
    float a = abs(N(float3(x, t)).r - .5) + .6 * abs(N(float3(x * 1.9 + .3, t * 1.4 + .5)).r - .5); float depth = (F.waterY - p.y); float sharp = saturate(1 - depth * .004);
    return lerp(1, .22 + 3.4 * exp(-a * 15) * sharp + .3, F.caustic);
}
float3 sunThrough(float3 p) { float3 c = sky.sunCol; if (F.underwater > .5) c *= exp(-F.waterAbs * max(0, F.waterY - p.y) / max(.25, sky.sunDir.y)) * causticAt(p); return c; }

// Media: height fog + drifting noise + advected puffs. Returns density, writes density-weighted colour.
float media(float3 p, out float3 col) {
    float d = F.fogD * exp(-max(p.y - F.fogY, 0) / F.fogH); if (F.fogNoise > 0) { float3 q = p * F.fogScale - F.wind * F.time * F.fogScale; float n = N(q).r * .65 + N(q * 2.7).r * .35; d *= max(0, 1 + F.fogNoise * (n - .5) * 5); }
    col = F.fogCol * d;
    for (uint i = 0; i < F.nPuffs; i++) {
        Puff f = puffs[i]; float3 q = (p - f.p) * float3(1, f.flat, 1) / f.r; float r2 = dot(q, q); if (r2 > 1) continue;
        float n = N((p - f.p - f.vel * F.time * .0) / f.r * .33 + float(i) * .137 + F.time * .015).r * .62 + N((p - f.p) / f.r * 1.15 + float(i) * .31).r * .38; if (F.puffShade > 0) n += (N((p - f.p) / f.r * 3.1 + float(i) * .53).r - .5) * .34 + (N((p - f.p) / f.r * 7.7 + float(i) * .71).r - .5) * .16; float e = saturate((1 - sqrt(r2)) * 1.5 + (n - .5) * 3.4 - .28) * smoothstep(1., .45, r2); float dd = f.d * e; d += dd; col += f.c * dd;
    }
    col /= max(d, 1e-9); return d;
}

// Sunlight left at p after the dust between it and the sun: the chord through every puff.
float dustSun(float3 p) {
    float od = 0; for (uint i = 0; i < F.nPuffs; i++) { Puff f = puffs[i]; float3 q = p - f.p; float b = dot(q, sky.sunDir), R = f.r * .72, k = b * b - dot(q, q) + R * R; if (k <= 0) continue; k = sqrt(k); od += f.d * max(0, k - b - max(0, -b - k)); }
    od *= F.puffShade; return .80 * exp(-od) + .20 * exp(-od * .22);
}


// A haboob: one body of dust with a rolling, cauliflower front. storm0 = front z, height scale, density, clock; storm1 = centre x, travel per frame, fine sand, streamers.
float bil(float3 q) { float w = N(q).b; return 1 - w * w * 1.25; }      // round heads, sharp creases
float stormSD(float3 p, int oct) {
    float x = p.x - F.storm1.x, z = p.z - F.storm0.x, H = 118 * F.storm0.y, T = F.storm0.w; float3 k = float3(x, p.y, z);
    float lob = (N(float3(x * .0052, .21, T * .006)).r - .5) * 2; H *= 1 + .55 * (N(float3(x * .0041, .63, T * .004)).r - .5) * 2; float h = saturate(p.y / H);
    float face = z + lerp(.0014, .0007, F.spare.x) * x * x - 34 * lob + 46 * h * h - 13 * exp(-pow((h - .13) / .13, 2)); float top = (p.y - H) * .8 - 10 * saturate(-z / 120); float m = max(face, top), g = max(26 - abs(face - top), 0); float sd = m + g * g / 104;
    if (sd > 44) return sd - 30; float base = sd;
    float3 q = k + float3(0, -T * 5.5, T * 2.5); q += (float3(N(k * .0075 + T * .010).r, N(k * .0075 + 3.7 + T * .010).r, N(k * .0075 + 7.1).r) - .5) * 30;
    float a = bil(q * .0031); sd -= lerp(25, 21, F.spare.x) * (a - .35); base = sd; if (oct > 1) { float3 q2 = q + float3(3, -T * 2.5, 5); q2 += (float3(N(k * .023).r, N(k * .023 + 3.1).r, N(k * .023 + 5.3).r) - .5) * 9; float b = bil(q2 * .0076); sd -= lerp(11.5, 10.5, F.spare.x) * (b - .35) * (.55 + .75 * a);
        if (oct > 2) { float3 q3 = q2 + float3(7, -T * 2.2, 1); q3 += (float3(N(k * .07).r, N(k * .07 + 2.3).r, N(k * .07 + 4.9).r) - .5) * 3.2; float c = bil(q3 * .0185); sd -= lerp(5.0, 3.6, F.spare.x) * (c - .35) * (.45 + .85 * b); if (oct > 3) sd -= lerp(2.3, 1.1, F.spare.x) * (bil(q3 * .046 + float3(.3, -T * .05, .1)) - .35) * (.4 + .9 * c) + 1.0 * (N(q3 * .16).r - .5) + F.spare.x * (7.5 * (N(q * .031 + float3(0, -T * .02, 0)).r - .5) + 5 * (N(q3 * .055).r - .5)); } }
    return max(sd, base - lerp(8, 5, F.spare.x));      // nothing breaks loose and floats
}
float stormSun(float3 p, float3 l, float j) { float od = 0, t = 0, s = 2.2; for (int i = 0; i < 6; i++) { float3 q = p + l * (t + s * j); float sd = stormSD(q, i < 3 ? 3 : 2); od += saturate(-sd / 5) * s; t += s; s *= 1.75; if (sd > 40) break; } return od * .15; }
struct StormHit { bool ok; float t; float tr; float3 n; float3 L; float3 a; };
StormHit stormTrace(float3 o, float3 d, float tmax, inout Rng rng, bool cheap) {
    StormHit r; r.ok = false; r.t = tmax; r.tr = 0; r.n = 0; r.L = 0; r.a = 0; if (F.storm0.z <= 0) return r; float tm = min(tmax, 700), t = 0, j = rng.next(), od = -log(max(1 - rng.next(), 1e-6)), inn = clamp(.45 / F.storm0.z, 1.0, 9), acc = 0; bool thin = F.storm0.z < .5; float sw = 0, pt = -1, pu = rng.next(); int ns = cheap ? 14 : 72; float3 p = o; bool hit = false;
    for (int i = 0; i < ns; i++) { p = o + d * t; float sd = stormSD(p, cheap ? 1 : (t > 330 ? 3 : 4)); if (cheap) { if (sd < 1) { hit = true; break; } t += max(sd * .9, 6); }
        else { float den = F.storm0.z * lerp(1, .42, F.spare.x) * saturate(.15 - sd / lerp(4.2, 13, F.spare.x)); if (F.storm0.z < .3 && den > 0) { float3 g = float3(p.x, p.y * 1.6, p.z) * .021 - float3(.02, 0, .30) * F.storm0.w; float v = N(g).r * .65 + N(g * 2.9 + 3).r * .35; den *= lerp(1, saturate((v - .34) * 5.5) * 1.9 + .12, smoothstep(.3, .1, F.storm0.z)); } float dt = sd > .3 ? max(sd * .55, .7) : inn * (.5 + j); j = frac(j + .618); if (thin) { if (den > 0) { float w = exp(-acc) * (1 - exp(-den * dt)); sw += w; if (pu < w / sw) { pu /= w / sw; pt = t + dt * .5; } else pu = (pu - w / sw) / (1 - w / sw); acc += den * dt; if (acc > 6) break; } } else if (den > 0) { if (acc + den * dt > od) { t += (od - acc) / den; hit = true; break; } acc += den * dt; } t += dt; }
        if (t > tm || (d.y > .02 && p.y > 330)) break; }
    if (thin && !cheap && pt > 0 && pt < tm) { hit = true; t = pt; r.tr = exp(-acc); }
    if (!hit || t > tm) return r; p = o + d * t; r.ok = true; r.t = t; float hh = saturate(p.y / (110 * F.storm0.y));
    float3 lo = float3(.52, .265, .115), hi = lerp(float3(.97, .68, .41), float3(.93, .56, .28), F.spare.x); float3 al = lerp(lo, hi, smoothstep(0, .75, hh)); r.a = al;
    if (cheap) { r.L = al * (F.fogAmb * .8 + sky.sunCol * .028); return r; }
    float e = lerp(1.1, 3.2, F.spare.x); float s0 = stormSD(p, 4); r.n = normalize(float3(stormSD(p + float3(e, 0, 0), 4) - s0, stormSD(p + float3(0, e, 0), 4) - s0, stormSD(p + float3(0, 0, e), 4) - s0) + 1e-5);
    float so = stormSun(p, sky.sunDir, rng.next()), dn = saturate(F.storm0.z * 4); so *= dn; so *= lerp(1, .55, F.spare.x); float sh = .74 * exp(-so) + .26 * exp(-so * .20); float ao = saturate(.18 + .5 * stormSD(p + r.n * 6, 3) / 6 + .32 * saturate(stormSD(p + float3(0, 16, 6), 2) / 16)); ao = lerp(1, ao, dn);
    float wrap = lerp(1, lerp(.30, .48, F.spare.x) + lerp(.95, .70, F.spare.x) * saturate(dot(r.n, sky.sunDir) * .75 + .25), dn), c = dot(d, sky.sunDir); float ph = .066 + .10 * pow(saturate(c), 6);
    r.L = al * sky.sunCol * ph * sh * wrap * 1.25 + al * lerp(float3(.72, .42, .24), 1, ao) * (F.fogAmb * lerp(.42, 1.30, .5 + .5 * r.n.y) * ao);
    r.a = saturate(al * (.25 + .75 * sh * wrap));
    if (F.nLights > 0) for (uint li = 0; li < min(F.nLights, 4u); li++) { Light l = lights[li]; float3 v = l.p - p; float q2 = dot(v, v); r.L += al * l.c * PI * l.r * l.r / (q2 + l.r * l.r * 4) / (4 * PI) * (.5 + .5 * saturate(dot(r.n, v / sqrt(q2)))); }
    return r;
}

struct March { float T; float3 L; };
March march(float3 o, float3 d, float tmax, inout Rng rng, bool cheap) {
    March m; m.T = 1; m.L = 0; if (F.fogD <= 0 && F.nPuffs == 0) return m; float tm = min(tmax, F.fogMax);
    if (cheap) { float yb = o.y + d.y * min(tm, F.fogH) * .5; float od = F.fogD * exp(-max(yb - F.fogY, 0) / F.fogH) * tm; m.T = exp(-min(od, 20)); m.L = (1 - m.T) * F.fogCol * F.fogAmb; return m; }
    const int NS = F.marchN > 0 ? int(F.marchN) : 14; float j = rng.next(); float od = 0; float ph = hg(dot(d, sky.sunDir), F.fogG) * .75 + hg(dot(d, sky.sunDir), .1) * .25; float sumw = 0; float3 pick = o; float pw = 0; float3 pcol = 0; float u = rng.next(); float pt = 0;
    float prev = 0; float3 amb = 0;
    for (int i = 0; i < NS; i++) {
        float a = (i + j) / NS; float t = tm * a * a; float dt = tm * (2 * a) / NS; float3 p = o + d * t; float3 c; float den = media(p, c); float dod = den * dt; float w = exp(-od) * (1 - exp(-dod)); od += dod;
        if (w > 0) { sumw += w; amb += w * c; if (u < w / sumw) { u = u / (w / sumw); pick = p; pcol = c; pt = t; } else u = (u - w / sumw) / (1 - w / sumw); }
        if (od > 7) break;
    }
    m.T = exp(-od); if (sumw <= 0) return m;
    float3 ab = F.underwater > .5 ? exp(-F.waterAbs * pt) : 1; float ds = F.puffShade > 0 ? dustSun(pick) : 1; m.L = amb * F.fogAmb * ab * lerp(.45, 1, ds);
    float3 ld = coneDir(sky.sunDir, cos(sky.sunSize), rng.next2()); if (!occluded(pick, ld, .001, 1e5)) m.L += sumw * pcol * sunThrough(pick) * ph * ab * ds;
    if (F.nLights > 0) { uint li = min(uint(rng.next() * F.nLights), F.nLights - 1); Light l = lights[li]; float3 v = l.p - pick; float r = length(v); if (!occluded(pick, v / r, .001, r - l.r * 1.05)) m.L += sumw * pcol * l.c * F.nLights * PI * l.r * l.r / (r * r + l.r * l.r * 4) / (4 * PI) * ab; }
    return m;
}

float3 fres(float3 f0, float c) { return f0 + (1 - f0) * pow(saturate(1 - c), 5); }
float G1(float a2, float c) { return 2 * c / (c + sqrt(a2 + (1 - a2) * c * c)); }
float3 evalB(Surf s, float3 V, float3 L, out float3 thru) { // bsdf * cos for reflection; thru = translucent lobe
    float nl = dot(s.n, L), nv = max(.02, dot(s.n, V)); thru = 0; float3 dif = s.alb * (1 - s.metal);
    if (nl <= 0) { thru = dif * s.trans * -nl / PI; return 0; }
    float3 H = normalize(V + L); float nh = saturate(dot(s.n, H)), vh = saturate(dot(V, H)); float a2 = pow(max(s.rough, .06), 4); float D = a2 / (PI * pow(nh * nh * (a2 - 1) + 1, 2)); float3 f0 = lerp(s.f0, s.alb, s.metal); float3 Fr = fres(f0, vh);
    return dif * (1 - s.trans) * (1 - Fr) * nl / PI + D * Fr * G1(a2, nl) * G1(a2, nv) / (4 * nv);
}

float2 project(Cam c, float3 p) { float3 q = p - c.p; float z = dot(q, c.z); return float2(dot(q, c.x) / (z * c.tanX), -dot(q, c.y) / (z * c.tanY)) * .5 + .5; }

[shader("compute")][numthreads(8, 8, 1)]
void main(uint3 id: SV_DispatchThreadID) {
    if (any(id.xy >= F.res)) return; uint pi = id.y * F.res.x + id.x; float3 sumC = 0, sumA = 0, sumN = 0; float4 mot = 0; float depth0 = 0;
    for (uint si = 0; si < F.spp; si++) {
        Rng rng; rng.pix = id.xy; rng.frame = F.frame; rng.idx = F.sampleBase + si; rng.dim = 0;
        Cam c; float u = F.subTime; c.p = lerp(F.c0.p, F.c1.p, u); c.x = normalize(lerp(F.c0.x, F.c1.x, u)); c.y = normalize(lerp(F.c0.y, F.c1.y, u)); c.z = normalize(lerp(F.c0.z, F.c1.z, u)); c.tanX = lerp(F.c0.tanX, F.c1.tanX, u); c.tanY = lerp(F.c0.tanY, F.c1.tanY, u); c.focus = lerp(F.c0.focus, F.c1.focus, u); c.aperture = lerp(F.c0.aperture, F.c1.aperture, u);
        float2 j = rng.next2(); j = float2(j.x < .5 ? sqrt(2 * j.x) - 1 : 1 - sqrt(2 - 2 * j.x), j.y < .5 ? sqrt(2 * j.y) - 1 : 1 - sqrt(2 - 2 * j.y)) * .85 + .5;
        float2 uv = (id.xy + j) / F.res * 2 - 1; float3 d = normalize(c.z + c.x * uv.x * c.tanX - c.y * uv.y * c.tanY); float3 o = c.p; float2 lu = rng.next2();
        if (c.aperture > 0) { // seven-bladed iris
            float r = sqrt(lu.x), a = lu.y * 2 * PI; float seg = 2 * PI / 7; float k = cos(seg * .5) / cos(fmod(a, seg) - seg * .5); float2 l = float2(cos(a), sin(a)) * r * lerp(1, k, .8) * c.aperture; float3 fp = o + d * (c.focus / dot(d, c.z)); o += c.x * l.x + c.y * l.y; d = normalize(fp - o); }
        float3 T = 1, L = 0; bool delta = true; float pathRough = 0; bool gotAux = false; float3 auxA = 0, auxN = 0; float dist = 0; float pix = 2 * F.c0.tanX / F.res.x; bool inside = false; uint nb = 0; float3 fogT = 1; bool firstSeg = true;
        for (uint it = 0; it < F.bounces + 6 && nb < F.bounces; it++) {
            Hit h = trace(o, d, 1e-4 + dist * 2e-6, 1e6, 0xff); float t = h.ok ? h.t : 1e6;
            StormHit sh; sh.ok = false; if (F.storm0.z > 0) sh = stormTrace(o, d, t, rng, !firstSeg); March m = march(o, d, sh.ok && sh.tr <= 0 ? sh.t : t, rng, !firstSeg);
            if (sh.ok) { m.L += m.T * (1 - sh.tr) * sh.L; m.T *= sh.tr; if (!gotAux && F.storm0.z >= .5) { auxA = sh.a; auxN = sh.n; gotAux = true; if (si == 0) { float3 wp = o + d * sh.t; mot = float4(project(F.prev, wp - float3(0, 0, F.storm1.y)) - project(c, wp), 0, 1); depth0 = dist + sh.t; } } }
            float3 ab = F.underwater > .5 ? exp(-F.waterAbs * min(t, 1e4)) : 1;
            float3 inL = T * m.L; if (nb > 0) inL = min(inL, F.clampI); L += inL; T *= m.T * ab; if (max(T.x, max(T.y, T.z)) < .002) { if (!gotAux) { auxA = F.fogCol; } break; }
            if (!h.ok) { float3 e = skyRad(d, firstSeg, delta); if (F.underwater > .5) e = F.fogAmb * .5; e *= T; if (nb > 0) e = min(e, F.clampI); L += e; if (!gotAux) { auxA = saturate(e / (1 + lum(e))); auxN = 0; if (si == 0) { depth0 = 1e6; float3 wp = c.p + d * 1e5; mot = float4(project(F.prev, F.prev.p + d * 1e5) - project(c, wp), 0, 1); } gotAux = true; } break; }
            Inst I = insts[h.inst]; MeshInfo mi = meshes[I.mesh]; uint3 tri = uint3(indices[mi.i0 + h.prim * 3], indices[mi.i0 + h.prim * 3 + 1], indices[mi.i0 + h.prim * 3 + 2]) + mi.v0; Vertex a = verts[tri.x], b = verts[tri.y], e = verts[tri.z]; float3 w = float3(1 - h.bc.x - h.bc.y, h.bc);
            float3 op = a.p * w.x + b.p * w.y + e.p * w.z; float3 on = normalize(a.n * w.x + b.n * w.y + e.n * w.z); float3 og = normalize(cross(b.p - a.p, e.p - a.p));
            float4 r0 = lerp(I.a0, I.b0, u), r1 = lerp(I.a1, I.b1, u), r2 = lerp(I.a2, I.b2, u); float3x3 R = float3x3(r0.xyz, r1.xyz, r2.xyz); float3 wp = mul(R, op) + float3(r0.w, r1.w, r2.w);
            float det = determinant(R); float3 gn = normalize(mul(R, og)); float sc = pow(abs(det), 1.0 / 3); float3 V = -d;
            // non-uniform scale: normals via cofactor
            float3x3 cof = float3x3(cross(R[1], R[2]), cross(R[2], R[0]), cross(R[0], R[1])); if (det < 0) cof = -cof; float3 n = normalize(mul(cof, on)); gn = normalize(mul(cof, og)); if (dot(gn, n) < 0) gn = -gn;
            bool front = dot(gn, V) > 0; bool glass = I.mat == M_DROP || I.mat == M_CORNEA || I.mat == M_BUBBLE; dist += t;
            if (!front && !glass) { n = -n; gn = -gn; on = -on; } if (!glass && dot(n, V) < 0) n = normalize(n - 1.02 * dot(n, V) * V);
            Surf s = shade(I.mat, op, on, wp, n, lerp(0, 1, a.edge * w.x + b.edge * w.y + e.edge * w.z), a.uv * w.x + b.uv * w.y + e.uv * w.z, I.seed, I.tint, dist * pix * (nb > 0 && !delta && worldMat(I.mat) ? 14 : 1), R / sc, V, front);
            bool surfBelow = I.mat == M_OCEAN && F.underwater > .5;
            if (si == 0 && !gotAux && (s.delta == 0 || surfBelow)) { float3 v0 = float3(dot(I.a0, float4(op, 1)), dot(I.a1, float4(op, 1)), dot(I.a2, float4(op, 1))), v1 = float3(dot(I.b0, float4(op, 1)), dot(I.b1, float4(op, 1)), dot(I.b2, float4(op, 1))); float3 pp = wp - (v1 - v0) / max(F.shutter, 1e-3); mot = float4(project(F.prev, pp) - project(c, wp), 0, 1); depth0 = dist; }
            float eps = 1e-4 * max(1, dist * .02) + 2e-5 * length(wp);
            if (surfBelow) { // looking up through the surface: refract to sky or total internal reflection
                if (!gotAux) { auxA = .5; auxN = s.n; gotAux = true; } float c1 = dot(s.n, V); float k = 1 - 1.77 * (1 - c1 * c1);
                if (k <= 0) { d = reflect(d, s.n); o = wp + gn * eps; T *= .9; } else { float3 rd = normalize(1.33 * d + (1.33 * c1 - sqrt(k)) * s.n); L += T * min(skyRad(rd, false, false) + sky.sunCol * pow(saturate(dot(rd, sky.sunDir)), 180) * 6, 60) * .9; break; }
                nb++; firstSeg = false; delta = true; continue; }
            if (s.delta == 4) { L += T * s.emit; T *= s.alb; o = wp + d * eps; continue; }      // a reflection that lies on glass: added, and the rest goes on
            if (s.delta == 1) { float fr = .04 + .96 * pow(1 - abs(dot(n, V)), 5); if (dot(n, V) < 0) fr = 0; if (rng.next() < fr) { d = reflect(d, n); o = wp + n * eps; nb++; if (!gotAux) { auxA += .5; } firstSeg = false; } else { o = wp + d * eps; } continue; }
            if (s.delta >= 2) { bool enter = dot(n, V) > 0; float3 m2 = enter ? n : -n; float eta = s.delta == 2 ? 1.33 : .75; if (enter) eta = 1 / eta; float c1 = dot(m2, V); float k = 1 - eta * eta * (1 - c1 * c1); float fr = k <= 0 ? 1 : .02 + .98 * pow(1 - (eta < 1 ? c1 : sqrt(max(k, 0))), 5);
                if (!gotAux) { auxA = 1; auxN = n; gotAux = true; }
                if (rng.next() < fr) { d = reflect(d, m2); o = wp + m2 * eps; } else { d = normalize(eta * d + (eta * c1 - sqrt(k)) * m2); o = wp - m2 * eps; } firstSeg = false; delta = true; if (it > 5) nb++; continue; }
            float3 f0 = lerp(s.f0, s.alb, s.metal); float3 Fv = fres(f0, saturate(dot(s.n, V)));
            if (!gotAux) { auxA = saturate(lerp(s.alb, 1, s.metal > .5 ? 0 : Fv * (1 - s.rough)) + s.emit / (1 + lum(s.emit))); auxN = s.n; gotAux = true; }
            { float3 em = T * s.emit; if (nb > 0) em = min(em, F.clampI); if (nb == 0 || delta || F.nLights == 0 || I.mat == M_OCEAN) L += em; }
            o = wp + gn * eps;
            // sun
            { float3 ld = coneDir(sky.sunDir, cos(sky.sunSize), rng.next2()); float3 th; float3 f = evalB(s, V, ld, th); float3 ff = f + th; if (max(ff.x, max(ff.y, ff.z)) > 0 && sky.sunCol.x + sky.sunCol.z > 0) { float3 so = dot(ld, gn) > 0 ? o : wp - gn * eps; if (!occluded(so, ld, 0, 1e5)) { float3 q = T * ff * sunThrough(wp); if (F.fogD > 0 && F.underwater < .5) { float od = F.fogD * F.fogH * exp(-max(wp.y - F.fogY, 0) / F.fogH) / max(ld.y, .08); q *= exp(-min(od * .5, 6)); } if (nb > 0) q = min(q, F.clampI); L += min(q, 400); } } }
            if (F.nLights > 0) { uint li = min(uint(rng.next() * F.nLights), F.nLights - 1); Light l = lights[li]; float3 lp = l.p + l.r * cosDir(normalize(wp - l.p), rng.next2()); float3 v = lp - wp; float r = length(v); float3 ld = v / r; float3 th; float3 f = evalB(s, V, ld, th) + th; if (max(f.x, max(f.y, f.z)) > 0 && r > l.r * .3) { float3 so = dot(ld, gn) > 0 ? o : wp - gn * eps; if (!occluded(so, ld, 0, r - l.r * 1.6)) { float3 q = T * f * l.c * F.nLights * PI * l.r * l.r / (r * r + l.r * l.r); q = min(q, F.clampI * 2); L += q; } } }
            // continue the path
            float ps = s.metal > .5 ? 1 : clamp(lum(Fv) / (lum(Fv) + lum(s.alb) * .8 + 1e-4), .15, .92); float2 u2 = rng.next2(); float ul = rng.next();
            if (ul < ps) { float a = s.rough * s.rough; float3x3 B = basis(s.n); float3 v = mul(B, V); // visible-normal sampling
                float3 vh = normalize(float3(a * v.x, a * v.y, max(v.z, .01))); float ph = 2 * PI * u2.x; float z = (1 - u2.y) * (1 + vh.z) - vh.z; float sn = sqrt(saturate(1 - z * z)); float3 cc = float3(sn * cos(ph), sn * sin(ph), z); float3 hh = cc + vh; float3 H = normalize(mul(normalize(float3(a * hh.x, a * hh.y, max(1e-4, hh.z))), B)); d = reflect(d, H); float nl = dot(s.n, d); if (nl <= 0 || dot(d, gn) <= 0) break;
                T *= fres(f0, saturate(dot(V, H))) * G1(a * a, nl) / ps; delta = s.rough < .055; }
            else { float3 dif = s.alb * (1 - s.metal) * (1 - Fv) / (1 - ps); bool tr = u2.x < s.trans; if (s.trans > 0) u2.x = tr ? u2.x / s.trans : (u2.x - s.trans) / (1 - s.trans); T *= dif; if (tr) { d = cosDir(-s.n, u2); o = wp - gn * eps; } else { d = cosDir(s.n, u2); if (dot(d, gn) <= 0) d = normalize(d + gn * (1e-3 - dot(d, gn))); } delta = false; }
            nb++; firstSeg = false; if (nb > 1) { float q = saturate(max(T.x, max(T.y, T.z))); if (rng.next() > q) break; T /= max(q, 1e-3); }
        }
        if (any(isnan(L)) || any(isinf(L))) L = 0; sumC += min(L, 300); sumA += auxA; sumN += auxN;
    }
    if (F.sampleBase == 0) { accC[pi] = 0; accA[pi] = 0; accN[pi] = 0; accM[pi] = float4(mot.xy, depth0, 1); }
    accC[pi] += float4(sumC, 0); accA[pi] += float4(sumA, 0); accN[pi] += float4(sumN, 0);
}
