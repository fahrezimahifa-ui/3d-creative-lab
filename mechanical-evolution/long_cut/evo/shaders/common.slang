// Shared types, sampling, noise, sky.
#pragma once
static const float PI = 3.14159265;

struct Vertex { float3 p; float edge; float3 n; float uv; };
struct Inst { float4 a0, a1, a2; float4 b0, b1, b2; uint mesh; uint mat; float seed; uint mask; float4 tint; };
struct MeshInfo { uint v0; uint i0; uint2 blas; };
struct Light { float3 p; float r; float3 c; float pad; };
struct Puff { float3 p; float r; float3 c; float d; float3 vel; float flat; };

struct Sky {
    float3 sunDir; float sunSize;
    float3 sunCol; float haze;
    float3 zenith; float hazeG;
    float3 horizon; float cloudCover;
    float3 ground; float cloudDens;
    float3 cloudTint; float cloudScale;
    float3 cloudWind; float cloudAlt;
    float3 cloudDark; float cloudThick;
    float3 moonDir; float moonR;
    float3 moonLight; float moonGain;
    float3 moonGlow; float moonCrack;
    float2 holeC; float holeR; float swirl;
    float3 flashP; float flash;
    float horizonPow; float stars; float time; float moonFall;
};

uint pcg(inout uint s) { s = s * 747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u; return (w >> 22u) ^ w; }
uint hash3u(uint3 v) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v.x ^ v.z; }
float h11(float p) { p = frac(p * .1031); p *= p + 33.33; p *= p + p; return frac(p); }
float h21(float2 p) { float3 q = frac(float3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
float2 h22(float2 p) { float3 q = frac(float3(p.xyx) * float3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return frac((q.xx + q.yz) * q.zy); }
float h31(float3 p) { p = frac(p * .1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }

// Stratified rotations: every dimension pair is an R2 lattice with a hashed per-pixel offset.
struct Rng {
    uint2 pix; uint frame; uint idx; uint dim;
    [mutating] float2 next2() {
        uint s = hash3u(uint3(pix.x | (dim << 16), pix.y, frame * 7919u + dim * 131u));
        float2 o = float2(pcg(s), pcg(s)) * (1.0 / 4294967296.0);
        dim++;
        return min(frac(o + float(idx) * float2(0.7548776662, 0.5698402910)), 0.999999);
    }
    [mutating] float next() { return next2().x; }
};

float3x3 basis(float3 n) {
    float s = n.z >= 0 ? 1.0 : -1.0; float a = -1.0 / (s + n.z); float b = n.x * n.y * a;
    return float3x3(float3(1 + s * n.x * n.x * a, s * b, -s * n.x), float3(b, s + n.y * n.y * a, -n.y), n);
}
float3 cosDir(float3 n, float2 u) { float r = sqrt(u.x), p = 2 * PI * u.y; return mul(float3(r * cos(p), r * sin(p), sqrt(max(0, 1 - u.x))), basis(n)); }
float3 coneDir(float3 d, float cosMax, float2 u) { float c = lerp(1, cosMax, u.x), s = sqrt(max(0, 1 - c * c)), p = 2 * PI * u.y; return mul(float3(s * cos(p), s * sin(p), c), basis(d)); }
float lum(float3 c) { return dot(c, float3(.2126, .7152, .0722)); }

// 3D tiling noise: r = perlin fbm (0..1), g = high-frequency perlin, b = worley (0 at cell centres), a = perlin single octave.
Texture3D<float4> noiseTex;
SamplerState wrapS;
SamplerState clampS;
float4 N(float3 p) { return noiseTex.SampleLevel(wrapS, p, 0); }
// The same noise through a quadratic B-spline in full precision: hardware filter weights have 8 bits, which shows as blocks when a texel spans many pixels.
float4 NS(float3 p) {
    float3 x = p * 128, c = floor(x), f = x - c - .5; int3 i = int3(c); float3 w[3] = { .5 * (.5 - f) * (.5 - f), .75 - f * f, .5 * (.5 + f) * (.5 + f) }; float4 r = 0;
    for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) for (int g = 0; g < 3; g++) r += noiseTex.Load(int4((i + int3(a, b, g) - 1) & 127, 0)) * (w[a].x * w[b].y * w[g].z);
    return r;
}

float hg(float c, float g) { return (1 - g * g) / (4 * PI * pow(max(1e-4, 1 + g * g - 2 * g * c), 1.5)); }

float3 skyBase(Sky k, float3 d) {
    float y = d.y;
    float3 c = lerp(k.horizon, k.zenith, 1 - exp(-max(y, 0) * k.horizonPow));
    if (y < 0) c = lerp(k.horizon, k.ground, 1 - exp(y * 14));
    float s = dot(d, k.sunDir);
    c += k.sunCol * k.haze * (hg(s, k.hazeG) * 1.0 + hg(s, .55) * .25) * exp(-max(y, 0) * 2.2);
    if (k.stars > 0) {
        float3 q = d * 260; float3 i = floor(q), f = frac(q) - .5; float h = h31(i);
        float m = smoothstep(.985, 1, h) * smoothstep(.22, .0, length(f + (h - .99) * 4));
        c += k.stars * m * saturate(y * 4);
    }
    return c;
}

float cloudDensity(Sky k, float3 p, bool fine) {
    float h = saturate((p.y - k.cloudAlt) / k.cloudThick);
    float2 r = p.xz - k.holeC; float l = length(r);
    if (k.swirl != 0) { float a = k.swirl / (1 + l * .22); float s = sin(a), c = cos(a); r = float2(r.x * c - r.y * s, r.x * s + r.y * c); p.xz = r + k.holeC; }
    float3 q = (p + k.cloudWind) * k.cloudScale;
    float base = N(q * .11).r * .62 + N(q * .33 + .37).r * .38;
    float cov = k.cloudCover;
    if (k.holeR > 0) cov *= smoothstep(k.holeR * .55, k.holeR * 1.35, l + (N(q * .3).r - .5) * k.holeR * .9);
    float d = base - (1 - cov);
    d -= .28 * pow(abs(h - .35) * 1.6, 2);
    if (d <= 0) return 0;
    if (fine) { float3 w = (float3(N(q * .7 + .5).r, N(q * .7 + 9.3).r, N(q * .7 + 17.1).r) - .5) * .8; d -= (N((q + w) * 1.35 + .11).g * .17 + (1 - N((q + w) * 3.1).r) * .15) * (1 - saturate(d * 1.4)); d *= 1.35; }
    return max(0, d) * k.cloudDens;
}

// rgb = in-scattered light + sky, a = transmittance to things behind the clouds (sun disc, moon, stars)
float4 marchSky(Sky k, float3 d, float jitter) {
    float3 base = skyBase(k, d);
    if (k.cloudCover <= 0 || d.y < .012) return float4(base, 1);
    float t0 = k.cloudAlt / d.y, t1 = (k.cloudAlt + k.cloudThick) / d.y;
    t1 = min(t1, t0 + k.cloudThick * 7);
    const int NS = 72; float dt = (t1 - t0) / NS; float T = 1; float3 L = 0; float c = dot(d, k.sunDir);
    float ph = hg(c, .80) * .75 + hg(c, .35) * .16 + hg(c, -.15) * .30;
    for (int i = 0; i < NS && T > .01; i++) {
        float3 p = d * (t0 + (i + jitter) * dt);
        float s = cloudDensity(k, p, true);
        if (s <= 0) continue;
        float od = 0; float st = k.cloudThick * .09;
        for (int j = 1; j <= 5; j++) { od += cloudDensity(k, p + k.sunDir * st * (j * j * .5), false) * st * j; }
        float3 sun = k.sunCol * (exp(-od) * ph + .17 * exp(-od * .30) * .16) * 1.0;
        float hh = saturate((p.y - k.cloudAlt) / k.cloudThick);
        float3 amb = lerp(k.cloudDark, k.zenith * .8 + k.cloudTint * .15, hh);
        float3 fl = 0;
        if (k.flash > 0) { float3 q = p - k.flashP; fl = float3(.62, .74, 1) * k.flash / (.35 + dot(q, q) * 1.1); }
        float a = 1 - exp(-s * dt);
        L += T * a * (sun * k.cloudTint + amb + fl);
        T *= 1 - a;
    }
    float far = exp(-max(0, t0 - 12) * .035);           // distant clouds sink into the haze
    float T2 = lerp(1, T, far);
    return float4(base * T2 + L * far, T2);
}

float3 moonShade(Sky k, float3 d) {
    float cR = cos(k.moonR); float c = dot(d, k.moonDir);
    if (k.moonR <= 0 || c < cos(min(k.moonR * 1.6, 1.5))) return 0;
    float3 up = abs(k.moonDir.y) > .95 ? float3(1, 0, 0) : float3(0, 1, 0);
    float3 X = normalize(cross(up, k.moonDir)), Y = cross(k.moonDir, X);
    float2 q = float2(dot(d, X), dot(d, Y)) / sin(k.moonR); float r = length(q);
    float3 outc = 0;
    if (r < 1 && c > 0) {
        float3 n = float3(q, sqrt(max(0, 1 - r * r)));
        float3 nn = n; float3 b = 0; float alb = .5; float cr = 0;
        // craters: rims from cellular noise at three scales, maria from low-frequency noise
        for (int i = 0; i < 4; i++) {
            float f = .22 * pow(2.3, i); float e = .006 / f * .22;
            float a = NS(n * f + i * .31).b; float ax = NS((n + float3(e, 0, 0)) * f + i * .31).b; float ay = NS((n + float3(0, e, 0)) * f + i * .31).b;
            float w = pow(.72, i);
            float ha = smoothstep(.12, .34, a) - smoothstep(.34, .6, a) * .75, hx = smoothstep(.12, .34, ax) - smoothstep(.34, .6, ax) * .75, hy = smoothstep(.12, .34, ay) - smoothstep(.34, .6, ay) * .75;
            b.xy += float2(hx - ha, hy - ha) / e * w * .035 / f * .3;
            cr += (ha - .3) * w * .1;
        }
        float mare = NS(n * .31 + .2).r; alb = lerp(.22, .62, smoothstep(.36, .62, mare)) + cr + (NS(n * 2.1).r - .5) * .22 + (N(n * 5.3).g - .5) * .16;
        nn = normalize(n - b);
        float3 ld = normalize(float3(dot(k.moonLight, X), dot(k.moonLight, Y), dot(k.moonLight, -k.moonDir)));
        float lit = saturate(dot(nn, ld) * 1.05 + .02) * smoothstep(-.12, .2, dot(n, ld));
        outc = k.moonGain * alb * lit * float3(1, .95, .88);
        if (k.moonCrack > 0) {
            float3 w3 = n + (float3(NS(n * .5).r, NS(n * .5 + .4).r, NS(n * .5 + .8).r) - .5) * .5;
            float v = abs(NS(w3 * .34 + .13).r - .5) + .25 * abs(NS(w3 * 1.1).r - .5);
            float front = smoothstep(1.0, -.6, dot(q, normalize(float2(.25, 1))) + (NS(n * .8).r - .5));
            float crack = smoothstep(.030 * k.moonCrack, .0, v) * front;
            float heat = smoothstep(.12 * k.moonCrack, 0, v) * front;
            outc += k.moonGlow * (crack * 9 + heat * heat * .8);
        }
        outc *= smoothstep(1, .996, r);
    }
    // thin shell of heated air
    float rim = exp(-abs(r - 1) * (r > 1 ? 16 : 26));
    outc += k.moonGlow * rim * k.moonFall * smoothstep(.9, -.9, q.y) * 1.2;
    return outc;
}
