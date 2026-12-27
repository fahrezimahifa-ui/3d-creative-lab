// Resolve, temporal stabilisation, bloom, film response.
RWStructuredBuffer<float4> accC, accA, accN, accM, shC, shA, shN, shO;
RWTexture2D<float4> histOut; Texture2D<float4> histIn; SamplerState clampS;
uint2 res; float invSpp; float histW;
struct Id { uint3 id: SV_DispatchThreadID; };
uint ix(int2 p) { p = clamp(p, 0, int2(res) - 1); return p.y * res.x + p.x; }

[shader("compute")][numthreads(8, 8, 1)]
void resolve(uint3 id: SV_DispatchThreadID) { if (any(id.xy >= res)) return; uint i = ix(id.xy); shC[i] = float4(accC[i].rgb * invSpp, 1); shA[i] = float4(accA[i].rgb * invSpp, 1); shN[i] = float4(accN[i].rgb * invSpp, 1); }

float3 toY(float3 c) { c = c / (1 + max(c.x, max(c.y, c.z))); return float3(dot(c, float3(.25, .5, .25)), dot(c, float3(.5, 0, -.5)), dot(c, float3(-.25, .5, -.25))); }
float3 fromY(float3 y) { float3 c = float3(y.x + y.y - y.z, y.x + y.z, y.x - y.y - y.z); c = max(c, 0); return c / max(1e-4, 1 - min(.9999, max(c.x, max(c.y, c.z)))); }
[shader("compute")][numthreads(8, 8, 1)]
void taa(uint3 id: SV_DispatchThreadID) {
    if (any(id.xy >= res)) return; float3 c = toY(shO[ix(id.xy)].rgb); float3 m1 = 0, m2 = 0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { float3 q = toY(shO[ix(int2(id.xy) + int2(x, y) * 2)].rgb); m1 += q; m2 += q * q; }
    m1 /= 9; m2 = sqrt(max(0, m2 / 9 - m1 * m1)); float2 uv = (id.xy + .5) / res + accM[ix(id.xy)].xy; float w = histW * (all(uv > 0) && all(uv < 1) ? 1 : 0); float px = length(accM[ix(id.xy)].xy * res); w *= lerp(1, .55, saturate(px / 40));
    float3 h = toY(histIn.SampleLevel(clampS, uv, 0).rgb); h = clamp(h, m1 - m2 * 1.1 - .004, m1 + m2 * 1.1 + .004);
    histOut[id.xy] = float4(fromY(lerp(c, h, w)), 1);
}

RWTexture2D<float4> dst; Texture2D<float4> src; float2 srcTexel; float add;
[shader("compute")][numthreads(8, 8, 1)]
void down(uint3 id: SV_DispatchThreadID) { uint2 wh; dst.GetDimensions(wh.x, wh.y); if (any(id.xy >= wh)) return; float2 uv = (id.xy + .5) / wh; float3 c = 0; float ws = 0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { float3 q = src.SampleLevel(clampS, uv + float2(x, y) * srcTexel * 1.3, 0).rgb; float w = (x == 0 ? 2 : 1) * (y == 0 ? 2 : 1); if (add > .5) w /= 1 + max(q.x, max(q.y, q.z)) * .2; c += q * w; ws += w; } dst[id.xy] = float4(c / ws, 1); }
[shader("compute")][numthreads(8, 8, 1)]
void up(uint3 id: SV_DispatchThreadID) { uint2 wh; dst.GetDimensions(wh.x, wh.y); if (any(id.xy >= wh)) return; float2 uv = (id.xy + .5) / wh; float3 c = 0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) c += src.SampleLevel(clampS, uv + float2(x, y) * srcTexel, 0).rgb * (x == 0 ? 2 : 1) * (y == 0 ? 2 : 1); dst[id.xy] = float4(lerp(dst[id.xy].rgb, c / 16, add), 1); }

struct Grade { float exposure; float contrast; float sat; float bloom; float3 lift; float vig; float3 gain; float grain; float fade; float frame; float warp; float sharpen; };
ConstantBuffer<Grade> G; Texture2D<float4> hdr; Texture2D<float4> bloomT; RWStructuredBuffer<uint> outB;
float3 agx(float3 v) {
    const float3x3 m = float3x3(.842479062253094, .0784335999999992, .0792237451477643, .0423282422610123, .878468636469772, .0791661274605434, .0423756549057051, .0784336, .879142973793104);
    v = mul(m, max(v, 1e-10)); v = saturate((log2(v) + 12.47393) / (4.026069 + 12.47393)); float3 x2 = v * v, x4 = x2 * x2;
    v = 15.5 * x4 * x2 - 40.14 * x4 * v + 31.96 * x4 - 6.868 * x2 * v + .4298 * x2 + .1191 * v - .00232;
    return v;
}
float3 agxOut(float3 v) { const float3x3 m = float3x3(1.19687900512017, -.0980208811401368, -.0990297440797205, -.0528968517574562, 1.15190312990417, -.0989611768448433, -.0529716355144438, -.0980434501171241, 1.15107367264116); return max(0, mul(m, v)); }
float hsh(uint2 p, uint f) { uint h = p.x * 374761393u + p.y * 668265263u + f * 2246822519u; h = (h ^ (h >> 13)) * 1274126177u; return float((h ^ (h >> 16)) & 0xffff) / 65535.0; }
[shader("compute")][numthreads(8, 8, 1)]
void film(uint3 id: SV_DispatchThreadID) {
    if (any(id.xy >= res)) return; float2 uv = (id.xy + .5) / res; float2 q = uv - .5; float r2 = dot(q * float2(1.15, 1), q * float2(1.15, 1)); float2 ca = q * r2 * .0022;
    float3 c = float3(hdr.SampleLevel(clampS, uv + ca, 0).r, hdr.SampleLevel(clampS, uv, 0).g, hdr.SampleLevel(clampS, uv - ca, 0).b);
    if (G.sharpen > 0) { float2 e = 1.0 / res; float3 b = hdr.SampleLevel(clampS, uv + float2(e.x, 0), 0).rgb + hdr.SampleLevel(clampS, uv - float2(e.x, 0), 0).rgb + hdr.SampleLevel(clampS, uv + float2(0, e.y), 0).rgb + hdr.SampleLevel(clampS, uv - float2(0, e.y), 0).rgb; b *= .25; float3 h = c - b; c = max(c + clamp(h * G.sharpen, -.25 * c, .25 * c), 0); }
    { float3 bl = bloomT.SampleLevel(clampS, uv, 0).rgb; c = lerp(c, bl, G.bloom); c += max(bl - .8, 0) * float3(.055, .014, .003); }     // film halation: red light bleeding around highlights
     c *= G.exposure * (1 - G.vig * smoothstep(.08, .62, r2)); c *= G.gain;
    c = agx(c); float l = dot(c, float3(.2126, .7152, .0722)); c = pow(max(c + G.lift * (1 - c) * (1 - c), 0), G.contrast); l = dot(c, float3(.2126, .7152, .0722)); c = max(0, l + (c - l) * G.sat); { float sh = saturate(1 - l * 2.6), hi = saturate(l * 1.8 - .7); c *= 1 + sh * float3(-.09, .0, .13) * .8 + hi * float3(.035, .005, -.05); } c = agxOut(c);     // cool shadows, warm lights
    float g = (hsh(id.xy, uint(G.frame) * 3) + hsh(id.xy, uint(G.frame) * 3 + 1) - 1); c += g * G.grain * (1 - .6 * l) * (.3 + saturate(l * 4)) + (hsh(id.yx, uint(G.frame) * 3 + 2) - .5) / 255; c *= G.fade;
    uint3 o = uint3(saturate(c) * 255 + .5); outB[id.y * res.x + id.x] = o.x | (o.y << 8) | (o.z << 16) | 0xff000000u;
}
