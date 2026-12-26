// Sky panorama: atmosphere tables, tileable cloud noise, layered volumetric clouds. Units: metres, Z up, observer at the origin on a curved earth.
static const float PI=3.14159265;
static const float RE=6371000.;
SamplerState smpW; SamplerState smpC;
// ---- tileable noise ----------------------------------------------------------
uint3 pcg3(uint3 v){ v=v*1664525u+1013904223u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; v^=v>>16u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; return v; }
float3 h3(int3 c,int per,uint sd){ int3 m=((c%per)+per)%per; return float3(pcg3(uint3(m)+uint3(sd*131u,sd*17u+7u,sd*71u+3u)))*2.3283064e-10; }
float gn(float3 p,int per,uint sd){ int3 i=int3(floor(p)); float3 f=frac(p); float3 u=f*f*f*(f*(f*6-15)+10); float r[8];
 for(int k=0;k<8;k++){ int3 o=int3(k&1,(k>>1)&1,k>>2); float3 g=h3(i+o,per,sd)*2-1; r[k]=dot(normalize(g+1e-5),f-float3(o)); }
 return lerp(lerp(lerp(r[0],r[1],u.x),lerp(r[2],r[3],u.x),u.y),lerp(lerp(r[4],r[5],u.x),lerp(r[6],r[7],u.x),u.y),u.z); }
float wo(float3 p,int per,uint sd){ int3 i=int3(floor(p)); float3 f=frac(p); float m=9; for(int z=-1;z<=1;z++)for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ int3 o=int3(x,y,z); float3 d=float3(o)+h3(i+o,per,sd)-f; m=min(m,dot(d,d)); } return 1-saturate(sqrt(m)); }
float gfbm(float3 p,int f,int oct,uint sd){ float a=1,s=0,n=0; for(int i=0;i<oct;i++){ s+=a*gn(p*f,f,sd+i); n+=a; a*=.53; f*=2; } return s/n; }
float wfbm(float3 p,int f,uint sd){ return wo(p*f,f,sd)*.60+wo(p*(f*2),f*2,sd+1)*.27+wo(p*(f*4),f*4,sd+2)*.13; }
RWStructuredBuffer<float4> nout; uint nres; uint nkind; uint3 noff;
[shader("compute")][numthreads(4,4,4)] void noise3(uint3 id0:SV_DispatchThreadID){ uint3 id=id0+noff; if(any(id>=nres)) return; float3 p=(float3(id)+.5)/nres; float4 o;
 if(nkind==0){ float g=gfbm(p,4,5,11u); float w=wfbm(p,5,31u); float pw=lerp(w,1,0)*.55+saturate(g*1.3+.5)*.62; o=float4(pw, g*.5+.5, wfbm(p,7,57u), 1-abs(gfbm(p+.31,3,5,91u))*2.2); }
 else { float3 q=p+.045*float3(gn(p*4,4,201u),gn(p*4,4,202u),gn(p*4,4,203u)); o=float4(wfbm(q,4,71u), gfbm(p,4,4,83u)*.9+.5, 1-abs(gfbm(q,3,4,97u))*2.6, wfbm(q,8,113u)); }
 nout[id.x+nres*(id.y+nres*id.z)]=o; }
// ---- atmosphere --------------------------------------------------------------
struct Atm{ float3 sun; float mie; float3 mieTint; float mieG; float ozone; float rayl; uint w; uint h; };
Atm A; RWStructuredBuffer<float4> tout; Texture2D<float4> trans;
static const float3 bR=float3(5.802,13.558,33.1)*1e-6; static const float3 bO=float3(.650,1.881,.085)*1e-6; static const float bM=4e-6;
float3 dmo(float a){ return float3(exp(-a/8000),exp(-a/1300),max(0,1-abs(a-25000)/15000)); }
float3 ext(float3 d){ return bR*A.rayl*d.x+bM*1.11*A.mie*(1/max(A.mieTint,.05))*d.y+bO*A.ozone*d.z; }
float topD(float r,float mu){ float R=RE+1e5; return max(0,-r*mu+sqrt(max(r*r*(mu*mu-1)+R*R,0))); }
[shader("compute")][numthreads(8,8,1)] void ltrans(uint3 id:SV_DispatchThreadID){ if(id.x>=A.w||id.y>=A.h) return; float a=(id.x+.5)/A.w; float alt=a*a*1e5; float y=(id.y+.5)/A.h*2-1; float mu=sign(y)*y*y;
 float r=RE+alt; float bend=.0085*exp(-alt/9000)*exp(-max(mu,0)*30); mu=min(1,mu+bend); float mn=mu<0?r*sqrt(1-mu*mu)-RE:alt; float D=topD(r,mu); float3 od=0; float t0=0; for(int i=0;i<64;i++){ float t1=D*pow((i+1)/64.,1.6); float t=.5*(t0+t1); float al=sqrt(r*r+t*t+2*r*mu*t)-RE; od+=ext(dmo(max(al,0)))*(t1-t0); t0=t1; }
 tout[id.x+id.y*A.w]=float4(exp(-od)*smoothstep(-700,500,mn),1); }
float3 T2sun(float alt,float mu){ float y=sign(mu)*sqrt(abs(mu)); return trans.SampleLevel(smpC,float2(sqrt(saturate(alt/1e5)),y*.5+.5),0).rgb; }
float hg(float c,float g){ return (1-g*g)/(4*PI*pow(max(1+g*g-2*g*c,1e-4),1.5)); }
float3 dirOf(float2 uv){ float e=uv.y*uv.y*PI*.5, a=uv.x*2*PI; return float3(cos(a)*cos(e),sin(a)*cos(e),sin(e)); }
[shader("compute")][numthreads(8,8,1)] void latmo(uint3 id:SV_DispatchThreadID){ if(id.x>=A.w||id.y>=A.h) return; float3 d=dirOf((float2(id.xy)+.5)/float2(A.w,A.h)); float3 o=float3(0,0,RE+120); float D=topD(length(o),d.z); float c=dot(d,A.sun); float pr=3/(16*PI)*(1+c*c); float pm=hg(c,A.mieG)*.85+hg(c,.35)*.15;
 float3 L=0,od=0; float t0=0; for(int i=0;i<72;i++){ float t1=D*pow((i+1)/72.,2.2); float t=.5*(t0+t1),dt=t1-t0; float3 p=o+d*t; float r=length(p); float al=max(r-RE,0); float3 dn=dmo(al); float3 e=ext(dn); od+=e*dt*.5; float3 Ts=T2sun(al,dot(p,A.sun)/r); 
  float3 ms=.055*Ts*(bR*A.rayl*dn.x+bM*A.mie*dn.y); L+=exp(-od)*dt*(Ts*(bR*A.rayl*dn.x*pr+bM*A.mie*A.mieTint*dn.y*pm)+ms); od+=e*dt*.5; t0=t1; }
 tout[id.x+id.y*A.w]=float4(L,1); }
// ---- clouds ------------------------------------------------------------------
struct Lay{ float h0,h1,sigma,cover; float scale,stretch,vsc,edge; float wscale,wamp,windAz,warp; float4 mix; float erode,dscale,wisp,flat_; float steps,sunMul,ambMul,gndMul; float litEl,hazeD,seed,rag; float4 tint; };
struct Art{ float az,el,raz,rel; float d,lay,p0,p1; };
struct Cam{ uint2 res; uint2 off; uint2 win; uint frame; uint nLay; float3 sun; uint nArt; float3 sunE; float time; float3 ambT; float g; float3 ambS; float sideK; float3 gnd; float gndR; float2 wind; float msA; float msB; float3 haze; float hazeMix; uint x0; uint y0; };
Cam C; StructuredBuffer<Lay> lays; StructuredBuffer<Art> arts; Texture3D<float4> base; Texture3D<float4> detail; Texture2D<float4> wea; Texture2D<float4> skyL; RWStructuredBuffer<float4> acc;
uint pcg(inout uint s){ s=s*747796405u+2891336453u; uint w=((s>>((s>>28)+4))^s)*277803737u; return (w>>22)^w; }
float rnd(inout uint s){ return float(pcg(s))*2.3283064e-10; }
float altOf(float3 p){ return p.z+dot(p.xy,p.xy)/(2*RE); }
float hitH(float sz,float h){ float c2=max(1-sz*sz,0); return 2*h/(sz+sqrt(sz*sz+2*h*c2/RE)); }
/** density 0..1. cov: coverage including the art map; lod: 0 full detail, 1 no detail */
float dens(float3 p,Lay L,float cov,float lod,out float h){ float alt=altOf(p); h=(alt-L.h0)/(L.h1-L.h0); if(h<=0||h>=1) return 0; 
 float c=cos(L.windAz),s=sin(L.windAz); float2 x=float2(c*p.x+s*p.y,-s*p.x+c*p.y)+L.seed*float2(7919.,5303.)+float2(C.time*C.wind.x,C.time*C.wind.y);
 float2 xs=float2(x.x/L.stretch,x.y); float4 w=wea.SampleLevel(smpW,xs/L.wscale,0); float4 w2=wea.SampleLevel(smpW,xs.yx/(L.wscale*.29)+.37,0);
 float cv=cov+(w.r*.62+w2.g*.38-.5)*2*L.wamp; if(cv<=0) return 0;
 float th=L.h1-L.h0; float2 y=xs+w2.ba*L.warp*.35+float2(h*th*1.6,h*th*.5); float ev=C.time*.0006; float zz=alt*L.vsc; float4 b2=base.SampleLevel(smpW,float3(y.y*.83+y.x*.55,-y.x*.83+y.y*.55,zz)/(L.scale*3.17)+float3(.21,.63,ev),0);
 y+=(b2.wy-.5)*L.warp; float4 b=base.SampleLevel(smpW,float3(y,zz)/L.scale+float3(0,0,ev),0);
 float n=dot(b,L.mix)*.66+dot(b2,L.mix)*.34; n=(n-.5)*1.32+.5;
 float hb=smoothstep(0,.10+.25*L.rag*w2.r,h); float ht=1-smoothstep(L.flat_,1.,h); float sh=hb*ht; 
 float d=(n-(1-cv)-(1-sh)*.55)/L.edge; if(d<=0) return 0; d=min(d,1.6);
 if(lod<1&&L.erode>0){ float3 q=float3(y+(b.wy-.5)*L.dscale*.45,alt*1.5)/L.dscale; float4 e=detail.SampleLevel(smpW,q+float3(0,0,ev*3),0); float4 e2=detail.SampleLevel(smpW,q.yzx*2.93+.4,0); float bil=e.r*.52+e2.r*.48; float wis=e.b*.55+e2.b*.45; if(lod<.3){ float4 e3=detail.SampleLevel(smpW,q.zxy*7.7+.7,0); bil+=(e3.r-.5)*.30; wis+=(e3.b-.5)*.30; } float k=lerp(1-bil,wis,L.wisp); k=lerp(k,.42,lod); d=(d-k*L.erode)/(1-.55*L.erode); }
 return saturate(d*L.tint.a)*(.30+1.4*w2.r); }
float od(float3 p,float3 d,Lay L,float cov,float s0,int n,float gr,float lod,float j){ float t=0,o=0,ds=s0,h; for(int i=0;i<n;i++){ o+=dens(p+d*(t+ds*j),L,cov,lod,h)*ds; t+=ds; ds*=gr; } return o*L.sigma; }
float3 sky(float3 d,float lod){ float e=asin(clamp(d.z,-1,1))/(PI*.5); return skyL.SampleLevel(smpW,float2(atan2(d.y,d.x)/(2*PI)+1,clamp(sqrt(max(e,0)),.003,.997)),lod).rgb; }
[shader("compute")][numthreads(8,8,1)] void clouds(uint3 id0:SV_DispatchThreadID){ uint2 lp=id0.xy+C.off; if(any(lp>=C.win.xy)) return; uint2 px=lp+uint2(C.x0,C.y0); 
 uint s=px.x+px.y*C.res.x+C.frame*2000003u; pcg(s); pcg(s); float2 uv=(float2(px)+float2(rnd(s),rnd(s)))/float2(C.res); float3 d=dirOf(uv); d=normalize(float3(d.xy,max(d.z,.0004)));
 float az=uv.x*360,el=uv.y*uv.y*90; float3 col=0; float T=1; float3 sd=C.sun; float saz=atan2(sd.y,sd.x);
 float3 bg=sky(d,0); float3 hz=lerp(C.haze,sky(normalize(float3(d.xy,.035)),2),C.hazeMix); float cosv=dot(d,sd);
 for(uint li=0;li<C.nLay&&T>.008;li++){ Lay L=lays[li]; float cov=L.cover; for(uint a=0;a<C.nArt;a++){ Art q=arts[a]; if(q.lay>=0&&uint(q.lay)!=li) continue; float da=az-q.az; da-=360*round(da/360); float2 e=float2(da/q.raz,(el-q.el)/q.rel); cov+=q.d*exp(-dot(e,e)); }
  if(cov+L.wamp<.02) continue; float t0=hitH(d.z,L.h0),t1=hitH(d.z,L.h1); float th=L.h1-L.h0; int n=int(clamp((t1-t0)/th*14,min(L.steps,20.),L.steps)); float dt=(t1-t0)/n; float j=rnd(s); float lod=saturate((t0*.00077*2.2)/(L.dscale*.03)-.6)*.8;
  float el2=radians(L.litEl); float3 ld=normalize(float3(cos(saz)*cos(el2),sin(saz)*cos(el2),sin(el2))); float3 S=0; float TL=1; float dm=0,wm=0; float s0=th*.05; float ts=0,tu=0,td=0; uint nd=0; bool lit=any(C.sunE*L.sunMul>1e-6);
  float3 ph; float gg=C.g; float pa=1,pb=1; float phs[4]; for(int o=0;o<4;o++){ phs[o]=lerp(hg(cosv,gg*pb),hg(cosv,-.22*pb),.28)*pa; pa*=C.msA; pb*=.55; }
  for(int i=0;i<n;i++){ float t=t0+(i+j)*dt; float3 p=d*t; float h; float r=dens(p,L,cov,lod,h); if(r<=.001) continue;
   float alt=altOf(p); if((nd++&1)==0||TL>.93){ float jj=rnd(s); ts=0; if(lit){ ts=od(p,ld,L,cov,s0,2,1.9,lod,jj)+od(p+ld*s0*2.9,ld,L,cov,s0*3.6,4,1.9,1,jj); } tu=od(p,float3(0,0,1),L,cov,th*.13,2,2.2,1,jj); td=od(p,float3(0,0,-1),L,cov,th*.09,2,2.2,1,jj); }
   float mu=(sd.z*RE+dot(p,sd))/(RE+alt); float3 su=T2sun(alt,mu)*C.sunE*L.sunMul; float ms=0,b=1; for(int o=0;o<4;o++){ ms+=phs[o]*exp(-ts*b); b*=C.msB; } float pw=1-.65*exp(-(ts+r*L.sigma*th*.12)*2.2)*saturate(1-cosv*.8);
   float3 Li=su*ms*4*PI*.32*pw; float dist=length(p.xy); 
   Li+=C.ambT*L.ambMul*(.25+.75*exp(-tu*.35)) + C.ambS*L.ambMul*(.12+.88*exp(-ts*C.sideK)) + C.gnd*L.gndMul*(.2+.8*exp(-td*.30))*(1/(1+pow(dist/C.gndR,2)));
   float sg=r*L.sigma; float a=1-exp(-sg*dt); S+=TL*a*Li*L.tint.rgb; dm+=TL*a*t; wm+=TL*a; TL*=1-a; if(TL<.008){ TL=0; break; } }
  if(wm>1e-4){ dm/=wm; float3 Ta=exp(-dm/L.hazeD*float3(.82,1.,1.2)); col+=T*(S*Ta+hz*(1-Ta)*(1-TL)); T*=TL; } }
 col+=T*bg; if(!all(isfinite(col))) return; acc[lp.x+lp.y*C.win.x]+=float4(col,T); }
