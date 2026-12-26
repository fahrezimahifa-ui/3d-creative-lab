// Windows and facades. Every pane looks into a real space: open office floors with luminaire rows, columns, desks and partitions, or flats with their own lamps.
// All small bright parts are filtered with the pixel footprint fp (metres), so far windows keep their own brightness instead of flickering or being cut to one value.
float bcov(float d,float w,float fp){ return saturate((w*.5-abs(d))/max(fp,1e-3)+.5)*min(1,w/max(fp,1e-3)); }
float rowc(float x,float P,float w,float fp){ float d=(frac(x/P)-.5)*P; return lerp(bcov(d,w,fp),w/P,smoothstep(.35,.9,fp/P)); }
// ---- light switches of one office floor: neighbouring rooms often share a switch
float sw(uint zs,int rc,float pr,float Z){ if(pr>.97) return 1; int g=int(floor((float(rc)+h11(zs,1)*Z)/Z)); float b=h11(zs+9u,asuint(rc)); return u01(hashc(zs,asuint(g)))<pr?(b<.90?1:0):(b<.045?1:0); }
float3 officeIn(uint tn,uint zs,uint sd,float pr,float Z,float R,float ux,float y,float3 v,float H,float fp,float Ein){
 float a=h11(tn,11),b=h11(tn,12),c=h11(tn,13),e=h11(tn,14); float D=7.+7.*b; float3 iv=1/(abs(v)+1e-5); float ty=(v.y>0?H-y:y)*iv.y,tz=D*iv.z,t=min(ty,tz); int k=ty<tz?(v.y>0?1:0):2;
 float pp=e<.45?.08:e<.8?.34:.85; float r0=floor(ux/R); for(int i=0;i<3;i++){ int pb=int(v.x>0?r0+1+i:r0-i); float tp=abs(float(pb)*R-ux)*iv.x; if(tp>=t) break; if(h11(zs+51u,asuint(pb))<pp){ t=tp; k=3; break; } }
 float3 q=float3(ux,y,0)+v*t; float xr=q.x/R-.5; int c0=int(floor(xr)); float E=lerp(sw(zs,c0,pr,Z),sw(zs,c0+1,pr,Z),smoothstep(.12,.88,xr-c0)); E=max(E,Ein*.25*exp(-abs(q.x-ux)/R));
 float3 wall=lerp(float3(.66,.65,.62),float3(.40,.42,.45),a); float3 r; float dk=.45+.55*exp(-q.z/(D*.8)); float f2=fp*1.15;
 if(k==1){ float l=0; if(c<.30) l=rowc(q.z-.9,2.7,.15,f2); else if(c<.52) l=rowc(q.x,2.6,.13,f2)*smoothstep(.5,.7,q.z); else if(c<.74) l=rowc(q.x,2.4,.56,f2)*rowc(q.z-1.2,3.0,1.12,f2)*.62; else if(c<.90) l=rowc(q.x,1.9,.21,f2)*rowc(q.z-.8,1.9,.21,f2)*2.4; else l=rowc(q.z-1.1,4.2,.55,f2)*.7;
   float grid=1-.18*max(rowc(q.x,.6,.025,f2),rowc(q.z,.6,.025,f2)); r=wall*.34*grid+float3(13.5,13.5,13.5)*l; }
 else if(k==0){ r=lerp(float3(.13,.12,.115),float3(.10,.065,.04),step(.7,a))*.55; }
 else if(k==3){ r=wall*(.30+.25*q.y/H); if(frac(e*7.)>.45&&q.y>.9&&q.y<2.2) r*=.55; }
 else { float mi=floor(q.x/1.5); float hh=h11(zs+3u,asuint(int(mi))); r=wall*(.34+.42*smoothstep(0,H,q.y)); if(b>.72) r*=lerp(float3(1.1,.55,.30),float3(.35,.75,.80),step(.86,b)); if(hh<.24&&q.y<2.15) r*=.22; else if(hh<.44&&q.y<1.95) r*=.30+.6*u01(hashc(zs+7u,uint(int(q.x*5)&1023)*37u+uint(q.y*3.2))); else if(hh>.90&&q.y>1.&&q.y<1.8) r=float3(.55,.75,.95); }
 r*=dk;
 { float tc=2.3*iv.z; if(tc<t){ float cx=ux+v.x*tc; float d=(frac(cx/8.7+h11(sd,8))-.5)*8.7; float cv=bcov(d,.75,fp); float3 cc=wall*.24*(.6+.4*(y+v.y*tc)/H); r=lerp(r,cc,cv); if(cv>.5) t=tc; } }
 { float zf=1.0+1.6*h11(zs,6); float tf=zf*iv.z; if(tf<t){ float3 w=float3(ux,y,0)+v*tf; float ci=floor(w.x/1.65); uint fh=hashc(zs+21u,asuint(int(ci))); float u=u01(fh),fx=(frac(w.x/1.65)-.5)*1.65; 
    if(u<.72){ if(w.y<.74) r=lerp(r,float3(.045,.042,.04),bcov(fx,1.45,fp)); else if(w.y<1.16&&w.y>.80&&u<.55) r=lerp(r,u<.22?float3(.55,.78,1.1)*1.1:float3(.02,.02,.022),bcov(fx-.2,.55,fp)); }
    if(u>.86){ float ph=1.58+.22*frac(u*31.); float px=abs(fx); float cv=(w.y<ph-.25&&px<.21-.05*saturate((w.y-1.2)*2.))||(length(float2(px,w.y-(ph-.12)))<.105)?1:0; r=lerp(r,float3(.03,.028,.03),cv*saturate(1.6-fp*2.)); } } }
 return r*E; }
// ---- a room in a flat. lp = lamp position, kind 0 pendant, 1 standing lamp, 2 bright kitchen or bath panel
float3 flatIn(uint h,float2 p,float3 v,float W,float H,float D,float3 lp,int kind,float fp){
 float3 iv=1/(abs(v)+1e-5); float tx=(v.x>0?W-p.x:p.x)*iv.x,ty=(v.y>0?H-p.y:p.y)*iv.y,tz=D*iv.z; float t=min(tx,min(ty,tz)); float3 q=float3(p,0)+v*t; float a=h11(h,1),b=h11(h,2),c=h11(h,3);
 float3 wall=lerp(float3(.62,.53,.41),float3(.56,.54,.52),a); if(b>.80) wall=c<.3?float3(.50,.24,.17):c<.55?float3(.22,.34,.30):c<.8?float3(.25,.30,.42):float3(.58,.45,.20); if(kind==2) wall=float3(.62,.64,.62);
 float3 n=t==tx?float3(v.x>0?-1:1,0,0):t==ty?float3(0,v.y>0?-1:1,0):float3(0,0,-1); float3 al=wall;
 if(t==ty){ al=v.y>0?float3(.66,.64,.60):lerp(float3(.20,.12,.07),float3(.26,.23,.20),step(.6,c)); }
 else if(t==tz){ float2 e=abs(q.xy-float2(W*(.22+.56*c),1.6)); if(e.x<.32+.35*a&&e.y<.24+.22*b) al=lerp(float3(.10,.09,.08),float3(.55,.40,.32),h11(h,9)); 
   if(kind==2){ if(q.y>1.45&&q.y<2.15) al=lerp(float3(.55,.54,.50),float3(.16,.22,.20),step(.5,a))*(.8+.3*frac(floor(q.x/.6)*.37)); else if(q.y<.92) al=float3(.30,.27,.23)*(.75+.4*frac(floor(q.x/.6)*.61)); }
   else if(a>.62&&q.x<W*.45&&q.y<2.1){ float sh=frac(q.y/.36); al=sh<.09?wall*.45:lerp(float3(.09,.07,.06),float3(.55,.42,.30),h11(h,uint(q.x*15.)+uint(q.y/.36)*31u))*(.5+.5*step(.1,frac(q.x*15.))); }
   else if(b<.3&&abs(q.x-W*.78)<.45&&q.y<2.05) al=float3(.17,.12,.08); }
 else { if(b>.55&&abs(q.z-D*.55)<.42&&abs(q.y-1.55)<.32) al=lerp(float3(.08,.07,.07),float3(.6,.5,.4),c); }
 float3 l=lp-q; float r2=dot(l,l); l/=sqrt(r2+1e-4); float E=(.22+.95*saturate(dot(n,l)))/(.42+r2*.34)+.10; float3 r=al*E*1.15;
 float zf=D*(.30+.35*h11(h,5)); float tf=zf*iv.z; if(tf<t){ float3 w=float3(p,0)+v*tf; float ci=floor(w.x/1.25); uint fh=hashc(h,asuint(int(ci)+91)); float u=u01(fh),fx=(frac(w.x/1.25)-.5)*1.25; float top=u>.35?.42+.48*frac(u*9.):0; if(w.y<top&&abs(fx)<.56) r=al*.10*(1.+2.*smoothstep(top-.10,top,w.y)); 
   if(u>.88){ float ph=1.56+.24*frac(u*31.); if((w.y<ph-.25&&abs(fx)<.2)||length(float2(fx,w.y-ph+.12))<.105) r=float3(.035,.03,.03); } }
 float3 tl=lp-float3(p,0); float along=dot(tl,v); if(along>0&&along<t+.2){ float dd=length(tl-v*along); float rad=kind==2?.34:kind==1?.20:.17; r+=(kind==2?7.:12.)*saturate((rad-dd)/max(fp,.02)+.5)*min(1,rad*rad*4/max(fp*fp,1e-4)); }
 return r; }
// ---- facade -----------------------------------------------------------------
// uv metres; lv = view dir (towards surface) in tangent frame: x along wall, y up, z into the wall (>0). full=false: diffuse bounce, mean colours only
void facade(Mat m,Inst I,float2 uv,float3 lv,Frame F,float dist,inout Surf s,float3 T,float3 B,float3 N,bool full){
 float bw=m.p0.x,fh=m.p0.y; float2 c=floor(uv/float2(bw,fh)); float2 f=uv-c*float2(bw,fh); uint sd=I.seed; int ci=int(c.x),fi=int(c.y); float pxl=dist*2*F.fov/float(F.res.y),fp=pxl/max(lv.z,.30);
 float2 wn=float2(bw,fh)*m.p0.zw; float2 lo=float2((bw-wn.x)*.5,fh*m.p1.x),hi=lo+wn; float rec=m.p2.z; bool in0=all(f>lo)&&all(f<hi);
 float dirt=dist<1400?fbm2(uv*float2(.35,.06)+float(sd&255u),3):.5; float grain=dist<250?vnoise2(uv*6.):.5; float pn=u01(hashc(hashc(sd+5u,asuint(ci)),asuint(fi)));
 float3 wallc=m.col*I.tint; s.alb=wallc*(.72+.5*dirt)*(.9+.2*grain)*(.93+.14*pn); s.rough=m.rough; s.f0=.04; s.metal=m.metal; s.n=N; s.emit=0; s.trans=0;
 if(F.litMul<.2){ s.alb=lerp(lum(s.alb).xxx,s.alb,.74); float st=fbm2(uv*float2(1.1,.05)+float(sd&511u),3); s.alb*=(.60+.66*st)*(.84+.16*saturate(uv.y/6.)); }   // rain streaks, soot and faded paint show in daylight
 { float jc=1; float2 j=float2(bw,fh)*.5-abs(f-float2(bw,fh)*.5); jc-=.5*max(bcov(j.x,.045,pxl),bcov(j.y,.05,pxl)); float ao=1; if(m.p0.z>0&&!in0){ float below=lo.y-f.y; ao-=.22*saturate(1-below/.35)*step(0,below); } s.alb*=jc*ao; }
 if(m.p3.w!=0){ float W=abs(m.p3.w),k=1; if(m.p3.w<0){ float u=h11(I.seed,61); k=u<.46?.55+.9*h11(I.seed,62):0; W*=.7+.6*h11(I.seed,63); } if(k>0){ float hy=frac(uv.y/W+(m.p3.w<0?.0:0))*W; float px=(frac(uv.x/(bw*2.))-.5)*2.; float foot=exp(-hy/(W*.10)); float sc=lerp(1,1.55*exp(-px*px*(2.2+5.*foot))+.25,.35+.45*foot); float a=(1.15*exp(-hy/(W*.30))+.9*foot*smoothstep(0,.9,hy))*sc; s.emit=s.alb*m.ecol*a*k*I.eScale*min(F.litMul*1.4,1.); } }
 if(m.p0.z<=0){ float cu=frac(uv.x/9.)*9.-4.5; float cf=frac(uv.y/max(m.p0.y,1.)); if(abs(cu)<.34&&cf>.30&&cf<.72){ uint hw=hashc(hashc(sd,asuint(int(floor(uv.x/9.)))),asuint(int(floor(uv.y/max(m.p0.y,1.))))); s.alb*=.1; s.rough=.12; s.f0=.06; if(u01(hw)<.42*F.litMul) s.emit=kelvin(2900+1500*h11(hw,3))*(.22+.35*h11(hw,5)); } return; }
 if(!in0) return;
 // who is behind this pane
 float md=m.p2.y; float span=max(1,m.p1.w),R=span*bw; uint fhh=hashc(sd+77u,asuint(fi)); float off=floor(u01(fhh)*span); float ux=uv.x+off*bw; int rc=int(floor(ux/R)); uint rh=hashc(hashc(sd,asuint(rc)),asuint(fi)); float ff=u01(fhh),bl=u01(hash1(sd+5u)),r1=h11(rh,21),r2=h11(rh,22),r3=h11(rh,23);
 bool office=md>.5&&(md<2.5||h11(hashc(sd+13u,asuint(int(floor(ux/19.)))),fi/4+2)>.40); uint tn=hashc(hashc(sd+311u,asuint(int(floor((float(fi)+3*bl)/3.)))),asuint(int(floor(ux/(22.+20*bl))))); float tw=h11(tn,5);
 float lit=saturate(m.p1.z*I.lit*F.litMul*(.42+1.0*bl*bl+.25*bl)*lerp(.72,1.15,h11(fhh,7))); float pr=lerp(lit,saturate(ff<lit*1.15?.88:.06),m.p2.x*.5); bool on; float Ein=0; uint zs=hashc(tn,asuint(fi)); float Z=2.+5.*h11(tn,6);
 if(m.p1.z>1.) pr=1; if(office){ pr=m.p1.z>.7?pr:saturate(pr*(tw<.40?.34:tw<.8?1.10:1.85)); Ein=sw(zs,rc,pr,Z); on=Ein>.5; } else { float ap=h11(hashc(sd+17u,asuint(int(floor(float(rc)/2.)))),fi+3); on=u01(rh)<pr*(ap<.55?1.45:.45); }
 float kk; if(md<.5||!office) kk=lerp(2250,3500,r1*r1*.4+r1*.6)+(r2>.88?2100:0); else if(md<1.5) kk=lerp(3000,4600,h11(tn,8))+250*(r1-.5); else kk=lerp(3600,7000,h11(tn,8))+350*(r1-.5);
 float3 lc=kelvin(kk); float bt=h11(tn,9); float br=m.p3.y*(office?.30+1.15*bt*bt+.35*r2*bt:.22+.55*r2+1.7*pow(r3,6.));
 float2 g=f; float3 v=lv; 
 if(rec>0){ float tt=rec/max(v.z,.05); g=f+v.xy*tt; if(any(g<lo)||any(g>hi)){ s.alb*=.62; if(g.y>hi.y) s.alb*=.55; s.n=N; if(on) s.emit=wallc*lc*br*I.eScale*m.emit*(g.y<lo.y?.30:.16)*(.4+.6*saturate(tt/rec-.2)); return; } }
 float nm=max(1,m.p1.y); float2 gg=(g-lo)/wn; float mx=frac(gg.x*nm); float cw=wn.x/nm; float mw=m.p2.w; float dx=min(mx,1-mx)*cw,dy=min(gg.y,1-gg.y)*wn.y; float fr=max(saturate((mw-dx)/max(pxl,1e-3)+.5)*min(1,2*mw/max(pxl,1e-3)),saturate((mw-dy)/max(pxl,1e-3)+.5)*min(1,2*mw/max(pxl,1e-3))); if(m.p3.z>0) fr=max(fr,bcov((gg.y-m.p3.z)*wn.y,m.p2.w*1.4,pxl));
 if(fr>.985){ s.alb=m.col2*.8; s.rough=.35; s.metal=.5; return; }
 int pane=ci*8+int(gg.x*nm); uint ph=hashc(hashc(sd,asuint(pane)),asuint(fi)); float w=m.p3.x*(F.litMul<.2?.07:1.); float2 tl=(float2(u01(ph),u01(hash1(ph)))-.5)*w; { float pk=(.25+.75*h11(ph,41))*(h11(ph,42)>.3?1.:-1.); tl+=(float2(mx,gg.y)-.5)*float2(.8,1.)*w*pk; if(dist<300) tl+=(float2(vnoise2(uv*.45),vnoise2(uv*.45+31))-.5)*w*.22; } s.n=normalize(N+T*tl.x+B*tl.y);
 s.alb=m.col2*.02; s.rough=.02+.04*m.p3.x; s.f0=min(m.f0*2.1+.02,.30); if(F.litMul<.2) s.f0=min(s.f0*1.5+.05,.42); s.metal=0;
 float3 col=0; float H=fh*.93; float3 vv=normalize(float3(v.x*.9,v.y*.9,max(.10,v.z))); float iy=g.y-fh*.02; float bh=h11(ph,51); float cov=0; float3 cloth=lerp(float3(.74,.68,.57),float3(.60,.62,.66),h11(rh,33));
 if(!full){ if(on) col=lc*br*(office?.42:.34); s.emit=col*I.eScale*m.emit; return; }
 if(office){ float pol=h11(tn,31); uint bh2=hashc(rh,asuint(ci)); float hg=pol<.48?0:pol<.80?(u01(bh2)<.5?0:.55*u01(hash1(bh2))):(u01(bh2)<.25?0:.25+.7*u01(hash1(bh2))); cov=saturate((g.y-(hi.y-hg*wn.y))/max(pxl,.004)+.5); if(hg<=0) cov=0;
   if(on||sw(zs,rc-1,pr,Z)+sw(zs,rc+1,pr,Z)>0) col=officeIn(tn,zs,sd,pr,Z,R,ux-bw*0+(g.x-f.x),iy,vv,H,fp,Ein)*lc*br;
   if(cov>0){ float sl=lerp(.78+.22*step(.3,frac(g.y*16.)),.93,saturate(pxl*22.)); float3 cb=lc*br*Ein*cloth*(.16+.20*smoothstep(lo.y,hi.y,g.y))*sl*(.85+.3*bh); col=lerp(col,cb+col*.10,cov); if(!on) s.alb=lerp(s.alb,cloth*.22,cov); } }
 else { float W=R; float D=3.4+2.2*r3; int kind=r1<.50?0:r1<.80?1:2; if(kind==2) lc=kelvin(3700+1700*r2); float3 lp=kind==0?float3(W*(.35+.3*r2),H-.62,D*.45):kind==1?float3(W*(r2<.5?.16:.84),1.45,D*.72):float3(W*.5,H-.03,D*.5); float rx=ux-float(rc)*R+(g.x-f.x); float ct=h11(rh,31);
   if(on) col=flatIn(rh,float2(rx,iy),vv,W,H,D,lp,kind,fp)*lc*br*1.5;
   float sd_=ct<.17?1.:ct<.50?0.:0.; float sidew=ct>=.17&&ct<.52?(.10+.22*h11(rh,32))*wn.x:0; float rol=ct>=.52&&ct<.66?(.2+.6*h11(rh,32))*wn.y:0; cov=sd_; if(sidew>0) cov=saturate((sidew-min(g.x-lo.x,hi.x-g.x))/max(pxl,.004)+.5); if(rol>0) cov=saturate((g.y-hi.y+rol)/max(pxl,.004)+.5);
   if(h11(rh,34)>.84) cloth=h11(rh,35)<.5?float3(.62,.30,.22):float3(.30,.38,.50); if(cov>0){ float fold=lerp(.72+.28*sin(rx*31+3*sin(g.y*.8+r3*9)),.72,saturate(pxl*7.)); float2 dl=float2(rx,iy)-lp.xy; float gl=1/(1+dot(dl,dl)*(kind==2?.25:.85)); if(on){ float3 cb=lc*br*cloth*(.12+.85*gl)*(rol>0?.8:fold); col=lerp(col,cb+col*(sd_>0?.24:.06),cov); } else s.alb=lerp(s.alb,cloth*.24*(rol>0?1.:fold),cov); }
   float tv=h11(rh,36); if(tv>.955&&F.litMul>.2){ float fl=.55+.45*vnoise(float3(F.time*2.6,float(rh&1023u),0)); float2 dl=float2(rx,iy)-float2(W*.5,1.); col=col*.3+float3(.36,.55,1.)*.40*fl/(1+dot(dl,dl)*.6)*(cov>.5?.7:1.); }
   else if(!on&&tv>.80) col=lc*br*.05*min(F.litMul,1.)*(.5+.5*smoothstep(lo.y,hi.y,g.y)); }
 { float cap=lerp(40.,9.,smoothstep(50.,700.,dist)); float mc=max(col.r,max(col.g,col.b)); if(mc>cap) col*=cap/mc; }
 col*=float3(.90,.95,.92); s.emit=col*I.eScale*m.emit*(1-fr); if(fr>.01){ s.alb=lerp(s.alb,m.col2*.8,fr); s.f0*=1-.7*fr; } }
