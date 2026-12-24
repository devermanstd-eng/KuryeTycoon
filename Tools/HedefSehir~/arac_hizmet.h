// arac_hizmet.h: kıta Avrupası taksileri, uygulama ("çağırmalı") araçları ve polis (u423). arac.h, tablodan hemen önce içerir.
// Biçimler ÖZGÜN: yalnız sınıf ölçüleri gerçek; amblem, marka adı, gerçek ızgara ya da far kopyası yok. Uygulama etiketi kurgusal bir im.
// Boya (şerit, yazı, etiket) ayrı kabuk değildir: ar_kapla / ar_yazi sacın kendi eğrisini (ar_en) izler.
#pragma once
static const char*anit_harf(char c);/*anit.h*/static f anit_yaziEn(const char*t,f h);
// Işıklı tabela rengi: gece kendiliğinden yanar (AracKiri.ParcaTuru 4, HedefToon.shader). Başka yüzeyde kullanma.
static const V3 AR_TABELA=hx(0xffe6a0),AR_ETIKET=hx(0x8fe6d2),HZ_LACI=hx(0x23417c),HZ_REF=hx(0xd6dc5a),HZ_KOYU=hx(0x26303f);
// yan yüze boya: alt kenar [a0,b0], üst kenar [a1,b1]; sacla aynı kesitlerde bölünür
static void ar_kapla(const Fr&F,const ArG&g,int s,f a0,f b0,f a1,f b1,f y0,f y1,V3 c,f of=0){if(of<=0)of=LOD==2?.040f:LOD?.024f:.011f;f h=y1-y0,L=max(b0-a0,b1-a1);if(L<=0)return;int nu=LOD==2?(L>1.6f?2:1):max(1,(int)ceilf(L/(LOD?.45f:.21f))),ny=LOD?1:max(1,(int)ceilf(h/.075f));
 auto P=[&](int i,int j){f t=j/(f)ny,a=a0+(a1-a0)*t,b=b0+(b1-b0)*t,u=a+(b-a)*i/nu,y=y0+h*t;return F.P(u,s*(ar_en(g,u,y)+of),y);};for(int i=0;i<nu;i++)for(int j=0;j<ny;j++)ar_d(P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1),F.v3()*s,c,LINE);}
// yazı: P(x sağa, y yukarı) yüzeydeki nokta; x ortadan
template<class Pf>static void ar_yazi(Pf P,V3 n,const char*t,f h,V3 c,f kal=.085f){if(LOD)return;const f ek=h*max(0.f,kal*2-.13f);/*kalın yazıda harf arası açılır*/f x=-(anit_yaziEn(t,h)+ek*(strlen(t)-1))/2,e=h*kal;for(;*t;t++){bool dar=*t=='I'||*t=='1';f gx=h*.27f,sx=dar?e-gx:0;for(const char*p=anit_harf(*t);*p;){f a=p[0]-'0',b=p[1]-'0',a2=p[2]-'0',b2=p[3]-'0';p+=4;if(*p==' ')p++;
   f ax=x+sx+a*gx,ay=b*h*.25f,bx=x+sx+a2*gx,by=b2*h*.25f,l=max(hypotf(bx-ax,by-ay),1e-4f),dx=(bx-ax)/l*e,dy=(by-ay)/l*e;ax-=dx;ay-=dy;bx+=dx;by+=dy;int m=l>h*.6f?2:1;for(int i=0;i<m;i++){f u=i/(f)m,w=(i+1.f)/m;f x0=ax+(bx-ax)*u,y0=ay+(by-ay)*u,x1=ax+(bx-ax)*w,y1=ay+(by-ay)*w;ar_d(P(x0+dy,y0-dx),P(x1+dy,y1-dx),P(x1-dy,y1+dx),P(x0-dy,y0+dx),n,c,LINE);}}x+=h*(dar?.34f:*t==' '?.4f:.74f)+ek;}}
static f hz_yon(V3 n,V3 e){return dot(cross(n,UP),e)>0?1:-1;}/*n'e karşıdan bakanın sağı e yönünde mi*/
static void hz_yanYazi(const Fr&F,const ArG&g,int s,f uc,f y,f h,const char*t,V3 c,f kal=.085f){f z=hz_yon(F.v3()*s,F.u3());ar_yazi([&](f x,f q){f u=uc+x*z;return F.P(u,s*(ar_en(g,u,y+q)+.020f),y+q);},F.v3()*s,t,h,c,kal);}
// kaput yüzü (ar_kabuk'un üst yüzeyiyle aynı bombe)
static V3 hz_kaput(const Fr&F,const ArG&g,f u,f v,f of){const ArKat&a=g.kat.back();f ko=ar_ko(g.ko,a.on),t=clampf((g.k-a.on-u)/ko,0,1),q=min(1.f,fabsf(v)/(a.v*g.w*ar_gn(g,(int)g.kat.size()-1,u)));f b=q<.6f?1-.25f*q/.6f:.75f*(1-q)/.4f;return F.P(u,v,ar_yy(a.y,u)+g.bombe*t*(LOD?1-q:b)+of);}
// ön (z 0) ve arka (z 1) camda nokta: x -1..1, t 0 alt .. 1 üst
static V3 hz_cam(const Fr&F,const ArKb&c,int z,f x,f t,f kay){f um=(c.uF+c.uR)*.5f+.15f,hl=(c.uF-c.uR)*.5f+.15f,u0=(z?c.uC:c.uA)+c.yay*(1-x*x)*(z?-c.enAzArka:1),u1=(z?c.uR:c.uF)+c.yay*.55f*(1-x*x)*(z?-1:1);f r=(z?c.uR:c.uF)-um;V3 a=F.P(u0,c.vb*.945f*x,ar_yy(c.bel,z?c.uC:c.uA)-.015f),b=F.P(u1,c.vr*.945f*x,c.H-c.sag*r*r/(hl*hl)-.06f*powf(fabsf(x),6));return a*(1-t)+b*t+(F.u3()*(z?-.62f:.62f)+UP*.78f)*kay;}
static void hz_camKare(const Fr&F,const ArKb&c,int z,f x0,f x1,f t0,f t1,f kay,V3 r){ar_d(hz_cam(F,c,z,x0,t0,kay),hz_cam(F,c,z,x1,t0,kay),hz_cam(F,c,z,x1,t1,kay),hz_cam(F,c,z,x0,t1,kay),F.u3()*(z?-1.f:1.f)+UP*.5f,r,LINE);}
static f hz_tavan(const ArKb&c,f u){f t=(u-(c.uF+c.uR)*.5f-.15f)/((c.uF-c.uR)*.5f+.15f);return c.H-c.sag*t*t;}
/*en uzak düzeyde tabela ve çubuk: box() küçük parçayı atar, bu atmaz*/static void hz_kutu(const Fr&F,f u0,f u1,f w,f y0,f y1,V3 c){ar_d(F.P(u0,-w,y1),F.P(u1,-w,y1),F.P(u1,w,y1),F.P(u0,w,y1),UP,c,LINE);for(int s=-1;s<2;s+=2){ar_yan(F,s,u0,u1,y0,y1,w,c,LINE);ar_uc(F,s,s>0?u1:u0,-w,w,y0,y1,c,LINE);}}
static void ar_hizmet(const Fr&F,ArO&o,int k,int marka,int kusak,int no,int govde,V3 boya){o.boya=boya;o.anten=false;ar_markali(F,o,k,marka,kusak,no,govde);}
// ---------------------------------------------------------------- taksi: ışıklı tavan tabelası, ince damalı ya da düz şerit, kapıda ruhsat etiketi
static void hz_taksi(const ArEk&e,int k,int no,V3 boya){const Fr&F=e.F;const ArG&g=e.g;const ArKb&b=*e.b;bool koyu=dot(boya,V3{.3f,.59f,.11f})<.35f;V3 yz=koyu?hx(0xf0cf52):HZ_KOYU;f ar=g.r+g.Ra,y=max(ar+.045f,ar_yy(g.kat.back().y,0)-(LOD==2?.30f:.285f)),a=g.tk[1]+.02f,c=g.tk[0]-.02f;
 for(int s=-1;s<2;s+=2){if(k&1)ar_kapla(F,g,s,a-.30f,c+.30f,a-.24f,c+.24f,y+.012f,y+.062f,yz);
  else if(LOD)ar_kapla(F,g,s,a,c,a,c,y,y+.075f,mix(boya,yz,.5f));else{const f q=.0375f;int n=(int)((c-a)/q);for(int j=0;j<2;j++)for(int i=j;i<n;i+=2)ar_kapla(F,g,s,a+i*q,a+(i+1)*q,a+i*q,a+(i+1)*q,y+j*q,y+(j+1)*q,yz);}
  if(LOD)continue;/*ön kapıda TAXI, arka kapıda ruhsat numarası*/f kp=g.k-e.o.kapi[1],on=kp+.52f,ak=kp-.50f;hz_yanYazi(F,g,s,on,y-.235f,.135f,"TAXI",yz,.10f);ar_kapla(F,g,s,ak-.215f,ak+.215f,ak-.215f,ak+.215f,y-.240f,y-.070f,HZ_KOYU,.011f);ar_kapla(F,g,s,ak-.20f,ak+.20f,ak-.20f,ak+.20f,y-.225f,y-.085f,AR_BEYAZ,.016f);char t[8];snprintf(t,8,"T %03d",(no*137+k*211)%899+101);hz_yanYazi(F,g,s,ak,y-.195f,.08f,t,HZ_KOYU,.09f);}
 // tavan tabelası
 f u=b.uF-.42f,h=hz_tavan(b,u)-.012f;if(LOD==2){hz_kutu(F,u-.13f,u+.13f,.28f,h,h+.20f,AR_TABELA);return;}size_t i0=T.size();if(!LOD)box(F,u-.075f,u+.075f,-.23f,.23f,h,h+.045f,AR_SIYAH,LINE);f y0=h+(LOD?0:.04f),y1=h+.175f;frus(F,u-.085f,u+.085f,-.25f,.25f,y0,u-.045f,u+.045f,-.225f,.225f,y1,AR_TABELA,LINE,AR_TABELA,LINE);(void)i0;
 if(!LOD)for(int z=-1;z<2;z+=2){V3 n=F.u3()*z;f q=hz_yon(n,F.v3());ar_yazi([&](f x,f d){f t=(d+.020f)/(y1-y0);return F.P(u+z*(.085f-.040f*t+.006f),x*q,y0+.020f+d);},n,"TAXI",.092f,HZ_KOYU,.10f);}
 // ön cam altında küçük ruhsat kartı
 if(!LOD){f s=ar_kal(F);hz_camKare(F,b,0,min(s*.60f,s*.74f),max(s*.60f,s*.74f),.13f,.24f,.018f,AR_BEYAZ);}}
static const V3 HZ_KREM=hx(0xe3d5ae),HZ_SARI=hx(0xe6b93a);
static V3 hz_taksiBoya(int k,int kay){static const V3 r[]={HZ_KREM,AB_INCI,HZ_SARI,AB_SIYAH};return r[(k+kay)&3];}
static void arac_taksi(const Fr&F,int k){V3 c=hz_taksiBoya(k,0);ArO o{4.86f,1.86f,1.46f,2.90f,.86f,.35f,.80f,.93f,1.0f,1.04f,1.48f,2.28f,3.44f,4.38f,AR_FS,{1.56f,2.66f,3.62f},0};o.bombe=.06f;o.sag=.07f;o.daral=.025f;o.ek=[=](const ArEk&e){hz_taksi(e,k,1,c);};ar_hizmet(F,o,k,5,2,41,0,c);}
static void arac_taksi_station(const Fr&F,int k){V3 c=hz_taksiBoya(k,1);ArO o{4.88f,1.85f,1.49f,2.88f,.87f,.345f,.81f,.94f,1.02f,1.01f,1.40f,2.18f,4.20f,4.70f,AR_SW,{1.50f,2.60f,3.54f},AR_RAY|AR_SPOYLER,.06f,.12f,.75f};o.bombe=.05f;o.daral=.025f;o.ek=[=](const ArEk&e){hz_taksi(e,k,2,c);};ar_hizmet(F,o,k,1,2,43,0,c);}
static void arac_taksi_hibrit(const Fr&F,int k){V3 c=hz_taksiBoya(k,2);ArO o{4.46f,1.79f,1.57f,2.70f,.88f,.325f,.82f,.98f,1.06f,1.06f,1.08f,1.90f,3.62f,4.28f,AR_5K,{1.30f,2.36f,3.26f},AR_SPOYLER,.08f,.14f,.75f};o.daral=.03f;o.ek=[=](const ArEk&e){hz_taksi(e,k,3,c);};ar_hizmet(F,o,k,8,1,45,1,c);}
static void arac_taksi_minivan(const Fr&F,int k){V3 c=hz_taksiBoya(k,k==2?1:0);ArO o{4.76f,1.86f,1.79f,2.92f,.86f,.35f,.96f,1.09f,1.13f,1.12f,.98f,1.62f,4.18f,4.58f,{{0,.05f,0},{.05f,.13f,1},{.13f,.155f,2},{.155f,.40f,1},{.40f,.43f,2},{.43f,.68f,1},{.68f,.71f,2},{.71f,.94f,1},{.94f,1,0}},{1.30f,2.30f,3.34f},AR_SPOYLER,.06f,.12f,.79f};o.bombe=.05f;o.ek=[=](const ArEk&e){hz_taksi(e,k+(k==2),4,c);};ar_hizmet(F,o,k,9,2,47,1,c);}
// ---------------------------------------------------------------- uygulama aracı: temiz otomobil; ön camda ışıklı küçük im, arka camda kurgusal etiket (iki ok)
static void hz_uygulama(const ArEk&e){if(LOD==2)return;const Fr&F=e.F;const ArKb&b=*e.b;f s=ar_kal(F);
 hz_camKare(F,b,0,min(s*.40f,s*.62f),max(s*.40f,s*.62f),.08f,.25f,.026f,AR_ETIKET);hz_camKare(F,b,1,min(s*.42f,s*.66f),max(s*.42f,s*.66f),.12f,.44f,.024f,hx(0x2f8f84));if(LOD)return;
 for(int z=0;z<2;z++){f x0=s*(z?.46f:.43f),x1=s*(z?.62f:.59f),t0=z?.17f:.10f,t1=z?.39f:.23f,kay=z?.034f:.036f,tm=(t0+t1)/2;V3 r=z?AR_BEYAZ:HZ_KOYU,h=F.u3()*(z?-1.f:1.f)+UP*.5f;for(int i=0;i<2;i++){f d=(x1-x0)*.42f,a=x0+i*d*1.1f,k=d*.42f;auto P=[&](f x,f t){return hz_cam(F,b,z,x,t,kay);};ar_d(P(a,t0),P(a+k,t0),P(a+d+k*.4f,tm),P(a+d-k*.6f,tm),h,r,LINE);ar_d(P(a+d-k*.6f,tm),P(a+d+k*.4f,tm),P(a+k,t1),P(a,t1),h,r,LINE);}}}
static void arac_uygulama_sedan(const Fr&F,int k){static const V3 r[]={AB_SIYAH,AB_INCI,AB_MATGRI,AB_GUMUS,hx(0x3a4048)};V3 c=r[k%5];ArO o{4.74f,1.84f,1.44f,2.84f,.86f,.34f,.77f,.91f,.98f,1.03f,1.42f,2.22f,3.34f,4.26f,AR_SD,{1.50f,2.58f,3.50f},0};o.bombe=.06f;o.sag=.07f;o.daral=.03f;o.ek=hz_uygulama;ar_hizmet(F,o,k,10,2,49,0,c);}
static void arac_uygulama_elektrikli(const Fr&F,int k){static const V3 r[]={AB_INCI,AB_SIYAH,AB_GRI,hx(0x3a4048)};V3 c=r[k&3];ArO o{4.72f,1.86f,1.45f,2.88f,.85f,.35f,.72f,.90f,1.0f,1.07f,1.06f,1.98f,3.04f,4.38f,AR_FS,{1.44f,2.52f,3.44f},AR_EV|AR_CAMTAVAN};o.bombe=.07f;o.sag=.07f;o.daral=.03f;o.ek=hz_uygulama;ar_hizmet(F,o,k,4,2,51,0,c);}
// ---------------------------------------------------------------- polis: beyaz / gümüş; yanda lacivert kama + reflektif şerit, kaput ve yanda POLICE, tavanda ince mavi çubuk, arkada açılı şeritler
// Çakar: HedefTrafik.LambaCiz ışığı tavan çubuğunun yerine çizer (gövde ortasından HZ_CAKAR ileride, yarı boyu .50, en yüksek nokta çubuğun üstü).
static const f HZ_CAKAR=-.08f;
static void hz_polis(const ArEk&e,V3 boya){const Fr&F=e.F;const ArG&g=e.g;const ArKb&b=*e.b;f ar=g.r+g.Ra,y=ar+.035f,on=g.k-g.ko-.03f,ak=-g.k+g.ka+.03f,a=g.tk[1]+g.Ra+.05f,c=g.tk[0]-g.Ra-.05f,al=ar_yy(g.kat[LOD==2?0:1].y,0)+(LOD==2?.12f:.05f);
 for(int s=-1;s<2;s+=2){ // kapılarda öne açılan kama, üstünde boydan ince lacivert, onun üstünde reflektif çizgi
  ar_kapla(F,g,s,a,c-.34f,a,c-.04f,al,y+.002f,HZ_LACI);ar_kapla(F,g,s,ak,on,ak+.02f,on-.05f,y,y+.070f,HZ_LACI);ar_kapla(F,g,s,ak+.02f,on-.05f,ak+.04f,on-.08f,y+.078f,y+(LOD==2?.125f:.108f),HZ_REF);
  if(LOD)continue;ar_kapla(F,g,s,c-.28f,c-.22f,c-.02f,c+.04f,al,y-.004f,HZ_REF);/*kamanın öndeki eğik kenarı*/
  f kp=g.k-e.o.kapi[1];hz_yanYazi(F,g,s,(a+c-.30f)/2,al+(y-al)*.36f,.215f,"POLICE",AR_BEYAZ,.095f);
  /*kapı aralıkları boyanın üstünde de görünür*/for(f d:e.o.kapi){f u=g.k-d;if(u<a||u>c)continue;ar_kapla(F,g,s,u-.006f,u+.006f,u-.006f,u+.006f,al,y+.108f,HZ_KOYU*.8f,.0165f);}(void)kp;}
 // kaput
 if(!LOD){V3 n=F.u3();f q=hz_yon(n,F.v3()),u=g.k-g.ko-.02f;f h=min(.19f,(u-b.uA-.22f)*.5f),W=.80f;h=min(h,W/(anit_yaziEn("POLICE",1)+.3f));f u0=(u+b.uA+.16f)/2+h/2;ar_yazi([&](f x,f d){return hz_kaput(F,g,u0-d,x*q,.013f);},UP,"POLICE",h,HZ_LACI,.095f);}
 // arka: tamponda ve kapakta dışa inen şeritler, küçük yazı
 if(LOD<2){f y0=e.b1+.068f,y1=y0+.115f,W=.075f;ar_serit(F,e.tam,-1,g.k,g.w,g.ka,{-1,LOD?.028f:.018f,LOD?mix(HZ_REF,HZ_LACI,.4f):HZ_REF,LINE,{{.40f,y0,y1},{1,y0,y1}}});if(!LOD)for(int i=0;i<4;i++){f v=.40f+i*2*W;ar_serit(F,e.tam,-1,g.k,g.w,g.ka,{-1,.030f,HZ_LACI,LINE,{{v,y1,y1},{min(v+W,1.f),y0,y1},{min(v+2*W,1.f),y0,v+2*W>1?y0+.02f:y0}}});}
  if(!LOD){V3 n=F.u3()*-1.f;f q=hz_yon(n,F.v3()),yy=e.o.camAlt>0?e.o.kuyruk-.250f:e.o.kuyruk-.278f;ar_yazi([&](f x,f d){f v=x*q;return ar_yuzP(F,e.tam,-1,g.k,g.w,g.ka,.042f,fabsf(v)/g.w,yy+d,v<0?-1:1);},n,"POLICE",.080f,HZ_LACI,.10f);}}
 // tavan çubuğu: ince, iki ucu mavi, ortası koyu
 f u=HZ_CAKAR,h=hz_tavan(b,u)-.01f,w=.50f;const V3 mv=hx(0x2f6ad0);if(LOD==2){hz_kutu(F,u-.13f,u+.13f,w,h,h+.115f,mv);return;}if(!LOD)for(int s=-1;s<2;s+=2)box(F,u-.05f,u+.05f,s*.40f-.03f,s*.40f+.03f,h-.01f,h+.04f,AR_SIYAH,LINE);f y0=h+(LOD?0:.035f),y1=h+.105f;for(int s=-1;s<2;s+=2)frus(F,u-.11f,u+.11f,s<0?-w:.16f,s<0?-.16f:w,y0,u-.085f,u+.085f,s<0?-w+.03f:.16f,s<0?-.16f:w-.03f,y1,mv,LINE,mv*1.12f,LINE);frus(F,u-.10f,u+.10f,-.16f,.16f,y0,u-.08f,u+.08f,-.16f,.16f,y1-.012f,AR_SIYAH*1.2f,LINE,AR_SIYAH*1.2f,LINE);}
static V3 hz_polisBoya(int k){return k&1?hx(0xc3c7cc):AB_INCI;}
// (a) kompakt sedan: kısa bagaj, sert omuz çizgisi, geniş altıgen ızgara, ince LED
static void arac_polis(const Fr&F,int k){V3 c=hz_polisBoya(k);ArO o{4.50f,1.82f,1.43f,2.64f,.87f,.34f,.78f,.92f,.98f,1.05f,1.34f,2.12f,3.26f,4.12f,AR_SD,{1.42f,2.48f,3.38f},0};o.bombe=.055f;o.sag=.06f;o.daral=.045f;o.vr=.735f;o.ek=[=](const ArEk&e){hz_polis(e,c);};ar_hizmet(F,o,k,11,2,53,0,c);}
// (b) büyük station: uzun gövde, alçak tavan, dik arka, tavan rayı, geniş dik çubuklu ızgara
static void arac_polis_station(const Fr&F,int k){V3 c=hz_polisBoya(k);ArO o{4.90f,1.86f,1.48f,2.84f,.92f,.35f,.82f,.95f,1.01f,1.03f,1.48f,2.26f,4.40f,4.80f,AR_SW,{1.56f,2.66f,3.60f},AR_RAY|AR_SPOYLER,.05f,.12f,.755f};o.bombe=.055f;o.daral=.03f;o.ek=[=](const ArEk&e){hz_polis(e,c);};ar_hizmet(F,o,k,12,2,55,0,c);}
