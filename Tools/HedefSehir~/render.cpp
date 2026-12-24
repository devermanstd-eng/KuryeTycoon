#include "core.h"
#include <cstdlib>
#include "ground.h"
static const int W=1920,H=1080,S=3;static const int SW=W*S,SH=H*S;
#ifdef HLSL
#include "hlsl_sahte.h"
namespace hl{
#include "hedeftoon_cpp.inc"
#include "hedefdetay_cpp.inc"
}
#endif
extern f PITCH,DIST,FOVS;
static V3 cam,fw,rt={1,0,0},up;static f FL;
static V3 SUN;
static vector<f> zb;static vector<int> ib;
static const int LM=9000;static vector<f> sm;static V3 lx,ly;static f LS=26.f;/*texel per m*/
static const int HM=1500;static vector<f> hm;static const f HR=.25f;
template<class Pf>void rast(vector<f>&Z,vector<int>*I,int w,int h,Pf proj,bool persp){
#pragma omp parallel num_threads(4)
 {int n=omp_get_num_threads(),k=omp_get_thread_num();
 // interleave 16-row bands
 for(size_t ti=0;ti<T.size();ti++){Tri&t=T[ti];V3 a=proj(t.p[0]),b=proj(t.p[1]),c=proj(t.p[2]);if(persp&&(a.z<=0||b.z<=0||c.z<=0))continue;
  f mnx=min({a.x,b.x,c.x}),mxx=max({a.x,b.x,c.x}),mny=min({a.y,b.y,c.y}),mxy=max({a.y,b.y,c.y});
  int x0=max(0,(int)ceilf(mnx-.5f)),x1=min(w-1,(int)floorf(mxx-.5f)),y0=max(0,(int)ceilf(mny-.5f)),y1=min(h-1,(int)floorf(mxy-.5f));if(x0>x1||y0>y1)continue;
  double ar=((double)b.x-a.x)*((double)c.y-a.y)-((double)b.y-a.y)*((double)c.x-a.x);if(fabs(ar)<1e-9)continue;double ia=1/ar;
  for(int y=y0;y<=y1;y++){if((y>>4)%n!=k)continue;double py=y+.5;
   for(int x=x0;x<=x1;x++){double px=x+.5;double w0=((b.x-px)*(c.y-py)-(b.y-py)*(c.x-px))*ia,w1=((c.x-px)*(a.y-py)-(c.y-py)*(a.x-px))*ia,w2=1-w0-w1;
    if(w0<-1e-7||w1<-1e-7||w2<-1e-7)continue;f z=w0*a.z+w1*b.z+w2*c.z; // larger = nearer
    size_t q=(size_t)y*w+x;if(z<=Z[q])continue;
    if(!persp&&t.ns)continue;if(t.m==GROUND){if(!persp)continue;/*shadow/height: ground never casts*/
      f ww=1/z;V3 p=cam+(fw+rt*((px-w*.5)/FL)+up*(-(py-h*.5)/FL))*ww;if(inWater({p.x,p.z}))continue;}
    Z[q]=z;if(I)(*I)[q]=ti;}}}}}
static inline V3 ray(f x,f y){return fw+rt*((x-SW*.5f)/FL)+up*(-(y-SH*.5f)/FL);}
static inline f shadowAt(V3 p,f bias){f x=dot(p,lx)*LS+LM/2,y=dot(p,ly)*LS+LM/2;int X=x,Y=y;if(X<0||Y<0||X>=LM||Y>=LM)return 1;return dot(p,SUN)+bias>=sm[(size_t)Y*LM+X]?1.f:0.f;}
static inline f hAt(f x,f z){int X=x/HR+HM/2,Y=z/HR+HM/2;if(X<0||Y<0||X>=HM||Y>=HM)return 0;return hm[(size_t)Y*HM+X];}
// gölge haritası çadır süzgeciyle (oyunda URP'nin 5 x 5 yumuşak gölgesi): tek örnek testere dişi bırakıyordu. nl: güneş açısı (eğik yüzde pay büyür)
static float yumGolge(V3 p,f nl,bool yaprak){nl=min(1.f,max(.12f,nl));f x=dot(p,lx)*LS+LM/2,y=dot(p,ly)*LS+LM/2,d=dot(p,SUN)+(yaprak?.55f:.04f+3/LS*sqrtf(1-nl*nl)/nl),l=0,W=0;int I=floorf(x),J=floorf(y);if(I<4||J<4||I>=LM-4||J>=LM-4)return 1;for(int j=J-3;j<=J+3;j++)for(int i=I-3;i<=I+3;i++){f w=max(0.f,3-fabsf(i+.5f-x))*max(0.f,3-fabsf(j+.5f-y));W+=w;if(d>=sm[(size_t)j*LM+i])l+=w;}return l/W;}
static V3 shade(int x,int y){size_t q=(size_t)y*SW+x;int id=ib[q];if(id<0)return hx(0x6a6478);Tri&t=T[id];f w=1/zb[q];V3 p=cam+ray(x+.5f,y+.5f)*w;
 // bary
 V3 e0=t.p[1]-t.p[0],e1=t.p[2]-t.p[0],e2=p-t.p[0];f d00=dot(e0,e0),d01=dot(e0,e1),d11=dot(e1,e1),d20=dot(e2,e0),d21=dot(e2,e1),dn=d00*d11-d01*d01;f b1=0,b2=0;if(fabsf(dn)>1e-12){b1=(d11*d20-d01*d21)/dn;b2=(d00*d21-d01*d20)/dn;}f b0=1-b1-b2;
 V3 n=norm(t.n[0]*b0+t.n[1]*b1+t.n[2]*b2);f u=t.uv[0][0]*b0+t.uv[1][0]*b1+t.uv[2][0]*b2,v=t.uv[0][1]*b0+t.uv[1][1]*b1+t.uv[2][1]*b2;
#ifdef HLSL
 {hl::float3 P(p.x,p.y,p.z);float dy=0;int m=t.m,sdd=(m==PLAIN||m==LINE)?0:t.o%251;hl::float3 C(t.c.x,t.c.y,t.c.z);C=hl::HS_Boya(m,C,P,hl::float2(u,v),sdd,w/FL*S*1.f,dy);hl::float2 tr=hl::HS_Titre(P);V3 ky=lx*tr.x+ly*tr.y;ky=ky-n*dot(ky,n);f li=yumGolge(p+n*(m==LEAF?.25f:.07f)+ky,dot(n,SUN),m==LEAF);
  f oc=0;V3 o=p+n*.6f;for(int i=0;i<8;i++){f a=i*.785f,r=i&1?1.2f:3.f;oc+=clampf((hAt(o.x+cosf(a)*r,o.z+sinf(a)*r)-p.y)/r,0,1.f)/8;}hl::float3 k=hl::HS_TonYakin(m,dot(n,SUN)+dy,li,oc*.62f,P,n.y,w/FL*S);C=C*k;return{C.x,C.y,C.z};}
#endif
 V3 c=t.c;int sd=t.o;f nudge=0;f sh=0;/*painted extra*/
 f blot=fb2((p.x+p.y*.7f)*.35f+sd*3.1f,(p.z+p.y*.9f)*.35f);
 switch(t.m){
 case BRICK:{int r=floorf(v/.24f);f uu=u/.52f+(r&1)*.5f;int k=floorf(uu);f h=h2(k,r,sd);f m=1;if(h<.16f)m=.87f;else if(h>.88f)m=1.10f;f fy=v/.24f-r;if(fy<.2f)m*=.95f;c=c*m;
   f st=fb2(u*.5f+sd,v*.22f);if(st>.6f)c=c*V3{.93f,.92f,.95f};if(v<.7f)c=c*.9f;break;}
 case STUCCO:{f st=n2(u*1.3f+sd*5,v*.25f)*.6f+n2(u*4+sd,v*.6f)*.4f;if(st>.66f)c=c*V3{.94f,.93f,.94f};if(v<.5f+.3f*n2(u,3,sd))c=c*V3{.88f,.87f,.9f};break;}
 case SLATE:case TILE:{f rh=t.m==SLATE?.42f:.36f;int r=floorf(v/rh);f uu=u/.5f+(r&1)*.5f+h2(r,1)*.2f;int k=floorf(uu);f h=h2(k,r,sd);f m=h<.2f?.9f:h>.86f?1.12f:1;f fy=v/rh-r;if(fy<.22f)m*=.86f;c=c*m;
   f st=fb2(u*.45f+sd*2,v*.3f,5);if(st>.6f)c=mix(c,V3{.45f,.47f,.38f},.22f);if(st<.33f)c=c*1.07f;break;}
 case FLAT:{f st=fb2(u*.4f+sd,v*.4f,3);if(st>.58f)c=c*V3{.9f,.89f,.92f};if(st<.36f)c=c*1.05f;f a=fmodf(u+100,3.1f);if(a<.07f)c=c*.88f;break;}
 case GRASS:{f st=fb2(p.x*.4f,p.z*.4f,9);if(st>.56f)c=c*V3{.9f,.93f,.95f};else if(st<.38f)c=c*V3{1.09f,1.06f,.96f};if(h2(floorf(p.x*5),floorf(p.z*3.5f))>.95f)c=c*.88f;break;}
 case PAVE:{int r=floorf(v/.8f);int k=floorf(u/.8f+(r&1)*.5f);c=c*(h2(k,r,sd)<.2f?.94f:1.f);if(v/.8f-r<.1f)c=c*.92f;break;}
 case STONE:{int r=floorf(v/.5f);f uu=u/1.1f+(r&1)*.5f;int k=floorf(uu);c=c*(.94f+.1f*h2(k,r,sd));if(v/.5f-r<.14f||uu-k<.06f)c=c*.86f;if(p.y<-2.2f+.3f*n2(u,0))c=c*V3{.7f,.76f,.72f};break;}
 case WOOD:{int k=floorf(u/.22f);c=c*(.92f+.14f*h2(k,0,sd));break;}
 case AWN:{if(((int)floorf(u/.42f))&1)c=mix(c,hx(0xefe6d2),.88f);break;}
 case LEAF:{nudge=(n3(p*1.5f)-.5f)*.75f+(n3(p*3.7f)-.5f)*.55f;f g=n3(p*.8f+V3{(f)(sd%97),0,0});c=c*(g>.62f?V3{1.07f,1.05f,.92f}:g<.36f?V3{.92f,.95f,1.f}:V3{1,1,1});break;}
 case WATER:{f a=p.x*.75f+p.z*.66f,b=-p.x*.66f+p.z*.75f;f r=n2(a*.35f+n2(a*.1f,b*.2f)*3,b*1.5f,4)*.6f+n2(a*.8f,b*3.1f,8)*.4f;if(r>.66f)c=c*V3{1.18f,1.15f,1.12f};else if(r<.35f)c=c*V3{.88f,.9f,.94f};f z=fb2(p.x*.06f,p.z*.06f);if(z>.52f)c=c*V3{.94f,.95f,.97f};break;}
 case ASFALT:{f s=fb2(p.x*.11f,p.z*.11f,17);if(s>.57f)c=c*.93f;else if(s<.38f)c=c*1.06f;int gx=floorf(p.x/7),gz=floorf(p.z/9);if(h2(gx,gz,8)>.86f){f a=p.x-gx*7,b=p.z-gz*9;f th=h2(gx,gz,9)*.8f;f qx=(a-3.5f)*cosf(th)+(b-4.5f)*sinf(th),qz=(b-4.5f)*cosf(th)-(a-3.5f)*sinf(th);if(fabsf(qx)<1.3f&&fabsf(qz)<2.2f)c=c*.87f;}break;}
 case KALDIRIM:{f a=p.x*.9f,b=p.z*.9f;int r=floorf(b),k=floorf(a+(r&1)*.5f);c=c*(.95f+.09f*h2(k,r,5));if(b-r<.09f)c=c*.92f;if(fb2(p.x*.5f,p.z*.5f,31)>.6f)c=c*V3{.94f,.93f,.95f};break;}
 case PARKET:if(fb2(p.x*.7f,p.z*.7f,12)>.57f)c=c*.95f;break;
 case LAMBA:break;
 default:break;}
 c=c*(.965f+.07f*blot);
 // light
 f ndl=dot(n,SUN);f wob=(n2(p.x*.9f+p.y,p.z*.9f-p.y)-.5f)*.34f+(n2(p.x*2.6f+p.y*2,p.z*2.6f,2)-.5f)*.18f;f wob2=(n2(p.x*.8f+40,p.z*.8f+p.y,3)-.5f)*.4f;
 if(t.m==LINE||t.m==GLASS)wob*=.5f;
 V3 wd=lx*wob+ly*wob2;wd=wd-n*dot(wd,n);V3 ps=p+n*(t.m==LEAF?.25f:.07f)+wd;f lit=shadowAt(ps,t.m==LEAF?.55f:.10f);
 ndl+=nudge*(t.m==LEAF?1:0);int tone;/*0 lit 1 mid 2 shadow 3 deep*/
 f e=(n2(p.x*1.1f,p.z*1.1f+p.y,6)-.5f)*.05f;
 if(t.m==LEAF)tone=ndl>.52f&&lit>0?0:ndl>.10f?(lit>0?1:2):2+(ndl<-.35f);
 else {if(lit<.5f||ndl<.02f)tone=2;else tone=ndl<.33f+e?1:0;}
 f occ=0;if(tone==2&&t.m!=LEAF){V3 o=p+n*.6f;static const f rr[3]={1.3f,2.8f,5.2f};for(int i=0;i<12;i++){f a=i*2.094f+(i/3)*.55f;f r=rr[i%3];r=rr[(i+i/3)%3];f hh=hAt(o.x+cosf(a)*r,o.z+sinf(a)*r)-p.y;occ+=clampf(hh/r,0,1.6f);}occ/=12;occ+=(n2(p.x*.5f,p.z*.5f+p.y*.5f,11)-.5f)*.22f;if(occ>.80f)tone=3;}
 static const V3 TN[4]={{1.13f,1.075f,.95f},{.885f,.815f,.825f},{.615f,.565f,.69f},{.505f,.46f,.595f}};
 V3 k=TN[tone];
 if(t.m==GLASS)k=mix(k,V3{.95f,.93f,.95f},.45f);
 if(t.m==EMIT)k=V3{1,1,1};
 c=c*k;
 // very broad cloud shade, hard-ish edge
 {f sx=(x-SW*.5f)/(SW*.5f),sy=(y-SH*.5f)/(SH*.5f);f r=sx*sx*.62f+sy*sy*.52f+(fb2(p.x*.022f+5,p.z*.022f+9,21)-.5f)*1.15f+(n2(p.x*.4f,p.z*.4f,22)-.5f)*.03f;
  f a=sstep(.80f,.83f,r);if(tone<2)c=mix(c,c*V3{.80f,.755f,.86f},a);else c=mix(c,c*V3{.93f,.91f,.95f},a);}
 // outline
 f ol=0;static const int dx[4]={2,0,-1,0},dy[4]={0,2,0,-1};for(int i=0;i<4;i++){int X=x+dx[i],Y=y+dy[i];if(X<0||Y<0||X>=SW||Y>=SH)continue;size_t Q=(size_t)Y*SW+X;int j=ib[Q];if(j<0||j==id)continue;Tri&s=T[j];
   if(t.m==LEAF&&s.m==LEAF){f dz=fabsf(1/zb[Q]-w);if(dz>1.6f)ol=max(ol,.22f);continue;}
   V3 pq=cam+ray(X+.5f,Y+.5f)*(1/zb[Q]);f pd=max(fabsf(dot(n,pq-p)),0.f);f pd2=fabsf(dot(s.n[0],pq-p));f g=min(pd,pd2);
   if(g>.45f)ol=max(ol,.50f);else if(g>.16f)ol=max(ol,.3f);else if(dot(n,s.n[0])<.75f&&t.o==s.o&&t.m!=LEAF)ol=max(ol,.13f);}
 if(ol>0)c=mix(c,c*V3{.32f,.28f,.42f},ol);
 return c;}
void prepass(){
 if(getenv("PI"))PITCH=atof(getenv("PI"));f P=PITCH*M_PI/180;fw={0,-sinf(P),cosf(P)};up={0,cosf(P),sinf(P)};if(getenv("DI"))DIST=atof(getenv("DI"));cam=fw*-DIST+V3{(f)(getenv("TX")?atof(getenv("TX")):0),0,(f)(getenv("TZ")?atof(getenv("TZ")):0)};FL=SH*.5f/tanf(FOVS*.5f*M_PI/180);
 LS=DIST<60?80.f:26.f;/*yakın önizlemede sık göz*/SUN=norm({-.80f,.74f,-.33f});lx=norm(cross(UP,SUN));ly=cross(SUN,lx);
 zb.assign((size_t)SW*SH,0);ib.assign((size_t)SW*SH,-1);sm.assign((size_t)LM*LM,-1e9);hm.assign(HM*HM,0);
 rast(zb,&ib,SW,SH,[&](V3 p){V3 d=p-cam;f w=dot(d,fw);return V3{SW*.5f+dot(d,rt)/w*FL,SH*.5f-dot(d,up)/w*FL,1/w};},true);
 rast(sm,nullptr,LM,LM,[&](V3 p){return V3{dot(p,lx)*LS+LM/2,dot(p,ly)*LS+LM/2,dot(p,SUN)};},false);
 rast(hm,nullptr,HM,HM,[&](V3 p){return V3{p.x/HR+HM/2,p.z/HR+HM/2,p.y};},false);
}
#ifdef HLSL
// Oyundaki gibi: piksel başına üçgen başına bir boyama (MSAA), gerçek yakın plan katmanı, tam ekranda kontur + temas gölgesi + pah (HedefCizgi.shader).
// SADE=1: katman, temas gölgesi ve MSAA kapalı, eski siyah ortam gölgesinin benzetimi (önce / sonra karşılaştırması).
static vector<f> dz1;static thread_local int px0,py0;
static float hl::hdDerin(float x,float y){int X=min(max(px0+(int)x,0),W-1),Y=min(max(py0+(int)y,0),H-1);return dz1[(size_t)Y*W+X];}
static V3 oyunBoya(int id,f x,f y,bool cok){Tri&t=T[id];V3 r=ray(x,y),e0=t.p[1]-t.p[0],e1=t.p[2]-t.p[0],fn=cross(e0,e1);f w=dot(t.p[0]-cam,fn)/dot(r,fn);V3 p=cam+r*w,e2=p-t.p[0];
 f d00=dot(e0,e0),d01=dot(e0,e1),d11=dot(e1,e1),d20=dot(e2,e0),d21=dot(e2,e1),dn=d00*d11-d01*d01;f b1=0,b2=0;if(fabsf(dn)>1e-12){b1=(d11*d20-d01*d21)/dn;b2=(d00*d21-d01*d20)/dn;}f b0=1-b1-b2;
 V3 n=norm(t.n[0]*b0+t.n[1]*b1+t.n[2]*b2),v=norm(cam-p);f u=t.uv[0][0]*b0+t.uv[1][0]*b1+t.uv[2][0]*b2,q=t.uv[0][1]*b0+t.uv[1][1]*b1+t.uv[2][1]*b2;int m=t.m,sd=(m==PLAIN||m==LINE)?0:t.o%251;
 f mpp=w/FL*S*.7f*min(4.f,1/max(.05f,fabsf(dot(norm(fn),v))));hl::float3 P(p.x,p.y,p.z),C(t.c.x,t.c.y,t.c.z),N(n.x,n.y,n.z),G(v.x,v.y,v.z),gok(.62f,.74f,.90f),ufuk(.80f,.83f,.86f);float dy=0,isik=1;
 C=hl::HD_Yuzey(m,C,P,N,hl::float2(u,q),sd,mpp,dy);if(m==GLASS)C=hl::HD_Cam(C,P,t.cy?hl::float2(u,q):hl::float2(0,0),t.o%251,N,G,mpp,gok,ufuk,isik);else C=hl::HD_Parla(m,C,N,G,mpp,gok);
 hl::float2 tr=hl::HS_Titre(P);V3 ky=(lx*tr.x+ly*tr.y)*(1-.65f*hl::HD_Pay(mpp));ky=ky-n*dot(ky,n);f li=yumGolge(p+n*(m==LEAF?.25f:.07f)+ky,dot(n,SUN),m==LEAF);C=C*hl::HS_TonYakin(m,dot(n,SUN)+dy,li,0,P,n.y,mpp);return{C.x,C.y,C.z};}
static void oyunCiz(const char*out){bool sade=getenv("SADE");hl::_HD_Ayrinti=sade?0:1;prepass();vector<V3> im(W*H);dz1.resize((size_t)W*H);
#pragma omp parallel for schedule(dynamic,8) num_threads(4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int id[S*S],n=0;f sx[S*S],sy[S*S];int say[S*S];for(int j=0;j<S;j++)for(int i=0;i<S;i++){if(sade&&(i!=S/2||j!=S/2))continue;int d=ib[(size_t)(y*S+j)*SW+x*S+i],k=0;while(k<n&&id[k]!=d)k++;if(k==n){id[n]=d;sx[n]=sy[n]=0;say[n++]=0;}sx[k]+=x*S+i+.5f;sy[k]+=y*S+j+.5f;say[k]++;}
  V3 a={0,0,0};int top=0;for(int k=0;k<n;k++){a=a+(id[k]<0?hx(0x6a6478):oyunBoya(id[k],sx[k]/say[k],sy[k]/say[k],n>1))*(f)say[k];top+=say[k];}im[y*W+x]=a*(1.f/top);f z=zb[(size_t)(y*S+S/2)*SW+x*S+S/2];dz1[(size_t)y*W+x]=z>0?1/z:900.f;}
 vector<uint8_t> o(W*H*3);
#pragma omp parallel for schedule(dynamic,8) num_threads(4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){px0=x;py0=y;f c=hl::hdDerin(0,0),l=hl::hdDerin(-1,0),r=hl::hdDerin(1,0),b=hl::hdDerin(0,1),u=hl::hdDerin(0,-1),mpp=c/FL*S;V3 s=im[y*W+x];
  auto bos=[&](f p,f q){return(1/c-.5f/p-.5f/q)*c*c;};f g=max(bos(r,l),bos(u,b));
  if(sade){f ic=1/c,gx=fabsf(1/r-ic)<fabsf(ic-1/l)?1/r-ic:ic-1/l,gy=fabsf(1/b-ic)<fabsf(ic-1/u)?1/b-ic:ic-1/u,ao=0,R=1.26f/mpp,a0=h2(x,y,5)*6.28f;for(int k=0;k<8;k++){f w=a0+k*2.4f,rr=sqrtf((k+h2(x,y,k+9))/8)*R;f ox=floorf(cosf(w)*rr),oy=floorf(sinf(w)*rr),ip=ic+gx*ox+gy*oy;if(ip<ic*.3f)continue;f h=1/ip-hl::hdDerin(ox,oy);if(h>.04f&&h<2.5f)ao+=h/(h+rr*mpp*.5f);}s=s*(1-min(1.f,ao/8*1.5f)*.92f);
   f ol=g>.40f?.5f:g>.12f?.3f:0;ol*=hl::saturate((.60f-mpp)/.35f);s=mix(s,s*V3{.32f,.28f,.42f},ol);}
  else{hl::float2 k=hl::HD_Temas(c,l,r,b,u,mpp);hl::float3 q=hl::HD_TemasRenk(hl::float3(s.x,s.y,s.z),k);s={q.x,q.y,q.z};f ol=hl::HD_Kontur(g,mpp)*hl::saturate((.60f-mpp)/.35f);s=mix(s,s*V3{.32f,.28f,.42f},ol);}
  f v[3]={s.x,s.y,s.z};for(int k=0;k<3;k++)o[(y*W+x)*3+k]=clampf(v[k]*255+.5f,0,255);}
 FILE*fp=fopen(out,"wb");fprintf(fp,"P6 %d %d 255\n",W,H);fwrite(o.data(),1,o.size(),fp);fclose(fp);}
#endif
void renderAll(const char*out){
#ifdef HLSL
 if(!getenv("ESKI")){oyunCiz(out);return;}
#endif
 prepass();
 vector<uint8_t> im(W*H*3);
#pragma omp parallel for schedule(dynamic,8) num_threads(4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){V3 a={0,0,0};for(int j=0;j<S;j++)for(int i=0;i<S;i++)a=a+shade(x*S+i,y*S+j);a=a*(1.f/(S*S));
  f g=1+(h2(x,y,77)-.5f)*.035f+(h2(x/2,y/2,78)-.5f)*.018f;a=a*g;
  // lift blacks to indigo, haze to the back
  f hz=clampf((.42f-(f)y/H)/.42f,0,1)*.13f;a=mix(a,hx(0xb9a9a6),hz);
  f v[3]={a.x,a.y,a.z};for(int k=0;k<3;k++)im[(y*W+x)*3+k]=clampf(v[k]*255+.5f,0,255);}
 FILE*fp=fopen(out,"wb");fprintf(fp,"P6 %d %d 255\n",W,H);fwrite(im.data(),1,im.size(),fp);fclose(fp);}
bool visibleAt(V3 p,V3&scr){V3 d=p-cam;f w=dot(d,fw);scr={W*.5f+dot(d,rt)/w*FL/S,H*.5f-dot(d,up)/w*FL/S,w};int X=scr.x*S,Y=scr.y*S;if(X<0||Y<0||X>=SW||Y>=SH)return false;return 1/zb[(size_t)Y*SW+X]>w-.5f;}
bool sunAt(V3 p){return shadowAt(p,.1f)>0;}
