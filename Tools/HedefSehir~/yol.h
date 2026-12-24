// Yol donatısı: kavşak bulma, şerit çizgileri, oklar, dur çizgisi, sarı kutu, otobüs şeridi, bisiklet yolu, trafik ışıkları, menhol ve yamalar.
// Trafik SAĞDAN akar (u411; core.h SAG). Boyalar tek katman (YY), asfalt ayrıntıları bir alt katmanda (YA2).
static set<int> BISIKLET,BISSEC;/*çizilen; levha.h bisSec'in seçtiği zincirler*/static vector<P2> IS;
static f HSH(int a,int b){uint32_t k=(uint32_t)a*374761393u+(uint32_t)b*668265263u+77u;k=(k^(k>>13))*1274126177u;k^=k>>16;return(k&0xffffff)/16777216.f;}
static const f YA2=.094f,YA3=.0995f/*renkli şerit: yamanın üstünde, boyanın altında*/,YB2=.105f;static const V3 BOYA=hx(0xefe9dc),SARI=hx(0xd9a83e),KIRMIZI_YOL=hx(0x8d4a43),YESIL_YOL=hx(0x567a62);
struct Bacak{int e;bool bas;/*kenarın başı mı*/P2 p;P2 d;/*kavşaktan dışarı*/f t;/*kavşak payı*/f h;/*taşıt yarı eni*/int s;f dur=0;/*dur çizgisinin düğüme uzaklığı*/int faz=0;};struct Kavsak{P2 p;vector<Bacak> b;bool isik=false;};static vector<Kavsak> KV;static vector<array<int,2>> KVE;/*kenar → baş/son kavşak*/
static f yariEn(int s){return(s==1?.4f:s==2?.3f:s==3?.2f:.1f)*M;}
static f kaldirimEn(int s){return(s==1?.1f:s==4?.05f:.2f)*M;}
static void kavsaklar(){KVE.assign(E.size(),{-1,-1});for(size_t i=0;i<E.size();i++)for(int u=0;u<2;u++){Kenar&e=E[i];if(e.s==4&&e.L<1.5f)continue;P2 q=u?e.p.back():e.p[0];int k=-1;for(size_t j=0;j<KV.size();j++)if(len(KV[j].p-q)<1.5f){k=j;break;}if(k<0){k=KV.size();Kavsak z;z.p=q;KV.push_back(z);}P2 d;f t=u?e.t1:e.t0;P2 r=kenarda(e,u?max(0.f,e.L-t-3):min(e.L,t+3),d);(void)r;KV[k].b.push_back({(int)i,!u,q,u?d*-1:d,t,yariEn(e.s),e.s});KVE[i][u]=k;}
 int n=0;for(auto&k:KV){int a=0,c=0;for(auto&b:k.b){a+=b.s==1;c+=b.s<=2;}k.isik=k.b.size()>=3&&(a>=2||(a>=1&&c>=2)||(c>=3&&k.b.size()>=3));n+=k.isik;}fprintf(stderr,"kavşak %zu, ışıklı %d\n",KV.size(),n);}
static void ok(P2 p,P2 d,int yon/*1 düz 2 sol 4 sağ*/,V3 c=BOYA){P2 n=perp(d);auto B=[&](f a,f b){return p+d*a+n*b;};serit(p-d*1.6f,p+d*((yon&1)?.9f:.3f),.17f,YB2,c);auto uc=[&](P2 q,P2 y,f en,f boy){P2 m=perp(y);P2 a=q+m*en,b=q-m*en,t=q+y*boy;tri({a.x,YB2,a.z},{b.x,YB2,b.z},{t.x,YB2,t.z},UP,c,PLAIN);};if(yon&1)uc(B(.9f,0),d,.42f,1.1f);
 for(int s=0;s<2;s++)if(yon&(s?4:2)){f z=s?-1.f:1.f;P2 q=B(yon&1?-.2f:.3f,0);P2 r=q+d*.3f+n*(z*.62f);serit(q+n*(z*.08f),r,.17f,YB2,c);P2 y=nrm(d*.25f+n*z);uc(r,y,.36f,.75f);}}
// kesikli / düz çizgi, kenar eğrisini izler
/*renkli şeridin ucu: bordürden başlayıp yumuşakça tam ene açılır (s0 sivri uç, s1 tam en); o: bordür tarafının eksenden uzağı*/static void seritUcu(const Kenar&e,f s0,f s1,int y,f o,f en,V3 c){const int n=5;for(int i=0;i<n;i++){f t=i/(f)n,u=(i+1)/(f)n,a=t*t*(3-2*t)*en,b=u*u*(3-2*u)*en;P2 d,d2;P2 p=kenarda(e,s0+(s1-s0)*t,d),q=kenarda(e,s0+(s1-s0)*u,d2);P2 m=perp(d)*(f)y,r=perp(d2)*(f)y;P2 k[4]={p+m*o,q+r*o,q+r*(o-b),p+m*(o-a)};quad({k[0].x,YA3,k[0].z},{k[1].x,YA3,k[1].z},{k[2].x,YA3,k[2].z},{k[3].x,YA3,k[3].z},UP,c,ASFALT);}}
static void kenarSerit(const Kenar&e,f a,f b,f o,f en,V3 c,f dolu=0,f bos=0,f y=YB2){if(b-a<.4f)return;if(dolu<=0){f ad=4;for(f s=a;s<b-.05f;s+=ad){f r=min(s+ad,b);P2 d,d2;P2 p=kenarda(e,s,d),q=kenarda(e,r,d2);serit(p+perp(d)*o,q+perp(d2)*o,en,y,c);}}else for(f s=a;s+dolu<=b;s+=dolu+bos){P2 d,d2;P2 p=kenarda(e,s,d),q=kenarda(e,s+dolu,d2);serit(p+perp(d)*o,q+perp(d2)*o,en,y,c);}}
struct CepYer{int e,y;f s;P2 p,d;bool dolu;};static vector<CepYer> CEP;
static bool arsaAgziYakin(P2 q,f r);/*arsason.h*/
#include "kavsak.h"
// sinyal direği: q direk, disa yoldan dışarı (V). kol: kenar*2+uç (yaklaşan araçların kolu); -1: yaya başlığı
static void sinyalYaz(int s,P2 q,P2 disa,int dug,int kol);
static void yerEsya(const char*g,P2 q,P2 yon,int k=-1){if(GR.count(g))bahce(g,q,yon,k);}/*düz kapak: toplu çizilir, zemin eğimine yatar (b_yer_)*/
static void levha(const char*g,int k,P2 q,P2 dis){if(!GR.count(g)||asfaltta(q)&&string(g)!="e_adalevha"||suda(q))return;auto&v=GR[g];koy(v[k%v.size()],q,dis*-1,1,-1,-1);IS.push_back(q);}
// ortadaki sığınak: zebranın iki yanında bordürlü ada, ortası düz ayak; burunda "sağdan geç" levhası
static void siginak(const Gecit&g){P2 d=g.d,n=perp(d);OBJ++;const f w=ADAE/2,y0=.085f,y1=.215f;for(int z=-1;z<2;z+=2){if(adaIc(g,z))continue;/*kavşağa bakan yan açık: dönen araç üstünden geçmesin*/f a=ZB/2+.1f,b=adaUc(g,z);vector<P2> p;P2 u=d*(f)z;p.push_back(g.m+u*a+n*w);p.push_back(g.m+u*(b-w*.8f)+n*w);for(int i=1;i<6;i++){f t=PI/2-i*PI/6;p.push_back(g.m+u*(b-w*.8f+cosf(t)*w*.8f)+n*(sinf(t)*w));}p.push_back(g.m+u*(b-w*.8f)-n*w);p.push_back(g.m+u*a-n*w);P2 m=g.m+u*((a+b)/2);int N=p.size();
  for(int i=0;i<N;i++){P2 q=p[i],r=p[(i+1)%N];V3 h={(q.x+r.x)/2-m.x,0,(q.z+r.z)/2-m.z};quad({q.x,y0,q.z},{r.x,y0,r.z},{r.x,y1,r.z},{q.x,y1,q.z},h,i&1?KERB:KERB*.82f,LINE);P2 qi=m+(q-m)*.80f,ri=m+(r-m)*.80f;quad({q.x,y1,q.z},{r.x,y1,r.z},{ri.x,y1,ri.z},{qi.x,y1,qi.z},UP,KERB,LINE);tri({m.x,y1,m.z},{qi.x,y1,qi.z},{ri.x,y1,ri.z},UP,hx(0xb0a69a),KALDIRIM);}
  for(int i=0;i<3;i++){/*burna giden ok biçimli boya*/f t=b+.7f+i*1.5f,e=w*(1-i*.3f);serit(g.m+u*t-n*e,g.m+u*(t+.7f),.16f,YB2,BOYA);serit(g.m+u*t+n*e,g.m+u*(t+.7f),.16f,YB2,BOYA);}
  /*yaklaşan araç -u yönünde gelir*/levha("e_adalevha",0,g.m+u*(b-w*.9f),perp(u*-1)*SAG);}
 for(int z=-1;z<2;z+=2)yerEsya("b_yer_hissedilir",g.m+n*(z*.42f),n*(f)z,1);}
static void zebraCiz(const Gecit&g){P2 d=g.d,n=perp(d);f W=2*g.h-.5f;int k=max(3,(int)roundf(W/1.02f));for(int i=0;i<k;i++){f v=-W/2+W*(i+.5f)/k;if(g.ada&&fabsf(v)<ADAE/2+.12f)continue;serit(g.m+n*v-d*(g.b/2),g.m+n*v+d*(g.b/2),W/k*.5f,YB2,BOYA);}
 if(g.dug<0)for(int z=-1;z<2;z+=2){/*ışıksız: yaklaşan yarıda yol ver dişleri*/P2 gel=d*(f)-z,sg=perp(gel)*SAG;P2 q=g.m+d*(z*(g.b/2+.95f));for(f v=(g.ada?ADAE/2:.1f)+.45f;v<g.h-.2f;v+=.75f){P2 c=q+sg*v;V3 a={c.x+sg.x*.25f,YB2,c.z+sg.z*.25f},b={c.x-sg.x*.25f,YB2,c.z-sg.z*.25f},e={c.x-gel.x*.55f,YB2,c.z-gel.z*.55f};tri(a,b,e,UP,BOYA,PLAIN);}}
 if(g.ada)siginak(g);
 /*iki kaldırımda rampa, hissedilir yüzey*/for(int z=-1;z<2;z+=2){P2 dis=n*(f)z;if(asfaltta(g.m+dis*(g.h+.95f)))continue;yerEsya("b_yer_hissedilir",g.m+dis*(g.h+.78f),dis,0);
  if(g.dug<0){/*yaya geçidi levhası: levha.h*/}
  else if(GR.count("isikyaya")){P2 t=g.m+dis*(g.h+.55f)+d*((g.uc==0?-1.f:1.f)*(g.b/2+.35f));if(!suda(t)){koy(GR["isikyaya"][0],t,dis*-1,1,-1,-1);sinyalYaz(GR["isikyaya"][0],t,dis,g.dug,-1);IS.push_back(t);}}}}
// durak kutusu: sarı çerçeve, BUS yazısı; kaldırımda biniş taşı, camlı durak, hat tabelası, çöp kutusu
static void durakCiz(const Durak&d){auto k1=[&](const char*g,P2 q,int k){if(GR.count(g)&&!GR[g].empty())koy(GR[g][k%GR[g].size()],q,d.sag*-1,1,-1,-1);};int no=&d-&DR[0];P2 k=d.p+d.sag*(d.h-1.42f);f w=1.28f,L=9.f;auto B=[&](f a,f b){return k+d.ile*a+d.sag*b;};
 for(int z=-1;z<2;z+=2)serit(B(z*L,-w),B(z*L,w),.16f,YB2,SARI);for(f a=-L;a<L-.1f;a+=1.5f)serit(B(a,-w),B(a+.9f,-w),.16f,YB2,SARI);serit(B(-L,w),B(L,w),.14f,YB2,SARI);sk_yazi(B(-4.6f,0),d.ile,YB2,"BUS",1.55f,2.6f,SARI);sk_yazi(B(4.4f,0),d.ile,YB2,"BUS",1.55f,2.6f,SARI);
 for(f a=-6;a<6.f;a+=2.f)serit(d.p+d.ile*a+d.sag*(d.h+.17f),d.p+d.ile*(a+1.96f)+d.sag*(d.h+.17f),.34f,.158f,hx(0xe6dfce),LINE);for(f a=-4.5f;a<4.6f;a+=3.f)yerEsya("b_yer_hissedilir",d.p+d.ile*a+d.sag*(d.h+.72f),d.sag,2);
 if(d.camli){f kw=kaldirimEn(E[d.e].s),e=max(.3f,d.geri+2.05f-kw);for(f a=-5;a<5;a+=2.f)serit(d.p+d.ile*a+d.sag*(d.h+kw+e/2),d.p+d.ile*(a+2)+d.sag*(d.h+kw+e/2),e,.052f,hx(0xb9afa2),KALDIRIM);
  k1("e_durak",d.p+d.sag*(d.h+d.geri)-d.ile*.6f,no);k1("e_cop",d.p+d.sag*(d.h+d.geri+.9f)-d.ile*4.1f,no%3);}else k1("e_cop",d.p+d.sag*(d.h+.8f)+d.ile*7.6f,0);
 P2 t=d.p+d.sag*(d.h+.62f)+d.ile*6.2f;k1("e_durakbayrak",t,no);IS.push_back(t);if(getenv("YERLER"))fprintf(stderr,"@durak%d %.0f %.0f s%d\n",d.camli,d.p.x+d.sag.x*d.h,d.p.z+d.sag.z*d.h,E[d.e].s);}
static int IZGARA=0,KAPAK=0;
static void sehirYollari(){kavsakPlan();durakPlan();for(auto&g:GC)zebraCiz(g);for(auto&d:DR)durakCiz(d);
 for(size_t i=0;i<E.size();i++){Kenar&e=E[i];if(e.s>3)continue;bool kisa=TKISA.count(i);f a=e.t0+1.2f,b=e.L-e.t1-1.2f;Bacak*ba=bacak(i,0),*bs=bacak(i,1);if(ba&&ba->dur>ba->t+2)a=max(a,ba->dur+.1f);if(bs&&bs->dur>bs->t+2)b=min(b,e.L-bs->dur-.1f);
  vector<pair<f,f>> par;f s0=a,b0=b;for(auto&g:GC)if(g.e==(int)i&&g.ada){if(g.uc==0)s0=max(s0,g.s+adaUc(g,1)+4.8f);else if(g.uc==1)b0=min(b0,g.s-adaUc(g,-1)-4.8f);}for(auto&g:GC){/*sıralı değil: aşağıda ayrıca*/(void)g;}vector<pair<f,f>> bosl;for(auto&g:GC)if(g.e==(int)i){f p=ZB/2+.6f;bosl.push_back({g.s-(g.ada?adaUc(g,-1)+4.8f:p),g.s+(g.ada?adaUc(g,1)+4.8f:p)});}sort(bosl.begin(),bosl.end());for(auto&z:bosl){if(z.second<=s0||z.first>=b0)continue;if(z.first>s0)par.push_back({s0,z.first});s0=max(s0,z.second);}if(b0>s0)par.push_back({s0,b0});if(kisa)par.clear();
  Kavsak*kb[2]={KVE[i][0]>=0?&KV[KVE[i][0]]:nullptr,KVE[i][1]>=0?&KV[KVE[i][1]]:nullptr};f L=b-a,h=yariEn(e.s);
  // dur bölgesi: kavşağa yaklaşırken orta çizgi düz
  f sb=kb[0]&&kb[0]->isik&&L>24?min(16.f,L*.35f):0,ss=kb[1]&&kb[1]->isik&&L>24?min(16.f,L*.35f):0;
  for(auto&z:par){f m0=max(z.first,a+sb),m1=min(z.second,b-ss);
   if(e.s==1){for(f o:{-.13f,.13f})kenarSerit(e,z.first,z.second,o,.11f,BOYA);/*dört şerit*/for(int y=-1;y<2;y+=2){f o=y*h*.5f;kenarSerit(e,m0,m1,o,.12f,BOYA,2.4f,3.6f);if(z.first<a+sb)kenarSerit(e,z.first,min(z.second,a+sb),o,.12f,BOYA);if(z.second>b-ss)kenarSerit(e,max(z.first,b-ss),z.second,o,.12f,BOYA);kenarSerit(e,z.first,z.second,y*(h-.28f),.09f,BOYA*.95f);}}
   else if(e.s==2){kenarSerit(e,m0,m1,0,.13f,BOYA,3,3);if(z.first<a+sb)kenarSerit(e,z.first,min(z.second,a+sb),0,.13f,BOYA);if(z.second>b-ss)kenarSerit(e,max(z.first,b-ss),z.second,0,.13f,BOYA);}
   else if(L>26)kenarSerit(e,z.first+2,z.second-2,0,.11f,BOYA*.96f,1.8f,4.2f);}
  // otobüs şeridi (geniş ana yolların bir bölümü) ve bisiklet yolu
  if(e.s==1&&L>70&&HSH(i,3)<.45f){for(auto&z:par){f p0=max(z.first,a+20),p1=min(z.second,b-20);if(p1-p0<18)continue;for(int y=-1;y<2;y+=2){for(f s=p0+7;s<p1-7.1f;s+=5){f r=min(s+5,p1-7);P2 d,d2;P2 p=kenarda(e,s,d),q=kenarda(e,r,d2);p=p+perp(d)*(y*h*.75f);q=q+perp(d2)*(y*h*.75f);serit(p,q,h*.5f-.75f,YA3,KIRMIZI_YOL,ASFALT);}seritUcu(e,p0,p0+7,y,h*.75f+(h*.5f-.75f)*.5f,h*.5f-.75f,KIRMIZI_YOL);seritUcu(e,p1,p1-7,y,h*.75f+(h*.5f-.75f)*.5f,h*.5f-.75f,KIRMIZI_YOL);
     for(f s=p0+7;s<p1-7;s+=38){P2 d;P2 p=kenarda(e,s,d)+perp(d)*(y*h*.75f);if(!durakta(p,3))sk_yazi_bus(p,d*(f)(y*SAG),YB2);}}}}
  else if(e.s==2&&L>18&&BISSEC.count(i)){bool ada=false;for(auto&g:GC)if(g.e==(int)i&&g.ada)ada=true;if(!ada)for(auto&z:par){f p0=max(z.first,a+4),p1=min(z.second,b-4);if(p1-p0<14)continue;for(int y=-1;y<2;y+=2){int no=0;for(f s=p0;s<p1-.1f;s+=5,no++){f r=min(s+5,p1);P2 d,d2;P2 p=kenarda(e,s,d),q=kenarda(e,r,d2);p=p+perp(d)*(y*(h-.75f));q=q+perp(d2)*(y*(h-.75f));if(durakta(p,2)||durakta(q,2))continue;bool il=s<p0+.1f,sn=r>p1-.1f;if(il||sn)seritUcu(e,il?s:r,il?r:s,y,h-.15f,1.2f,YESIL_YOL);else serit(p,q,1.2f,YA3,YESIL_YOL,ASFALT);if(no%6==2)tb_bisZemin(p+(q-p)*.5f,d*(f)(y*SAG),YB2,1,1.15f);}for(f s=p0;s+1.2f<p1;s+=2.4f){P2 d;P2 p=kenarda(e,s+.6f,d);if(!durakta(p+perp(d)*(y*(h-.75f)),2))kenarSerit(e,s,s+1.2f,y*(h-1.45f),.1f,BOYA);}}BISIKLET.insert(i);}}
  // yama, çatlak
  for(f s=a+R(5,16);s<b-4;s+=R(22,46)){P2 d;P2 p=kenarda(e,s,d);P2 n=perp(d);if(geciteYakin(i,s,2))continue;f o=R(-h*.7f,h*.7f);if(CH(.5f))sk_yama(p+n*o,d,YA2);else sk_catlak(p+n*o,d,YA2);}
  // su gideri ızgaraları: bordür dibinde, iki yanda karşılıklı ~26 m arayla; ilki kavşaktan (geçitten) hemen önce
  if(!kisa)for(int y=-1;y<2;y+=2){f a1=a+1.4f,b1=b-1.4f;if(b1-a1<3)continue;int n=max(1,(int)roundf((b1-a1)/26.f));for(int k=0;k<=n;k++){f s=a1+(b1-a1)*k/n;for(auto&g:GC)if(g.e==(int)i&&fabsf(g.s-s)<ZB/2+.6f)s=g.s+(s<g.s?-1.f:1.f)*(ZB/2+1.6f);if(kopruUstu(e,s,1))continue;P2 d;P2 p=kenarda(e,s,d);P2 q=p+perp(d)*(y*(h-.30f));if(donelde2(q)||suda(q))continue;yerEsya("b_yer_izgara",q,perp(d)*(f)y,HSH(i*2+(y>0),k)<.25f);IZGARA++;}}
  // logar: şerit ortasında, çevresi yamalı; kaldırımda telekom kapakları, yolda vana kapağı
  {int sr=HSH(i,71)<.5f?-1:1;for(f s=a+6+HSH(i,72)*10;s<b-3;s+=33+HSH(i,(int)s)*9){if(geciteYakin(i,s,.8f)||kopruUstu(e,s,1))continue;P2 d;P2 p=kenarda(e,s,d);P2 q=p+perp(d)*(sr*(e.s==1?h*.25f:h*.42f));if(donelde2(q))continue;yerEsya("b_yer_logar",q,d,(int)(HSH(i,(int)s+9)*4));KAPAK++;if(HSH(i*3,(int)s)<.35f){P2 v=p+perp(d)*(-sr*h*.55f)+d*5.f;if(!donelde2(v)&&!geciteYakin(i,s+5,.8f))yerEsya("b_yer_vana",v,d,(int)(HSH(i,(int)s+3)*2));}}
   f kw=kaldirimEn(e.s);if(kw>1.2f)for(f s=a+9+HSH(i,74)*22;s<b-4;s+=48+HSH(i+7,(int)s)*30){int y=HSH(i+1,(int)s)<.5f?-1:1;P2 d;P2 p=kenarda(e,s,d);P2 q=p+perp(d)*(y*(h+kw*.62f));if(kopruUstu(e,s,2)||asfaltta(q)||suda(q)||durakta(q,1)||binada(q,.7f))continue;yerEsya("b_yer_telekom",q,perp(d)*(f)y,(int)(HSH(i+3,(int)s)*3));KAPAK++;}}
  }
 // kavşaklar: dur çizgisi, oklar, ışıklar; ortada logar
 for(size_t v=0;v<KV.size();v++){auto&k=KV[v];if(k.b.size()>=3&&!donelde2(k.p)){P2 u=k.b[0].d;f t=min(k.b[0].t*.35f,2.2f);if(asfaltta(k.p+u*t+perp(u)*1.1f)&&asfaltta(k.p+u*t+perp(u)*1.9f))yerEsya("b_yer_logar",k.p+u*t+perp(u)*1.1f,u,(int)(HSH(v,5)*4));KAPAK++;}
  if(!k.isik)continue;
  for(auto&b:k.b){Kenar&e=E[b.e];if(e.s>3||TKISA.count(b.e))continue;f L=e.L-e.t0-e.t1;f s=b.bas?b.dur:e.L-b.dur;P2 d;P2 p=kenarda(e,s,d);P2 gel=b.bas?d*-1:d;/*yaklaşan araç yönü*/P2 sag=perp(gel)*SAG;f h=b.h,orta=.15f;for(auto&g:GC)if(g.e==b.e&&g.ada&&g.uc==!b.bas)orta=ADAE/2+.1f;serit(p+sag*orta,p+sag*(h-.22f),.42f,YB2,BOYA);
   // hangi yönlere yol var: ok maskesi 1 düz 2 sol 4 sağ
   int mk=0;for(auto&c:k.b){if(&c==&b)continue;f duz=dot(c.d,gel),yn=dot(c.d,perp(gel));mk|=duz>.80f?1:yn>0?2:4;}if(!mk)mk=1;
   if(L>30)for(int g=0;g<(b.s==1?2:1);g++){f s2=b.bas?b.dur+5.5f+g*13:e.L-b.dur-5.5f-g*13;if(s2<4||s2>e.L-4)continue;P2 d2;P2 q=kenarda(e,s2,d2);P2 ge=b.bas?d2*-1:d2,so=perp(ge)*SAG;if(b.s==1){int ds=mk&5,ic=mk&3;if(!ds)ds=mk;if(!ic)ic=mk;if(!durakta(q+so*(h*.75f),1))ok(q+so*(h*.75f),ge,ds);ok(q+so*(h*.25f),ge,ic);}else if(b.s==2)ok(q+so*seritKay(b.e,s2,h*.5f),ge,mk);}
   // ışık: dur çizgisinin sağında direk; dört şeritli yolda üstten kollu
   f kw=kaldirimEn(b.s);int kol=b.e*2+!b.bas;const char*g=b.s==1?"isikkol":"isik";P2 q=p+sag*(h+min(.6f,kw*.42f))+gel*.25f;int t=GR[g][0];sinyalYaz(t,q,sag,trep(v),kol);koy(t,q,sag*-1,1,-1,-1);IS.push_back(q);}
 }
 fprintf(stderr,"yol yüzeyi: su gideri %d, logar ve kapak %d\n",IZGARA,KAPAK);
 for(auto&s:I)if(s.tur=="sari_kutu"){P2 u={cosf(s.aci*PI/180),sinf(s.aci*PI/180)},v=perp(u),c={s.x*M,s.y*M};f a=max(3.4f,s.en*M*.5f-.4f),b=max(3.4f,s.boy*M*.5f-.4f);a=min(a,8.f);b=min(b,8.f);auto P=[&](f x,f y){return c+u*x+v*y;};serit(P(-a,-b),P(a,-b),.14f,YB2,SARI);serit(P(-a,b),P(a,b),.14f,YB2,SARI);serit(P(-a,-b),P(-a,b),.14f,YB2,SARI);serit(P(a,-b),P(a,b),.14f,YB2,SARI);
  for(f t=-(a+b)+1.4f;t<a+b;t+=1.6f){/*x - y = t*/f x0=max(-a,t-b),x1=min(a,t+b);if(x1-x0>.3f)serit(P(x0,x0-t),P(x1,x1-t),.1f,YB2,SARI);x0=max(-a,t-b);x1=min(a,t+b);/*x + y = t*/if(x1-x0>.3f)serit(P(x0,t-x0),P(x1,t-x1),.1f,YB2,SARI);}}
}

// kaldırım eşyası: durak, bank, çöp kutusu, tabela, posta kutusu, bisikletlik, saksı, park metre, şarj, baba, tel direği
static void kaldirimEsya(){int say=0;auto k1=[&](const char*g,P2 q,P2 sol,int k=-1){if(!GR.count(g)||GR[g].empty())return;auto&v=GR[g];koy(v[k>=0?k%v.size():RI(0,v.size()-1)],q,sol*-1,1,-1,-1);say++;};
 for(size_t i=0;i<E.size();i++){Kenar&e=E[i];if(e.s>3)continue;f h=yariEn(e.s),kw=kaldirimEn(e.s),a=e.t0+9,b=e.L-e.t1-9;for(int y=-1;y<2;y+=2){f s=a+R(0,12);while(s<b){P2 d;P2 p=kenarda(e,s,d);P2 ile=d*(f)(y*SAG),sol=perp(ile)*SAG;/*bu yakanın sürüş yönü; sol: yoldan dışarı*/f adim=R(11,24);if(kopruUstu(e,s,8)||donelde2(p)){s+=adim;continue;}if(durakta(p+sol*(h+.6f),1.2f)||gecitUcunda(p+sol*(h+.6f),2.2f)){s+=3;continue;}P2 q=p+sol*(h+.62f);bool cars=false;{int X=floorf(q.x/GK),Z=floorf(q.z/GK);for(int m=-1;m<2;m++)for(int n=-1;n<2;n++)for(P2 z:agz[{X+m,Z+n}])if(len(z-q)<2.2f)cars=true;}for(P2 z:IS)if(len(z-q)<3)cars=true;if(cars||suda(q)){s+=3;continue;}
   f z=HSH(i*7+(int)s,y+9);bool dar=kw<2;
   if(z<.13f)k1("e_cop",q,sol);else if(z<.27f){/*levhalar: levha.h*/}else if(z<.36f&&!dar)k1("e_bank",p+sol*(h+kw-.5f),sol*-1);else if(z<.42f)k1("e_babalar",p+sol*(h+.35f),sol);else if(z<.47f&&!dar)k1("e_bisikletlik",p+sol*(h+1.1f),sol);else if(z<.54f&&!dar)k1("e_saksi",q,sol);else if(z<.59f)k1("e_posta",q,sol);else if(z<.62f&&!dar)k1("e_telkulube",p+sol*(h+.8f),sol);else if(z<.68f)k1("e_pano",p+sol*(h+kw-.35f),sol);else if(z<.72f&&e.s==2)k1("e_parkmetre",q,sol);else if(z<.76f&&!dar)k1("e_sarj",q,sol);else if(z<.79f)k1("e_hidrant",q,sol);else if(z<.84f&&!dar&&e.s<3)k1("e_kafe",p+sol*(h+kw-.9f),sol);else if(z<.89f)k1("e_bidon",p+sol*(h+kw-.45f),sol);else if(z<.912f&&!dar&&e.s<3)k1("e_atm",p+sol*(h+kw-.75f),sol);
   s+=adim;}}
  // yol çalışması: birkaç sokakta
  if(e.s==3&&e.L>90&&HSH(i,21)<.035f){P2 d;P2 p=kenarda(e,e.L*.5f,d);k1("e_yolcalisma",p+perp(d)*(h-1.6f),perp(d));}}
 fprintf(stderr,"kaldırım eşyası %d\n",say);}
