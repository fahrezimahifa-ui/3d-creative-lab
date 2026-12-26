static const float PI=3.14159265;
uint pcg(inout uint s){ s=s*747796405u+2891336453u; uint w=((s>>((s>>28)+4))^s)*277803737u; return (w>>22)^w; }
float rnd(inout uint s){ return float(pcg(s)>>8)*5.9604645e-8; }
float2 rnd2(inout uint s){ float a=rnd(s); return float2(a,rnd(s)); }
uint hash1(uint x){ x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16; return x; }
uint hashc(uint a,uint b){ return hash1(a^(hash1(b)+0x9e3779b9u+(a<<6)+(a>>2))); }
uint hashi(int3 c){ return hashc(hashc(hash1(asuint(c.x)),asuint(c.y)),asuint(c.z)); }
float u01(uint h){ return float(h>>8)*5.9604645e-8; }
float h11(uint h,uint k){ return u01(hashc(h,k*7919u+13u)); }
float vnoise(float3 p){ int3 i=int3(floor(p)); float3 f=frac(p); f=f*f*(3-2*f);
 float a=lerp(u01(hashi(i)),u01(hashi(i+int3(1,0,0))),f.x),b=lerp(u01(hashi(i+int3(0,1,0))),u01(hashi(i+int3(1,1,0))),f.x);
 float c=lerp(u01(hashi(i+int3(0,0,1))),u01(hashi(i+int3(1,0,1))),f.x),d=lerp(u01(hashi(i+int3(0,1,1))),u01(hashi(i+int3(1,1,1))),f.x); return lerp(lerp(a,b,f.y),lerp(c,d,f.y),f.z); }
float vnoise2(float2 p){ int2 i=int2(floor(p)); float2 f=frac(p); f=f*f*(3-2*f); uint X=hash1(asuint(i.x)),Y=hash1(asuint(i.x+1));
 return lerp(lerp(u01(hashc(X,asuint(i.y))),u01(hashc(Y,asuint(i.y))),f.x),lerp(u01(hashc(X,asuint(i.y+1))),u01(hashc(Y,asuint(i.y+1))),f.x),f.y); }
float fbm(float3 p,int o){ float a=.5,s=0; for(int i=0;i<o;i++){ s+=a*vnoise(p); p=p*2.03+17.1; a*=.5; } return s; }
float fbm2(float2 p,int o){ float a=.5,s=0; for(int i=0;i<o;i++){ s+=a*vnoise2(p); p=float2(p.x*1.6-p.y*1.2,p.x*1.2+p.y*1.6)*1.01+17.1; a*=.5; } return s; }
float lum(float3 c){ return dot(c,float3(.2126,.7152,.0722)); }
void basis(float3 n,out float3 t,out float3 b){ float s=n.z>=0?1:-1; float a=-1/(s+n.z),c=n.x*n.y*a; t=float3(1+s*n.x*n.x*a,s*c,-s*n.x); b=float3(c,s+n.y*n.y*a,-n.y); }
float3 cosHemi(float3 n,float2 u){ float a=2*PI*u.x,z=1-2*u.y,q=sqrt(max(0,1-z*z)); return normalize(n+float3(q*cos(a),q*sin(a),z)*.9999); }
float3 kelvin(float k){ // approx linear rgb, unit-ish luminance
 float3 c; if(k<3000) c=lerp(float3(1,.36,.06),float3(1,.60,.27),saturate((k-1800)/1200)); else if(k<4500) c=lerp(float3(1,.60,.27),float3(1,.82,.64),(k-3000)/1500); else if(k<6500) c=lerp(float3(1,.82,.64),float3(.97,.97,1.0),(k-4500)/2000); else c=lerp(float3(.97,.97,1.0),float3(.70,.83,1.15),saturate((k-6500)/4000)); return c/lum(c); }
float2 octE(float3 n){ n/=abs(n.x)+abs(n.y)+abs(n.z); return n.z>=0?n.xy:(1-abs(n.yx))*(step(0,n.xy)*2-1); }
float3 octD(uint p){ float2 e=float2(p&0xffff,p>>16)/65535.*2-1; float3 v=float3(e,1-abs(e.x)-abs(e.y)); if(v.z<0) v.xy=(1-abs(v.yx))*(step(0,v.xy)*2-1); return normalize(v); }
float D_ggx(float a,float nh){ float a2=a*a,d=nh*nh*(a2-1)+1; return a2/(PI*d*d+1e-12); }
float V_smith(float a,float nv,float nl){ float a2=a*a; return .5/(nl*sqrt(nv*nv*(1-a2)+a2)+nv*sqrt(nl*nl*(1-a2)+a2)+1e-7); }
float3 vndf(float3 v,float a,float2 u){ float3 vh=normalize(float3(a*v.x,a*v.y,v.z)); float ph=2*PI*u.x,z=(1-u.y)*(1+vh.z)-vh.z,st=sqrt(saturate(1-z*z)); float3 h=float3(st*cos(ph),st*sin(ph),z)+vh; return normalize(float3(a*h.x,a*h.y,max(1e-6,h.z))); }
float schlick(float f0,float c){ float m=saturate(1-c),m2=m*m; return f0+(1-f0)*m2*m2*m; }
