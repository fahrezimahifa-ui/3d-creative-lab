#include "common.slang"
struct Mat{ uint type; uint flags; float rough; float metal; float3 col; float f0; float3 col2; float emit; float3 ecol; float vary; float4 p0; float4 p1; float4 p2; float4 p3; };
struct Inst{ uint mesh; uint seed; uint flags; float lit; float3 tint; float eScale; };
struct Frame{ uint2 res; uint frame; uint spp; float3 camP; float fov; float3 camX; float aperture; float3 camY; float focus; float3 camZ; float time;
 float3 sunDir; float sunCos; float3 sunE; float wet; float skyRot; float skyScale; float fogSigma; float fogH; float3 fogCol; float glowScale; float3 glowMin; float glowInvXY; float3 glowDim; float bank;
 float4 bankP; float2 bankWind; float rain; float litMul; float2 lgMin; float lgCell; uint lgW; uint lgH; uint nBoats; uint maxB; float clampI; float3 dCamP; float shut; float3 dCamZ; float waveAmp; float fogSun; float skyFog; float rippleR; float moon; float ambK; float adapt; float expo; uint minS; float volL; };
static const uint PBR=0,FACADE=1,WATER=2,ASPHALT=3,SCREEN=4,SIGN=5,LEAF=6,GLASS=7,PAINT=8,EMIT=9,PAVER=10,SHOP=11,STONE=12;
static const uint F_NEE=1,F_WET=2;
struct Surf{ float3 alb; float rough; float3 emit; float f0; float3 n; float metal; float3 ng; float trans; };
#include "facade.slang"
float3 pal(uint k,float t){ // led palettes
 float3 a[5]={float3(.05,.02,.35),float3(.02,.12,.35),float3(.35,.01,.10),float3(.02,.05,.22),float3(.25,.04,.02)}; float3 b[5]={float3(.75,.12,1.),float3(.05,.75,1.),float3(1.,.08,.35),float3(.45,.35,1.),float3(1.,.45,.10)}; float3 c[5]={float3(1.,.75,1.),float3(.85,1.,1.),float3(1.,.75,.65),float3(.9,.95,1.),float3(1.,.92,.7)}; k%=5; t=saturate(t); return t<.6?lerp(a[k],b[k],t/.6):lerp(b[k],c[k],(t-.6)/.4); }
float3 screenContent(uint id,float2 uv,float asp,float t){ uint k=id%4u; uint pl=(id/4u); float2 p=float2(uv.x,uv.y*asp); float3 c;
 if(k==0){ float2 q=p*1.7+float2(0,t*.05); float w1=fbm2(q+float2(t*.03,0),4); float2 r=q+2.2*float2(w1,fbm2(q+5.2,4)); float r1=fbm2(r*float2(.9,.42)+t*.04,4); float rid=pow(saturate(1-abs(frac(r1*2.6)-.5)*2.),2.2); float vy=uv.y; float3 deep=lerp(float3(.07,.10,.62),lerp(float3(.40,.10,.85),float3(.92,.16,.50),saturate(vy*2-1)),saturate(vy*1.6)); float dk=smoothstep(.36,.62,fbm2(p*1.15+float2(t*.02,3.),3)); c=(deep*(.10+.50*r1+.95*rid)+pal(pl,.6)*.22*rid)*lerp(.12,1.15,dk); }
 else if(k==1){ float bx=floor(uv.x*14); float h=u01(hashc(id,uint(bx))); float y=frac(uv.y*.5+h-t*.05*(.5+h)); float e=exp(-y*3.2)*smoothstep(0,.02,y); c=pal(pl,.3+.7*e)*(.08+1.5*e)*(.6+.4*step(.12,frac(uv.x*14))); }
 else if(k==2){ float2 q=p-float2(.5,.5*asp); float a=atan2(q.y,q.x),r=length(q); float pet=abs(sin(a*2.5+t*.05+fbm2(p*3.,3)*1.6)); float fl=smoothstep(.02,.0,r-.42*pet-.06)*(.35+.65*frac(r*7+pet*2-t*.03)); c=pal(pl,.25+.75*fl)*(.12+1.15*fl)+pal(pl+1u,.4)*.18*fbm2(p*4+t*.05,3); }
 else { float2 q=p*float2(2.6,1.3); float w=fbm2(q+float2(t*.04,t*.02),4); float y=uv.y+.35*(w-.5); float band=0; for(int i=0;i<4;i++){ float yy=.2+.2*i+.07*sin(uv.x*6.3*(1+.3*i)+t*.3+i*2.); band+=exp(-abs(y-yy)*26.); } c=pal(pl,.2+.6*band)*(.15+1.0*band); }
 return c; }
float glyph(uint h,float2 p){ // invented script: strokes on a 3x5 lattice, p 0..1
 if(any(p<0)||any(p>1)) return 0; float d=1; [unroll] for(int i=0;i<5;i++){ uint a=hashc(h,i*3u+1u); float2 A=float2(float(a%3u)*.36+.14,float((a>>8)%4u)*.27+.1); float2 Bv=((a>>16)&1u)!=0?float2(.36*(1+float((a>>17)&1u)),0):float2(0,.27*(1+float((a>>18)%3u))); float2 E=min(A+Bv,float2(.88,.92)); float2 pa=p-A,ba=E-A; float hh=saturate(dot(pa,ba)/(dot(ba,ba)+1e-5)); d=min(d,length(pa-ba*hh)); } return smoothstep(.085,.05,d); }
