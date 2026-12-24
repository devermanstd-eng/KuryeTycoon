// rend.h: Order Please simge hatti. Poligon kafes + Catmull-Clark + BVH isin izleyici + toon golgeleme.
#pragma once
#include <cmath>
#include <vector>
#include <array>
#include <map>
#include <functional>
#include <algorithm>
#include <string>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
using namespace std; typedef float f;
struct V3{f x=0,y=0,z=0;f&operator[](int i){return (&x)[i];}f operator[](int i)const{return (&x)[i];}};
inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}inline V3 operator-(V3 a){return{-a.x,-a.y,-a.z};}
inline V3 operator*(V3 a,f s){return{a.x*s,a.y*s,a.z*s};}inline V3 operator*(f s,V3 a){return a*s;}inline V3 operator*(V3 a,V3 b){return{a.x*b.x,a.y*b.y,a.z*b.z};}inline V3 operator/(V3 a,f s){return a*(1/s);}
inline V3&operator+=(V3&a,V3 b){a=a+b;return a;}
inline f dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}inline f len(V3 a){return sqrtf(dot(a,a));}inline V3 norm(V3 a){f l=len(a);return l>1e-20f?a/l:V3{0,1,0};}
inline V3 vmin(V3 a,V3 b){return{min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}inline V3 vmax(V3 a,V3 b){return{max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
inline f cl(f x,f a=0,f b=1){return x<a?a:x>b?b:x;}inline f mix(f a,f b,f t){return a+(b-a)*t;}inline V3 mix(V3 a,V3 b,f t){return a+(b-a)*t;}inline f ss(f a,f b,f x){f t=cl((x-a)/(b-a));return t*t*(3-2*t);}
const f PI=3.14159265f;
inline f s2l(f c){return c<.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}inline f l2s(f c){c=cl(c);return c<.0031308f?c*12.92f:1.055f*powf(c,1/2.4f)-.055f;}
inline V3 hx(int h){return{s2l(((h>>16)&255)/255.f),s2l(((h>>8)&255)/255.f),s2l((h&255)/255.f)};}
// ---- gurultu
inline f h3(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u+1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2246822519u;h^=h>>13;return (h&0xffffff)/16777215.f;}
inline f vn(V3 p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);f a=p.x-i,b=p.y-j,c=p.z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);auto L=[&](int J,int K){return mix(h3(i,J,K),h3(i+1,J,K),a);};return 2*mix(mix(L(j,k),L(j+1,k),b),mix(L(j,k+1),L(j+1,k+1),b),c)-1;}
inline f fbm(V3 p,int o=3){f s=0,a=.55f;for(int i=0;i<o;i++){s+=a*vn(p);p=p*2.03f+V3{7.1f,3.3f,5.7f};a*=.5f;}return s;}
// ---- afin donusum
struct M4{V3 X{1,0,0},Y{0,1,0},Z{0,0,1},T;V3 p(V3 v)const{return X*v.x+Y*v.y+Z*v.z+T;}V3 d(V3 v)const{return X*v.x+Y*v.y+Z*v.z;}};
inline M4 operator*(const M4&a,const M4&b){return{a.d(b.X),a.d(b.Y),a.d(b.Z),a.p(b.T)};}
inline M4 Tr(f x,f y,f z){M4 m;m.T={x,y,z};return m;}inline M4 Tr(V3 v){return Tr(v.x,v.y,v.z);}inline M4 Sc(f x,f y,f z){M4 m;m.X={x,0,0};m.Y={0,y,0};m.Z={0,0,z};return m;}
inline M4 Rx(f d){f c=cosf(d*PI/180),s=sinf(d*PI/180);M4 m;m.Y={0,c,s};m.Z={0,-s,c};return m;}inline M4 Ry(f d){f c=cosf(d*PI/180),s=sinf(d*PI/180);M4 m;m.X={c,0,-s};m.Z={s,0,c};return m;}inline M4 Rz(f d){f c=cosf(d*PI/180),s=sinf(d*PI/180);M4 m;m.X={c,s,0};m.Y={-s,c,0};return m;}
// ---- malzeme
struct Hit{V3 o;/*nesne*/V3 no;/*nesne normali*/V3 p,n;/*dunya*/V3 a;/*renk*/f oy=1;/*oyuk karartma*/f par=0;/*parlaklik*/f isik=0;/*kendi isigi*/f mask=0;f cam=0;/*saydamlik*/bool ters=false;V3 uv;};
struct Mat{V3 c;f par=0;f doku=1;function<void(Hit&)> fn;function<bool(V3)> del;/*true: delik*/V3 kil{-1,0,0};f isik=0;f mask=0;f cam=0;f cizgi=1;f golgesiz=0;};
extern vector<Mat> MT;int mat(V3 c,f par=0,function<void(Hit&)> fn=nullptr);
// ---- kafes
struct Mesh{vector<V3> v;vector<vector<int>> q;vector<int> m;map<pair<int,int>,f> cr;vector<V3> uv;/*istege bagli kose uv*/
 int V(V3 p){v.push_back(p);return v.size()-1;}int F(vector<int> a,int mt){q.push_back(a);m.push_back(mt);return q.size()-1;}
 void C(int a,int b,f s){cr[{min(a,b),max(a,b)}]=s;}
 void ek(const Mesh&o,const M4&M=M4{});
 V3 fn(int i)const;V3 fc(int i)const;
 int cek(int fi,V3 d,f s=1,f rot=0);/*yuzu disari cek: ayni no yeni yuz*/
 void cekYol(int fi,const vector<V3>&yol,const vector<f>&olcek);/*yuzu yol boyunca, dogrultuyu izleyerek*/
 int icer(int fi,f s,V3 d={0,0,0});};
Mesh cc(const Mesh&a);inline Mesh cc(Mesh a,int n){while(n--)a=cc(a);return a;}
Mesh kutu(V3 a,V3 b,f r,int mt,int seg=3);/*pahli kutu*/
Mesh torna(const vector<V3>&pr/*x=yaricap,y=yukseklik,z>0 keskin*/,int n,int mt,bool kapat=true);
Mesh boru(const vector<V3>&yol,const vector<f>&r,int n,int mt,bool kapak=true,f yass=1,V3 yuk={0,1,0},int kes=0);
Mesh serit(const vector<V3>&yol,V3 en,f kal,int mt,f pah=.25f);/*kayis: en yonunde genis*/
Mesh levha(const vector<V3>&cev/*xy*/,f z0,f z1,f pah,int mt,int mtYan=-1);/*2B cevreyi z boyunca kalinlastir*/
vector<V3> egri(const vector<V3>&p,int n,bool kapali=false);/*catmull-rom*/
vector<V3> yuvd(f w,f h,f r,int n=6);/*yuvarlak dikdortgen cevre, merkezli*/
vector<V3> daire(f r,int n=48);
// ---- sahne
struct Cam{f az=35,el=22,fov=16;V3 hedef;f uzak=0;f kay=.09f;};
struct Opt{int W=512,S=2;bool kil=false,golge=true;V3 gun{-.62f,.72f,.52f};bool gunKam=true;f aoR=.35f;f golgeG=.42f;f olcek=1;/*doku olcegi: model boyu*/f dalga=1;bool cizgi=true;f doldur=1;Cam sabit;bool sabitKadraj=false;V3 kmn,kmx;f sinir=1;
 /*katman: 0 olagan, 1 taban (yalniz grup0, zeminsiz), 2 golge (yalniz grup0 zemin golgesi), 3 arka (grup1 + zemin), 4 on (grup0 onundeki grup1 + grup0 ustune dusen golge)*/int kat=0;bool ref=false;V3 rlo,rhi;f kz=1,sx=0,sy=0;f yer=-99;bool ekGolge=false;/*3: grup0 golgesi ayrica cizili*/int kx=0,ky=0,kw=0;/*piksel penceresi*/f*slot=nullptr;V3 slotP;};
struct Sahne{struct Tri{V3 p[3],n[3],o[3],on[3];int m;int ob;int g=0;};vector<Tri> t;int ob=0;int grup=0;
 void ek(const Mesh&m,const M4&M=M4{},f aci=38);/*aci: bundan keskin kenar kirik*/
 void ekN(const Mesh&m,const vector<V3>&N,const M4&M=M4{});
 void ciz(const Cam&c,const Opt&o,const string&ad);/*ham RGBA8 + maske*/};
