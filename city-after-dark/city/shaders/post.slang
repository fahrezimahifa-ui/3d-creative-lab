// resolve: accumulation -> compact half buffers for the denoiser. film: lens glare, vignette, filmic curve, grade, grain -> packed 8 bit
StructuredBuffer<float4> acc,accA,accN; RWStructuredBuffer<uint2> oC,oA,oN; uniform uint npx; uniform float inv;
uint2 h4(float4 v){ return uint2(f32tof16(v.x)|(f32tof16(v.y)<<16),f32tof16(v.z)|(f32tof16(v.w)<<16)); }
float4 u4(uint2 p){ return float4(f16tof32(p.x&0xffff),f16tof32(p.x>>16),f16tof32(p.y&0xffff),f16tof32(p.y>>16)); }
[shader("compute")][numthreads(64,1,1)] void resolve(uint3 id:SV_DispatchThreadID){ uint i=id.x; if(i>=npx) return; float4 a=acc[i]; oC[i]=h4(float4(min(a.rgb/max(a.a,1),60000),1)); float iv=1/max(a.a,1); oA[i]=h4(float4(saturate(accA[i].rgb*iv),a.a)); oN[i]=h4(float4(accN[i].rgb*iv,0)); }
StructuredBuffer<uint2> img,rawi; RWStructuredBuffer<float4> yb; StructuredBuffer<float4> yi; RWStructuredBuffer<uint> outp; uniform float keep,sharp,glT; Texture2D<float4> g0,g1,g2,g3,g4,g5; SamplerState smp;
uniform uint2 res; uniform float ev,sat,contrast,gamma_,gl,vig,white,grain; uniform float3 lift,gain,sh,hi; uniform uint seed;
uint hs(uint x){ x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16; return x; }
float u1(uint h){ return (h&0xffffff)/16777216.; }
float gauss(int2 p,uint s){ uint h=hs(uint(p.x+7)+hs(uint(p.y+13)+hs(s))); float a=max(u1(h),1e-6),b=u1(hs(h+1)); return sqrt(-2*log(a))*cos(6.2831853*b); }
float lum3(float3 c){ return dot(c,float3(.2126,.7152,.0722)); }
float3 hable(float3 v){ const float A=.22,B=.30,C=.10,D=.20,E=.01,F_=.30; return ((v*(A*v+C*B)+D*E)/(v*(A*v+B)+D*F_))-E/F_; }
float4 cub(Texture2D<float4> t,float2 uv){ uint w,h; t.GetDimensions(w,h); float2 s=float2(w,h),p=uv*s-.5,f=frac(p),b=floor(p); float2 w0=(1-f)*(1-f)*(1-f)/6,w1=(4-6*f*f+3*f*f*f)/6,w2=(1+3*f+3*f*f-3*f*f*f)/6,w3=f*f*f/6; float2 a=w0+w1,c=w2+w3,u0=(b-.5+w1/a)/s+0./s,u1_=(b+1.5+w3/c)/s; u0=(b-.5+w1/a)/s; return (t.SampleLevel(smp,float2(u0.x,u0.y),0)*a.x+t.SampleLevel(smp,float2(u1_.x,u0.y),0)*c.x)*a.y+(t.SampleLevel(smp,float2(u0.x,u1_.y),0)*a.x+t.SampleLevel(smp,float2(u1_.x,u1_.y),0)*c.x)*c.y; }
[shader("compute")][numthreads(8,8,1)] void film(uint3 id:SV_DispatchThreadID){ if(any(id.xy>=res)) return; uint i=id.x+id.y*res.x; float2 uv=(float2(id.xy)+.5)/float2(res); float e=exp2(ev);
 float3 x=max(u4(img[i]).rgb,0); if(keep>0){ float3 r0=max(u4(rawi[i]).rgb,0); float3 lim=x*1.6+.02/e; x=lerp(x,min(r0,lim),keep); } x*=e; float3 g=(cub(g0,uv)*.36+cub(g1,uv)*.24+cub(g2,uv)*.16+cub(g3,uv)*.11+cub(g4,uv)*.08+cub(g5,uv)*.05).rgb; x+=max(g,0)*gl;
 float2 q=float2(id.xy)/float2(res)-.5; x*=1-vig*(q.x*q.x+q.y*q.y*.7)*2.4; x*=gain; const float3 lw=float3(.2126,.7152,.0722);
 float k=1/hable(float3(white)).x; float3 pc=hable(x*2)*k; float L=max(dot(x,lw),1e-6); float3 lp=x/L*(hable(float3(L*2))*k); float m=max(lp.r,max(lp.g,lp.b)); if(m>1) lp=lp/m+(1-1/m)*.55; float3 y=saturate(.62*pc+.38*lp);
 y=select(y<=.0031308,12.92*y,1.055*pow(max(y,1e-7),1/2.4)-.055); if(gamma_!=1) y=pow(y,gamma_); if(contrast!=1){ y=saturate(y); float3 s=y*y*(3-2*y); y+=(s-y)*(contrast-1)*2; } if(sat!=1){ float l=dot(y,lw); y=l+(y-l)*sat; }
 { float l=saturate((y.r+y.g+y.b)/3); y+=(1-l)*(1-l)*sh*.25+l*l*hi*.25; } y+=lift*(1-y);
 yb[i]=float4(y,1); }
// contrast adaptive sharpening (never beyond the local range), then fine grain and dither
float3 yt(int2 p){ p=clamp(p,int2(0,0),int2(res)-1); return yi[uint(p.x)+uint(p.y)*res.x].rgb; }
[shader("compute")][numthreads(8,8,1)] void finish(uint3 id:SV_DispatchThreadID){ if(any(id.xy>=res)) return; uint i=id.x+id.y*res.x; int2 p=int2(id.xy); float3 e=yt(p),a=yt(p+int2(0,-1)),b=yt(p+int2(-1,0)),c=yt(p+int2(1,0)),d=yt(p+int2(0,1)),q=yt(p+int2(-1,-1)),r=yt(p+int2(1,-1)),t=yt(p+int2(-1,1)),u=yt(p+int2(1,1));
 float3 bl=(e*4+(a+b+c+d)*2+q+r+t+u)/16; float le=lum3(e),lb=lum3(bl); float mn=min(le,min(min(lum3(a),lum3(b)),min(lum3(c),lum3(d)))),mx=max(le,max(max(lum3(a),lum3(b)),max(lum3(c),lum3(d)))); float rg=mx-mn; float k=sharp*lerp(.55,1,smoothstep(.01,.06,rg)); float ln=clamp(le+(le-lb)*k*2.2,mn-rg*.10,mx+rg*.10); float3 y=e*(max(ln,0)/max(le,1e-4)); y=lerp(e+(ln-le),y,.6);
 if(grain>0){ float n=0,ws=0; for(int a1=-1;a1<=1;a1++) for(int b1=-1;b1<=1;b1++){ float w=exp(-float(a1*a1+b1*b1)/(2*.55*.55)); n+=w*gauss(p+int2(a1,b1),seed); ws+=w; } n=n/ws*1.6; float l=saturate((y.r+y.g+y.b)/3); y+=n*grain*(.35+2.4*l*(1-l)); }
 uint h=hs(i+hs(seed*7919u+3u)); y+=(float3(u1(h),u1(hs(h+1)),u1(hs(h+2)))-.5)/255.; uint3 o=uint3(saturate(y)*255+.5); outp[i]=o.r|(o.g<<8)|(o.b<<16)|0xff000000u; }

Texture2D<float4> src; RWTexture2D<float4> dst; uniform uint2 dres; uniform float sg;
[shader("compute")][numthreads(8,8,1)] void blr(uint3 id:SV_DispatchThreadID){ if(any(id.xy>=dres)) return; float2 uv=(float2(id.xy)+.5)/float2(dres); float3 c=0; float ws=0; for(int a=-2;a<=2;a++) for(int b=-2;b<=2;b++){ float w=exp(-float(a*a+b*b)/(2*sg*sg)); c+=src.SampleLevel(smp,uv+float2(a,b)/float2(dres),0).rgb*w; ws+=w; } dst[id.xy]=float4(c/ws,1); }
[shader("compute")][numthreads(8,8,1)] void down(uint3 id:SV_DispatchThreadID){ uint2 hr=res/2; if(any(id.xy>=hr)) return; float3 c=0; for(uint a=0;a<2;a++) for(uint b=0;b<2;b++) c+=max(u4(img[(id.x*2+a)+(id.y*2+b)*res.x]).rgb,0); c*=.25*exp2(ev); float bl=lum3(c); c*=smoothstep(glT,glT*3.,bl); dst[id.xy]=float4(min(c,40.),1); }
