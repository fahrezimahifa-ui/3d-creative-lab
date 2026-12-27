#include "common.slang"
// Noise volume, sky maps, and per-subframe acceleration-structure instances.
RWTexture3D<float4> noiseOut;
float3 grad(int3 i, int per, uint s) { uint3 u = uint3((i % per + per) % per); uint h = hash3u(u + s * 37u); float z = float(h & 0xffff) / 32767.5 - 1; float a = float(h >> 16) / 65536.0 * 2 * PI; float r = sqrt(max(0, 1 - z * z)); return float3(r * cos(a), r * sin(a), z); }
float perlin(float3 p, int per, uint s) {
    int3 i = int3(floor(p)); float3 f = p - i; float3 u = f * f * f * (f * (f * 6 - 15) + 10); float r = 0;
    for (int k = 0; k < 8; k++) { int3 o = int3(k & 1, (k >> 1) & 1, k >> 2); float3 w = lerp(1 - u, u, float3(o)); r += w.x * w.y * w.z * dot(grad(i + o, per, s), f - o); }
    return r;
}
float worley(float3 p, int per, uint s) {
    int3 i = int3(floor(p)); float m = 9;
    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
        int3 c = i + int3(x, y, z); uint3 u = uint3((c % per + per) % per); uint h = hash3u(u + s * 91u); uint h2 = pcg(h); uint h3 = pcg(h);
        float3 q = c + float3(h2 & 1023, (h2 >> 10) & 1023, (h3) & 1023) / 1023.0; m = min(m, length(p - q));
    }
    return m;
}
[shader("compute")][numthreads(4, 4, 4)]
void bakeNoise(uint3 id: SV_DispatchThreadID) {
    float3 p = (id + .5) / 128.0; float f = 0, a = .5; int per = 4;
    for (int o = 0; o < 5; o++) { f += a * perlin(p * per, per, o); per *= 2; a *= .5; }
    float g = perlin(p * 32, 32, 9) * .7 + perlin(p * 64, 64, 10) * .3;
    noiseOut[id] = float4(saturate(f * .95 + .5), saturate(g + .5), saturate(worley(p * 8, 8, 3)), saturate(perlin(p * 8, 8, 21) * .9 + .5));
}

ConstantBuffer<Sky> sky;
RWTexture2D<float4> envOut;
float3 camX, camY, camZ; float2 tanHalf; uint viewMode; uint frameIdx;
[shader("compute")][numthreads(8, 8, 1)]
void bakeSky(uint3 id: SV_DispatchThreadID) {
    uint2 wh; envOut.GetDimensions(wh.x, wh.y); if (any(id.xy >= wh)) return;
    float2 uv = (id.xy + .5) / wh; float3 d;
    if (viewMode == 1) { float2 q = (uv * 2 - 1) * 1.12; d = normalize(camZ + camX * q.x * tanHalf.x - camY * q.y * tanHalf.y); }
    else { float th = uv.x * 2 * PI; float y = 1 - 2 * uv.y; y = sign(y) * y * y; float r = sqrt(max(0, 1 - y * y)); d = float3(r * sin(th), y, r * cos(th)); }
    float j = frac(52.9829189 * frac(dot(float2(id.xy) + 5.588238 * float(frameIdx % 64), float2(.06711056, .00583715))));
    envOut[id.xy] = marchSky(sky, d, j);
}

StructuredBuffer<Inst> insts; StructuredBuffer<MeshInfo> meshes; RWByteAddressBuffer tlasInst; float subTime; uint instCount;
[shader("compute")][numthreads(64, 1, 1)]
void buildInst(uint3 id: SV_DispatchThreadID) {
    if (id.x >= instCount) return;
    Inst s = insts[id.x]; uint o = id.x * 64;
    tlasInst.Store4(o, asuint(lerp(s.a0, s.b0, subTime))); tlasInst.Store4(o + 16, asuint(lerp(s.a1, s.b1, subTime))); tlasInst.Store4(o + 32, asuint(lerp(s.a2, s.b2, subTime)));
    tlasInst.Store4(o + 48, uint4(id.x | (s.mask << 24), 1u << 24, meshes[s.mesh].blas));
}
