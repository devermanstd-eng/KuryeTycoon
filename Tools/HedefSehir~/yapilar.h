// Hedef şehir yapı kitaplığı: Erman'ın onayladığı örnek şehrin (HedefSehir/city.cpp) bina, ağaç, araç üreticileri.
// Örnekten tek farkı: bütün yüzler ayrıntılı (kameraya sırtını dönen yüz ayıklanmaz) ve LOD (0 yakın, 1 orta, 2 uzak).
#pragma once
#include "core.h"
typedef vector<P2> Poly;
struct RsKoru{uint64_t s;RsKoru():s(rs){}~RsKoru(){rs=s;R();}}; // LOD'lar aynı binayı versin: ayrıntının çektiği rastgele sayılar dışarı sızmaz
// ---------- collision
struct Ob{P2 c,a,b;f ha,hb;};static vector<Ob> obs;
static Ob mk(const Fr&F,f u0,f u1,f v0,f v1){return{F.p((u0+u1)/2,(v0+v1)/2),F.U,F.V,(u1-u0)/2,(v1-v0)/2};}
static bool hit(const Ob&A,const Ob&B,f sh=.06f){P2 d=B.c-A.c;P2 x[4]={A.a,A.b,B.a,B.b};for(auto&n:x){f r=A.ha*fabsf(dot(A.a,n))+A.hb*fabsf(dot(A.b,n))+B.ha*fabsf(dot(B.a,n))+B.hb*fabsf(dot(B.b,n));if(fabsf(dot(d,n))>r-sh)return false;}return true;}
static bool freeOb(const Ob&o){for(auto&q:obs){if(len(q.c-o.c)>60)continue;if(hit(o,q))return false;}return true;}
// ---------- palettes
static const V3 REDB[]={hx(0x9f6552),hx(0x93594a),hx(0xa86f59),hx(0x8a5547),hx(0x9a6a58)};
static const V3 YELB[]={hx(0xc2a478),hx(0xb79a70),hx(0xad9068),hx(0xc7ab82)};
static const V3 BRNB[]={hx(0x86604c),hx(0x7a5747),hx(0x8f6a55)};
static const V3 CRM[]={hx(0xe6d9bd),hx(0xdfd0b2),hx(0xe9dfc9),hx(0xd9cbb0),hx(0xe2d2b8)};
static const V3 PAINT[]={hx(0x9db0a4),hx(0xd8b9a0),hx(0xb6bfc4),hx(0xd9c48f),hx(0xc9a59a)};
static const V3 SLT[]={hx(0x69707d),hx(0x5c6478),hx(0x7d8089),hx(0x6b6478),hx(0x7a706f),hx(0x62717a),hx(0x857d7c)};
static const V3 TIL[]={hx(0x96624f),hx(0x865648),hx(0x9f6d57)};
static const V3 DOOR[]={hx(0x2f5a52),hx(0x7d2f2b),hx(0x2e4260),hx(0x35343d),hx(0xb98a35),hx(0x4c6b52),hx(0x5a3a55)};
static const V3 SHOP[]={hx(0x35605a),hx(0x8d3b33),hx(0x33486a),hx(0xc08a38),hx(0x4e6b4a),hx(0x6a4038),hx(0x3b3a44),hx(0x7d9a92)};
static const V3 AWC[]={hx(0xb5493c),hx(0x3f766b),hx(0xd09a3e),hx(0x46618c),hx(0x5f7f4e),hx(0xc0694a)};
static const V3 TRIM=hx(0xe8e0cf),IRON=hx(0x34333d),GUT=hx(0x47454f);
// ---------- face helper
struct Face{Fr F;/*U along, V inward*/ bool vis;};
static Face mkFace(P2 o,P2 u,P2 out){Fr F;F.o=o;F.U=u;F.V=out*-1;return{F,true};}
static V3 glassC(){static const V3 g[]={hx(0x4d5a6b),hx(0x55657a),hx(0x434e5f),hx(0x5f7285),hx(0x3f4656)};return pick(g);}
static void window(const Face&A,f a,f y,f w,f h,int st,V3 trim=TRIM){RsKoru _k;const Fr&F=A.F;
 if(LOD){V3 g=CH(.055f)?hx(0xe9b968):glassC();Mat gm=GLASS;if(LOD==1){quad(F.P(a,-.03f,y),F.P(a+w,-.03f,y),F.P(a+w,-.03f,y+h),F.P(a,-.03f,y+h),F.v3()*-1,trim,LINE);quad(F.P(a+.12f,-.05f,y+.12f),F.P(a+w-.12f,-.05f,y+.12f),F.P(a+w-.12f,-.05f,y+h-.12f),F.P(a+.12f,-.05f,y+h-.12f),F.v3()*-1,g,gm);quad(F.P(a-.12f,-.12f,y-.16f),F.P(a+w+.12f,-.12f,y-.16f),F.P(a+w+.12f,-.12f,y),F.P(a-.12f,-.12f,y),F.v3()*-1,trim,LINE);}
  else quad(F.P(a+.05f,-.05f,y),F.P(a+w-.05f,-.05f,y),F.P(a+w-.05f,-.05f,y+h),F.P(a+.05f,-.05f,y+h),F.v3()*-1,mix(g,trim,.28f),gm);return;}
 quad(F.P(a,-.03f,y),F.P(a+w,-.03f,y),F.P(a+w,-.03f,y+h),F.P(a,-.03f,y+h),F.v3()*-1,trim,LINE);
 V3 g=glassC();bool em=CH(.055f);bool cur=CH(.3f);f fr=.11f;int nx=w>1.5f?3:w>.75f?2:1,ny=st==1?3:2;if(st==2){ny=1;nx=max(1,(int)roundf(w/1.1f));}
 f cw=(w-fr*(nx+1))/nx,ch=(h-fr*(ny+1))/ny;for(int i=0;i<nx;i++)for(int j=0;j<ny;j++){f x=a+fr+i*(cw+fr),yy=y+fr+j*(ch+fr);V3 c=em?hx(0xe9b968):g;if(!em&&cur&&j==ny-1)c=hx(0xb9b3a8);else if(!em&&CH(.18f))c=mix(g,hx(0x9fb0b8),.55f);
   quad(F.P(x,-.05f,yy),F.P(x+cw,-.05f,yy),F.P(x+cw,-.05f,yy+ch),F.P(x,-.05f,yy+ch),F.v3()*-1,c,em?EMIT:GLASS);}
 // painted reveal shadow at top and one side
 quad(F.P(a+fr,-.06f,y+h-fr-.2f),F.P(a+w-fr,-.06f,y+h-fr-.2f),F.P(a+w-fr,-.06f,y+h-fr),F.P(a+fr,-.06f,y+h-fr),F.v3()*-1,hx(0x2f3242),GLASS);
 box(F,a-.12f,a+w+.12f,-.22f,0,y-.16f,y,trim,LINE);
 if(st==0||st==3)box(F,a-.10f,a+w+.10f,-.09f,0,y+h,y+h+.24f,st==3?trim*V3{.8f,.62f,.55f}:trim,LINE);
 if(st==1)box(F,a-.18f,a+w+.18f,-.22f,0,y+h+.12f,y+h+.28f,trim,LINE);}
static void door(const Face&A,f a,f w,f h,V3 c,bool canopy,V3 trim=TRIM){RsKoru _k;if(!A.vis)return;const Fr&F=A.F;box(F,a-.18f,a+w+.18f,-.08f,0,0,h+.5f,trim,LINE);
 quad(F.P(a,-.1f,.15f),F.P(a+w,-.1f,.15f),F.P(a+w,-.1f,h),F.P(a,-.1f,h),F.v3()*-1,c,PLAIN);
 quad(F.P(a,-.1f,h+.05f),F.P(a+w,-.1f,h+.05f),F.P(a+w,-.1f,h+.4f),F.P(a,-.1f,h+.4f),F.v3()*-1,hx(0x6f7a80),GLASS);
 box(F,a-.3f,a+w+.3f,-.95f,0,0,.17f,hx(0xc9bfae),PLAIN);
 if(canopy)box(F,a-.45f,a+w+.45f,-1.0f,0,h+.5f,h+.72f,trim,LINE);}
static void chimney(const Fr&F,f u,f v,f y0,f y1,f wu,f wv,int pots,V3 bc,Mat m){RsKoru _k;box(F,u-wu/2,u+wu/2,v-wv/2,v+wv/2,y0,y1,bc,m,hx(0x8f8579),PLAIN);
 box(F,u-wu/2-.1f,u+wu/2+.1f,v-wv/2-.1f,v+wv/2+.1f,y1-.35f,y1-.12f,bc*1.06f,PLAIN);bool al=wv>wu;
 if(LOD<2)for(int i=0;i<pots;i++){f t=(i+.5f)/pots;V3 p=al?F.P(u,v-wv/2+wv*t,y1):F.P(u-wu/2+wu*t,v,y1);f h=R(.55f,.85f);cyl(p,p+V3{0,h,0},.2f,.15f,7,CH(.75f)?hx(0xb9714e):hx(0xc9b38c),PLAIN);}}
static void slope(V3 a,V3 b,V3 c,V3 d,V3 col,Mat m){ // a-b eave, d-c ridge ; thin slab w/ fascia
 quad(a,b,c,d,UP,col,m);V3 dn={0,-.18f,0};V3 dir=norm(cross(b-a,UP));if(dot(dir,a-d)<0)dir=dir*-1;quad(a,b,b+dn,a+dn,dir,GUT,LINE);
 V3 s=norm(b-a);quad(a,d,d+dn,a+dn,s*-1,TRIM*.9f,LINE);quad(b,c,c+dn,b+dn,s,TRIM*.9f,LINE);}
static void skylight(V3 a,V3 u,V3 s,V3 n){if(LOD==2)return;V3 o=a+n*.12f;f w=.8f,h=1.1f;quad(o,o+u*w,o+u*w+s*h,o+s*h,n,hx(0x3d3c47),LINE);V3 q=o+n*.03f+u*.1f+s*.1f;quad(q,q+u*(w-.2f),q+u*(w-.2f)+s*(h-.2f),q+s*(h-.2f),n,hx(0x8fa3b0),GLASS);
 quad(a,a+u*w,o+u*w,o,s*-1,hx(0x3d3c47),LINE);quad(a,a+s*h,o+s*h,o,u*-1,hx(0x3d3c47),LINE);quad(a+u*w,a+u*w+s*h,o+u*w+s*h,o+u*w,u,hx(0x3d3c47),LINE);}
static void dormer(const Fr&F,f u,f w,f v,f y,f h,f vback,V3 wall,V3 roof,bool gab,f outsgn){ // front at v, extends to vback
 // outsgn -1: faces street(-V), +1 faces back
 Fr G=F;if(outsgn>0){G.o=F.p(0,0);G.V=F.V*-1;v=-v;vback=-vback;}
 box(G,u-w/2,u+w/2,v,vback,y-.8f,y+h,wall,STUCCO,roof,FLAT);Face A=mkFace(G.p(0,v),G.U,G.V*-1);window(A,u-w/2+.18f,y+.15f,w-.36f,h-.35f,0);
 if(gab){f r=w*.42f;V3 e0=G.P(u-w/2-.15f,v-.2f,y+h),e1=G.P(u+w/2+.15f,v-.2f,y+h),r0=G.P(u,v-.2f,y+h+r),r1=G.P(u,vback+1,y+h+r),b0=G.P(u-w/2-.15f,vback,y+h),b1=G.P(u+w/2+.15f,vback,y+h);
  quad(e0,b0,r1,r0,UP,roof,SLATE);quad(e1,b1,r1,r0,UP,roof,SLATE);tri(e0,e1,r0,G.v3()*-1,wall,STUCCO,{0,0},{w,0},{w/2,r});}
 else box(G,u-w/2-.12f,u+w/2+.12f,v-.2f,vback,y+h,y+h+.14f,hx(0x77747d),LINE);}
static void pipe(const Face&A,f a,f h){if(A.vis)box(A.F,a-.06f,a+.06f,-.16f,0,.1f,h,GUT,LINE);}
// ---------- houses
struct Run{int st;f d,fl,h;int nf;V3 wall;Mat wm;V3 roof;Mat rm;f pitch;bool bay,mans,dorm;int det;f gh;V3 trim;};
static void rearExt(const Fr&F,f w,f d,const Run&r,V3 wall,bool mir){f ew=w*R(.42f,.55f),ed=R(2.5f,4.2f),eh=r.fl*(CH(.45f)?1:min(2,r.nf-1))+.3f;f u0=mir?w-ew:0,u1=u0+ew;f hi=eh+1.1f;
 Ob o=mk(F,u0+.1f,u1-.1f,d+.1f,d+ed);if(!freeOb(o))return;obs.push_back(o);
 box(F,u0,u1,d,d+ed,0,eh,wall*.97f,r.wm);f hl=mir?eh:hi,hr=mir?hi:eh;V3 a=F.P(u0-.1f,d,hl),b=F.P(u0-.1f,d+ed+.2f,hl),c=F.P(u1+.1f,d+ed+.2f,hr),e=F.P(u1+.1f,d,hr);quad(a,b,c,e,UP,r.roof,r.rm);
 tri(F.P(u0,d+ed,eh),F.P(u1,d+ed,eh),F.P(mir?u1:u0,d+ed,hi),F.v3(),wall*.97f,r.wm,{u0,eh},{u1,eh},{mir?u1:u0,hi});if(!mir)quad(F.P(u0,d,eh),F.P(u0,d+ed,eh),b,a,F.u3()*-1,wall*.97f,r.wm,{0,eh});else quad(F.P(u1,d,eh),F.P(u1,d+ed,eh),c,e,F.u3(),wall*.97f,r.wm,{0,eh});
 Face B=mkFace(F.p(0,d+ed),F.U,F.V);window(B,u0+ew*.25f,.9f,ew*.5f,1.3f,0);if(eh>4)window(B,u0+ew*.3f,r.fl+.9f,ew*.4f,1.2f,0);
 Face S=mir?mkFace(F.p(u0,d),F.V,F.U*-1):mkFace(F.p(u1,d),F.V,F.U);window(S,ed*.3f,.9f,ed*.4f,1.3f,0);if(eh>4)window(S,ed*.35f,r.fl+1,.8f,1.1f,0);}
static void terrace(const Fr&F0,f w,const Run&r,int idx,bool first,bool last,V3 wall,bool ext=true){OBJ++;f d=r.d,h=r.h;Fr F=F0;bool mir=idx&1;V3 tr=r.trim;
 box(F,0,w,0,d,0,h,wall,r.wm);
 Face A=mkFace(F.p(0,0),F.U,F.V*-1),B=mkFace(F.p(0,d),F.U,F.V),L=mkFace(F.p(0,0),F.V,F.U*-1),Rr=mkFace(F.p(w,0),F.V,F.U);
 f rh=d*.5f*r.pitch;f oh=.32f;V3 roof=r.roof*R(.93f,1.07f);
 // front
 f dw=1.0f;f da=mir?w-1.55f:.5f;bool shop=r.st==3;
 int nw=max(2,(int)roundf(w/2.5f));f ww=clampf(w/nw*.44f,.85f,1.35f);
 if(shop){V3 sc=pick(SHOP);box(F,.12f,w-.12f,-.10f,0,0,.55f,sc,LINE);box(F,.12f,w-.12f,-.28f,0,2.75f,3.35f,sc,LINE);for(int i=0;i<=nw;i++){f u=.12f+(w-.44f)*i/nw;box(F,u,u+.2f,-.12f,0,.0f,2.8f,sc,LINE);}
  for(int i=0;i<nw;i++){f u=.32f+(w-.44f)*i/nw,uw=(w-.44f)/nw-.2f;bool dr=i==(mir?0:nw-1);bool em=CH(.4f);quad(F.P(u,-.04f,dr?.1f:.55f),F.P(u+uw,-.04f,dr?.1f:.55f),F.P(u+uw,-.04f,2.75f),F.P(u,-.04f,2.75f),F.v3()*-1,em?hx(0xdcae68):glassC(),em?EMIT:GLASS);}
  if(CH(.75f)){V3 ac=pick(AWC);f o=R(1.3f,1.8f);V3 a=F.P(.2f,-.1f,2.85f),b=F.P(w-.2f,-.1f,2.85f),c=F.P(w-.2f,-o,2.25f),e=F.P(.2f,-o,2.25f);Mat m=CH(.65f)?AWN:PLAIN;quad(a,b,c,e,UP,ac,m);quad(e,c,c+V3{0,-.28f,0},e+V3{0,-.28f,0},F.v3()*-1,ac*.92f,m);}
 }else{door(A,da,dw,2.35f,pick(DOOR),CH(.5f)||r.st==1,tr);
  if(r.bay){f bw=w-3.0f;if(bw>2.6f)bw=2.6f;f b0=mir?.45f:w-.45f-bw;int bf=r.det&1?2:1;f bh=r.fl*bf+.1f;frus(F,b0,b0+bw,-1.05f,0,0,b0,b0+bw,-1.05f,0,.01f,wall,r.wm,wall,r.wm,false);
    // canted bay
    V3 p0=F.P(b0,0,0),p1=F.P(b0+.6f,-1.05f,0),p2=F.P(b0+bw-.6f,-1.05f,0),p3=F.P(b0+bw,0,0);V3 q[4]={p0,p1,p2,p3};V3 cen=F.P(b0+bw/2,.2f,0);V3 top=F.P(b0+bw/2,0,bh+.75f);
    for(int i=0;i<3;i++){V3 a=q[i],b=q[i+1];V3 e=norm(b-a);V3 nn=norm(cross(e,UP));if(dot(nn,a-cen)<0)nn=nn*-1;V3 y={0,bh,0};quad(a,b,b+y,a+y,nn,i==1?wall:wall,r.wm);Face X=mkFace({a.x,a.z},{e.x,e.z},{nn.x,nn.z});f l=sqrtf(dot(b-a,b-a));for(int k=0;k<bf;k++)window(X,.14f,r.fl*k+.85f,l-.28f,1.6f,0,tr);
     box(X.F,-.05f,l+.05f,-.14f,.0f,bh-.2f,bh+.05f,tr,LINE);V3 y2={0,bh+.05f,0};tri(a+y2+nn*.15f,b+y2+nn*.15f,top,norm(nn+UP*.8f),roof,r.rm,{0,0},{l,0},{l/2,1.2f});}
  }else{int n0=max(1,nw-1);for(int i=0;i<n0;i++){f span=w-2.1f;f u=(mir?.3f:1.85f)+span*(i+.5f)/n0-ww/2;window(A,u,.85f,ww,1.65f,r.st==1?1:0,tr);}}}
 for(int k=1;k<r.nf;k++){f hh=k==r.nf-1&&r.nf>2?1.25f:1.65f;for(int i=0;i<nw;i++){f u=w*(i+.5f)/nw-ww/2;window(A,u,r.fl*k+(shop?.75f:.7f),ww,hh,r.st==1&&k==1?1:(r.det&2?0:3),tr);}
   if(r.st==1&&k==1){box(F,.3f,w-.3f,-.75f,0,r.fl*k+.35f,r.fl*k+.5f,tr,LINE);for(f u=.35f;u<w-.3f;u+=.28f)box(F,u,u+.05f,-.75f,-.7f,r.fl*k+.5f,r.fl*k+1.25f,IRON,LINE);box(F,.3f,w-.3f,-.77f,-.69f,r.fl*k+1.22f,r.fl*k+1.3f,IRON,LINE);}}
 // back
 for(int k=0;k<r.nf;k++)for(int i=0;i<2;i++)window(B,w*(i+.5f)/2-.5f+R(-.1f,.1f),r.fl*k+.9f,1.0f,1.3f,0,tr);pipe(B,w*.5f,h-.2f);
 if(first||last){for(int s=0;s<2;s++){if(!(s?last:first))continue;Face&E=s?Rr:L;int nn=RI(1,2);for(int k=0;k<r.nf;k++)for(int i=0;i<nn;i++)if(CH(.8f))window(E,d*(i+1.f)/(nn+1)-.45f,r.fl*k+.95f,.9f,1.3f,0,tr);pipe(E,d*.86f,h);}}
 if(r.st==1){ // parapet + low roof
  box(F,-.02f,w+.02f,-.32f,.3f,h-.25f,h,tr,LINE);box(F,0,w,-.05f,.25f,h,h+.75f,wall,r.wm,tr,LINE);
  if(r.mans){f m0=.5f,my=h+2.6f;V3 a=F.P(0,m0,h),b=F.P(w,m0,h),c=F.P(w,m0+1.3f,my),e=F.P(0,m0+1.3f,my);quad(a,b,c,e,F.v3()*-1+UP,roof,SLATE);V3 a2=F.P(0,d,h),b2=F.P(w,d,h),c2=F.P(w,d-1.2f,my),e2=F.P(0,d-1.2f,my);quad(a2,b2,c2,e2,F.v3()+UP,roof,SLATE);quad(e,c,c2,e2,UP,hx(0x8d8a90),FLAT);quad(a,e,e2,a2,F.u3()*-1,wall,r.wm);quad(b,c,c2,b2,F.u3(),wall,r.wm);
   for(int i=0;i<nw;i++)dormer(F,w*(i+.5f)/nw,1.25f,m0+.25f,h+.65f,1.5f,m0+1.6f,hx(0xb9b4b0),roof,false,-1);dormer(F,w*.5f,1.6f,d-.3f,h+.6f,1.5f,d-1.6f,hx(0xb9b4b0),roof,false,1);
   chimney(F,0+.35f,d*.5f,h,my+1.7f,.7f,2.4f,4,wall,r.wm);}
  else{f my=h+1.5f;quad(F.P(0,.25f,h+.1f),F.P(w,.25f,h+.1f),F.P(w,d*.5f,my),F.P(0,d*.5f,my),UP,roof,r.rm);quad(F.P(0,d+.2f,h),F.P(w,d+.2f,h),F.P(w,d*.5f,my),F.P(0,d*.5f,my),UP,roof,r.rm);tri(F.P(0,0,h),F.P(0,d,h),F.P(0,d*.5f,my),F.u3()*-1,wall,r.wm,{0,h},{d,h},{d/2,my});tri(F.P(w,0,h),F.P(w,d,h),F.P(w,d*.5f,my),F.u3(),wall,r.wm,{0,h},{d,h},{d/2,my});chimney(F,.4f,d*.42f,h,my+1.9f,.75f,2.2f,4,wall,r.wm);if(CH(.5f))skylight(F.P(w*.5f,d*.72f,h+1.5f*.56f+.02f),F.u3(),norm(V3{F.V.x*-.5f*d,1.5f,F.V.z*-.5f*d}),norm(UP+F.v3()*.3f));}
 }else{ // gable
  f y1=h+rh;f e0=first?-.18f:0,e1=last?w+.18f:w;f sl=rh/(d*.5f);
  slope(F.P(e0,-oh,h-oh*sl+.08f),F.P(e1,-oh,h-oh*sl+.08f),F.P(e1,d*.5f,y1+.08f),F.P(e0,d*.5f,y1+.08f),roof,r.rm);
  slope(F.P(e0,d+oh,h-oh*sl+.08f),F.P(e1,d+oh,h-oh*sl+.08f),F.P(e1,d*.5f,y1+.08f),F.P(e0,d*.5f,y1+.08f),roof,r.rm);
  tri(F.P(0,0,h),F.P(0,d,h),F.P(0,d*.5f,y1),F.u3()*-1,wall,r.wm,{0,h},{d,h},{d/2,y1});tri(F.P(w,0,h),F.P(w,d,h),F.P(w,d*.5f,y1),F.u3(),wall,r.wm,{0,h},{d,h},{d/2,y1});
  box(F,0,w,d*.5f-.14f,d*.5f+.14f,y1,y1+.17f,r.rm==TILE?r.roof*.8f:hx(0x8f7a6c),LINE);
  // party wall upstand
  if(!first&&r.det&4){for(int s=0;s<2;s++){f v0=s?d+.1f:-.1f,v1=d*.5f;V3 a=F.P(-.16f,v0,h+.35f-0.1f*sl),b=F.P(-.16f,v1,y1+.42f),c=F.P(.16f,v1,y1+.42f),e=F.P(.16f,v0,h+.35f-.1f*sl);quad(a,b,c,e,UP,hx(0xbdb2a2),LINE);V3 dn={0,-.45f,0};quad(a,b,b+dn,a+dn,F.u3()*-1,wall,r.wm);quad(e,c,c+dn,e+dn,F.u3(),wall,r.wm);quad(a,e,e+dn,a+dn,F.v3()*(s?1:-1),wall,r.wm);}}
  // chimney on party line (left)
  if(!mir||first||CH(.3f))chimney(F,first?.42f:0.f,d*(CH(.5f)?.36f:.62f),h,y1+R(1.1f,1.6f),.75f,R(1.5f,2.3f),RI(2,4),wall*.98f,r.wm);if(last)chimney(F,w-.42f,d*.4f,h,y1+1.2f,.75f,1.6f,3,wall,r.wm);
  if(r.dorm&&CH(.75f)){f v=d*.14f;dormer(F,w*.5f,1.5f,v,h+v*sl,1.35f,v+1.5f/sl,CH(.5f)?hx(0xd5cbb9):r.roof*.95f,roof,r.det&8,-1);}
  if(CH(.16f)&&w>4.5f){f v=d-.6f;dormer(F,w*.52f,w*.62f,d-d*.12f,h+d*.12f*sl,1.5f,d*.52f,CH(.5f)?hx(0x8b8d95):hx(0xcfc4b0),roof,false,1);(void)v;}
  else for(int s=0;s<2;s++)if(CH(.38f)){f t=R(.3f,.5f);f v=s?d*(1-.5f*t):d*.5f*t;V3 sd=norm(V3{F.V.x*(s?-1:1)*d*.5f,rh,F.V.z*(s?-1:1)*d*.5f});skylight(F.P(w*R(.25f,.6f),v,h+rh*t+.1f),F.u3(),sd,norm(UP*(d*.5f)+F.v3()*(s?rh:-rh)));}
  if(CH(.3f)){V3 q=F.P(w*.7f,d*.5f,y1);cyl(q,q+V3{0,1.7f,0},.035f,.035f,4,IRON,LINE);if(LOD==0)for(int i=0;i<3;i++)cyl(q+V3{0,1.1f+i*.25f,0}-F.u3()*.5f,q+V3{0,1.1f+i*.25f,0}+F.u3()*.5f,.03f,.03f,4,IRON,LINE,false);}
 }
 if(ext&&CH(.62f))rearExt(F,w,d,r,wall,mir);
}
static void gableFront(const Fr&F,f w,const Run&r,V3 wall){OBJ++;f d=r.d,h=r.h,rh=w*.5f*max(r.pitch,1.0f),y1=h+rh;V3 roof=r.roof;box(F,0,w,0,d,0,h,wall,r.wm);
 Face A=mkFace(F.p(0,0),F.U,F.V*-1),B=mkFace(F.p(0,d),F.U,F.V),L=mkFace(F.p(0,0),F.V,F.U*-1),Q=mkFace(F.p(w,0),F.V,F.U);f sl=rh/(w*.5f);
 for(int s=0;s<2;s++){f v=s?d:0;tri(F.P(0,v,h),F.P(w,v,h),F.P(w/2,v,y1),F.v3()*(s?1:-1),wall,r.wm,{0,h},{w,h},{w/2,y1});}
 slope(F.P(-.3f,-.3f,h-.3f*sl+.08f),F.P(-.3f,d+.3f,h-.3f*sl+.08f),F.P(w/2,d+.3f,y1+.08f),F.P(w/2,-.3f,y1+.08f),roof,r.rm);slope(F.P(w+.3f,-.3f,h-.3f*sl+.08f),F.P(w+.3f,d+.3f,h-.3f*sl+.08f),F.P(w/2,d+.3f,y1+.08f),F.P(w/2,-.3f,y1+.08f),roof,r.rm);
 box(F,w/2-.14f,w/2+.14f,-.3f,d+.3f,y1+.02f,y1+.2f,roof*.8f,LINE);
 int nw=max(2,(int)(w/2.6f));for(int k=0;k<r.nf;k++)for(int i=0;i<nw;i++){if(k==0&&i==0){door(A,w*(i+.5f)/nw-.5f,1.0f,2.3f,pick(DOOR),true,r.trim);continue;}window(A,w*(i+.5f)/nw-.6f,r.fl*k+.8f,1.2f,1.6f,0,r.trim);window(B,w*(i+.5f)/nw-.6f,r.fl*k+.8f,1.1f,1.4f,0,r.trim);}
 window(A,w/2-.5f,h+.5f,1.0f,1.3f,1,r.trim);int nd=max(2,(int)(d/3));for(int k=0;k<r.nf;k++)for(int i=0;i<nd;i++)if(CH(.75f)){window(L,d*(i+.5f)/nd-.5f,r.fl*k+.9f,1,1.4f,0,r.trim);window(Q,d*(i+.5f)/nd-.5f,r.fl*k+.9f,1,1.4f,0,r.trim);}
 chimney(F,w*.25f,d*.6f,h,y1+1.1f,1.5f,.8f,3,wall,r.wm);}
static void hipped(const Fr&F,f w,const Run&r,V3 wall){OBJ++;f d=r.d,h=r.h;box(F,0,w,0,d,0,h,wall,r.wm);Face X[4]={mkFace(F.p(0,0),F.U,F.V*-1),mkFace(F.p(0,d),F.U,F.V),mkFace(F.p(0,0),F.V,F.U*-1),mkFace(F.p(w,0),F.V,F.U)};
 f o=.4f,rh=min(w,d)*.5f*r.pitch,y=h+rh,e=h-o*r.pitch*.9f+.05f;f in=min(w,d)*.5f;V3 a=F.P(-o,-o,e),b=F.P(w+o,-o,e),c=F.P(w+o,d+o,e),g=F.P(-o,d+o,e);V3 p,q;if(w>=d){p=F.P(in,d/2,y);q=F.P(w-in+.01f,d/2,y);slope(a,b,q,p,r.roof,r.rm);slope(g,c,q,p,r.roof,r.rm);quad(a,g,p,p+F.v3()*.01f,F.u3()*-1+UP,r.roof,r.rm);quad(b,c,q,q+F.v3()*.01f,F.u3()+UP,r.roof,r.rm);}
 else{p=F.P(w/2,in,y);q=F.P(w/2,d-in+.01f,y);slope(a,g,q,p,r.roof,r.rm);slope(b,c,q,p,r.roof,r.rm);quad(a,b,p,p+F.u3()*.01f,F.v3()*-1+UP,r.roof,r.rm);quad(g,c,q,q+F.u3()*.01f,F.v3()+UP,r.roof,r.rm);}
 for(int s=0;s<4;s++){f l=s<2?w:d;int n=max(2,(int)(l/3));for(int k=0;k<r.nf;k++)for(int i=0;i<n;i++){if(s==0&&k==0&&i==n/2){door(X[s],l*(i+.5f)/n-.5f,1.1f,2.3f,pick(DOOR),true,r.trim);continue;}window(X[s],l*(i+.5f)/n-.6f,r.fl*k+.85f,1.2f,1.5f,0,r.trim);}}
 chimney(F,w*.2f,d*.45f,h,y+.9f,.8f,1.5f,3,wall,r.wm);chimney(F,w*.82f,d*.55f,h,y+.9f,.8f,1.5f,3,wall,r.wm);}
static void roofJunk(const Fr&F,f w,f d,f h,V3 wall,Mat wm){RsKoru _k;V3 mt=hx(0xb4b2b4);
 f sw=R(2.4f,3.4f),sd=R(3,4.2f);f u=R(.6f,max(.7f,w-sw-.8f)),v=R(d*.3f,max(d*.31f,d-sd-.8f));box(F,u,u+sw,v,v+sd,h,h+2.5f,wall*1.02f,wm,hx(0x98949a),FLAT);box(F,u-.12f,u+sw+.12f,v-.12f,v+sd+.12f,h+2.5f,h+2.68f,TRIM*.9f,LINE);Face A=mkFace(F.p(u,v),F.U,F.V*-1);if(A.vis)quad(A.F.P(.5f,-.03f,h),A.F.P(1.4f,-.03f,h),A.F.P(1.4f,-.03f,h+2),A.F.P(.5f,-.03f,h+2),A.F.v3()*-1,hx(0x4f6a66),PLAIN);
 int n=RI(3,6);for(int i=0;i<n;i++){f a=R(.8f,w-2),b=R(.8f,d-1.8f);if(a>u-1.8f&&a<u+sw+.3f&&b>v-1.5f&&b<v+sd+.3f)continue;int k=RI(0,3);if(k==0){box(F,a,a+1.5f,b,b+1,h+.2f,h+1.2f,mt,LINE);box(F,a+.2f,a+1.3f,b+.15f,b+.85f,h+1.2f,h+1.26f,hx(0x5a5963),LINE);}else if(k==1){V3 p=F.P(a,b,h);cyl(p,p+V3{0,1.1f,0},.25f,.25f,8,mt,PLAIN);cyl(p+V3{0,1.1f,0},p+V3{0,1.35f,0},.42f,.1f,8,mt*.9f,PLAIN);}
  else if(k==2){box(F,a,a+1.6f,b,b+1.6f,h,h+.35f,hx(0xcfc8bc),LINE);quad(F.P(a+.15f,b+.15f,h+.4f),F.P(a+1.45f,b+.15f,h+.4f),F.P(a+1.45f,b+1.45f,h+.4f),F.P(a+.15f,b+1.45f,h+.4f),UP,hx(0x93a8b3),GLASS);}
  else{box(F,a,min(w-.4f,a+3.4f),b,b+.45f,h+.3f,h+.7f,mt*.93f,LINE);}}
 if(CH(.4f)){V3 p=F.P(R(1.5f,w-1.5f),R(1.5f,d-1.5f),h);for(int i=0;i<4;i++){V3 o={(i&1)?.8f:-.8f,0,(i&2)?.8f:-.8f};cyl(p+o,p+o+V3{0,1.3f,0},.08f,.08f,4,IRON,LINE);}cyl(p+V3{0,1.3f,0},p+V3{0,3.2f,0},1.2f,1.2f,14,hx(0x9b7350),WOOD);cyl(p+V3{0,3.2f,0},p+V3{0,3.9f,0},1.35f,.05f,14,hx(0x6b6b77),PLAIN);}}
static int APT=0;
static void blockFlats(const Fr&F,f w,f d,int nf,V3 wall,Mat wm,bool shop,int det){OBJ++;int cnt=APT++;V3 lw={0,0,0};{V3 e=wall-lw;if(dot(e,e)<.02f){V3 alt[4]={hx(0xc2a478),hx(0xdfd0b2),hx(0x86604c),hx(0x9db0a4)};wall=alt[cnt&3];wm=(cnt&1)?STUCCO:BRICK;V3 e2=wall-lw;if(dot(e2,e2)<.02f)wall=hx(0xb0705a);}lw=wall;}if(cnt&1)det&=~128;if(cnt%3==0)det^=32;if(cnt%4==1)det|=1;f fl=3.05f,g=shop?3.7f:3.2f,h=g+fl*(nf-1);bool step=det&1;f hm=step?h-fl:h;
 box(F,0,w,0,d,0,hm,wall,wm,hx(0xa19c9b),FLAT);V3 band=det&2?TRIM:mix(wall,TRIM,.5f);
 auto par=[&](f u0,f u1,f v0,f v1,f y,V3 c,Mat m){f t=.28f,ph=.8f;box(F,u0,u1,v0,v0+t,y,y+ph,c,m,band,LINE);box(F,u0,u1,v1-t,v1,y,y+ph,c,m,band,LINE);box(F,u0,u0+t,v0,v1,y,y+ph,c,m,band,LINE);box(F,u1-t,u1,v0,v1,y,y+ph,c,m,band,LINE);};
 par(0,w,0,d,hm,wall,wm);if(det&4)box(F,-.12f,w+.12f,-.12f,d+.12f,hm-.35f,hm-.1f,band,LINE);if(shop||det&8)box(F,-.1f,w+.1f,-.1f,d+.1f,g-.25f,g,band,LINE);
 f iu=1.9f,iv=1.7f;if(step){V3 c2=det&16?hx(0x75777f):hx(0xcfc7ba);box(F,iu,w-iu,iv,d-iv,hm,h,c2,det&16?SLATE:STUCCO,hx(0x9a969a),FLAT);box(F,iu-.25f,w-iu+.25f,iv-.25f,d-iv+.25f,h,h+.22f,TRIM,LINE,hx(0x9a969a),FLAT);
  for(int s=0;s<4;s++){f l=s<2?w-2*iu:d-2*iv;Face X=s==0?mkFace(F.p(iu,iv),F.U,F.V*-1):s==1?mkFace(F.p(iu,d-iv),F.U,F.V):s==2?mkFace(F.p(iu,iv),F.V,F.U*-1):mkFace(F.p(w-iu,iv),F.V,F.U);int n=max(1,(int)(l/3));for(int i=0;i<n;i++)window(X,l*(i+.5f)/n-1.0f,hm+.35f,2.0f,2.1f,2);}
  roofJunk(Fr{F.p(iu,iv),F.U,F.V},w-2*iu,d-2*iv,h+.22f,c2,STUCCO);}
 else roofJunk(F,w,d,h,wall,wm);
 bool wide=det&32;for(int s=0;s<4;s++){f l=s<2?w:d;Face X=s==0?mkFace(F.p(0,0),F.U,F.V*-1):s==1?mkFace(F.p(0,d),F.U,F.V):s==2?mkFace(F.p(0,0),F.V,F.U*-1):mkFace(F.p(w,0),F.V,F.U);if(!X.vis)continue;int n=max(2,(int)roundf(l/(wide?3.6f:2.7f)));f ww=wide?2.0f:1.25f;
  for(int k=0;k<nf-(step?1:0);k++){f y=k?g+fl*(k-1):0;for(int i=0;i<n;i++){f u=l*(i+.5f)/n-ww/2;
    if(k==0&&shop&&s!=1){f uw=l/n-.4f;f u0=l*i/n+.2f;bool em=CH(.35f);quad(X.F.P(u0,-.04f,.45f),X.F.P(u0+uw,-.04f,.45f),X.F.P(u0+uw,-.04f,2.8f),X.F.P(u0,-.04f,2.8f),X.F.v3()*-1,em?hx(0xdcae68):glassC(),em?EMIT:GLASS);box(X.F,u0+uw/2-.05f,u0+uw/2+.05f,-.1f,0,.45f,2.8f,hx(0x3c3b45),LINE);continue;}
    if(k==0&&i==n/2&&s==0){door(X,u,1.3f,2.4f,pick(DOOR),true);continue;}
    window(X,u,y+.8f,ww,1.65f,wide?2:(det&64?1:0));
    if(k>0&&(det&128)&&(i%2==0)){box(X.F,u-.4f,u+ww+.4f,-1.15f,0,y+.05f,y+.22f,TRIM*.95f,LINE);box(X.F,u-.4f,u+ww+.4f,-1.15f,-1.08f,y+.22f,y+1.1f,det&256?hx(0x6f8f92):IRON*1.2f,LINE);box(X.F,u-.4f,u-.33f,-1.15f,0,y+.22f,y+1.1f,IRON*1.2f,LINE);box(X.F,u+ww+.33f,u+ww+.4f,-1.15f,0,y+.22f,y+1.1f,IRON*1.2f,LINE);}}
   if(k>0&&det&512)box(X.F,0,l,-.07f,0,y-.1f,y+.08f,band,LINE);}
  if(shop&&s!=1){V3 sc=pick(SHOP);int k=RI(1,2);for(int i=0;i<k;i++){f u0=l*i/k+.2f,u1=l*(i+1)/k-.2f;sc=pick(SHOP);box(X.F,u0,u1,-.22f,0,2.8f,3.4f,sc,LINE);if(CH(.7f)){V3 ac=pick(AWC);V3 dn={0,-.28f,0};V3 e=X.F.P(u0,-1.5f,2.25f),c=X.F.P(u1,-1.5f,2.25f);quad(X.F.P(u0,-.1f,2.9f),X.F.P(u1,-.1f,2.9f),c,e,UP,ac,AWN);quad(e,c,c+dn,e+dn,X.F.v3()*-1,ac*.92f,AWN);}}}}}
static void smallShop(const Fr&F,f w,f d,int k){OBJ++;static const V3 wc[]={hx(0xe3d6bc),hx(0xb0674e),hx(0xc9d0c6),hx(0xd9c39a),hx(0x9aa9a6)};V3 wall=wc[k%5];Mat wm=k%5==1?BRICK:STUCCO;f h=R(3.7f,4.4f);V3 sc=SHOP[(k*3)%8];
 bool hip=k%3==1;box(F,0,w,0,d,0,h,wall,wm,hx(0xa8a2a0),FLAT);
 if(hip){f rh=min(w,d)*.36f,in=min(w,d)*.5f,o=.5f;V3 a=F.P(-o,-o,h),b=F.P(w+o,-o,h),c=F.P(w+o,d+o,h),g=F.P(-o,d+o,h),p=F.P(in,d/2,h+rh),q=F.P(w-in+.02f,d/2,h+rh);if(w<d){p=F.P(w/2,in,h+rh);q=F.P(w/2,d-in,h+rh);slope(a,g,q,p,TIL[k%3],TILE);slope(b,c,q,p,TIL[k%3],TILE);quad(a,b,p,p+F.u3()*.01f,UP,TIL[k%3],TILE);quad(g,c,q,q+F.u3()*.01f,UP,TIL[k%3],TILE);}else{slope(a,b,q,p,TIL[k%3],TILE);slope(g,c,q,p,TIL[k%3],TILE);quad(a,g,p,p+F.v3()*.01f,UP,TIL[k%3],TILE);quad(b,c,q,q+F.v3()*.01f,UP,TIL[k%3],TILE);}}
 else{f t=.3f;for(int s=0;s<2;s++){box(F,0,w,s?d-t:0,s?d:t,h,h+(s?.6f:1.0f),wall,wm,TRIM,LINE);box(F,s?w-t:0,s?w:t,0,d,h,h+.6f,wall,wm,TRIM,LINE);}box(F,1,2.6f,d*.5f,d*.5f+1.1f,h,h+1.0f,hx(0xb4b2b4),LINE);box(F,w-2.6f,w-1.3f,d*.35f,d*.35f+1.3f,h,h+.3f,hx(0xcfc8bc),LINE,hx(0x93a8b3),GLASS);}
 for(int s=0;s<4;s++){f l=s<2?w:d;Face X=s==0?mkFace(F.p(0,0),F.U,F.V*-1):s==1?mkFace(F.p(0,d),F.U,F.V):s==2?mkFace(F.p(0,0),F.V,F.U*-1):mkFace(F.p(w,0),F.V,F.U);if(!X.vis)continue;
  int n=max(2,(int)(l/2.6f));for(int i=0;i<n;i++){f u0=l*i/n+.25f,uw=l/n-.5f;bool em=CH(.4f);bool dr=i==n/2;box(X.F,u0-.1f,u0+uw+.1f,-.05f,0,dr?.0f:.5f,2.75f,TRIM,LINE);quad(X.F.P(u0,-.07f,dr?.1f:.6f),X.F.P(u0+uw,-.07f,dr?.1f:.6f),X.F.P(u0+uw,-.07f,2.65f),X.F.P(u0,-.07f,2.65f),X.F.v3()*-1,em?hx(0xdcae68):glassC(),em?EMIT:GLASS);}
  box(X.F,.1f,l-.1f,-.25f,0,2.85f,3.5f,sc,LINE);if(s>0)continue;V3 ac=AWC[k%6];V3 dn={0,-.3f,0};V3 e=X.F.P(.25f,-1.9f,2.15f),c=X.F.P(l-.25f,-1.9f,2.15f);quad(X.F.P(.25f,-.1f,2.95f),X.F.P(l-.25f,-.1f,2.95f),c,e,UP,ac,AWN);quad(e,c,c+dn,e+dn,X.F.v3()*-1,ac*.92f,AWN);}}
static void church(const Fr&F){OBJ++;V3 st=hx(0xb9ab95),rf=hx(0x646b7a);f w=11,d=24,h=7.5f,rh=6.2f,y=h+rh;box(F,0,w,0,d,0,h,st,STONE);for(int s=0;s<2;s++)tri(F.P(0,s?d:0,h),F.P(w,s?d:0,h),F.P(w/2,s?d:0,y),F.v3()*(s?1:-1),st,STONE,{0,h},{w,h},{w/2,y});
 slope(F.P(-.4f,-.3f,h-.4f),F.P(-.4f,d+.3f,h-.4f),F.P(w/2,d+.3f,y+.1f),F.P(w/2,-.3f,y+.1f),rf,SLATE);slope(F.P(w+.4f,-.3f,h-.4f),F.P(w+.4f,d+.3f,h-.4f),F.P(w/2,d+.3f,y+.1f),F.P(w/2,-.3f,y+.1f),rf,SLATE);
 Face L=mkFace(F.p(0,0),F.V,F.U*-1),Q=mkFace(F.p(w,0),F.V,F.U),A=mkFace(F.p(0,0),F.U,F.V*-1);for(int s=0;s<2;s++){Face&X=s?Q:L;for(int i=0;i<5;i++){window(X,2+i*4.4f,2.2f,1.5f,3.6f,1,hx(0xd8ccb8));box(X.F,i*4.4f+4.3f,i*4.4f+4.9f,-.8f,0,0,5.6f,st*.97f,STONE,st*1.05f,PLAIN);}}
 // tower
 f tw=6.2f;f u0=w/2-tw/2;Fr G{F.p(u0,-tw+.5f),F.U,F.V};f th=17;box(G,0,tw,0,tw,0,th,st*1.02f,STONE);box(G,-.25f,tw+.25f,-.25f,tw+.25f,th-.5f,th,TRIM*.95f,LINE);box(G,-.2f,tw+.2f,-.2f,tw+.2f,9,9.35f,TRIM*.95f,LINE);
 for(int i=0;i<4;i++){f a=(i&1)?tw-.9f:0,b=(i&2)?tw-.9f:0;frus(G,a,a+.9f,b,b+.9f,th,a+.4f,a+.5f,b+.4f,b+.5f,th+3,st,STONE,st,STONE);}
 frus(G,.7f,tw-.7f,.7f,tw-.7f,th,tw/2-.05f,tw/2+.05f,tw/2-.05f,tw/2+.05f,th+13,rf*.96f,SLATE,rf,SLATE);
 Face X[3]={mkFace(G.p(0,0),G.U,G.V*-1),mkFace(G.p(0,0),G.V,G.U*-1),mkFace(G.p(tw,0),G.V,G.U)};for(auto&x:X){window(x,tw/2-1.5f,11.2f,1.2f,3.4f,1,hx(0xd8ccb8));window(x,tw/2+.3f,11.2f,1.2f,3.4f,1,hx(0xd8ccb8));window(x,tw/2-.5f,5.5f,1,2.2f,1,hx(0xd8ccb8));}door(X[0],tw/2-.9f,1.8f,3,hx(0x6b4630),false,hx(0xd8ccb8));}
// ---------- trees, props
static vector<V3> IV;static vector<array<int,3>> II,IL[3];static int BLB=0;
static void ico(){f t=1.618f;IV={{-1,t,0},{1,t,0},{-1,-t,0},{1,-t,0},{0,-1,t},{0,1,t},{0,-1,-t},{0,1,-t},{t,0,-1},{t,0,1},{-t,0,-1},{-t,0,1}};for(auto&v:IV)v=norm(v);II={{0,11,5},{0,5,1},{0,1,7},{0,7,10},{0,10,11},{1,5,9},{5,11,4},{11,10,2},{10,7,6},{7,1,8},{3,9,4},{3,4,2},{3,2,6},{3,6,8},{3,8,9},{4,9,5},{2,4,11},{6,2,10},{8,6,7},{9,8,1}};IL[0]=II;
 for(int k=0;k<2;k++){vector<array<int,3>> o;for(auto&q:II){int m[3];for(int i=0;i<3;i++){m[i]=IV.size();IV.push_back(norm(IV[q[i]]+IV[q[(i+1)%3]]));}o.push_back({q[0],m[0],m[2]});o.push_back({q[1],m[1],m[0]});o.push_back({q[2],m[2],m[1]});o.push_back({m[0],m[1],m[2]});}II=o;IL[k+1]=II;}}
static void blob(V3 c,V3 r,V3 col,f am=.34f){V3 sd={R(0,50),R(0,50),R(0,50)};int L=min(LOD+YAPRAK,2);if(LOD==2&&(BLB++%2))return;if(LOD==2)r=r*1.16f;vector<V3> q(IV.size());for(size_t i=0;i<IV.size();i++){f k=1+(n3(IV[i]*1.9f+sd)-.5f)*am*1.6f+(n3(IV[i]*5.f+sd)-.5f)*am*1.0f;q[i]=c+IV[i]*r*k;}
 for(auto&t:IL[2-L]){tri(q[t[0]],q[t[1]],q[t[2]],{0,1,0},col,LEAF);Tri&k=T.back();for(int i=0;i<3;i++)k.n[i]=norm(IV[t[i]]*V3{1/r.x,1/r.y,1/r.z});}}
static const V3 GRN[]={hx(0x71804f),hx(0x647b48),hx(0x5b7450),hx(0x7f8850),hx(0x6c8052),hx(0x587060),hx(0x9a9048),hx(0xa88650)};
static void tree(P2 p,f h,int kind=-1){OBJ++;V3 g=GRN[kind>=0?kind:CH(.86f)?RI(0,5):RI(6,7)]*R(.94f,1.06f);V3 b={p.x,0,p.z};f th=h*.38f;cyl(b,b+V3{R(-.2f,.2f),th+h*.15f,R(-.2f,.2f)},h*.032f+.05f,h*.02f+.03f,6,hx(0x6d5546),PLAIN,false);
 f cr=h*.30f;blob(b+V3{0,th+cr*.95f,0},{cr*1.05f,cr*.95f,cr*1.05f},g);int n=RI(5,7);f a0=R(0,6);for(int i=0;i<n;i++){f a=a0+i*6.283f/n+R(-.3f,.3f);f q=cr*R(.6f,.85f);f s=cr*R(.45f,.66f);blob(b+V3{cosf(a)*q,th+cr*R(.45f,1.15f),sinf(a)*q},{s,s*.85f,s},g*R(.95f,1.05f));}
 for(int i=0;i<3;i++){f a=R(0,6.28f);f s=cr*R(.4f,.55f);blob(b+V3{cosf(a)*cr*.35f,th+cr*R(1.45f,1.75f),sinf(a)*cr*.35f},{s,s*.85f,s},g*1.03f);}}
static void bush(P2 p,f r){OBJ++;V3 g=GRN[RI(0,5)];for(int i=0;i<3;i++)blob({p.x+R(-r,r)*.6f,r*.55f,p.z+R(-r,r)*.6f},{r*.8f,r*.7f,r*.8f},g*R(.93f,1.05f));}
static void wheel(const Fr&F,f u,f v,f r,f w){if(LOD==2)return;V3 a=F.P(u,v-w/2,r),b=F.P(u,v+w/2,r);cyl(a,b,r,r,10,hx(0x2f2e37),PLAIN);cyl(a-F.v3()*.01f,b+F.v3()*.01f,r*.52f,r*.52f,8,hx(0xb5b3b8),PLAIN);}
static const V3 CARC[]={hx(0x7d4a44),hx(0x58708a),hx(0x7a8468),hx(0xb9b6b6),hx(0x8f9296),hx(0x3e414d),hx(0xd9d3c6),hx(0x8e3b34),hx(0x3f5f7c),hx(0x4f6f66),hx(0x5b5a66),hx(0xc9a04e),hx(0x72808c),hx(0xe0dacd)};
static void car(P2 p,P2 dir,int kind){OBJ++;Fr F{p,dir,perp(dir)};V3 c=pick(CARC);V3 g=hx(0x3e4757);
 if(kind==1){ // van
  c=CH(.6f)?hx(0xded8cb):pick(CARC);f L=5.2f,w=1.0f;frus(F,-L/2,L/2,-w,w,.4f,-L/2,L/2,-w,w,1.2f,c,PLAIN,c,PLAIN);frus(F,-L/2,L/2-.9f,-w,w,1.2f,-L/2+.08f,L/2-1.7f,-w+.12f,w-.12f,2.3f,c,PLAIN,c*1.03f,PLAIN);
  frus(F,L/2-1.95f,L/2-.86f,-w-.01f,w+.01f,1.25f,L/2-2.05f,L/2-1.6f,-w+.09f,w-.09f,2.12f,g,GLASS,c,PLAIN,false);for(int i=0;i<4;i++)wheel(F,(i&1)?L*.3f:-L*.31f,(i&2)?w-.05f:-w+.05f,.38f,.22f);
  box(F,L/2-.02f,L/2+.05f,-w+.1f,-w+.4f,.75f,1,hx(0xf0e6c8),LINE);box(F,L/2-.02f,L/2+.05f,w-.4f,w-.1f,.75f,1,hx(0xf0e6c8),LINE);return;}
 bool cab=kind==2;if(cab)c=hx(0x32323c);f L=cab?4.5f:R(3.8f,4.6f),w=.9f;bool hatch=CH(.55f)||cab;f k=L/2;
 frus(F,-k+.12f,k-.12f,-w+.08f,w-.08f,.28f,-k,k,-w,w,.55f,c*.93f,PLAIN,c,PLAIN,false);frus(F,-k,k,-w,w,.55f,-k+.1f,k-.18f,-w+.05f,w-.05f,.92f,c,PLAIN,c*1.03f,PLAIN);
 f c0=hatch?-k+.15f:-k+.85f,c1=k-1.15f,r0=hatch?-k+.6f:-k+1.35f,r1=k-1.95f;f rt=cab?1.66f:1.45f;frus(F,c0,c1,-w+.07f,w-.07f,.92f,r0,r1,-w+.24f,w-.24f,rt,g,GLASS,c*1.04f,PLAIN);
 box(F,r0-.03f,r1+.03f,-w+.2f,w-.2f,rt,rt+.07f,c*1.04f,PLAIN);for(int s=0;s<2;s++){f v=s?w-.07f:-w+.07f,v2=s?w-.23f:-w+.23f;f um=(c0+c1)/2;quad(F.P(um-.06f,v+(s?.02f:-.02f),.92f),F.P(um+.06f,v+(s?.02f:-.02f),.92f),F.P(um+.03f,v2+(s?.02f:-.02f),rt),F.P(um-.09f,v2+(s?.02f:-.02f),rt),F.v3()*(s?1:-1),c,PLAIN);
  box(F,k-.14f,k-.02f,s?w-.42f:-w+.1f,s?w-.1f:-w+.42f,.62f,.82f,hx(0xf0e6c8),LINE);box(F,-k-.01f,-k+.1f,s?w-.4f:-w+.1f,s?w-.1f:-w+.4f,.64f,.84f,hx(0xb23c34),LINE);}
 if(cab)box(F,-.25f,.1f,-.35f,.35f,rt+.07f,rt+.28f,hx(0xe0a640),LINE);
 for(int i=0;i<4;i++)wheel(F,(i&1)?k-.85f:-k+.8f,(i&2)?w-.06f:-w+.06f,.33f,.2f);}
static void bus(P2 p,P2 dir){OBJ++;Fr F{p,dir,perp(dir)};V3 c=hx(0xa93a30);f k=5.2f,w=1.27f;box(F,-k,k,-w,w,.35f,4.1f,c,PLAIN);frus(F,-k,k,-w,w,4.1f,-k+.35f,k-.35f,-w+.25f,w-.25f,4.38f,c,PLAIN,hx(0xd9cfc0),PLAIN);V3 g=hx(0x465062);
 for(int s=0;s<2;s++)for(int j=0;j<2;j++){for(int i=0;i<7;i++){f u=-k+.35f+i*1.42f;f v=s?w+.02f:-w-.02f;f y=j?2.75f:1.15f;quad(F.P(u,v,y),F.P(u+1.22f,v,y),F.P(u+1.22f,v,y+.95f),F.P(u,v,y+.95f),F.v3()*(s?1:-1),g,GLASS);}}
 for(int s=0;s<2;s++)for(int j=0;j<2;j++){f u=s?k+.02f:-k-.02f;f y=j?2.75f:1.1f;quad(F.P(u,-w+.15f,y),F.P(u,w-.15f,y),F.P(u,w-.15f,y+1),F.P(u,-w+.15f,y+1),F.u3()*(s?1:-1),g,GLASS);}
 for(int i=0;i<4;i++)wheel(F,(i&1)?k-1.8f:-k+2,(i&2)?w-.06f:-w+.06f,.5f,.25f);}
static void scooter(P2 p,P2 dir,bool bike,V3 bc){OBJ++;f s=1.95f;Fr F{p,dir*s,perp(dir)*s};auto Y=[&](f y){return y*s;};V3 yel=hx(0xe9b22c),dk=hx(0x2f2e37);
 auto wh=[&](f u,f r){V3 a=F.P(u,-.07f,Y(r)),b=F.P(u,.07f,Y(r));cyl(a,b,r*s,r*s,12,dk,PLAIN);cyl(a-F.v3()*.02f,b+F.v3()*.02f,r*s*.6f,r*s*.6f,10,hx(0xc6c2be),PLAIN);};
 if(bike){wh(-.55f,.36f);wh(.58f,.36f);auto L=[&](f a,f y,f b,f y2,f r,V3 c){cyl(F.P(a,0,Y(y)),F.P(b,0,Y(y2)),r*s,r*s,6,c,PLAIN);};L(-.55f,.36f,-.15f,.8f,.045f,bc);L(-.15f,.8f,.42f,.86f,.05f,bc);L(-.05f,.35f,.42f,.84f,.05f,bc);L(-.55f,.36f,-.05f,.35f,.04f,bc);L(.42f,.95f,.58f,.36f,.045f,bc);L(-.05f,.35f,-.2f,.98f,.04f,dk);cyl(F.P(.42f,-.3f,Y(1.02f)),F.P(.42f,.3f,Y(1.02f)),.05f*s,.05f*s,6,dk,PLAIN);box(F,-.35f,-.05f,-.1f,.1f,Y(.96f),Y(1.05f),dk);
  box(F,-.98f,-.42f,-.3f,.3f,Y(.82f),Y(1.36f),yel,LINE);box(F,-1.0f,-.4f,-.32f,.32f,Y(1.36f),Y(1.43f),hx(0xf2cb58),LINE);return;}
 wh(-.6f,.26f);wh(.62f,.26f);frus(F,-.95f,.0f,-.2f,.2f,Y(.38f),-.9f,-.08f,-.17f,.17f,Y(.75f),bc,PLAIN,dk,PLAIN);box(F,-.75f,-.05f,-.16f,.16f,Y(.75f),Y(.86f),dk);box(F,-.05f,.42f,-.2f,.2f,Y(.28f),Y(.37f),bc*.9f);
 frus(F,.36f,.5f,-.24f,.24f,Y(.3f),.26f,.36f,-.2f,.2f,Y(1.02f),bc,PLAIN,bc,PLAIN);box(F,.4f,.85f,-.12f,.12f,Y(.5f),Y(.58f),bc);cyl(F.P(.3f,-.38f,Y(1.1f)),F.P(.3f,.38f,Y(1.1f)),.05f*s,.05f*s,6,dk,PLAIN);box(F,.32f,.46f,-.12f,.12f,Y(.98f),Y(1.2f),bc*1.05f);
 box(F,-1.12f,-.46f,-.35f,.35f,Y(.88f),Y(1.5f),yel,LINE);box(F,-1.15f,-.43f,-.38f,.38f,Y(1.5f),Y(1.59f),hx(0xf2cb58),LINE);}
static void lamp(P2 p,P2 to){OBJ++;NS=true;V3 a={p.x,0,p.z};cyl(a,a+V3{0,5.6f,0},.09f,.06f,5,IRON,LINE,false);V3 b=a+V3{0,5.6f,0},c=b+V3{to.x*1.1f,.15f,to.z*1.1f};cyl(b,c,.05f,.05f,4,IRON,LINE,false);Fr F{{c.x,c.z},to,perp(to)};box(F,-.35f,.35f,-.16f,.16f,5.62f,5.8f,hx(0xd8d0bd),LINE);NS=false;}
static void boat(P2 p,P2 d,V3 c,int k){OBJ++;Fr F{p,d,perp(d)};f y=-2.9f,L=6.5f,w=1.25f;V3 b=F.P(L+2.2f,0,y+1.1f);(void)b;frus(F,-L,L,-w*.85f,w*.85f,y-.2f,-L-.2f,L+.3f,-w,w,y+.9f,c*.6f,PLAIN,hx(0xa98a66),WOOD);
 for(int s=0;s<2;s++){f e=s?1:-1;V3 a0=F.P(e*(L+.25f),-w,y+.9f),a1=F.P(e*(L+.25f),w,y+.9f),t=F.P(e*(L+2),0,y+1.1f),lo=F.P(e*(L+1.2f),0,y-.2f);tri(a0,a1,t,UP,hx(0xa98a66),WOOD);quad(a0,t,lo,F.P(e*L,-w*.85f,y-.2f),F.v3()*-1,c*.6f,PLAIN);quad(a1,t,lo,F.P(e*L,w*.85f,y-.2f),F.v3(),c*.6f,PLAIN);}
 f c0=k?-L+2.5f:-L+1,c1=k?1:L-2;box(F,c0,c1,-w+.25f,w-.25f,y+.9f,y+2.1f,c,PLAIN);box(F,c0-.15f,c1+.15f,-w+.12f,w-.12f,y+2.1f,y+2.25f,hx(0xd8cdb8),LINE);for(int s=0;s<2;s++)for(f u=c0+.6f;u<c1-1;u+=1.7f){f v=s?w-.23f:-w+.23f;quad(F.P(u,v,y+1.25f),F.P(u+.9f,v,y+1.25f),F.P(u+.9f,v,y+1.8f),F.P(u,v,y+1.8f),F.v3()*(s?1:-1),hx(0x4a5564),GLASS);}}
static Run mkRun(int st){Run r;r.st=st;r.det=RI(0,15);r.trim=CH(.8f)?TRIM:hx(0xd2c4a8);r.fl=R(2.95f,3.2f);r.nf=2;r.d=R(8.2f,9.8f);r.pitch=R(.72f,.95f);r.bay=false;r.mans=false;r.dorm=CH(.35f);r.wm=BRICK;r.rm=CH(.76f)?SLATE:TILE;r.roof=r.rm==SLATE?pick(SLT):pick(TIL);
 int k=RI(0,9);r.wall=k<5?pick(REDB):k<8?pick(YELB):pick(BRNB);if(st==0){r.nf=CH(.35f)?3:2;r.bay=CH(.55f);}if(st==1){r.nf=RI(3,4);r.fl=R(3.1f,3.3f);r.wall=pick(CRM);r.wm=STUCCO;r.mans=CH(.5f);r.d=R(9,10.5f);r.rm=SLATE;r.roof=pick(SLT);if(CH(.3f)){r.wall=pick(YELB);r.wm=BRICK;}}
 if(st==3){r.nf=RI(2,3);r.fl=3.2f;r.d=R(8.5f,10.5f);if(CH(.35f)){r.wall=pick(CRM);r.wm=STUCCO;}}r.h=r.nf*r.fl+(st==3?.4f:.15f);return r;}
