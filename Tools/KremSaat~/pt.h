// pt.h: rend.h'nin kafesleri ve BVH'si ustunde yol izleyici (yumusak golge, sekme isik, parlak kaplama, kendi isigi)
#pragma once
#include "rend.cpp"
struct Isik{V3 p;V3 c;f r;};
struct Ortam{V3 g{-.55f,.62f,.55f};V3 gc{3.2f,2.95f,2.5f};f gr=.05f;/*gunes acisal yaricap*/V3 tepe{.42f,.60f,.95f},ufuk{.85f,.9f,.95f},zemin{.25f,.22f,.2f};vector<Isik> l;f pencere=0;V3 kap{0,0,0};};
struct R_{uint32_t s;f operator()(){s^=s<<13;s^=s>>17;s^=s<<5;return (s&0xffffff)/16777216.f;}};
struct Kare{int W,H;vector<f> c;/*rgba dogrusal, onceden carpilmis*/};
inline V3 gokR(const Ortam&o,V3 d){f y=d.y;V3 c=y>0?mix(o.ufuk,o.tepe,powf(cl(y),.55f)):mix(o.ufuk,o.zemin,cl(-y*3));/*yumusak kutu: sol ustte parlak pencere (seramik yansimasi)*/if(o.kap.x>0){V3 q=norm(V3{-.45f,.62f,.64f});f k=dot(d,q);if(k>.86f)c+=o.kap*ss(.86f,.90f,k);}return c;}
struct PT{Sahne&S;Bvh b;const Ortam&O;f eps=1e-3f;int sekme=4;PT(Sahne&s,const Ortam&o):S(s),O(o){b.kur(s);}
 static void taban(V3 n,V3&T,V3&B){T=norm(fabsf(n.y)<.9f?cross(n,V3{0,1,0}):cross(n,V3{1,0,0}));B=cross(n,T);}
 struct Vr{V3 n;f z=1e9;int ob=-1;V3 al;};
 // iz: donus isinim; vurmazsa al<0
 V3 iz(V3 o,V3 d,R_&rn,bool&hit,Vr*vr){V3 L{},T{1,1,1};hit=false;bool ayna=false;for(int k=0;k<sekme;k++){f tm=1e9,u,v;int id;if(!b.iz(o,d,tm,id,u,v,false)){if(k)L+=T*gokR(O,d);if(ayna){f c=dot(d,norm(O.g));f e=cosf(max(O.gr,.09f));if(c>e)L+=T*O.gc*(ss(e,1,c)*6);}return L;}
   const Sahne::Tri&t=S.t[id];const Mat&M=MT[t.m];Hit h;f w=1-u-v;h.p=o+d*tm;h.n=norm(t.n[0]*w+t.n[1]*u+t.n[2]*v);h.o=t.o[0]*w+t.o[1]*u+t.o[2]*v;h.no=norm(t.on[0]*w+t.on[1]*u+t.on[2]*v);h.a=M.c;h.par=M.par;h.isik=M.isik;h.cam=.25f;/*puruz*/h.mask=0;
   V3 gn=norm(cross(t.p[1]-t.p[0],t.p[2]-t.p[0]));if(dot(gn,h.n)<0)gn=-gn;if(dot(gn,d)>0){gn=-gn;h.n=-h.n;h.no=-h.no;}
   h.uv=h.n;if(M.fn)M.fn(h);if(dot(h.n,d)>-.02f)h.n=norm(h.n-d*(dot(h.n,d)+.03f));
   if(!k){hit=true;if(vr){vr->n=h.n;vr->z=tm;vr->ob=t.ob;vr->al=h.a;}}
   if(h.isik>0)L+=T*h.a*h.isik;
   V3 pp=h.p+gn*eps;
   // parlak kaplama
   f F=0;if(h.par>0){f c=1-cl(-dot(h.n,d));F=h.par*(.045f+.955f*c*c*c*c*c);F=min(F,.95f);if(h.par>1)F=max(F,.55f);}
   f sec=F;if(!k&&h.par>0&&h.par<=1)sec=max(F,.4f);if(rn()<sec){if(sec>F)T=T*(F/sec);V3 r=d-h.n*(2*dot(h.n,d));V3 A,B;taban(r,A,B);f a=2*PI*rn(),q=h.cam*h.cam*sqrtf(-logf(max(1e-6f,1-rn()*.98f)));d=norm(r+A*(q*cosf(a))+B*(q*sinf(a)));if(dot(d,gn)<=0)d=norm(d-gn*(dot(d,gn)-.02f));if(h.par>1)T=T*h.a*1.5f;o=pp;ayna=true;continue;}
   if(sec>F)T=T*((1-F)/(1-sec));ayna=false;
   // gunes
   {V3 g=norm(O.g),A,B;taban(g,A,B);f a=2*PI*rn(),q=O.gr*sqrtf(rn());V3 s=norm(g+A*(q*cosf(a))+B*(q*sinf(a)));f nl=dot(h.n,s);if(nl>0&&dot(gn,s)>0){f tt=1e9,x,y;int i;if(!b.iz(pp,s,tt,i,x,y,true,true))L+=T*h.a*O.gc*nl;}}
   if(!O.l.empty()){int i=min((int)(rn()*O.l.size()),(int)O.l.size()-1);const Isik&l=O.l[i];V3 q=l.p+V3{rn()-.5f,rn()-.5f,rn()-.5f}*(2*l.r)-pp;f D=len(q);V3 s=q/D;f nl=dot(h.n,s);if(nl>0&&dot(gn,s)>0){f tt=max(.01f,D-l.r*1.9f),x,y;int j;if(!b.iz(pp,s,tt,j,x,y,true,true))L+=T*h.a*l.c*(nl*O.l.size()/(D*D+.12f));}}
   T=T*h.a;if(k>1){f p=max(T.x,max(T.y,T.z));if(p<.05f)return L;if(p<.9f){if(rn()>p)return L;T=T/p;}}
   {V3 A,B;taban(h.n,A,B);f a=2*PI*rn(),q=rn(),r=sqrtf(q);d=norm(A*(r*cosf(a))+B*(r*sinf(a))+h.n*sqrtf(1-q));if(dot(d,gn)<=0)d=norm(d-gn*(2*dot(d,gn)));}o=pp;}
  return L;}
 // isin(x,y): piksel -> baslangic, yon
 void ciz(int W,int H,int spp,function<void(f,f,V3&,V3&)> isin,const string&ad,f cizgi=.35f,f sinir=6){vector<f> c((size_t)W*H*4,0),al((size_t)W*H*3,0);vector<Vr> G((size_t)W*2*H*2);
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){R_ rn{(uint32_t)(y*W+x)*2654435761u+99991u};for(int i=0;i<9;i++)rn();V3 s{},as{};f a=0;int K=(int)sqrtf(spp);for(int i=0;i<K*K;i++){f jx=(i%K+rn())/K,jy=(i/K+rn())/K;/*cadir suzgec*/auto cd=[](f u){u=2*u;return u<1?sqrtf(u)-1:1-sqrtf(2-u);};f px=x+.5f+cd(jx)*.75f,py=y+.5f+cd(jy)*.75f;V3 o,d;isin(px,py,o,d);bool h;Vr v;V3 L=iz(o,d,rn,h,&v);if(!h)continue;f m=max(L.x,max(L.y,L.z));if(m>sinir)L=L*(sinir/m);s+=L;as+=v.al;a++;}
   f k=1.f/(K*K);size_t q=((size_t)y*W+x);c[q*4]=s.x*k;c[q*4+1]=s.y*k;c[q*4+2]=s.z*k;c[q*4+3]=a*k;al[q*3]=as.x*k;al[q*3+1]=as.y*k;al[q*3+2]=as.z*k;
   for(int i=0;i<4;i++){V3 o,d;isin(x+.25f+(i&1)*.5f,y+.25f+(i>>1)*.5f,o,d);bool h;R_ r2{77u+i};int sk=sekme;(void)sk;f tm=1e9,u,v;int id;Vr&g=G[(size_t)(y*2+(i>>1))*W*2+x*2+(i&1)];if(b.iz(o,d,tm,id,u,v,false)){auto&t=S.t[id];g.z=tm;g.ob=t.ob;g.n=norm(t.n[0]*(1-u-v)+t.n[1]*u+t.n[2]*v);}(void)h;(void)r2;}}
  // ince cizgi: parca ve derinlik siniri
  vector<f> ln((size_t)W*H,0);int W2=W*2,H2=H*2;for(int y=1;y<H2-1;y++)for(int x=1;x<W2-1;x++){const Vr&a=G[(size_t)y*W2+x];if(a.ob<0)continue;f k=0;for(int i=0;i<4;i++){static const int X[]={1,-1,0,0},Y[]={0,0,1,-1};const Vr&e=G[(size_t)(y+Y[i])*W2+x+X[i]];if(e.ob<0)k=max(k,.8f);else if(e.ob!=a.ob&&e.z>a.z*1.004f)k=max(k,.9f);else if(dot(a.n,e.n)<.6f)k=max(k,.35f);}ln[(size_t)(y/2)*W+x/2]+=k*.25f;}
  FILE*fp=fopen(ad.c_str(),"wb");int hd[2]={W,H};fwrite(hd,4,2,fp);for(size_t q=0;q<(size_t)W*H;q++){f k=1-cizgi*ln[q];V3 t=mix(V3{1,1,1},V3{k,k*.96f,k*1.02f},1);c[q*4]*=t.x;c[q*4+1]*=t.y;c[q*4+2]*=t.z;}fwrite(c.data(),4,c.size(),fp);fwrite(al.data(),4,al.size(),fp);fwrite(ln.data(),4,ln.size(),fp);fclose(fp);fprintf(stderr,"%s ucgen=%zu\n",ad.c_str(),S.t.size());}
};
