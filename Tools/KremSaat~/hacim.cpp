// hacim.cpp: pamuk gibi bulut. Yogunluk izgarasi + rastgele sacilma (delta izleme); tek kosuda 4 gun isigi ve icten simsek.
#include "rend.h"
#include <omp.h>
struct Top{f x,y,z,r;};struct R_{uint32_t s;f operator()(){s^=s<<13;s^=s>>17;s^=s<<5;return (s&0xffffff)/16777216.f;}};
static f smin(f a,f b,f k){f h=cl(.5f+.5f*(b-a)/k);return mix(b,a,h)-k*h*(1-h);}
struct Iz{V3 a;f h;int X,Y,Z;vector<f> v;void kur(V3 A,V3 B,f H){a=A;h=H;X=(B.x-A.x)/h+2;Y=(B.y-A.y)/h+2;Z=(B.z-A.z)/h+2;v.assign((size_t)X*Y*Z,0);}V3 p(int i,int j,int k)const{return a+V3{i*h,j*h,k*h};}
 f al(V3 q)const{f x=(q.x-a.x)/h,y=(q.y-a.y)/h,z=(q.z-a.z)/h;int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);if(i<0||j<0||k<0||i>=X-1||j>=Y-1||k>=Z-1)return 0;x-=i;y-=j;z-=k;const f*c=&v[((size_t)k*Y+j)*X+i];size_t S=(size_t)X*Y;return mix(mix(mix(c[0],c[1],x),mix(c[X],c[X+1],x),y),mix(mix(c[S],c[S+1],x),mix(c[S+X],c[S+X+1],x),y),z);}};
struct Lb{V3 g,c,t,u,b;};
int main(int n,char**A){char t=A[1][0];int spp=atoi(A[2]);f K=atof(A[3]);vector<Top> b;f tb=-12,W=104,H=62,sig=.85f,er=1;
 if(t=='A')b={{-33,-5,0,8},{-20,1,-3,12.5f},{-5,9,-2,14.5f},{11,5,0,14},{25,-1,0,11},{36,-7,1,6},{-12,-4,8,11},{5,-5,9,11},{19,-6,7,8}};
 if(t=='B'){b={{-20,-3,0,8},{-7,4,-1,12.5f},{9,1,0,11.5f},{21,-4,1,7.5f},{1,-4,6,9}};tb=-10;W=78;H=48;}
 if(t=='C'){b={{-15,-1,0,5.5f},{-4,2,0,8.5f},{8,0,0,7},{17,-2,0,4.5f}};tb=-6;W=58;H=34;er=1.15f;}
 if(t=='D'){tb=-30;W=200;H=44;b={{-96,-14,0,21},{-66,-21,5,17},{-47,-13,-6,14},{-22,-22,4,19},{6,-15,-4,19.5f},{33,-24,5,17},{52,-20,-5,12},{76,-12,0,19},{103,-17,4,22},{-82,-24,14,14},{-36,-26,12,13},{18,-27,12,14},{66,-27,12,14}};}
 if(t=='T'){tb=-17;W=200;H=52;for(int i=0;i<16;i++)b.push_back({-102+i*13.6f,-1+6*h3(i,1,1)+(fabsf(i-7.5f)>5?-4.f:0),(f)(i%3)*6-6,10+5*h3(i,2,3)});for(int i=0;i<12;i++)b.push_back({-99+i*18.f,14,-6,19});}
 {vector<Top> ek;int i=0;for(auto&q:b){int nn=12;for(int k=0;k<nn;k++){f z=1-1.55f*(k+.5f)/nn,a=k*2.39996f+i*1.3f,rr=sqrtf(max(0.f,1-z*z));V3 u{rr*cosf(a),z,rr*sinf(a)};f s=q.r*(.30f+.20f*h3(k,i,5));ek.push_back({q.x+u.x*q.r*.82f,q.y+u.y*q.r*.82f,q.z+u.z*q.r*.82f,s});}i++;}b.insert(b.end(),ek.begin(),ek.end());}
 Iz d;d.kur({-W/2-3,-H/2-4,-30},{W/2+3,H/2+(t=='T'?0.f:4.f),32},.6f);
 #pragma omp parallel for schedule(dynamic,2)
 for(int k=0;k<d.Z;k++)for(int j=0;j<d.Y;j++)for(int i=0;i<d.X;i++){V3 p=d.p(i,j,k);f s=1e9;for(auto&q:b){V3 e=p-V3{q.x,q.y,q.z};f D=dot(e,e);f R=q.r+7;if(D>R*R&&s<7)continue;s=smin(s,sqrtf(D)-q.r,1.4f);}if(t!='D')s=-smin(-s,p.y-tb,4.f);if(s>7){continue;}
  s+=er*(1.9f*fbm(p*.17f+V3{3,7,1},3)+.9f*fbm(p*.55f+V3{1,2,9},3))+.5f;d.v[((size_t)k*d.Y+j)*d.X+i]=powf(ss(.6f,-3.4f,s),1.3f);}
 Lb L[4]={{{-.62f,.66f,.36f},{2.5f,2.35f,2.05f},{.20f,.32f,.58f},{.36f,.44f,.58f},{.13f,.18f,.32f}},{{-.93f,.24f,.28f},{3.0f,1.45f,.78f},{.24f,.25f,.50f},{.58f,.36f,.38f},{.22f,.15f,.30f}},{{.93f,.22f,.28f},{3.1f,1.15f,.42f},{.20f,.17f,.42f},{.58f,.27f,.28f},{.20f,.11f,.27f}},{{-.25f,.85f,.42f},{.50f,.60f,.98f},{.025f,.03f,.09f},{.05f,.055f,.15f},{.02f,.02f,.06f}}};const char*ad[]={"gunduz","sabah","aksam","gece","x"};
 Iz Tr_[5];V3 ic=t=='T'?V3{0,-2,6}:t=='A'?V3{5,-1,6}:V3{3,0,4};for(int q=0;q<5;q++){Iz&T=Tr_[q];T.kur(d.a,d.p(d.X-1,d.Y-1,d.Z-1),1.5f);V3 g=q<4?norm(L[q].g):V3{};
 #pragma omp parallel for schedule(dynamic,2)
 for(int k=0;k<T.Z;k++)for(int j=0;j<T.Y;j++)for(int i=0;i<T.X;i++){V3 p=T.p(i,j,k);f o=0;V3 s=g;f M=70;if(q==4){s=ic-p;M=len(s);s=M>1e-3f?s/M:V3{0,1,0};}for(f x=.4f;x<M;x+=.8f)o+=d.al(p+s*x)*.8f;o*=sig;f v=exp(-o*.75f)+.16f*expf(-o*.16f);/*cok sacilmanin derin isigi*/if(q==4)v=expf(-o*.10f)/(1+M*M*(t=='T'?.0012f:.004f));T.v[((size_t)k*T.Y+j)*T.X+i]=v;}}
 int w=lrintf(W*K),h=lrintf(H*K);vector<f> c[5];for(auto&q:c)q.assign((size_t)w*h*4,0);auto sky=[](const Lb&l,V3 e){return e.y>0?mix(l.u,l.t,powf(e.y,.6f)):mix(l.u,l.b,cl(-e.y*2.5f));};const f G=.45f;
 #pragma omp parallel for schedule(dynamic,2)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){R_ rn{(uint32_t)(y*w+x)*2654435761u+7u};for(int i=0;i<9;i++)rn();V3 s[5]{};f a=0;for(int i=0;i<spp;i++){V3 o{-W/2+(x+rn()*1.3f-.15f)/K,H/2-(y+rn()*1.3f-.15f)/K,31},e{0,0,-1};f th=1;bool vur=false;V3 m[5]{};
   for(int k=0;k<90;k++){f sm=sig;bool cik=false;for(;;){o=o+e*(-logf(1-rn()*.99999f)/sm);if(o.x<d.a.x||o.y<d.a.y||o.z<d.a.z||o.x>d.a.x+d.X*d.h||o.y>d.a.y+d.Y*d.h||o.z>d.a.z+d.Z*d.h){cik=true;break;}if(rn()<d.al(o))break;}
    if(cik){if(vur)for(int q=0;q<4;q++)m[q]+=sky(L[q],e)*th;break;}vur=true;th*=.985f;if(th<.35f){if(rn()>.75f)break;th/=.75f;}
    for(int q=0;q<5;q++){f T=Tr_[q].al(o);if(q<4){f ct=dot(e,norm(L[q].g));f ph=(1-G*G)/powf(1+G*G-2*G*ct,1.5f);m[q]+=L[q].c*(T*th*ph*.115f);}else m[q]+=mix(V3{.50f,.58f,1.f},V3{1,.96f,.86f},cl(T*1.5f))*(T*th*.10f);}
    f u=2*rn()-1;f ct;{f k_=(1-G*G)/(1+G*u);ct=(1+G*G-k_*k_)/(2*G);}f sn=sqrtf(max(0.f,1-ct*ct)),ph=2*PI*rn();V3 U=norm(fabsf(e.y)<.9f?cross(e,V3{0,1,0}):cross(e,V3{1,0,0})),V=cross(e,U);e=norm(e*ct+U*(sn*cosf(ph))+V*(sn*sinf(ph)));}
   if(vur){a++;for(int q=0;q<5;q++)s[q]+=m[q];}}
  for(int q=0;q<5;q++){f*r=&c[q][((size_t)y*w+x)*4];r[0]=s[q].x/spp;r[1]=s[q].y/spp;r[2]=s[q].z/spp;r[3]=a/spp;}}
 for(int q=0;q<5;q++){string A_=string("ham/bulut")+t+"_"+ad[q]+".ham";FILE*fp=fopen(A_.c_str(),"wb");int hd[2]={w,h};fwrite(hd,4,2,fp);fwrite(c[q].data(),4,c[q].size(),fp);vector<f> z((size_t)w*h*4,0);fwrite(z.data(),4,z.size(),fp);fclose(fp);}
 fprintf(stderr,"%c bitti\n",t);}
