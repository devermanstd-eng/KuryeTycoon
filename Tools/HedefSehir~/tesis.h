// Şehir tesisleri: eczane, banka ve ATM, itfaiye istasyonu, fabrikalar, küçük sanayi atölyesi, meydanlar.
// core.h, yapilar.h, sokak.h, ozel.h, anit.h ve dukkan.h'den sonra include edilir. Her üretici arsanın tamamını (zemini dahil) çizer: u 0..w, v 0..d, sokak v=0 (-v).
// Araçlar modele gömülmez: ts_ar / ts_kamyon yalnız yerini kaydeder (park.h). Adlar ts_ ile başlar. Marka, logo yoktur; levhalar genel addır.
// Zemin levhasının yanı 2,6 m aşağı iner: yamaçta arsanın altı açık kalmaz (OZ yapılarında ETEK kapalıdır).
#pragma once
#include "dukkan.h"
#include "anit.h"
#include "sokak.h"
// ------------------------------------------------------------------ renk ve ortak parçalar
static const V3 TS_YESIL=hx(0x2f8f55),TS_YESILA=hx(0x57c07a),TS_KREM=hx(0xeee6d6),TS_BET=hx(0xb7b0a4),TS_BETK=hx(0x9f998f),TS_CELIK=hx(0xb9bbc0),TS_KOMUR=hx(0x3a3942),TS_SARI=hx(0xe2b040),TS_KIRMIZI=hx(0xa93a30),TS_CAM=hx(0x5f7285),TS_TAS=hx(0xd0c4ad),TS_PALET=hx(0xa98258),TS_PAS=hx(0x8f5a42);
static const f TS_ALT=-2.6f;
static void ts_zemin(const Fr&F,f w,f d,V3 c=DK_ASF,Mat m=ASFALT,V3 yan=OZ_KERB){kn_b(F,.02f,w-.02f,.02f,d-.02f,TS_ALT,DKY,yan*.94f,LINE,KDIK|KU,c,m);}
static void ts_ar(const Fr&F,f u,f v,int yon,int tur=0){pkKayit(F.p(u,v),yon==0?F.U:yon==1?F.V:yon==2?F.U*-1:F.V*-1,tur);} // yön: burnun baktığı yer. 0 +U, 1 +V, 2 -U, 3 -V
static void ts_kamyon(const Fr&F,f u,f v,int yon){ts_ar(F,u,v,yon,22);}
static Fr ts_ayna(const Fr&F,f w){return Fr{F.p(w,0),F.U*-1,F.V};}
// Türkçe harfli yazı: küçük i o u c s g → İ Ö Ü Ç Ş Ğ (harf setinde hazır)
static void ts_yaz(const DkD&D,const char*s,f h,V3 c,bool buyuk=false,f on=0,Mat m=LINE){dk_yaz(D,s,h,c,buyuk,on,0,m);}
// yeşil haç: düzlemde (kollar üst üste binmez) ve iki yüzlü ışıklı kutu
static void ts_hac(const DkD&D,f r,f on,V3 c,Mat m=EMIT){f a=r*.36f;dk_dik(D,-a,a,-r,r,on,c,m);dk_dik(D,-r,-a,-a,a,on,c,m);dk_dik(D,a,r,-a,a,on,c,m);}
static void ts_hacKutu(const Fr&G,f u,f v,f y,f r,f t,int yuz=3){OBJ++;f a=r*.40f,R=r*1.08f;V3 k=TS_YESIL*.62f;if(LOD==2){kn_b(G,u-r*.8f,u+r*.8f,v-t,v+t,y-r*.8f,y+r*.8f,TS_YESILA*.92f,EMIT,KHEP);return;}
 kn_b(G,u-a,u+a,v-t,v+t,y-R,y+R,k,PLAIN,KHEP|KT);kn_b(G,u-R,u-a,v-t,v+t,y-a,y+a,k,PLAIN,KO|KA|KL|KU|KT);kn_b(G,u+a,u+R,v-t,v+t,y-a,y+a,k,PLAIN,KO|KA|KR|KU|KT);
 for(int s=0;s<2;s++)if(yuz>>s&1){Face X=mkFace(G.p(u,v+(s?t:-t)),G.U,G.V*(s?1:-1));DkD D=dk_dz(X,0,y,0);ts_hac(D,r*.94f,.03f,TS_YESILA);if(!LOD){ts_hac(D,r*.72f,.055f,TS_YESIL*.75f,LINE);ts_hac(D,r*.52f,.08f,hx(0xe9f6e4));}}}
// duvardan çıkan (bayrak) haç: X yüzünde u'da, yola dik
static void ts_hacBayrak(const Face&X,f u,f y,f r){Fr G{X.F.p(u,0),X.F.V*-1,X.F.U};if(LOD<2){kn_cb(G.P(0,0,y),G.P(.35f,0,y),.045f,IRON);kn_b(G,0,.06f,-.12f,.12f,y-.22f,y+.22f,IRON,LINE,KHEP);}ts_hacKutu(G,.3f+r,0,y,r,.11f);}
// rampa: (u0 alçak uç → u1 yüksek uç), v0..v1, iki yanı korkuluklu
static void ts_rampa(const Fr&F,f u0,f u1,f v0,f v1,f y0,f y1,V3 c,V3 k,bool ark=true){OBJ++;V3 A=F.P(u0,v0,y0),B=F.P(u1,v0,y1),C=F.P(u1,v1,y1),D=F.P(u0,v1,y0);quad(A,B,C,D,UP,c,KALDIRIM);kn_u(F.P(u0,v0,y0),F.P(u1,v0,y0),B,F.v3()*-1,c*.9f,LINE);kn_u(F.P(u0,v1,y0),F.P(u1,v1,y0),C,F.v3(),c*.9f,LINE);if(LOD==2)return;for(int s=0;s<(ark?2:1);s++){f v=s?v1-.06f:v0+.06f;kn_cb(F.P(u0,v,y0+.95f),F.P(u1,v,y1+.95f),.03f,k);if(!LOD)kn_cb(F.P(u0,v,y0+.55f),F.P(u1,v,y1+.55f),.022f,k);int n=LOD?2:4;for(int i=0;i<=n;i++){f t=i/(f)n,u=u0+(u1-u0)*t;f y=y0+(y1-y0)*t;kn_b(F,u-.03f,u+.03f,v-.03f,v+.03f,y,y+.95f,k,LINE,KDIK);}}}
// kapı: eşik basamağı kaldırımla aynı düzlemde kalmasın diye 3,5 cm yükseltilir
static void ts_kapi(KDuvar&D,f a,f w,f h,V3 c,V3 tas,int tip,int bas,V3 cat,Mat cm,f r=.5f){size_t i0=T.size();kn_kapi(D,a,w,h,c,tas,tip,bas,cat,cm,r);for(size_t i=i0;i<T.size();i++)for(auto&q:T[i].p)if(fabsf(q.y-.16f)<.004f)q.y+=.035f;}
// uzak LOD budaması: i0'dan sonra eklenen, alanı küçük üçgenler atılır (yaprak ve ışıklı yüzey kalır)
static void ts_buda(size_t i0,f a1,f a2){if(!LOD)return;f m=LOD==1?a1:a2;size_t j=i0;for(size_t i=i0;i<T.size();i++){V3 k=cross(T[i].p[1]-T[i].p[0],T[i].p[2]-T[i].p[0]);if(T[i].m==LEAF||(LOD==2&&T[i].m==WOOD)||sqrtf(dot(k,k))*.5f>=m)T[j++]=T[i];}T.resize(j);}
// küçük, hafif ağaç ve dibindeki kare
static void ts_agac(const Fr&F,f u,f v,f h,int tur,f y=0){DkK _k(u,v);OBJ++;int y0=YAPRAK;YAPRAK=1;V3 g=GRN[tur%6]*R(.95f,1.06f);f th=h*.40f,cr=h*.30f;V3 b=F.P(u,v,y);if(LOD==2){R(0,6);kn_b(F,u-h*.03f,u+h*.03f,v-h*.03f,v+h*.03f,y,y+th,hx(0x6d5546),WOOD,KO);anit_tac(b+UP*(th+cr*.95f),{cr*1.3f,cr*1.12f,cr*1.3f},g);YAPRAK=y0;return;}cyl(b,b+UP*(th+cr*.4f),h*.026f+.04f,h*.016f+.03f,5,hx(0x6d5546),PLAIN,false);BLB=0;f bk=LOD==2?1.25f:1.12f;blob(b+UP*(th+cr*.95f),{cr*bk,cr*bk,cr*bk},g);if(LOD<2){f a=R(0,6);BLB=1;YAPRAK=2;blob(b+V3{cosf(a)*cr*.72f,th+cr*.62f,sinf(a)*cr*.72f},{cr*.62f,cr*.55f,cr*.62f},g*.96f);}YAPRAK=y0;}
static void ts_agacKare(const Fr&F,f u,f v,f h,int tur,f y,f a=.8f,V3 c=OZ_KERB){OBJ++;if(LOD<2){V3 t=hx(0x7a6450);kn_b(F,u-a,u+a,v-a,v+a,y-.02f,y+.10f,c,LINE,KHEP);kn_yer(F,u-a+.14f,u+a-.14f,v-a+.14f,v+a-.14f,y+.135f,t,PLAIN);}ts_agac(F,u,v,h,tur,y);}
// park levhası direği, çöp kutusu vb. küçük eşya için ortak direkli levha
static void ts_levha(const Fr&F,f u,f v,f y0,f h,f r,V3 c,int ik,V3 z=DK_KREM){if(LOD==2)return;OBJ++;dk_dir(F,u,v,y0,y0+h,.035f,TS_CELIK);Face X=mkFace(F.p(u,v-.05f),F.U,F.V*-1);oz_pano(X,-r,r,y0+h-2*r,y0+h,.0f,c);if(!LOD){oz_pano(mkFace(F.p(u,v+.05f),F.U,F.V),-r,r,y0+h-2*r,y0+h,0,TS_CELIK);dk_ikon(dk_dz(X,0,y0+h-r,.03f),r*1.5f,ik,0,z);}}
// palet yığını, varil, sandık
static void ts_palet(const Fr&F,f u,f v,f y,int n,V3 yuk,f yh){if(LOD==2){if(yh>1.25f)kn_b(F,u,u+1.2f,v,v+1.f,y,y+n*.15f+yh,yuk,PLAIN,KHEP);return;}if(LOD){kn_b(F,u,u+1.2f,v,v+1.f,y,y+n*.15f,TS_PALET,WOOD,KHEP);}else for(int i=0;i<n;i++){f z=y+i*.15f;kn_b(F,u,u+1.2f,v,v+1.f,z+.10f,z+.15f,TS_PALET,WOOD,i==n-1?KHEP:KDIK);if(n>2)kn_b(F,u+.05f,u+1.15f,v+.05f,v+.95f,z,z+.10f,TS_PALET*.55f,LINE,KDIK);else for(int j=0;j<3;j++)kn_b(F,u+j*.52f,u+j*.52f+.16f,v+.02f,v+.98f,z,z+.10f,TS_PALET*.82f,LINE,KDIK);}
 if(yh>.05f){f z=y+n*.15f;kn_b(F,u+.05f,u+1.15f,v+.05f,v+.95f,z,z+yh,yuk,PLAIN,KHEP,yuk*1.05f,PLAIN);if(!LOD)for(int s=0;s<2;s++){Face X=oz_yuz(F,u+.05f,u+1.15f,v+.05f,v+.95f,s?3:0);f l=s?.9f:1.1f;oz_pano(X,l*.5f-.02f,l*.5f+.02f,z,z+yh,.022f,yuk*.72f);if(yh>.7f)oz_pano(X,0,l*.5f-.02f,z+yh*.5f-.02f,z+yh*.5f+.02f,.022f,yuk*.72f);}}}
static void ts_varil(const Fr&F,f u,f v,f y,V3 c){if(LOD==2)return;oz_sil(F,u,v,y,y+.88f,.29f,.29f,8,c);if(!LOD)for(int i=0;i<2;i++)oz_sil(F,u,v,y+.27f+i*.3f,y+.31f+i*.3f,.315f,.315f,8,c*.85f,PLAIN,false);}
// dış ünite (X yüzünde), sayaç kutusu
static void ts_dis(const Face&X,f u,f y){if(LOD==2)return;OBJ++;kn_b(X.F,u,u+.95f,-.48f,-.10f,y,y+.68f,hx(0xdad5ca),LINE,KHEP|KT);if(LOD)return;Face Y=mkFace(X.F.p(0,-.48f),X.F.U,X.F.V*-1);dk_elips(dk_dz(Y,u+.36f,y+.34f,.022f),0,0,.27f,.27f,0,TS_KOMUR,9);for(int i=0;i<2;i++)kn_b(X.F,u+.1f+i*.7f,u+.16f+i*.7f,-.46f,0,y-.07f,y,IRON,LINE,KO|KL|KR);}
// ------------------------------------------------------------------ ECZANE 16 x 14 (köşe) ve 8 x 12 (sıra)
// iç mekân: arka duvarda kutu dolu raflar, haçlı tezgâh, orta raflar (yalnız yakında). y: döşeme kotu, dis: camekânlı yan yüz var mı
static void ts_ecz_ic(const Fr&F,f u0,f u1,f v0,f v1,f y,f h){if(LOD)return;DkK _k(u0,v0);OBJ++;f e=.24f;u0+=e;u1-=e;v0+=e;v1-=e;f w=u1-u0;V3 zem=hx(0xd9d3c4),du=hx(0xefe2c4),kr=hx(0xf6efdc);
 oz_yer(F,u0,u1,v0,v1,y,zem,EMIT);V3 a[4]={F.P(u0,v0,0),F.P(u1,v0,0),F.P(u1,v1,0),F.P(u0,v1,0)},n[4]={F.v3(),F.u3()*-1,F.v3()*-1,F.u3()};for(int i=1;i<4;i++){int j=(i+1)&3;quad(a[i]+UP*y,a[j]+UP*y,a[j]+UP*h,a[i]+UP*h,n[i],i==2?du:du*.93f,EMIT);}
 // arka raflar
 static const V3 K[]={hx(0xc9604a),hx(0xe0b04c),hx(0x5f9a6e),hx(0x4f83a6),hx(0xe9e2d2),hx(0xd98f9a),hx(0x7f8f98)};int m=max(3,(int)(w/1.15f));f g=w/m;kn_b(F,u0,u1,v1-.34f,v1-.02f,y,y+2.35f,kr,EMIT,KO|KU);for(int i=0;i<m;i++){f p=u0+g*i+.05f,q=u0+g*(i+1)-.05f;VtM _m(EMIT);KH kk{i*53+7};for(int r=0;r<5;r++){f z=y+.12f+r*.44f;quad(F.P(p,v1-.345f,z),F.P(q,v1-.345f,z),F.P(q,v1-.345f,z+.4f),F.P(p,v1-.345f,z+.4f),F.v3()*-1,hx(0xbfa882),EMIT);vt_b(F,p-.03f,q+.03f,v1-.52f,v1-.34f,z-.03f,z,kr,EMIT,KO|KU|KT,.01f);int m2=max(3,(int)((q-p)/.17f));for(int e=0;e<m2;e++){if(kk.sans(.1f,r,e))continue;f x=p+(q-p)*(e+.5f)/m2;V3 c2=K[kk.sec(7,r+9,e/2)];if((r+e/3)%3==1)vt_sise(F.P(x,v1-.43f,z),.045f,.25f,c2,VT_KR,6);else vt_b(F,x-.065f,x+.065f,v1-.5f,v1-.38f,z,z+.2f+.12f*kk(r+20,e),c2,EMIT,KO|KU|KR,.012f,1);}}}
 // tezgâh: önünde yeşil haç, üstünde kasa
 f t0=u0+w*.30f,t1=u0+w*.78f,z=v1-1.55f;dk_kut(F,t0,t1,z,z+.6f,y,y+1.05f,kr,hx(0xcfae80));Face X=mkFace(F.p((t0+t1)/2,z),F.U,F.V*-1);ts_hac(dk_dz(X,0,y+.55f,0),.36f,.03f,TS_YESIL);oz_pano(X,-(t1-t0)/2,(t1-t0)/2,y,y+.12f,.03f,TS_YESIL,EMIT);for(int i=0;i<2;i++)dk_kut(F,t0+.5f+i*(t1-t0-1.4f),t0+.9f+i*(t1-t0-1.4f),z+.12f,z+.42f,y+1.05f,y+1.38f,TS_KOMUR,TS_KOMUR);
 // vitrin yanında alçak gondollar
 VtM _m(EMIT);int k=max(1,(int)(w/3.2f));if(v1-v0>4.2f)for(int i=0;i<k;i++){f u=u0+w*(i+.5f)/k;vt_gondol(F,u-.55f,u+.55f,v0+.8f,v0+1.6f,y,1.25f,kr,KH{i*37+11});}}
// nöbetçi eczane kutusu: ışıklı liste + başlık
static void ts_nobet(const Face&X,f u,f y,f en=.8f,f boy=1.0f){if(LOD==2)return;OBJ++;kn_b(X.F,u,u+en,-.10f,0,y,y+boy,TS_YESIL*.7f,LINE,KYUZ);Face Y=mkFace(X.F.p(0,-.10f),X.F.U,X.F.V*-1);oz_pano(Y,u+.05f,u+en-.05f,y+.05f,y+boy-.27f,.025f,hx(0xf4efdd),EMIT);oz_pano(Y,u+.05f,u+en-.05f,y+boy-.23f,y+boy-.05f,.025f,hx(0xd0503f),EMIT);if(LOD)return;ts_yaz(dk_dz(Y,u+en/2,y+boy-.19f,.05f),"ON DUTY",min(.11f,(en-.16f)/dk_yazEn("ON DUTY",1.f)),hx(0xf8f2e2));for(int i=0;i<4;i++)oz_pano(Y,u+.12f,u+en-(i%3==1?.34f:.16f),y+.14f+i*.13f,y+.19f+i*.13f,.05f,i==3?TS_YESIL:hx(0x6f7a78));}
static void ts_eczane(const Fr&F,f w,f d,int k){k%=3;OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);const f zk=.46f,u0=.8f,u1=15.2f,v0=6.5f,v1=13.1f,l=u1-u0,dl=v1-v0;
 static const V3 DV[]={hx(0xe9e3d5),hx(0xc7a877),hx(0xa3634e)};V3 dv=DV[k];Mat dm=k==0?STUCCO:BRICK;V3 ce=k==1?TRIM:TS_KOMUR,ys=TS_YESIL;f kh=k==1?3.75f:3.7f,ph=k==1?0:k==0?.95f:.75f;
 // kaldırım: arkada tam boy, sağ önde meydancık; sol önde üç park gözü
 dk_ada(F,.12f,w-.12f,5.02f,d-.12f,.3f,OZ_KAL,KALDIRIM);dk_ada(F,8.5f,w-.12f,.2f,5.0f,.7f,OZ_KAL,KALDIRIM);dk_gozU(F,.25f,4.85f,.75f,3,1,0,2.5f,false);for(int i=0;i<3;i++){ts_ar(F,2.f+i*2.5f,2.6f,1,0);if(LOD<2)kn_b(F,1.2f+i*2.5f,2.8f+i*2.5f,4.62f,4.78f,DKY,.17f,TS_BET,LINE,KHEP);}
 // gövde
 DkG g{u0,u1,v0,v1,kh,ph,dv,dm,ce,k==2?TRIM:ys};f yb=zk+.32f,yt=3.05f;DkO kp(9.05f,11.05f,zk,yt,1,2,false,ys);kp.dr=.3f;
 vector<DkO> on={{.45f,4.35f,yb,yt,0,3},{4.75f,8.65f,yb,yt,0,3},kp,{11.45f,13.95f,yb,yt,0,2}},ar={{1.2f,2.15f,.16f,2.35f,2,1,false,ys*.8f},{4.4f,5.6f,1.9f,2.7f,3,1},{8.6f,9.8f,1.9f,2.7f,3,1}},so={{2.6f,3.8f,1.9f,2.7f,3,1}},sa={{.45f,3.3f,yb,yt,0,2}};if(k==1)ar.push_back({12.3f,13.3f,.16f,2.35f,2,1,false,hx(0x6d4a36)});
 const vector<DkO>*o4[4]={&on,&ar,&so,&sa};for(int s=0;s<4;s++)dk_duvar(oz_yuz(F,u0,u1,v0,v1,s),s<2?l:dl,kh+ph,dv,dm,*o4[s],ce);if(k!=1)dk_cati(F,u0,u1,v0,v1,kh,ph,dv,g.band);ts_ecz_ic(F,u0,u1,v0,v1,zk-.03f,3.3f);
 Face X=dk_y(F,g,0),S=dk_y(F,g,3),A=dk_y(F,g,1),L=dk_y(F,g,2);OBJ++;if(LOD<2)oz_silme(F,u0,u1,v0,v1,0,.42f,.05f,k==0?hx(0x9d978c):TS_TAS*.92f,k==0?LINE:STONE);
 // sahanlık, basamak, rampa
 V3 bt=TS_TAS;kn_b(F,9.f,13.f,5.1f,v0-.05f,0,zk,bt,LINE,KYUZ);if(LOD<2){kn_b(F,9.6f,12.4f,4.78f,5.1f,0,.36f-.05f,bt*.97f,LINE,KYUZ);}ts_rampa(F,4.6f,9.f,5.25f,6.2f,DKK+.01f,zk,bt*.98f,hx(0x8d9399));if(LOD<2){kn_korkuluk(F.P(12.95f,5.15f,zk),F.P(12.95f,v0-.1f,zk),.95f,hx(0x8d9399),.6f);kn_korkuluk(F.P(12.5f,5.15f,zk),F.P(12.95f,5.15f,zk),.95f,hx(0x8d9399),.4f);kn_korkuluk(F.P(9.05f,5.15f,zk),F.P(9.5f,5.15f,zk),.95f,hx(0x8d9399),.4f);}
 if(!LOD)kn_yer(F,9.3f,10.9f+.8f,5.6f,6.25f,zk+.03f,TS_YESIL*.55f,PLAIN); // paspas
 // tabela bandı
 OBJ++;f b0=3.12f,b1=k==0?4.35f:k==1?3.72f:4.1f;
 if(k==0){f s=.55f;kn_b(F,u0-.02f,u1+s,v0-s,v0+.02f,b0,b1-.25f,ys,LINE,KDIK|KT|KU);kn_b(F,u1,u1+s,v0+.02f,v0+4.2f,b0,b1-.25f,ys,LINE,KA|KR|KT|KU);if(LOD<2){kn_b(F,8.4f,13.9f,v0-2.0f,v0-s,b0+.18f,b0+.42f,TS_KREM,LINE,KHEP|KT);for(int i=0;i<2;i++)oz_sil(F,8.75f+i*4.8f,v0-1.75f,zk*0+DKK,b0+.18f,.07f,.07f,7,TS_CELIK);}Face Y=mkFace(F.p(u0,v0-s),F.U,F.V*-1);oz_pano(Y,0,l+s,b0+.03f,b0+.10f,.03f,hx(0xe9f6e4),EMIT);ts_yaz(dk_dz(Y,4.6f,b0+.24f,.04f),"PHARMACY",.56f,hx(0xf6f1e2),true,0,EMIT);if(LOD==0){ts_hac(dk_dz(Y,1.55f,b0+.52f,.04f),.30f,0,hx(0xf6f1e2));Face Q=mkFace(F.p(u1+s,v0),F.V,F.U);ts_yaz(dk_dz(Q,1.9f,b0+.26f,.04f),"PHARMACY",.46f,hx(0xf6f1e2),false,0,EMIT);}
  // düşey ahşap lataların taradığı sağır parça
  if(!LOD)for(int i=0;i<12;i++)kn_b(L.F,3.95f+i*.21f,4.05f+i*.21f,-.07f,0,.5f,kh+ph-.1f,DK_AHS,WOOD,KO|KL|KR);else if(LOD==1)oz_pano(L,3.95f,6.4f,.5f,kh+ph-.1f,.05f,mix(DK_AHS,dv,.4f),WOOD);}
 else{kn_b(X.F,.2f,l-.2f,-.18f,0,b0+.02f,b1,k==1?ys*.72f:TS_KOMUR,LINE,KYUZ|KT);Face Y=mkFace(X.F.p(0,-.18f),X.F.U,X.F.V*-1);ts_yaz(dk_dz(Y,k==1?4.55f:5.f,b0+(k==1?.12f:.2f),.03f),"PHARMACY",k==1?.36f:.56f,hx(0xf3ecd6),true,0,EMIT);if(k==1&&!LOD){for(int i=0;i<2;i++)ts_hac(dk_dz(Y,i?6.35f:2.75f,b0+.31f,.03f),.2f,0,TS_YESILA);kn_b(X.F,.1f,l-.1f,-.27f,0,b1,b1+.09f,TRIM,LINE);}
  kn_b(S.F,.2f,3.6f,-.18f,0,b0+.02f,b1,k==1?ys*.72f:TS_KOMUR,LINE,KYUZ|KT);}
 // tenteler
 if(k!=0)for(int i=0;i<3;i++){static const f p[]={.4f,4.7f,11.4f},q[]={4.4f,8.7f,14.f};awning(X.F,p[i],q[i],.05f,1.15f,3.1f,2.62f,.2f,k==1?ys:hx(0xe6dfce),k==1?AWN:PLAIN);}
 // nöbetçi penceresi + kutu, bayrak haç
 ts_nobet(X,8.75f-.05f,1.15f,.32f,.01f);ts_nobet(S,3.55f,1.25f,.95f,1.15f);if(LOD<2){kn_b(S.F,4.75f,5.5f,-.06f,0,1.25f,1.95f,TS_KOMUR,LINE,KYUZ);if(!LOD){Face Y=mkFace(S.F.p(0,-.06f),S.F.U,S.F.V*-1);oz_pano(Y,4.82f,5.43f,1.32f,1.88f,.025f,DK_IC,EMIT);oz_pano(Y,5.1f,5.15f,1.32f,1.88f,.05f,TS_KOMUR);kn_b(S.F,4.7f,5.55f,-.26f,0,1.17f,1.25f,TS_CELIK,LINE);dk_aplik(S,5.12f,2.6f);}}
 if(k!=2)ts_hacBayrak(X,l-.12f,k==0?5.05f:4.9f,.62f);
 if(k==0){ // çatı üstünde haç kulesi, klima
  OBJ++;f a=u1-3.2f;kn_b(F,a,a+2.3f,v0+.5f,v0+2.f,kh+.02f,6.3f,dv*.97f,STUCCO,KHEP,ys,LINE);ts_hacKutu(F,a+1.15f,v0+.3f,5.35f,.72f,.12f,1);dk_klima(F,u0+3.f,v0+3.4f,kh,2.4f,1.4f,1.15f);dk_mantar(F,u0+7.f,v0+4.5f,kh);dk_panel(F,u0+6.2f,u0+10.4f,v0+1.f,2,kh);}
 else if(k==1){ // üst kat konut
  f y0=kh,H=kh+2.95f;OBJ++;V3 us=hx(0xe6dcc6);if(LOD<2)oz_silme(F,u0,u1,v0,v1,y0-.02f,y0+.2f,.1f,TRIM);KPen p;p.st=0;p.len=3;p.hafif=false;kn_govde(F,u0,u1,v0,v1,y0,H,us,STUCCO,[&](KDuvar&D,int s){if(s==0){for(int i=0;i<4;i++){if(i==2){KPen q=p;q.den=false;kn_pen(D,8.0f,y0+.12f,2.1f,2.2f,[&]{KPen z=q;z.st=2;return z;}(),h(1,i));continue;}f c=i<2?1.9f+i*3.4f:12.6f;kn_pen(D,c-.6f,y0+.85f,1.2f,1.5f,p,h(1,i));kn_kepenk(D,c-.6f,y0+.85f,1.2f,1.5f,hx(0x3f6b5a));if(i<2)kn_ciceklik(D,c-.6f,y0+.85f,1.2f,h.alt(5+i));}}else{int n=s==1?4:2;for(int i=0;i<n;i++)kn_pen(D,D.l*(i+.5f)/n-.55f,y0+.9f,1.1f,1.4f,p,h(2+s,i));}if(!LOD){kn_boru(D.F,.25f,.2f,H-.1f);if(s==1)kn_boru(D.F,D.l-.3f,.2f,H-.1f);}});
  kn_balkon(X.F,7.6f,10.5f,y0+.1f,1.15f,0,IRON,TRIM,h.alt(9),1);kn_kirma(F,u0,u1,v0,v1,H,2.35f,TIL[1],TILE,.5f);kn_baca(F,u0+3.2f,v0+3.9f,H+.6f,H+3.1f,.7f,1.2f,3,hx(0xc7a877),BRICK,h.alt(3),H+1.7f);kn_canak(A.F,3.2f,-.35f,H-.9f);}
 else{ // köşe kulesi: cam ve tuğla, üstünde iki yüzlü haç
  OBJ++;f a=u1-3.1f,H=6.4f;kn_govde(F,a,u1+.12f,v0-.12f,v0+3.2f,kh+ph-.35f,H,dv*.94f,BRICK,[&](KDuvar&D,int s){D.serit(H-.35f,H-.1f,TRIM);},0,0);kn_duzcati(F,a,u1+.12f,v0-.12f,v0+3.2f,H-.3f,.3f,dv,TRIM);for(int s=0;s<4;s+=3){Face Y=oz_yuz(F,a,u1+.12f,v0-.12f,v0+3.2f,s);DkD D=dk_dz(Y,1.62f,5.2f,.0f);if(LOD==2){dk_dik(D,-.7f,.7f,-.7f,.7f,.09f,TS_YESILA*.9f,EMIT);continue;}ts_hacKutu(Y.F,1.62f,-.12f,5.15f,.72f,.1f,1);}dk_klima(F,u0+2.4f,v0+3.6f,kh,2.4f,1.4f,1.15f);oz_isiklik(F,u0+6.4f,v0+2.4f,kh,1.8f,1.8f);dk_mantar(F,u0+9.f,v0+5.f,kh);if(!LOD)for(int i=0;i<4;i++)kn_b(X.F,(i<2?.05f+i*4.35f:i==2?8.72f:14.05f),(i<2?.4f+i*4.35f:i==2?9.0f:14.35f),-.09f,0,.42f,3.1f,dv*.9f,BRICK,KO|KL|KR);}
 // arka ve yan servis: dış üniteler, sayaç, çöp, yağmur borusu
 for(int i=0;i<2;i++)ts_dis(A,6.2f+i*1.15f,2.35f);if(LOD<2){kn_b(A.F,10.6f,11.3f,-.2f,0,.9f,1.8f,hx(0x8f9296),LINE,KYUZ);dk_kova(F,1.7f,v1+.42f,hx(0x4c6b52));if(k!=1)kn_boru(Fr{A.F.p(0,0),A.F.U,A.F.V},l-.3f,.2f,kh+ph-.1f);}
 // önde: totem haç, bank, saksı, ağaç, bisiklet demiri
 {f x=14.6f,z=1.5f;OBJ++;if(LOD<2)kn_b(F,x-.4f,x+.4f,z-.3f,z+.3f,0,.42f,TS_BET,LINE,KHEP);kn_b(F,x-.11f,x+.11f,z-.1f,z+.1f,0,3.0f,TS_KOMUR,LINE,KDIK);ts_hacKutu(F,x,z,3.75f,.78f,.13f);if(!LOD){kn_b(F,x-.55f,x+.55f,z-.07f,z+.07f,2.3f,2.75f,TS_YESIL,LINE,KHEP|KT);Face Y=mkFace(F.p(x,z-.07f),F.U,F.V*-1),Z=mkFace(F.p(x,z+.07f),F.U,F.V);dk_yaz(dk_dz(Y,0,2.42f,.025f),"24",.22f,DK_KREM);dk_yaz(dk_dz(Z,0,2.42f,.025f),"24",.22f,DK_KREM);}}
 ts_agacKare(F,9.35f,1.5f,3.5f,k+1,DKK,.7f);if(LOD<2){sk_bank(Fr{F.p(12.1f,1.3f),F.U,F.V},k);dk_bisiklet(F,11.3f,3.5f,3);dk_kova(F,13.6f,1.35f,TS_KOMUR);}
 for(int i=0;i<2;i++)dk_agacsaksi(F,i?12.6f:8.75f,i?5.9f:4.6f,i?hx(0x5a5860):hx(0x5a5860),i?zk:DKK);dk_cit(F,.35f,.75f,6.9f,12.9f,.9f,k);
 ts_levha(F,.5f,5.3f,DKK,2.3f,.26f,DK_MAVI,DKI_P);}
static void ts_eczane_sira(const Fr&F,f w,f d,int k){k%=2;OBJ++;KH h=kn_tohum();static const DkV V[]={{hx(0x2f6b4a),hx(0xe9e3d2),DKI_YAPRAK,"",0,1,TS_YESIL,true,2,hx(0xf0e9cf)},{hx(0xe4ded0),TS_YESIL,DKI_YAPRAK,"",2,0,TS_YESIL,false,2,hx(0xe9f6e4)}};static const DkU U[]={{3,hx(0xb98c68),BRICK,1,1,hx(0x69707d),SLATE,TRIM,hx(0xe0b04c),3,false},{3,hx(0xe2dac8),STUCCO,2,0,hx(0x69707d),SLATE,hx(0xeee8da),hx(0xd98a9a),3,false}};
 const DkV&s=V[k];const DkU&u=U[k];f v1=d-2.f;kn_b(F,.02f,w-.02f,.02f,DKV+.3f,TS_ALT,DKK-.02f,OZ_KERB,LINE,KO|KL|KR|KU,OZ_KAL,KALDIRIM);kn_b(F,.02f,w-.02f,DKV+.3f,d-.05f,TS_ALT,DKY+.05f,OZ_KERB,LINE,KA|KL|KR|KU,DK_BET,PAVE);dk_vitrin(oz_yuz(F,0,w,DKV,v1,0),w,s,u.c,u.m);dk_ustkat(F,w,DKV,v1,u);ts_ecz_ic(F,0,w,DKV,DKV+5.2f,.2f,3.1f);dk_arka(F,w,v1,d,DKG+3.05f*(u.kat-1),u.c,u.m,s.a,false,DKV);
 Face X=mkFace(F.p(0,DKV),F.U,F.V*-1);DkD D=dk_dz(X,w*.5f+.35f,3.16f,.19f);ts_yaz(D,"PHARMACY",.46f,s.yz,true,0,EMIT);if(LOD<2)ts_hac(dk_dz(X,w*.5f-1.75f,3.39f,.19f),.27f,0,TS_YESILA);ts_hacBayrak(X,k?.45f:w-.45f,4.75f,.52f);if(k&&LOD<2)oz_pano(X,.1f,w-.1f,3.0f,3.07f,.19f,TS_YESILA,EMIT);
 ts_nobet(X,k?w-.40f+.03f:.06f,1.2f,.34f,.7f);if(k)ts_dis(X,.7f,4.15f-.02f);ts_dis(oz_yuz(F,0,w,DKV,v1,1),1.2f,4.3f);if(LOD<2){f yp=w-1.1f;dk_agacsaksi(F,yp-1.15f,DKV-.42f,k?TS_KOMUR:hx(0xb0664a));sk_bank(Fr{F.p(2.6f,DKV-.6f),F.U*-1,F.V*-1},0);dk_kova(F,.5f,.6f,TS_KOMUR);}}
// ------------------------------------------------------------------ BANKA 18 x 15 ve sokak ATM'leri 1,6 x 1,2
// makine yüzü: X düzleminde u ortada, y ayak kotu. Paslanmaz ön, ışıklı ekran, tuş takımı, kart ve para yuvası, üstte ışık bandı (en 0,98)
static void ts_atmyuz(const Face&X,f u,f y,V3 c,V3 vurgu){OBJ++;const Fr&G=X.F;V3 cl=hx(0xc9ccd0),ko=hx(0x2c2f38),ek=hx(0x7fc3dd);
 if(LOD==2){oz_pano(X,u-.45f,u+.45f,y+.6f,y+1.95f,.09f,mix(cl,c,.35f),PLAIN);return;}
 if(LOD==1){oz_pano(X,u-.45f,u+.45f,y+.45f,y+1.8f,.05f,cl);oz_pano(X,u-.27f,u+.2f,y+1.18f,y+1.6f,.08f,ek,EMIT);oz_pano(X,u-.45f,u+.45f,y+1.8f,y+2.05f,.08f,vurgu,EMIT);kn_b(G,u-.34f,u+.34f,-.2f,0,y+.86f,y+.96f,ko,LINE,KO|KU);return;}
 oz_pano(X,u-.45f,u+.45f,y+.42f,y+1.8f,.03f,cl);for(int s=0;s<2;s++)kn_b(G,s?u+.45f:u-.49f,s?u+.49f:u-.45f,-.26f,0,y+.8f,y+2.08f,c,LINE,KHEP); // gizlilik kanatları
 kn_b(G,u-.45f,u+.45f,-.22f,0,y+1.86f,y+2.08f,c,LINE,KO|KU|KT);{Face Y=mkFace(G.p(0,-.22f),G.U,G.V*-1);oz_pano(Y,u-.4f,u+.4f,y+1.9f,y+2.04f,.02f,vurgu,EMIT);}oz_pano(X,u-.4f,u+.4f,y+1.72f,y+1.79f,.055f,hx(0xf6f2df),EMIT);
 oz_pano(X,u-.33f,u+.17f,y+1.16f,y+1.64f,.055f,ko);oz_pano(X,u-.29f,u+.13f,y+1.2f,y+1.6f,.08f,ek,EMIT);oz_pano(X,u-.26f,u+.1f,y+1.5f,y+1.57f,.105f,hx(0xf4f7f2),EMIT);for(int i=0;i<3;i++)oz_pano(X,u-.26f+(i&1)*.2f,u-.1f+(i&1)*.2f,y+1.24f+i/2*.1f+(i==2?.0f:0),y+1.3f+i/2*.1f,.105f,i?hx(0x2f6f9c):vurgu,EMIT);
 // yan sütun: kart yuvası (yeşil ışık), temassız, fiş
 oz_pano(X,u+.22f,u+.4f,y+1.42f,y+1.6f,.055f,ko);oz_pano(X,u+.25f,u+.37f,y+1.49f,y+1.53f,.08f,hx(0x8be08f),EMIT);oz_pano(X,u+.22f,u+.4f,y+1.26f,y+1.34f,.055f,ko);oz_pano(X,u+.24f,u+.38f,y+1.12f,y+1.2f,.055f,hx(0x3f6ea6));
 // eğik tuş rafı
 {V3 A=G.P(u-.34f,-.24f,y+.86f),B=G.P(u+.34f,-.24f,y+.86f),C=G.P(u+.34f,-.03f,y+1.04f),D=G.P(u-.34f,-.03f,y+1.04f);V3 n=norm(cross(B-A,D-A));if(n.y<0)n=n*-1;quad(A,B,C,D,n,hx(0x9fa3a8),LINE);quad(A,B,G.P(u+.34f,-.24f,y+.78f),G.P(u-.34f,-.24f,y+.78f),G.v3()*-1,hx(0x8a8e94),LINE);for(int s=0;s<2;s++){f q=s?u+.34f:u-.34f;quad(G.P(q,-.24f,y+.78f),G.P(q,0,y+.78f),G.P(q,-.03f,y+1.04f),G.P(q,-.24f,y+.86f),G.u3()*(s?1:-1),hx(0x8a8e94),LINE);}
  V3 U=B-A,W=D-A,o=n*.025f;auto tus=[&](f a0,f a1,f b0,f b1,V3 k,f z){V3 q=o*z;quad(A+U*a0+W*b0+q,A+U*a1+W*b0+q,A+U*a1+W*b1+q,A+U*a0+W*b1+q,n,k,LINE);};tus(.24f,.66f,.08f,.92f,ko,1);for(int r=0;r<4;r++)for(int i=0;i<3;i++)tus(.28f+i*.12f,.37f+i*.12f,.13f+r*.2f,.28f+r*.2f,i==2&&r==0?hx(0x57a05f):i==0&&r==0?hx(0xc9483c):hx(0xd9dbdc),1.9f);}
 oz_pano(X,u-.3f,u+.3f,y+.56f,y+.68f,.055f,ko);oz_pano(X,u-.26f,u+.26f,y+.59f,y+.61f,.08f,hx(0x8be08f),EMIT);} // para yuvası
// köşeli sikke arması (genel): yüzde halka + üç çubuk
static void ts_sikke(const Face&X,f u,f y,f r,f on,V3 a,V3 b){oz_disk(X,u,y,r,LOD?10:18,on,a);if(LOD==2)return;oz_disk(X,u,y,r*.8f,LOD?10:18,on+.03f,b);for(int i=0;i<3;i++){f h=r*(.32f+.16f*i);oz_pano(X,u-r*.42f+i*r*.3f,u-r*.2f+i*r*.3f,y-r*.42f,y-r*.42f+h,on+.06f,a);}}
// klasik sütun: kare kaide, bilezik, gövde (yukarı incelen), başlık
static void ts_sutun(const Fr&F,f u,f v,f y0,f y1,f r,V3 c,int n=10){if(LOD==2){oz_sil(F,u,v,y0,y1,r*1.05f,r,4,c,PLAIN,false);return;}kn_b(F,u-r*1.4f,u+r*1.4f,v-r*1.4f,v+r*1.4f,y0,y0+.2f,c*.96f,LINE,KHEP);oz_sil(F,u,v,y0+.2f,y0+.38f,r*1.25f,r*1.08f,n,c);oz_sil(F,u,v,y0+.38f,y1-.42f,r,r*.84f,n,c,PLAIN,false);oz_sil(F,u,v,y1-.42f,y1-.2f,r*.88f,r*1.25f,n,c*.98f);kn_b(F,u-r*1.4f,u+r*1.4f,v-r*1.4f,v+r*1.4f,y1-.2f,y1,c,LINE,KHEP|KT);}
static void ts_banka_ic(const Fr&F,f u0,f u1,f v0,f v1,f y,f h,V3 c){if(LOD)return;DkK _k(u0,v0);OBJ++;f e=.24f;u0+=e;u1-=e;v0+=e;v1-=e;f w=u1-u0;V3 du=hx(0xf0e2c2);oz_yer(F,u0,u1,v0,v1,y,hx(0xcdbfa4),EMIT);V3 a[4]={F.P(u0,v0,0),F.P(u1,v0,0),F.P(u1,v1,0),F.P(u0,v1,0)},n[4]={F.v3(),F.u3()*-1,F.v3()*-1,F.u3()};for(int i=1;i<4;i++){int j=(i+1)&3;quad(a[i]+UP*y,a[j]+UP*y,a[j]+UP*h,a[i]+UP*h,n[i],i==2?du:du*.93f,EMIT);}
 f z=v1-1.3f;dk_kut(F,u0+.5f,u1-.5f,z,z+.6f,y,y+1.1f,hx(0xa87848),hx(0xe6d2a8));int m=max(2,(int)(w/2.2f));for(int i=0;i<m;i++){f p=u0+.5f+(w-1)*(i+.5f)/m;dk_kut(F,p-.5f,p+.5f,z+.15f,z+.2f,y+1.1f,y+1.9f,hx(0xbfd8da),hx(0xbfd8da));dk_kut(F,p-.34f,p+.34f,v1-.12f,v1-.05f,y+2.1f,y+2.45f,c,c);dk_kut(F,p-.2f,p+.2f,z+.32f,z+.45f,y+1.1f,y+1.42f,TS_KOMUR,TS_KOMUR);}
 for(int i=0;i<4;i++){f p=u0+w*.3f+i*w*.13f;dk_kut(F,p-.04f,p+.04f,v0+1.2f,v0+1.28f,y,y+.95f,hx(0xc79a3e),hx(0xc79a3e));if(i<3)dk_kut(F,p+.04f,p+w*.13f-.04f,v0+1.22f,v0+1.26f,y+.82f,y+.88f,c,c);}}
// direkli küçük bayrak (1,5 x 1): dalgalı, iki yüzlü; kaidesi yerde
static void ts_bayrak(const Fr&F,f u,f v,f h,V3 a,V3 b,f y=0,f en=1.5f){if(LOD==2)return;OBJ++;kn_b(F,u-.16f,u+.16f,v-.16f,v+.16f,y,y+.3f,TS_BET,LINE,KHEP);oz_sil(F,u,v,y+.3f,y+h,.06f,.035f,6,hx(0xe4e2dc),PLAIN,true);f z=y+h-.12f,b0=en*.66f;if(!LOD){vt_kure(F.P(u,v,y+h+.03f),.06f,.06f,10,hx(0xd6ab4e));vt_bayrak(F.P(u+.05f,v,z),F.u3(),F.v3(),en,b0,{a,b,a},false,u*1.7f);return;}int n=LOD?1:3;for(int i=0;i<n;i++){auto P=[&](int j,f q){f t=j/(f)n;return F.P(u+.06f+en*t,v+(LOD?0:sinf(t*5.f)*.1f),z-q*b0-t*.1f);};for(int r=0;r<(LOD?1:3);r++){f q0=LOD?0:r/3.f,q1=LOD?1:(r+1)/3.f;oz_levha(P(i,q1),P(i+1,q1),P(i+1,q0),P(i,q0),F.v3()*-1,r==1?b:a);}}}
static void ts_banka(const Fr&F,f w,f d,int k){
 k%=2;OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 const f u0=.8f,u1=17.2f,v0=7.1f,v1=13.8f,l=u1-u0,dl=v1-v0,zk=.52f;
 V3 tas=k?hx(0xcfc3ae):hx(0xdccfb4),kr=hx(0xece4d2),ana=k?hx(0x1f6a78):hx(0x27406b),alt=k?hx(0xe2823c):hx(0xd9a94a);
 // zemin: arkada tam boy kaldırım, solda meydancık, sağda iki park gözü
 dk_ada(F,.12f,w-.12f,5.02f,d-.12f,.3f,OZ_KAL,KALDIRIM);dk_ada(F,.12f,12.4f,.2f,5.f,.7f,OZ_KAL,KALDIRIM);
 dk_gozU(F,.25f,4.85f,12.7f,2,1,0,2.5f,false);for(int i=0;i<2;i++){ts_ar(F,13.95f+i*2.5f,2.6f,1,0);if(LOD<2)kn_b(F,13.15f+i*2.5f,14.75f+i*2.5f,4.62f,4.78f,DKY,.17f,TS_BET,LINE,KHEP);}
 if(!LOD){ // meydancıkta koyu taş kuşak
  V3 c=hx(0x958a7e);for(int i=0;i<2;i++)kn_yer(F,5.1f+i*7.f,5.3f+i*7.f,.5f,4.9f,DKK+.03f,c,LINE);kn_yer(F,.9f,5.1f,2.4f,2.6f,DKK+.03f,c,LINE);}
 f gu=8.7f; // giriş ekseni
 if(k==0){ // ------------ klasik taş şube: sütunlu revak, üçgen alınlık, kemerli yüksek pencereler
  const f H=7.7f,g=gu-u0;
  KPen p;p.st=2;p.dog=hx(0x3a4a48);p.tas=kr;p.len=1;p.kem=.62f;p.perde=false;KPen q;q.st=3;q.dog=p.dog;q.tas=kr;q.len=1;q.perde=false;
  kn_govde(F,u0,u1,v0,v1,0,H,tas,STONE,[&](KDuvar&D,int s){
   if(s==0){ // solda üstte pencere (altında ATM), sağda iki kemerli
    for(int i=0;i<2;i++){f c=1.45f+i*1.85f;kn_pen(D,c-.5f,4.15f,1.f,1.55f,p,h(1,i));}
    for(int i=0;i<2;i++){f c=l-3.35f+i*2.05f;kn_pen(D,c-.6f,1.55f,1.2f,3.5f,p,h(2,i));}
    D.del(g-1.f,g+1.f,zk,4.3f);
   }else if(s==1){for(int i=0;i<5;i++){f c=l*(i+.5f)/5;if(i==3){ts_kapi(D,c-.55f,1.1f,2.2f,hx(0x3a4a48),kr,6,0,ana,LINE,.3f);continue;}kn_pen(D,c-.45f,1.7f,.9f,1.5f,q,h(3,i));}for(int i=0;i<5;i++)kn_pen(D,l*(i+.5f)/5-.45f,4.7f,.9f,1.3f,q,h(4,i));}
   else for(int i=0;i<3;i++){f c=dl*(i+.5f)/3;kn_pen(D,c-.55f,1.55f,1.1f,3.5f,p,h(5+s,i));}
   D.silme(6.35f,6.55f,.09f,kr,.09f);
  });
  if(LOD<2){oz_silme(F,u0,u1,v0,v1,0,.95f,.1f,tas*.88f,STONE);}
  oz_silme(F,u0,u1,v0,v1,H-.28f,H,.28f,kr);if(LOD<2)oz_silme(F,u0,u1,v0,v1,H-.5f,H-.28f,.14f,kr*.95f);
  // parapet: korkuluklu (balüstrat) ön, dolu yan
  dk_cati(F,u0,u1,v0,v1,H-.1f,1.f,tas,kr);{int o=OBJ;for(int s=0;s<4;s++){Face X=oz_yuz(F,u0,u1,v0,v1,s);f L=s<2?l:dl;quad(X.F.P(0,0,H),X.F.P(L,0,H),X.F.P(L,0,H+.9f),X.F.P(0,0,H+.9f),X.F.v3()*-1,tas,STONE,{0,H});if(!LOD&&s!=1){int n=(int)(L/2.05f);for(int i=0;i<=n;i++){f u=(L-.4f)*i/n;kn_b(X.F,u,u+.4f,-.028f,0,H,H+.86f,kr,LINE,KO|KL|KR);if(i<n)oz_pano(X,u+.6f,u+(L-.4f)/n-.2f,H+.22f,H+.7f,.022f,tas*.84f);}}}OBJ=o;}
  // revak: podyum, basamak, dört sütun, saçaklık, alınlık
  OBJ++;const f pu0=gu-3.1f,pu1=gu+3.1f,pv=v0-1.75f;kn_b(F,pu0,pu1,pv,v0,0,zk,kr*.97f,STONE,KO|KL|KR|KU,kr*.95f,LINE);
  for(int i=0;i<(LOD==2?0:2);i++)kn_b(F,pu0+.3f,pu1-.3f,pv-.32f*(2-i),pv-.32f*(1-i),0,DKK+.12f*(i+1),kr*(.93f+.02f*i),LINE,KYUZ);
  for(int i=0;i<4;i++)ts_sutun(F,pu0+.5f+i*(pu1-pu0-1.f)/3,pv+.5f,zk,5.35f,.27f,kr);
  if(LOD<2)for(int i=0;i<2;i++)kn_b(F,i?pu1-.75f:pu0+.25f,i?pu1-.25f:pu0+.75f,v0-.15f,v0,zk,5.35f,kr,LINE,KO|KL|KR);
  kn_b(F,pu0,pu1,pv,v0,5.35f,6.15f,kr,LINE,KYUZ|KT);if(LOD<2)kn_b(F,pu0-.16f,pu1+.16f,pv-.16f,v0,6.15f,6.34f,kr*1.02f,LINE,KYUZ|KT);
  Face Y=mkFace(F.p(gu,pv),F.U,F.V*-1);if(LOD<2)oz_pano(Y,-2.5f,2.5f,5.47f,6.03f,.02f,ana);ts_yaz(dk_dz(Y,0,5.56f,.05f),"BANK",.38f,alt,true);
  {f y0=6.34f,y1=7.95f,a=pu0-.16f,b=pu1+.16f,vv=pv-.16f;V3 A=F.P(a,vv+.16f,y0),B=F.P(b,vv+.16f,y0),C=F.P(gu,vv+.16f,y1);kn_u(A,B,C,F.v3()*-1,ana*.9f,LINE);V3 i=F.v3()*(v0-vv+.0f);for(int s=0;s<2;s++){V3 P=F.P(s?b:a,vv,y0),Q=F.P(gu,vv,y1);V3 n=norm(cross(Q-P,F.v3()));if(n.y<0)n=n*-1;quad(P+n*.16f,Q+UP*.2f,Q+UP*.2f+i,P+n*.16f+i,n,hx(0x7c7f88),LINE);quad(P,Q,Q+UP*.2f,P+n*.16f,F.v3()*-1,kr,LINE);if(LOD==0){V3 q=F.v3()*.16f;quad(P,Q,Q+q,P+q,n*-1,kr*.85f,LINE);}}
   ts_sikke(mkFace(F.p(gu,pv),F.U,F.V*-1),0,6.95f,.42f,.03f,alt,ana);}
  // içerlek kapı: söve, camlı çift kanat, üst cam
  if(LOD==0){f a=gu-1.f,b=gu+1.f,q=v0+.32f;kn_b(F,a-.0f,a+.02f,v0,q,zk,4.3f,kr*.9f,LINE,KR);kn_b(F,b-.02f,b,v0,q,zk,4.3f,kr*.9f,LINE,KL);quad(F.P(a,v0,4.3f),F.P(b,v0,4.3f),F.P(b,q,4.3f),F.P(a,q,4.3f),UP*-1,kr*.7f,LINE);Face K=mkFace(F.p(gu,q),F.U,F.V*-1);oz_pano(K,-1,1,zk,4.3f,0,hx(0x3a4a48));for(int s=0;s<2;s++){f x=s?.06f:-.94f;oz_pano(K,x+.08f,x+.8f,zk+.95f,zk+2.45f,.03f,DK_IC,EMIT);oz_pano(K,x+.08f,x+.8f,zk+.12f,zk+.8f,.03f,hx(0x4b5e5b));oz_pano(K,s?.1f:-.16f,s?.16f:-.1f,zk+1.f,zk+1.5f,.06f,alt);oz_pano(K,x,x+.88f,zk+2.68f,4.2f,.03f,hx(0x6f8492),GLASS);}for(int s=0;s<2;s++)kn_b(F,s?b+.02f:a-.24f,s?b+.24f:a-.02f,v0-.09f,v0,zk,4.3f,kr,LINE,KO|KL|KR);kn_b(F,a-.34f,b+.34f,v0-.16f,v0,4.3f,4.55f,kr);for(int s=0;s<2;s++)dk_aplik(mkFace(F.p(0,v0),F.U,F.V*-1),gu+(s?1.75f:-1.75f),3.3f);}
  else{Face K=mkFace(F.p(gu,v0),F.U,F.V*-1);oz_pano(K,-1,1,zk,4.3f,LOD==1?0:.1f,mix(hx(0x3a4a48),DK_IC,.35f),PLAIN);}
  // yan rampa (sağdan), parmaklık
  ts_rampa(F,17.1f,pu1,5.35f,6.35f,DKK+.01f,zk,kr*.92f,IRON,true);if(LOD<2)kn_korkuluk(F.P(pu0+.06f,pv+.1f,zk),F.P(pu0+.06f,v0-.1f,zk),.95f,IRON,.35f);
  // çatı: ışıklık, klima, kasa dairesi havalandırması
  oz_isiklik(F,u0+6.6f,v0+2.6f,H-.1f,3.2f,2.2f);dk_klima(F,u0+1.6f,v0+3.2f,H-.1f,2.4f,1.4f,1.1f);dk_mantar(F,u0+12.5f,v0+4.6f,H-.1f);kn_canak(F,u0+13.6f,v0+2.f,H+.9f);
 }else{ // ------------ çağdaş şube: taş levha kaplama, düşey kanatlar, köşede camlı kule
  const f kh=4.3f,H=7.5f,c0=u1-4.6f; // kule sol kenarı
  vector<DkO> on={{5.95f,9.85f,zk,3.5f,1,4,false,hx(0x35343d)},{10.2f,11.55f,zk+.3f,3.5f,0,1}},ar={{1.2f,2.2f,.16f,2.4f,2,1,false,hx(0x4a4d55)},{4.4f,6.0f,1.9f,2.8f,3,2},{7.2f,8.8f,1.9f,2.8f,3,2}},so={{.8f,1.5f,1.f,3.4f,3,1},{2.4f,3.1f,1.f,3.4f,3,1},{4.0f,4.7f,1.f,3.4f,3,1}},sa={};
  on[0].dr=.3f;f lg=c0-u0;Face X=oz_yuz(F,u0,c0,v0,v1,0),A=oz_yuz(F,u0,u1,v0,v1,1),L=oz_yuz(F,u0,u1,v0,v1,2);
  dk_duvar(X,lg,H-.6f,tas,STONE,on,hx(0x35343d));dk_duvar(A,l,H-.6f,tas,STONE,ar,hx(0x35343d));dk_duvar(L,dl,H-.6f,tas,STONE,so,hx(0x35343d));dk_duvar(oz_yuz(F,u0,u1,v0,v1,3),dl,H-.6f,tas,STONE,sa,hx(0x35343d));
  dk_cati(F,u0,u1,v0,v1,H-1.4f,.8f,tas,hx(0x4a4d55));ts_banka_ic(F,u0+5.f,c0,v0,v0+4.6f,zk-.03f,3.9f,ana);
  if(LOD<2)oz_silme(F,u0,u1,v0,v1,0,.42f,.05f,hx(0x8d857b),STONE);
  // üst kat: yatay cam bant + kanatlar
  OBJ++;f y0=4.65f,y1=6.35f;for(int s=0;s<3;s++){Face Y=s==0?X:s==1?A:L;f a=.6f,b=(s==0?lg:s==1?l:dl)-.6f;if(LOD==2){oz_pano(Y,a,b,y0,y1,.09f,mix(TS_CAM,tas,.2f),GLASS);continue;}int n=(int)((b-a)/(LOD?2.4f:1.2f));for(int i=0;i<n;i++){f r=h(20+s,LOD?i*2:i);oz_pano(Y,a+(b-a)*i/n,a+(b-a)*(i+1)/n,y0,y1,.03f,r<.14f?hx(0xe0b46c):KN_CAM[(int)(kn_kes(r*17)*4.99f)],r<.14f?EMIT:GLASS);}kn_b(Y.F,a-.1f,b+.1f,-.2f,0,y0-.12f,y0,kr,LINE,KYUZ|KT);kn_b(Y.F,a-.1f,b+.1f,-.2f,0,y1,y1+.12f,kr,LINE,KYUZ|KT);if(!LOD)for(int i=0;i<=n;i++){f q=a+(b-a)*i/n;kn_b(Y.F,q-.05f,q+.05f,-.18f,0,y0,y1,i%4==2?alt:kr,LINE,KO|KL|KR);}}
  // cam kule: öne çıkar, üstünde arma
  OBJ++;const f a=c0,b=u1+.3f,z0=v0-.9f,z1=v0+3.6f,HT=9.4f;kn_govde(F,a,b,z0,z1,0,HT,ana,PLAIN,[&](KDuvar&D,int s){if(s==0||s==3)kn_giydirme(D,.35f,D.l-.35f,.45f,2.3f,3,1.15f,.12f,ana*.8f,hx(0xdfe3e2),.1f,h.alt(30),s,.35f);else if(s==1&&!LOD)D.serit(H+.3f,H+.45f,ana*.8f);});
  kn_duzcati(F,a,b,z0,z1,HT-.45f,.45f,ana,hx(0xdfe3e2));{Face Y=oz_yuz(F,a,b,z0,z1,0),Z=oz_yuz(F,a,b,z0,z1,3);ts_sikke(Y,(b-a)/2,8.35f,.72f,.05f,alt,ana);ts_sikke(Z,(z1-z0)/2,8.35f,.72f,.05f,alt,ana);}
  // giriş saçağı ve yazı
  OBJ++;f s0=u0+5.6f,s1=c0-.02f;kn_b(F,s0,s1,v0-2.1f,v0,3.62f,3.92f,hx(0x35343d),LINE,KYUZ|KT);if(LOD<2){if(!LOD)kn_yer(F,s0+.2f,s1-.2f,v0-1.9f,v0-.2f,3.96f,hx(0x8d8a90),FLAT);for(int i=0;i<3;i++)if(!LOD)quad(F.P(s0+.8f+i*2.1f,v0-1.3f,3.59f),F.P(s0+1.5f+i*2.1f,v0-1.3f,3.59f),F.P(s0+1.5f+i*2.1f,v0-1.f,3.59f),F.P(s0+.8f+i*2.1f,v0-1.f,3.59f),UP*-1,DK_ISIK,EMIT);dk_dir(F,s0+.1f,v0-1.75f,0,3.62f,.07f,hx(0x35343d));}
  ts_yaz(dk_dz(mkFace(F.p((s0+s1)/2-.2f,v0-1.98f),F.U,F.V*-1),0,3.98f,0),"BANK",.62f,hx(0xf4efe2),true,0,EMIT);if(LOD<2)kn_b(F,(s0+s1)/2-1.75f,(s0+s1)/2+1.35f,v0-1.94f,v0-1.86f,3.93f,4.68f,hx(0x35343d),LINE,KHEP);
  kn_b(F,s0-.2f,s1+.0f,v0-1.95f,v0-.05f,0,zk,kr*.92f,STONE,KYUZ,kr*.9f,LINE);if(LOD<2)kn_b(F,s0+.1f,s1-.6f,v0-2.27f,v0-1.95f,0,.36f,kr*.88f,LINE,KYUZ);
  ts_rampa(F,17.f,s1,v0-1.95f,v0-1.05f,DKK+.01f,zk,kr*.9f,hx(0x8d9399));
  anit_gunes(F,u0+1.f,u0+9.f,v0+2.4f,v0+6.4f,H-1.4f);dk_klima(F,u0+10.f,v0+4.4f,H-1.4f,1.8f,1.3f,1.1f);dk_mantar(F,u1-1.2f,v1-1.2f,H-1.4f);
  if(!LOD)for(int i=0;i<8;i++){f q=.35f+i*.62f;(void)q;}
 }
 // duvara gömülü iki ATM: koyu niş, ışıklı bant, küçük saçak
 {OBJ++;f y=k?DKK:DKK,a=k?1.0f:.35f,b=k?4.35f:4.35f;Face X=mkFace(F.p(u0,v0),F.U,F.V*-1);
  f yy=y+(LOD==2?0:.0f),p=k?0:.12f;kn_b(X.F,a,b,-.16f-p,0,0,2.62f,hx(0x4a4d57),LINE,KYUZ);Face N=mkFace(F.p(u0,v0-.16f-p),F.U,F.V*-1);for(int i=0;i<2;i++)ts_atmyuz(N,a+.95f+i*(b-a-1.9f),yy,ana,alt);
  kn_b(X.F,a-.12f,b+.12f,-.95f,0,2.62f,3.2f,ana,LINE,KYUZ|KT);Face S=mkFace(F.p(u0,v0-.95f),F.U,F.V*-1);if(LOD<2)oz_pano(S,a-.06f,b+.06f,2.66f,2.71f,.025f,hx(0xf6f2df),EMIT);dk_yaz(dk_dz(S,(a+b)/2,2.78f,.03f),"ATM",.34f,hx(0xf4efe2),true,0,0,EMIT);if(!LOD)quad(X.F.P(a+.2f,-.8f,2.6f),X.F.P(b-.2f,-.8f,2.6f),X.F.P(b-.2f,-.55f,2.6f),X.F.P(a+.2f,-.55f,2.6f),UP*-1,DK_ISIK,EMIT);}
 // meydancık: bank, ağaç, saksı, bayrak, baba
 ts_agacKare(F,1.6f,1.5f,4.2f,k+2,DKK);if(LOD<2){sk_bank(Fr{F.p(4.2f,1.1f),F.U,F.V},k);dk_kova(F,5.6f,1.05f,TS_KOMUR);for(int i=0;i<4;i++)dk_baba(F,1.2f+i*3.4f+(i?0.f:0),.45f,k?hx(0x5a5860):IRON);}
 for(int i=0;i<2;i++){f u=6.9f+i*4.4f,v=3.2f;f a=.55f;if(LOD<2)kn_b(F,u-a,u+a,v-a*.7f,v+a*.7f,0,.62f,k?hx(0x5a5860):kr*.95f,LINE,KHEP,hx(0x5e4c3c),PLAIN);dk_cali(F,u,v,.0f+.6f,2);}
 ts_bayrak(F,k?6.1f:11.9f,1.f,7.f,ana,alt);
 // arka: para nakil kapısı bölgesi, dış üniteler, kamera, sayaç
 Face A=oz_yuz(F,u0,u1,v0,v1,1);for(int i=0;i<2;i++)ts_dis(A,l-2.4f+i*1.15f,k?.7f:.35f);if(LOD<2){kn_b(A.F,.4f,1.f,-.2f,0,1.f,1.9f,hx(0x8f9296),LINE,KYUZ);dk_kova(F,3.4f,v1+.45f,hx(0x4c6b52));if(!LOD)for(int s=0;s<2;s++){Face X=oz_yuz(F,u0,u1,v0,v1,s?3:0);kn_b(X.F,.25f,.33f,-.35f,0,3.4f,3.46f,TS_KOMUR);kn_b(X.F,.2f,.38f,-.55f,-.22f,3.2f,3.4f,kr);}}
 ts_levha(F,17.6f,5.35f,DKK,2.3f,.26f,DK_MAVI,DKI_P);}
// sokak ATM'si: 0 tek kabin, 1 ikili kabin, 2 cam sundurmalı. Önü -v; taban kaldırıma oturur
static void ts_atm(const Fr&F,f w,f d,int k){
 k%=3;OBJ++;static const V3 A[]={hx(0x27406b),hx(0xa8433a),hx(0x1f6a78)},B[]={hx(0xd9a94a),hx(0xf0dfae),hx(0xe2823c)};V3 a=A[k],b=B[k],kr=hx(0xe9e3d5),ko=TS_KOMUR;f m=w/2;
 if(k<2){f e=k?.76f:.5f,z0=.3f,z1=k?1.1f:1.12f,H=2.2f;
  if(LOD<2)kn_b(F,m-e-.04f,m+e+.04f,z0-.0f,z1+.04f,-.4f,.1f,TS_BET,LINE,KHEP);else kn_b(F,m-e,m+e,z0,z1,-.4f,.1f,TS_BET,LINE,KDIK);
  // gövde: köşeleri kırık kutu
  {f r=.1f;P2 o[8]={{m-e+r,z0},{m+e-r,z0},{m+e,z0+r},{m+e,z1-r},{m+e-r,z1},{m-e+r,z1},{m-e,z1-r},{m-e,z0+r}};if(LOD==2)kn_b(F,m-e,m+e,z0,z1,.1f,H,mix(a,hx(0xb9b4a8),k?.22f:.34f),PLAIN,KHEP);else{for(int i=0;i<8;i++){P2 p=o[i],q=o[(i+1)&7];V3 n=F.u3()*((p.x+q.x)/2-m)+F.v3()*(((p.z+q.z)/2-(z0+z1)/2)*1.6f);if(!LOD||i%2==0||1)quad(F.P(p.x,p.z,.1f),F.P(q.x,q.z,.1f),F.P(q.x,q.z,H),F.P(p.x,p.z,H),n,i==0?kr:a,PLAIN);if(i>1)tri(F.P(o[0].x,o[0].z,H),F.P(p.x,p.z,H),F.P(q.x,q.z,H),UP,a*.9f,PLAIN);}}}
  Face X=mkFace(F.p(m,z0),F.U,F.V*-1);if(k)for(int i=0;i<2;i++)ts_atmyuz(X,i?.25f*0+.375f:-.375f,.1f,a,b);else ts_atmyuz(X,0,.1f,a,b);
  // başlık: ışıklı kutu
  kn_b(F,m-e-.05f,m+e+.05f,z0-.32f,z1-.1f,H+.02f,H+.44f,a,LINE,KHEP|KT);Face S=mkFace(F.p(m,z0-.32f),F.U,F.V*-1),R=mkFace(F.p(m,z1-.1f),F.U,F.V);if(LOD<2)for(int s=0;s<2;s++)oz_pano(s?R:S,-e+.03f,e-.03f,H+.07f,H+.39f,.02f,b,EMIT);dk_yaz(dk_dz(S,k?0:.12f,H+.11f,.045f),"ATM",.24f,a*.8f,true);
  if(!LOD){if(!k)ts_sikke(S,-.32f,H+.23f,.13f,.045f,a,b);dk_yaz(dk_dz(R,0,H+.11f,.045f),"ATM",.24f,a*.8f,true);Face Z=mkFace(F.p(m,z1),F.U,F.V);oz_pano(Z,-e+.18f,e-.18f,.3f,1.9f,.02f,a*.86f);oz_pano(Z,e-.32f,e-.26f,1.f,1.2f,.045f,TS_CELIK);for(int i=0;i<4;i++)oz_pano(Z,-e+.26f,-e+.62f,.42f+i*.09f,.46f+i*.09f,.045f,ko);for(int s=0;s<2;s++){Face Y=mkFace(F.p(m+(s?e:-e),(z0+z1)/2),F.V,F.U*(s?1:-1));oz_pano(Y,-.27f,.27f,.25f,2.05f,.02f,b);ts_sikke(Y,0,1.35f,.2f,.045f,a,kr);oz_pano(Y,-.18f,.18f,.55f,.62f,.045f,a);oz_pano(Y,-.18f,.08f,.42f,.49f,.045f,a);}}
 }else{ // cam sundurma: dört ince direk, cam arka ve yanlar, kavisli çatı
  f z1=1.14f,z0=.06f,H=2.35f;kn_b(F,.02f,w-.02f,.02f,d-.02f,-.4f,.1f,TS_BET,LINE,LOD==2?KDIK|KU:KHEP,hx(0xb0a69a),KALDIRIM);
  for(int i=0;i<4;i++)if(LOD<2)dk_dir(F,i&1?w-.08f:.08f,i&2?z1-.03f:z0+.05f,.1f,H,.035f,ko);
  // makine kutusu
  kn_b(F,m-.5f,m+.5f,.72f,z1-.06f,.1f,2.16f,LOD==2?mix(a,hx(0xc4c2ba),.4f):a,PLAIN,KHEP);ts_atmyuz(mkFace(F.p(m,.72f),F.U,F.V*-1),0,.1f,a,b);
  if(LOD<2){V3 g=hx(0xa9c3c9);oz_levha(F.P(.08f,z0+.12f,.32f),F.P(.08f,z1-.1f,.32f),F.P(.08f,z1-.1f,2.12f),F.P(.08f,z0+.12f,2.12f),F.u3(),g,GLASS);oz_levha(F.P(w-.08f,z0+.12f,.32f),F.P(w-.08f,z1-.1f,.32f),F.P(w-.08f,z1-.1f,2.12f),F.P(w-.08f,z0+.12f,2.12f),F.u3(),g,GLASS);
   if(!LOD){for(int s=0;s<2;s++)oz_levha(F.P(s?m+.52f:.12f,z1-.03f,.32f),F.P(s?w-.12f:m-.52f,z1-.03f,.32f),F.P(s?w-.12f:m-.52f,z1-.03f,2.12f),F.P(s?m+.52f:.12f,z1-.03f,2.12f),F.v3(),g,GLASS);for(int s=0;s<2;s++){f u=s?w-.08f:.08f;kn_b(F,u-.06f,u+.06f,z0+.12f,z1-.1f,1.1f,1.22f,b,LINE,KL|KR|KU);}}}
  int n=LOD==0?6:LOD==1?3:2;for(int i=0;i<n;i++){f t0=i/(f)n,t1=(i+1)/(f)n;auto Y=[&](f t){return H+.05f+.3f*sinf(t*3.14159f);};V3 p=F.P(w*t0,0,Y(t0)),q=F.P(w*t1,0,Y(t1)),i1=F.v3()*d;V3 nn=norm(cross(q-p,i1));if(nn.y<0)nn=nn*-1;quad(p,q,q+i1,p+i1,nn,a,LINE);if(!LOD)quad(p-UP*.05f,q-UP*.05f,q+i1-UP*.05f,p+i1-UP*.05f,nn*-1,a*.7f,LINE);if(LOD<2)for(int s=0;s<2;s++){V3 e=F.v3()*(s?d:0);quad(F.P(w*t0,0,H-.05f)+e,F.P(w*t1,0,H-.05f)+e,q+e,p+e,F.v3()*(s?1:-1),b,EMIT);}}
  if(LOD<2)dk_yaz(dk_dz(mkFace(F.p(m,0),F.U,F.V*-1),0,H+.02f,.03f),"ATM",.22f,a*.8f,true);
  if(!LOD){sk_boru(0,F.P(.24f,.28f,.1f),F.P(.24f,.28f,.62f),.13f,.15f,8,ko,PLAIN,true);}}}
// ------------------------------------------------------------------ İTFAİYE İSTASYONU 48 x 38
static const V3 TS_ITF=hx(0xb5352c),TS_BETZ=hx(0x9a958f);
// hangar kapısı (kn duvarında oyuk): kapalı = dilimli, camlı kuşaklı; açık = tavana toplanmış, eşiği taralı
static void ts_hangar(KDuvar&D,f a,f w,f h,V3 c,bool acik){
 if(LOD==2){D.pano(a,a+w,.06f,h,-.12f,acik?hx(0x4b444a):c,PLAIN);if(!acik)D.pano(a+.3f,a+w-.3f,h*.52f,h*.7f,-.2f,TS_CAM,GLASS);return;}
 D.del(a,a+w,0,h);f d=LOD?0:.35f;V3 sv=D.c*.84f;
 if(!LOD){quad(D.P(a,0,0),D.P(a,d,0),D.P(a,d,h),D.P(a,0,h),D.F.u3(),sv,LINE);quad(D.P(a+w,0,0),D.P(a+w,d,0),D.P(a+w,d,h),D.P(a+w,0,h),D.F.u3()*-1,sv,LINE);quad(D.P(a,0,h),D.P(a+w,0,h),D.P(a+w,d,h),D.P(a,d,h),UP*-1,sv*.8f,LINE);}
 if(acik){if(LOD){D.pano(a,a+w,0,h,.02f,hx(0x4b444a),PLAIN);D.pano(a,a+w,h-.5f,h,0-.03f,c,LINE);return;}D.pano(a,a+w,h-.55f,h,d,c,LINE);D.pano(a,a+w,h-.62f,h-.55f,d-.03f,TS_KOMUR,LINE);for(int s=0;s<2;s++)for(int i=0;i<4;i++)D.pano(s?a+w-.02f:a-.2f,s?a+w+.2f:a+.02f,.3f+i*.5f,.55f+i*.5f,-.03f,TS_SARI,LINE);return;}
 D.pano(a,a+w,0,h,d,c,LINE);if(LOD){D.pano(a+.3f,a+w-.3f,h*.5f,h*.72f,-.04f,TS_CAM,GLASS);return;}
 int n=6;for(int i=1;i<n;i++)D.pano(a,a+w,h*i/n-.03f,h*i/n+.03f,d-.03f,c*.72f,LINE);int m=4;for(int i=0;i<m;i++)for(int r=0;r<2;r++){f x=a+.22f+(w-.32f)*i/m,g=(w-.32f)/m-.14f;D.pano(x,x+g,h*(3+r)/n+.1f,h*(4+r)/n-.1f,d-.035f,kn_kes(i*.37f+r*.6f+a)>.7f?hx(0xdcae68):hx(0x5f7285),kn_kes(i*.37f+r*.6f+a)>.7f?EMIT:GLASS);}
 D.pano(a+w/2-.25f,a+w/2+.25f,.35f,.45f,d-.06f,TS_CELIK,LINE);D.pano(a,a+w,0,.1f,d-.05f,TS_KOMUR,LINE);}
// garaj içi: döşeme, duvarlar, dolap ve ceket sırası, hortum makaraları, tavan ışıkları (yalnız yakında)
static void ts_itf_ic(const Fr&F,f u0,f u1,f v0,f v1,f h){if(LOD)return;DkK _k(u0,v0);OBJ++;V3 du=hx(0xe2d6bd),ze=hx(0x8f8a88);f y=DKY+.03f,w=u1-u0;
 oz_yer(F,u0,u1,v0,v1,y,ze,PLAIN);V3 a[4]={F.P(u0,v0,0),F.P(u1,v0,0),F.P(u1,v1,0),F.P(u0,v1,0)},n[4]={F.v3(),F.u3()*-1,F.v3()*-1,F.u3()};for(int i=1;i<4;i++){int j=(i+1)&3;quad(a[i]+UP*y,a[j]+UP*y,a[j]+UP*1.3f,a[i]+UP*1.3f,n[i],TS_ITF*.95f,EMIT);quad(a[i]+UP*1.3f,a[j]+UP*1.3f,a[j]+UP*h,a[i]+UP*h,n[i],i==2?du:du*.93f,EMIT);}
 // arka: açık dolaplar, sarı ceketler, kasklar
 int m=(int)((w-1)/.75f);for(int i=0;i<m;i++){f p=u0+.5f+(w-1)*i/m,q=p+(w-1)/m-.06f;kn_b(F,p,q,v1-.55f,v1-.02f,y,2.3f,hx(0x8d3b33),EMIT,KO|KL|KR|KU);f c=(p+q)/2;Face X=mkFace(F.p(c,v1-.55f),F.U,F.V*-1);oz_pano(X,-.26f,.26f,.25f,2.2f,.03f,hx(0x4a3a3c),EMIT);oz_pano(X,-.19f,.19f,.75f,1.6f,.06f,hx(0xd9a83a),EMIT);oz_pano(X,-.19f,.19f,1.05f,1.12f,.09f,hx(0xf0ead0),EMIT);oz_pano(X,-.13f,.13f,1.75f,1.95f,.06f,i%4==1?hx(0xf0ead0):TS_ITF,EMIT);}
 for(int s=0;s<2;s++){Face X=mkFace(F.p(s?u1:u0,v0),F.V,F.U*(s?-1:1));for(int i=0;i<3;i++){f q=(v1-v0)*(.2f+i*.24f);oz_disk(X,q,2.2f,.42f,8,.05f,hx(0xe6dcc4),EMIT);oz_disk(X,q,2.2f,.16f,6,.08f,TS_ITF,EMIT);}}
 for(int i=0;i<2;i++)for(int j=0;j<3;j++){f p=u0+w*(i+.5f)/2,q=v0+(v1-v0)*(j+.5f)/3;quad(F.P(p-.9f,q-.15f,h-.05f),F.P(p+.9f,q-.15f,h-.05f),F.P(p+.9f,q+.15f,h-.05f),F.P(p-.9f,q+.15f,h-.05f),UP*-1,DK_ISIK,EMIT);}
 for(int i=0;i<3;i++)oz_yer(F,u0+w*i/2+(i?-.08f:.1f),u0+w*i/2+(i==2?-.1f:.1f)+(i==0?.1f:0),v0+.6f,v1-1.f,y+.03f,TS_SARI,LINE);}
// eğitim konteyneri: oluklu yanlar, uç kapaklar; is: yanık izi
static void ts_konteyner(const Fr&F,f u,f v,f y,f L,V3 c,bool is=false){f W=2.44f,H=2.6f;OBJ++;kn_b(F,u,u+L,v,v+W,y,y+H,c,PLAIN,KHEP,c*.95f,PLAIN);if(LOD==2)return;for(int s=0;s<2;s++){Face X=oz_yuz(F,u,u+L,v,v+W,s);if(!LOD){int n=(int)(L/.55f);for(int i=1;i<n;i++)oz_pano(X,L*i/n-.07f,L*i/n+.07f,y+.18f,y+H-.18f,.025f,c*.84f);}for(int z=0;z<2;z++)oz_pano(X,0,L,z?y+H-.14f:y,z?y+H:y+.14f,.05f,c*.75f);}
 if(LOD)return;for(int s=2;s<4;s++){Face X=oz_yuz(F,u,u+L,v,v+W,s);for(int i=0;i<4;i++)oz_pano(X,.35f+i*.52f+(i>1?.12f:0),.41f+i*.52f+(i>1?.12f:0),y+.15f,y+H-.15f,.03f,hx(0xc9c7c2));oz_pano(X,W/2-.03f,W/2+.03f,y+.1f,y+H-.1f,.03f,c*.6f);}(void)is;}
static void ts_koni(const Fr&F,f u,f v,f y){if(LOD)return;kn_b(F,u-.18f,u+.18f,v-.18f,v+.18f,y,y+.05f,hx(0xd9632f),LINE,KHEP);kn_sil(F.P(u,v,y+.05f),.5f,.13f,.03f,6,hx(0xe06a32),PLAIN,true);kn_sil(F.P(u,v,y+.24f),.13f,.1f,.075f,6,DK_KREM,PLAIN,false);}
static void ts_lastik(const Fr&F,f u,f v,f y,int n){if(LOD==2)return;for(int i=0;i<(LOD?1:n);i++)oz_sil(F,u+(i&1)*.05f,v,y+i*.24f,y+(LOD?n*.24f:i*.24f+.21f),.36f,.36f,8,hx(0x33323a)*(1+.1f*(i&1)));}
static void ts_itfaiye(const Fr&F0,f w,f d,int k){
 k%=2;Fr F=k?ts_ayna(F0,w):F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 dv=k?hx(0xe3dccd):hx(0xa85f4b),kr=hx(0xe9e1d0),kz=TS_ITF,ko=hx(0x3f424b),dv2=k?hx(0xb9b4ae):hx(0x9a5443);Mat dm=k?STUCCO:BRICK;
 const f g0=15,g1=38,gv0=14,gv1=27,GH=7.1f; // garaj
 const f b0=1.6f,b1=15,bv0=16.2f,bv1=33.4f,BH=7.3f; // büro + yatakhane
 // ------------ zemin: beton apron, yan geçit, arka avlu; kaldırım ve çim adalar
 {V3 bt=TS_BETZ;if(LOD<2){kn_yer(F,g0+.1f,w-.1f,.1f,gv0+.02f,DKY+.03f,bt,PLAIN);kn_yer(F,g1+.02f,w-.1f,gv0+.02f,d-.6f,DKY+.03f,bt,PLAIN);kn_yer(F,b1+.8f,g1+.02f,gv1,d-.6f,DKY+.03f,bt*.96f,PLAIN);}else kn_yer(F,g0,w,.1f,d-.1f,DKY+.03f,bt,PLAIN);
  if(!LOD){V3 e=bt*.84f;for(int i=1;i<6;i++)kn_yer(F,g0+.2f,w-.2f,i*2.4f-.03f,i*2.4f+.03f,DKC-.01f,e,LINE);for(int i=0;i<4;i++)kn_yer(F,g0+5.6f*i+5.72f,g0+5.6f*i+5.78f,.2f,gv0,DKC-.01f,e,LINE);for(int i=1;i<4;i++)kn_yer(F,b1+1.f,w-.8f,gv1+i*2.5f-.03f,gv1+i*2.5f+.03f,DKC-.01f,e,LINE);}}
 dk_ada(F,.15f,b1-.1f,14.7f,bv0+.2f,.3f,OZ_KAL,KALDIRIM);dk_ada(F,.15f,b0+.0f,bv0+.22f,d-.15f,.3f,OZ_CIM,GRASS);dk_ada(F,b0+.02f,b1+.7f,bv1-.2f,d-.15f,.4f,OZ_CIM,GRASS);
 dk_ada(F,9.6f,g0-.1f,.2f,6.6f,1.f,OZ_CIM,GRASS);dk_ada(F,.15f,1.1f,.2f,14.6f,.4f,OZ_CIM,GRASS);
 // çizgiler: taralı "boş bırak" kuşağı, kapı kılavuzları, yan geçit okları
 OBJ++;dk_tara(F,g0+.5f,g1-.3f,.5f,2.f,TS_SARI,1.1f);for(int i=0;i<4;i++){f a=g0+.75f+i*5.6f;for(int s=0;s<2;s++)if(LOD<2)kn_yer(F,a+s*4.3f,a+s*4.3f+.16f,2.4f,gv0-.4f,DKC+.0f,i==1||i==2?TS_SARI:DK_CZG,LINE);if(!LOD){char t[2]={(char)('1'+i),0};DkD D{F.P(a+2.22f,gv0-2.2f,DKC),F.u3()*(k?-1.f:1.f),F.v3(),UP};if(i==1||i==2)dk_yaz(D,t,1.1f,DK_CZG);}}
 dk_ok(F,42.9f,3.5f,1,2.6f);dk_ok(F,45.9f,6.5f,3,2.6f);
 // personel otoparkı
 dk_gozU(F,9.7f,14.55f,1.35f,5,1,1,2.5f);for(int i=0;i<5;i++)if(i!=3)ts_ar(F,2.6f+i*2.5f,12.1f,1,0);dk_ok(F,3.6f,3.2f,1,2.2f);dk_ok(F,7.4f,3.2f,3,2.2f);
 // apron ve garaj içi itfaiye araçları
 ts_ar(F,g0+3.05f,7.6f,3,14);ts_ar(F,g0+3.05f+16.8f,7.6f,3,14);ts_ar(F,g0+3.05f+5.6f,19.6f,3,14);ts_ar(F,g0+3.05f+11.2f,19.6f,3,14);
 // ------------ garaj kütlesi
 KPen p;p.st=k?3:4;p.dog=k?hx(0x3f424b):kr;p.tas=kr;p.len=k?0:1;p.hafif=true;p.perde=false;
 OBJ++;kn_govde(F,g0,g1,gv0,gv1,0,GH,dv,dm,[&](KDuvar&D,int s){D.ark=false;
  if(s==0)for(int i=0;i<4;i++)ts_hangar(D,.85f+i*5.6f,4.4f,4.75f,kz,i==1||i==2);
  else if(s==1){for(int i=0;i<4;i++){f c=D.l*(i+.5f)/4;if(i==0||i==3)kn_garaj(D,c-1.7f,3.4f,3.7f,hx(0x8f949a),2);else kn_pen(D,c-1.3f,1.6f,2.6f,1.5f,p,h(2,i));kn_pen(D,c-1.6f,4.8f,3.2f,1.1f,p,h(3,i));}}
  else if(s==3){for(int i=0;i<3;i++)kn_pen(D,1.6f+i*3.6f,4.8f,2.4f,1.1f,p,h(4,i));kn_pen(D,8.6f,1.4f,1.8f,1.5f,p,h(5));ts_kapi(D,2.4f,1.1f,2.2f,kz,kr,6,1,ko,LINE,.3f);}
  else{for(int i=0;i<1;i++)kn_pen(D,D.l-2.1f,4.8f,1.4f,1.1f,p,h(6));}
  if(s!=0&&!k)D.serit(.35f,.6f,kr);});
 ts_itf_ic(F,g0+5.75f,g0+17.25f,gv0+.36f,gv1-.4f,5.4f);
 kn_duzcati(F,g0,g1,gv0,gv1,GH-.75f,.75f,dv,k?kz:kr);
 {Face X=mkFace(F.p(g0,gv0),F.U,F.V*-1);
  if(LOD<2)for(int i=0;i<=4;i++){f u=clampf(i*5.6f+.0f+(i==4?0:.0f),0,23-.0f),a=i==0?0.f:i==4?22.45f:u+.02f-.0f,e=i==0?.6f:.6f;if(i==4){a=22.35f;}kn_b(X.F,a,a+(i&&i<4?.6f:e),-.16f,0,0,5.05f,k?dv2:dv*.93f,dm,KYUZ);if(!LOD)kn_b(X.F,a-.04f,a+.64f,-.3f,-.0f,.0f,1.05f,TS_SARI*.95f,LINE,KYUZ);}
  // kırmızı bant, yazı, numaralar, lambalar
  kn_b(X.F,0,23,-.3f,0,5.05f,k?6.75f:6.55f,k?kz:kr,LINE,KYUZ|KT);Face Y=mkFace(F.p(g0,gv0-.3f),F.U,F.V*-1);if(!k&&LOD<2)oz_pano(Y,0,23,5.2f,5.32f,.025f,kz);ts_yaz(dk_dz(Y,11.5f,k?5.45f:5.5f,.03f),"FIRE STATION",k?.95f:.82f,k?hx(0xf4eddc):kz,true,0,k?EMIT:LINE);
  if(LOD<2)for(int i=0;i<4;i++){f u=3.05f+i*5.6f;char t[2]={(char)('1'+i),0};if(i!=1&&i!=2){oz_disk(Y,u-.0f,k?5.9f:5.88f,.5f,12,.03f,k?kr:kz);DkD D=dk_dz(Y,u,(k?5.9f:5.88f)-.28f,.055f);dk_yaz(D,t,.56f,k?kz:kr,true);}else{f q=i==1?6.0f:17.f;(void)q;oz_disk(X,u+(i==1?-2.75f:2.75f),4.6f,.36f,10,.19f,k?kr:kz);dk_yaz(dk_dz(X,u+(i==1?-2.75f:2.75f),4.4f,.215f),t,.4f,k?kz:kr,true);}}
  if(!LOD)for(int i=0;i<4;i++){f u=1.15f+i*5.6f;kn_b(X.F,u-.0f,u+.5f,-.62f,-.3f,4.96f,5.05f,TS_KOMUR,LINE,KHEP|KT);kn_b(X.F,u+3.6f,u+3.85f,-.55f,-.3f,5.1f,5.35f,hx(0xe04a34),EMIT,KHEP);}
  // orta alınlık: arma
  if(!k){kn_b(F,g0+9.f,g0+14.f,gv0-.12f,gv0+.5f,GH+.02f,GH+1.55f,dv,BRICK,KHEP);kn_b(F,g0+8.8f,g0+14.2f,gv0-.24f,gv0+.62f,GH+1.55f,GH+1.8f,kr,LINE,KHEP|KT);Face Z=mkFace(F.p(g0+11.5f,gv0-.12f),F.U,F.V*-1);oz_disk(Z,0,GH+.8f,.62f,14,.04f,kr);oz_disk(Z,0,GH+.8f,.5f,14,.07f,kz);if(!LOD){DkD D=dk_dz(Z,0,GH+.8f,.1f);dk_cok(D,{{0,-.34f},{.24f,-.1f},{.2f,.1f},{.08f,.02f},{.02f,.38f},{-.14f,.12f},{-.24f,-.08f}},0,hx(0xf0b545));for(int s=0;s<2;s++)oz_pano(Z,s?1.f:-2.f,s?2.f:-1.f,GH+.35f,GH+1.2f,.03f,dv*.86f,BRICK);}}
 }
 // garaj çatısı: ışıklıklar, panel, klima, siren direği
 for(int i=0;i<3;i++)oz_isiklik(F,g0+3.4f+i*7.f,gv0+2.2f,GH-.75f,2.6f,1.6f);anit_gunes(F,g0+1.2f,g0+13.2f,gv0+5.6f,gv0+12.4f,GH-.75f);dk_klima(F,g0+15.4f,gv0+7.6f,GH-.75f,3.f,1.7f,1.3f);dk_baca(F,g0+19.2f,gv0+10.f,GH-.75f,1.9f);dk_mantar(F,g0+20.8f,gv0+6.6f,GH-.75f);
 if(LOD<2){V3 q=F.P(g1-1.3f,gv0+1.2f,GH-.75f);kn_cb(q,q+UP*3.6f,.06f,TS_CELIK);for(int s=0;s<2;s++){V3 e=q+UP*3.3f;if(!LOD){sk_boru(0,e,e+F.u3()*(s?.55f:-.55f),.07f,.24f,8,TS_SARI,PLAIN,true);}else kn_cb(e,e+F.u3()*(s?.5f:-.5f),.14f,TS_SARI);}}
 // ------------ büro + yatakhane kanadı (iki kat)
 OBJ++;f bl=b1-b0,bd=bv1-bv0;V3 bv=k?hx(0xd8cfbe):dv;KPen q=p;q.perde=true;q.st=k?3:0;
 kn_govde(F,b0,b1,bv0,bv1,0,BH,bv,dm,[&](KDuvar&D,int s){
  if(s==0){kn_giydirme(D,8.7f,12.9f,.35f,3.1f,2,1.05f,.1f,kz,k?hx(0xe6e8e6):kr,.08f,h.alt(8),0,.4f);for(int i=0;i<3;i++){f c=1.55f+i*2.55f;kn_pen(D,c-.85f,1.f,1.7f,1.75f,q,h(10,i));kn_pen(D,c-.85f,4.35f,1.7f,1.7f,q,h(11,i));}}
  else if(s==1)for(int i=0;i<4;i++){f c=D.l*(i+.5f)/4;if(i==1)ts_kapi(D,c-.55f,1.1f,2.3f,kz,kr,6,0,ko,LINE,.3f);else kn_pen(D,c-.75f,1.f,1.5f,1.6f,q,h(12,i));kn_pen(D,c-.75f,4.35f,1.5f,1.6f,q,h(13,i));}
  else{int n=6;for(int i=0;i<n;i++){f c=D.l*(i+.5f)/n;if(s==3&&c<gv1-bv0+.9f){continue;}kn_pen(D,c-.75f,1.f,1.5f,1.6f,q,h(14+s,i));kn_pen(D,c-.75f,4.35f,1.5f,1.6f,q,h(16+s,i));}}
  if(k)D.serit(3.45f,3.75f,kz);else{D.silme(3.4f,3.65f,.09f,kr);D.serit(.35f,.6f,kr);}});
 kn_duzcati(F,b0,b1,bv0,bv1,BH-.7f,.7f,bv,k?ko:kr);
 // giriş saçağı, basamak, rampa, levha
 {f a=b0+8.4f,b=b0+13.2f;kn_b(F,a,b,bv0-1.6f,bv0,3.25f,3.5f,k?kz:kr,LINE,KYUZ|KT);if(LOD<2){for(int s=0;s<2;s++)oz_sil(F,s?b-.2f:a+.2f,bv0-1.4f,DKK,3.25f,.08f,.08f,7,TS_CELIK);Face Y=mkFace(F.p(b0,bv0-1.6f),F.U,F.V*-1);if(!LOD)ts_yaz(dk_dz(Y,10.8f,3.53f,-.05f),"STATION",.4f,k?kr:kz,false);if(!LOD)kn_b(F,a+.9f,b-.9f,bv0-1.5f,bv0-1.42f,3.51f,4.02f,ko,LINE,KHEP);Face X=mkFace(F.p(b0+10.8f,bv0),F.U,F.V*-1);oz_pano(X,-.95f,.95f,DKK,2.6f,.05f,ko);if(!LOD)for(int s=0;s<2;s++){oz_pano(X,s?.06f:-.85f,s?.85f:-.06f,.35f,2.45f,.08f,DK_IC,EMIT);oz_pano(X,s?.12f:-.18f,s?.18f:-.12f,1.f,1.5f,.11f,TS_CELIK);}}
  Face X=mkFace(F.p(b0,bv0),F.U,F.V*-1);if(LOD<2){oz_disk(X,7.6f,6.45f-.0f,.0f+.42f,12,.05f,kz);if(!LOD)dk_yaz(dk_dz(X,7.6f,6.3f,.08f),"112",.3f,DK_KREM);}}
 // teras çatı: panel, klima, dinlenme köşesi
 dk_klima(F,b0+1.6f,bv0+9.6f,BH-.7f,2.4f,1.5f,1.2f);dk_klima(F,b0+5.f,bv0+10.2f,BH-.7f,1.8f,1.2f,1.f);dk_mantar(F,b0+9.4f,bv0+13.4f,BH-.7f);oz_isiklik(F,b0+8.2f,bv0+4.2f,BH-.7f,2.4f,1.8f);
 if(LOD<2){f y=BH-.7f;kn_yer(F,b0+1.2f,b0+6.6f,bv0+1.2f,bv0+7.2f,y+.05f,DK_AHS,WOOD);}if(!LOD){f y=BH-.65f;dk_masa(F,b0+2.8f,bv0+3.f,y,4,DK_AHS,kz);dk_semsiye(F,b0+2.8f,bv0+3.f,y,1.4f,kz,hx(0xf0e6d0));for(int i=0;i<3;i++)dk_agacsaksi(F,b0+5.8f,bv0+2.f+i*2.f,TS_KOMUR,y);kn_canak(F,b0+11.f,bv0+15.6f,BH+.6f);}
 // ------------ kule
 OBJ++;const f t0=38.02f,t1=42.4f,z0=19.6f,z1=24.f;f TH=k?17.2f:16.2f;V3 tc=k?hx(0xcfc7b8):hx(0xb06a53);
 kn_govde(F,t0,t1,z0,z1,0,TH,tc,k?STUCCO:BRICK,[&](KDuvar&D,int s){if(s==2){D.pano(.0f,.01f,0,.01f,0,tc,LINE);}
  for(int i=0;i<4;i++){f y=.16f+i*3.7f;if(s==2&&y<GH)continue;if(s==1||s==0||s==3||s==2){f a=D.l/2-.95f,b=D.l/2+.95f;if(i==0){if(s==0||s==3)kn_garaj(D,D.l/2-.7f,1.4f,2.4f,kz,0);continue;}if(LOD==2){D.pano(a,b,y,y+2.5f,-.12f,hx(0x4a434c),PLAIN);continue;}D.del(a,b,y,y+2.5f);if(LOD){D.pano(a,b,y,y+2.5f,0,hx(0x4a434c),PLAIN);D.pano(a,b,y+.85f,y+1.f,-.05f,kz,LINE);continue;}
    f e=.3f;V3 c=tc*.8f;quad(D.P(a,0,y),D.P(a,e,y),D.P(a,e,y+2.5f),D.P(a,0,y+2.5f),D.F.u3(),c,LINE);quad(D.P(b,0,y),D.P(b,e,y),D.P(b,e,y+2.5f),D.P(b,0,y+2.5f),D.F.u3()*-1,c,LINE);quad(D.P(a,0,y),D.P(b,0,y),D.P(b,e,y),D.P(a,e,y),UP,c,LINE);D.pano(a,b,y,y+2.5f,e,hx(0x4a434c),PLAIN);
    kn_korkuluk(D.P(a,.05f,y),D.P(b,.05f,y),1.f,kz,.38f);}}
  if(!k)for(int i=1;i<4;i++)D.silme(i*3.7f-.42f,i*3.7f-.12f,.08f,kr,.08f);else if(LOD<2)for(int e=0;e<2;e++)D.serit(e?TH-.6f:7.4f-.42f,e?TH-.1f:7.4f-.12f,kz);});
 if(!k){oz_silme(F,t0,t1,z0,z1,TH-.25f,TH+.1f,.3f,kr);kn_kirma(F,t0,t1,z0,z1,TH+.05f,2.1f,TIL[1],TILE,.55f);if(!LOD)kn_sil(F.P((t0+t1)/2,(z0+z1)/2,TH+2.f),1.3f,.06f,.02f,5,TS_CELIK);}
 else{kn_duzcati(F,t0,t1,z0,z1,TH-.5f,.5f,tc,kz);if(LOD<2)kn_korkuluk(F.P(t0+.2f,z0+.2f,TH+.1f),F.P(t1-.2f,z0+.2f,TH+.1f),1.f,kz,.5f);
  if(LOD<2)for(int i=0;i<4;i++)dk_dir(F,i&1?t1-.4f:t0+.4f,i&2?z1-.4f:z0+.4f,TH-.5f,TH+2.4f,.09f,ko);kn_b(F,t0-.2f,t1+.2f,z0-.2f,z1+.2f,TH+2.4f,TH+2.65f,kz,LINE,KHEP|KT);}
 // dışta iniş direği ve kurutulan hortumlar (arka yüz)
 if(LOD<2){Face X=oz_yuz(F,t0,t1,z0,z1,1);f zb=TH-1.6f;kn_b(X.F,.35f,1.15f,-.75f,0,zb,zb+.14f,TS_CELIK,LINE,KHEP|KT);if(!LOD)for(int i=0;i<3;i++)kn_b(X.F,.42f+i*.24f,.54f+i*.24f,-.62f,-.56f,3.2f+i*.8f,zb,i==1?hx(0xc9503f):hx(0xe3d9bd),LINE,KDIK);kn_cb(X.F.P(4.f,-.3f,.1f),X.F.P(4.f,-.3f,TH-.8f),.05f,TS_SARI);if(!LOD)for(int i=0;i<5;i++)kn_cb(X.F.P(4.f,-.3f,2.f+i*3.f),X.F.P(4.f,0,2.f+i*3.f),.035f,TS_SARI);}
 // ------------ yıkama yeri: yan geçitte sundurma, ızgara, fırçalar, hortum
 OBJ++;{f a=42.8f,b=47.3f,c=9.6f,e=18.2f,H=4.9f;for(int i=0;i<4;i++)if(LOD<2)kn_b(F,(i&1?b-.28f:a),(i&1?b:a+.28f),(i&2?e-.28f:c),(i&2?e:c+.28f),0,H,kz,LINE,KDIK);kn_b(F,a-.35f,b+.35f,c-.35f,e+.35f,H,H+.4f,kr,LINE,KHEP|KT,OZ_CATI,FLAT);if(LOD<2){Face Y=oz_yuz(F,a-.35f,b+.35f,c-.35f,e+.35f,0);oz_pano(Y,.05f,5.15f,H+.04f,H+.12f,.025f,DK_MAVI);if(!LOD)ts_yaz(dk_dz(Y,2.6f,H+.42f,-.06f),"CAR WASH",.42f,kr);if(!LOD)kn_b(F,a+.9f,b-.9f,c-.26f,c-.18f,H+.41f,H+.94f,DK_MAVI,LINE,KHEP);
   kn_yer(F,a+.35f,b-.35f,c+.3f,e-.3f,DKC,hx(0x7f8a90),PLAIN);kn_yer(F,a+1.9f,a+2.6f,c+.6f,e-.6f,DKC+.03f,hx(0x4f5359),LINE);}
  if(!LOD){for(int i=0;i<10;i++)kn_yer(F,a+1.95f,a+2.55f,c+.8f+i*.72f,c+.95f+i*.72f,DKC+.06f,hx(0x8f9296),LINE);for(int s=0;s<2;s++){f u=s?b-.55f:a+.55f;for(int j=0;j<2;j++)kn_sil(F.P(u,c+1.6f+j*4.2f,.1f),3.6f,.34f,.34f,8,j?hx(0x3f6ea6):hx(0x4f86b8),LEAF);}kn_b(F,a+.02f,a+.3f,e-2.f,e-1.3f,.8f,1.8f,TS_KOMUR,LINE,KHEP);}
  if(LOD<2)for(int s=0;s<2;s++)oz_levha(F.P(s?b-.14f:a+.14f,c+2.9f,2.5f),F.P(s?b-.14f:a+.14f,e-2.6f,2.5f),F.P(s?b-.14f:a+.14f,e-2.6f,H-.2f),F.P(s?b-.14f:a+.14f,c+2.9f,H-.2f),F.u3(),hx(0xa9c3c9),GLASS);}
 // ------------ eğitim avlusu: üst üste iki konteynerlik duman evi, merdiven, lastikler, hedef, varil, pota
 {f y=DKY+.03f;ts_konteyner(F,29.f,32.6f,y,9.f,hx(0x8f4a3c));ts_konteyner(F,31.8f,32.6f,y+2.62f,6.2f,hx(0x4f6f80));if(LOD<2){Face X=oz_yuz(F,29,38,32.6f,35.04f,0);oz_pano(X,1.f,2.f,y+.15f,y+2.2f,.08f,hx(0x35303a));oz_pano(X,5.4f,6.9f,y+1.f,y+1.95f,.08f,hx(0x35303a));oz_pano(X,5.2f,7.1f,y+2.05f,y+2.45f,.08f,hx(0x4a3f42));oz_pano(X,4.2f,5.2f,y+2.8f,y+4.8f,.08f,hx(0x35303a));oz_pano(X,6.8f,8.f,y+3.6f,y+4.5f,.08f,hx(0x35303a));
   kn_korkuluk(F.P(29.1f,32.7f,y+2.6f),F.P(31.7f,32.7f,y+2.6f),1.f,TS_SARI,.5f);kn_korkuluk(F.P(29.1f,32.7f,y+2.6f),F.P(29.1f,34.9f,y+2.6f),1.f,TS_SARI,.5f);if(!LOD){for(int s=0;s<2;s++)kn_cb(F.P(28.9f-.0f,33.3f+s*.6f,y),F.P(28.9f,33.3f+s*.6f,y+3.6f),.04f,TS_CELIK);for(int i=0;i<8;i++)kn_cb(F.P(28.9f,33.3f,y+.4f+i*.32f),F.P(28.9f,33.9f,y+.4f+i*.32f),.025f,TS_CELIK);}}
  OBJ++;for(int i=0;i<4;i++)ts_lastik(F,24.f+(i%2)*.85f,34.4f+(i/2)*.85f,y,3+(i*2)%3);for(int i=0;i<3;i++)ts_varil(F,21.6f+i*.7f,36.4f,y,i==1?TS_KIRMIZI:hx(0x3f6ea6));for(int i=0;i<6;i++)ts_koni(F,19.f+i*1.6f,30.4f+(i&1)*.9f,y);
  if(LOD<2){kn_b(F,42.6f,42.8f,34.6f,34.8f,0,2.6f,ko,LINE,KDIK);Face X=mkFace(F.p(42.7f,34.5f),F.U,F.V*-1);oz_disk(X,0,2.f,.62f,12,.05f,kr);oz_disk(X,0,2.f,.42f,12,.08f,kz);oz_disk(X,0,2.f,.2f,8,.11f,kr);}
  // basket potası ve yarım saha çizgisi
  if(LOD<2){f u=17.4f,v=36.6f;dk_dir(F,u,v,0,3.4f,.07f,ko);kn_b(F,u-.9f,u+.9f,v-.75f,v-.68f,2.9f,3.9f,kr,LINE,KHEP|KT);if(!LOD){kn_cb(F.P(u,v,3.2f),F.P(u,v-.68f,3.3f),.05f,ko);oz_pano(mkFace(F.p(u,v-.75f),F.U,F.V*-1),-.3f,.3f,3.05f,3.45f,.025f,kz);oz_halka(F,u,v-1.05f,.27f,.05f,3.05f,0,6.28318f,8,kz);oz_halka(F,u,v-.9f,3.2f,.1f,DKC,-3.14159f,0,10,DK_CZG);}}
  sk_hidrant(Fr{F.p(27.f,29.4f),F.U,F.V},0);}
 // çevre: arka çit, ağaçlar, bayraklar, aydınlatma, levha, hidrant, bank
 OBJ++;oz_cit(F,b1+1.f,d-.3f,w-.3f,d-.3f,2.f,0,ko,3.4f);oz_cit(F,w-.3f,19.4f,w-.3f,d-.3f,2.f,0,ko,3.4f);dk_cit(F,.3f,.85f,17.f,d-.5f,1.2f,k+1);dk_cit(F,b0+.6f,b1+.3f,d-.95f,d-.4f,1.2f,k+1);
 ts_agac(F,4.2f,35.6f,5.2f,k+1);ts_agac(F,10.6f,35.8f,4.6f,k+3);ts_agac(F,13.6f,5.3f,4.f,k+2);
 for(int i=0;i<3;i++)ts_bayrak(F,10.6f+i*1.5f,1.4f,i==1?8.6f:7.8f,i==1?kz:kr,i==1?kr:kz,DKK-.1f,1.35f);
 anit_direk(F,g0-.7f,8.f,7.5f,false);anit_direk(F,26.f,d-.8f,7.f,true);sk_hidrant(Fr{F.p(11.f,5.6f),F.U,F.V},0);if(LOD<2){Fr G{F.p(4.4f,15.3f),F.U*-1,F.V*-1};sk_bank(G,k);dk_kova(F,6.f,15.5f,kz);dk_bisiklet(F,1.2f,15.6f,2);oz_cicek(F,11.f,13.f,3.1f,4.1f,.42f,kz);}
 // sökülmüş eğitim arabası: camsız gövde
 if(LOD<2){OBJ++;f u=40.2f,v=31.2f,y=DKY+.03f;V3 c=hx(0x7f8f6a);frus(F,u,u+4.f,v,v+1.7f,y+.32f,u+.1f,u+3.9f,v+.05f,v+1.65f,y+.95f,c,PLAIN,c*.9f,PLAIN);frus(F,u+.9f,u+3.2f,v+.1f,v+1.6f,y+.95f,u+1.3f,u+2.8f,v+.25f,v+1.45f,y+1.5f,hx(0x3b3940),PLAIN,c,PLAIN);if(!LOD)for(int i=0;i<4;i++)oz_sil(F,u+.75f+(i&1)*2.5f,v+.15f+(i/2)*1.4f,y,y+.3f,.3f,.3f,7,hx(0x5c5a60));}
 ts_buda(bi,.03f,.5f);
}
// ------------------------------------------------------------------ SANAYİ ORTAK PARÇALARI
// yükleme kapısı (kn duvarında): döşeme 1,2 m yukarıda; siyah körük, tampon, rampa dili, numara, ışık. dolu: önüne kamyon yanaşmış (kapı açık, içi koyu)
static void ts_dok(KDuvar&D,f c,int no,V3 kor,int dur){OBJ++;if(!LOD)VT_ENGEL.push_back({c-2.f,c+2.f,0,6.6f});const f y0=1.2f,y1=4.3f,g=1.35f;V3 si=hx(0x33343c),kc=hx(0xd3d5d4);
 if(LOD==2){D.pano(c-g-.35f,c+g+.35f,y0-.1f,y1+.45f,-.16f,mix(si,kc,dur?.2f:.5f),PLAIN);return;}
 D.del(c-g,c+g,y0,y1);f d=LOD?0:.3f;if(!LOD){V3 s=si*1.2f;quad(D.P(c-g,0,y0),D.P(c-g,d,y0),D.P(c-g,d,y1),D.P(c-g,0,y1),D.F.u3(),s,LINE);quad(D.P(c+g,0,y0),D.P(c+g,d,y0),D.P(c+g,d,y1),D.P(c+g,0,y1),D.F.u3()*-1,s,LINE);quad(D.P(c-g,0,y0),D.P(c+g,0,y0),D.P(c+g,d,y0),D.P(c-g,d,y0),UP,hx(0x8f9296),LINE);}
 if(dur==1&&!LOD){/*kapı açık: içeride istif*/const f dd=1.55f;V3 ic=hx(0x6a5240);D.pano(c-g,c+g,y0,y1,dd,ic,EMIT);for(int s=0;s<2;s++)quad(D.P(s?c+g:c-g,d,y0),D.P(s?c+g:c-g,dd,y0),D.P(s?c+g:c-g,dd,y1),D.P(s?c+g:c-g,d,y1),D.F.u3()*(s?-1:1),ic*.85f,EMIT);quad(D.P(c-g,d,y0),D.P(c+g,d,y0),D.P(c+g,dd,y0),D.P(c-g,dd,y0),UP,hx(0x8a7a68),EMIT);vt_b(D.F,c-g,c+g,d-.02f,d+.08f,y1-.42f,y1,kc,METAL,KO|KT,.03f);VtM m(EMIT);static const f B[5][5]={{-1.15f,.62f,.45f,.95f,.0f},{-.35f,.75f,.5f,1.05f,0},{.5f,.62f,.42f,.7f,0},{-1.1f,.55f,.55f,.6f,.95f},{.52f,.5f,.5f,.5f,.7f}};for(auto&q:B){V3 k=mix(hx(0xc79a62),hx(0xa87848),fabsf(q[0])*.6f);vt_b(D.F,c+q[0],c+q[0]+q[1],q[2],q[2]+.7f,y0+q[4],y0+q[4]+q[3]-.02f,k,EMIT,KYUZ,.025f,1);quad(D.P(c+q[0]+q[1]*.44f,q[2]-.004f,y0+q[4]),D.P(c+q[0]+q[1]*.56f,q[2]-.004f,y0+q[4]),D.P(c+q[0]+q[1]*.56f,q[2]-.004f,y0+q[4]+q[3]-.03f),D.P(c+q[0]+q[1]*.44f,q[2]-.004f,y0+q[4]+q[3]-.03f),D.dis(),k*1.18f,EMIT);}}
 else if(dur==1){D.pano(c-g,c+g,y0,y1,d,hx(0x6a5240),EMIT);if(!LOD){D.pano(c-g,c+g,y1-.4f,y1,d-.04f,kc,LINE);for(int i=0;i<2;i++)D.pano(c-1.f+i*1.1f,c-.1f+i*1.1f,y0,y0+1.2f+i*.4f,d-.04f,i?hx(0xc79a62):hx(0xb98652),EMIT);}}
 else{D.pano(c-g,c+g,y0,y1,d,kc,LINE);if(!LOD){for(int i=0;i<6;i++)vt_b(D.F,c-g,c+g,d-.05f,d,y0+(y1-y0)*i/6+.008f,y0+(y1-y0)*(i+1)/6-.008f,kc,METAL,KO|KU|KT,.022f);for(int i=0;i<2;i++){vt_b(D.F,c-.79f+i*.9f,c-.11f+i*.9f,d-.065f,d-.05f,y0+1.62f,y0+2.0f,VT_KO,PLASTIK,KYUZ|KT,.006f);D.pano(c-.74f+i*.9f,c-.16f+i*.9f,y0+1.66f,y0+1.96f,d-.067f,TS_CAM,GLASS);}}}
 // körük, tampon, dil
 for(int s=0;s<2;s++)kn_b(D.F,s?c+g:c-g-.38f,s?c+g+.38f:c-g,-.55f,0,y0,y1+.42f,si,LINE,LOD?KO|KL|KR:KYUZ);kn_b(D.F,c-g,c+g,-.55f,0,y1,y1+.42f,si,LINE,KO|KU|KT);if(LOD)return;
 kn_b(D.F,c-g+.1f,c+g-.1f,-.42f,0,y0-.12f,y0-.02f,hx(0x9da1a5),LINE);for(int s=0;s<2;s++){f x=s?c+g-.25f:c-g-.05f;kn_b(D.F,x,x+.3f,-.3f,0,.45f,1.02f,TS_SARI);}
 char t[3]={(char)('0'+no%10),0,0};Face X{D.F,true};oz_pano(X,c-.36f,c+.36f,y1+.56f,y1+1.28f,.03f,kor);dk_yaz(dk_dz(X,c,y1+.68f,.055f),t,.48f,DK_KREM);kn_b(D.F,c+g+.5f,c+g+.7f,-.14f,0,2.2f,2.66f,TS_KOMUR);oz_pano(X,c+g+.54f,c+g+.66f,dur?2.25f:2.45f,dur?2.4f:2.61f,.165f,dur?hx(0xd9483a):hx(0x63c06a),EMIT);}
// yerde yanaşma çizgileri: duvar X'te, c ekseninde, L boyunda
static void ts_dokcizgi(const Fr&G,f c,f L){if(LOD==2)return;for(int s=0;s<2;s++)kn_yer(G,c+(s?1.65f:-1.8f),c+(s?1.8f:-1.65f),-L,-.7f,DKC,TS_SARI,LINE);if(!LOD)kn_yer(G,c-1.65f,c+1.65f,-1.f,-.7f,DKC,TS_SARI,LINE);}
// düz merdiven (duvara / siloya): iki kol, basamaklar tek yüz; kafes: güvenlik çemberi. o alt orta nokta, n dışa bakan yatay
static void ts_mrd(V3 o,V3 n,f h,V3 c,bool kafes=true){if(LOD==2||(LOD==1&&h<6))return;V3 s=cross(UP,n);for(int i=0;i<2;i++){V3 a=o+s*(i?.24f:-.24f)+n*.16f;kn_cb(a,a+UP*(h+1.f),LOD?.05f:.03f,c);}if(LOD)return;int m=(int)(h/.5f);for(int i=0;i<m;i++){V3 a=o+n*.17f+UP*(.35f+i*.5f);quad(a-s*.22f-UP*.03f,a+s*.22f-UP*.03f,a+s*.22f+UP*.03f,a-s*.22f+UP*.03f,n,c*1.05f,LINE);}
 if(!kafes)return;auto P=[&](int j,f y){static const f x[]={-.34f,-.26f,.26f,.34f},z[]={.18f,.75f,.75f,.18f};return o+s*x[j]+n*z[j]+UP*y;};for(int j=1;j<3;j++)kn_cb(P(j,2.4f),P(j,h+.9f),.022f,c);for(f y=2.4f;y<h+1.f;y+=1.8f)for(int j=0;j<3;j++){V3 a=P(j,y),b=P(j+1,y),e=UP*.05f;V3 m=norm(cross(b-a,UP));if(dot(m,(a+b)*.5f-o)<0)m=m*-1;quad(a-e,b-e,b+e,a+e,m,c,LINE);quad(a-e,b-e,b+e,a+e,m*-1,c*.8f,LINE);}}
// silo. tip 0: düz yanlı, konik altlı, ayaklı; 1: oluklu sac tahıl ambarı (yere oturur); 2: beton/çelik, düz tepeli
static void ts_silo(const Fr&F,f u,f v,f r,f y0,f H,int tip,V3 c,V3 bant,V3 myon){int n=LOD==2?10:LOD?14:16;V3 q=F.P(u,v,0);
 if(tip==0){f k=min(3.2f,r*1.1f);for(int i=0;i<4;i++){f a=(i+.5f)*1.5708f;f x=u+cosf(a)*r*.86f,z=v+sinf(a)*r*.86f;if(LOD<2)kn_b(F,x-.14f,x+.14f,z-.14f,z+.14f,0,y0+k+.4f,hx(0x8f9296),LINE,KDIK);else if(i==2)kn_b(F,u-r*.7f,u+r*.7f,v-r*.7f,v+r*.7f,0,y0+k,hx(0x8f8d90),LINE,KDIK);}if(LOD<2)kn_sil(q+UP*y0,k,.35f,r,n,c*.9f,PLAIN,false);if(LOD<2)kn_sil(q+UP*(y0+k-.12f),.34f,r+.07f,r+.07f,n,c*.8f,PLAIN,true);y0+=k;}
 kn_sil(q+UP*y0,H-y0,r,r,n,c,PLAIN,tip==2);if(tip!=2)kn_sil(q+UP*H,r*(tip==1?.52f:.3f),r+(tip==1?.12f:0),.35f,n,c*(tip==1?.88f:.96f),PLAIN,true);
 if(LOD==2){if(bant.x>=0)kn_sil(q+UP*(H-2.6f),1.5f,r+.09f,r+.09f,n,bant,PLAIN,false);return;}
 if(tip==1){int m=LOD?3:(int)((H-y0)/1.05f);for(int i=1;i<m;i++)kn_sil(q+UP*(y0+(H-y0)*i/m-.05f),LOD?.2f:.12f,r+.045f,r+.045f,n,c*.8f,PLAIN,false);}else if(!LOD)for(int i=1;i<4;i++)kn_sil(q+UP*(y0+(H-y0)*i/4),.1f,r+.04f,r+.04f,n,c*.86f,PLAIN,false);
 if(bant.x>=0)kn_sil(q+UP*(H-2.6f),1.5f,r+.075f,r+.075f,n,bant,PLAIN,false);
 {f z=H+(tip==1?r*.52f:tip==2?0.f:r*.3f);kn_sil(q+UP*(z-.05f),.5f,.4f,.4f,8,hx(0x9b9ea2),PLAIN,true);}
 if(!LOD){int m=9;for(int i=0;i<m;i++){f a=i*6.28318f/m,b=(i+1)*6.28318f/m;V3 A=F.P(u+cosf(a)*(r-.08f),v+sinf(a)*(r-.08f),H),B=F.P(u+cosf(b)*(r-.08f),v+sinf(b)*(r-.08f),H);kn_cb(A,A+UP*1.05f,.03f,TS_SARI);kn_cb(A+UP*1.05f,B+UP*1.05f,.03f,TS_SARI);}}
 if(myon.x!=0||myon.z!=0)ts_mrd(q+myon*r+UP*.1f,myon,H,hx(0x7f8388));}
// iki nokta arası kapalı bant galerisi / köprü: a, b taban ortası; w en, h boy; pencere kuşağı
static void ts_bant(V3 a,V3 b,f w,f h,V3 c,V3 cati,int ayak=0,f yer=0){V3 t=norm(b-a),s=norm(cross(t,UP))*(w/2),up=UP*h;quad(a-s,b-s,b-s+up,a-s+up,s*-1,c,PLAIN);quad(a+s,b+s,b+s+up,a+s+up,s,c,PLAIN);{V3 o=norm(s)*.12f;quad(a-s-o+up,b-s-o+up,b+s+o+up,a+s+o+up,UP,cati,LINE);if(LOD<2){quad(a-s,b-s,b+s,a+s,UP*-1,c*.7f,PLAIN);for(int i=0;i<2;i++){V3 k=(s+o)*(i?1.f:-1.f);quad(a+k+up,b+k+up,b+k+up-UP*.18f,a+k+up-UP*.18f,s*(i?1:-1),cati*.85f,LINE);}}}
 f L=sqrtf(dot(b-a,b-a));V3 n=norm(s);if(LOD<2)for(int i=0;i<2;i++){V3 k=(s+n*.03f)*(i?1.f:-1.f);int m=LOD?1:max(2,(int)(L/2.4f));for(int j=0;j<m;j++){f p=(j+.14f)/m,q=(j+.86f)/m;V3 A=a+(b-a)*p+k+UP*(h*.48f),B=a+(b-a)*q+k+UP*(h*.48f);quad(A,B,B+UP*(h*.26f),A+UP*(h*.26f),n*(i?1:-1),TS_CAM,GLASS);}}
 for(int i=0;i<ayak;i++){V3 p=a+(b-a)*((i+.5f)/ayak);for(int j=0;j<2;j++){V3 k=s*(j?1.f:-1.f);V3 e={p.x+k.x*1.5f,yer,p.z+k.z*1.5f};if(LOD<2||!j)kn_cb(e,p+k*(LOD==2?.0f:.9f),LOD==2?.2f:.12f,hx(0x8f9296));}if(!LOD){f y=(p.y+yer)*.5f;V3 k=s*1.2f;kn_cb({p.x-k.x,y,p.z-k.z},{p.x+k.x,y,p.z+k.z},.07f,hx(0x8f9296));}}}
// kafes kule (asansör / su kulesi ayağı): dört ayak, yatay ve çapraz kuşaklar
static void ts_kafes(const Fr&F,f u,f v,f a0,f a1,f y0,f y1,int kat,V3 c,f r=.1f){auto P=[&](int i,f t){f a=a0+(a1-a0)*t;static const f x[]={-1,1,1,-1},z[]={-1,-1,1,1};return F.P(u+x[i]*a,v+z[i]*a,y0+(y1-y0)*t);};if(LOD==2){for(int i=0;i<4;i+=1)kn_cb(P(i,0),P(i,1),r*1.4f,c);return;}for(int i=0;i<4;i++)kn_cb(P(i,0),P(i,1),r,c);for(int k=0;k<kat;k++)for(int i=0;i<4;i++){int j=(i+1)&3;f t0=k/(f)kat,t1=(k+1)/(f)kat;if(!LOD||k==kat-1)kn_cb(P(i,t1),P(j,t1),r*.7f,c);if(!LOD)kn_cb(P(i,k&1?t1:t0),P(j,k&1?t0:t1),r*.5f,c);}}
// güvenlik kulübesi + kollu bariyer(ler)
static void ts_kulube(const Fr&F,f u,f v,V3 c,f kol,int yon,f kol2=0){OBJ++;kn_b(F,u-1.9f,u+1.9f,v-1.7f,v+1.7f,0,DKK,OZ_KERB,LINE,KDIK|KU,OZ_KAL,KALDIRIM);kn_b(F,u-1.3f,u+1.3f,v-1.1f,v+1.1f,DKK,2.75f,DK_KREM,PLAIN,KDIK);for(int s=0;s<4;s++){Face X=oz_yuz(F,u-1.3f,u+1.3f,v-1.1f,v+1.1f,s);f l=s<2?2.6f:2.2f;oz_pano(X,.15f,l-.15f,1.15f,2.35f,LOD==2?.09f:.03f,s==0?hx(0xe2bd78):TS_CAM,s==0?EMIT:GLASS);if(!LOD){oz_pano(X,l/2-.04f,l/2+.04f,1.15f,2.35f,.055f,c);oz_pano(X,0,l,.35f,.6f,.03f,c);}}kn_b(F,u-1.75f,u+1.75f,v-1.6f,v+1.6f,2.75f,3.0f,c,LINE,KHEP|KT);if(kol>0)anit_bariyer(F,u+(yon==0?2.1f:-2.1f),v,kol,yon);if(kol2>0)anit_bariyer(F,u+(yon==0?-2.1f:2.1f),v+.2f,kol2,yon==0?2:0);if(!LOD)kn_klima(F,u-.4f,v+.6f,3.f,.6f);}
// taşıt kantarı: V boyunca tabla, iki uç rampası, yan kuşak, ekran direği
static void ts_kantar(const Fr&F,f u,f v0,f v1){OBJ++;f a=u-1.6f,b=u+1.6f,y=.3f;V3 c=hx(0x7f858c);kn_b(F,a,b,v0+1.6f,v1-1.6f,0,y,hx(0x5a5d64),LINE,KDIK|KU,c,LINE);for(int s=0;s<2;s++){f p=s?v1-1.6f:v0+1.6f,q=s?v1:v0;quad(F.P(a,p,y),F.P(b,p,y),F.P(b,q,DKY+.03f),F.P(a,q,DKY+.03f),UP,TS_BETK,LINE);if(LOD<2)for(int e=0;e<2;e++)kn_u(F.P(e?b:a,p,y),F.P(e?b:a,q,DKY),F.P(e?b:a,p,DKY),F.u3()*(e?1:-1),TS_BETK*.85f,LINE);}
 if(LOD==2)return;for(int s=0;s<2;s++)kn_b(F,s?b-.16f:a+.04f,s?b-.04f:a+.16f,v0+1.7f,v1-1.7f,y,y+.14f,TS_SARI,LINE);if(LOD)return;int n=5;for(int i=1;i<n;i++)kn_yer(F,a+.2f,b-.2f,v0+1.6f+(v1-v0-3.2f)*i/n-.04f,v0+1.6f+(v1-v0-3.2f)*i/n+.04f,y+.025f,c*.75f,LINE);
 f z=v0+2.f;dk_dir(F,b+.8f,z,0,2.6f,.07f,TS_KOMUR);kn_b(F,b+.1f,b+1.5f,z-.12f,z+.12f,2.6f,3.4f,TS_KOMUR,LINE,KHEP|KT);dk_yaz(dk_dz(mkFace(F.p(b+.8f,z-.12f),F.U,F.V*-1),0,2.78f,.03f),"18.40",.42f,hx(0xff7a50),false,0,0,EMIT);}
// sandviç panel dikişleri ve sac etek (X yüzünde)
static void ts_dikis(KDuvar&D,f y0,f y1,V3 c,f adim=3.f){if(LOD)return;int n=max(1,(int)roundf(D.l/adim));for(int i=1;i<n;i++){f u=D.l*i/n;for(auto&g:D.bos(u-.04f,u+.04f,y0,y1)){/*yarım yuvarlak panel kaburgası*/f a=g.first,b=g.second;const Fr&F=D.F;if(b-a<.06f){D.pano(a,b,y0,y1,-.022f,c,LINE);continue;}const f X[]={0,.26f,.74f,1},Z[]={0,-.032f,-.032f,0};V3 N[4]={norm(F.u3()*-1.f-F.v3()*.5f),norm(F.u3()*-.5f-F.v3()),norm(F.u3()*.5f-F.v3()),norm(F.u3()-F.v3()*.5f)};for(int j=0;j<3;j++){size_t z=T.size();V3 p=D.P(a+(b-a)*X[j],Z[j],y0),q=D.P(a+(b-a)*X[j+1],Z[j+1],y0),h=UP*(y1-y0);tri(p,q,q+h,N[j],c,LINE);T[z].n[1]=T[z].n[2]=N[j+1];tri(p,q+h,p+h,N[j],c,LINE);T[z+1].n[1]=N[j+1];}}}}
// cephe önünde çelik saçak (askı çubuklu)
static void ts_sacak(const Fr&G,f a,f b,f y,f dep,V3 c){kn_b(G,a,b,-dep,0,y,y+.28f,c,LINE,KYUZ|KT);if(LOD)return;int n=max(1,(int)((b-a)/5));for(int i=0;i<=n;i++){f u=a+.2f+(b-a-.4f)*i/n;kn_cb(G.P(u,-dep+.2f,y+.28f),G.P(u,0,y+1.5f),.035f,IRON);}}
// arsa çevresi: çit; önde sokak tarafı açık bırakılan aralıklar (u0,u1 çiftleri)
static void ts_cevre(const Fr&F,f w,f d,V3 c,std::initializer_list<P2> on,f h=2.1f){OBJ++;const f a=LOD?9.f:6.f;oz_cit(F,.3f,d-.3f,w-.3f,d-.3f,h,0,c,a);oz_cit(F,.3f,.5f,.3f,d-.3f,h,0,c,a);oz_cit(F,w-.3f,.5f,w-.3f,d-.3f,h,0,c,a);for(auto&q:on)oz_cit(F,q.x,.5f,q.z,.5f,1.05f,0,c,5.f);}
// adlı taş künye: giriş çiminde alçak duvar + yazı
static void ts_kunye(const Fr&F,f u,f v,const char*yz,V3 a,V3 b,f en=6.4f,f y=DKK){OBJ++;y+=.55f;kn_b(F,u-en/2-.3f,u+en/2+.3f,v-.35f,v+.35f,0,y+.35f,TS_TAS,LINE,KHEP);kn_b(F,u-en/2,u+en/2,v-.18f,v+.18f,y+.35f,y+1.75f,a,LINE,KHEP);Face X=mkFace(F.p(u,v-.18f),F.U,F.V*-1);f h=min(.8f,(en-.6f)/dk_yazEn([&]{static char t[32];int i=0;for(;yz[i]&&i<31;i++)t[i]=toupper(yz[i]);t[i]=0;return t;}(),1.f));ts_yaz(dk_dz(X,0,y+1.05f-h/2,.03f),yz,h,b,true);if(LOD<2)oz_pano(X,-en/2,en/2,y+.35f,y+.47f,.025f,b);}
// ------------------------------------------------------------------ GIDA FABRİKASI 90 x 62
static void ts_gidafab(const Fr&F0,f w,f d,int k){
 k%=2;Fr F=k?ts_ayna(F0,w):F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 pn=k?hx(0xe2dccd):hx(0xe9e4d6),ana=k?hx(0xb5522f):hx(0x3f7f5a),alt=k?hx(0xe3b04a):hx(0xe59a3a),sil=k?hx(0xb9bdbf):hx(0xe6e2d8),ko=hx(0x474a52),tg=hx(0xa8644f),kr=hx(0xe9e1d0);
 const f a0=23,a1=65,b0=21,b1=49,H=10.2f; // üretim holü
 // ------------ zemin: yeşil, kaldırım, çizgiler
 dk_ada(F,23.f,65.f,.3f,9.5f,1.2f,OZ_CIM,GRASS);dk_ada(F,.3f,2.f,.3f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,2.05f,20.6f,16.2f,20.2f,.6f,OZ_CIM,GRASS);dk_ada(F,20.7f,47.f,9.55f,b0+.3f,.4f,OZ_KAL,KALDIRIM);
 dk_ada(F,2.05f,a1,d-3.4f,d-.3f,.6f,OZ_CIM,GRASS);if(LOD<2){kn_yer(F,2.1f,a0-.1f,20.4f,d-3.6f,DKY+.03f,TS_BET,PLAIN);kn_yer(F,a1+.1f,a1+11.f,b0,b1+.6f,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,a0-.1f,a1,b1,d-3.6f,DKY+.03f,TS_BET*.97f,PLAIN);}else kn_yer(F,2.1f,a0,20.4f,d-3.6f,DKY+.03f,TS_BET,PLAIN);
 OBJ++;dk_gozU(F,10.2f,15.f,2.4f,8,1,0);for(int i=0;i<8;i++)if(i!=4&&i!=1)ts_ar(F,3.65f+i*2.5f,12.5f,1,i==6?1:0);dk_cizgi(F,2.6f,4.8f,22.f,4.8f,DK_CZG,2.4f,1.8f);dk_ok(F,8.f,2.9f,0);dk_ok(F,18.f,2.9f,0);dk_yaya(F,20.9f,22.6f,2.4f,9.2f,false);
 // yükleme avlusu yolları
 dk_ok(F,79.5f,16.f,1,3.2f);dk_ok(F,85.5f,20.f,3,3.2f);dk_cizgi(F,82.6f,1.f,82.6f,44.f,DK_CZG,3.f,2.4f);dk_tara(F,66.5f,76.f,51.4f,54.8f,TS_SARI,1.6f);
 // ------------ üretim holü
 KPen p;p.st=3;p.dog=ko;p.tas=kr;p.len=0;p.den=false;p.hafif=true;p.perde=false;OBJ++;
 auto hol=[&](KDuvar&D,int s){
  if(s==3)for(int i=0;i<4;i++){f c=4.2f+i*6.4f;ts_dok(D,c,i+1,ana,i!=2);}
  else if(s==0){for(int i=0;i<5;i++)kn_pen(D,25.6f+i*3.2f,k?4.95f:6.3f,2.5f,1.2f,p,h(1,i));kn_garaj(D,28.f,4.2f,4.4f,ana,2);ts_kapi(D,34.5f,1.1f,2.2f,ana,kr,6,0,ko,LINE,.2f);kn_pen(D,37.f,1.2f,3.2f,1.8f,p,h(9));}
  else if(s==1){for(int i=0;i<7;i++)kn_pen(D,2.4f+i*5.6f,6.6f,3.6f,1.2f,p,h(2,i));for(int i=0;i<2;i++)kn_garaj(D,8.f+i*20.f,3.6f,4.f,ana,2);ts_kapi(D,19.f,1.1f,2.2f,ana,kr,6,0,ko,LINE,.2f);}
  else for(int i=0;i<3;i++)kn_pen(D,3.f+i*8.6f,6.6f,3.8f,1.2f,p,h(3,i));
  if(LOD<2){D.serit(0,.75f,hx(0x8f8a84));f HW=D.h;D.serit(HW-1.05f,HW-.2f,ana);if(!LOD)D.serit(HW-1.35f,HW-1.17f,alt);}else D.pano(0,D.l,D.h-1.3f,D.h-.2f,-.1f,ana,LINE);ts_dikis(D,.8f,D.h-1.4f,pn*.86f);};
 if(k==0){kn_govde(F,a0,a1,b0,b1,0,H,pn,PLAIN,hol);kn_duzcati(F,a0,a1,b0,b1,H-.8f,.8f,pn,ko);}
 else{ // üç beşik çatılı hol: mahyalar V boyunca
  kn_govde(F,a0,a1,b0,b1,0,H-1.2f,pn,PLAIN,hol);for(int i=0;i<3;i++){f x0=a0+14*i,x1=x0+14,y0=H-1.2f;for(int s=0;s<2;s++){f v=s?b1:b0;kn_u(F.P(x0,v,y0),F.P(x1,v,y0),F.P(x0+7,v,y0+2.6f),F.v3()*(s?1:-1),ana,LINE);if(LOD<2){Face X=mkFace(F.p(x0+7,v),F.U,F.V*(s?1:-1));oz_disk(X,0,y0+1.05f,.62f,10,.04f,kr);if(!LOD)for(int j=0;j<3;j++)oz_pano(X,-.45f,.45f,y0+.72f+j*.25f,y0+.82f+j*.25f,.07f,ko);}}
   for(int s=0;s<2;s++){f e=.0f,x=s?x1:x0,m=x0+7;V3 A=F.P(x,b0-.35f,y0+e),B=F.P(x,b1+.35f,y0+e),C=F.P(m,b1+.35f,y0+2.6f),D=F.P(m,b0-.35f,y0+2.6f);quad(A,B,C,D,UP,hx(0x8b8f96)*(s?.97f:1),LINE,{0,0});if(LOD<2)for(int q=0;q<2;q++){V3 P=q?B:A,Q=q?C:D,dn={0,-.3f,0};quad(P,Q,Q+dn,P+dn,F.v3()*(q?1:-1),kr,LINE);}
    if(!LOD)for(int j=1;j<8;j++){f v=b0+(b1-b0)*j/8;V3 u=UP*.03f,z=F.v3()*.05f;V3 a=F.P(x,v,y0)+u,b=F.P(m,v,y0+2.6f)+u;quad(a-z,b-z,b+z,a+z,UP,hx(0x74787f),LINE);}
    if(LOD<2)for(int j=0;j<2;j++){f v=b0+7+j*12.f,t0=.3f,t1=.75f;auto P=[&](f t,f vv){return F.P(x+(m-x)*t,vv,y0+2.6f*t+.07f);};quad(P(t0,v),P(t0,v+3.2f),P(t1,v+3.2f),P(t1,v),UP,hx(0xb9ccd2),GLASS);}}
   if(LOD<2)kn_b(F,x0+6.6f,x0+7.4f,b0+3,b1-3,y0+2.35f,y0+3.05f,hx(0xa7abb0),LINE,KDIK|KU);}}
 if(LOD<2)for(int s=0;s<2;s++){Face X=mkFace(F.p(s?a0:a0,s?b1:b0),F.U,F.V*(s?1:-1));static const f IU[2][3]={{3.f,24.9f,41.45f},{7.f,23.8f,41.45f}};for(int i=0;i<3;i++)if(!LOD)vt_inis(X.F,IU[s][i],.0f,H-(k?1.5f:1.35f),mix(ko,hx(0x8f9296),.35f));}
 // dış yüzde büyük yazı
 {Face X=mkFace(F.p(a0,b0),F.U,F.V*-1);ts_yaz(dk_dz(X,33.5f,(k?6.55f+.0f:8.05f),.05f),k?"FLOUR MILL":"FOOD FACTORY",.72f,ana,true);}
 // rampa önü saçak ve çizgiler, kamyonlar
 {Fr G=kn_yuz(F,a0,a1,b0,b1,3);ts_sacak(G,1.4f,26.4f,6.f,2.2f,ko);for(int i=0;i<4;i++){f c=4.2f+i*6.4f;ts_dokcizgi(G,c,10.5f);if(i!=2)ts_kamyon(F,a1+.75f+4.3f,b0+c,0);}if(LOD<2){kn_basamak(G.at(24.8f,0),.0f+.6f,.0f+1.2f,4,TS_BET,true);}}
 // çatı donanımı
 if(k==0){f y=H-.8f;for(int i=0;i<4;i++)oz_isiklik(F,a0+5.f+i*9.6f,b0+3.2f,y,5.2f,1.8f);for(int i=0;i<3;i++){anit_fan(F,a0+4.f+i*7.f,b0+9.f,y,4.4f,2.2f,1.8f);}anit_boru(F,a0+4.f,a0+34.f,b0+13.2f,y);dk_baca(F,a0+33.4f,b0+13.02f,y+.12f,3.f);for(int i=0;i<5;i++)if(LOD<2)kn_sil(F.P(a0+26.f+i*3.f,b0+8.6f,y),2.2f,.5f,.5f,9,hx(0xc4c7c9)),kn_sil(F.P(a0+26.f+i*3.f,b0+8.6f,y+2.4f),.5f,.75f,.15f,9,hx(0xa9acb0));anit_gunes(F,a0+3.f,a0+27.f,b0+16.8f,b0+25.5f,y);}
 // ------------ büro (ön): iki kat, tuğla ve cam
 OBJ++;{f o0=a0+.6f,o1=a0+22.f,z0=12.2f,z1=b0,OH=7.7f;kn_govde(F,o0,o1,z0,z1,0,OH,k?pn:tg,k?STUCCO:BRICK,[&](KDuvar&D,int s){KPen q=p;q.den=true;q.perde=true;q.tas=kr;if(s==0){kn_giydirme(D,8.6f,13.2f,.35f,3.5f,2,1.15f,.08f,ana,kr,.1f,h.alt(5),0,.45f);for(int j=0;j<2;j++)for(int i=0;i<2;i++){kn_pen(D,.9f+i*3.8f,1.05f+j*3.45f,3.1f,1.75f,q,h(20+j,i));kn_pen(D,14.f+i*3.7f,1.05f+j*3.45f,3.f,1.75f,q,h(22+j,i));}}else for(int j=0;j<2;j++)for(int i=0;i<2;i++)kn_pen(D,.9f+i*4.f,1.05f+j*3.45f,3.f,1.75f,q,h(24+j,s*4+i));D.serit(3.55f,3.8f,k?ana:kr);},0,0,13);kn_duzcati(F,o0,o1,z0,z1+.0f,OH-.6f,.6f,k?pn:tg,k?ana:kr);
  kn_b(F,o0+8.f,o0+13.8f,z0-2.f,z0,3.3f,3.55f,ana,LINE,KYUZ|KT);if(LOD<2){for(int s=0;s<2;s++)oz_sil(F,o0+(s?13.5f:8.3f),z0-1.75f,DKK,3.3f,.08f,.08f,7,TS_CELIK);Face X=mkFace(F.p(o0+10.9f,z0),F.U,F.V*-1);oz_pano(X,-1.f,1.f,DKK,2.5f,.16f,ko);for(int s=0;s<2;s++)oz_pano(X,s?.06f:-.88f,s?.88f:-.06f,.35f,2.38f,.19f,DK_IC,EMIT);}
  dk_klima(F,o0+2.f,z0+3.6f,OH-.6f,2.6f,1.5f,1.2f);dk_klima(F,o0+15.f,z0+3.f,OH-.6f,2.f,1.3f,1.1f);dk_mantar(F,o0+7.f,z0+5.f,OH-.6f);oz_isiklik(F,o0+9.6f,z0+2.8f,OH-.6f,2.6f,1.8f);}
 // ------------ silolar ve asansör kulesi (sol)
 {f y=DKY+.03f;V3 yk={-1,0,0};(void)yk;V3 mu=F.v3()*-1;
  if(k==0){for(int i=0;i<2;i++)for(int j=0;j<3;j++){OBJ++;f u=6.6f+i*7.2f,v=26.6f+j*7.2f;ts_silo(F,u,v,3.2f,.9f,18.5f,0,sil,i==0&&0?V3{-1,0,0}:ana,j==0?mu:V3{0,0,0});}
   if(LOD<2){OBJ++;kn_b(F,9.6f,10.8f,25.f,42.6f,19.9f,20.05f,hx(0x8f9296),LINE,KHEP|KT);kn_b(F,9.75f,10.65f,25.f,42.6f,20.6f,21.5f,hx(0xc9ccce),PLAIN,KHEP|KT);for(int s=0;s<2;s++)kn_korkuluk(F.P(s?10.75f:9.65f,25.f,20.05f),F.P(s?10.75f:9.65f,42.6f,20.05f),1.05f,TS_SARI,2.2f);for(int j=0;j<3;j++)for(int i=0;i<2;i++)kn_cb(F.P(10.2f,26.6f+j*7.2f,20.9f),F.P(6.6f+i*7.2f,26.6f+j*7.2f,19.7f),.2f,hx(0xc9ccce));}
  }else for(int i=0;i<2;i++)for(int j=0;j<2;j++){OBJ++;ts_silo(F,6.9f+i*8.9f,27.f+j*9.2f,4.1f,.1f,12.6f,1,sil,V3{-1,0,0},j==0?mu:V3{0,0,0});}
  // asansör kulesi
  OBJ++;f eu=10.2f,ev=k?44.6f:46.4f,EH=k?21.f:24.f;ts_kafes(F,eu,ev,1.7f,1.7f,y,EH-3.f,6,hx(0x8c9095),.12f);kn_b(F,eu-.55f,eu+.55f,ev-.9f,ev-.1f,y,EH-3.f,hx(0xd0d2d2),PLAIN,KDIK);if(LOD<2)kn_b(F,eu-.4f,eu+.4f,ev+.3f,ev+.9f,y,EH-3.f,hx(0xb9bcbe),PLAIN,KDIK);kn_b(F,eu-2.1f,eu+2.1f,ev-2.1f,ev+2.1f,EH-3.f,EH,ana,PLAIN,KHEP|KT);kn_kirma(F,eu-2.1f,eu+2.1f,ev-2.1f,ev+2.1f,EH,1.1f,ko,LINE,.25f);if(LOD<2)for(int s=0;s<4;s++){Face X=oz_yuz(F,eu-2.1f,eu+2.1f,ev-2.1f,ev+2.1f,s);oz_pano(X,.6f,3.6f,EH-1.9f,EH-.8f,.03f,TS_CAM,GLASS);if(!LOD)oz_pano(X,2.05f,2.15f,EH-1.9f,EH-.8f,.055f,ko);}
  if(k)for(int i=0;i<2;i++)for(int j=0;j<2;j++)if(LOD<2)kn_cb(F.P(eu,ev-1.8f,EH-2.2f),F.P(6.9f+i*8.9f,27.f+j*9.2f,15.1f),.2f,hx(0xc9ccce));
  // galeri: kuleden hole
  OBJ++;ts_bant(F.P(eu+2.f,ev,k?12.6f:13.2f),F.P(a0+1.2f,ev,H-.6f),1.7f,2.1f,pn*.96f,ana,1,y);
  // tahıl boşaltma çukuru sundurması
  OBJ++;{f u=17.4f,v=ev+3.6f;for(int i=0;i<4;i++)if(LOD<2)dk_dir(F,u+(i&1?2.6f:-2.6f),v+(i&2?3.2f:-3.2f),y,5.f,.12f,ana);quad(F.P(u-3.2f,v-3.8f,5.f),F.P(u+3.2f,v-3.8f,5.f),F.P(u+3.2f,v+3.8f,5.9f),F.P(u-3.2f,v+3.8f,5.9f),UP,hx(0x9a9ea4),LINE);if(LOD<2){quad(F.P(u-3.2f,v-3.8f,4.96f),F.P(u+3.2f,v-3.8f,4.96f),F.P(u+3.2f,v+3.8f,5.86f),F.P(u-3.2f,v+3.8f,5.86f),UP*-1,hx(0x6f7278),LINE);kn_yer(F,u-1.6f,u+1.6f,v-2.f,v+2.f,DKC+.02f,hx(0x4a4c52),LINE);}if(!LOD)for(int i=0;i<9;i++)kn_yer(F,u-1.5f,u+1.5f,v-1.85f+i*.43f,v-1.7f+i*.43f,DKC+.05f,hx(0x9a9da1),LINE);}}
 // ------------ arka: kazan dairesi, ince baca, süt/yağ tankları, boru köprüsü
 OBJ++;{f y=DKY+.03f;f u=a1-13.f,v=b1+.9f;kn_govde(F,u,u+8.f,b1+.0f,b1+6.f,0,5.4f,k?tg:tg,BRICK,[&](KDuvar&D,int s){if(s==1){kn_garaj(D,1.f,2.6f,3.f,ko,2);kn_pen(D,4.6f,1.5f,2.4f,1.8f,p,h(40));}else if(s!=0)kn_pen(D,1.8f,2.f,2.4f,1.4f,p,h(41,s));},0,0,14);kn_duzcati(F,u,u+8.f,b1,b1+6.f,4.9f,.5f,tg,kr);(void)v;V3 q=F.P(u+6.2f,b1+3.4f,4.9f);kn_sil(q,LOD==2?15.f:15.f,.62f,.5f,10,hx(0xc9ccce),PLAIN,true);if(LOD<2)for(int i=0;i<2;i++)kn_sil(q+UP*(11.f+i*2.2f),1.1f,.6f-.01f*i,.58f-.01f*i,10,i?kr:TS_KIRMIZI,PLAIN,false);
  for(int i=0;i<4;i++){OBJ++;f x=a0+3.2f+i*4.f;V3 o=F.P(x,b1+3.6f,y);kn_sil(o+UP*.5f,5.6f,1.45f,1.45f,12,hx(0xd6d8d8),PLAIN,false);kn_sil(o+UP*6.1f,.5f,1.45f,.3f,12,hx(0xc3c6c8));if(LOD<2){for(int j=0;j<3;j++){f a=j*2.094f;kn_cb(F.P(x+cosf(a)*1.1f,b1+3.6f+sinf(a)*1.1f,y),F.P(x+cosf(a)*1.1f,b1+3.6f+sinf(a)*1.1f,.7f),.1f,ko);}kn_sil(o+UP*2.8f,.5f,1.49f,1.49f,12,i&1?alt:ana,PLAIN,false);kn_cb(F.P(x,b1+3.6f,6.6f),F.P(x,b1+.0f,6.6f),.12f,hx(0xb9bcbe));}}
  if(LOD<2){kn_cb(F.P(a0+2.f,b1+1.4f,3.4f),F.P(u,b1+1.4f,3.4f),.14f,alt);kn_cb(F.P(a0+2.f,b1+1.f,3.75f),F.P(u,b1+1.f,3.75f),.11f,hx(0x4f83a6));for(int i=0;i<4;i++)kn_b(F,a0+4.f+i*6.6f,a0+4.2f+i*6.6f,b1+.7f,b1+1.7f,y,3.25f,ko,LINE,KDIK|KU);}}
 // palet istifi, varil, forklift yolu, çöp konteyneri
 {OBJ++;f y=DKY+.03f;static const V3 Y[]={hx(0xd9b778),hx(0xc9925a),hx(0xe3dccb),hx(0x7fa3a0)};for(int i=0;i<7;i++)ts_palet(F,68.f+(i%4)*1.6f,56.4f+(i/4)*1.5f,y,1,Y[i%4],1.f+(i%3)*.35f);ts_palet(F,75.f,56.5f,y,6,Y[0],0);ts_palet(F,76.6f,56.5f,y,4,Y[0],0);for(int i=0;i<4;i++)ts_varil(F,79.f+(i&1)*.7f,56.8f+(i/2)*.7f,y,i==2?alt:hx(0x3f6ea6));dk_copluk(F,83.f,88.6f,57.6f,60.6f,0,TS_KOMUR);}
 // giriş: kantar, kulübe, bariyer; tır kapısı sağda
 ts_kantar(F,76.6f,8.f,20.f);ts_kulube(F,72.f,5.2f,ana,3.6f,0);if(LOD<2)dk_cizgi(F,74.2f,2.2f,89.f,2.2f,DK_CZG);
 // ön bahçe: künye, bayraklar, ağaçlar, çit çalıları, direkler
 ts_kunye(F,56.f,3.f,k?"SHEAF FLOUR":"HARVEST FOODS",ana,kr,8.4f);for(int i=0;i<3;i++)ts_bayrak(F,48.2f+i*1.7f,3.2f,8.6f-(i&1)*.0f,i==1?kr:ana,i==1?ana:alt,DKK-.1f,1.6f);{static const f x[]={26,31.5f,37,42.5f,62.5f};for(int i=0;i<5;i++)ts_agac(F,x[i],3.6f+(i&1)*1.f,5.4f+(i%3)*.6f,i+k);}
 for(int i=0;i<3;i++)ts_agac(F,5.f+i*6.2f,18.2f,4.6f+(i&1)*.6f,i+2);for(int i=0;i<6;i++)ts_agac(F,8.f+i*10.2f,d-2.7f,5.2f+(i%3)*.5f,i+1);dk_cit(F,24.f,46.5f,8.4f,9.2f,1.f,k+1);
 anit_direk(F,12.5f,7.6f,7.f,true);anit_direk(F,82.6f,24.f,8.5f,true);anit_direk(F,82.6f,42.f,8.5f,true);anit_direk(F,21.8f,b1+7.f,7.5f,false);if(LOD<2){dk_bisiklet(F,40.4f,10.8f,4);Fr G{F.p(28.f,11.f),F.U*-1,F.V*-1};sk_bank(G,k);dk_kova(F,30.f,11.2f,ana);sk_hidrant(Fr{F.p(48.6f,18.f),F.U,F.V},1);}
 ts_cevre(F,w,d,ko,{P2{23.5f,64.5f},P2{65.4f,69.6f}});ts_buda(bi,.10f,2.7f);}
// ------------------------------------------------------------------ ÇAĞDAŞ FABRİKA / LOJİSTİK 100 x 66
static void ts_modernfab(const Fr&F0,f w,f d,int k){
 k%=2;Fr F=k?ts_ayna(F0,w):F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 pn=k?hx(0xd9dad6):hx(0x59616b),ana=k?hx(0x2f5f94):hx(0xd9822b),ko=hx(0x3b3f48),kr=hx(0xeeeae0),dik=pn*(k?.84f:1.18f),alt=k?hx(0xe2b040):hx(0xe9e4d6);
 const f a0=18,a1=84,b0=24,b1=61,H=11.4f;f HB=k?17.5f:H; // k1: arka üçte bir yüksek raflı depo
 // zemin
 dk_ada(F,31.f,58.f,.3f,4.4f,1.1f,OZ_CIM,GRASS);dk_ada(F,.3f,2.2f,.3f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,2.25f,8.3f,17.f,d-.3f,.8f,OZ_CIM,GRASS);dk_ada(F,8.35f,17.9f,30.3f,b1+.05f,.3f,OZ_CIM,GRASS);dk_ada(F,8.35f,84.f,b1+.1f,d-.3f,.6f,OZ_CIM,GRASS);dk_ada(F,8.4f,35.4f,12.6f,b0+.2f,.6f,OZ_KAL,KALDIRIM);dk_ada(F,8.4f,17.9f,b0+.25f,30.2f,.2f,OZ_KAL,KALDIRIM);
 if(LOD<2)kn_yer(F,36.f,a1+1.5f,b0-10.8f,b0,DKY+.03f,TS_BETZ,PLAIN);if(!LOD)for(int i=1;i<8;i++)kn_yer(F,36.f+i*6.1f-.03f,36.f+i*6.1f+.03f,b0-10.7f,b0-.1f,DKC-.02f,TS_BETZ*.84f,LINE);
 // otopark (ön sol), şarj gözleri; yol çizgileri
 OBJ++;dk_gozU(F,7.2f,12.f,3.f,11,1,3,2.5f);for(int i=0;i<11;i++)if(i%4!=3)ts_ar(F,4.25f+i*2.5f,9.5f,1,0);if(LOD<2)for(int i=0;i<3;i++)dk_sarj(F,6.75f+i*2.5f,12.3f,DK_YESIL,false);dk_cizgi(F,3.f,3.6f,30.f,3.6f,DK_CZG,2.4f,1.8f);dk_ok(F,8.f,2.2f,0);dk_ok(F,22.f,5.2f,2);
 dk_cizgi(F,62.f,8.4f,97.f,8.4f,DK_CZG,3.f,2.4f);dk_ok(F,79.f,5.f,2,3.f);dk_ok(F,79.f,11.2f,0,3.f);dk_ok(F,92.f,18.f,1,3.f);dk_yaya(F,31.2f,35.2f,5.2f,12.f,false);
 // tır bekleme alanı: sağ şeritte dört uzun göz (kamyon yerleri)
 OBJ++;for(int i=0;i<=5;i++)dk_cizgi(F,86.2f+0,27.f+i*4.f,97.8f,27.f+i*4.f,DK_CZG);dk_cizgi(F,97.8f,27.f,97.8f,47.f,DK_CZG);for(int i=0;i<5;i++)if(i!=2)ts_kamyon(F,92.4f,29.f+i*4.f,2);if(!LOD)dk_yerikon(F,92.f,37.f,2.6f,DKI_P);dk_tara(F,86.4f,97.6f,50.f,53.f,TS_SARI,1.6f);
 // ------------ ana hol
 KPen p;p.st=3;p.dog=ko;p.tas=kr;p.len=0;p.den=false;p.hafif=true;p.perde=false;OBJ++;const f bm=k?46.f:b1;
 auto hol=[&](KDuvar&D,int s,f HH,bool arka){f L=D.l;
  if(s==0&&!arka){for(int i=0;i<6;i++)ts_dok(D,L-3.6f-i*7.1f,i+1,ana,(i!=1&&i!=4)?1:0);for(int i=0;i<6;i++)kn_pen(D,L-5.1f-i*7.1f,8.1f,3.f,1.1f,p,h(1,i));}
  else if(s==1&&(arka||!k)){for(int i=0;i<3;i++)kn_garaj(D,6.f+i*22.f,4.f,4.4f,ana,2);for(int i=0;i<9;i++)kn_pen(D,2.4f+i*7.1f,8.1f,4.2f,1.1f,p,h(2,i));ts_kapi(D,16.f,1.1f,2.2f,ana,kr,6,0,ko,LINE,.2f);ts_kapi(D,44.f,1.1f,2.2f,ana,kr,6,0,ko,LINE,.2f);}
  else if(s==3){int n=(int)(L/7.4f);for(int i=0;i<n;i++)kn_pen(D,2.f+i*7.3f,8.1f,4.2f,1.1f,p,h(3,i+arka*9));if(!arka)kn_garaj(D,L*.5f-2.f,4.f,4.4f,ana,2);else ts_kapi(D,4.f,1.1f,2.2f,ana,kr,6,1,ko,LINE,.2f);}
  else if(s==2){int n=(int)(L/7.4f);for(int i=0;i<n;i++)kn_pen(D,2.f+i*7.3f,8.1f,4.2f,1.1f,p,h(4,i+arka*9));}
  if(LOD==2)D.pano(0,D.l,6.1f,6.9f,-.1f,ana,LINE);if(LOD<2){D.serit(0,.6f,hx(0x8f8a84));D.serit(6.1f,6.9f,ana);if(!LOD)D.serit(HH-.5f,HH-.12f,k?ana:ko);}
  // renk geçişli düşey panolar (köşe süsü)
  if(LOD<2&&(s==0||s==3)&&!arka)for(int i=0;i<(LOD?2:4);i++){f u=s==0?.6f+i*1.3f+16.5f+.0f:L-1.6f-i*1.3f;if(s==0)continue;for(auto&g:D.bos(u,u+.9f,7.1f,HH-.7f))D.pano(g.first,g.second,7.1f,HH-.7f,-.03f,mix(ana,pn,.2f+i*.2f),LINE);}
  ts_dikis(D,.65f,6.05f,dik,3.55f);ts_dikis(D,6.95f,HH-.6f,dik,3.55f);vt_fabcephe(D,HH-.6f,D.c);if(!LOD&&HH>14)for(int i=0;i<3;i++)D.serit(12.2f+i*1.7f,12.5f+i*1.7f,mix(pn,ana,.35f+i*.25f));};
 kn_govde(F,a0,a1,b0,bm,0,H,pn,PLAIN,[&](KDuvar&D,int s){hol(D,s,H,false);},0,0,k?13:15);kn_duzcati(F,a0,a1,b0,bm,H-.8f,.8f,pn,k?ana:ko,hx(0xb7b4b2));
 if(k){OBJ++;kn_govde(F,a0,a1,bm,b1,0,HB,pn,PLAIN,[&](KDuvar&D,int s){if(s==0){D.y0=H-.8f;if(!LOD)for(int i=0;i<3;i++)D.serit(12.2f+i*1.7f,12.5f+i*1.7f,mix(pn,ana,.35f+i*.25f));ts_dikis(D,H+.1f,12.1f,dik,3.55f);return;}hol(D,s,HB,true);});kn_duzcati(F,a0,a1,bm,b1,HB-.8f,.8f,pn,ana,hx(0xb7b4b2));}
 // rampa sırası: kamyonlar, çizgiler, saçak
 {Fr G=kn_yuz(F,a0,a1,b0,b1,0);f L=a1-a0;for(int i=0;i<6;i++){f c=L-3.6f-i*7.1f;ts_dokcizgi(G,c,10.4f);if(i!=1&&i!=4)ts_kamyon(F,a0+c,b0-.75f-4.3f,3);}ts_sacak(G,L-42.4f,L-.6f,6.05f+.92f,2.4f,ko);
  if(LOD<2)for(int i=0;i<7;i++){f u=clampf(L-.1f-i*7.1f,0,L-.1f);if(!LOD)kn_sil(G.P(u-.0f,-.9f,DKY),1.1f,.14f,.14f,7,TS_SARI,PLAIN,true);}}
 // rampalar arası yükselen forklift rampası
 if(LOD<2){OBJ++;f u=a1+.1f;(void)u;Fr G=kn_yuz(F,a0,a1,b0,b1,3);kn_b(G,3.f,6.6f,-1.8f,0,0,1.2f,TS_BET,LINE,KYUZ,TS_BETK,LINE);quad(G.P(6.6f,-1.8f,1.2f),G.P(6.6f,0,1.2f),G.P(13.f,0,DKY+.02f),G.P(13.f,-1.8f,DKY+.02f),UP,TS_BETK,LINE);kn_u(G.P(6.6f,-1.8f,1.2f),G.P(13.f,-1.8f,DKY),G.P(6.6f,-1.8f,DKY),G.v3()*-1,TS_BET*.9f,LINE);kn_korkuluk(G.P(3.1f,-1.7f,1.2f),G.P(6.6f,-1.7f,1.2f),1.f,TS_SARI,.6f);kn_korkuluk(G.P(6.6f,-1.7f,1.2f),G.P(12.9f,-1.7f,DKY),1.f,TS_SARI,.8f);}
 // çatı: ışık şeritleri, güneş tarlası, klima santralleri, kanallar
 OBJ++;{f y=H-.8f;int n=k?5:6;for(int i=0;i<n;i++){f u=a0+20.f+i*(k?9.f:7.6f);kn_b(F,u,u+1.6f,b0+3.f,k?bm-3.f:b0+15.f,y,y+.55f,hx(0xd9d5cc),LINE,KDIK|KU,hx(0xa9c3cc),GLASS);}
  if(!k){for(int i=0;i<4;i++)anit_gunes(F,a0+3.f+i*15.6f,a0+16.f+i*15.6f,b0+18.f,b1-2.6f,y);}else{anit_gunes(F,a0+3.f,a0+31.f,bm+2.f,b1-1.4f,HB-.8f);anit_gunes(F,a0+34.f,a0+62.f,bm+2.f,b1-1.4f,HB-.8f);}
  for(int i=0;i<2;i++){f u=a0+(k?3.f:3.f)+i*7.6f;kn_b(F,u,u+5.6f,b0+6.5f+(k?7.f:0),b0+9.2f+(k?7.f:0),y+.2f,y+2.5f,hx(0xc3c5c6),LINE,KDIK|KU);if(!LOD){Face X=oz_yuz(F,u,u+5.6f,b0+6.5f+(k?7.f:0),b0+9.2f+(k?7.f:0),0);for(int j=0;j<3;j++)oz_pano(X,.3f+j*1.8f,1.7f+j*1.8f,y+.5f,y+2.2f,.03f,j==1?hx(0x6f747b):hx(0xa7aaad));for(int j=0;j<2;j++)oz_sil(F,u+1.5f+j*2.6f,b0+7.85f+(k?7.f:0),y+2.5f,y+2.72f,.8f,.8f,10,hx(0x55555e));}}
  if(LOD<2){f q=b0+(k?17.f:11.f);anit_boru(F,a0+5.6f,a0+16.f,q,y);kn_b(F,a0+15.7f,a0+16.9f,q-.2f,q+1.1f,y,y+1.5f,hx(0xa8a7ac),LINE,KHEP);};for(int i=0;i<3;i++)dk_mantar(F,a0+23.4f+i*(k?9.f:15.2f),b0+9.f,y);}
 // ------------ büro kütlesi: önde, üç katlı, cam + renkli çerçeve; zemin kat içeride
 OBJ++;{f o0=9.6f,o1=34.f,z0=14.6f,z1=30.f,OH=13.2f;V3 oc=k?kr:hx(0xe9e5da);
  kn_govde(F,o0+1.6f,o1-1.6f,z0+1.7f,z1,0,3.75f,ko,PLAIN,[&](KDuvar&D,int s){if(s==0){kn_giydirme(D,.4f,D.l-.4f,.3f,3.2f,1,1.35f,.06f,ko,hx(0x8f9296),.06f,h.alt(6),0,.75f);}else if(s!=1)kn_giydirme(D,.4f,min(D.l-.4f,9.f),.3f,3.2f,1,1.6f,.1f,ko,hx(0x8f9296),.05f,h.alt(7),s,.4f);});
  kn_govde(F,o0,o1,z0,z1,3.75f,OH,oc,PLAIN,[&](KDuvar&D,int s){if(s==1){for(int i=0;i<4;i++)kn_pen(D,2.f+i*5.6f,OH-1.6f+.0f,3.2f,.9f,p,h(8,i));return;}f L=D.l,e=(s==3)?1.f:1.f,b=s==0?L-1.f:(s==3?L-6.4f:L-1.f),a=e;if(s==2)a=1.f;kn_giydirme(D,a,b,4.7f,3.55f,2,k?1.2f:1.5f,.22f,mix(ko,ana,.0f),k?hx(0xf2f0ea):ko,k?.28f:.1f,h.alt(9),s,.26f);});
  if(LOD<2){quad(F.P(o0,z0,3.74f),F.P(o1,z0,3.74f),F.P(o1,z1,3.74f),F.P(o0,z1,3.74f),UP*-1,oc*.75f,PLAIN);}
  kn_duzcati(F,o0,o1,z0,z1,OH-.8f,.8f,oc,ana);for(int i=0;i<4;i++)if(LOD<2)oz_sil(F,o0+.7f+i*(o1-o0-1.4f)/3,z0+.7f,DKK,3.75f,.2f,.2f,9,kr);
  // giriş: renkli portal, döner kapı, büyük ad
  f gu=(o0+o1)/2;OBJ++;kn_b(F,gu-3.2f,gu-2.8f,z0-1.8f,z0+1.6f,DKK,3.5f,ana,LINE,KYUZ);kn_b(F,gu+2.8f,gu+3.2f,z0-1.8f,z0+1.6f,DKK,3.5f,ana,LINE,KYUZ);kn_b(F,gu-3.2f,gu+3.2f,z0-1.8f,z0+1.6f,3.5f,3.73f,ana,LINE,KO|KL|KR|KT|KU);
  if(LOD<2){Face X=mkFace(F.p(gu,z0+1.7f),F.U,F.V*-1);oz_pano(X,-1.3f,1.3f,DKK,2.7f,.17f,ko);for(int s=0;s<2;s++)oz_pano(X,s?.07f:-1.18f,s?1.18f:-.07f,.3f,2.58f,.2f,hx(0xf0d29a),EMIT);if(!LOD)kn_yer(F,gu-1.5f,gu+1.5f,z0-1.2f,z0+.9f,DKK+.03f,ko,PLAIN);}
  Face Y=mkFace(F.p(o0,z0),F.U,F.V*-1);ts_yaz(dk_dz(Y,(o1-o0)/2,OH+.12f,-.12f),k?"STORAGE HUB":"MODERN PANEL",.98f,ana,true);if(LOD<2)kn_b(F,o0+3.4f,o1-3.4f,z0+.16f,z0+.26f,OH+.1f,OH+1.3f,ko,LINE,KHEP);
  dk_klima(F,o0+3.f,z0+8.f,OH-.8f,3.f,1.8f,1.4f);dk_klima(F,o0+7.f,z0+8.4f,OH-.8f,2.2f,1.4f,1.1f);dk_baca(F,o0+18.f,z0+9.f,OH-.68f,2.f);kn_b(F,o0+12.f,o0+16.f,z0+7.f,z0+12.f,OH-.8f,OH+1.7f,oc*.96f,PLAIN,KDIK|KU,OZ_CATI,FLAT);if(LOD<2){kn_yer(F,o0+1.2f,o0+11.f,z0+1.2f,z0+6.f,OH-.75f,OZ_CIM,GRASS);}}
 // ------------ arka sağ: teknik alan (tank, soğutma kulesi, trafo), geri dönüşüm
 OBJ++;{f y=DKY+.03f;if(LOD<2)kn_yer(F,a1+.6f,97.8f,54.f,d-.6f,y,TS_BET,PLAIN);for(int i=0;i<2;i++){V3 q=F.P(88.f+i*4.2f,62.f,y);kn_sil(q,6.4f,1.7f,1.7f,LOD==2?8:14,i?ana:kr,PLAIN,false);kn_sil(q+UP*6.4f,.6f,1.7f,.3f,LOD==2?8:14,hx(0xc3c5c6));if(!LOD)for(int j=0;j<2;j++)kn_sil(q+UP*(2.2f+j*2.f),.14f,1.75f,1.75f,14,i?kr:ana,PLAIN,false);}ts_mrd(F.P(88.f,62.f-1.7f,y),F.v3()*-1,6.4f,hx(0x7f8388));
  for(int i=0;i<2;i++){OBJ++;f u=86.f+i*3.6f,v=55.f;frus(F,u,u+2.8f,v,v+2.8f,y,u+.25f,u+2.55f,v+.25f,v+2.55f,3.1f,hx(0xb9bdbf),PLAIN,hx(0x55555e),LINE);if(LOD<2)oz_sil(F,u+1.4f,v+1.4f,3.1f,3.7f,1.05f,1.15f,10,hx(0xc9cccd),PLAIN,true);if(!LOD){Face X=oz_yuz(F,u,u+2.8f,v,v+2.8f,0);for(int j=0;j<4;j++)oz_pano(X,.2f,2.6f,.4f+j*.35f,.6f+j*.35f,.04f,hx(0x7f858b));}}
  kn_b(F,94.2f,97.2f,55.f,57.4f,y,2.6f,hx(0x8f9a8c),LINE,KDIK|KU);if(!LOD){Face X=oz_yuz(F,94.2f,97.2f,55.f,57.4f,0);for(int s=0;s<2;s++){oz_pano(X,.2f+s*1.35f,1.45f+s*1.35f,.3f,2.35f,.03f,hx(0x7f8a7c));dk_ikon(dk_dz(X,.82f+s*1.35f,1.6f,.055f),.5f,DKI_SIMSEK,0,TS_SARI);}}
  static const V3 Y[]={hx(0xd9b778),hx(0xe3dccb),hx(0x8fa9b0)};for(int i=0;i<4;i++)ts_palet(F,86.4f+i*1.6f,58.2f-.2f,y,1,Y[i%3],1.1f+(i&1)*.4f);}
 // giriş kulübesi, bariyer, künye, bayrak, ağaç, direk, çit
 ts_kulube(F,63.f,6.4f,ana,3.8f,0);ts_kunye(F,44.f,2.3f,k?"NORTH LOGISTICS":"PANEL WORKS",ana,kr,9.4f);for(int i=0;i<3;i++)ts_bayrak(F,51.f+i*1.8f,2.4f,9.f,i==1?kr:ana,i==1?ana:kr,DKK-.1f,1.7f);
 for(int i=0;i<3;i++)ts_agac(F,33.f+i*2.9f-(i==2?.6f:0),2.2f,4.4f+(i&1)*.6f,i+k);for(int i=0;i<5;i++)ts_agac(F,5.f+(i&1)*2.6f,20.6f+i*9.4f,5.6f+(i%3)*.7f,i+2+k);for(int i=0;i<6;i++)ts_agac(F,22.f+i*11.4f,d-2.6f,4.8f+(i%3)*.4f,i+k);dk_cit(F,10.f,17.8f,31.f,32.f,1.1f,2);dk_cit(F,9.f,16.f,13.f,13.6f,.8f,1);dk_cit(F,27.6f,34.6f,13.f,13.6f,.8f,1);
 anit_direk(F,16.8f,6.2f,7.f,true);anit_direk(F,85.2f,14.f,9.f,true);anit_direk(F,85.2f,38.f,9.f,true);anit_direk(F,60.f,9.6f,9.f,true);
 if(LOD<2){dk_bisiklet(F,10.2f,15.8f,-0);Fr G{F.p(14.f,14.1f),F.U,F.V};sk_bank(G,k);dk_kova(F,16.f,14.2f,ko);for(int i=0;i<3;i++)dk_agacsaksi(F,17.4f+i*4.4f,14.f,ko);sk_hidrant(Fr{F.p(35.f,13.4f),F.U,F.V},0);if(!LOD){dk_masa(F,8.6f,28.f,DKK,4,DK_AHS,ana);dk_semsiye(F,8.6f,28.f,DKK,1.4f,ana,kr);dk_masa(F,8.6f,32.4f,DKK,4,DK_AHS,ko);}}
 ts_cevre(F,w,d,ko,{P2{31.3f,61.f}});ts_buda(bi,.06f,1.1f);}
// ------------------------------------------------------------------ TESTERE DİŞLİ TUĞLA FABRİKA 84 x 58
// yuvarlak tuğla baca: sekizgen kaide, incelen gövde, bilezikler, taş taç, paratoner, merdiven
static void ts_tugbaca(const Fr&F,f u,f v,f H,f r0,f r1,V3 c,V3 tas){OBJ++;int n=14;kn_b(F,u-r0*1.35f,u+r0*1.35f,v-r0*1.35f,v+r0*1.35f,0,3.2f,c*.94f,BRICK,KDIK|KU,tas,LINE);if(LOD<2){oz_silme(F,u-r0*1.35f,u+r0*1.35f,v-r0*1.35f,v+r0*1.35f,3.f,3.3f,.12f,tas);kn_b(F,u-.55f,u+.55f,v-r0*1.35f-.03f,v-r0*1.35f,.1f,1.7f,TS_KOMUR,LINE,KO);}
 V3 q=F.P(u,v,3.2f);f h=H-3.2f;kn_sil(q,h,r0,r1,n,c,BRICK,false);if(LOD==2)return;auto R1=[&](f t){return r0+(r1-r0)*t;};kn_sil(q+UP*(h*.90f),.45f,R1(.9f)+.08f,R1(.9f)+.1f,n,tas,PLAIN,true);kn_sil(q+UP*(h-.9f),.9f,r1+.12f,r1+.3f,n,c*.9f,BRICK,false);kn_sil(q+UP*h,.32f,r1+.36f,r1+.32f,n,tas,PLAIN,true);kn_sil(q+UP*(h+.32f),.12f,r1*.78f,r1*.78f,n,hx(0x2f2c33),PLAIN,true);
 if(LOD)return;for(int i=1;i<5;i++)kn_sil(q+UP*(h*i*.18f),.16f,R1(i*.18f)+.06f,R1(i*.18f)+.06f,n,IRON,PLAIN,false);V3 dn=F.v3()*-1;for(int i=0;i<(int)(h/1.1f)-1;i++){f t=(i*1.1f+.6f)/h;V3 a=q+UP*(h*t)+dn*(R1(t)+.1f);quad(a-F.u3()*.25f,a+F.u3()*.25f,a+F.u3()*.25f+UP*.09f,a-F.u3()*.25f+UP*.09f,dn,IRON,LINE);}kn_cb(q+UP*(h+.3f)+F.u3()*r1,q+UP*(h+2.4f)+F.u3()*r1,.03f,IRON);}
// demir ayaklı su kulesi
static void ts_sukule(const Fr&F,f u,f v,f H,V3 c,V3 kb,const char*yz){OBJ++;f r=3.1f,t=H-7.2f;for(int i=0;i<4;i++)if(LOD<2)kn_b(F,u+(i&1?2.6f:-2.6f)-.5f,u+(i&1?2.6f:-2.6f)+.5f,v+(i&2?2.6f:-2.6f)-.5f,v+(i&2?2.6f:-2.6f)+.5f,0,.5f,TS_BET,LINE,KHEP);ts_kafes(F,u,v,2.6f,2.f,.4f,t,3,kb,.16f);kn_b(F,u-2.5f,u+2.5f,v-2.5f,v+2.5f,t,t+.3f,kb,LINE,KHEP|KT);
 V3 q=F.P(u,v,t+.3f);int n=LOD==2?12:16;kn_sil(q,4.3f,r,r,n,c,PLAIN,false);kn_sil(q+UP*4.3f,1.7f,r+.25f,.12f,n,kb*1.05f,PLAIN,true);if(LOD==2)return;for(int i=0;i<4;i++)if(!LOD||i==0||i==3)kn_sil(q+UP*(.05f+i*1.36f),.14f,r+.05f,r+.05f,n,c*.8f,PLAIN,false);kn_sil(F.P(u,v,.4f),t-.1f,.28f,.28f,8,kb*1.1f,PLAIN,false);
 if(!LOD)for(int s=0;s<2;s++){V3 nn=F.v3()*(s?1:-1);DkD D=dk_dz(mkFace(F.p(u,v+(s?1:-1)*(r+.06f)),F.U,F.V*(s?1:-1)),0,t+2.f,0);(void)nn;string b=yz;dk_yaz(D,b.c_str(),.95f,DK_KREM);}ts_mrd(F.P(u+2.35f,v-2.0f,.4f),F.u3(),t+.6f,kb*1.1f,false);}
static void ts_fener(const Fr&F,f u,f v,f y);
static void ts_tuglafab(const Fr&F0,f w,f d,int k){
 k%=2;Fr F=k?ts_ayna(F0,w):F0;OBJ++;const size_t bi=T.size();KH h=kn_tohum();ts_zemin(F,w,d);
 V3 tg=k?hx(0xc0a076):hx(0xa35c49),ts=k?hx(0xe6dbc4):hx(0xdccfb2),dg=k?hx(0x3d5a55):hx(0x3b4250),kp=k?hx(0x2f5f58):hx(0x7d2f2b),dam=k?hx(0x8a6f66):hx(0x7a7f8a),dm=hx(0x54565e);
 const f a0=15,a1=57,b0=18,b1=47,H=7.6f;const int nt=7;const f tl=(a1-a0)/nt,rh=3.1f;
 // zemin: arnavut kaldırımı avlu, kaldırımlar, yeşil
 if(LOD<2)kn_yer(F,a1+.05f,w-.1f,6.4f,d-.1f,DKY+.03f,hx(0x9a8f86),PAVE);else kn_yer(F,a1,w,.1f,d-.1f,DKY+.03f,hx(0x958b83),PAVE);
 dk_ada(F,.3f,2.f,.3f,d-.3f,.4f,OZ_CIM,GRASS);dk_ada(F,14.f,a1-.05f,3.6f,b0+.2f,.5f,OZ_KAL,KALDIRIM);dk_ada(F,14.f,58.5f,.3f,3.55f,.8f,OZ_CIM,GRASS);dk_ada(F,2.05f,a1-.05f,b1+.05f,d-.3f,.6f,OZ_CIM,GRASS);
 dk_ada(F,62.f,68.f,13.6f,18.6f,1.4f,OZ_CIM,GRASS);
 // sol otopark
 OBJ++;dk_gozV(F,2.4f,7.3f,14.f,10,1,1);for(int i=0;i<10;i++)if(i!=3&&i!=6&&i!=8)ts_ar(F,4.8f,15.25f+i*2.5f,2,i==9?1:0);dk_cizgi(F,10.8f,1.f,10.8f,12.f,DK_CZG,2.4f,1.8f);dk_ok(F,9.f,5.f,1);dk_ok(F,12.6f,5.f,3);
 // ------------ testere dişli hol
 KPen p;p.st=4;p.dog=dg;p.tas=ts;p.kem=.6f;p.len=2;p.kc=tg*.8f;p.perde=false;p.der=.25f;p.hafif=true;KPen z=p;z.kem=0;z.len=1;
 OBJ++;kn_govde(F,a0,a1,b0,b1,0,H,tg,BRICK,[&](KDuvar&D,int s){
  int n=s<2?nt*2:9;f g=D.l/n;for(int i=0;i<n;i++){f x=g*(i+.5f);
   if(s==0&&x<27.f&&x>0)continue; // önünde büro
   if(s==3&&(i==2||i==4||i==6)){kn_garaj(D,x-1.45f,2.9f,3.9f,kp,1);kn_pen(D,x-1.1f,5.f,2.2f,1.25f,z,h(1,i));continue;}
   if(s==1&&(i==3||i==10)){kn_garaj(D,x-1.35f,2.7f,3.4f,kp,1);kn_pen(D,x-1.1f,4.7f,2.2f,1.3f,z,h(2,i));continue;}
   kn_pen(D,x-1.05f,1.3f,2.1f,4.2f,p,h(3,s*20+i));}
  if(LOD<2)for(int i=0;i<=n;i++){f u=clampf(g*i-.32f,0.f,D.l-.64f);if(s==0&&u<27.f)continue;kn_b(D.F,u,u+.64f,-.24f,0,0,H-.6f,tg*.94f,BRICK,LOD?KO:KYUZ);}
  D.silme(H-.6f,H-.28f,.28f,ts,.2f);});
 for(int i=0;i<nt;i++){f x0=a0+tl*i,x1=x0+tl,y=H+rh;OBJ++;quad(F.P(x0,b0,H),F.P(x0,b1,H),F.P(x1,b1,y),F.P(x1,b0,y),UP,dam,SLATE,{0,0});quad(F.P(x1,b0,H),F.P(x1,b1,H),F.P(x1,b1,y),F.P(x1,b0,y),F.u3(),hx(0x93a8b3),GLASS);
  for(int s=0;s<2;s++){f v=s?b1:b0;kn_u(F.P(x0,v,H),F.P(x1,v,H),F.P(x1,v,y),F.v3()*(s?1:-1),tg,BRICK,{x0,H},{x1,H},{x1,y});if(LOD<2){V3 o=F.v3()*(s?.1f:-.1f);kn_cb(F.P(x0,v,H+.06f)+o,F.P(x1,v,y+.06f)+o,.13f,ts);Face X=mkFace(F.p(x1-1.7f,v),F.U,F.V*(s?1:-1));oz_disk(X,0,H+1.15f,.55f,10,.04f,ts);oz_disk(X,0,H+1.15f,.4f,10,.07f,TS_CAM,GLASS);}}
  if(!LOD){int m=10;for(int j=0;j<=m;j++){f v=b0+(b1-b0)*j/m;kn_b(F,x1,x1+.1f,clampf(v-.07f,b0,b1-.14f),clampf(v+.07f,b0+.14f,b1),H,y,dg,LINE,KO|KA|KR);}kn_b(F,x1,x1+.13f,b0,b1,H+rh*.5f-.05f,H+rh*.5f+.05f,dg,LINE,KR|KU);}if(LOD<2)kn_b(F,x1-.2f,x1+.18f,b0-.12f,b1+.12f,y-.05f,y+.15f,GUT,LINE,KHEP);
  if(LOD<2)for(int j=0;j<2;j++){f v=b0+8+j*12,t=.55f;V3 q=F.P(x0+tl*t,v,H+rh*t-.2f);if((i+j)%2)continue;kn_sil(q,1.5f,.42f,.42f,8,hx(0xa9adae));kn_sil(q+UP*1.5f,.35f,.68f,.12f,8,hx(0x94989a));}}
 // ------------ büro: üç kat, kemerli giriş, saatli alınlık
 OBJ++;{const f o0=a0,o1=a0+26.f,z0=8.2f,OH=11.2f;KPen q=p;q.st=0;q.kem=0;q.len=1;q.hafif=true;q.den=true;q.perde=true;q.tas=ts;q.dog=ts;KPen q3=q;q3.kem=.35f;q3.len=2;
  kn_govde(F,o0,o1,z0,b0,0,OH,tg*1.03f,BRICK,[&](KDuvar&D,int s){int n=s==0?9:3;f g=D.l/n;for(int j=0;j<3;j++)for(int i=0;i<n;i++){f x=g*(i+.5f);if(s==1&&j<2)continue;if(s==0&&i==4){if(j==0){ts_kapi(D,x-.9f,1.8f,2.6f,kp,ts,4,2,tg,BRICK,.2f);continue;}kn_pen(D,x-1.f,j==1?4.75f:8.05f,2.f,1.95f,q,h(20+j));continue;}f y=j==0?1.15f:j==1?4.75f:8.05f;if(j&&s==1&&y<H+1)continue;kn_pen(D,x-.68f,y,1.36f,j==0?2.0f:1.9f,j==2?q3:q,h(30+j,s*20+i));}
   D.silme(3.85f,4.15f,.12f,ts,.12f);D.silme(OH-.35f,OH-.02f,.3f,ts,.3f);if(!LOD&&s!=1)for(f u=.4f;u<D.l-.5f;u+=1.6f)kn_b(D.F,u,u+.5f,-.22f,0,OH-.75f,OH-.35f,tg*.9f,LINE,KO|KL|KR);if(s==0)D.kose(.07f,ts,0,OH-.8f);if(LOD<2&&s!=1)D.serit(0,.6f,ts*.8f,STONE);});
  kn_duzcati(F,o0,o1,z0,b0,OH-.0f,.7f,tg,ts);f gu=(o0+o1)/2;
  OBJ++;kn_b(F,gu-3.f,gu+3.f,z0-.1f,z0+.6f,OH+.82f,OH+2.9f,tg*1.03f,BRICK,KDIK);kn_b(F,gu-3.25f,gu+3.25f,z0-.3f,z0+.8f,OH+2.9f,OH+3.15f,ts,LINE,KHEP|KT);{V3 A=F.P(gu-3.25f,z0-.1f,OH+3.15f),B=F.P(gu+3.25f,z0-.1f,OH+3.15f),C=F.P(gu,z0-.1f,OH+4.5f),i=F.v3()*.7f;kn_u(A,B,C,F.v3()*-1,ts,LINE);kn_u(A+i,B+i,C+i,F.v3(),ts,LINE);quad(A,C,C+i,A+i,UP,dam,LINE);quad(B,C,C+i,B+i,UP,dam,LINE);}
  oz_saat(mkFace(F.p(gu,z0-.1f),F.U,F.V*-1),0,OH+1.85f,.72f);
  Face X=mkFace(F.p(gu,z0),F.U,F.V*-1);ts_yaz(dk_dz(mkFace(F.p(gu-8.1f,z0),F.U,F.V*-1),0,7.05f,.05f),k?"YARN":"WEAVING",.62f,ts,true);ts_yaz(dk_dz(mkFace(F.p(gu+8.1f,z0),F.U,F.V*-1),0,7.05f,.05f),"MILL",.62f,ts,true);if(!LOD)for(int s=0;s<2;s++)dk_aplik(X,s?1.7f:-1.7f,2.9f);
  kn_baca(F,o0+3.f,b0-1.4f,OH,OH+2.4f,.8f,1.4f,3,tg,BRICK,h.alt(3));kn_baca(F,o1-3.f,b0-1.4f,OH,OH+2.4f,.8f,1.4f,3,tg,BRICK,h.alt(4));oz_isiklik(F,o0+8.f,z0+4.f,OH,2.4f,1.8f);dk_klima(F,o0+16.f,z0+4.f,OH,2.4f,1.4f,1.1f);}
 // ------------ avlu kapısı: kemerli geçit, yan duvarlar
 OBJ++;{f c=65.5f,g=5.2f,v=5.2f,V=6.8f,GH=6.6f;for(int s=0;s<2;s++)kn_b(F,s?c+g/2:c-g/2-1.6f,s?c+g/2+1.6f:c-g/2,v,V,0,GH,tg,BRICK,KDIK|KU,ts,LINE);kn_b(F,c-g/2-1.8f,c+g/2+1.8f,v-.2f,V+.2f,GH,GH+.35f,ts,LINE,KHEP|KT);kn_b(F,c-g/2-1.6f,c+g/2+1.6f,v+.0f,V,GH+.35f,GH+1.1f,tg,BRICK,KHEP,ts,LINE);
  int n=LOD==0?8:LOD==1?5:3;f r=g/2,yk=3.4f;for(int i=0;i<n;i++){f a=i*3.14159f/n,b=(i+1)*3.14159f/n;f x0=c-cosf(a)*r,x1=c-cosf(b)*r,y0=yk+sinf(a)*r*.92f,y1=yk+sinf(b)*r*.92f;for(int s=0;s<2;s++){f q=s?V:v;quad(F.P(x0,q,y0),F.P(x1,q,y1),F.P(x1,q,GH),F.P(x0,q,GH),F.v3()*(s?1:-1),tg,BRICK,{x0,y0});if(!LOD&&!s){f k0=1.1f;f X0=c-cosf(a)*r*k0,X1=c-cosf(b)*r*k0,Y0=yk+sinf(a)*r*.92f*k0,Y1=yk+sinf(b)*r*.92f*k0;quad(F.P(x0,v-.05f,y0),F.P(x1,v-.05f,y1),F.P(X1,v-.05f,Y1),F.P(X0,v-.05f,Y0),F.v3()*-1,i&1?ts:ts*.93f,LINE);}}if(LOD<2)quad(F.P(x0,v,y0),F.P(x1,v,y1),F.P(x1,V,y1),F.P(x0,V,y0),F.P(c,0,0)-F.P((x0+x1)/2,0,0)+UP*-1,tg*.75f,LINE);}
  if(LOD<2)ts_yaz(dk_dz(mkFace(F.p(c,v),F.U,F.V*-1),0,GH+.47f,.03f),k?"1931":"1926",.5f,ts,true);if(!LOD)for(int s=0;s<2;s++){dk_aplik(mkFace(F.p(c,v),F.U,F.V*-1),s?c-c+3.4f:-3.4f,3.4f);V3 o=F.P(s?c+g/2:c-g/2,V-.2f,0);V3 dir=F.v3();for(int i=0;i<6;i++)kn_cb(o+dir*(.2f+i*.42f)+UP*.2f,o+dir*(.2f+i*.42f)+UP*2.9f,.03f,IRON);kn_cb(o+dir*.1f+UP*.5f,o+dir*2.5f+UP*.5f,.04f,IRON);kn_cb(o+dir*.1f+UP*2.5f,o+dir*2.5f+UP*2.5f,.04f,IRON);}
  kn_bahceduvar(F,58.9f,c-g/2-1.62f-.3f,6.f,0,2.3f,tg,BRICK);kn_bahceduvar(F,c+g/2+1.62f+.3f,w-.7f,6.f,0,2.3f,tg,BRICK);if(LOD<2){Fr G{F.p(w-.7f,0),F.V,F.U*-1};kn_bahceduvar(G,6.6f,d-.8f,0,0,2.3f,tg,BRICK);}}
 dk_ok(F,65.5f,2.6f,1,2.8f);
 // ------------ yükleme: saçaklar, kamyon yerleri, dekovil rayları
 {Fr G=kn_yuz(F,a0,a1,b0,b1,3);f g=(b1-b0)/9;for(int i=2;i<7;i+=2){f x=g*(i+.5f);ts_sacak(G,x-2.1f,x+2.1f,4.15f,1.7f,dm);if(i!=4)ts_kamyon(F,a1+.8f+4.3f,b0+x,0);}if(LOD<2)for(int s=0;s<2;s++)kn_yer(F,72.6f+s*1.44f,72.75f+s*1.44f,7.2f,33.6f,DKC+.0f,hx(0x6b625f),LINE);if(!LOD)for(int i=0;i<26;i++)kn_yer(F,72.1f,74.7f,7.4f+i*1.f,7.6f+i*1.f,DKC-.025f,hx(0x7d6c60),LINE);
  // vagonet
  if(LOD<2){OBJ++;f u=73.4f,v=24.f;kn_b(F,u-.8f,u+.8f,v-1.3f,v+1.3f,.55f,.75f,IRON,LINE,KHEP|KT);frus(F,u-.6f,u+.6f,v-1.f,v+1.f,.75f,u-.95f,u+.95f,v-1.4f,v+1.4f,1.7f,TS_PAS,PLAIN,hx(0x3a3438),PLAIN);if(!LOD)for(int i=0;i<4;i++)kn_b(F,u+(i&1?.62f:-.8f),u+(i&1?.8f:-.62f),v+(i&2?.6f:-1.1f),v+(i&2?1.1f:-.6f),.12f,.55f,IRON,LINE,KDIK);}}
 // ------------ kazan dairesi, bacalar, kömür gözü ve konveyör
 OBJ++;{f c0=66.f,c1=81.f,e0=36.f,e1=46.5f,KHh=8.4f;kn_govde(F,c0,c1,e0,e1,0,KHh,tg*.97f,BRICK,[&](KDuvar&D,int s){int n=s<2?4:3;f g=D.l/n;for(int i=0;i<n;i++){f x=g*(i+.5f);if(s==0&&i==1){kn_garaj(D,x-1.5f,3.f,3.6f,kp,1);kn_pen(D,x-1.2f,4.9f,2.4f,1.8f,z,h(50));continue;}kn_pen(D,x-1.15f,1.5f,2.3f,4.4f,p,h(51+s,i));}if(LOD<2)for(int i=0;i<=n;i++){f u=clampf(g*i-.32f,0.f,D.l-.64f);kn_b(D.F,u,u+.64f,-.24f,0,0,KHh-.6f,tg*.92f,BRICK,LOD?KO:KYUZ);}D.silme(KHh-.6f,KHh-.28f,.28f,ts,.2f);},2,2.6f);
  kn_besik(F,c0,c1,e0,e1,KHh,2.6f,true,dam,SLATE,.45f,.3f,ts);if(LOD<2){kn_b(F,c0+3.f,c1-3.f,(e0+e1)/2-1.f,(e0+e1)/2+1.f,KHh+2.2f,KHh+3.5f,dg,LINE,KDIK);quad(F.P(c0+2.7f,(e0+e1)/2-1.4f,KHh+3.4f),F.P(c1-2.7f,(e0+e1)/2-1.4f,KHh+3.4f),F.P(c1-2.7f,(e0+e1)/2,KHh+4.2f),F.P(c0+2.7f,(e0+e1)/2,KHh+4.2f),UP,dam*.95f,LINE);quad(F.P(c0+2.7f,(e0+e1)/2+1.4f,KHh+3.4f),F.P(c1-2.7f,(e0+e1)/2+1.4f,KHh+3.4f),F.P(c1-2.7f,(e0+e1)/2,KHh+4.2f),F.P(c0+2.7f,(e0+e1)/2,KHh+4.2f),UP,dam*.95f,LINE);}
  ts_tugbaca(F,69.5f,52.f,31.f,1.75f,1.05f,tg*.98f,ts);ts_tugbaca(F,77.5f,52.f,26.5f,1.6f,1.f,tg*.98f,ts);if(LOD<2)for(int s=0;s<2;s++)kn_b(F,s?76.6f:68.6f,s?78.4f:70.4f,e1,49.7f,.0f,2.2f,tg*.9f,BRICK,KL|KR|KU,ts*.9f,LINE);
  // kömür gözü: üç yanı duvarlı, yığın
  OBJ++;f u0=76.4f,u1=82.6f,q0=9.4f,q1=16.4f;for(int s=0;s<2;s++)kn_b(F,u0,u1,s?q1:q0-.35f,s?q1+.35f:q0,0,1.9f,TS_BETK,LINE,KHEP);kn_b(F,u1,u1+.35f,q0-.35f,q1+.35f,0,1.9f,TS_BETK,LINE,KHEP);{V3 kc=hx(0x3d3a42);kn_sil(F.P(79.8f,13.f,.1f),2.3f,2.75f,.2f,LOD?8:10,kc,PLAIN,true);if(!LOD){kn_sil(F.P(78.2f,11.6f,.1f),1.2f,1.5f,.15f,7,kc*1.1f,PLAIN,true);kn_sil(F.P(81.2f,14.6f,.1f),1.3f,1.3f,.1f,7,kc*.95f,PLAIN,true);}}
  ts_bant(F.P(79.f,18.2f,1.3f),F.P(79.f,36.6f,6.7f),1.8f,2.f,hx(0x8f9a94),hx(0x565b62),3,DKY);if(LOD<2)frus(F,78.f,80.f,17.2f,18.6f,.1f,77.4f,80.6f,16.8f,18.8f,2.2f,hx(0x6f757a),PLAIN,hx(0x3d3a42),PLAIN);}
 // su kulesi
 ts_sukule(F,8.4f,51.f,20.f,k?hx(0x9a5a48):hx(0x5f7f86),hx(0x55585f),k?"1931":"1926");
 // avlu ve bahçe eşyası
 {OBJ++;ts_agac(F,65.f,16.f,6.6f,k+1);if(LOD<2){for(int i=0;i<2;i++){Fr G{F.p(65.f,i?19.6f:12.7f),i?F.U*-1:F.U,i?F.V*-1:F.V};sk_bank(G,k);}}for(int i=0;i<4;i++)ts_palet(F,60.4f+(i&1)*1.6f,48.2f+(i/2)*1.5f,DKY+.03f,1,i&1?hx(0xc9a26a):hx(0xb98f6a),1.1f+.3f*(i&1));for(int i=0;i<3;i++)ts_varil(F,64.4f+i*.7f,48.6f,DKY+.03f,i==1?kp:hx(0x4f6f80));
  static const f x[]={17,24,34.5f,41,47,53};for(int i=0;i<6;i++)ts_agac(F,x[i],i<4?1.95f:1.95f,4.6f+(i%3)*.4f,i+k);for(int i=0;i<4;i++)ts_agacKare(F,44.f+i*3.6f,9.6f,4.8f,i+k+1,DKK);for(int i=0;i<5;i++)ts_agac(F,18.f+i*9.f,d-3.6f,5.6f+(i%3)*.5f,i+k+2);dk_cit(F,14.6f,26.f,6.9f,7.6f,.8f,1);dk_cit(F,30.2f,40.6f,6.9f,7.6f,.8f,1);
  ts_kunye(F,29.f,2.f,k?"OLD YARN MILL":"OLD WEAVERY",kp,ts,7.6f);if(LOD<2){Fr G{F.p(47.6f,6.4f),F.U,F.V};sk_bank(G,k);dk_kova(F,49.6f,6.4f,TS_KOMUR);dk_bisiklet(F,51.4f,14.6f,3);sk_hidrant(Fr{F.p(43.f,5.f),F.U,F.V},0);}
  for(int i=0;i<2;i++){static const f u[]={42.5f,60.2f},v[]={4.6f,10.f};if(LOD<2)ts_fener(F,u[i],v[i],0);}
  oz_cit(F,.3f,d-.3f,w-.3f,d-.3f,2.f,0,IRON,LOD?9.f:5.f);oz_cit(F,.3f,.5f,.3f,d-.3f,2.f,0,IRON,LOD?9.f:5.f);oz_cit(F,14.2f,.5f,57.8f,.5f,1.05f,0,IRON,5.f);}
 ts_buda(bi,.07f,1.5f);}
// ------------------------------------------------------------------ KÜÇÜK SANAYİ ATÖLYELERİ 44 x 34
static void ts_atolye_ic(const Fr&F,f u0,f u1,f v0,f v1,f h,int tip,V3 c){if(LOD)return;DkK _k(u0,v0);OBJ++;f y=DKY+.03f,w=u1-u0;V3 du=hx(0xd9cbb0);oz_yer(F,u0,u1,v0,v1,y,hx(0x8f8985),PLAIN);V3 a[4]={F.P(u0,v0,0),F.P(u1,v0,0),F.P(u1,v1,0),F.P(u0,v1,0)},n[4]={F.v3(),F.u3()*-1,F.v3()*-1,F.u3()};for(int i=1;i<4;i++){int j=(i+1)&3;quad(a[i]+UP*y,a[j]+UP*y,a[j]+UP*h,a[i]+UP*h,n[i],i==2?du:du*.92f,EMIT);}
 // arka tezgâh, takım panosu, raf
 dk_kut(F,u0+.3f,u1-.3f,v1-.8f,v1-.05f,y,y+.95f,hx(0x9a6b42),hx(0xc29a68));Face X=mkFace(F.p(u0,v1-.03f),F.U,F.V*-1);oz_pano(X,.5f,w*.55f,1.35f,2.7f,.03f,c,EMIT);for(int i=0;i<6;i++)oz_pano(X,.7f+i*(w*.55f-1.f)/6,.82f+i*(w*.55f-1.f)/6,1.55f+(i&1)*.2f,2.45f,.06f,hx(0xe4e2dc),EMIT);for(int i=0;i<4;i++)dk_kut(F,u0+w*.6f+i*.5f,u0+w*.6f+.38f+i*.5f,v1-.4f,v1-.06f,1.5f+(i&1)*.55f,1.85f+(i&1)*.55f,i&1?hx(0xc9503f):hx(0x4f83a6),hx(0xe0b04c));
 if(tip==0){for(int s=0;s<2;s++)dk_kut(F,s?u1-1.5f:u0+1.2f,s?u1-1.2f:u0+1.5f,v0+2.6f,v0+3.f,y,3.2f,hx(0x3f6ea6),hx(0x3f6ea6));dk_kut(F,u0+1.5f,u1-1.5f,v0+2.7f,v0+2.9f,3.f,3.2f,hx(0x3f6ea6),hx(0x3f6ea6));}
 else if(tip==1)for(int i=0;i<4;i++)for(int j=0;j<3;j++)dk_kut(F,u0+.3f,u0+.6f+.3f,v0+1.4f+i*.8f,v0+2.05f+i*.8f,y+j*.7f,y+.62f+j*.7f,hx(0x3a3942),hx(0x55545c));
 else{dk_kut(F,u0+w*.35f,u0+w*.7f,v0+2.2f,v0+3.2f,y,.95f,hx(0x5f7f6a),hx(0xb9bdbf));dk_kut(F,u0+w*.5f,u0+w*.6f,v0+2.5f,v0+2.9f,.95f,1.9f,hx(0x5f7f6a),TS_SARI);}
 quad(F.P(u0+w*.3f,v0+2.f,h-.05f),F.P(u0+w*.7f,v0+2.f,h-.05f),F.P(u0+w*.7f,v0+2.3f,h-.05f),F.P(u0+w*.3f,v0+2.3f,h-.05f),UP*-1,DK_ISIK,EMIT);}
static void ts_atolye(const Fr&F0,f w,f d,int k){
 k%=2;Fr F=k?ts_ayna(F0,w):F0;OBJ++;const size_t bi=T.size();KH h=kn_tohum();ts_zemin(F,w,d);const int N=5;const f u0=1.2f,g=8.3f,v0=17.6f,v1=31.8f;
 static const char*AD[2][5]={{"CAR REPAIR","TYRES","WELDING","FURNITURE","ELECTRIC"},{"LATHE","CAR PAINT","GLASS","CASTING","JOINERY"}};static const V3 KC[]={hx(0xb5493c),hx(0x3f6ea6),hx(0xd9943a),hx(0x4f7f5c),hx(0x5a5f8a)},DC[2][5]={{hx(0xb0705a),hx(0xe0d6c0),hx(0xa35f4c),hx(0xd9c39a),hx(0xb97a62)},{hx(0xaab4b8),hx(0xe2dccd),hx(0x8fa2a0),hx(0xc9beaa),hx(0x9fa9b4)}};
 const f H=6.f;
 // zemin
 if(LOD<2){kn_yer(F,.3f,w-.3f,v0-6.f,v0+.02f,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,.3f,w-.3f,v1,d-.3f,DKY+.03f,TS_BET,PLAIN);}else kn_yer(F,.2f,w-.2f,v0-6.f,v0,DKY+.03f,TS_BETZ,PLAIN);dk_ada(F,.3f,16.6f,.3f,3.4f,.8f,OZ_CIM,GRASS);dk_ada(F,24.4f,w-.3f,.3f,3.4f,.8f,OZ_CIM,GRASS);
 if(!LOD){kn_yer(F,.4f,w-.4f,v0-3.03f,v0-2.97f,DKC,TS_BETZ*.82f,LINE);for(int i=1;i<N;i++)kn_yer(F,u0+i*g-.03f,u0+i*g+.03f,v0-5.9f,v0-3.05f,DKC,TS_BETZ*.82f,LINE);}
 dk_ok(F,18.6f,4.4f,1,2.4f);dk_ok(F,22.4f,4.4f,3,2.4f);dk_gozU(F,3.6f,8.3f,25.2f,7,1,0,2.5f,true);for(int i=0;i<7;i++)if(i!=2&&i!=5)ts_ar(F,26.45f+i*2.5f,5.9f,3,i==4?1:0);
 // dükkân dizisi
 for(int i=0;i<N;i++){OBJ++;f a=u0+i*g,b=a+g;V3 dv=DC[k][i],kc=KC[(i+k*2)%5],ts=TRIM;bool acik=i!=2+k;Mat dm=k?PLAIN:(i&1?STUCCO:BRICK);KPen p;p.st=k?3:4;p.dog=hx(0x474a52);p.tas=ts;p.len=k?0:1;p.hafif=true;p.perde=false;f GW=4.3f,GA=.75f;
  int yz=3|(i==0?4:0)|(i==N-1?8:0);kn_govde(F,a,b,v0,v1,0,H,dv,dm,[&](KDuvar&D,int s){D.ark=false;
   if(s==0){if(acik){if(LOD==2)D.pano(GA,GA+GW,0,4.f,-.12f,hx(0x4b444a),PLAIN);else{D.del(GA,GA+GW,0,4.f);if(LOD)D.pano(GA,GA+GW,0,4.f,.02f,hx(0x5a4d48),PLAIN);else{for(int q=0;q<2;q++){f x=q?GA+GW:GA;quad(D.P(x,0,0),D.P(x,.3f,0),D.P(x,.3f,4),D.P(x,0,4),D.F.u3()*(q?-1:1),dv*.8f,LINE);}kn_b(D.F,GA,GA+GW,.02f,.4f,3.6f,4.f,kc,LINE,KO|KT);}}}else kn_garaj(D,GA,GW,4.f,kc,2);
    kn_pen(D,5.7f,3.0f,1.95f,.95f,p,h(1,i));ts_kapi(D,5.95f,1.05f,2.2f,kc,ts,6,0,dv,dm,.2f);D.D.size();}
   else if(s==1){kn_pen(D,1.2f,3.6f,2.2f,1.2f,p,h(2,i));kn_pen(D,4.8f,3.6f,2.2f,1.2f,p,h(3,i));ts_kapi(D,i&1?1.6f:5.4f,1.f,2.2f,kc,ts,6,0,dv,dm,.2f);}
   else for(int j=0;j<3;j++)kn_pen(D,1.6f+j*4.4f,1.7f,2.4f,1.7f,p,h(4+s,j));
   if(k)ts_dikis(D,.4f,H-.1f,dv*.86f,1.1f);if(LOD<2&&!k)D.serit(0,.4f,dv*.8f);},(!k)?1:0,k?0:1.9f,yz);
  if(acik)ts_atolye_ic(F,a+.2f,b-.2f,v0+.32f,v0+6.6f,4.6f,i==0&&!k?0:i==1?1:2,kc);
  // çatı: k0 her dükkâna beşik çatı; k1 tonoz sac
  if(!k){f m=(a+b)/2,y0=H,y1=H+1.9f;V3 rf=i&1?hx(0x8a8f96):hx(0x9a6f60);for(int s=0;s<2;s++){f x=s?b:a;V3 A=F.P(x,v0-.3f,y0+.05f),B=F.P(x,v1+.3f,y0+.05f),C=F.P(m,v1+.3f,y1+.05f),D=F.P(m,v0-.3f,y1+.05f);quad(A,B,C,D,UP,rf,i&1?LINE:SLATE,{0,0});if(LOD<2)for(int q=0;q<2;q++){V3 P=q?B:A,Q=q?C:D,dn={0,-.26f,0};quad(P,Q,Q+dn,P+dn,F.v3()*(q?1:-1),ts,LINE);}if(!LOD&&(i&1))for(int j=1;j<8;j++){f v=v0+(v1-v0)*j/8;V3 z=F.v3()*.04f,o=UP*.03f;quad(F.P(x,v,y0+.05f)-z+o,F.P(m,v,y1+.05f)-z+o,F.P(m,v,y1+.05f)+z+o,F.P(x,v,y0+.05f)+z+o,UP,rf*.84f,LINE);}
    if(LOD<2){f v=v0+4.f+s*4.4f;auto P=[&](f t,f vv){return F.P(x+(m-x)*t,vv,y0+1.9f*t+.12f);};quad(P(.35f,v),P(.35f,v+1.9f),P(.8f,v+1.9f),P(.8f,v),UP,hx(0xaebfc6),GLASS);}}}
  else{f m=(a+b)/2,r=g/2;int n=LOD==0?8:LOD==1?5:3;for(int j=0;j<n;j++){f t0=j*3.14159f/n,t1=(j+1)*3.14159f/n;auto P=[&](f t,f v){return F.P(m-cosf(t)*r,v,H+sinf(t)*2.3f+.05f);};V3 o=F.u3()*(-cosf((t0+t1)/2))+UP*sinf((t0+t1)/2)*1.8f;bool cam=j==n/2&&LOD<2;quad(P(t0,v0-.25f),P(t1,v0-.25f),P(t1,v1+.25f),P(t0,v1+.25f),o,cam?hx(0xa9bcc4):hx(0xa7abb0)*(1-.03f*(j&1)),cam?GLASS:LINE);for(int s=0;s<2;s++){f v=s?v1:v0;kn_u(P(t0,v),P(t1,v),F.P(m,v,H),F.v3()*(s?1:-1),mix(dv,kc,.12f),PLAIN);if(!LOD){V3 dn=UP*-.16f;f vv=s?v1+.25f:v0-.25f;quad(P(t0,vv),P(t1,vv),P(t1,vv)+dn,P(t0,vv)+dn,F.v3()*(s?1:-1),kc,LINE);}}}}
  // tabela, lamba, baca, dış ünite
  Face X=mkFace(F.p(a,v0),F.U,F.V*-1);kn_b(X.F,.5f,g-.5f,-.16f,0,4.35f,5.35f,kc,LINE,KYUZ|KT);string yy=AD[k][i];string by;for(char q:yy)by+=toupper(q);ts_yaz(dk_dz(X,g/2,4.56f,.19f),AD[k][i],min(.58f,(g-1.6f)/dk_yazEn(by.c_str(),1.f)),hx(0xf4ecda),true);dk_aplik(X,2.9f,5.85f);
  if(LOD<2){V3 q=F.P(a+(i&1?2.2f:6.2f),v1-3.f,H+.4f);kn_sil(q,2.4f+(i==3?1.6f:0),.3f,.3f,8,hx(0xb3b6b8));kn_sil(q+UP*(2.55f+(i==3?1.6f:0)),.3f,.5f,.1f,8,hx(0x94989a));}ts_dis(oz_yuz(F,a,b,v0,v1,1),i&1?5.f:2.f,2.2f);if(!LOD)kn_boru(X.F,.12f,.2f,H-.1f);}
 // önlerinde iş eşyası
 {f y=DKY+.03f;OBJ++;auto U=[&](int i,f x){return u0+i*g+x;};
  ts_ar(F,U(0,2.9f),v0-3.2f,1,0);ts_ar(F,U(3,2.9f),v0-3.4f,3,1);
  for(int i=0;i<3;i++)ts_lastik(F,U(1,5.9f)+i*.82f,v0-.8f,y,3-i%2);if(LOD<2){kn_b(F,U(1,5.4f),U(1,7.9f),v0-2.2f,v0-2.1f,y,1.5f,KC[1],LINE,KHEP);if(!LOD)for(int i=0;i<3;i++){oz_disk(mkFace(F.p(U(1,5.8f)+i*.85f,v0-2.2f),F.U,F.V*-1),0,.72f,.38f,9,.06f,hx(0x33323a));oz_disk(mkFace(F.p(U(1,5.8f)+i*.85f,v0-2.2f),F.U,F.V*-1),0,.72f,.2f,7,.09f,TS_CELIK);}}
  // kaynak: tüpler ve profil sehpası
  if(LOD<2){for(int i=0;i<3;i++){oz_sil(F,U(2,6.f)+i*.42f,v0-.5f,y,1.5f,.16f,.16f,7,i==1?hx(0xc9503f):hx(0x4f83a6));if(!LOD)oz_sil(F,U(2,6.f)+i*.42f,v0-.5f,1.5f,1.72f,.07f,.05f,5,TS_CELIK);}for(int s=0;s<2;s++)kn_b(F,U(2,.8f)+s*2.8f,U(2,.95f)+s*2.8f,v0-2.6f,v0-1.4f,y,.8f,TS_SARI,LINE,KHEP);for(int i=0;i<4;i++)kn_b(F,U(2,.4f),U(2,4.4f),v0-2.5f+i*.28f,v0-2.4f+i*.28f,.8f,.92f+(i&1)*.08f,i&1?TS_PAS:hx(0x7f858b),LINE,KHEP);}
  ts_palet(F,U(3,5.9f),v0-1.6f,y,1,hx(0xc29a62),1.3f);ts_palet(F,U(4,.4f)-.1f+5.6f,v0-1.7f,y,1,hx(0x8f7356),.9f);for(int i=0;i<4;i++)ts_varil(F,U(4,7.f)+(i&1)*.68f,v0-2.7f+(i/2)*.68f,y,i==2?KC[2]:KC[1]);
  dk_copluk(F,U(4,3.6f),w-.5f,d-1.9f,d-.4f,0,hx(0x6f7278));ts_palet(F,3.f,d-1.7f,y,5,TS_PALET,0);ts_palet(F,4.6f,d-1.7f,y,3,TS_PALET,0);}
 // sol ön: konteyner deposu ve hurda kasası; vinç kolu
 ts_konteyner(F,1.4f,4.6f,DKY+.03f,6.1f,KC[k?3:1]);if(LOD<2){OBJ++;f u=9.2f,v=4.8f,y=DKY+.03f;frus(F,u,u+3.8f,v+.1f,v+1.9f,y+.15f,u-.4f,u+4.2f,v,v+2.f,y+1.35f,hx(0x4f6b4a),PLAIN,hx(0x55504f),PLAIN);if(!LOD){for(int i=0;i<5;i++)kn_b(F,u+.2f+i*.75f,u+.75f+i*.7f,v+.4f+(i&1)*.5f,v+1.f+(i&1)*.6f,y+1.3f,y+1.5f+(i%3)*.16f,i%3==0?TS_PAS:i%3==1?hx(0x8f9498):hx(0xb5493c),LINE,KHEP);for(int i=0;i<5;i++)kn_b(F,u+.1f+i*.85f,u+.2f+i*.85f,v-.06f,v+.05f,y+.3f,y+1.3f,hx(0x3f563c),LINE,KO|KL|KR);}}
 // giriş totemi: beş renkli levha
 {OBJ++;f u=15.4f,v=2.1f;for(int s=0;s<2;s++)if(LOD<2)dk_dir(F,u+(s?1.25f:-1.25f),v,0,6.f,.1f,TS_KOMUR);if(LOD==2)kn_b(F,u-1.2f,u+1.2f,v-.1f,v+.1f,1.9f,6.f,mix(KC[0],KC[2],.5f),PLAIN,KHEP);else for(int i=0;i<N;i++){f y=5.1f-i*.8f;kn_b(F,u-1.15f,u+1.15f,v-.1f,v+.1f,y,y+.72f,KC[(i+k*2)%5],LINE,KHEP|KT);if(!LOD)for(int s=0;s<1;s++){string by;for(const char*q=AD[k][i];*q;q++)by+=toupper(*q);ts_yaz(dk_dz(mkFace(F.p(u,v+(s?.1f:-.1f)),F.U,F.V*(s?1:-1)),0,y+.2f,.03f),AD[k][i],min(.32f,2.f/dk_yazEn(by.c_str(),1.f)),DK_KREM);}}}
 for(int i=0;i<3;i++)ts_agac(F,3.f+i*4.4f,1.9f,4.2f+(i&1)*.5f,i+k);for(int i=0;i<3;i++)ts_agac(F,27.8f+i*6.2f,1.9f,4.2f+(i%3)*.4f,i+1+k);anit_direk(F,23.9f,9.4f,7.f,true);anit_direk(F,8.6f,8.8f,7.f,false);sk_hidrant(Fr{F.p(25.4f,2.6f),F.U,F.V},1);
 {V3 c=hx(0x474a52);oz_cit(F,.3f,d-.2f,w-.3f,d-.2f,2.f,0,c,9.f);oz_cit(F,.3f,.5f,.3f,v0-.2f,2.f,0,c,13.f);oz_cit(F,w-.3f,.5f,w-.3f,v0-.2f,2.f,0,c,13.f);oz_cit(F,.5f,.4f,16.4f,.4f,1.1f,0,c,8.f);oz_cit(F,24.6f,.4f,w-.5f,.4f,1.1f,0,c,9.f);}
 ts_buda(bi,.05f,.7f);}
// ------------------------------------------------------------------ MEYDANLAR
static const V3 TS_MT=hx(0xcbbfac),TS_MK=hx(0xa3968a),TS_MA=hx(0xb98a70),TS_SU=hx(0x6fa9b8);
// halka döşeme (yatay, u,v merkezli); r0 iç, r1 dış
static void ts_halka(const Fr&F,f u,f v,f r0,f r1,f y,int n,V3 c,Mat m,V3 c2={-1,0,0}){if(LOD)n=max(8,n/(LOD+1));for(int i=0;i<n;i++){f p=i*6.28318f/n,q=(i+1)*6.28318f/n;auto P=[&](f r,f a){return F.P(u+cosf(a)*r,v+sinf(a)*r,y);};quad(P(r1,p),P(r1,q),P(r0,q),P(r0,p),UP,c2.x>=0&&(i&1)?c2:c,m);}}
// yuvarlak havuz kenarı: dış yüz, üst, iç yüz
static void ts_bilezik(const Fr&F,f u,f v,f r0,f r1,f y0,f y1,f yic,int n,V3 c,Mat m=LINE){if(LOD)n=max(8,n/(LOD+1));for(int i=0;i<n;i++){f p=i*6.28318f/n,q=(i+1)*6.28318f/n;auto P=[&](f r,f a,f y){return F.P(u+cosf(a)*r,v+sinf(a)*r,y);};V3 o=F.u3()*cosf((p+q)/2)+F.v3()*sinf((p+q)/2);quad(P(r1,p,y0),P(r1,q,y0),P(r1,q,y1),P(r1,p,y1),o,c*.95f,m);quad(P(r1,p,y1),P(r1,q,y1),P(r0,q,y1),P(r0,p,y1),UP,c,LINE);if(LOD<2)quad(P(r0,p,yic),P(r0,q,yic),P(r0,q,y1),P(r0,p,y1),o*-1,c*.85f,LINE);}}
// çiçeklik: taş çerçeve, toprak, çalı öbekleri ve çiçek
static void ts_tarh(const Fr&F,f u0,f u1,f v0,f v1,f y,V3 c,V3 tas,int tur=1){OBJ++;kn_b(F,u0,u1,v0,v1,0,y+.42f,tas,LINE,KDIK|KU,tas,LINE);if(LOD==2){kn_b(F,u0+.2f,u1-.2f,v0+.2f,v1-.2f,y+.42f,y+.8f,mix(GRN[tur],c,.25f),LEAF,KO|KU);return;}kn_yer(F,u0+.2f,u1-.2f,v0+.2f,v1-.2f,y+.45f,hx(0x6d5a48),PLAIN);
 DkK _k(u0,v0);bool U=u1-u0>v1-v0;f L=(U?u1-u0:v1-v0)-.5f,W=(U?v1-v0:u1-u0)-.5f;int n=max(2,(int)(L/(LOD?1.6f:.8f)));for(int i=0;i<n;i++)for(int j=0;j<(LOD?1:2);j++){f a=(i+.5f)/n*L-L/2+R(-.1f,.1f),b=LOD?0:(j-.5f)*W*.5f,e=(LOD?.7f:.36f)*R(.85f,1.1f),g=LOD?W*.45f:min(W*.24f,.42f),z=R(.35f,.6f);f x=(u0+u1)/2+(U?a:b),q=(v0+v1)/2+(U?b:a);f eu=U?e:g,ev=U?g:e;frus(F,x-eu,x+eu,q-ev,q+ev,y+.45f,x-eu*.7f,x+eu*.7f,q-ev*.7f,q+ev*.7f,y+.45f+z,(i+j)%3?GRN[tur]:GRN[(tur+2)%6],LEAF,(i+j)%3==1?c:(i+j)%3==2?mix(c,DK_KREM,.55f):GRN[tur]*1.08f,LEAF);}}
// hafif döküm fener (65 üçgen)
static void ts_fener(const Fr&F,f u,f v,f y=0){if(LOD==2)return;OBJ++;V3 c=hx(0x2e2d36);kn_sil(F.P(u,v,y),.55f,.19f,.1f,6,c,PLAIN,false);kn_cb(F.P(u,v,y+.4f),F.P(u,v,y+3.5f),.05f,c);kn_b(F,u-.2f,u+.2f,v-.2f,v+.2f,y+3.45f,y+3.53f,c,LINE,KHEP|KT);frus(F,u-.14f,u+.14f,v-.14f,v+.14f,y+3.53f,u-.21f,u+.21f,v-.21f,v+.21f,y+4.05f,hx(0xf4dfa6),LAMBA,c,LINE);kn_sil(F.P(u,v,y+4.05f),.32f,.34f,.05f,6,c);kn_cb(F.P(u,v,y+4.35f),F.P(u,v,y+4.6f),.025f,c);if(!LOD)kn_cb(F.P(u-.45f,v,y+3.0f),F.P(u+.45f,v,y+3.0f),.025f,c);}
// kafe / büfe kulübesi: tezgâhlı, tenteli, ışıklı
static void ts_bufe(const Fr&F0,f u,f v,int yon,const char*ad,V3 a,V3 b,f w=5.4f,f dd=3.6f){OBJ++;Fr F=yon==0?F0.at(u,v):Fr{F0.p(u,v),F0.V,F0.U*-1};f y=DKY+.03f;f H=3.1f,x0=-w/2,x1=w/2;kn_b(F,x0,x1,0,dd,0,y+1.05f,a,LINE,LOD==2?KDIK:KDIK);if(LOD==2){kn_b(F,x0,x1,0,dd,y+1.05f,H,mix(DK_IC,a,.3f),PLAIN,KDIK);kn_b(F,x0-.4f,x1+.4f,-.9f,dd+.3f,H,H+.35f,a,LINE,KHEP);return;}
 for(int i=0;i<4;i++)kn_b(F,i&1?x1-.18f:x0,i&1?x1:x0+.18f,i&2?dd-.18f:0,i&2?dd:.18f,y+1.05f,H,b,LINE,KDIK);kn_b(F,x0+.18f,x1-.18f,dd-.12f,dd,y+1.05f,H,a,LINE,KA);{V3 A=F.P(x0+.05f,dd-.2f,y+1.05f),B=F.P(x1-.05f,dd-.2f,y+1.05f);quad(A,B,B+UP*1.95f,A+UP*1.95f,F.v3()*-1,DK_IC,EMIT);}
 for(int s=0;s<2;s++){f x=s?x1-.03f:x0+.03f;oz_levha(F.P(x,.18f,y+1.05f),F.P(x,dd-.18f,y+1.05f),F.P(x,dd-.18f,H),F.P(x,.18f,H),F.u3(),TS_CAM,GLASS);}kn_b(F,x0-.1f,x1+.1f,-.35f,.25f,y+1.05f,y+1.15f,DK_AHS,WOOD,KHEP);
 if(!LOD){for(int i=0;i<3;i++)dk_kut(F,x0+.5f+i*1.5f,x0+1.5f+i*1.5f,dd-.6f,dd-.25f,y+1.05f+(i==1?.0f:.0f),y+1.6f+(i&1)*.35f,i==1?hx(0x8f949a):hx(0xb5653f),hx(0xe0b04c));for(int i=0;i<5;i++)dk_kut(F,x0+.6f+i*.9f,x0+.85f+i*.9f,dd-.4f,dd-.22f,2.3f,2.55f,i&1?hx(0xc9503f):hx(0x4f83a6),DK_KREM);{VtM m(PLAIN);for(int i=0;i<4;i++){f x=x0+.8f+i*1.1f;if(i==0)vt_kek(F,x,-.08f,y+1.15f,.14f,.12f,hx(0x7a4a34),VT_KR,true,true);else if(i==1)for(int g=0;g<3;g++)vt_simit(F.P(x-.17f+g*.17f,-.1f,y+1.15f),UP,.07f,.033f,VT_EK[g]);else if(i==2)for(int g=0;g<3;g++)vt_kavanoz(F.P(x-.15f+g*.15f,-.08f,y+1.15f),.055f,.2f,VT_RN[g*2],VT_CE);else vt_sepetEkmek(F,x,-.08f,y+1.15f,KH{17});}VtM m2(EMIT);vt_kahveMak(F,.2f,dd-.75f,y+1.15f,.7f,a);for(int i=0;i<8;i++)vt_sise(F.P(x0+.55f+i*.6f,dd-.32f,2.3f),.045f,.26f,VT_RN[i],VT_KR,6);vt_b(F,x0+.3f,x1-.3f,dd-.42f,dd-.2f,2.26f,2.3f,DK_AHS,EMIT,KYUZ|KT,.012f);}}
 kn_b(F,x0-.4f,x1+.4f,-.3f,dd+.3f,H,H+.3f,b,LINE,KHEP|KT);kn_b(F,x0-.1f,x1+.1f,.0f,dd,H+.3f,H+.5f,a,LINE,KHEP);awning(F,x0-.2f,x1+.2f,.3f,1.6f,H+.02f,2.45f,.2f,a,AWN);kn_b(F,x0+.6f,x1-.6f,-.28f,-.14f,H+.34f,H+1.1f,a,LINE,KHEP);ts_yaz(dk_dz(mkFace(F.p(0,-.28f),F.U,F.V*-1),0,H+.48f,.03f),ad,.42f,DK_KREM,true,0,EMIT);if(!LOD)vt_cizgi(F,x0+.67f,x1-.67f,H+.41f,H+1.03f,-.284f,DK_KREM,.018f,.07f);}
// pazar tezgâhı: iki yana eğik çizgili örtü, sandıklar
static void ts_tezgah(const Fr&F0,f u,f v,int yon,V3 c,int t,f y){OBJ++;Fr F=yon==0?F0.at(u,v):yon==1?Fr{F0.p(u,v),F0.V,F0.U*-1}:yon==2?Fr{F0.p(u,v),F0.U*-1,F0.V*-1}:Fr{F0.p(u,v),F0.V*-1,F0.U};const f w=1.6f,e=1.2f;if(!LOD){vt_pazar(F,w,e,2.3f,3.05f,c,mix(c,DK_KREM,.7f),t,y,KH{t*53+7});return;}
 for(int s=0;s<2;s++){f q=s?1.f:-1.f;V3 A=F.P(-w-.2f,q*(e+.25f),2.25f),B=F.P(w+.2f,q*(e+.25f),2.25f),C=F.P(w+.2f,0,3.0f),D=F.P(-w-.2f,0,3.0f);V3 n=norm(cross(B-A,D-A));if(n.y<0)n=n*-1;quad(A,B,C,D,n,c,AWN);if(LOD<2){quad(A,B,B-UP*.22f,A-UP*.22f,F.v3()*q,c*.92f,AWN);if(!LOD)quad(A,B,C,D,n*-1,c*.6f,PLAIN);}}if(LOD==2){kn_b(F,-w,w,-e*.7f,e*.5f,y,1.f,mix(DK_AHS,c,.3f),PLAIN,KDIK|KU);return;}
 for(int s=0;s<2;s++)kn_u(F.P(s?w+.2f:-w-.2f,-e-.25f,2.25f),F.P(s?w+.2f:-w-.2f,e+.25f,2.25f),F.P(s?w+.2f:-w-.2f,0,3.f),F.u3()*(s?1:-1),c*.85f,PLAIN);for(int i=0;i<4;i++)kn_b(F,i&1?w-.04f:-w-.04f,i&1?w+.04f:-w+.04f,i&2?e-.04f:-e-.04f,i&2?e+.04f:-e+.04f,y,2.4f,DK_AHK,LINE,KDIK);
 kn_b(F,-w+.1f,w-.1f,-e+.25f,.35f,y,.82f,DK_AHK,WOOD,KDIK|KU);static const V3 M[]={hx(0xc8452f),hx(0xe08a35),hx(0x7fa043),hx(0xe4c04a),hx(0x8a4a6a),hx(0x5f8a45),hx(0xe9dcb4),hx(0xb07a4a)};if(LOD){kn_b(F,-w+.15f,w-.15f,-e+.3f,.3f,.82f,1.f,M[t%8],PLAIN,KDIK|KU);return;}
 for(int j=0;j<2;j++)for(int i=0;i<3;i++){f x=-w+.18f+i*1.f,z=-e+.3f+j*.62f,yy=.82f+j*.14f;kn_b(F,x,x+.92f,z,z+.56f,yy,yy+.2f,DK_AHS,WOOD,KO|KL|KR|KU,M[(t+i*3+j*5)%8],PLAIN);for(int q=0;q<2;q++)kn_b(F,x+.12f+q*.4f,x+.42f+q*.4f,z+.1f+q*.1f,z+.36f+q*.1f,yy+.2f,yy+.32f,M[(t+i*3+j*5)%8]*1.08f,PLAIN,KO|KU);}}
// Meydanlar kendi ölçülerine (46x40, 44x38, 48x40) ya da daha büyük alana kurulur: w,d büyük verilirse içerik ortalanır, zemin bütün alanı kaplar.
// Büyük alanda köşeler TS_MR yarıçapıyla yuvarlanır (merkezdeki 50 x 50 meydan); çevresi her yandan sokaksa babalar dört kenara dizilir.
static f TS_MR=8.f;
static Fr ts_orta(const Fr&F,f w,f d,f W0,f D0){return F.at((w-W0)/2,(d-D0)/2);}
static vector<P2> ts_yuvar(f w,f d,f r,f e){vector<P2> p;int n=r<.1f?0:LOD==0?4:LOD==1?3:2;for(int q=0;q<4;q++){f cx=(q==0||q==3)?w-r:r,cz=q<2?d-r:r;for(int j=0;j<=n;j++){f a=(q+(n?j/(f)n:.5f))*1.5708f;f s=n?1.f:1.41421f;p.push_back({cx+cosf(a)*(r-e)*(n?1:0)+(n?0:(cosf(a)>0?-e:e)),cz+sinf(a)*(r-e)*(n?1:0)+(n?0:(sinf(a)>0?-e:e))});(void)s;}}return p;}
static void ts_meydan(const Fr&F,f w,f d,V3 c,V3 k,f ara,f W0,f D0){f y=DKY+.03f,r=(w>W0+1&&d>D0+1)?TS_MR:0;auto o=ts_yuvar(w,d,r,.02f),i=ts_yuvar(w,d,r,.7f);int n=o.size();P2 m={w/2,d/2};for(int q=0;q<n;q++){int j=(q+1)%n;P2 a=o[q],b=o[j];V3 z=F.u3()*((a.x+b.x)/2-m.x)+F.v3()*((a.z+b.z)/2-m.z);quad(F.P(a.x,a.z,TS_ALT),F.P(b.x,b.z,TS_ALT),F.P(b.x,b.z,DKY),F.P(a.x,a.z,DKY),z,OZ_KERB*.94f,LINE);tri(F.P(m.x,m.z,DKY),F.P(a.x,a.z,DKY),F.P(b.x,b.z,DKY),UP,c,PAVE,m,a,b);if(LOD<2)quad(F.P(a.x,a.z,y),F.P(b.x,b.z,y),F.P(i[j].x,i[j].z,y),F.P(i[q].x,i[q].z,y),UP,k,LINE);}
 if(LOD)return;for(f u=ara;u<w-1;u+=ara){f t=min(u,w-u),e=t<r?r-sqrtf(max(0.f,(r-.7f)*(r-.7f)-(r-t)*(r-t))):.72f;kn_yer(F,u-.13f,u+.13f,e+.05f,d-e-.05f,y,mix(c,k,.6f),LINE);}
 // babalar: küçük meydanda yalnız sokak kenarı
 auto baba=[&](f u,f v){kn_sil(F.P(u,v,DKY),.95f,.1f,.085f,6,DK_KOMUR,PLAIN,r<.1f);};if(r<.1f)for(f u=1.4f;u<w-1;u+=3.3f)baba(u,.35f);else for(int q=0;q<4;q++){f L=q<2?w:d;int m=(int)((L-2*r)/9.f);for(int j=0;j<=m;j++){f t=r+(L-2*r)*j/m;if(q<2)baba(t,q?d-.35f:.35f);else baba(q==2?.35f:w-.35f,t);}}}
// ---- 46 x 40: üç katlı çeşme, kafe, çiçeklikler
static bool MEYDAN_KOSK=false;/*merkez meydanında batı kenarı köşke ayrılır*/
static void ts_meydan_cesme(const Fr&F0,f w,f d,int k){
 const Fr F=ts_orta(F0,w,d,46,40);
 OBJ++;const size_t bi=T.size();const f y=DKY+.03f,cu=23,cv=20.5f;V3 tas=hx(0xd9cfbb),su=TS_SU;ts_meydan(F0,w,d,TS_MT,TS_MK,7.66f,46,40);w=46;d=40;(void)k;
 // halka desen
 OBJ++;ts_halka(F,cu,cv,6.6f,11.f,DKC,32,TS_MA,PAVE);if(LOD<2){ts_halka(F,cu,cv,8.6f,8.95f,DKC+.03f,32,TS_MK,LINE);ts_halka(F,cu,cv,11.f,11.4f,DKC+.03f,32,TS_MK,LINE);ts_halka(F,cu,cv,6.2f,6.6f,DKC+.03f,32,TS_MK,LINE);}
 if(!LOD)for(int i=0;i<16;i++){f a=(i+.5f)*.3927f;V3 t=F.u3()*cosf(a)+F.v3()*sinf(a),s=cross(UP,t)*.12f,o=F.P(cu,cv,DKC+.03f);quad(o+t*8.97f-s,o+t*10.98f-s,o+t*10.98f+s,o+t*8.97f+s,UP,TS_MK,LINE);}
 // çeşme: basamak, büyük havuz, iki tekne, tepe
 OBJ++;ts_bilezik(F,cu,cv,5.2f,6.1f,0,.26f,.2f,24,tas*.92f);ts_bilezik(F,cu,cv,4.75f,5.25f,.2f,.86f,.5f,24,tas,LOD==2?PLAIN:STONE);oz_daire(F,cu,cv,4.8f,.62f,24,su,WATER);if(!LOD)ts_halka(F,cu,cv,2.7f,2.95f,.65f,20,hx(0xbfe0e4),LINE);
 {V3 q=F.P(cu,cv,0);kn_sil(q+UP*.3f,.75f,1.25f,1.05f,12,tas*.95f,PLAIN,true);kn_sil(q+UP*1.05f,1.05f,.5f,.42f,10,tas,PLAIN,false);kn_sil(q+UP*2.05f,.55f,.55f,2.25f,16,tas,PLAIN,false);ts_bilezik(F,cu,cv,2.0f,2.3f,2.58f,2.82f,2.6f,16,tas);oz_daire(F,cu,cv,2.05f,2.7f,16,su*1.05f,WATER);kn_sil(q+UP*2.7f,1.0f,.36f,.3f,10,tas,PLAIN,false);kn_sil(q+UP*3.65f,.4f,.35f,1.2f,12,tas,PLAIN,false);ts_bilezik(F,cu,cv,1.f,1.22f,4.04f,4.22f,4.06f,12,tas);oz_daire(F,cu,cv,1.05f,4.13f,12,su*1.08f,WATER);kn_sil(q+UP*4.13f,.6f,.24f,.16f,8,tas,PLAIN,false);kn_sil(q+UP*4.7f,.5f,.34f,.05f,8,tas*1.02f,PLAIN,false);
  V3 kp=hx(0xc9e6ea);if(LOD<2){kn_sil(q+UP*5.1f,.9f,.09f,.03f,6,kp,LINE);// dökülen su perdeleri ve kenar fıskiyeleri
   int n=LOD?6:12;for(int i=0;i<n;i++){f a=i*6.28318f/n;V3 t=F.u3()*cosf(a)+F.v3()*sinf(a),s=cross(UP,t);auto per=[&](f r0,f y0,f r1,f y1,f e){V3 A=q+t*r0+UP*y0,B=q+t*(r0+(r1-r0)*.6f)+UP*(y0-(y0-y1)*.3f),C=q+t*r1+UP*y1;V3 z=s*e;V3 m=norm(t+UP*.6f);quad(A-z,A+z,B+z,B-z,m,kp,LINE);quad(B-z,B+z,C+z*1.2f,C-z*1.2f,t,kp,LINE);};per(2.28f,2.84f,2.75f,.64f,.16f);if(i%2==0)per(1.2f,4.24f,1.55f,2.72f,.12f);}
   if(!LOD)for(int i=0;i<6;i++){f a=(i+.5f)*1.0472f;V3 t=F.u3()*cosf(a)+F.v3()*sinf(a),s=cross(UP,t)*.05f;V3 A=q+t*4.55f+UP*.64f,B=q+t*4.0f+UP*1.6f,C=q+t*3.4f+UP*1.75f,D=q+t*2.9f+UP*.66f;V3 p[4]={A,B,C,D};for(int j=0;j<3;j++)for(int z=0;z<2;z++)quad(p[j]-s,p[j+1]-s,p[j+1]+s,p[j]+s,(z?-1.f:1.f)*1.f>0?UP+t*.2f:UP*-1,kp,LINE);kn_sil(q+t*4.55f+UP*.6f,.12f,.1f,.07f,6,hx(0xb58a4a));}}}
 // dört köşe: yeşil adalar ve ağaçlar
 for(int i=0;i<4;i++){f u=i&1?w-7.6f:7.6f,v=i&2?d-5.6f:5.f;if(i==0||i==1){dk_ada(F,u-5.f,u+5.f,v-2.6f,v+2.6f,1.6f,OZ_CIM,GRASS,DKC+.1f);for(int j=0;j<2;j++)ts_agac(F,u-2.6f+j*5.2f,v,5.4f+(i+j)%3*.5f,i+j*2,DKC+.05f);if(LOD<2){Fr G{F.p(u,v+3.3f),F.U*-1,F.V*-1};sk_bank(G,k);}}}
 if(!MEYDAN_KOSK)ts_tarh(F,6.4f,8.2f,13.6f,18.4f,y-.03f,hx(0xc9503f),tas*.94f,1);ts_tarh(F,37.8f,39.6f,13.6f,18.4f,y-.03f,hx(0xe0b04c),tas*.94f,3);ts_tarh(F,18.f,28.f,34.4f,36.2f,y-.03f,hx(0xb98aa6),tas*.94f,4);
 // kafe: büfe, teras, şemsiyeler, saksı çiti
 V3 ka=hx(0x7d2f2b),kb=hx(0xeadfc8);ts_bufe(F,6.2f,34.4f,0,"CAFE",ka,hx(0x4a3b34));{OBJ++;if(LOD<2)kn_yer(F,2.2f,11.7f,23.f,32.4f,DKC,mix(TS_MT,DK_AHS,.55f),WOOD);for(int j=0;j<2;j++)for(int i=0;i<3;i++){f u=3.7f+i*3.2f,v=25.4f+j*4.2f;dk_masa(F,u,v,DKC,4,DK_AHS,j+i&1?ka:DK_KOMUR);if((i+j)%2==0)dk_semsiye(F,u,v,DKC,1.45f,ka,kb);else if(LOD==2)kn_b(F,u-.5f,u+.5f,v-.5f,v+.5f,y,.8f,DK_AHS,PLAIN,KO|KU);}for(int i=0;i<4;i++)dk_saksi(mkFace(F.p(0,22.95f),F.U,F.V*-1),2.3f+i*2.35f,4.5f+i*2.35f,.35f,ka);dk_apano(F,10.4f,33.2f,ka,DKI_FINCAN);}
 // sağ arka: dondurma büfesi, satranç masaları, kitaplık
 ts_bufe(F,39.4f,34.6f,0,"ICE CREAM",hx(0x3f8f8a),hx(0xe9e2d2),5.f,3.2f);{OBJ++;for(int i=0;i<2;i++){f u=36.4f+i*4.6f,v=28.f;dk_masa(F,u,v,y,4,DK_AHS,hx(0x3f8f8a),false);dk_semsiye(F,u,v,y,1.5f,hx(0x3f8f8a),kb);}}
 // oturma halkası, fenerler
 for(int i=0;i<4;i++){f a=.7854f+i*1.5708f;P2 o={cosf(a),sinf(a)};Fr G;G.o=F.p(cu+o.x*9.9f,cv+o.z*9.9f);G.V=F.U*o.x+F.V*o.z;G.U=perp(G.V)*-1;if(LOD<2)sk_bank(G,k);}
 for(int i=0;i<4;i++)if(LOD<2)ts_fener(F,i&1?33.4f:12.6f,i&2?31.4f:8.8f);for(int i=0;i<2;i++)ts_agacKare(F,16.f+i*14.f,32.f,5.f,i+3,y);for(int i=MEYDAN_KOSK;i<2;i++)ts_agacKare(F,i?43.f:3.f,20.4f,5.f,i+1,y);
 if(LOD<2){dk_bisiklet(F,19.4f,3.f,4);dk_kova(F,14.f,3.f,TS_KOMUR);dk_kova(F,32.4f,33.f,TS_KOMUR);}ts_buda(bi,.03f,.35f);}
// ---- 44 x 38: saat kulesi, basamaklı kaide, bayraklar
static void ts_meydan_saat(const Fr&F0,f w,f d,int k){
 const Fr F=ts_orta(F0,w,d,44,38);
 OBJ++;const size_t bi=T.size();const f y=DKY+.03f,cu=22,cv=20;V3 tas=hx(0xdccfb4),tk=hx(0xb5a58c),koy=hx(0x8a7a68);ts_meydan(F0,w,d,hx(0xc7baa8),koy,7.33f,44,38);w=44;d=38;(void)k;
 // kare içinde kare döşeme
 OBJ++;{auto cer=[&](f r,f e,f yy,V3 c){for(int s=0;s<2;s++){kn_yer(F,cu-r,cu+r,cv+(s?r-e:-r),cv+(s?r:-r+e),yy,c,LINE);kn_yer(F,cu+(s?r-e:-r),cu+(s?r:-r+e),cv-r+e,cv+r-e,yy,c,LINE);}};kn_yer(F,cu-10,cu+10,cv-10,cv+10,DKC,TS_MA,PAVE);if(LOD<2){cer(10.f,.4f,DKC+.03f,koy);cer(7.2f,.3f,DKC+.03f,koy);}if(!LOD)for(int i=0;i<4;i++)for(int j=0;j<3;j++){f a=-5.f+j*5.f;P2 o=i<2?P2{a,i?8.6f:-8.6f}:P2{i==3?8.6f:-8.6f,a};DkD D{F.P(cu+o.x,cv+o.z,DKC+.03f),norm(F.u3()+F.v3()),norm(F.v3()-F.u3()),UP};dk_dik(D,-.7f,.7f,-.7f,.7f,0,hx(0xe3d8c2));}}
 // basamaklar (üç sıra)
 OBJ++;for(int i=0;i<3;i++){f r=5.6f-i*.75f;if(LOD==2&&i==1)continue;kn_b(F,cu-r,cu+r,cv-r,cv+r,i?.1f+i*.2f-.02f:0,.1f+(i+1)*.2f,tas*(.9f+.03f*i),LINE,KHEP,tas*(.93f+.03f*i),PLAIN);}
 // kule: kaide, gövde (köşe pilastır, kemerli kapı/pencere), saat katı, çan katı, külah
 const f z0=.7f;auto kat=[&](f r,f a,f b,V3 c,Mat m,const KAc&ac){OBJ++;kn_govde(F,cu-r,cu+r,cv-r,cv+r,a,b,c,m,ac);};KPen p;p.st=2;p.dog=hx(0x3f4f4a);p.tas=tas*1.05f;p.len=1;p.kem=.4f;p.perde=false;KH h=kn_tohum();
 kat(2.4f,z0,z0+1.1f,tk,STONE,nullptr);if(LOD<2)kn_b(F,cu-2.55f,cu+2.55f,cv-2.55f,cv+2.55f,z0+1.1f,z0+1.32f,tas*1.04f,LINE,KHEP|KT);
 kat(2.1f,z0+1.1f,9.6f,tas,STONE,[&](KDuvar&D,int s){if(s==0){D.del(1.35f,2.85f,z0+1.32f,4.2f);D.pano(1.35f,2.85f,z0+1.32f,4.2f,LOD?0:.25f,hx(0x5b4034),WOOD);if(LOD==2)D.pano(1.35f,2.85f,z0+1.32f,4.2f,-.12f,hx(0x5b4034),PLAIN);if(!LOD){for(int q=0;q<2;q++){f x=q?2.85f:1.35f;quad(D.P(x,0,z0+1.3f),D.P(x,.25f,z0+1.3f),D.P(x,.25f,4.2f),D.P(x,0,4.2f),D.F.u3()*(q?-1:1),tas*.8f,LINE);}D.pano(2.07f,2.13f,z0+1.32f,4.2f,.21f,hx(0x3a2a24),LINE);for(int q=0;q<4;q++)D.pano(1.5f+(q&1)*.68f,1.5f+(q&1)*.68f+.5f,2.3f+(q/2)*.95f,3.05f+(q/2)*.95f,.21f,hx(0x70503f),LINE);}if(LOD<2)kn_b(D.F,1.15f,3.05f,-.16f,0,4.2f,4.45f,tas*1.05f);}else kn_pen(D,1.6f,2.6f,1.f,1.4f,p,h(1,s));kn_pen(D,1.6f,5.7f,1.f,2.f,p,h(2,s));if(LOD<2)for(int q=0;q<2;q++)kn_b(D.F,q?D.l-.55f:0.f,q?D.l:.55f,-.12f,0,z0+1.32f,9.1f,tas*.96f,STONE,KO|KL|KR);});
 if(LOD<2)kn_b(F,cu-2.4f,cu+2.4f,cv-2.4f,cv+2.4f,9.1f,9.6f,tas*1.05f,LINE,KDIK|KT);kn_b(F,cu-2.65f,cu+2.65f,cv-2.65f,cv+2.65f,9.6f,9.9f,tas*1.08f,LINE,KHEP|KT);
 kat(2.15f,9.9f,13.5f,tas*1.02f,STONE,nullptr);for(int s=0;s<4;s++)oz_saat(oz_yuz(F,cu-2.15f,cu+2.15f,cv-2.15f,cv+2.15f,s),2.15f,11.7f,1.25f);kn_b(F,cu-2.6f,cu+2.6f,cv-2.6f,cv+2.6f,13.5f,13.85f,tas*1.08f,LINE,KHEP|KT);
 OBJ++;for(int i=0;i<4;i++){f a=i&1?1.35f:-1.95f,b=i&2?1.35f:-1.95f;kn_b(F,cu+a,cu+a+.6f,cv+b,cv+b+.6f,13.85f,16.2f,tas,LINE,KDIK);}if(LOD<2){kn_yer(F,cu-2.f,cu+2.f,cv-2.f,cv+2.f,13.9f,tk,PLAIN);V3 q=F.P(cu,cv,14.5f);kn_sil(q,1.05f,.72f,.34f,10,hx(0xb98f3f),PLAIN,true);kn_cb(q+UP*1.f,q+UP*1.7f,.05f,IRON);if(!LOD)for(int s=0;s<4;s++){Face X=oz_yuz(F,cu-1.95f,cu+1.95f,cv-1.95f,cv+1.95f,s);kn_korkuluk(X.F.P(.6f,.1f,13.85f),X.F.P(3.3f,.1f,13.85f),.8f,IRON,.45f);}}else kn_b(F,cu-1.3f,cu+1.3f,cv-1.3f,cv+1.3f,13.85f,16.2f,hx(0x57505a),PLAIN,KDIK);
 OBJ++;for(int s=0;s<4;s++){Fr G=kn_yuz(F,cu-1.95f,cu+1.95f,cv-1.95f,cv+1.95f,s);int n=LOD==0?6:LOD==1?3:2;for(int i=0;i<n;i++){f a=i*3.14159f/n,b=(i+1)*3.14159f/n;f x0=1.95f-cosf(a)*1.35f,x1=1.95f-cosf(b)*1.35f,q0=16.2f+sinf(a)*1.1f,q1=16.2f+sinf(b)*1.1f;quad(G.P(x0,0,q0),G.P(x1,0,q1),G.P(x1,0,17.5f),G.P(x0,0,17.5f),G.v3()*-1,tas,LINE);if(LOD<2)quad(G.P(x0,0,q0),G.P(x1,0,q1),G.P(x1,.55f,q1),G.P(x0,.55f,q0),UP*-1,tas*.75f,LINE);}for(int z=0;z<2;z++)quad(G.P(z?3.3f:0,0,16.2f),G.P(z?3.9f:.6f,0,16.2f),G.P(z?3.9f:.6f,0,17.5f),G.P(z?3.3f:0,0,17.5f),G.v3()*-1,tas,LINE);}
 kn_b(F,cu-2.35f,cu+2.35f,cv-2.35f,cv+2.35f,17.5f,17.85f,tas*1.08f,LINE,KHEP|KT);kn_kirma(F,cu-2.1f,cu+2.1f,cv-2.1f,cv+2.1f,17.85f,3.6f,hx(0x5f8276),SLATE,.15f);if(LOD<2){V3 q=F.P(cu,cv,21.4f);kn_sil(q,.35f,.22f,.12f,6,hx(0xc79a3e));kn_cb(q+UP*.3f,q+UP*1.6f,.035f,hx(0xc79a3e));if(!LOD){kn_sil(q+UP*.95f,.2f,.05f,.17f,6,hx(0xc79a3e));kn_sil(q+UP*1.15f,.2f,.17f,.04f,6,hx(0xc79a3e));for(int i=0;i<4;i++){f a=i&1?2.f:-2.f,b=i&2?2.f:-2.f;kn_sil(F.P(cu+a,cv+b,17.85f),1.1f,.2f,.03f,5,tas*1.05f);}}}
 // yeşil kanatlar, ağaç sıraları
 for(int i=0;i<4;i++){f u0=i&1?34.2f:1.6f,u1=i&1?w-1.6f:9.8f,v0=i&2?21.8f:7.f,v1=i&2?33.4f:18.2f;dk_ada(F,u0,u1,v0,v1,1.2f,OZ_CIM,GRASS,DKC+.12f);for(int j=0;j<2;j++)ts_agac(F,(u0+u1)/2+(j?1.6f:-1.4f),v0+3.f+j*5.6f,5.6f+(i+j)%3*.6f,i+j,DKC+.1f);OBJ++;f e0=i&1?u0+.5f:u1-1.1f;dk_cit(F,e0,e0+.6f,v0+1.4f,v1-1.4f,.95f,i%3);if(LOD<2){Fr G;G.o=F.p(i&1?u0-.8f:u1+.8f,(v0+v1)/2);G.V=i&1?F.U:F.U*-1;G.U=perp(G.V)*-1;sk_bank(G,0);}}
 // bayrak dizisi (arka), kürsü, tarhlar
 {static const V3 B[]={TS_KIRMIZI,hx(0x3f6ea6),hx(0xe0b04c),hx(0x3f7f5a),TS_KIRMIZI};for(int i=0;i<5;i++)ts_bayrak(F,14.f+i*4.f,34.8f,i==2?10.f:8.8f,B[i],i==2?DK_KREM:hx(0xe9e2d2),y,1.9f);kn_b(F,12.6f,31.4f,34.1f,35.6f,0,.24f,tk,LINE,KDIK|KU,tas*.95f,PLAIN);}
 ts_tarh(F,12.f,18.4f,2.6f,4.2f,y-.03f,hx(0xc9503f),tas*.94f,1);ts_tarh(F,25.6f,32.f,2.6f,4.2f,y-.03f,hx(0xe0b04c),tas*.94f,3);
 for(int i=0;i<4;i++)if(LOD<2)ts_fener(F,cu+(i&1?9.f:-9.f),cv+(i&2?9.f:-9.f));ts_bufe(F,5.6f,3.0f-.4f,0,"NEWS",hx(0x35506e),hx(0xe9e2d2),4.6f,3.f);if(LOD<2){dk_kova(F,19.8f,3.2f,TS_KOMUR);dk_bisiklet(F,36.f,3.6f,4);dk_kova(F,33.6f,3.f,TS_KOMUR);}
 if(!LOD)for(int i=0;i<4;i++){f a=i*1.5708f;P2 o={cosf(a)*4.9f,sinf(a)*4.9f};(void)o;}
 ts_buda(bi,.03f,.35f);}
// ---- 48 x 40: kameriye, pazar tezgâhları, oyun köşesi
static void ts_meydan_pazar(const Fr&F0,f w,f d,int k){
 const Fr F=ts_orta(F0,w,d,48,40);
 OBJ++;const size_t bi=T.size();const f y=DKY+.03f,cu=17.5f,cv=26.f;V3 tas=hx(0xd6c9b2),koy=hx(0x94867a);ts_meydan(F0,w,d,hx(0xcabda9),koy,8.f,48,40);w=48;d=40;(void)k;
 OBJ++;ts_halka(F,cu,cv,4.8f,7.6f,DKC,24,TS_MA,PAVE);if(LOD<2){ts_halka(F,cu,cv,7.6f,7.95f,DKC+.03f,24,koy,LINE);ts_halka(F,cu,cv,4.45f,4.8f,DKC+.03f,24,koy,LINE);}
 // sekizgen kameriye
 OBJ++;{const int n=8;f r=3.9f;auto P=[&](int i,f q,f yy){f a=(i+.5f)*.7854f;return F.P(cu+cosf(a)*q,cv+sinf(a)*q,yy);};V3 bz=hx(0xece4d2),ye=hx(0x3f6f62);for(int i=0;i<n;i++){V3 o=P(i,1,0)+P(i+1,1,0)-F.P(cu,cv,0)*2;quad(P(i,r,0),P(i+1,r,0),P(i+1,r,.85f),P(i,r,.85f),o,tas*.92f,LOD?LINE:STONE);tri(F.P(cu,cv,.85f),P(i,r,.85f),P(i+1,r,.85f),UP,DK_AHS,WOOD,{0,0},{1.5f,3},{-1.5f,3});if(LOD<2)quad(P(i,r+.12f,.78f),P(i+1,r+.12f,.78f),P(i+1,r+.12f,.92f),P(i,r+.12f,.92f),o,tas,LINE);if(!LOD)quad(P(i,r+.12f,.92f),P(i+1,r+.12f,.92f),P(i+1,r-.25f,.92f),P(i,r-.25f,.92f),UP,tas,LINE);
   if(LOD<2||i%2==0)kn_cb(P(i,r-.25f,.85f),P(i,r-.25f,3.75f),LOD==2?.14f:.085f,bz);if(i!=5&&LOD<2)kn_korkuluk(P(i,r-.25f,.88f),P(i+1,r-.25f,.88f),.95f,ye,1.2f);
   if(LOD<2){V3 A=P(i,r-.25f,3.35f),B=P(i+1,r-.25f,3.35f);quad(A,B,B+UP*.4f,A+UP*.4f,o,bz,LINE);quad(A,B,B+UP*.4f,A+UP*.4f,o*-1,bz*.8f,LINE);if(!LOD)for(int s=0;s<2;s++){V3 C=s?B:A,D=s?B+(A-B)*.28f:A+(B-A)*.28f;V3 nn=norm(o);for(int z=0;z<2;z++)kn_u(C,D,C-UP*.75f,nn*(z?-1:1),bz,LINE);}}
   // çatı: iki kırımlı külah, küçük fener
   quad(P(i,r+.55f,3.6f),P(i+1,r+.55f,3.6f),P(i+1,1.7f,5.0f),P(i,1.7f,5.0f),norm(o)+UP,ye,SLATE);quad(P(i,1.7f,5.0f),P(i+1,1.7f,5.0f),P(i+1,.62f,5.75f),P(i,.62f,5.75f),norm(o)+UP,ye*1.04f,SLATE);if(LOD<2){quad(P(i,r+.55f,3.6f),P(i+1,r+.55f,3.6f),P(i+1,r+.55f,3.42f),P(i,r+.55f,3.42f),o,bz,LINE);quad(P(i,r+.55f,3.42f),P(i+1,r+.55f,3.42f),P(i+1,r-.2f,3.7f),P(i,r-.2f,3.7f),UP*-1,bz*.75f,LINE);}}
  kn_sil(F.P(cu,cv,5.7f),.7f,.5f,.5f,8,bz,PLAIN,false);kn_sil(F.P(cu,cv,6.4f),.9f,.78f,.04f,8,ye);if(LOD<2)kn_sil(F.P(cu,cv,7.2f),.8f,.07f,.02f,5,hx(0xc79a3e));if(LOD<2)for(int i=0;i<4;i++){f v0=cv-r-.02f*0-.35f*(4-i)+.28f;kn_b(F,cu-1.2f,cu+1.2f,v0,v0+.36f,0,.17f*(i+1)+.05f,tas*(.93f+.02f*i),LINE,KHEP);}
  if(!LOD)for(int i=0;i<4;i++){f a=i*1.5708f+.4f;(void)a;}}
 // pazar tezgâhları: önde iki sıra, karşılıklı
 {static const V3 C[]={hx(0xb5493c),hx(0x3f766b),hx(0xd09a3e),hx(0x46618c),hx(0x5f7f4e),hx(0xc0694a)};for(int i=0;i<5;i++)ts_tezgah(F,4.8f+i*4.6f,5.2f,0,C[i],i,y);for(int i=0;i<5;i++)ts_tezgah(F,4.8f+i*4.6f,12.2f,2,C[(i+3)%6],i+3,y);for(int i=0;i<3;i++)ts_tezgah(F,27.8f+.6f,20.f+i*4.8f,3,C[(i+1)%6],i+1,y);
  if(LOD<2){OBJ++;kn_yer(F,2.6f,25.6f,7.6f,9.8f,DKC,TS_MA,PAVE);for(int i=0;i<2;i++)dk_kasa(F,7.f+i*9.2f,3.0f-.3f,y,i&1?hx(0xc8452f):hx(0x7fa043),.6f,.4f,.3f);}
  // tezgâhların üstünde ışık dizileri
  if(!LOD){OBJ++;for(int j=0;j<1;j++){f v=8.7f;for(int s=0;s<3;s++)dk_dir(F,2.4f+s*11.7f,v,y,4.6f,.06f,DK_AHK);for(int s=0;s<2;s++)dk_isikdizi(F.P(2.4f+s*11.7f,v,4.5f),F.P(14.1f+s*11.7f,v,4.5f),5,.25f);}}}
 // oyun köşesi: sağda; kaydırak, salıncak, tırmanma kubbesi, kum havuzu
 {V3 a=hx(0xc9503f),b=hx(0x3f83a6);dk_oyun(F,33.6f,45.6f,26.f,37.6f,a,b);if(LOD<2){OBJ++;f z=DKK+.07f;f u=40.6f,v=33.8f;for(int s=0;s<2;s++)for(int q=0;q<2;q++)kn_cb(F.P(u+(s?2.1f:-2.1f),v+(q?.9f:-.9f),z),F.P(u+(s?2.1f:-2.1f),v,2.5f),.06f,b);kn_cb(F.P(u-2.2f,v,2.5f),F.P(u+2.2f,v,2.5f),.06f,b);for(int i=0;i<2;i++){f x=u-.95f+i*1.9f;if(!LOD)for(int q=0;q<2;q++)kn_cb(F.P(x+(q?.24f:-.24f),v,2.5f),F.P(x+(q?.24f:-.24f),v+(i?.35f:-.2f),.75f),.018f,IRON);kn_b(F,x-.32f,x+.32f,v+(i?.2f:-.35f),v+(i?.5f:-.05f),.7f,.78f,a,LINE,KHEP|KT);}
   ts_bilezik(F,42.8f,28.9f,1.5f,1.75f,DKK,.55f,.3f,LOD?10:12,DK_AHS);oz_daire(F,42.8f,28.9f,1.55f,.4f,12,hx(0xe0c88f),PLAIN);
   if(!LOD){f cx=36.9f,cz=29.6f,r=1.35f;auto P=[&](int i,int j){f t=i*1.0472f,e=j*.6f;return F.P(cx+cosf(t)*cosf(e)*r,cz+sinf(t)*cosf(e)*r,z+sinf(e)*r);};for(int i=0;i<6;i++){for(int j=0;j<2;j++)kn_cb(P(i,j),P(i,j+1),.03f,j?a:DK_SARI);kn_cb(P(i,1),P(i+1,1),.03f,b);}}}
  if(LOD<2)for(int i=0;i<1;i++){Fr G{F.p(36.8f+i*5.6f,25.f),F.U,F.V};sk_bank(G,i);}}
 // sağ ön: yeşil ada, büfe; ağaçlar, fenerler
 dk_ada(F,32.6f,w-1.4f,8.4f,22.4f,1.6f,OZ_CIM,GRASS,DKC+.12f);for(int i=0;i<4;i++)ts_agac(F,35.4f+(i&1)*7.4f,11.6f+(i/2)*7.f,5.4f+(i%3)*.6f,i+1,DKC+.1f);ts_tarh(F,37.6f,41.4f,14.6f,16.2f,DKC+.1f,hx(0xb98aa6),tas,4);ts_bufe(F,39.6f,2.8f,0,"TEA",hx(0x8a4a34),hx(0x4a3b34),5.f,3.2f);{OBJ++;for(int i=0;i<2;i++){dk_masa(F,33.2f+i*0.f,2.6f+i*2.8f,y,2,DK_AHS,hx(0x8a4a34));dk_semsiye(F,33.2f,2.6f+i*2.8f,y,1.3f,hx(0x8a4a34),DK_KREM);}}
 for(int i=0;i<4;i++)ts_agacKare(F,3.4f,18.f+i*5.6f,5.f+(i%3)*.4f,i,y);ts_agacKare(F,28.6f,36.4f,5.2f,4,y);for(int i=0;i<2;i++)ts_agacKare(F,11.f+i*9.f,36.8f,5.2f,i+2,y);
 for(int i=0;i<4;i++)if(LOD<2){f a=i*1.5708f+.7854f;P2 o={cosf(a),sinf(a)};if(i<2){ts_fener(F,cu+o.x*8.8f,cv+o.z*8.8f);}Fr G;G.o=F.p(cu+o.x*6.4f,cv+o.z*6.4f);G.V=F.U*o.x+F.V*o.z;G.U=perp(G.V)*-1;if(i&1)sk_bank(G,k);}if(LOD<2)ts_fener(F,30.6f,7.6f);
 if(LOD<2){dk_kova(F,30.6f,3.f,TS_KOMUR);dk_kova(F,25.6f,33.f,TS_KOMUR);}ts_buda(bi,.06f,.35f);}
// ------------------------------------------------------------------ ŞEHİR İÇİ ALIŞVERİŞ MERKEZİ 72 x 48 (dört kat, köşe atriyumu)
// reklam panosu: çerçeve, ışıklı zemin, iri simge ve uydurma ad
static void ts_reklam(const Face&X,f u,f y,f w,f h,int tip){static const V3 Z[]={hx(0xd8694f),hx(0x2f6f86),hx(0xe0ae48),hx(0x7a4f78)},Y[]={hx(0xf6ead0),hx(0xf3d27a),hx(0x5a2f2a),hx(0xf2c9b8)};static const char*A[]={"LUNA WEAR","NORA SPORT","DOVE COFFEE","PERA OPTICS"};static const int I[]={DKI_YILDIZ,DKI_AYAKKABI,DKI_FINCAN,DKI_DAMLA};tip&=3;
 if(LOD==2){oz_pano(X,u-w/2,u+w/2,y,y+h,.16f,Z[tip],EMIT);return;}kn_b(X.F,u-w/2-.15f,u+w/2+.15f,-.22f,0,y-.15f,y+h+.15f,TS_KOMUR,LINE,LOD?KO|KU:KYUZ|KT);Face P=mkFace(X.F.p(0,-.22f),X.F.U,X.F.V*-1);oz_pano(P,u-w/2,u+w/2,y,y+h,.025f,Z[tip],EMIT);oz_pano(P,u-w/2,u+w/2,y,y+h*.2f,.05f,Z[tip]*.72f,EMIT);if(LOD){oz_disk(P,u,y+h*.6f,h*.26f,12,.05f,Y[tip],EMIT);return;}
 oz_disk(P,u,y+h*.6f,h*.31f,16,.05f,Y[tip],EMIT);dk_ikon(dk_dz(P,u,y+h*.6f,.08f),h*.42f,I[tip],0,Z[tip]*.8f);string b;for(const char*q=A[tip];*q;q++)b+=toupper(*q);ts_yaz(dk_dz(P,u,y+h*.055f,.08f),A[tip],min(h*.1f,(w-.6f)/dk_yazEn(b.c_str(),1.f)),DK_KREM,false,0,EMIT);}
static void ts_sehiravm(const Fr&F0,f w,f d,int k){
 k%=2;Fr F=k?ts_ayna(F0,w):F0;OBJ++;const size_t bi=T.size();KH h=kn_tohum();ts_zemin(F,w,d);
 V3 tas=k?hx(0xb9705a):hx(0xe4dac6),dik=tas*.87f,ana=k?hx(0x1f6a70):hx(0xa83a3a),alt=k?hx(0xe2a94a):hx(0xd9a94a),kr=hx(0xefe7d6),ko=hx(0x3b3f48),cam=hx(0x6d93a3);Mat tm=k?PLAIN:PLAIN;
 const f a0=10.5f,a1=58,s0=2.5f,v0=8.5f,v1=45,vs=16.5f,vt=19.f,K1=5.f,H3=13.8f,H=18.4f,RP=.9f; // vs: sol kolun önü, vt: teras gerisi
 const f cu=10.5f,cv=16.5f,cr=9.5f,TH=k?24.f:23.f;
 // ------------ zemin: meydancık, yan rampa ve servis yolu
 dk_ada(F,.2f,58.2f,.2f,v0+.6f,1.2f,hx(0xc3b8a7),PAVE);dk_ada(F,.2f,s0+.3f,v0+.65f,d-.2f,.4f,OZ_KAL,KALDIRIM);dk_ada(F,s0+.35f,58.2f,v1-.05f,d-.2f,.4f,OZ_KAL,KALDIRIM);
 if(LOD<2){kn_yer(F,58.4f,w-.2f,27.6f,d-.2f,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,16.f,57.6f,2.9f,3.2f,DKK+.03f,mix(ana,hx(0xc3b8a7),.55f),LINE);}if(!LOD)for(int i=0;i<7;i++)kn_yer(F,17.f+i*6.6f,17.2f+i*6.6f,3.25f,v0+.4f,DKK+.03f,hx(0x9b8f82),LINE);
 dk_cizgi(F,67.6f,1.f,67.6f,26.f,DK_CZG,2.4f,2.f);dk_ok(F,65.6f,5.f,1,2.8f);dk_ok(F,69.6f,9.f,3,2.8f);dk_ok(F,60.6f,2.6f,1,2.4f,TS_SARI);
 // ------------ alt gövde (üç kat): dükkân dizisi, cam yüzeyler, seramik levha, panolar
 KPen p;p.st=3;p.dog=ko;p.tas=kr;p.len=0;p.den=false;p.hafif=true;p.perde=false;
 static const V3 SC[]={hx(0x35605a),hx(0x8d3b33),hx(0x33486a),hx(0x3b3a44),hx(0x7a4f78),hx(0x6a4038),hx(0x4e6b4a)};static const char*AD[2][9]={{"BOOKS","STYLE","TOYS","STATIONERY","COSMETICS","COFFEE","PASTRY","BAGS","BARBER"},{"WEAR","BOOKSHOP","TEXTILES","TOYS","PERFUME","COFFEE","GREENS","TAILOR","BABY"}};static const int VTR[2][9]={{VT_KITAP,VT_GIYIM,VT_OYUNCAK,VT_KITAP,VT_ECZA,VT_KAHVE,VT_FIRIN,VT_GIYIM,VT_KUAFOR},{VT_GIYIM,VT_KITAP,VT_GIYIM,VT_OYUNCAK,VT_ECZA,VT_KAHVE,VT_MANAV,VT_GIYIM,VT_OYUNCAK}};
 auto dukkan=[&](KDuvar&D,f a,f b,int i){V3 sc=SC[(i*3+k*2)%7];VT_ZOR=VTR[k][i%9];kn_vitrin(D,a,b,3.55f,i%3==1?0:i%3==2?2:1,sc,kr,h.alt(60+i),false,false);VT_ZOR=-1;kn_b(D.F,a,b,-.26f,0,3.55f,4.35f,sc,LINE,KYUZ|KT);if(!LOD)vt_cizgi(D.F,a+.09f,b-.09f,3.62f,4.27f,-.2635f,hx(0xf5eedc),.018f,.07f);string y;for(const char*q=AD[k][i%9];*q;q++)y+=toupper(*q);ts_yaz(dk_dz(mkFace(D.F.p(0,-.26f),D.F.U,D.F.V*-1),(a+b)/2,3.7f,.03f),AD[k][i%9],min(.46f,(b-a-1.2f)/dk_yazEn(y.c_str(),1.f)),hx(0xf5eedc),true,0,EMIT);if(i%2==0)awning(D.F,a+.2f,b-.2f,.28f,1.75f,3.5f,2.85f,.26f,i%4?hx(0xe6dfce):sc,AWN);};
 OBJ++;kn_govde(F,a0,a1,v0,v1,0,H3,tas,tm,[&](KDuvar&D,int s){D.ark=false;
  if(s==0){for(int i=0;i<6;i++)dukkan(D,5.9f+i*6.9f,5.9f+i*6.9f+6.4f,i);
   kn_giydirme(D,6.2f,16.8f,K1+.55f,3.78f,2,1.3f,.12f,ana,kr,.12f,h.alt(1),0,.3f);kn_giydirme(D,34.2f,46.4f,K1+.55f,3.78f,2,1.3f,.12f,ana,kr,.12f,h.alt(2),1,.3f);
   Face X{D.F,true};ts_reklam(X,21.7f,6.3f,6.6f,6.f,k?2:0);ts_reklam(X,29.6f,6.3f,6.6f,6.f,k?3:1);}
  else if(s==1){for(int i=0;i<8;i++){f c=D.l*(i+.5f)/8;if(i==5||i==6){if(i==5)ts_reklam(Face{D.F,true},c+D.l/16,6.2f,8.4f,6.2f,k?2:1);}else{kn_pen(D,c-1.6f,6.4f,3.2f,1.3f,p,h(3,i));kn_pen(D,c-1.6f,10.6f,3.2f,1.3f,p,h(4,i));}if(!LOD&&(i==0||i==4||i==7))kn_b(D.F,c+2.3f,c+2.48f,-.18f,0,.2f,H-.6f,ko,LINE,KO|KL|KR);if(i==1||i==5)ts_kapi(D,c-.9f,1.8f,2.3f,ko,kr,6,0,ko,LINE,.2f);else if(i==3)kn_garaj(D,c-1.5f,3.f,3.2f,hx(0x8f949a),2);}}
  else if(s==3){ // sağ: otopark ağzı üst katta, mal kabul kapıları arkada
   f o0=19.2f,o1=23.8f;D.del(o0,o1,K1,K1+3.3f);D.pano(o0,o1,K1,K1+3.3f,LOD?0:.8f,hx(0x4a444a),PLAIN);if(LOD==2)D.pano(o0,o1,K1,K1+3.3f,-.12f,hx(0x4a444a),PLAIN);else{kn_b(D.F,o0-.3f,o1+.3f,-.5f,0,K1+3.3f,K1+3.95f,DK_MAVI,LINE,KYUZ|KT);Face X=mkFace(D.F.p(0,-.5f),D.F.U,D.F.V*-1);ts_yaz(dk_dz(X,(o0+o1)/2,K1+3.42f,.03f),"PARKING",.4f,DK_KREM,true,0,EMIT);if(!LOD){for(int q=0;q<2;q++){f x=q?o1:o0;quad(D.P(x,0,K1),D.P(x,.8f,K1),D.P(x,.8f,K1+3.3f),D.P(x,0,K1+3.3f),D.F.u3()*(q?-1:1),dik,LINE);}for(int q=0;q<3;q++)D.pano(o0+.5f+q*1.4f,o0+1.3f+q*1.4f,K1+2.6f,K1+2.75f,.77f,DK_ISIK,EMIT);}}
   ts_dok(D,28.3f,1,ana,1);ts_dok(D,33.4f,2,ana,0);for(int i=0;i<3;i++)kn_pen(D,2.f+i*5.6f,10.4f,3.6f,1.5f,p,h(5,i));Face X{D.F,true};ts_reklam(X,30.8f,7.0f,8.f,5.6f,k?0:2);}
  if(LOD<2&&s!=2){D.serit(K1-.32f,K1,kr);D.serit(H3-.5f,H3-.05f,ana);if(s==1||s==3)D.serit(0,.7f,hx(0x9a8f84));}if(s!=2)ts_dikis(D,K1+.05f,H3-.55f,dik,2.3f);if(!LOD&&s!=2)D.serit(9.35f,9.45f,dik);},0,0,11);
 OBJ++;kn_govde(F,s0,a0,vs,v1,0,H,tas,tm,[&](KDuvar&D,int s){D.ark=false;
  if(s==2){for(int i=0;i<3;i++)dukkan(D,.6f+i*6.9f,.6f+i*6.9f+6.4f,6+i);kn_giydirme(D,8.6f,20.4f,K1+.55f,4.f,3,1.35f,.12f,ana,kr,.12f,h.alt(3),2,.3f);Face X{D.F,true};ts_reklam(X,4.3f,6.6f,5.6f,9.6f,k?1:3);}
  else if(s==1){kn_pen(D,1.6f,6.4f,4.4f,1.3f,p,h(6));kn_pen(D,1.6f,10.6f,4.4f,1.3f,p,h(7));kn_pen(D,1.6f,14.6f,4.4f,1.3f,p,h(8));}
  if(LOD<2&&s!=0){D.serit(K1-.32f,K1,kr);D.serit(H-.5f,H-.05f,ana);}if(s!=0)ts_dikis(D,K1+.05f,H-.55f,dik,2.3f);},0,0,6);
 // ------------ dördüncü kat: terasın gerisinde cam cephe
 OBJ++;kn_govde(F,a0,a1,vt,v1,H3,H,tas,tm,[&](KDuvar&D,int s){D.ark=false;if(s==0)kn_giydirme(D,10.f,D.l-.5f,H3+.15f,3.7f,1,1.45f,.05f,ana,ko,.08f,h.alt(4),3,.75f);else if(s==1)for(int i=0;i<8;i++)kn_pen(D,D.l*(i+.5f)/8-1.6f,15.2f,3.2f,1.3f,p,h(9,i));else if(s==3)for(int i=0;i<4;i++)kn_pen(D,2.f+i*6.2f,15.2f,3.6f,1.3f,p,h(10,i));if(LOD<2&&s!=2)D.serit(H-.5f,H-.05f,ana);if(s==1||s==3)ts_dikis(D,H3+.05f,H-.55f,dik,2.3f);},0,0,11);
 // çatılar (L biçimli: iki düz parça, ortak harpuşta)
 OBJ++;{f y=H-RP;kn_yer(F,s0+.3f,a1-.3f,vt+.3f,v1-.3f,LOD==2?H:y,OZ_CATI,FLAT);kn_yer(F,s0+.3f,a0,vs+.3f,vt+.3f,LOD==2?H:y,OZ_CATI,FLAT);
  struct S{P2 a,b;P2 in;};const S q[]={{{s0,vs},{a0,vs},{0,1}},{{a0,vt},{a1,vt},{0,1}},{{a1,vt},{a1,v1},{-1,0}},{{s0,v1},{a1,v1},{0,-1}},{{s0,vs},{s0,v1},{1,0}}};if(LOD<2)for(auto&e:q){P2 A=e.a,B=e.b,i=e.in*.3f;V3 n=F.u3()*e.in.x+F.v3()*e.in.z;quad(F.P(A.x,A.z,H+.1f),F.P(B.x,B.z,H+.1f),F.P(B.x+i.x,B.z+i.z,H+.1f),F.P(A.x+i.x,A.z+i.z,H+.1f),UP,kr,LINE);quad(F.P(A.x+i.x,A.z+i.z,y),F.P(B.x+i.x,B.z+i.z,y),F.P(B.x+i.x,B.z+i.z,H+.1f),F.P(A.x+i.x,A.z+i.z,H+.1f),n,tas*.95f,PLAIN);P2 o=e.in*-.06f;quad(F.P(A.x+o.x,A.z+o.z,H-.05f),F.P(B.x+o.x,B.z+o.z,H-.05f),F.P(B.x+o.x,B.z+o.z,H+.1f),F.P(A.x+o.x,A.z+o.z,H+.1f),n*-1,kr,LINE);}
  // büyük ışıklık: beşik camlı
  f g0=26.f,g1=50.f,m=30.f,g=3.6f,gy=y+.9f,gt=y+3.2f;kn_b(F,g0,g1,m-g,m+g,y,gy,kr,LINE,KDIK);for(int s=0;s<2;s++){f z=s?m+g:m-g;int n=LOD==0?12:LOD==1?4:1;for(int i=0;i<n;i++){f u=g0+(g1-g0)*i/n,u2=g0+(g1-g0)*(i+1)/n;quad(F.P(u,z,gy),F.P(u2,z,gy),F.P(u2,m,gt),F.P(u,m,gt),UP+F.v3()*(s?1:-1),mix(cam,hx(0xb9d2d8),(i&1)?.45f:.25f),GLASS);if(!LOD&&i)kn_cb(F.P(u,z,gy+.05f),F.P(u,m,gt+.05f),.06f,kr);}}for(int s=0;s<2;s++)kn_u(F.P(s?g1:g0,m-g,gy),F.P(s?g1:g0,m+g,gy),F.P(s?g1:g0,m,gt),F.u3()*(s?1:-1),cam,GLASS);if(LOD<2)kn_b(F,g0-.1f,g1+.1f,m-.12f,m+.12f,gt-.08f,gt+.12f,kr,LINE,KHEP);
  anit_gunes(F,27.f,55.f,35.6f,43.6f,y);for(int i=0;i<3;i++)anit_fan(F,11.6f+i*4.6f,37.f,y,3.8f,2.f,1.7f);anit_fan(F,4.f,38.f,y,4.2f,2.2f,1.8f);kn_b(F,14.f,19.5f,28.f,33.f,y,y+3.1f,tas*.96f,PLAIN,KDIK|KU,OZ_CATI,FLAT);if(LOD<2){kn_b(F,20.4f,21.4f,27.f,36.4f,y+.3f,y+1.1f,hx(0xb9b7ba),LINE,KHEP);dk_mantar(F,53.f,24.f,y);dk_mantar(F,23.f,24.f,y);dk_baca(F,4.4f,30.f,y+.12f,2.2f);kn_canak(F,16.f,29.f,y+3.6f);}}
 // ------------ teras: yemek katı
 OBJ++;{f y=H3-.02f;kn_yer(F,a0+.2f,a1-.2f,v0+.25f,vt,y+.03f,LOD==2?mix(DK_AHS,kr,.35f):hx(0xb98f66),WOOD);kn_b(F,a0+4.6f,a1,v0,v0+.24f,H3,H3+.24f,kr,LINE,KDIK|KU);kn_b(F,a1-.24f,a1,v0+.24f,vt,H3,H3+.24f,kr,LINE,KDIK|KU);
  if(LOD<2){V3 g=hx(0xb5cfd4);auto cm=[&](f u,f v,f u2,f v2,V3 n){int m=LOD?1:max(1,(int)(max(fabsf(u2-u),fabsf(v2-v))/2.9f));for(int i=0;i<m;i++){f a=(i+.03f)/m,b=(i+.97f)/m;V3 A=F.P(u+(u2-u)*a,v+(v2-v)*a,H3+.24f),B=F.P(u+(u2-u)*b,v+(v2-v)*b,H3+.24f);oz_levha(A,B,B+UP*.95f,A+UP*.95f,n,g,GLASS);}kn_cb(F.P(u,v,H3+1.23f),F.P(u2,v2,H3+1.23f),.04f,ko);};cm(a0+5.2f,v0+.12f,a1-.1f,v0+.12f,F.v3());cm(a1-.12f,v0+.3f,a1-.12f,vt-.1f,F.u3());}
  static const f mu[]={23.5f,28.5f,33.5f,38.5f,43.5f,48.5f};for(int i=0;i<6;i++){f v=i&1?14.8f:11.4f;dk_masa(F,mu[i],v,y+.04f,i%3==2?2:4,DK_AHS,i&1?ana:ko);dk_semsiye(F,mu[i],v,y+.04f,1.65f,i&1?hx(0xefe4cb):ana,i&1?ana:hx(0xefe4cb));}
  if(LOD<2){for(int i=0;i<4;i++){f u=26.f+i*7.6f;kn_b(F,u-1.3f,u+1.3f,9.1f,9.7f,y+.03f,y+.6f,ko,LINE,KDIK|KU);if(LOD==1)kn_b(F,u-1.2f,u+1.2f,9.15f,9.65f,y+.6f,y+1.05f,GRN[i%3],LEAF,KDIK|KU);else for(int j=0;j<3;j++)frus(F,u-1.2f+j*.8f,u-.45f+j*.8f,9.15f,9.65f,y+.6f,u-1.1f+j*.8f,u-.55f+j*.8f,9.25f,9.55f,y+1.05f+(j&1)*.2f,GRN[(i+j)%4],LEAF,j==1?hx(0xd98a7a):GRN[(i+j)%4]*1.08f,LEAF);}
   // gölgelik altında mutfak tezgâhları
   dk_pergola(Fr{F.p(0,0),F.U,F.V},a1-6.6f,a1-1.f,11.2f,17.6f,H3+3.f,DK_AHS,1);}
  }
 // ------------ köşe atriyumu: silindir (k0) ya da çok yüzlü (k1), kat kat cam
 OBJ++;{int n=LOD==0?(k?12:24):LOD==1?12:(k?8:10);auto P=[&](f a,f r,f y){return F.P(cu+cosf(a)*r,cv+sinf(a)*r,y);};f fz=k?.2618f:0;const int nk=5;f yk[nk+1]={0,4.6f,9.3f,13.9f,18.5f,TH-1.7f};
  for(int i=0;i<n;i++){f a=fz+i*6.28318f/n,b=fz+(i+1)*6.28318f/n,m=(a+b)/2;V3 o=F.u3()*cosf(m)+F.v3()*sinf(m);f dg=fmodf(m*57.29578f+720.f,360.f);bool gizli=dg>318||dg<132;
   for(int j=0;j<nk;j++){if(gizli&&yk[j+1]<H3+1)continue;if(LOD==2&&j%2==1&&j<4)continue;f y0=yk[j],y1=LOD==2&&j<4?yk[min(nk,j+2)]:yk[j+1];f e=j?.75f:.0f;if(LOD==2){quad(P(a,cr,y0),P(b,cr,y0),P(b,cr,y1),P(a,cr,y1),o,mix(cam,kr,.2f),GLASS);continue;}
    if(e>0)quad(P(a,cr,y0),P(b,cr,y0),P(b,cr,y0+e),P(a,cr,y0+e),o,j==1||k?ana:kr,LINE);f r=h(70+j,LOD?i*2:i);V3 c=j==0?hx(0xe6bf82):r<.2f?hx(0xe2b873):mix(cam,KN_CAM[(int)(kn_kes(r*9)*4.99f)],.35f);quad(P(a,cr,y0+e),P(b,cr,y0+e),P(b,cr,y1),P(a,cr,y1),o,c,j==0||r<.2f?EMIT:GLASS);}
   if(LOD==0){f ya=gizli?H3:.0f;V3 s=cross(UP,F.u3()*cosf(a)+F.v3()*sinf(a))*.07f,dd=(F.u3()*cosf(a)+F.v3()*sinf(a));V3 q=P(a,cr-.02f,ya),z=q+dd*(k?.45f:.22f),t=UP*(TH-1.7f-ya);quad(z-s,z+s,z+s+t,z-s+t,dd,kr,LINE);quad(q-s,z-s,z-s+t,q-s+t,s*-1,kr*.95f,LINE);quad(q+s,z+s,z+s+t,q+s+t,s,kr*.95f,LINE);}
   // taç bandı ve çatı
   quad(P(a,cr+.35f,TH-1.7f),P(b,cr+.35f,TH-1.7f),P(b,cr+.35f,TH),P(a,cr+.35f,TH),o,ana,LINE);if(LOD<2)quad(P(a,cr+.35f,TH-1.7f),P(b,cr+.35f,TH-1.7f),P(b,cr-.05f,TH-1.7f),P(a,cr-.05f,TH-1.7f),UP*-1,ana*.7f,LINE);
   if(LOD<2){quad(P(a,cr+.37f,TH-1.5f),P(b,cr+.37f,TH-1.5f),P(b,cr+.37f,TH-1.4f),P(a,cr+.37f,TH-1.4f),o,alt,EMIT);quad(P(a,cr+.35f,TH),P(b,cr+.35f,TH),P(b,cr-.05f,TH),P(a,cr-.05f,TH),UP,kr,LINE);}
   // kubbe: cam dilimler (k0) / piramit cam külah (k1)
   if(k)kn_u(P(a,cr-.05f,TH-.02f),P(b,cr-.05f,TH-.02f),F.P(cu,cv,TH+5.2f),o+UP,mix(cam,hx(0xb9d2d8),i&1?.45f:.2f),GLASS);else{f r1=6.4f,r2=2.6f,h1=2.2f,h2=3.6f;quad(P(a,cr-.05f,TH-.02f),P(b,cr-.05f,TH-.02f),P(b,r1,TH+h1),P(a,r1,TH+h1),o+UP*.6f,mix(cam,hx(0xb9d2d8),i&1?.4f:.2f),GLASS);quad(P(a,r1,TH+h1),P(b,r1,TH+h1),P(b,r2,TH+h2),P(a,r2,TH+h2),o*.5f+UP,mix(cam,hx(0xb9d2d8),i&1?.5f:.3f),GLASS);kn_u(P(a,r2,TH+h2),P(b,r2,TH+h2),F.P(cu,cv,TH+4.f),UP,kr,LINE);if(!LOD&&i%2==0){kn_cb(P(a,cr-.05f,TH+.04f),P(a,r1,TH+h1+.05f),.06f,kr);kn_cb(P(a,r1,TH+h1+.05f),P(a,r2,TH+h2+.05f),.06f,kr);}}}
  if(LOD<2){f y=TH+(k?5.1f:3.95f);kn_sil(F.P(cu,cv,y),2.6f,.09f,.04f,6,alt);}
  // çapraz giriş: portal, döner kapı, saçak, ad levhası
  V3 D1=norm(F.u3()*-1-F.v3());Fr G;G.V=(F.U+F.V)*.70711f;G.U=perp(G.V)*(dot(F.V,perp(F.U))>0?-1.f:1.f);G.o=F.p(cu,cv)-G.V*(cr+.0f);(void)D1;
  kn_b(G,-4.3f,4.3f,-1.6f,1.6f,4.1f,4.65f,ana,LINE,KO|KL|KR|KU|KT);for(int s=0;s<2;s++)kn_b(G,s?3.7f:-4.2f,s?4.2f:-3.7f,-1.2f,1.6f,DKK,4.1f,kr,LINE,KO|KL|KR);if(LOD<2){Face X=mkFace(G.p(0,-1.6f),G.U,G.V*-1);oz_pano(X,-4.1f,4.1f,4.18f,4.26f,.025f,alt,EMIT);kn_b(G,-3.7f,3.7f,-.22f,.3f,DKK,.42f,ko,LINE,KO|KU);
   if(!LOD){kn_sil(G.P(0,-.35f,DKK),2.9f,1.35f,1.35f,12,hx(0xe9c88c),EMIT,true);for(int i=0;i<6;i++){f a=i*1.0472f;V3 q=G.P(cosf(a)*1.4f,-.35f+sinf(a)*1.4f,DKK);kn_cb(q,q+UP*2.9f,.05f,ko);}kn_sil(G.P(0,-.35f,DKK+2.9f),.35f,1.5f,1.5f,12,ko,PLAIN,false);for(int s=0;s<2;s++)for(int j=0;j<2;j++)kn_b(G,(s?2.0f:-3.4f)+j*.72f,(s?2.65f:-2.75f)+j*.72f,-.26f,-.22f,.5f,3.f,hx(0xf3d9a4),EMIT,KO);}}
  Fr S=G;S.o=G.p(0,-.45f);kn_b(S,-5.2f,5.2f,-.3f,.3f,TH+.12f,TH+2.5f,k?alt:ana,LINE,KHEP|KT);if(!LOD)for(int s=0;s<2;s++)for(int z=0;z<2;z++)kn_b(S,s?3.9f:-4.1f,s?4.1f:-3.9f,.3f,1.3f,TH+.1f,TH+.3f+z*.0f,ko,LINE,z?0:KDIK|KU);ts_yaz(dk_dz(mkFace(S.p(0,-.3f),S.U,S.V*-1),0,TH+.62f,.04f),k?"NAR ARCADE":"LUNA MALL",1.35f,k?ana*.8f:hx(0xf8efd6),true,0,EMIT);}
 // cephe üstünde ad: teras gerisindeki dördüncü katın damında
 OBJ++;kn_b(F,33.f,47.f,vt+.1f,vt+.32f,H+.12f,H+2.2f,k?alt:ana,LINE,KHEP);ts_yaz(dk_dz(mkFace(F.p(40.f,vt+.1f),F.U,F.V*-1),0,H+.5f,.04f),k?"NAR ARCADE":"LUNA MALL",1.2f,k?ana*.8f:hx(0xf8efd6),true,0,EMIT);
 // ------------ otopark rampası (yola dik, birinci kata çıkar) ve altı
 OBJ++;{f u0=58.2f,u1=62.6f,r0=4.f,r1=27.f;V3 bt=hx(0xb9b2a8);auto y=[&](f v){return DKY+.03f+(K1-DKY-.03f)*clampf((v-r0)/(r1-r0),0,1);};int n=LOD==0?2:1;(void)n;quad(F.P(u0,r0,y(r0)),F.P(u1,r0,y(r0)),F.P(u1,r1,K1),F.P(u0,r1,K1),UP,hx(0x77737a),ASFALT);kn_yer(F,u0,u1,r1,32.9f,K1,hx(0x77737a),ASFALT);
  // dış duvar + korkuluk
  kn_u(F.P(u1,r0,0),F.P(u1,r1,0),F.P(u1,r1,K1),F.u3(),bt,PLAIN);kn_u(F.P(u1,r0,0),F.P(u1,r1,K1),F.P(u1,r0,y(r0)),F.u3(),bt,PLAIN);kn_b(F,u0,u1,r1,32.9f,0,K1-.02f,bt,PLAIN,KR|KA);
  {V3 A=F.P(u1,r0,y(r0)),B=F.P(u1,r1,K1),C=F.P(u1,32.9f,K1),up=UP*.95f,in=F.u3()*-.25f;V3 q[3]={A,B,C};for(int i=0;i<2;i++){quad(q[i],q[i+1],q[i+1]+up,q[i]+up,F.u3(),i?bt:bt,PLAIN);if(LOD<2){quad(q[i]+in,q[i+1]+in,q[i+1]+in+up,q[i]+in+up,F.u3()*-1,bt*.92f,PLAIN);quad(q[i]+up,q[i+1]+up,q[i+1]+up+in,q[i]+up+in,UP,ana,LINE);}}kn_b(F,u0,u1,32.65f,32.9f,K1,K1+.95f,bt,PLAIN,KO|KA|KU,ana,LINE);if(LOD<2)quad(A,A+in,A+in+up,A+up,F.v3()*-1,bt,PLAIN);}
  if(!LOD)for(int i=0;i<9;i++){f v=r0+1.6f+i*2.4f;V3 a=F.P(u0+.5f,v,y(v)+.04f),b=F.P(u1-.7f,v,y(v)+.04f),e=F.v3()*.35f+UP*(.35f*(K1/(r1-r0)));quad(a,b,b+e,a+e,UP,i<8?hx(0x8b878d):TS_SARI,LINE);}
  // giriş: yükseklik çubuğu, bilet makinesi, bariyer, P totemi
  if(LOD<2){OBJ++;for(int s=0;s<2;s++)dk_dir(F,s?u1+.1f:u0+.15f,3.2f,0,3.4f,.1f,ko);kn_b(F,u0,u1+.25f,3.05f,3.35f,3.f,3.75f,DK_MAVI,LINE,KHEP|KT);ts_yaz(dk_dz(mkFace(F.p((u0+u1)/2,3.05f),F.U,F.V*-1),0,3.17f,.03f),"PARKING",.4f,DK_KREM,true,0,EMIT);kn_b(F,u1-.6f,u1-.2f,2.f,2.5f,DKY,1.35f,TS_SARI,LINE,KHEP);}
  kn_b(F,63.6f,64.4f,1.2f,1.5f,0,5.6f,DK_MAVI,LINE,KHEP);if(!LOD)for(int s=0;s<2;s++)dk_ikon(dk_dz(mkFace(F.p(64.f,s?1.5f:1.2f),F.U,F.V*(s?1:-1)),0,4.8f,.03f),1.1f,DKI_P);}
 // ------------ mal kabul avlusu
 {Fr G=kn_yuz(F,a0,a1,v0,v1,3);for(int i=0;i<2;i++)ts_dokcizgi(G,28.3f+i*5.1f,9.6f);ts_kamyon(F,a1+.8f+4.3f,v0+28.3f,0);OBJ++;dk_copluk(F,59.f,64.6f,44.8f,47.4f,0,TS_KOMUR);for(int i=0;i<2;i++)ts_palet(F,66.4f+i*1.6f,45.6f,DKY+.03f,1,i?hx(0xc9a26a):hx(0xb98f6a),1.2f);ts_palet(F,69.8f,45.6f,DKY+.03f,4,TS_PALET,0);if(LOD<2)oz_cit(F,w-.25f,27.5f,w-.25f,d-.3f,2.f,0,ko,6.f);}
 // ------------ meydancık: ağaçlar, banklar, bisikletlik, saksı, bayrak, baba, büfe masaları
 for(int i=0;i<5;i++)ts_agacKare(F,21.f+i*8.4f,2.4f,5.f+(i%3)*.4f,i+k,DKK);if(LOD<2){for(int i=0;i<4;i++){Fr G{F.p(25.2f+i*8.4f,2.f),F.U*-1,F.V*-1};sk_bank(G,k);}sk_bisikletlik(Fr{F.p(55.2f,1.9f),F.U,F.V},0);dk_kova(F,17.8f,1.6f,ko);dk_kova(F,56.6f,4.6f,ko);for(int i=0;i<3;i++)ts_fener(F,25.2f+i*12.8f,3.9f,DKK);}
 for(int i=0;i<3;i++)ts_bayrak(F,11.4f+i*2.f,1.6f,9.4f,i==1?kr:ana,i==1?ana:alt,DKK-.1f,1.7f);ts_tarh(F,2.f,7.6f,1.4f,3.f,DKK-.05f,hx(0xd9705a),TS_TAS,1);if(!LOD)for(int i=0;i<6;i++){f u=3.f+i*9.6f;kn_sil(F.P(u,.6f,DKK),.95f,.1f,.085f,6,ko);}
 ts_buda(bi,.09f,1.6f);}
// ------------------------------------------------------------------ uret.cpp > OZ satırları (ad, en, derinlik, çeşit, üretici, say, ara, sok). say / ara / sok öneridir.
// {"eczane",16,14,3,ts_eczane,8,300,3},{"eczane_sira",8,12,2,ts_eczane_sira,6,260,1},{"banka",18,15,2,ts_banka,6,360,3},{"atm",1.6f,1.2f,3,ts_atm,0,0,0},
// {"itfaiye2",48,38,2,ts_itfaiye,3,700,10},{"gidafab",90,62,2,ts_gidafab,2,800,24},{"modernfab",100,66,2,ts_modernfab,2,800,28},{"tuglafab",84,58,2,ts_tuglafab,2,800,22},{"atolye",44,34,2,ts_atolye,4,400,8},
// {"sehiravm",72,48,2,ts_sehiravm,1,0,18},{"meydan_cesme",46,40,1,ts_meydan_cesme,1,0,10},{"meydan_saat",44,38,1,ts_meydan_saat,1,0,10},{"meydan_pazar",48,40,1,ts_meydan_pazar,1,0,10},
// Merkezdeki 50 x 50 meydan için: ts_meydan_cesme(F,50,50,0) (ya da _saat / _pazar); köşe yarıçapı TS_MR.
