// Bitkiler (bt_): ağaç, çalı, çalı çit, çiçek, ot, saz, sarmaşık. Yalnız core.h + yumusak.h ister.
// Erman'ın kuralı (24.12): "çok kaba, çok sert hatlı" durmasın. Bu yüzden her bitki aynı üç katmandan kurulur:
//   1. iç kütle   yumuşak normalli, pürüzlü yuvarlak hacim (koyu): boşlukları kapatır, uzaktan siluettir
//   2. örtü       hacmin yüzeyine dizilen küçük, yaprak biçimli, hafif kıvrık yapraklar. Normalleri yaprağın kendi yüzünden değil
//                 HACİMDEN gelir: ışık tacın üstünde yumuşak akar, yaprak yaprak kırılmaz
//   3. gövde      kavisli, kök boynu genişleyen, yumuşak normalli boru
// LOD1'de örtü yoktur, iç kütle açık renge döner; LOD2 birkaç yirmi yüzlüdür (yumuşak normal). LOD1 / LOD2'nin rengi LOD0'ın alanla
// tartılı ortalamasına eşitlenir (bt_esle): üreticinin "UYARI ... renk farkı" denetimi ve gözle görülen zıplama buradan gelirdi.
// Zar: bt_ işlevleri R() çekmez, tohumdan (sd) h2 ile türetir; çağıranın zar akışı bitkinin ayrıntısına bağlı kalmaz.
// Yüzey türü: yaprak LEAF (rüzgârda sallanır, mevsim rengi alır), gövde PLAIN. Çeşit numarası (OBJ) çağıranda: 250 = herdem yeşil.
#pragma once
#include "yumusak.h"

// ------------------------------------------------------------------ araçlar
/*sabit çevre (her uzaklıkta aynı mesh) çizilirken açık: bitkiler orta ayrıntıda kalır (uret.cpp main, SK_CEVRE ile birlikte)*/static bool BT_SABIT=false;
struct Bt_Cv{int l;Bt_Cv():l(LOD){if(BT_SABIT&&!LOD)LOD=1;}~Bt_Cv(){LOD=l;}};
/*eski işlevlerin yerine geçen sarmalayıcılar için: zar akışından tohum; n zar atla (eski gövde kaç R() çekiyorsa: yerleşim ve öteki ayrıntılar oynamasın)*/
/*sayaç (yalnız LOD0): 0 gömülü ağaç, 1 yığın, 2 kutu hacim, 3 çiçeklik, 4 tarh, 5 küme, 6 yaprak, 7 kutu hacim metresi*/static double BT_N[8],BT_U[8];struct Bt_Say{int k;size_t n;Bt_Say(int k):k(k),n(T.size()){}~Bt_Say(){if(!LOD)BT_U[k]+=T.size()-n;}};
static inline int bt_tohum(){return(int)((rs>>33)&0x3fffff);}static inline void bt_zar(int n){for(int i=0;i<n;i++)R();}
static inline V3 bt_canli(V3 c){/*yapı şablonlarının ortak yeşilleri (GRN) zeytine çalıyor: ilkbahar yeşiline çek; yeşil olmayan renge dokunma*/if(c.y<c.x||c.y<c.z)return c;return c*V3{.80f,1.10f,.74f};}
struct Bt_Lob{V3 c,r;};                                                     // elipsoit: merkez, yarıçaplar
static inline f bt_z(int i,int sd,int k=0){return h2(i,sd,k);}             // 0-1
static inline f bt_ic(const Bt_Lob&l,V3 p){V3 d=(p-l.c)*V3{1/l.r.x,1/l.r.y,1/l.r.z};return dot(d,d);}   // < 1: içeride
static inline V3 bt_teget(V3 n,f a){V3 s=norm(cross(n,fabsf(n.y)>.92f?V3{1,0,0}:UP)),t=cross(n,s);return s*cosf(a)+t*sinf(a);}
static inline f bt_uz(V3 a){return sqrtf(dot(a,a));}
// lobun pürüzlü yüzeyi: d birim yön. İç kütle de örtü de aynı yüzeyi kullanır
static inline V3 bt_yuz(const Bt_Lob&l,V3 d,f pur,int sd){V3 g={(f)(sd%83)*.61f,(f)(sd%47)*.83f,(f)(sd%59)*.47f};f k=1+(n3(d*1.7f+g)-.5f)*2*pur+(n3(d*4.1f+g)-.5f)*pur*.7f;return l.c+d*l.r*k;}
static inline V3 bt_lobN(const Bt_Lob&l,V3 d){return norm(d*V3{1/l.r.x,1/l.r.y,1/l.r.z});}
static inline f bt_lobAlan(const Bt_Lob&l){f a=powf(l.r.x*l.r.y,1.6f),b=powf(l.r.x*l.r.z,1.6f),c=powf(l.r.y*l.r.z,1.6f);return 12.566f*powf((a+b+c)/3,1/1.6f);}

// küre ağı: dil >= 0 yirmi yüzlü (20, 80, 320 üçgen); -2: bir kez bölünmüş sekiz yüzlü (32 üçgen, sekizgen siluet: uzak ayrıntı)
static const Ys_Ico&bt_top(int dil){if(dil>=0)return ys_ico(dil);static Ys_Ico O;if(O.p.empty()){vector<V3> v={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};int y[8][3]={{0,2,4},{4,2,1},{1,2,5},{5,2,0},{4,3,0},{1,3,4},{5,3,1},{0,3,5}};O.p=v;map<pair<int,int>,int> M;
  auto orta=[&](int a,int b){pair<int,int> q={min(a,b),max(a,b)};auto it=M.find(q);if(it!=M.end())return it->second;O.p.push_back(norm(O.p[a]+O.p[b]));return M[q]=(int)O.p.size()-1;};for(auto&q:y){int a=orta(q[0],q[1]),b=orta(q[1],q[2]),c=orta(q[2],q[0]);O.u.push_back({q[0],a,c});O.u.push_back({q[1],b,a});O.u.push_back({q[2],c,b});O.u.push_back({a,b,c});}}return O;}
// Yaprak: p dip, yon uç yönü, yan yan yön, ust yaprağın kendi yukarısı (birim). n: hacmin normali (ışık buradan). Orta damar boyunca hafif katlı,
// ucu aşağı kıvrık. bicim 0: iki üçgen (badem), 1: dört üçgen (omuzlu, geniş yaprak), 2: tek üçgen (iğne / LOD)
// Köşeler 2 cm ızgaraya, renk sekiz basamağa oturur: yaprak verisi rastgeledir, sıkışması buna bağlı (yakın veri dosyası).
static inline V3 bt_izgara(V3 p){return{roundf(p.x*50)*.02f,roundf(p.y*50)*.02f,roundf(p.z*50)*.02f};}
static double BT_YAPRAK=0;static inline V3 bt_kabaN(V3 n){return norm(V3{roundf(n.x*10),roundf(n.y*10),roundf(n.z*10)});}
static void bt_yaprak(V3 p,V3 yon,V3 yan,V3 ust,f boy,f en,V3 n,V3 c,int bicim=0){p=bt_izgara(p);n=bt_kabaN(n);BT_YAPRAK+=!LOD;
 V3 uc=bt_izgara(p+yon*boy-ust*(boy*.16f)),nu=norm(n+yon*.22f-ust*.08f),nd=n,nl=n,nr=n;
 if(bicim==2){V3 L=p-yan*(en*.5f),R=p+yan*(en*.5f);ys_t(L,R,uc,nl,nr,nu,c,LEAF);return;}
 if(bicim==1){V3 a=p+yon*(boy*.30f)+ust*(en*.14f),b=p+yon*(boy*.68f)+ust*(en*.05f);V3 L=bt_izgara(a-yan*(en*.5f)),R=bt_izgara(a+yan*(en*.5f)),L2=bt_izgara(b-yan*(en*.40f)),R2=bt_izgara(b+yan*(en*.40f));
  ys_t(p,L,L2,nd,nl,nl,c,LEAF);ys_t(p,L2,uc,nd,nl,nu,c,LEAF);ys_t(p,uc,R2,nd,nu,nr,c,LEAF);ys_t(p,R2,R,nd,nr,nr,c,LEAF);return;}
 V3 om=p+yon*(boy*.44f)+ust*(en*.15f),L=om-yan*(en*.5f),R=om+yan*(en*.5f);ys_t(p,L,uc,nd,nl,nu,c,LEAF);ys_t(p,uc,R,nd,nu,nr,c,LEAF);}

// Eğri boru: halka halka, taşınan çerçeve, yumuşak normal; yarıçap değişimi normali yatırır (kök boynu ışığı doğru alır).
// renk(i, j): i. halka ile i+1 arasındaki j. dilimin rengi. kok > 0: ilk halkalarda üç-dört payanda (yarıçap dalgalanır)
template<class RF>static void bt_boru(const vector<V3>&p,const vector<f>&r,int n,RF renk,int sd=0,f kok=0,bool kapak=true,Mat m=PLAIN){
 int z=p.size();if(z<2)return;vector<vector<V3>> P(z,vector<V3>(n)),N(z,vector<V3>(n));V3 s={0,0,0};f yol=0,L=0;for(int i=0;i+1<z;i++)L+=bt_uz(p[i+1]-p[i]);
 for(int i=0;i<z;i++){V3 a=i?norm(p[i]-p[i-1]):norm(p[1]-p[0]),b=i+1<z?norm(p[i+1]-p[i]):a,t=norm(a+b);if(!i)s=norm(cross(t,fabsf(t.y)>.9f?V3{1,0,0}:UP));s=norm(s-t*dot(s,t));V3 w=cross(t,s);
  if(i)yol+=bt_uz(p[i]-p[i-1]);f dr=(r[min(z-1,i+1)]-r[max(0,i-1)])/max(1e-4f,bt_uz(p[min(z-1,i+1)]-p[max(0,i-1)]));
  for(int j=0;j<n;j++){f g=(j+.5f)*6.2831853f/n;V3 d=s*cosf(g)+w*sinf(g);f k=1;if(kok>0){f e=expf(-yol/max(.05f,r[0]*1.6f));k+=kok*e*(.5f+.32f*cosf(g*3+sd)+.10f*cosf(g*5+sd*1.7f));}
   k+=(bt_z(i*31+j,sd,91)-.5f)*.05f;P[i][j]=p[i]+d*(r[i]*k);N[i][j]=norm(d-t*dr);}}
 for(int i=0;i+1<z;i++)for(int j=0;j<n;j++){int k=(j+1)%n;ys_q(P[i][j],P[i][k],P[i+1][k],P[i+1][j],N[i][j],N[i][k],N[i+1][k],N[i+1][j],renk(i,j),m);}
 if(kapak&&r[z-1]>.012f){V3 d=norm(p[z-1]-p[z-2]),u=p[z-1]+d*(r[z-1]*.6f);for(int j=0;j<n;j++){int k=(j+1)%n;ys_t(P[z-1][j],P[z-1][k],u,N[z-1][j],N[z-1][k],d,renk(z-2,j),m);}}}
static void bt_boru(const vector<V3>&p,const vector<f>&r,int n,V3 c,int sd=0,f kok=0,bool kapak=true,Mat m=PLAIN){bt_boru(p,r,n,[&](int i,int j){return c*(.98f+.035f*bt_z(i/2,j/2+sd,92));},sd,kok,kapak,m);}
// a'dan b'ye kavisli dal: orta nokta 'sap' kadar yana / yukarı kaçar
static void bt_dal(V3 a,V3 b,f r0,f r1,int n,V3 c,int sd,f sap=.12f,int par=4){V3 d=b-a;f L=bt_uz(d);V3 y=norm(cross(d,fabsf(d.y)>.9f*L?V3{1,0,0}:UP)),u=norm(cross(y,d));V3 o=(y*(bt_z(sd,1,93)-.5f)*2+u*(.4f+.6f*bt_z(sd,2,93)))*(L*sap);
 if(LOD)par=max(1,par/2);vector<V3> p;vector<f> r;for(int i=0;i<=par;i++){f t=(f)i/par;p.push_back(a+d*t+o*(4*t*(1-t)));r.push_back(r0+(r1-r0)*t);}bt_boru(p,r,n,c,sd,0,r1>.03f);}

// ------------------------------------------------------------------ taç: iç kütle + örtü
struct Bt_Ortu{
 V3 koyu,acik,taze;   // iç / alt renk, dış / üst renk, taze sürgün
 f yb=.26f,oran=.62f; // yaprak boyu (m), en / boy
 f sik=.55f;          // örtü: yaprak alanı / yüzey alanı
 f egim=.12f;         // yaprağın yüzeyden kalkışı (radyan)
 f sark=1.f;          // uçların yönü: 1 aşağı sarkar, 0 rastgele, -1 yukarı bakar
 f pur=.13f;          // hacmin pürüzü
 f tazeOran=.14f;     // taze (açık) yaprak payı
 int bicim=1;         // bt_yaprak biçimi
 int azami=820;       // en çok yaprak (sığmazsa yaprak büyür, örtü aynı kalır)
 f ust=.55f;          // 0: her yönde eşit; 1: alt yüzde hiç yaprak yok (oyunun kamerası yukarıdan bakar)
 f icKoyu=.97f;       // iç kütlenin koyuluğu (LOD0)
 int dil=-1;          // iç kütle ayrıntısı (yirmi yüzlü düzeyi); -1: boya göre
 bool lobTon=false;   // orta uzaklıkta lob başına tek ton ve hacimden normal (ağaç, çalı): yüzler kırık görünmez
 int lod1Yaprak=0;    // orta uzaklıkta siluete konan iri yaprak sayısı
 bool buyut=true;     // yaprak sayısı azami'yi aşarsa: true yaprak büyür (örtü aynı), false yaprak seyrelir (gömülü, çok tekrarlanan bitki)
};
static V3 bt_orta(const vector<Bt_Lob>&L){V3 c={0,0,0};f w=0;for(auto&l:L){f a=l.r.x*l.r.y*l.r.z;c=c+l.c*a;w+=a;}return w>0?c*(1/w):c;}
// tacın dışına bakan yumuşak yön: lob normali + tacın ortasından dışarı
static inline V3 bt_isikN(V3 nl,V3 p,V3 orta,f kat=.5f){return norm(nl*(1-kat)+norm(p-orta)*kat+UP*.10f);}
// iç kütle. taban: bu yüksekliğin altı düzlenir (çalı). renk LOD0'da koyu, LOD1+'da taç rengi (alttan üste açılır)
/*doluysa lob başına küre ayrıntısı (bt_kutle): iri loblar yuvarlak, ufaklar ucuz*/static const vector<int>*BT_DIL=nullptr;
static void bt_kutle(const vector<Bt_Lob>&L,const Bt_Ortu&A,int sd,f taban=-1e9f,int lodDil=-1){V3 orta=bt_orta(L);f y0=1e9,y1=-1e9;for(auto&l:L){y0=min(y0,l.c.y-l.r.y);y1=max(y1,l.c.y+l.r.y);}y0=max(y0,taban);
 for(size_t z=0;z<L.size();z++){const Bt_Lob&l=L[z];f rb=max(l.r.x,max(l.r.y,l.r.z));int dil=lodDil!=-1?lodDil:A.dil>=0?A.dil:1;if(LOD&&lodDil==-1)dil=-2;if(BT_DIL&&BT_DIL->size()==L.size())dil=(*BT_DIL)[z];const Ys_Ico&I=bt_top(dil);
  f ol=LOD==0?.93f:LOD==1?1.02f:1.10f;Bt_Lob q={l.c,l.r*ol};vector<V3> p(I.p.size());for(size_t i=0;i<p.size();i++){p[i]=bt_izgara(bt_yuz(q,I.p[i],LOD==2?0:A.pur,sd+(int)z*7));p[i].y=max(p[i].y,taban);}
  auto nn=ys_normal(p,I.u,I.p);vector<char> ic(p.size(),0);for(size_t i=0;i<p.size();i++)for(size_t w=0;w<L.size();w++)if(w!=z&&bt_ic(L[w],p[i])<(w<z?.86f:.80f)){ic[i]=1;break;}
  for(auto&t:I.u){if(ic[t[0]]&&ic[t[1]]&&ic[t[2]])continue;V3 a=p[t[0]],b=p[t[1]],c=p[t[2]];if(a.y+b.y+c.y<taban*3+.004f)continue;V3 m=(a+b+c)*(1/3.f);f yk=clampf((m.y-y0)/max(.01f,y1-y0),0,1),dis=clampf(dot(norm(m-orta),UP)*.5f+.5f,0,1);
   /*renk basamaklı: komşu üçgenler köşe paylaşır*/V3 col=LOD==0?mix(A.koyu*A.icKoyu,mix(A.koyu,A.acik,.35f)*A.icKoyu,floorf(yk*3+.5f)/3):(LOD==1&&A.lobTon?mix(A.koyu*.86f,mix(A.koyu,A.acik,A.lod1Yaprak>0?.45f:.8f),sstep(.0f,1.f,clampf((l.c.y-y0)/max(.01f,y1-y0),0,1)*.6f+clampf(dot(norm(l.c-orta+UP*.01f),UP)*.5f+.5f,0,1)*.4f)):mix(A.koyu*.86f,A.acik,floorf(sstep(.05f,.95f,yk*.55f+dis*.45f)*4+.5f)/4));
   f nk=LOD==1&&A.lobTon?.62f:.35f;ys_t(a,b,c,bt_isikN(nn[t[0]],a,orta,nk),bt_isikN(nn[t[1]],b,orta,nk),bt_isikN(nn[t[2]],c,orta,nk),col,LEAF);}}}
// örtü: yapraklar. Dönen: konan yaprak sayısı
static int bt_ortu(const vector<Bt_Lob>&L,const Bt_Ortu&A0,int sd,f taban=-1e9f){if(LOD>1||(LOD==1&&A0.lod1Yaprak<=0))return 0;Bt_Ortu A=A0;if(LOD==1){/*siluet kabartısı: iri, yatık yapraklar*/A.azami=A0.lod1Yaprak;A.buyut=false;A.yb=A0.yb*2.7f;A.bicim=0;A.ust=.8f;A.tazeOran=0;A.sik=.6f;A.egim=.32f;A.koyu=mix(A0.koyu,A0.acik,.8f);A.acik=mix(A0.acik,A0.taze,.6f);}V3 orta=bt_orta(L);f y0=1e9,y1=-1e9,alan=0;for(auto&l:L){y0=min(y0,l.c.y-l.r.y);y1=max(y1,l.c.y+l.r.y);alan+=bt_lobAlan(l);}y0=max(y0,taban);
 // açıkta kalan alanı kaba say (başka lobun içinde kalan ve alta bakan yüz düşülür): yaprak boyu bütçeye göre büyür
 f acik=0;for(size_t z=0;z<L.size();z++){int g=0,N=60;for(int j=0;j<N;j++){f y=1-(j+.5f)/N*2,q=sqrtf(max(0.f,1-y*y)),a=j*2.39996f;V3 d={cosf(a)*q,y,sinf(a)*q},p=L[z].c+d*L[z].r;bool ic=p.y<taban;for(size_t w=0;w<L.size()&&!ic;w++)if(w!=z&&bt_ic(L[w],p)<.9f)ic=true;if(!ic)g++;}acik+=bt_lobAlan(L[z])*g/N;}
 f yb=A.yb,ya=yb*yb*A.oran*(A.bicim==1?.62f:.5f);f ist=acik*A.sik*(1-.4f*A.ust)/ya,sey=1;if(ist>A.azami){if(A.buyut)yb*=sqrtf(ist/A.azami);else sey=A.azami/ist;}
 int say=0;for(size_t z=0;z<L.size();z++){const Bt_Lob&l=L[z];f ya2=yb*yb*A.oran*(A.bicim==1?.62f:.5f);int N=(int)(bt_lobAlan(l)*A.sik*sey/ya2+.5f);int s2=sd+(int)z*7;
  for(int j=0;j<N;j++){f y=1-(j+.5f)/N*2,q=sqrtf(max(0.f,1-y*y)),a=j*2.39996f+bt_z(z,sd,5)*6.28f;V3 d=norm(V3{cosf(a)*q,y,sinf(a)*q}+V3{bt_z(j,s2,6)-.5f,bt_z(j,s2,7)-.5f,bt_z(j,s2,8)-.5f}*(1.2f/sqrtf((f)N)));
   V3 nl=bt_lobN(l,d);f yuk=nl.y;if(A.ust>0&&bt_z(j,s2,9)>1-A.ust*clampf(.42f-yuk*1.1f,0,1))continue;          // alta bakan yüz seyrek
   V3 p=bt_yuz(l,d,A.pur,s2);if(p.y<taban+yb*.15f)continue;bool ic=false;for(size_t w=0;w<L.size()&&!ic;w++)if(w!=z&&bt_ic(L[w],p)<.94f)ic=true;if(ic)continue;
   V3 asagi=UP*-1+nl*nl.y;f al=bt_uz(asagi);asagi=al>.05f?asagi*(1/al):bt_teget(nl,bt_z(j,s2,10)*6.28f);V3 rt=bt_teget(nl,bt_z(j,s2,11)*6.28f);V3 dt=norm(rt+asagi*(A.sark*1.5f));
   f eg=A.egim*(.55f+.9f*bt_z(j,s2,12));V3 yon=norm(dt*cosf(eg)+nl*sinf(eg)),yan=norm(cross(nl,yon)),us=cross(yon,yan);if(dot(us,nl)<0){us=us*-1;yan=yan*-1;}
   f boy=yb*(.72f+.56f*bt_z(j,s2,13)),en=boy*A.oran*(.85f+.3f*bt_z(j,s2,14));
   f yk=clampf((p.y-y0)/max(.01f,y1-y0),0,1),dis=clampf(dot(norm(p-orta),UP)*.5f+.5f,0,1),t=sstep(.0f,1.f,yk*.5f+dis*.5f);V3 c=mix(A.koyu,A.acik,floorf(t*5+.5f)/5)*(.96f+.04f*(int)(bt_z(j,s2,15)*3));if(bt_z(j,s2,16)<A.tazeOran)c=mix(c,A.taze,.45f);
   bt_yaprak(p-nl*(boy*.05f),yon,yan,us,boy,en,bt_isikN(nl,p,orta,.42f),c,A.bicim);say++;}}
 return say;}
// LOD eşlemesi: çiz(LOD) yaprak üçgenlerini üretir. LOD > 0 ise önce LOD0 gizlice üretilir, alanla tartılı ortalama renk ölçülür; düşük ayrıntının
// yaprak rengi o ortalamaya çekilir. Dönen: bu çağrının ilk üçgeni
template<class Fn>static void bt_esle(Fn ciz){if(LOD==0){ciz();return;}auto ort=[&](size_t i0){V3 c={0,0,0};f a=0;for(size_t i=i0;i<T.size();i++)if(T[i].m==LEAF){V3 q=cross(T[i].p[1]-T[i].p[0],T[i].p[2]-T[i].p[0]);f w=sqrtf(dot(q,q));c=c+T[i].c*w;a+=w;}return a>0?c*(1/a):V3{-1,0,0};};
 int l=LOD,ob=OBJ;size_t i0=T.size();LOD=0;ciz();V3 h=ort(i0);T.resize(i0);LOD=l;OBJ=ob;ciz();V3 b=ort(i0);if(h.x<0||b.x<0)return;V3 k=V3{h.x/max(.02f,b.x),h.y/max(.02f,b.y),h.z/max(.02f,b.z)}*.93f;/*yakında yaprak arası gölge görünen ortalamayı koyultur*/for(size_t i=i0;i<T.size();i++)if(T[i].m==LEAF)T[i].c=T[i].c*k;}

// ------------------------------------------------------------------ ağaç
// halka: kaç lob, taç yarıçapına oranla uzaklık, taç içindeki yükseklik (0-1), lob iriliği (taç yarıçapına oran)
struct Bt_Halka{int n;f uz,yk,ir;};
struct Bt_Agac{f h/*boy*/,gh/*dalsız gövde*/,R/*taç yarıçapı*/,gr/*gövde yarıçapı*/;V3 kabuk;vector<Bt_Halka> hk;f bas=.8f/*lob basıklığı (dikey / yatay)*/;Bt_Ortu o;f egik=.03f;/*gövdenin yatması*/bool dal=true;f kok=.55f;int kabar=2;f kabarIr=.52f;/*lob başına küçük lob, iriliği*/f dolgu=.5f;/*ortayı kapatan lob (taç yarıçapına oran; 0 yok)*/int uzakDil=-2;/*LOD2 küresi*/int sade=0;/*yapı şablonuna gömülü ağaç: ucuz gövde, dal yok; LOD1'de 2 (sade=1) ya da 1 (sade=2) hacim*/vector<Bt_Lob> hazir;/*doluysa halkalar yerine bu loblar (ağacın dibine göre)*/};
static vector<Bt_Lob> bt_loblar(V3 b,const Bt_Agac&A,int sd,V3 eg){vector<Bt_Lob> L;f H=A.h-A.gh,a0=bt_z(sd,1,20)*6.28f;int no=0;
 for(auto&h:A.hk){a0+=1.1f;for(int i=0;i<h.n;i++,no++){f a=a0+i*6.28318f/h.n+(bt_z(no,sd,21)-.5f)*.56f,q=A.R*h.uz*(.86f+.26f*bt_z(no,sd,22)),r=A.R*h.ir*(.98f+.26f*bt_z(no,sd,23)),y=A.gh+H*h.yk+(bt_z(no,sd,24)-.5f)*.1f*H;y=min(y,A.h-r*A.bas*.96f);
   L.push_back({b+eg+V3{cosf(a)*q,y,sinf(a)*q},{r,r*A.bas,r}});}}
 if(A.dolgu>0&&A.hk.size()>1&&LOD<2){f r=A.R*A.dolgu;L.insert(L.begin(),{b+eg+UP*(A.gh+H*.52f),{r,min(H*.42f,r*A.bas*1.15f),r}});}return L;}
// gövde: kök boynundan çatala. kr(i, j): kabuk rengi (alaca çınar, benekli huş); boşsa düz
static void bt_govde(V3 b,V3 tepe,f r,V3 kabuk,int sd,f kok=.55f,function<V3(f,int,int)> kr=nullptr,f uc=.55f,int sade=0){V3 d=tepe-b;f L=bt_uz(d);
 if(sade&&LOD==1){bt_boru({b,tepe},{r*1.2f,r*.7f},sade>1?3:4,kabuk,sd,0,false);return;}
 if(LOD==2){bt_boru({b,tepe},{r*1.25f,r*.7f},3,kabuk,sd,0,false);return;}
 V3 y1=norm(cross(d,V3{1,0,.3f})),y2=norm(cross(d,y1));f fz=bt_z(sd,3,30)*6.28f;static const f TT[]={0,.035f,.08f,.15f,.26f,.42f,.6f,.8f,1},T1[]={0,.08f,.3f,.65f,1};static const f T2[]={0,.1f,.45f,1};const f*tt=LOD||sade?T2:TT;int nt=LOD||sade?4:9,n=LOD?5:sade?8:14;
 vector<V3> p;vector<f> rr;for(int i=0;i<nt;i++){f t=tt[i];V3 o=(y1*sinf(t*3.6f+fz)+y2*sinf(t*2.3f+fz*1.7f))*(L*.022f*sstep(0,.3f,t));p.push_back(b+d*t+o);rr.push_back(r*(1-(1-uc)*t)*(1+.75f*expf(-t*L/max(.05f,r*2.4f))));}
 if(kr)bt_boru(p,rr,n,[&](int i,int j){return kr(tt[i],i,j);},sd,LOD?kok*.5f:kok,false);else bt_boru(p,rr,n,[&](int i,int j){return kabuk*((i<2?.95f:.98f)+.03f*bt_z(j/2,sd+i/2,31));},sd,LOD?kok*.5f:kok,false);}
// her lobun dışa bakan yüzüne küçük loblar: taç bulut gibi kabarır. n: lob başına, ir: ana loba oranla irilik
static vector<Bt_Lob> bt_kabart(const vector<Bt_Lob>&L,int n,f ir,int sd){vector<Bt_Lob> K=L;V3 orta=bt_orta(L);for(size_t z=0;z<L.size();z++){const Bt_Lob&l=L[z];V3 dis=norm(l.c-orta+UP*(l.r.y*.6f));for(int i=0;i<n;i++){f a=(i+bt_z(z,sd,40))*6.28318f/n,e=.55f+.75f*bt_z(i,sd+(int)z,41);V3 d=norm(dis*cosf(e)+bt_teget(dis,a)*sinf(e));if(d.y<-.25f){d.y=-.25f;d=norm(d);}
   f k=ir*(.8f+.4f*bt_z(i,sd+(int)z,42));K.push_back({l.c+d*l.r*(1.02f-k*.45f),l.r*k});}}return K;}
// ağacın tamamı. Dönen: loblar (meyve, sarkan dal gibi ekler için)
static vector<Bt_Lob> bt_agac(V3 b,const Bt_Agac&A,int sd,function<V3(f,int,int)> kr=nullptr){f H=A.h-A.gh;V3 eg={(bt_z(sd,1,25)-.5f)*2*A.egik*A.h,0,(bt_z(sd,2,25)-.5f)*2*A.egik*A.h};vector<Bt_Lob> L;if(A.hazir.empty())L=bt_loblar(b,A,sd,eg);else for(auto l:A.hazir){l.c=l.c+b;L.push_back(l);}V3 catal=b+eg+UP*(A.gh+H*.42f);
 bt_govde(b,catal,A.gr,A.kabuk,sd,A.kok,kr,.55f,A.sade);
 if(A.dal&&!A.sade&&LOD==0){int no=0;for(auto&l:L){no++;f t=clampf((l.c.y-b.y-A.gh)/H,0,1);if(t>.75f)continue;V3 k=b+eg*(.55f+.3f*t)+UP*(A.gh*(.80f+.16f*bt_z(no,sd,26))+H*.34f*t);f r=A.gr*(.46f-.16f*t);bt_dal(k,l.c+UP*(l.r.y*.15f),r,r*.3f,LOD?4:6,A.kabuk*.95f,sd+no,.10f,LOD?2:4);}}
 bt_esle([&]{
  if(LOD==0&&A.sade){/*gömülü ağaç: tek yuvarlak gövde hacmi + sekizgen kesitli çıkıntılar (veri az yer tutsun)*/V3 a={1e9,1e9,1e9},u={-1e9,-1e9,-1e9};for(auto&l:L){a={min(a.x,l.c.x-l.r.x),min(a.y,l.c.y-l.r.y),min(a.z,l.c.z-l.r.z)};u={max(u.x,l.c.x+l.r.x),max(u.y,l.c.y+l.r.y),max(u.z,l.c.z+l.r.z)};}
   vector<Bt_Lob> K;K.push_back({(a+u)*.5f,(u-a)*V3{.44f,.46f,.44f}});bt_kutle(K,A.o,sd,-1e9f,1);size_t i0=T.size();bt_kutle(L,A.o,sd+3,-1e9f,-2);size_t j=i0;for(size_t i=i0;i<T.size();i++){V3 m=(T[i].p[0]+T[i].p[1]+T[i].p[2])*(1/3.f);if(bt_ic(K[0],m)>.84f)T[j++]=T[i];}T.resize(j);K.insert(K.end(),L.begin(),L.end());bt_ortu(K,A.o,sd);return;}
  if(LOD==0){vector<Bt_Lob> K=A.kabar>0?bt_kabart(L,A.kabar,A.kabarIr,sd):L;bt_kutle(K,A.o,sd);bt_ortu(K,A.o,sd);return;}
  // orta uzaklık: aynı loblar, sekizgen kesitli küreler, yalnız dışta kalan yüzler; en üstteki lob daha yuvarlak
  V3 mn={1e9,1e9,1e9},mx={-1e9,-1e9,-1e9};for(auto&l:L){mn={min(mn.x,l.c.x-l.r.x),min(mn.y,l.c.y-l.r.y),min(mn.z,l.c.z-l.r.z)};mx={max(mx.x,l.c.x+l.r.x),max(mx.y,l.c.y+l.r.y),max(mx.z,l.c.z+l.r.z)};}
  if(LOD==1&&A.sade){vector<Bt_Lob> K;K.push_back({(mn+mx)*.5f-UP*((mx.y-mn.y)*.04f),(mx-mn)*V3{.46f,.42f,.46f}});{Bt_Ortu o=A.o;o.lobTon=true;bt_kutle(K,o,sd,-1e9f,1);}if(A.sade==1){Bt_Ortu o=A.o;o.lobTon=true;vector<Bt_Lob> U(L.end()-1,L.end());U[0].r=U[0].r*1.08f;size_t i0=T.size();bt_kutle(U,o,sd+5,-1e9f,-2);size_t j=i0;for(size_t i=i0;i<T.size();i++){V3 m=(T[i].p[0]+T[i].p[1]+T[i].p[2])*(1/3.f);if(bt_ic(K[0],m)>.8f)T[j++]=T[i];}T.resize(j);}return;}
  if(LOD==1){Bt_Ortu o=A.o;o.lobTon=true;o.lod1Yaprak=110;vector<Bt_Lob> D=L;for(auto&l:D)l.r=l.r*1.04f;/*en iri altı lob yuvarlak (80 üçgen), ötekiler sekizgen kesitli*/vector<int> sr(D.size()),dl(D.size(),-2);for(size_t i=0;i<sr.size();i++)sr[i]=i;sort(sr.begin(),sr.end(),[&](int a,int b){return D[a].r.x*D[a].r.y>D[b].r.x*D[b].r.y;});for(size_t i=0;i<sr.size()&&i<6;i++)dl[sr[i]]=1;BT_DIL=&dl;bt_kutle(D,o,sd,-1e9f,1);BT_DIL=nullptr;bt_ortu(D,o,sd);return;}
  if(0){vector<Bt_Lob> U(L.end()-1,L.end()),D(L.begin(),L.end()-1);size_t i0=T.size();size_t j=i0;for(size_t i=i0;i<T.size();i++){V3 m=(T[i].p[0]+T[i].p[1]+T[i].p[2])*(1/3.f);bool ic=false;for(auto&l:D)if(bt_ic(l,m)<.8f)ic=true;if(!ic)T[j++]=T[i];}T.resize(j);return;}
  // uzak: tacı saran tek yuvarlak hacim
  vector<Bt_Lob> K;K.push_back({(mn+mx)*.5f,(mx-mn)*.45f});bt_kutle(K,A.o,sd,-1e9f,A.uzakDil);});
 return L;}

// sarkan sürgün (söğüt, huş): a'dan aşağı, 'dis' yönünde hafif açılan eğri boyunca karşılıklı küçük yapraklar. Uzakta uca incelen şerit
static void bt_salkim(V3 a,V3 dis,f boy,f yb,f oran,V3 c,int adet,int sd){V3 yan=norm(cross(UP,dis));auto E=[&](f t){return a+dis*(boy*.18f*sinf(t*2.4f))-UP*(boy*t)+yan*(boy*.04f*sinf(t*5+sd));};
 if(LOD){/*uzakta: iki ucu dar, ortası geniş yumuşak şerit (sivri levha değil)*/if(LOD==2)return;int par=3;f en=yb*1.15f;V3 p=a,n=norm(dis+UP*.3f);static const f W[]={.35f,1.f,.8f,0};for(int i=0;i<par;i++){f t=(f)(i+1)/par;V3 q=E(t);f w0=W[i],w1=W[i+1];V3 s=yan*(en/2);ys_t(p-s*w0,p+s*w0,q+s*w1,n,n,n,c,LEAF);if(w1>0)ys_t(p-s*w0,q+s*w1,q-s*w1,n,n,n,c,LEAF);p=q;}return;}
 for(int i=0;i<adet;i++){f t=(i+.3f)/adet;V3 p=E(t),tg=norm(E(t+.05f)-p);f k=i&1?1.f:-1.f;V3 yon=norm(tg*.92f+(yan*k+dis*.35f)*.38f),ya=norm(cross(dis,yon)),us=cross(yon,ya);if(dot(us,dis)<0){us=us*-1;ya=ya*-1;}
  f b=yb*(.8f+.4f*bt_z(i,sd,50))*(1-.25f*t);bt_yaprak(p,yon,ya,us,b,b*oran,norm(dis+UP*.35f),c*(.96f+.04f*(int)(bt_z(i,sd,51)*3)),0);}}

// kuru / kışlık ağaç: kavisli, çatallanan dallar
static void bt_catal(V3 a,V3 d,f l,f r,int der,int sd,V3 c){int son=LOD==0?4:LOD==1?2:1;if(LOD==2&&der)l*=1.75f;V3 b=a+d*l;if(LOD<2||der<2){if(LOD==2)bt_boru({a,b},{r*1.5f,r*.9f},3,c,sd,0,false);else bt_dal(a,b,r,r*.62f,der<2?(LOD?5:10):(LOD?3:6),c,sd,der?.09f:.03f,der<2?4:3);}
 if(der>=son)return;int n=der==0?4:bt_z(sd,der,60)<.45f?3:2;for(int i=0;i<n;i++){f an=(i+bt_z(sd,i,61)*.6f)*6.28f/n+sd;V3 s=norm(cross(d,fabsf(d.y)>.9f?V3{1,0,0}:UP)),t=cross(d,s);f ac=.42f+.35f*bt_z(sd,i,62);V3 e=norm(d*cosf(ac)+(s*cosf(an)+t*sinf(an))*sinf(ac)+UP*.12f);
  bt_catal(i?a+d*(l*(.72f+.28f*bt_z(sd,i,63))):b,e,l*(.60f+.2f*bt_z(sd,i,64)),r*.60f,der+1,sd*3+i*7+1,c);}}

// ------------------------------------------------------------------ sokak ve kır ağaçları (tür başına siluet). k: çeşit
static V3 bt_ton(int k){static const V3 t[]={{1,1,1},{1.07f,1.03f,.93f},{.93f,.98f,1.0f},{1.03f,.98f,.98f}};return t[k&3];}
enum{BT_MESE,BT_CINAR,BT_IHLAMUR,BT_HUS,BT_KAYIN,BT_AKCAAGAC,BT_KIRAZ,BT_ELMA,BT_CAM,BT_LADIN,BT_KAVAK,BT_SOGUT,BT_GENC,BT_KURU};
static void bt_tur(int tur,const Fr&F,int k){V3 b=F.P(0,0,0);int sd=tur*131+k*17+5;V3 tn=bt_ton(k);Bt_Agac A;A.o.taze=hx(0xb4bd62);
 auto renk=[&](uint32_t a,uint32_t c){A.o.koyu=hx(a)*tn;A.o.acik=hx(c)*tn;A.o.taze=mix(A.o.acik,hx(0xcfe070),.5f);};
 auto olcu=[&](f h,f gh,f R,f gr,uint32_t kabuk){A.h=h;A.gh=h*gh;A.R=h*R;A.gr=gr;A.kabuk=hx(kabuk);};
 switch(tur){
 case BT_MESE:{f h=k%3==0?12.f:k%3==1?10.2f:13.6f;olcu(h,.22f,.50f,h*.036f,0x6b5747);renk(0x4d7a36,0x86ad48);A.hk={{5,.64f,.30f,.44f},{3,.38f,.64f,.46f},{1,.06f,.88f,.42f}};A.bas=.74f;A.o.oran=.70f;bt_agac(b,A,sd);break;}
 case BT_CINAR:{f h=k%2?15.f:13.f;olcu(h,.34f,.35f,h*.030f,0xb3a88e);renk(0x5d8f48,0x9cc05c);A.hk={{4,.56f,.24f,.52f},{3,.42f,.58f,.50f},{1,.0f,.90f,.48f}};A.bas=.88f;A.o.oran=.86f;A.o.yb=.30f;
  // alaca kabuk: dökülen parçaların altından açık renk
  bt_agac(b,A,sd,[&](f t,int i,int j){f z=t<.12f?1:bt_z(i*3+j/2,sd,70);return z<.20f?hx(0xc9c0a6):z<.36f?hx(0x978b72):A.kabuk*(.98f+.03f*bt_z(j/2,i+sd,71));});break;}
 case BT_IHLAMUR:{f h=k%2?12.2f:10.5f;olcu(h,.24f,.29f,h*.028f,0x6f6257);renk(0x5f9a3c,0xa6cc52);A.hk={{4,.58f,.18f,.50f},{3,.42f,.50f,.50f},{1,.05f,.86f,.46f}};A.bas=1.04f;A.o.oran=.84f;bt_agac(b,A,sd);break;}
 case BT_HUS:{f h=k%3==0?10.5f:k%3==1?9.f:12.f;olcu(h,.26f,.235f,h*.0145f+.02f,0xe2ddd0);renk(0x74a84a,0xb8d766);A.hk={{3,.60f,.12f,.40f},{3,.52f,.42f,.42f},{2,.28f,.70f,.40f},{1,.0f,.93f,.34f}};A.bas=1.08f;A.o.yb=.20f;A.o.oran=.72f;A.o.sik=.46f;A.kok=.3f;A.kabar=1;A.o.azami=760;A.dolgu=.34f;
  auto L=bt_agac(b,A,sd,[&](f t,int i,int j){return bt_z(i*5+j,sd,72)<.16f||t<.05f?hx(0x4a4542):A.kabuk*(.98f+.03f*bt_z(j,i+sd,73));});
  // salkım: lobların eteğinden sarkan ince sürgünler
  int n=LOD==0?4:LOD==1?1:0,no=0;for(auto&l:L){no++;if(no==1)continue;for(int i=0;i<n;i++){f a=bt_z(i,sd+no,74)*6.28f;V3 d={cosf(a),0,sinf(a)};bt_salkim(l.c+d*(l.r.x*.86f)-UP*(l.r.y*.25f),d,l.r.x*(1.0f+.8f*bt_z(i,sd+no,75)),.19f,.6f,A.o.koyu*1.04f,7,sd+no*9+i);}}break;}
 case BT_KAYIN:{f h=k%2?14.5f:12.6f;bool bakir=k%3==2;tn=bt_ton(k&1);olcu(h,.20f,.37f,h*.033f,0x8e8a83);renk(bakir?0x6e4a48:0x3d7440,bakir?0x94635a:0x6ea653);if(bakir)A.o.taze=hx(0xa8705e);A.hk={{4,.62f,.20f,.46f},{3,.50f,.54f,.44f},{2,.20f,.82f,.40f}};A.bas=.94f;A.kok=.8f;bt_agac(b,A,sd);break;}
 case BT_AKCAAGAC:{f h=k%2?9.2f:10.4f;static const uint32_t a[]={0x63933a,0x7d4a40,0x558a44},c[]={0xa9c64e,0xa86850,0x8fbb58};int z=k%3;tn={1,1,1};olcu(h,.24f,.37f,h*.027f,0x77695c);renk(a[z],c[z]);if(z==1)A.o.taze=hx(0xc07a52);A.hk={{5,.60f,.22f,.42f},{3,.36f,.62f,.42f},{1,.02f,.90f,.38f}};A.bas=.86f;A.o.oran=.9f;bt_agac(b,A,sd);break;}
 case BT_KIRAZ:{f h=k%2?6.2f:5.4f;bool cicek=k%3!=2;tn={1,1,1};olcu(h,.27f,.46f,h*.026f+.02f,0x6e4f48);A.hk={{5,.62f,.32f,.40f},{3,.34f,.70f,.42f}};A.bas=.74f;A.o.yb=.17f;A.o.azami=900;A.dolgu=.4f;
  if(cicek){/*çiçek açmış: yuvarlak, açık pembe / beyaz taç yaprakları; arada genç yeşil*/renk(k%3?0xe3bfc0:0xcf97a2,k%3?0xf5e6e2:0xefc4c8);A.o.koyu=mix(A.o.koyu,hx(0x8a8a58),.12f);A.o.taze=hx(0x9aa860);A.o.tazeOran=.10f;A.o.oran=.95f;A.o.sik=.62f;A.o.icKoyu=.92f;}else renk(0x5e8f3e,0x9cbb52);
  bt_agac(b,A,sd);break;}
 case BT_ELMA:{f h=k%2?4.6f:5.2f;olcu(h,.26f,.44f,h*.030f+.02f,0x6f5d4e);renk(0x56883c,0x90b94e);A.hk={{5,.58f,.30f,.44f},{2,.26f,.74f,.46f}};A.bas=.78f;A.o.yb=.16f;A.o.azami=850;A.dolgu=.4f;auto L=bt_agac(b,A,sd);
  if(LOD==0){int no=0;for(auto&l:L){no++;if(no==1)continue;for(int i=0;i<3;i++){f a=bt_z(i,sd+no,76)*6.28f,y=bt_z(i,sd+no,77)*.8f-.2f;V3 d=norm(V3{cosf(a),y,sinf(a)});ys_kure(l.c+d*l.r*1.03f,{.10f,.095f,.10f},0,k%2?hx(0xb8432f):hx(0xc9a23e));}}}break;}
 case BT_CAM:{f h=k%3==0?13.f:k%3==1?11.f:15.f;olcu(h,.46f,.26f,h*.023f,0x9a6b4c);renk(0x3b6736,0x638e4b);A.o.taze=hx(0x82aa5c);A.hk={{3,.72f,.10f,.44f},{3,.62f,.42f,.48f},{2,.38f,.70f,.48f},{1,.0f,.95f,.50f}};A.bas=.46f;A.kok=.35f;A.dolgu=0;A.kabar=2;A.kabarIr=.5f;
  /*iğne öbekleri: dar, yukarı ve dışarı bakar*/A.o.bicim=0;A.o.oran=.30f;A.o.yb=.34f;A.o.egim=.55f;A.o.sark=-.5f;A.o.sik=.60f;A.o.azami=1900;A.o.ust=.7f;bt_agac(b,A,sd);break;}
 case BT_LADIN:{f h=k%3==0?12.f:k%3==1?9.5f:14.5f,rr=h*(k%2?.235f:.21f);olcu(h,.10f,.22f,h*.02f+.05f,0x6b5446);bool mavi=k%4==3;tn={1,1,1};/*mavi payı düşük: oyunun ışığı B/G > 0,7 yeşili turkuaza çevirir*/renk(mavi?0x446f4a:0x335f30,mavi?0x739b68:0x578744);A.o.taze=mavi?hx(0x93b684):hx(0x7da858);
  // üst üste etekler: her kat basık bir lob, yukarı doğru daralır; tepe sivri
  int kat=LOD==0?9:3;for(int i=0;i<kat;i++){f t=(f)i/kat,y=h*(.13f+.80f*powf(t,.92f)),r=rr*(1-t*.93f)*(.94f+.12f*bt_z(i,sd,78))+.12f;A.hazir.push_back({{0,y,0},{r,h*(LOD?.25f:.085f)+r*.16f,r}});}A.hazir.push_back({{0,h*.90f,0},{rr*.16f+.1f,h*.10f,rr*.16f+.1f}});
  A.dal=false;A.kabar=0;A.kok=.3f;A.egik=.012f;A.o.bicim=0;A.o.oran=.34f;A.o.yb=.36f;A.o.egim=.30f;A.o.sark=1.4f;A.o.sik=.72f;A.o.azami=2000;A.o.ust=.35f;A.o.pur=.07f;A.uzakDil=-3;bt_agac(b,A,sd);break;}
 case BT_KAVAK:{f h=k%2?16.f:13.5f,r=h*.088f;olcu(h,.09f,.09f,h*.021f,0x7d7264);renk(0x55893c,0x96c050);int N=LOD==0?7:5;
  for(int i=0;i<N;i++){f t=(i+.5f)/N,q=r*(t<.3f?.66f+.34f*sstep(0,.3f,t):1-.80f*powf((t-.3f)/.7f,1.7f)),a=i*2.4f+sd;A.hazir.push_back({{cosf(a)*q*.22f,h*(.10f+.84f*t),sinf(a)*q*.22f},{q,h*.86f/N*.95f,q}});}
  A.dal=false;A.kabar=LOD?0:2;A.kabarIr=.55f;A.kok=.4f;A.egik=.008f;A.o.sark=-1.2f;A.o.egim=.2f;A.o.yb=.24f;A.o.oran=.7f;A.o.ust=.15f;A.o.azami=1150;bt_agac(b,A,sd);break;}
 case BT_SOGUT:{f h=k%2?9.5f:8.2f;olcu(h,.24f,.52f,h*.042f,0x6a5a4b);renk(0x7fa846,0xc0d868);A.hk={{5,.58f,.46f,.36f},{3,.28f,.80f,.38f}};A.bas=.74f;A.kabar=1;A.o.oran=.34f;A.o.yb=.36f;A.o.bicim=0;A.o.sik=.5f;A.o.azami=900;A.kok=.8f;auto L=bt_agac(b,A,sd);
  // perde: tacın çevresinden yere doğru sarkan sürgünler
  int n=LOD==0?64:LOD==1?30:0;for(int i=0;i<n;i++){f a=i*2.39996f+k,z=.60f+.44f*bt_z(i,sd,80);V3 d={cosf(a),0,sinf(a)},p=b+d*(A.R*z);const Bt_Lob*en=&L[0];f u=1e9;for(auto&l:L){f q=len(P2{l.c.x-p.x,l.c.z-p.z});if(q<u&&&l!=&L[0]){u=q;en=&l;}}
   f y=en->c.y+en->r.y*(.15f+.4f*bt_z(i,sd,81));if(z<.8f)y-=en->r.y*.5f;f boy=min(y-.45f-bt_z(i,sd,82)*1.6f,h*(.42f+.22f*bt_z(i,sd,83)));bt_salkim({p.x,y,p.z},d,boy,LOD==0?.44f:LOD==1?.75f:1.f,.26f,mix(A.o.koyu*.96f,A.o.acik,.25f+.5f*bt_z(i,sd,84)),max(4,(int)(boy/.30f)),sd+i*3);}break;}
 case BT_GENC:{f h=k%2?4.6f:5.2f;static const uint32_t a[]={0x62a03e,0x74a23c,0x8a6a48},c[]={0xa0cf52,0xb4cf56,0xbf8a50};tn={1,1,1};olcu(h,.44f,.215f,.05f,0x7a6858);renk(a[k%3],c[k%3]);A.hk={{3,.50f,.25f,.62f},{1,.05f,.72f,.70f}};A.bas=1.12f;A.o.yb=.15f;A.o.azami=520;A.kok=.2f;A.dolgu=0;A.uzakDil=0;A.egik=.015f;bt_agac(b,A,sd);break;}
 default:{f h=k%2?8.6f:7.2f;V3 c=k%3==1?hx(0x9a9186):hx(0x6d5d52);if(LOD<2)bt_govde(b,b+UP*(h*.20f),h*.032f,c,sd,.35f,nullptr,.92f);bt_catal(b+UP*(LOD<2?h*.18f:0),norm({(bt_z(sd,1,85)-.5f)*.12f,1,(bt_z(sd,2,85)-.5f)*.12f}),h*(LOD<2?.18f:.34f),h*.03f,0,1+(int)(bt_z(sd,3,85)*899),c);}}}

// ------------------------------------------------------------------ şerit, çiçek
// kavisli, uca incelen şerit (ot, saz, lale yaprağı, sap): p dipten, d yatay eğilme yönü; egri: ucun yana kaçışı (boya oran)
static void bt_serit(V3 p,V3 d,f h,f en,V3 c,f egri,int par=3,f ucEn=0,Mat m=LEAF){if(LOD)par=LOD==1?min(par,2):1;V3 s=norm(cross(UP,d))*(en/2);auto E=[&](f t){return p+UP*(h*(t-.12f*egri*t*t))+d*(egri*h*t*t);};
 V3 a=E(0),ta=norm(E(.05f)-a);for(int i=0;i<par;i++){f t0=(f)i/par,t1=(f)(i+1)/par;V3 b=E(t1),tb=norm(E(min(1.f,t1+.05f))-E(t1-.05f));f w0=1-(1-ucEn)*t0*t0,w1=1-(1-ucEn)*t1*t1;V3 na=norm(cross(s,ta)),nb=norm(cross(s,tb));if(na.y<0)na=na*-1;if(nb.y<0)nb=nb*-1;
  V3 cc=c*(.90f+.16f*(t0+t1)*.5f);if(w1<.02f)ys_t(a-s*w0,a+s*w0,b,na,na,nb,cc,m);else ys_q(a-s*w0,a+s*w0,b+s*w1,b-s*w1,na,na,nb,nb,cc,m);a=b;ta=tb;}}
// taç yaprağı: yuvarlak uçlu, hafif çanak (kenarlar ve uç yukarı kıvrık), normaller çanağı izler. p göbek, yon dışarı, n çiçeğin baktığı yön
static void bt_tacyaprak(V3 p,V3 yon,V3 yan,V3 n,f boy,f en,f canak,V3 c){V3 L=p+yon*(boy*.58f)-yan*(en*.5f)+n*(boy*canak*.30f),R=L+yan*en,TL=p+yon*(boy*.94f)-yan*(en*.27f)+n*(boy*canak*.42f),TR=TL+yan*(en*.54f);
 V3 nb=norm(n+yon*.25f),nl=norm(n-yon*(canak*.5f)+yan*.45f),nr=norm(n-yon*(canak*.5f)-yan*.45f),ntl=norm(n-yon*(.25f+canak*.7f)+yan*.25f),ntr=norm(n-yon*(.25f+canak*.7f)-yan*.25f);
 ys_t(p,L,TL,nb,nl,ntl,c,LEAF);ys_t(p,TL,TR,nb,ntl,ntr,c,LEAF);ys_t(p,TR,R,nb,ntr,nr,c,LEAF);}
// geniş yaprak (hosta, lale, sardunya): dipten kavisle yükselip ucu sarkar; üç dilim, yuvarlak uç, orta damar boyunca hafif oluk
static void bt_genisyaprak(V3 p,V3 d,f boy,f en,V3 c,f kalk=.55f,int par=3){if(LOD)par=LOD==1?2:1;V3 yan=norm(cross(UP,d));auto E=[&](f t){return p+d*(boy*t*(.55f+.45f*t))+UP*(boy*(kalk*t-(kalk+.12f)*t*t*.8f));};static const f W3[]={.30f,1.f,.78f,.26f},W2[]={.34f,1.f,.30f},W1[]={.6f,.5f};const f*W=par==3?W3:par==2?W2:W1;
 V3 a0=E(0)-yan*(en*.5f*W[0]),a1=E(0)+yan*(en*.5f*W[0]),na=norm(cross(yan,E(.1f)-E(0)));if(na.y<0)na=na*-1;for(int i=1;i<=par;i++){f t=(f)i/par;V3 m=E(t),tg=norm(E(min(1.f,t+.08f))-E(t-.08f)),nn=norm(cross(yan,tg));if(nn.y<0)nn=nn*-1;f w=en*.5f*W[i];V3 b0=m-yan*w+nn*(w*.22f),b1=m+yan*w+nn*(w*.22f);
  ys_q(a0,a1,b1,b0,norm(na+yan*.3f),norm(na-yan*.3f),norm(nn-yan*.3f),norm(nn+yan*.3f),c*(.94f+.1f*t),LEAF);a0=b0;a1=b1;na=nn;}}
// çiçek başı: n yönüne bakan, 'tac' taç yapraklı çiçek. cuk: çanak derinliği (0 yassı papatya, 1 lale gibi kapalı). Uzakta tek renkli küçük yıldız
static void bt_cicekbasi(V3 p,V3 n,f r,V3 renk,V3 gobek,int tac,f cuk,int sd,f oran=.55f,bool gb=true){bool sade=oran<0;oran=fabsf(oran);V3 s=bt_teget(n,bt_z(sd,1,100)*6.28f),t=cross(n,s);
 if(LOD){/*orta uzaklık: kubbeli altıgen benek; uzak: üçgen*/int m=LOD==1?6:3;f R=r*(LOD==1?.72f:1.5f);V3 u=p+n*(R*.45f);for(int i=0;i<m;i++){f a=i*6.2832f/m,b=(i+1)*6.2832f/m;V3 d0=s*cosf(a)+t*sinf(a),d1=s*cosf(b)+t*sinf(b);ys_t(u,p+d0*R,p+d1*R,n,norm(n*.5f+d0),norm(n*.5f+d1),renk,LEAF);}return;}
 for(int i=0;i<tac;i++){f a=(i+.2f*bt_z(i,sd,101))*6.2832f/tac;V3 d=s*cosf(a)+t*sinf(a),y=cross(n,d);V3 yon=norm(d*(1-cuk*.82f)+n*(.18f+cuk)),us=norm(n-yon*dot(n,yon));f b=r*(.9f+.2f*bt_z(i,sd,102));V3 c=renk*(.94f+.03f*(i%3));
  if(sade)bt_yaprak(p+d*(r*.10f),yon,y,us,b,b*oran,norm(n+d*.45f),c,2);else bt_tacyaprak(p+d*(r*.06f),yon,y,us,b,b*oran*1.25f,.35f+cuk*.5f,c);}
 if(cuk<.6f&&!sade&&gb){V3 u=p+n*(r*.14f);f g=r*.24f;for(int i=0;i<5;i++){f a=i*1.2566f,b=a+1.2566f;V3 d0=s*cosf(a)+t*sinf(a),d1=s*cosf(b)+t*sinf(b);ys_t(u,p+d0*g+n*(r*.05f),p+d1*g+n*(r*.05f),n,norm(n+d0),norm(n+d1),gobek,LEAF);}}}
// çiçek türleri: sap + yaprak + baş. p: toprak noktası, boy: bitkinin boyu
enum{BT_LALE,BT_PAPATYA,BT_SARDUNYA,BT_LAVANTA,BT_YILDIZ};
static void bt_cicek(int tur,V3 p,f boy,V3 renk,V3 yesil,int sd){f a=bt_z(sd,1,110)*6.28f;V3 d={cosf(a),0,sinf(a)},yan={-d.z,0,d.x};f eg=.10f+.18f*bt_z(sd,2,110);V3 tepe=p+UP*(boy*(1-.12f*eg))+d*(eg*boy),n=norm(UP+d*(.5f+eg));
 if(LOD==2){bt_cicekbasi(p+UP*(boy*.9f),UP,boy*(tur==BT_LAVANTA?.18f:.3f),renk,renk,3,0,sd);return;}
 switch(tur){
 case BT_LALE:{bt_serit(p,d,boy*.96f,.022f,yesil*.95f,eg,3,.8f);if(!LOD)for(int i=0;i<2;i++){V3 e=i?d*-1+yan*.4f:d+yan*-.3f;if(i&&sd%3)break;bt_genisyaprak(p,norm(e),boy*.62f,boy*.20f,yesil,1.25f);}bt_cicekbasi(tepe,norm(UP+d*.2f),boy*.36f,renk,renk*.8f,5,.66f,sd,.74f);break;}
 case BT_PAPATYA:{bt_serit(p,d,boy*.97f,.018f,yesil*.9f,eg,2,.8f);if(!LOD)bt_genisyaprak(p,yan,boy*.42f,boy*.13f,yesil,.9f,2);bt_cicekbasi(tepe,n,boy*.36f,renk,hx(0xe2b23f),7,.08f,sd,.40f);break;}
 case BT_SARDUNYA:{bt_serit(p,d,boy*.9f,.02f,yesil*.9f,eg,2,.8f);/*top hâlinde küçük çiçekler*/int m=LOD?1:3;for(int i=0;i<m;i++){f b=i*2.1f+a;V3 e=norm(V3{cosf(b)*.6f,.7f,sinf(b)*.6f});bt_cicekbasi(tepe+e*(boy*.10f),norm(e+n*.3f),boy*(LOD?.24f:.21f),renk*(i&1?.94f:1.f),renk*1.1f,4,.2f,sd+i,.8f);}
  if(!LOD)for(int i=0;i<2;i++){f b=i*2.6f+a+1;V3 e={cosf(b),0,sinf(b)};bt_genisyaprak(p+UP*(boy*.08f),e,boy*.5f,boy*.36f,yesil*(.95f+.05f*i),.8f,2);}break;}
 case BT_LAVANTA:{bt_serit(p,d,boy*.80f,.014f,yesil*.9f,eg*.6f,2,.9f);V3 q=p+UP*(boy*.74f)+d*(eg*.6f*boy*.6f);if(LOD){bt_cicekbasi(q+UP*(boy*.1f),n,boy*.12f,renk,renk,4,0,sd);break;}
  for(int j=0;j<3;j++){f b=j*2.094f+a;V3 e={cosf(b),0,sinf(b)},y={-e.z,0,e.x};bt_tacyaprak(q,norm(UP+e*.16f),y,e,boy*.36f,boy*.15f,-.25f,renk*(.93f+.05f*j));}break;}
 default:{bt_serit(p,d,boy*.95f,.016f,yesil*.9f,eg,2,.8f);bt_cicekbasi(tepe,n,boy*.32f,renk,hx(0xf0e2a0),5,.2f,sd,.7f);}}}
// alçak yaprak öbeği: toprağın üstünde kümelenen dip yaprakları (tarhın yeşili). r yarıçap, h yükseklik
static void bt_dip(V3 c,f r,f h,V3 koyu,V3 acik,int n,int sd,f oran=.6f){if(LOD==2)return;if(LOD)n=max(3,n/2);for(int i=0;i<n;i++){f a=i*2.39996f+sd,q=sqrtf((i+.5f)/n);V3 d={cosf(a),0,sinf(a)};
  f b=h*(1.5f-.4f*q)*(.85f+.3f*bt_z(i,sd,120));bt_genisyaprak(c+d*(r*q*.25f),d,b,b*oran,mix(koyu,acik,floorf((.25f+.75f*bt_z(i,sd,121)*(1-q*.4f))*4+.5f)/4),.95f-.6f*q,2);}}

// ------------------------------------------------------------------ çalı
struct Bt_Cali{V3 koyu,acik;f yb=.10f;int azami=100;bool buyut=true;const V3*cic=nullptr;int cicSay=7;f pur=.12f;f oran=.66f;};
// kökü yerde yuvarlak çalı: r yarıçap, h yükseklik
static void bt_cali(V3 c,f r,f h,const Bt_Cali&C,int sd){Bt_Ortu o;o.koyu=C.koyu;o.acik=C.acik;o.taze=mix(C.acik,hx(0xc4cc6c),.5f);o.yb=C.yb;o.azami=C.azami;o.buyut=C.buyut;o.pur=C.pur;o.oran=C.oran;o.sik=.62f;o.ust=.35f;o.sark=1.f;o.egim=.12f;o.tazeOran=.08f;o.icKoyu=.95f;o.bicim=C.buyut?1:0;
 bt_esle([&]{vector<Bt_Lob> L;L.push_back({c+UP*(h*.42f),{r*.92f,h*.60f,r*.92f}});if(LOD==0){int n=C.buyut?1:0;f a0=bt_z(sd,1,130)*6.28f;for(int i=0;i<n;i++){f a=a0+i*6.28318f/n+(bt_z(i,sd,131)-.5f)*.8f,k=.50f+.16f*bt_z(i,sd,132);L.push_back({c+V3{cosf(a)*r*.52f,h*(.30f+.36f*bt_z(i,sd,133)),sinf(a)*r*.52f},{r*k,h*k*.8f,r*k}});}}
  if(LOD==2){/*altı üçgenli yumuşak kubbe*/V3 u=c+UP*h,k=mix(C.koyu,C.acik,.6f);for(int i=0;i<6;i++){f a=i*1.0472f,b=a+1.0472f;V3 d0={cosf(a),0,sinf(a)},d1={cosf(b),0,sinf(b)};ys_t(u,c+d0*(r*1.05f)+UP*(h*.18f),c+d1*(r*1.05f)+UP*(h*.18f),UP,norm(d0+UP*.5f),norm(d1+UP*.5f),k,LEAF);}return;}
  if(LOD==1){vector<Bt_Lob> K;K.push_back({c+UP*(h*.40f),{r*1.04f,h*.64f,r*1.04f}});Bt_Ortu q=o;q.lobTon=true;q.lod1Yaprak=C.buyut?14:0;bt_kutle(K,q,sd,c.y,1);bt_ortu(K,q,sd,c.y);return;}bt_kutle(L,o,sd,c.y);bt_ortu(L,o,sd,c.y);
  if(C.cic){int n=C.cicSay;for(int i=0;i<n;i++){int z=L.size()>1?1+i%((int)L.size()-1):0;f a=bt_z(i,sd,134)*6.28f,y=.25f+.7f*bt_z(i,sd,135),q=sqrtf(1-y*y);V3 d={cosf(a)*q,y,sinf(a)*q};V3 p=bt_yuz(L[i%2?z:0],d,o.pur,sd+(i%2?z:0)*7);if(p.y<c.y+.1f)continue;bool ic=false;for(auto&l:L)if(bt_ic(l,p)<.9f)ic=true;if(ic)continue;bt_cicekbasi(p+d*.02f,d,.07f,*C.cic*(.95f+.1f*bt_z(i,sd,136)),hx(0xe8d27a),5,.1f,sd+i,.8f);}}});}

// ------------------------------------------------------------------ yumuşak kutu hacim: budanmış çalı, çalı çit, saksı ve çiçeklik bitkisi
// B: x uzun eksen, y yukarı, z en. Taban dikdörtgeni [x0,x1]×[z0,z1] (y0), tepe [X0,X1]×[Z0,Z1] (y1): eski kesik piramit kutunun yerine geçer.
// Kesit kemerdir (yanlar dik, üst köşeler yuvarlak); uçlar planda yuvarlak kapanır. acikA / acikB: o uç açık kalır ve kesiti 'per' ile
// periyodiktir: uç uca dizilen modüllerde dikiş olmaz (çit modülleri). Yüzey hafif dalgalı, üstü küçük yapraklarla örtülü.
struct Bt_Hacim{V3 koyu,acik,taze;f yb=.10f;int azami=500;bool acikA=false,acikB=false;f per=0;f dalga=.03f;f sik=.60f;f oran=.62f;f egim=0;/*y += egim·x (yamaçta çit)*/const V3*cic=nullptr;int cicSay=0;bool kaba=false;/*yakında da seyrek ağ (küçük, çok tekrarlanan parça)*/bool buyut=true;/*bkz. Bt_Ortu*/bool kutu=false;/*orta uzaklıkta yalnız üst kenarı pahlı kutu (eski kutunun yerine: üçgen az artsın)*/};
static void bt_hacim(const Ys_B&B,f x0,f x1,f z0,f z1,f y0,f X0,f X1,f Z0,f Z1,f y1,const Bt_Hacim&A,int sd){f H=y1-y0,LX=x1-x0,LZ=z1-z0;if(H<.02f||LX<.02f||LZ<.02f)return;
 auto yer=[&](V3 q){/*kutu uzayı (x 0..LX, y 0..H, z -LZ/2..LZ/2) -> dünya; tepe dikdörtgenine doğru daralır*/f t=clampf(q.y/H,0,1.1f),sx=1+((X1-X0)/LX-1)*t,sz=1+((Z1-Z0)/LZ-1)*t;f cx=(x0+x1)/2+((X0+X1)/2-(x0+x1)/2)*t,cz=(z0+z1)/2+((Z0+Z1)/2-(z0+z1)/2)*t;f x=cx+(q.x-LX/2)*sx;return B.P(x,y0+q.y+A.egim*x,cz+q.z*sz);};
 if(LOD==2){V3 a=yer({0,0,-LZ/2}),b=yer({LX,0,-LZ/2}),c=yer({LX,0,LZ/2}),d=yer({0,0,LZ/2}),e=yer({0,H,-LZ/2}),g=yer({LX,H,-LZ/2}),h=yer({LX,H,LZ/2}),i=yer({0,H,LZ/2});V3 k=mix(A.koyu,A.acik,.45f),u=mix(A.koyu,A.acik,.8f);
  quad(a,b,g,e,B.z*-1,k,LEAF);quad(d,c,h,i,B.z,k,LEAF);if(!A.acikA)quad(a,d,i,e,B.x*-1,k,LEAF);if(!A.acikB)quad(b,c,h,g,B.x,k,LEAF);quad(e,g,h,i,B.y,u,LEAF);return;}
 f rt=min(.22f,min(LZ*.5f,H*.42f)),rc=LOD==1&&A.kutu?0:min(LZ*.5f,min(.5f,LX*.5f));f P=A.per>0?A.per:1.7f;
 // kemer: a 0..KA (m) sol dipten sağ dibe; dönen: kutu uzayında (z, y) ve normal (nz, ny)
 f dik=H-rt,yay=rt*1.5708f;auto kemer=[&](f a,f lz,P2&p,P2&n){f ust=max(0.f,lz-2*rt),KA=2*dik+2*yay+ust;a=clampf(a,0,KA);bool sag=a>KA/2;if(sag)a=KA-a;f z,y,nz,ny;if(a<dik){z=-lz/2;y=a;nz=-1;ny=0;if(a<.10f)z+=(.10f-a)*.35f;}else if(a<dik+yay){f e=(a-dik)/rt;z=-lz/2+rt*(1-cosf(e));y=dik+rt*sinf(e);nz=-cosf(e);ny=sinf(e);}else{z=-lz/2+rt+(a-dik-yay);y=H;nz=0;ny=1;}if(sag){z=-z;nz=-nz;}p={z,y};n={nz,ny};return KA;};
 // yol: s 0..KS (m) A ucundan B ucuna; uç bölgesinde plan yuvarlanır (kesit daralır, normal x'e döner)
 f ucA=A.acikA||rc<=0?0:rc*1.5708f,ucB=A.acikB||rc<=0?0:rc*1.5708f,duz=LX-(A.acikA?0:rc)-(A.acikB?0:rc),KS=ucA+duz+ucB;
 auto S=[&](f s,f a01,V3&p,V3&n){f x,ic=0,nx=0;s=clampf(s,0,KS);if(s<ucA){f e=1.5708f*(1-s/ucA);x=rc-rc*sinf(e);ic=rc*(1-cosf(e));nx=-sinf(e);}else if(ucB<=0||s<=ucA+duz+1e-4f){x=(A.acikA?0:rc)+(s-ucA);}else{f e=(s-ucA-duz)/rc;x=LX-rc+rc*sinf(e);ic=rc*(1-cosf(e));nx=sinf(e);}
  f lz=max(.004f,LZ-2*ic);P2 q,m;f KA=kemer(0,lz,q,m);kemer(a01*KA,lz,q,m);f c=sqrtf(max(0.f,1-nx*nx));V3 nn={nx*(fabsf(m.x)>.01f||ic>0?1.f:0.f),m.z,m.x*c};if(m.z>.99f)nn={nx*.0f,1,0};nn=norm(nn);
  int fz=A.per>0?0:sd;/*modülde faz ortak: komşu modülün kesitiyle aynı*/f g=6.2832f*(A.per>0?x:x0+x)/P,w=.5f*sinf(g+2.7f*q.z+(A.per>0?0:1.9f*(q.x>0?1:-1))+fz)+.3f*sinf(2*g-2.1f*q.z+fz*1.7f)+.2f*sinf(3*g+4.3f*q.z+q.x*5);f dl=A.dalga*w*sstep(0,.25f,q.z);
  V3 k={x+nn.x*dl,q.z+nn.y*dl,q.x+nn.z*dl};p=yer(k);if(A.per<=0)p=bt_izgara(p);n=norm(B.N(nn.x,nn.y,nn.z));};
 // ağ
 bool kb=LOD||A.kaba,sadeK=LOD==1&&A.kutu;int ns=sadeK?1:max(kb?1:2,(int)ceilf(duz/(BT_SABIT?3.2f:kb?1.6f:A.kutu?1.6f:.34f))),nu=kb||A.kutu?1:3;vector<f> ss;if(ucA>0)for(int i=0;i<nu;i++)ss.push_back(ucA*i/nu);for(int i=0;i<=ns;i++)ss.push_back(ucA+duz*i/ns);if(ucB>0)for(int i=1;i<=nu;i++)ss.push_back(ucA+duz+ucB*i/nu);
 vector<f> aa;{f ust=max(0.f,LZ-2*rt),KA=2*dik+2*yay+ust;vector<f> h={0};if(!kb&&A.kutu){h.push_back(dik);h.push_back(dik+yay);}else if(!kb){h.push_back(.10f);int nd=max(1,(int)ceilf((dik-.10f)/.4f));for(int i=1;i<=nd;i++)h.push_back(.10f+(dik-.10f)*i/nd);h.push_back(dik+yay/3);h.push_back(dik+yay*2/3);h.push_back(dik+yay);}else{h.push_back(dik);h.push_back(dik+yay);}
  int nt=ust>.02f?max(1,(int)ceilf(ust/(kb||A.kutu?9.f:.34f))):0;for(int i=1;i<=nt;i++)h.push_back(dik+yay+ust*i/nt);int m=h.size();for(int i=m-(nt?2:2);i>=0;i--)h.push_back(KA-h[i]);if(!nt){/*üst düzlük yok: tepe noktası tek*/}for(f v:h)aa.push_back(v/KA);}
 bt_esle([&]{int na=aa.size(),nS=ss.size();vector<V3> Pp(na*nS),Nn(na*nS);
  if(LOD==0||LOD==1){for(int i=0;i<nS;i++)for(int j=0;j<na;j++)S(ss[i],aa[j],Pp[i*na+j],Nn[i*na+j]);
   for(int i=0;i+1<nS;i++)for(int j=0;j+1<na;j++){int a=i*na+j,b=a+na;f yk=clampf((aa[j]<.5f?aa[j]:1-aa[j])*2.2f,0,1);V3 c=LOD?mix(A.koyu*.9f,A.acik,floorf(yk*3+.5f)/3):mix(A.koyu*.93f,mix(A.koyu,A.acik,.4f),floorf(yk*3+.5f)/3);ys_q(Pp[a],Pp[b],Pp[b+1],Pp[a+1],Nn[a],Nn[b],Nn[b+1],Nn[a+1],c,LEAF);}
   // kapalı uçta kesit sıfıra inmiyorsa (geniş kutu) düz kemer kapanır
   for(int e=0;e<2;e++){if(e?A.acikB:A.acikA)continue;if(LZ-2*rc<.03f)continue;int i=e?nS-1:0;V3 nn=B.x*(e?1.f:-1.f),o=(Pp[i*na]+Pp[i*na+na-1])*.5f;for(int j=0;j+1<na;j++)ys_t(o,Pp[i*na+j],Pp[i*na+j+1],nn,Nn[i*na+j],Nn[i*na+j+1],mix(A.koyu,A.acik,.3f),LEAF);}}
  if(LOD)return;
  // yapraklar: yüzeye yatık, uçları aşağı; üstte ve dışa bakan yüzde
  f KA=2*dik+2*yay+max(0.f,LZ-2*rt),alan=KS*KA,ya=A.yb*A.yb*A.oran*.5f;int N=(int)(alan*A.sik/ya),az=min(A.azami,(int)(KS*205)+30);/*çit metresi ~500 üçgen*/f yb=A.yb;if(N>az){if(A.buyut)yb*=sqrtf((f)N/az);N=az;}
  for(int i=0;i<N;i++){f s=bt_z(i,sd,140)*KS,a=bt_z(i,sd,141);if(a*KA<.06f||(1-a)*KA<.06f)continue;V3 p,n;S(s,a,p,n);V3 asagi=UP*-1+n*n.y;f al=bt_uz(asagi);V3 rt2=bt_teget(n,bt_z(i,sd,142)*6.28f);asagi=al>.2f?asagi*(1/al):rt2;V3 dt=norm(rt2+asagi*1.1f);f eg=.10f+.25f*bt_z(i,sd,143);
   V3 yon=norm(dt*cosf(eg)+n*sinf(eg)),yan=norm(cross(n,yon)),us=cross(yon,yan);if(dot(us,n)<0){us=us*-1;yan=yan*-1;}f boy=yb*(.75f+.5f*bt_z(i,sd,144));f t=clampf(n.y*.6f+.4f,0,1);V3 c=mix(A.koyu,A.acik,floorf(t*4+.5f)/4)*(.96f+.04f*(int)(bt_z(i,sd,145)*3));if(bt_z(i,sd,146)<.16f)c=mix(c,A.taze,.5f);
   bt_yaprak(p-n*(boy*.04f),yon,yan,us,boy,boy*A.oran,norm(n+UP*.12f),c,0);}
  if(A.cic)for(int i=0;i<A.cicSay;i++){f s=bt_z(i,sd,147)*KS,a=.22f+.56f*bt_z(i,sd,148);V3 p,n;S(s,a,p,n);bt_cicekbasi(p+n*.025f,n,.055f+.02f*bt_z(i,sd,149),A.cic[i%3],hx(0xe8d27a),5,.1f,sd+i,.8f);}});}
static void bt_hacim(const Fr&F,f u0,f u1,f v0,f v1,f y0,f y1,const Bt_Hacim&A,int sd){bool uz=u1-u0>=v1-v0;if(uz)bt_hacim(Ys_B{F.P(0,0,0),F.u3(),UP,F.v3()},u0,u1,v0,v1,y0,u0,u1,v0,v1,y1,A,sd);else bt_hacim(Ys_B{F.P(0,0,0),F.v3(),UP,F.u3()*-1},v0,v1,-u1,-u0,y0,v0,v1,-u1,-u0,y1,A,sd);}

// ------------------------------------------------------------------ ot, saz, tarh, sarmaşık
// ot tutamı: ortadan dışa yayılan kavisli, uca incelen şeritler
static void bt_ot(V3 c,f r,f h,V3 renk,int n,int sd,f en=.045f){if(LOD)n=LOD==1?max(4,n/4):max(3,n/6);f b=LOD==0?1:LOD==1?1.7f:3.f;for(int i=0;i<n;i++){f a=i*2.39996f+sd,q=sqrtf((i+.5f)/n);V3 d={cosf(a),0,sinf(a)};
  bt_serit(c+d*(r*q*.6f),d,h*(.55f+.5f*bt_z(i,sd,150))*(1-.25f*q),en*b,renk*(.92f+.04f*(int)(bt_z(i,sd,151)*4)),.25f+.55f*q+.2f*bt_z(i,sd,152),3);}}
// saz öbeği: uzun yapraklar, arada kadife başlı saplar. rx, rz: öbeğin yarıçapları
static void bt_saz(const Fr&F,f rx,f rz,V3 renk,int n,int sd){if(LOD)n=LOD==1?n/3:n/7;f b=LOD==0?1:LOD==1?1.8f:3.2f;for(int i=0;i<n;i++){f a=i*2.39996f,q=sqrtf((i+.5f)/n);V3 d={cosf(a),0,sinf(a)};f h=1.3f+.9f*bt_z(i,sd,160);V3 p=F.P(d.x*q*rx,d.z*q*rz,0);
  bt_serit(p,d,h,.085f*b,renk*(.9f+.05f*(int)(bt_z(i,sd,161)*4)),.14f+.22f*bt_z(i,sd,162),4);
  if(i%4==0&&LOD<2){V3 t=p+UP*(h+.08f)+d*.05f;bt_serit(p,d,h+.1f,.022f*b,renk*.88f,.04f,2,.9f);if(LOD)bt_boru({t,t+UP*.34f},{.05f,.045f},4,hx(0x6d4a36),sd,0,true);else ys_boru(vector<V3>{t,t+UP*.17f,t+UP*.34f},.052f,6,hx(0x6d4a36),.046f,true);}}}
// çiçek tarhı: [u0,u1]×[v0,v1] toprağında (yükseklik y) doğal dağılım. renk[3], tur: BT_LALE ... (karışık için -1)
static void bt_tarh(const Fr&F,f u0,f u1,f v0,f v1,f y,const V3*renk,int tur,int sd,int azami=24,f boy=.42f,V3 yesil={.43f,.51f,.27f}){f W=u1-u0,D=v1-v0,alan=W*D;int n=min(azami,max(3,(int)(alan*10.f)));BT_N[4]+=!LOD;Bt_Say _s(4);
 bt_esle([&]{if(LOD==2){int m=max(2,min(4,(int)(W/.8f)));for(int i=0;i<m;i++){V3 p=F.P(u0+W*(i+.5f)/m,(v0+v1)/2,y+boy*.55f);f r=min(W/m,D)*.62f;V3 c=mix(renk[i%3],yesil,.42f);for(int j=0;j<5;j++){f a=j*1.2566f,b=a+1.2566f;ys_t(p+UP*(boy*.3f),p+V3{cosf(a)*r,0,sinf(a)*r},p+V3{cosf(b)*r,0,sinf(b)*r},UP,norm(V3{cosf(a),.8f,sinf(a)}),norm(V3{cosf(b),.8f,sinf(b)}),c,LEAF);}}return;}
  // öbek öbek: her öbek alçak yeşil bir tümsek + dip yaprakları + aynı tür ve renkte birkaç çiçek; toprak az görünür
  int ob=max(2,min(7,(int)roundf(alan*2.3f))),ou=max(1,(int)roundf(sqrtf(ob*W/D))),ov=max(1,(int)ceilf((f)ob/ou));ob=ou*ov;int cb=max(1,n/ob);
  for(int o=0;o<ob;o++){f u=u0+W*(o%ou+.5f+(bt_z(o,sd,170)-.5f)*.45f)/ou,v=v0+D*(o/ou+.5f+(bt_z(o,sd,171)-.5f)*.4f)/ov,r=min(W/ou,D/ov)*.5f;V3 m=F.P(u,v,y);int t=tur>=0?tur:(o+sd)%4;V3 c=renk[(o+sd/3)%3];
   {Bt_Ortu q;q.koyu=yesil*.80f;q.acik=yesil*1.05f;q.taze=q.acik;q.pur=.10f;q.icKoyu=1;if(LOD){V3 tp=m+UP*(boy*.46f),k=yesil*.95f;for(int i=0;i<6;i++){f a=i*1.0472f,b=a+1.0472f;V3 d0={cosf(a),0,sinf(a)},d1={cosf(b),0,sinf(b)};ys_t(tp,m+d0*(r*1.45f),m+d1*(r*1.45f),UP,norm(d0+UP*.6f),norm(d1+UP*.6f),k,LEAF);}}else{vector<Bt_Lob> K={{m,{r*1.55f,boy*.46f,r*1.55f}}};bt_kutle(K,q,sd+o,y,1);}}
   if(LOD==1){int z=5;for(int i=0;i<z;i++){f a=i*2.4f+o,g=r*.7f*sqrtf((i+.5f)/z);bt_cicekbasi(m+V3{cosf(a)*g,boy*(t==BT_LAVANTA?1.f:.9f),sinf(a)*g},UP,boy*(t==BT_LAVANTA?.26f:.34f),c,c,6,0,sd+i);}continue;}
   bt_dip(m+UP*(boy*.24f),r,boy*.42f,yesil*.88f,yesil*1.14f,2,sd+o*3,.62f);
   /*tümseğin üstünde sık, kısa saplı küçük çiçekler*/int z=t==BT_LAVANTA?11:t==BT_PAPATYA?7:8;for(int i=0;i<z;i++){f a=i*2.39996f+o*1.3f,g=r*1.2f*sqrtf((i+.5f)/z),e=boy*.46f*sqrtf(max(0.f,1-g*g/(r*r*2.4f)));V3 d={cosf(a),0,sinf(a)},p=m+d*g+UP*(e*.9f);V3 cc=c*(.93f+.12f*bt_z(i,sd+o,174));f h=boy*(.10f+.13f*bt_z(i,sd+o,175));V3 nn=norm(UP+d*(.25f+.5f*g/r)),tp=p+nn*h;
    if(t==BT_LAVANTA){V3 y={-d.z,0,d.x};for(int j=0;j<3;j++){f b=j*2.094f+a;V3 q={cosf(b),0,sinf(b)};bt_tacyaprak(p,norm(nn*1.6f+q*.2f),V3{-q.z,0,q.x},q,h*1.4f+boy*.2f,boy*.12f,-.25f,cc*(.93f+.05f*j));}(void)y;continue;}
    bt_serit(p-nn*(boy*.1f),d,h+boy*.1f,.014f,yesil*.8f,.1f,1,.8f);bt_cicekbasi(tp,nn,boy*(t==BT_PAPATYA?.26f:.24f),cc,hx(0xe2b23f),t==BT_PAPATYA?6:5,t==BT_LALE?.6f:t==BT_SARDUNYA?.3f:.1f,sd*7+o*31+i,t==BT_PAPATYA?.42f:.72f,t==BT_PAPATYA);}}});}
// duvar sarmaşığı: B.x duvar boyunca, B.y yukarı, B.z duvardan dışarı; taban B.o. ~w × h alana yayılır (ortası geniş, tepesi sivri)
static void bt_sarmasik(const Ys_B&B,f w,f h,V3 koyu,V3 acik,V3 dal,int sd,int azami=250){
 if(LOD<2)for(int i=0;i<3;i++){f x0=(-.17f+i*.13f)*w,x1=(-.33f+i*.32f)*w,yk=h*(.58f+.1f*i);vector<V3> p;vector<f> r;int n=LOD?2:5;for(int j=0;j<=n;j++){f t=(f)j/n;p.push_back(B.P(x0+(x1-x0)*t+.12f*w*sinf(t*4+i)*t*(1-t),yk*t,.045f));r.push_back(.04f-.022f*t);}bt_boru(p,r,LOD?3:5,dal,sd+i,0,false);}
 bt_esle([&]{int n=LOD==0?azami:LOD==1?max(8,azami/9):max(4,azami/40);f yb=LOD==0?.20f:LOD==1?.40f:1.1f;
  for(int i=0;i<n;i++){f t=(i+.5f)/n,y=h*(.06f+.93f*t),g=w*.5f*(.45f+.75f*n2(y*.9f,sd,3))*(t>.75f?(1-t)*2.6f+.35f:1),x=(bt_z(i,sd,180)*2-1)*g;f z=.04f+.07f*bt_z(i,sd,181);
   f a=(bt_z(i,sd,182)-.5f)*(LOD==1?5.5f:1.9f);V3 yon=norm(B.N(sinf(a),-cosf(a),.22f)),yan=norm(cross(B.z,yon)),us=cross(yon,yan);if(dot(us,B.z)<0){us=us*-1;yan=yan*-1;}f b=yb*(.75f+.5f*bt_z(i,sd,183));V3 nn=norm(B.z+B.x*((bt_z(i,sd,184)-.5f)*.5f)+UP*(.15f+.3f*bt_z(i,sd,185)));
   V3 c=mix(koyu,acik,floorf(bt_z(i,sd,186)*4+.5f)/4)*(.92f+.14f*t);bt_yaprak(B.P(x,y+b*.4f,z),yon,yan,us,b,b*(LOD==1?(.7f+.5f*bt_z(i,sd,187)):.86f),nn,c,LOD==2?0:1);}});}

// ------------------------------------------------------------------ eski adların yerine geçenler (sokak.h, bahce.h, ozel.h, anit.h, dukkan.h, tesis.h, yapilar.h sarmalayıcıları)
// yaprak öbeği (eski sk_kume: tırtıklı düz levha). Yakında: ortadan yayılan yapraklar; çok küçükse (r < 11 cm) beş taç yapraklı çiçek. Uzakta yumuşak kubbe
static void bt_kume(V3 c,V3 n,f r,f kub,int m,V3 dis,V3 col,int sd){V3 s=norm(cross(n,fabsf(n.y)>.9f?V3{1,0,0}:UP)),t=cross(n,s);
 BT_N[5]+=!LOD;Bt_Say _s(5);if(LOD==0&&!BT_SABIT){if(r<.115f){bt_cicekbasi(c,n,r*1.05f,col,mix(col,hx(0xe8d27a),.6f),5,.12f,sd,.8f);return;}int y=r>.3f?7:6;for(int i=0;i<y;i++){f a=(i+.6f*bt_z(i,sd,190))*6.28318f/y;V3 d=s*cosf(a)+t*sinf(a),ya=cross(n,d);f e=kub*(.7f+.5f*bt_z(i,sd,191));V3 yon=norm(d+n*(.22f-e)),us=norm(n+d*(e-.22f));
   bt_yaprak(c+d*(r*.06f),yon,ya,us,r*(.95f+.3f*bt_z(i,sd,192)),r*.66f,norm(n*.5f+d*.35f+dis*.5f),col*(.96f+.04f*(i%3)),1);}return;}
 m=max(5,min(m,7));V3 o=c+n*(r*.12f),no=norm(n*.6f+dis*.6f+UP*.1f);for(int i=0;i<m;i++){f a=i*6.28318f/m,b=(i+1)*6.28318f/m;V3 d0=s*cosf(a)+t*sinf(a),d1=s*cosf(b)+t*sinf(b);ys_t(o,c+d0*r-n*(kub*r),c+d1*r-n*(kub*r),no,norm(n*.55f+d0*.45f+dis*.55f),norm(n*.55f+d1*.45f+dis*.55f),col,LEAF);}}
// yerde yaprak yığını (eski sk_yigin): n0 eski küme sayısı, iriliğe çevrilir
static void bt_yigin(V3 c,f r,f h,int n0,V3 a,V3 b,int sd,const V3*cic=nullptr){Bt_Cv _c;BT_N[1]+=!LOD;Bt_Say _s(1);Bt_Cali C;C.koyu=bt_canli(a);C.acik=bt_canli(b);C.azami=n0>=9?min(100,n0*7+9):n0*3;C.buyut=n0>=9;C.yb=clampf(r*.2f,.06f,.12f);C.cic=cic;C.cicSay=cic?min(9,n0/2+2):0;bt_cali(c,r,h,C,sd);}
// eski Sk_Tac ölçüleriyle ağaç (sk_tac adı çalışmaya devam etsin). LOB: {V3 c; f r, ry;}
template<class TAC,class LOB>static vector<LOB> bt_tacEski(const Fr&F,const TAC&A){Bt_Agac B;B.h=A.h;B.gh=A.gh;B.R=A.R;B.gr=A.gr;B.kabuk=A.kabuk;for(auto&h:A.hk)B.hk.push_back({h.n,h.uz,h.yk,h.ir});B.bas=A.bas;B.o.koyu=A.yap;B.o.acik=A.yap2;B.o.taze=mix(A.yap2,hx(0xc9cc6a),.5f);
 vector<LOB> r;for(auto&l:bt_agac(F.P(0,0,0),B,bt_tohum()))r.push_back({l.c,l.r.x,l.r.y});return r;}
// yapı şablonuna gömülü yuvarlak ağaç (eski blob ağaçları). g: yaprak rengi; sade 1: LOD1 iki hacim, 2: tek hacim
static int BT_GOMULU=18;/*gömülü ağacın yaprak sayısı: yakın veri dosyasının boyu buna bağlı*/
static void bt_agacG(V3 b,f h,V3 g,int sd,int sade=1,f tac=.34f,f govde=.38f){Bt_Cv _c;BT_N[0]+=!LOD;Bt_Say _s(0);Bt_Agac A;A.h=h;A.gh=h*govde;A.R=h*tac;A.gr=h*.028f+.04f;A.kabuk=hx(0x6d5546);A.hk={{3,.50f,.30f,.72f},{1,.04f,.74f,.74f}};A.bas=.88f;A.dolgu=0;A.sade=sade;A.uzakDil=0;A.kok=.4f;
 g=bt_canli(g);A.o.koyu=g*.97f;A.o.acik=g*1.2f;A.o.icKoyu=1;A.o.taze=mix(A.o.acik,hx(0xc9cc6a),.45f);A.o.yb=clampf(h*.05f,.15f,.36f);A.o.bicim=0;A.o.azami=BT_GOMULU;A.o.buyut=false;A.o.sik=.5f;A.o.ust=.8f;A.kabar=0;bt_agac(b,A,sd);}
// saksıda top budanmış ağaççık: sap + yuvarlak taç
static void bt_topagac(V3 b,f sap,f r,V3 g,int sd){Bt_Cv _c;if(LOD<2)bt_boru({b,b+UP*(sap+r*.3f)},{.04f,.03f},LOD?4:6,hx(0x6d5546),sd,0,false);Bt_Ortu o;o.koyu=g*.92f;o.acik=g*1.16f;o.taze=mix(o.acik,hx(0xc4cc6c),.45f);o.yb=.085f;o.azami=60;o.buyut=false;o.bicim=0;o.pur=.06f;o.ust=.3f;
 vector<Bt_Lob> L={{b+UP*(sap+r),{r,r*1.02f,r}}};bt_esle([&]{bt_kutle(L,o,sd,-1e9f,LOD==2?0:-1);bt_ortu(L,o,sd);});}
// yaprak yüzeyli kutunun yerine yumuşak hacim: core.h frus ve kn_b buraya düşer (YPRF). ct tepe rengi: gövdeden çok farklıysa çiçektir
static bool bt_kutu(const Fr&F,f u0,f u1,f v0,f v1,f y0,f a0,f a1,f b0,f b1,f y1,V3 c,V3 ct){f W=u1-u0,D=v1-v0,H=y1-y0;if(min(W,D)<.07f||H<.06f||min(a1-a0,b1-b0)<.02f)return false;Bt_Cv _c;BT_N[2]+=!LOD;Bt_Say _s(2);if(!LOD)BT_N[7]+=max(W,D);Bt_Hacim A;V3 fk=ct-c;bool cicek=dot(fk,fk)>.035f;c=bt_canli(c);if(!cicek)ct=bt_canli(ct);
 A.koyu=c*.93f;A.acik=(cicek?c:mix(c,ct,.5f))*1.15f;A.taze=mix(A.acik,hx(0xc4cc6c),.4f);f kisa=min(min(W,D),H);A.yb=clampf(kisa*.24f,.05f,.11f);A.azami=(int)(max(W,D)*4.5f)+5;A.buyut=false;A.kutu=true;A.dalga=min(.03f,kisa*.08f);
 V3 ck[3]={ct,mix(ct,hx(0xf4ecdc),.4f),ct*.9f};if(cicek){A.cic=ck;A.cicSay=min(36,(int)(W*D*26)+3);}int sd=(int)lrintf(u0*131+v0*71+y0*37+W*917)+OBJ*3;
 if(W>=D)bt_hacim(Ys_B{F.P(0,0,0),F.u3(),UP,F.v3()},u0,u1,v0,v1,y0,a0,a1,b0,b1,y1,A,sd);else bt_hacim(Ys_B{F.P(0,0,0),F.v3(),UP,F.u3()*-1},v0,v1,-u1,-u0,y0,b0,b1,-a1,-a0,y1,A,sd);return true;}
static bool bt_kutuKur=(YPRF=bt_kutu,true);
// pencere / balkon çiçekliğinin bitkisi: alçak yeşil öbek + çiçekler. B.x çiçeklik boyunca; cic: çiçek renkleri (n tane), z tohum (0-1 işlevi)
template<class Z>static void bt_ciceklik(const Ys_B&B,f x0,f x1,f z0,f z1,f y0,f y1,V3 yesil,const V3*cic,int n,Z z){if(LOD)return;BT_N[3]++;Bt_Say _s(3);Bt_Hacim A;A.koyu=yesil*.92f;A.acik=yesil*1.18f;A.taze=mix(A.acik,hx(0xc4cc6c),.4f);A.kaba=true;A.yb=.075f;A.azami=(int)((x1-x0)*14)+4;A.buyut=false;A.dalga=.012f;int sd=(int)(z(1)*9999);
 bt_hacim(B,x0,x1,z0,z1,y0,x0,x1,z0,z1,y1,A,sd);int m=max(2,(int)((x1-x0)/.2f));V3 c=cic[min(n-1,(int)(z(2)*n))];for(int i=0;i<m;i++){f x=x0+(x1-x0)*(i+.2f+.6f*z(10+i))/m,q=z0+(z1-z0)*(.2f+.6f*z(40+i));V3 d=norm(B.N((z(70+i)-.5f)*.8f,1,(z(90+i)-.5f)*.8f-.25f));
   bt_cicekbasi(B.P(x,y1+.02f+.05f*z(120+i),q),d,.05f+.015f*z(150+i),c*(.94f+.1f*z(180+i)),hx(0xe8d27a),5,.15f,sd+i,z(2)<.5f?-.8f:.8f);}}
// çit modülü ve çekirdeği (cit_cizim.h): tur&1 uzun boy (1,35 m), tur&2 açık yeşil; uc: 0 iki ucu açık, 1 başı kapalı, 2 sonu kapalı, 3 ikisi de
static const V3 BT_CITR[][2]={{hx(0x3f7440),hx(0x6ea858)},{hx(0x55883a),hx(0x92bd50)}};static const f BT_CITH[]={.95f,1.35f},BT_CITE=.30f;
static const int BT_CITEGS=3;static const f BT_CITEG[BT_CITEGS]={0,.09f,.20f};/*yamaçta modülün eğim çeşitleri*/
static void bt_citmodul(const Fr&F,f L,int tur,int uc,f egim){Bt_Hacim A;A.koyu=BT_CITR[(tur>>1)&1][0];A.acik=BT_CITR[(tur>>1)&1][1];A.taze=mix(A.acik,hx(0xc4cc6c),.5f);A.per=.8f;A.acikA=!(uc&1);A.acikB=!(uc&2);A.yb=.125f;A.azami=(int)(L*115);A.egim=egim;
 bt_hacim(Ys_B{F.P(0,0,0),F.u3(),UP,F.v3()},-L/2,L/2,-BT_CITE,BT_CITE,0,-L/2,L/2,-BT_CITE,BT_CITE,BT_CITH[tur&1],A,tur*7+uc);}
