// Yakın plan (LOD0) yapı taşları: yuvarlak kenarlı çıta, çerçeve, tabla, profil, düğme, kiremit. yapilar.h içinden, kn_ temel çizimlerinden sonra alınır.
// Kural: pahların köşe normalleri komşu yüzlerinkidir, geçiş yumuşak görünür. Cam saydam değildir; pencerenin arkasına sığ bir oda kurulur (pencere.h).
// Üst üste gelen yüzler arasında en az 2 cm kalır (veri 5 mm ızgarada).
#pragma once
static void kn_yq(V3 a,V3 b,V3 c,V3 d,V3 na,V3 nb,V3 col,Mat m=LINE){ys_q(a,b,c,d,na,na,nb,nb,col,m);} // a-b kenarı na, c-d kenarı nb normalli
// düşey çıta: ön yüz dar, yanlar yuvarlanır. v ön yüz, v+e arka
static void kn_dcita(const Fr&F,f u,f b,f y0,f y1,f v,f e,V3 c,Mat m=LINE){if(y1-y0<.01f)return;f k=b*.5f,q=max(k-e*.45f,k*.4f);V3 n=F.v3()*-1,s=F.u3();
 quad(F.P(u-q,v,y0),F.P(u+q,v,y0),F.P(u+q,v,y1),F.P(u-q,v,y1),n,c,m,{0,y0});kn_yq(F.P(u-q,v,y0),F.P(u-q,v,y1),F.P(u-k,v+e,y1),F.P(u-k,v+e,y0),n,norm(n*.3f-s),c,m);kn_yq(F.P(u+q,v,y0),F.P(u+q,v,y1),F.P(u+k,v+e,y1),F.P(u+k,v+e,y0),n,norm(n*.3f+s),c,m);}
// yatay çıta: ön yüz + üst pah (alt yüz yukarıdan görünmez)
static void kn_ycita(const Fr&F,f u0,f u1,f y,f b,f v,f e,V3 c,Mat m=LINE){if(u1-u0<.01f)return;f k=b*.5f,q=max(k-e*.45f,k*.4f);V3 n=F.v3()*-1;
 quad(F.P(u0,v,y-k),F.P(u1,v,y-k),F.P(u1,v,y+q),F.P(u0,v,y+q),n,c,m);kn_yq(F.P(u0,v,y+q),F.P(u1,v,y+q),F.P(u1,v+e,y+k),F.P(u0,v+e,y+k),n,norm(n*.3f+UP),c,m);}
// gönye köşeli çerçeve halkası, iç kenarı yuvarlak. t en, v ön yüz, e derinlik
static void kn_cerceve(const Fr&F,f a,f b,f c0,f c1,f t,f v,f e,V3 c,Mat m=LINE,f p=.014f){if(b-a<2*t+2*p+.02f||c1-c0<2*t+2*p+.02f)return;V3 n=F.v3()*-1,s=F.u3();
 V3 A[4]={F.P(a,v,c0),F.P(b,v,c0),F.P(b,v,c1),F.P(a,v,c1)},B[4]={F.P(a+t,v,c0+t),F.P(b-t,v,c0+t),F.P(b-t,v,c1-t),F.P(a+t,v,c1-t)},C[4]={F.P(a+t+p,v+e,c0+t+p),F.P(b-t-p,v+e,c0+t+p),F.P(b-t-p,v+e,c1-t-p),F.P(a+t+p,v+e,c1-t-p)},y[4]={UP,s*-1,UP*-1,s};
 for(int i=0;i<4;i++){int j=(i+1)&3;quad(A[i],A[j],B[j],B[i],n,c,m);if(i!=2)kn_yq(B[i],B[j],C[j],C[i],n,norm(y[i]+n*.25f),c,m);}}
// kabartma tabla: çevresi yuvarlanan düz alan (ön yüz v, etek v+e)
static void kn_tabla(const Fr&F,f a,f b,f c0,f c1,f v,f e,f p,V3 c,Mat m=LINE){if(b-a<2*p+.004f||c1-c0<2*p+.004f)return;V3 n=F.v3()*-1,s=F.u3();
 V3 A[4]={F.P(a,v+e,c0),F.P(b,v+e,c0),F.P(b,v+e,c1),F.P(a,v+e,c1)},B[4]={F.P(a+p,v,c0+p),F.P(b-p,v,c0+p),F.P(b-p,v,c1-p),F.P(a+p,v,c1-p)},y[4]={UP*-1,s,UP,s*-1};quad(B[0],B[1],B[2],B[3],n,c,m);for(int i=0;i<4;i++){int j=(i+1)&3;kn_yq(B[i],B[j],A[j],A[i],n,norm(y[i]+n*.3f),c,m);}}
// u boyunca çekilen silme. q: (v, y) noktaları aşağıdan yukarıya; ilk ve son nokta duvarda
static void kn_profil(const Fr&F,f u0,f u1,const vector<P2>&q,V3 c,bool sol=true,bool sag=true,Mat m=LINE){if(u1-u0<.01f||q.size()<2)return;vector<Ys_K> k;for(P2 z:q)k.push_back({1-z.x,z.z});vector<array<P2,2>> N;ys_profil(k,false,false,N);V3 d=F.v3()*-1;auto Z=[&](P2 w){return norm(d*w.x+UP*w.z);};
 for(size_t i=0;i+1<q.size();i++){P2 a=q[i],b=q[i+1],e=b-a;if(len(e)<.004f||e.z<.08f*len(e)&&e.x<0)continue;/*yere bakan yüz görünmez*/kn_yq(F.P(u0,a.x,a.z),F.P(u1,a.x,a.z),F.P(u1,b.x,b.z),F.P(u0,b.x,b.z),Z(N[i][0]),Z(N[i][1]),c,m);}
 for(int s=0;s<2;s++)if(s?sag:sol){f u=s?u1:u0;P2 z=q[0];for(size_t i=1;i+1<q.size();i++)kn_u(F.P(u,z.x,z.z),F.P(u,q[i].x,q[i].z),F.P(u,q[i+1].x,q[i+1].z),F.u3()*(s?1:-1),c,m);}}
// duvara dik yuvarlak düğme (kol, zil): v0 ön, v1 dip
static void kn_dugme(const Fr&F,f u,f y,f v0,f v1,f r,V3 c,int n=8){V3 N=F.v3()*-1,k=F.P(u,v0-.35f*r,y);for(int i=0;i<n;i++){f p=i*6.28318f/n,q=(i+1)*6.28318f/n;V3 a=F.u3()*cosf(p)+UP*sinf(p),b=F.u3()*cosf(q)+UP*sinf(q),A=F.P(u,v0,y)+a*(r*.85f),B=F.P(u,v0,y)+b*(r*.85f),na=norm(a+N),nb=norm(b+N);ys_t(k,A,B,N,na,nb,c,LINE);if(sinf((p+q)*.5f)>-.7f)ys_q(A,B,F.P(u,v1,y)+b*r,F.P(u,v1,y)+a*r,na,nb,b,a,c,LINE);}}
// ev numarası: ince çubuklardan rakam (7 parça), u sol kenar
static void kn_rakam(const Fr&F,f u,f y,f v,f b,int s,V3 c){static const int P[10]={119,36,93,109,46,107,123,37,127,111};f g=b*.55f,t=b*.15f;int k=P[s%10];auto q=[&](f a0,f a1,f b0,f b1){quad(F.P(u+a0,v,y+b0),F.P(u+a1,v,y+b0),F.P(u+a1,v,y+b1),F.P(u+a0,v,y+b1),F.v3()*-1,c,LINE);};
 if(k&1)q(0,g,b-t,b);if(k&2)q(0,t,b*.5f,b);if(k&4)q(g-t,g,b*.5f,b);if(k&8)q(0,g,b*.5f-t*.5f,b*.5f+t*.5f);if(k&16)q(0,t,0,b*.5f);if(k&32)q(g-t,g,0,b*.5f);if(k&64)q(0,g,0,t);}
// duvar feneri: taban, eğri kol, camlı gövde, külah
static void kn_fener(V3 o,V3 c){Ys_B B{o,{1,0,0},UP,{0,0,1}};ys_torna(B,{{.0f,-.03f},{.035f,-.02f},{.055f,0}},8,c);ys_torna(B,{{.052f,0},{.075f,.19f}},8,hx(0xf0cf8a),0,EMIT);ys_torna(B,{{.095f,.19f},{.09f,.21f},{.045f,.26f},{.018f,.29f},{0,.305f}},8,c);}
static void kn_aplik(const Fr&F,f u,f y,f v=0,V3 c=IRON){kn_tabla(F,u-.05f,u+.05f,y-.1f,y+.1f,v-.025f,.025f,.014f,c);ys_boru(ys_egri({F.P(u,v-.02f,y),F.P(u,v-.09f,y+.14f),F.P(u,v-.16f,y+.17f),F.P(u,v-.17f,y+.12f)},2),.012f,5,c,-1,false);kn_fener(F.P(u,v-.17f,y-.16f),c);}
// duvar menfezi: çerçeve + eğik lameller
static void kn_menfez(const Fr&F,f u,f y,f w,f b,V3 c){if(LOD)return;kn_tabla(F,u,u+w,y,y+b,-.03f,.03f,.014f,c);int n=max(2,(int)(b/.07f));for(int i=0;i<n;i++){f z=y+.03f+(b-.06f)*i/n,k=(b-.06f)/n;quad(F.P(u+.03f,-.058f,z),F.P(u+w-.03f,-.058f,z),F.P(u+w-.03f,-.034f,z+k*.75f),F.P(u+.03f,-.034f,z+k*.75f),F.v3()*-1+UP,c*.8f,LINE);}}
// elektrik / gaz sayaç dolabı
static void kn_sayac(const Fr&F,f u,f y,f w,f b,V3 c){if(LOD)return;kn_b(F,u,u+w,-.13f,0,y,y+b,c);kn_tabla(F,u+.035f,u+w-.035f,y+.035f,y+b-.035f,-.15f,.02f,.014f,c*.95f);kn_dugme(F,u+w*.8f,y+b*.5f,-.17f,-.145f,.018f,IRON,6);ys_boru(F.P(u+w*.5f,-.06f,max(0.f,y-.45f)),F.P(u+w*.5f,-.06f,y+.02f),.022f,6,GUT,-1,false);}
// çatı yüzü tek tek kiremit / arduvaz: her sıranın alt ucu öbür sıranın üstüne biner, uçlar düzensiz. a-b saçak (soldan sağa), d-c mahya; a-b ile d-c koşut.
// Sıra ve ek yerleri HedefToon.hlsl'in boyadığı desenle aynı (sıra .42 / .36 m, en .5 m)
static void kn_kiremit(V3 a,V3 b,V3 c,V3 d,V3 col,Mat m){V3 U=norm(b-a),W=d-a;W=W-U*dot(W,U);f L=sqrtf(dot(W,W));V3 S=W*(1/L),N=norm(cross(U,S));if(N.y<0)N=N*-1;f rh=m==SLATE?.42f:.36f,lb=dot(b-a,U),ld=dot(d-a,U),lc=dot(c-a,U),kal=m==SLATE?.024f:.036f;int n=(int)ceilf(L/rh-.02f);
 if(m!=SLATE&&m!=TILE||n<2||(lb+lc-ld)*L>420){kn_q(a,b,c,d,UP,col,m);return;}int ad=(lb+lc-ld)*.5f*L>150?4:(lb+lc-ld)*.5f*L>60?2:1;auto P=[&](f u,f v,f z){return a+U*u+S*v+N*z;};V3 on=norm(N*.35f-S);
 for(int r=0;r<n;r++){f v0=r*rh,v1=min(L,v0+rh),t0=v0/L,t1=v1/L,s0=ld*t0,e0=lb+(lc-lb)*t0,s1=ld*t1,e1=lb+(lc-lb)*t1;f of=(r&1)*.5f+h2(r,1)*.2f;int k0=(int)floorf(min(s0,s1)/.5f+of),k1=(int)floorf(max(e0,e1)/.5f+of);k0-=((k0%ad)+ad)%ad;
  for(int k=k0;k<=k1;k+=ad){f x0=(k-of)*.5f,x1=x0+.5f*ad;f p0=max(x0,s0),p1=min(x1,e0),q0=max(x0,s1),q1=min(x1,e1);if(p1-p0<.02f&&q1-q0<.02f)continue;p1=max(p0,p1);q1=max(q0,q1);f o=r?-.045f*h2(k,r,7)*(m==SLATE?1.f:.5f):0,g=kal*(1+.35f*(h2(k,r,9)-.5f));P2 z0={p0,v0},z1={p1,v0},z2={q1,v1},z3={q0,v1};V3 A=P(p0,v0+o,g+.004f),B=P(p1,v0+o,g+.004f);
   ys_q(A,B,P(q1,v1,.004f),P(q0,v1,.004f),N,N,N,N,col,m,z0,z1,z2,z3);if(p1-p0>.03f)ys_q(P(p0,v0+o-.006f,-.004f),P(p1,v0+o-.006f,-.004f),B,A,on,on,N,N,col*.93f,m,{z0.x,v0+.01f},{z1.x,v0+.01f},{z1.x,v0+.05f},{z0.x,v0+.05f});}}}
// mahya ya da eğik sırt boyunca yarım yuvarlak kiremitler
static void kn_sirt(V3 a,V3 b,f r,V3 c){V3 e=b-a;f L=sqrtf(dot(e,e));if(L<.2f)return;e=e*(1/L);V3 y=norm(UP-e*e.y),s=norm(cross(e,y));int n=max(1,min(26,(int)roundf(L/.48f)));f g=L/n;for(int i=0;i<n;i++){V3 p=a+e*(g*i-.0f),q=a+e*(g*(i+1)+.03f);f r0=r*1.12f,r1=r*.94f;V3 cc=c*(i%3==1?.94f:i%3==2?1.05f:1.f);for(int j=0;j<4;j++){f t0=-.2f+j*(3.5416f/4),t1=-.2f+(j+1)*(3.5416f/4);V3 d0=s*cosf(t0)+y*sinf(t0),d1=s*cosf(t1)+y*sinf(t1);ys_q(p+d0*r0,p+d1*r0,q+d1*r1,q+d0*r1,d0,d1,d1,d0,cc,LINE);kn_u(p+y*(r*.3f),p+d0*r0,p+d1*r0,e*-1,cc*.8f,LINE);if(i==n-1)kn_u(q+y*(r*.3f),q+d0*r1,q+d1*r1,e,cc*.8f,LINE);}}}
