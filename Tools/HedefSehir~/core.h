#pragma once
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;
typedef float f;
struct V3{f x,y,z;};
inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V3 operator*(V3 a,f s){return{a.x*s,a.y*s,a.z*s};}
inline V3 operator*(V3 a,V3 b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
inline f dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline V3 norm(V3 a){f l=sqrtf(dot(a,a));return l>1e-9?a*(1/l):a;}
inline f clampf(f x,f a,f b){return x<a?a:x>b?b:x;}
inline V3 mix(V3 a,V3 b,f t){return a*(1-t)+b*t;}
inline f sstep(f a,f b,f x){f t=clampf((x-a)/(b-a),0,1);return t*t*(3-2*t);}
struct P2{f x,z;};
inline P2 operator+(P2 a,P2 b){return{a.x+b.x,a.z+b.z};}
inline P2 operator-(P2 a,P2 b){return{a.x-b.x,a.z-b.z};}
inline P2 operator*(P2 a,f s){return{a.x*s,a.z*s};}
inline f dot(P2 a,P2 b){return a.x*b.x+a.z*b.z;}
inline f len(P2 a){return sqrtf(dot(a,a));}
inline P2 nrm(P2 a){f l=len(a);return a*(1/l);}
inline P2 perp(P2 a){return{-a.z,a.x};}
/*trafik sağdan akar: sürüş yönü d iken kaldırım (sağ) yanı perp(d)*SAG*/static const f SAG=-1;
inline V3 hx(uint32_t h){return{((h>>16)&255)/255.f,((h>>8)&255)/255.f,(h&255)/255.f};}
// rng
static uint64_t rs=88172645463325252ull;
inline f R(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (f)((rs>>11)&0xFFFFFF)/16777216.f;}
inline f R(f a,f b){return a+(b-a)*R();}
inline int RI(int a,int b){return a+(int)(R()*(b-a+1)*.99999f);}
inline bool CH(f p){return R()<p;}
template<class T,size_t N> T pick(const T(&a)[N]){return a[RI(0,N-1)];}
// noise
inline f h2(int x,int y,int s=0){uint32_t h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xFFFFFF)/16777216.f;}
inline f h3(int x,int y,int z){return h2(x+z*7919,y-z*104729,z);}
inline f n2(f x,f y,int s=0){int X=floorf(x),Y=floorf(y);f a=x-X,b=y-Y;a=a*a*(3-2*a);b=b*b*(3-2*b);
 return (h2(X,Y,s)*(1-a)+h2(X+1,Y,s)*a)*(1-b)+(h2(X,Y+1,s)*(1-a)+h2(X+1,Y+1,s)*a)*b;}
inline f fb2(f x,f y,int s=0){return n2(x,y,s)*.55f+n2(x*2.1f+3,y*2.1f,s+1)*.28f+n2(x*4.3f,y*4.3f+7,s+2)*.17f;}
inline f n3(V3 p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);f a=p.x-X,b=p.y-Y,c=p.z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 auto L=[&](int z){return (h3(X,Y,z)*(1-a)+h3(X+1,Y,z)*a)*(1-b)+(h3(X,Y+1,z)*(1-a)+h3(X+1,Y+1,z)*a)*b;};return L(Z)*(1-c)+L(Z+1)*c;}
enum Mat:uint8_t{PLAIN,BRICK,STUCCO,SLATE,TILE,FLAT,GLASS,GRASS,PAVE,GROUND,WATER,LEAF,WOOD,AWN,EMIT,STONE,LINE,ASFALT,KALDIRIM,PARKET,LAMBA,TARLA,/*yakında ayrıca işlenir (HedefDetay.hlsl), uzakta düz renk*/METAL,PLASTIK,BOYALI,TOPRAK,KUMAS};
extern int LOD;extern int YAPRAK; // LOD 0-2; YAPRAK: yaprak kümesi kabalığı (0 en ince)
struct Tri{V3 p[3],n[3];f uv[3][2];V3 c;uint8_t m;uint8_t ns;int o;int8_t cg=-1;/*0-2: camın gece ışık grubu; -2: dar ama eteği olan duvar köşesi*/bool cy=false;/*cam: uv pencere içindeki yer (kn_camyer)*/};
static int CG=-1;extern vector<Tri> T;extern int OBJ;extern bool NS;
inline void tri(V3 a,V3 b,V3 c,V3 n,V3 col,Mat m,P2 ua={0,0},P2 ub={0,0},P2 uc={0,0}){Tri t;t.p[0]=a;t.p[1]=b;t.p[2]=c;t.n[0]=t.n[1]=t.n[2]=n;
 t.uv[0][0]=ua.x;t.uv[0][1]=ua.z;t.uv[1][0]=ub.x;t.uv[1][1]=ub.z;t.uv[2][0]=uc.x;t.uv[2][1]=uc.z;t.c=col;t.m=m;t.o=OBJ;t.ns=NS;t.cg=CG;T.push_back(t);}
// quad with auto normal oriented along hint; uv in metres along ab & ad
inline void quad(V3 a,V3 b,V3 c,V3 d,V3 hint,V3 col,Mat m,P2 uv0={0,0}){V3 n=norm(cross(b-a,c-a));if(dot(n,n)<.5f)n=norm(cross(c-a,d-a));if(dot(n,hint)<0)n=n*-1;
 V3 U=norm(b-a);V3 W=d-a-U*dot(d-a,U);W=norm(W);auto q=[&](V3 p){V3 e=p-a;return P2{uv0.x+dot(e,U),uv0.z+dot(e,W)};};
 tri(a,b,c,n,col,m,q(a),q(b),q(c));tri(a,c,d,n,col,m,q(a),q(c),q(d));}
struct Fr{P2 o,U,V;V3 P(f u,f v,f y)const{return{o.x+U.x*u+V.x*v,y,o.z+U.z*u+V.z*v};}
 P2 p(f u,f v)const{return o+U*u+V*v;}Fr at(f u,f v)const{return{p(u,v),U,V};}
 V3 u3()const{return{U.x,0,U.z};}V3 v3()const{return{V.x,0,V.z};}};
const V3 UP={0,1,0};
/*araçlarda (arac.h ar_son) yakındaki kutuların kenarı yuvarlanır; başka yerde boş*/static bool(*YUVF)(const Fr&,f,f,f,f,f,f,f,f,f,f,V3,Mat,V3)=nullptr;
// frustum between rect at y0 and rect at y1
inline bool atla(f a,f b,f c){if(!LOD)return false;f s[3]={fabsf(a),fabsf(b),fabsf(c)};sort(s,s+3);return LOD==1?s[1]<.13f:s[1]<.36f||s[0]<.05f;}
/*yaprak yüzeyli kutu (çalı, çit, saksı bitkisi) yumuşak hacme döner: bitki.h bt_kutu*/static bool(*YPRF)(const Fr&,f,f,f,f,f,f,f,f,f,f,V3,V3)=nullptr;
inline void frus(const Fr&F,f u0,f u1,f v0,f v1,f y0,f a0,f a1,f b0,f b1,f y1,V3 c,Mat m,V3 ct,Mat mt,bool top=true){if(atla(u1-u0,v1-v0,y1-y0))return;if(YPRF&&top&&m==LEAF&&mt==LEAF&&YPRF(F,u0,u1,v0,v1,y0,a0,a1,b0,b1,y1,c,ct))return;if(YUVF&&!LOD&&top&&YUVF(F,u0,u1,v0,v1,y0,a0,a1,b0,b1,y1,c,m,ct))return;
 V3 A=F.P(u0,v0,y0),B=F.P(u1,v0,y0),C=F.P(u1,v1,y0),D=F.P(u0,v1,y0),E=F.P(a0,b0,y1),G=F.P(a1,b0,y1),H=F.P(a1,b1,y1),I=F.P(a0,b1,y1);
 V3 u=F.u3(),v=F.v3();quad(A,B,G,E,v*-1,c,m,{u0,y0});quad(D,C,H,I,v,c,m,{u0,y0});quad(A,D,I,E,u*-1,c,m,{v0,y0});quad(B,C,H,G,u,c,m,{v0,y0});
 if(top)quad(E,G,H,I,UP,ct,mt,{a0,b0});}
inline void box(const Fr&F,f u0,f u1,f v0,f v1,f y0,f y1,V3 c,Mat m,V3 ct,Mat mt){frus(F,u0,u1,v0,v1,y0,u0,u1,v0,v1,y1,c,m,ct,mt);}
inline void box(const Fr&F,f u0,f u1,f v0,f v1,f y0,f y1,V3 c,Mat m=PLAIN){box(F,u0,u1,v0,v1,y0,y1,c,m,c,m);}
inline void cyl(V3 a,V3 b,f r0,f r1,int n,V3 c,Mat m,bool cap=true){if(LOD==2&&max(r0,r1)<.3f&&m!=PLAIN)return;if(LOD==1)n=max(4,n/2);if(LOD==2){n=4;cap=false;}V3 ax=norm(b-a);V3 s=norm(cross(ax,fabsf(ax.y)>.9?V3{1,0,0}:UP)),t=cross(ax,s);
 for(int i=0;i<n;i++){f p=i*6.28318f/n,q=(i+1)*6.28318f/n;V3 d0=s*cosf(p)+t*sinf(p),d1=s*cosf(q)+t*sinf(q);
  Tri X;V3 A=a+d0*r0,B=a+d1*r0,C=b+d1*r1,D=b+d0*r1;size_t k=T.size();quad(A,B,C,D,d0,c,m);T[k].n[0]=d0;T[k].n[1]=d1;T[k].n[2]=d1;T[k+1].n[0]=d0;T[k+1].n[1]=d1;T[k+1].n[2]=d0;
  if(cap)tri(b,C,D,ax,c,m,{0,0},{r1,0},{0,r1});}}
void renderAll(const char*out);
