#include <bits/stdc++.h>
using namespace std;
struct Vector3{float x,y,z;Vector3(){}Vector3(float a,float b,float c):x(a),y(b),z(c){}};struct Vector4{float x,y,z,w;Vector4(float a,float b,float c,float d):x(a),y(b),z(c),w(d){}};
Vector3 operator+(Vector3 a,Vector3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}Vector3 operator-(Vector3 a,Vector3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}Vector3 operator*(Vector3 a,float f){return{a.x*f,a.y*f,a.z*f};}
float SqrM(Vector3 a){return a.x*a.x+a.y*a.y+a.z*a.z;}Vector3 Normalize(Vector3 a){return a*(1/sqrtf(max(SqrM(a),1e-12f)));}
struct Color32{uint8_t r,g,b,a;Color32(int R,int G,int B,int A):r(R),g(G),b(B),a(A){}};typedef vector<Vector4> L4;
namespace M_{float Cos(float x){return cosf(x);}float Sin(float x){return sinf(x);}float Sqrt(float x){return sqrtf(x);}float Abs(float x){return fabsf(x);}float Min(float a,float b){return min(a,b);}float Max(float a,float b){return max(a,b);}float Clamp(float x,float a,float b){return x<a?a:x>b?b:x;}int CeilToInt(float x){return ceilf(x);}}
struct Zar{uint32_t d;Zar(int t){d=(uint32_t)t*2654435761u+12345u;}float S(){d^=d<<13;d^=d>>17;d^=d<<5;return(d&0xFFFFFFu)/16777216.f;}float A(float a,float b){return a+(b-a)*S();}};
struct Ag{vector<Vector3> v,n;vector<Color32> c;vector<int> t;int Kose(Vector3 p,Vector3 nr,Color32 r,float,float){v.push_back(p);n.push_back(nr);c.push_back(r);return v.size()-1;}
 void Uc(int a,int b,int d){t.push_back(a);t.push_back(b);t.push_back(d);}void UcYonlu(int a,int b,int d){Vector3 e=v[b]-v[a],f=v[d]-v[a],y(e.y*f.z-e.z*f.y,e.z*f.x-e.x*f.z,e.x*f.y-e.y*f.x),q=n[a]+n[b]+n[d];if(y.x*q.x+y.y*q.y+y.z*q.z<0)Uc(a,d,b);else Uc(a,b,d);}};
const int BeyazSayi=12,FirtinaSayi=5,TulSayi=3,SisSayi=3;const float Tau=6.2831853f;static float Sikistir(float x){return x<0?0:x>1?1:x;}static long long SAY=0;
static int KoseNo(int q,int i,int nx,int ny);static void DortYonlu(Ag&ag,int a,int b,int c,int d);
#include "b.inc"
int main(int ac,char**av){vector<uint8_t> o;auto w=[&](const void*p,int n){o.insert(o.end(),(uint8_t*)p,(uint8_t*)p+n);};w("HVB1",4);int N=69;w(&N,4);int tv=0,tt=0;
 for(int i=0;i<N;i++){Ag g=Bulut(i/3,i%3);int nv=g.v.size(),nt=g.t.size();tv+=nv;tt+=nt/3;if(i%3==0||i<3)fprintf(stderr,"%d.%d %d köşe %d üçgen\n",i/3,i%3,nv,nt/3);if(nv>65535)return 1;w(&nv,4);w(&nt,4);
  float mx=0;for(auto&p:g.v)mx=max(mx,max(fabsf(p.x),max(fabsf(p.y),fabsf(p.z))));if(mx>=1){fprintf(stderr,"taşma %f\n",mx);return 1;}
  // bayt düzlemi + fark: gzip küçültür. konum 3×int16, normal 3×int8, renk 3×uint8
  vector<vector<uint8_t>> d(12);int s[3]={0,0,0};uint8_t e[6]={0};for(int j=0;j<nv;j++){float P[3]={g.v[j].x,g.v[j].y,g.v[j].z},Q[3]={g.n[j].x,g.n[j].y,g.n[j].z};for(int k=0;k<3;k++){int q=lrintf(P[k]*32767/8)*8;/*0,25 mm / m yeter*/int f=(int16_t)(q-s[k]);s[k]=q;uint16_t z=(f<<1)^(f>>15);d[k*2].push_back(z&255);d[k*2+1].push_back(z>>8);uint8_t u=(uint8_t)(int8_t)lrintf(Q[k]*31)*4;d[6+k].push_back(u-e[k]);e[k]=u;}uint8_t C[3]={(uint8_t)(g.c[j].r&0xF8),(uint8_t)(g.c[j].g&0xFC),0};for(int k=0;k<3;k++){d[9+k].push_back(C[k]-e[3+k]);e[3+k]=C[k];}}
  for(auto&x:d)w(x.data(),x.size());vector<uint8_t> a,b;int son=0;for(int x:g.t){int f=(int16_t)(x-son);son=x;uint16_t z=(f<<1)^(f>>15);a.push_back(z&255);b.push_back(z>>8);}w(a.data(),a.size());w(b.data(),b.size());}
 fprintf(stderr,"toplam %d köşe %d üçgen, ham %zu\n",tv,tt,o.size());FILE*F=fopen(av[1],"wb");fwrite(o.data(),1,o.size(),F);fclose(F);}
