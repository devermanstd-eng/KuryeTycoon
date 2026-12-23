#include <deque>
// Hedef şehir üreticisi: oyunun kendi arsa / yol verisinden (veri.txt) örnek şehrin görünümünde
//  1) bina, ağaç, araç, lamba şablonları (3 LOD), 2) bunların yerleşimi, 3) sabit çevre mesh'i (bahçe, bordür, yol çizgisi, rıhtım, köprü, park)
// üretir ve tek ikili dosyaya yazar (hedef_sehir.bytes, gzip'siz; paketle.py sıkıştırır). İkinci iş: aynı veriden önizleme resmi.
//   ./uret veri.txt cikti.ham              → veri
//   TX=.. TZ=.. DI=.. PI=.. ./uret veri.txt - resim.ppm → önizleme (TX, TZ metre = kare × 14)
#include "yapilar.h"
vector<Tri> T;int OBJ=1;bool NS=false;int LOD=0,YAPRAK=0;f PITCH=47,DIST=330,FOVS=23.f;
bool inWater(P2){return false;}V3 groundCol(P2){return{1,1,1};}
static const f M=14.f;static const f PI=3.14159265f;
struct Arsa{string tur;int k,yan;f s0,s1,x,y,aci,en,derin,geri,bina;int tx,ty,kose,es;f ex,ey;bool yok=false;/*yerine özel yapı geldi*/P2 on()const{return{x*M,y*M};}P2 yon()const{return{cosf(aci*PI/180),sinf(aci*PI/180)};}};
struct Kenar{int s;f t0,t1,L;vector<pair<f,f>> kop;Poly p;vector<f> a;/*yay*/};
struct Cok{int t;Poly p;P2 mn,mx;};struct Isaret{string tur;int k,yan;f s0,s1,d,x,y,aci,en,boy;};struct Kopru{int k;f s0,s1,tabla;int sinif;};
static vector<Arsa> A;static vector<Kenar> E;static vector<Cok> C;static vector<Isaret> I;static vector<Kopru> B;static vector<Poly> SU,PARK,RAY,MEZAR;
struct Tarla{int tur;f aci;Poly p;};struct KirYol{int s;Poly p;};struct KirNehir{Poly p;vector<f> g;};struct Nokta{int tur;f aci;P2 p;};
static vector<Tarla> TR;static vector<KirYol> KY;static vector<KirNehir> KN;static vector<Nokta> KE,CY;static vector<P2> CF;
static f alan(const Poly&p){f a=0;for(size_t i=0;i<p.size();i++){P2 u=p[i],v=p[(i+1)%p.size()];a+=u.x*v.z-v.x*u.z;}return a/2;}
static bool icinde(const Poly&p,P2 q){bool r=false;for(size_t i=0,j=p.size()-1;i<p.size();j=i++)if((p[i].z>q.z)!=(p[j].z>q.z)&&q.x<(p[j].x-p[i].x)*(q.z-p[i].z)/(p[j].z-p[i].z)+p[i].x)r=!r;return r;}
static f sinirUzak(const Poly&p,P2 q){f m=1e9;for(size_t i=0;i<p.size();i++){P2 a=p[i],e=p[(i+1)%p.size()]-a;f t=clampf(dot(q-a,e)/max(dot(e,e),1e-6f),0,1);m=min(m,len(q-a-e*t));}return m;}
static void oku(const char*yol){ifstream g(yol);string w;int n;auto P=[&](int n){Poly p(n);for(auto&q:p){g>>q.x>>q.z;q=q*M;}while(p.size()>2&&len(p[0]-p.back())<.02f)p.pop_back();return p;};
 while(g>>w>>n){for(int i=0;i<n;i++){
  if(w=="ARSA"){Arsa a;g>>a.tur>>a.k>>a.yan>>a.s0>>a.s1>>a.x>>a.y>>a.aci>>a.en>>a.derin>>a.geri>>a.bina>>a.tx>>a.ty>>a.kose>>a.es>>a.ex>>a.ey;a.en*=M;a.derin*=M;a.geri*=M;a.bina*=M;A.push_back(a);}
  if(w=="KENAR"){Kenar e;int k;g>>e.s>>e.t0>>e.t1>>e.L>>k;while(k--){f a,b;g>>a>>b;e.kop.push_back({a*M,b*M});}int m;g>>m;e.p.resize(m);for(auto&q:e.p){g>>q.x>>q.z;q=q*M;}e.a={0};for(int j=1;j<m;j++)e.a.push_back(e.a.back()+len(e.p[j]-e.p[j-1]));e.t0*=M;e.t1*=M;e.L=e.a.back();E.push_back(e);}
  if(w=="COKGEN"){Cok c;int m;g>>c.t>>m;c.p=P(m);c.mn={1e9,1e9};c.mx={-1e9,-1e9};for(P2 q:c.p){c.mn={min(c.mn.x,q.x),min(c.mn.z,q.z)};c.mx={max(c.mx.x,q.x),max(c.mx.z,q.z)};}C.push_back(c);}
  if(w=="ISARET"){Isaret s;g>>s.tur>>s.k>>s.yan>>s.s0>>s.s1>>s.d>>s.x>>s.y>>s.aci>>s.en>>s.boy;I.push_back(s);}
  if(w=="KOPRU"){Kopru b;g>>b.k>>b.s0>>b.s1>>b.tabla>>b.sinif;B.push_back(b);}
  if(w=="TARLA"){Tarla t;int m;g>>t.tur>>t.aci>>m;t.p=P(m);if(alan(t.p)<0)reverse(t.p.begin(),t.p.end());TR.push_back(t);}
  if(w=="KIRYOL"){KirYol t;int m;g>>t.s>>m;t.p.resize(m);for(auto&q:t.p){g>>q.x>>q.z;q=q*M;}KY.push_back(t);}
  if(w=="KIRNEHIR"){KirNehir t;int m;g>>m;t.p.resize(m);t.g.resize(m);for(int j=0;j<m;j++){g>>t.p[j].x>>t.p[j].z>>t.g[j];t.p[j]=t.p[j]*M;t.g[j]*=M;}KN.push_back(t);}
  if(w=="KIREV"||w=="CIFTYAPI"){Nokta t;g>>t.tur>>t.aci>>t.p.x>>t.p.z;t.p=t.p*M;(w=="KIREV"?KE:CY).push_back(t);}
  if(w=="CIFTLIK"){P2 q;g>>q.x>>q.z;CF.push_back(q*M);}
  if(w=="RAY"||w=="MEZAR"){int m;g>>m;Poly p(m);for(auto&q:p){g>>q.x>>q.z;q=q*M;}(w=="RAY"?RAY:MEZAR).push_back(p);}
  if(w=="SU"||w=="PARK"){int m;g>>m;Poly p=P(m);if(alan(p)<0)reverse(p.begin(),p.end());(w=="SU"?SU:PARK).push_back(p);}}}}
// ------------------------------------------------------------------ şablonlar
struct Sablon{string ad;string grup;f w,d,h;int uc;/*0 ara,1 sol uç,2 sağ uç,3 ayrık*/int aile;string tip;vector<ParkYer> park;vector<Tri> lod[3];};
static f ETEK=0;
// bina duvarlarının alt kenarı yokuşta toprağa gömülsün diye aşağı uzatılır
static void etek(){size_t n=T.size();for(size_t i=0;i<n;i++){Tri t=T[i];if(fabsf(t.n[0].y)>.25f||t.m==LEAF)continue;for(int k=0;k<3;k++){V3 a=t.p[k],b=t.p[(k+1)%3];if(a.y>.02f||b.y>.02f||a.y<-.02f||b.y<-.02f)continue;V3 e=b-a;if(e.x*e.x+e.z*e.z<.35f*.35f)continue;V3 dn={0,-ETEK,0};OBJ=t.o;quad(a,b,b+dn,a+dn,t.n[k],t.c*.9f,PLAIN);}}}
static vector<Sablon> SB;static map<string,vector<int>> GR;
template<class Fn>static int sablon(string grup,f w,f d,int uc,int aile,uint64_t tohum,Fn fn){Sablon s;s.grup=grup;s.w=w;s.d=d;s.uc=uc;s.aile=aile;char b[64];sprintf(b,"%s_%02zu",grup.c_str(),GR[grup].size());s.ad=b;
 for(int l=0;l<3;l++){T.clear();obs.clear();if(!l)PKY.clear();LOD=l;BLB=0;APT=aile;OBJ=1;rs=tohum*0x9E3779B97F4A7C15ull^88172645463325252ull;for(int i=0;i<20;i++)R();Fr F{{-w/2,0},{1,0},{0,1}};fn(F);if(ETEK>0)etek();s.lod[l]=T;}
 s.park=PKY;s.h=0;for(auto&t:s.lod[0])for(auto&p:t.p)s.h=max(s.h,p.y);T.clear();LOD=0;GR[grup].push_back(SB.size());SB.push_back(s);return SB.size()-1;}
// sanayi: 0 tuğla atölye (testere dişli/beşik), 1 oluklu sac depo, 2 60'lar beton çerçeve. bütün cephelerde kapı, geniş pencere, donatı
static void depo(const Fr&F,f w,f d,int k){OBJ++;KH h=kn_tohum();int tur=k%3;V3 wl=tur==0?h.renk(REDB,1):tur==1?hx(0xaeb5b4):hx(0xc9bda6),mv=h.renk(SHOP,2),ts=tur==0?hx(0xd2c4a8):TRIM;Mat wm=tur==0?BRICK:STUCCO;f H=h.ar(6.0f,7.6f,3);bool dis=k%2;V3 rf=dis?hx(0x7d8089):hx(0x8c8078);int nt=max(2,(int)roundf(w/6.5f));f tl=w/nt,rh=tl*(dis?.34f:.3f);bool iki=H>6.6f;
 KPen p;p.st=tur==1?3:4;p.dog=tur==1?hx(0x45474f):hx(0x3f4f4a);p.tas=ts;p.len=tur==0?2:0;p.kc=wl*.8f;p.kem=tur==0?.3f:0;p.perde=false;p.hafif=w*d>200;
 kn_govde(F,0,w,0,d,0,H,wl,wm,[&](KDuvar&D,int s){int n=max(2,(int)roundf(D.l/3.9f));f gz=D.l/n;int kapi=s==0?(n>2?1:0):-1;for(int i=0;i<n;i++){f c=gz*(i+.5f),g=min(gz-1.0f,2.6f);bool yuk=(s==0&&(i==0||(n>4&&i==n-1)))||(s==1&&i==n-1);
   if(yuk){f gw=min(gz-.6f,3.2f);kn_garaj(D,c-gw/2,gw,3.5f,mv,tur==0?1:2);if(LOD<2){kn_b(D.F,c-gw/2-.35f,c+gw/2+.35f,-1.1f,0,3.75f,3.93f,hx(0x8f9296));if(!LOD)for(int z=0;z<2;z++){f u=c-gw/2-.2f+z*(gw+.4f);kn_cb(D.P(u,-1.0f,3.9f),D.P(u,0,4.7f),.035f,IRON);kn_b(D.F,u-.12f,u+.12f,-.3f,0,.05f,1.0f,hx(0xd9a93e));}}KPen z=p;z.kem=0;z.hafif=true;kn_pen(D,c-g/2,4.75f,g,H-.95f-4.75f,z,h(5+s,i));continue;}
   if(i==kapi){f by=.0f;kn_kapi(D,c-.55f,1.1f,2.2f,mv,ts,0,1,rf,SLATE,.3f);if(iki)kn_pen(D,c-g/2,3.6f,g,H-1.0f-3.6f,p,h(5+s,i));else kn_pen(D,c-g/2,3.55f,g,1.4f,p,h(5+s,i));(void)by;continue;}
   if(s==1&&i==0){kn_kapi(D,c-.5f,1.0f,2.1f,hx(0x4f6a66),ts,6,1,rf,SLATE,.6f);kn_pen(D,c-g/2,3.5f,g,H-1.0f-3.5f,p,h(5+s,i));continue;}
   if(tur==0&&!iki)kn_pen(D,c-g/2,1.2f,g,H-2.3f,p,h(5+s,i));else{kn_pen(D,c-g/2,1.1f,g,1.7f,p,h(5+s,i));kn_pen(D,c-g/2,3.6f,g,H-1.0f-3.6f,p,h(9+s,i));if(tur==2)D.ic(c-g/2,c+g/2,2.85f,3.45f,mix(wl,mv,.55f),LINE);}}
  if(tur==0&&LOD<2)for(int i=0;i<=n;i++){f u=clampf(gz*i-.22f,0.f,D.l-.44f);kn_b(D.F,u,u+.44f,-.16f,0,0,H-.5f,wl*.94f,BRICK,LOD?KO:KYUZ);}
  if(tur==1&&!LOD)for(f u=.2f;u<D.l-.15f;u+=.62f)for(auto&q:D.bos(u,u+.1f,1.0f,H-.5f))if(q.second-q.first>.08f)kn_b(D.F,u,u+.1f,-.06f,0,1.0f,H-.5f,wl*.93f,LINE,KO|KL|KR);
  if(tur==2&&LOD<2)for(int i=0;i<=n;i++){f u=clampf(gz*i-.18f,0.f,D.l-.36f);kn_b(D.F,u,u+.36f,-.12f,0,0,H-.4f,ts*.95f,LINE,LOD?KO:KYUZ);}
  D.serit(0,.8f,tur==0?wl*.78f:hx(0x8f7a6c),tur==0?BRICK:BRICK);D.silme(H-.42f,H-.12f,.2f,tur==0?wl*1.08f:ts,.15f);
  if(s==0){f a=kapi>=0?gz*(kapi+.5f)-1.7f:0;f b=a+3.4f;(void)b;if(LOD<2&&n>2){f u0=gz*kapi+.35f,u1=min(D.l-.3f,gz*(kapi+1)-.35f);kn_b(D.F,u0,u1,-.2f,0,2.95f,3.42f,mv);if(!LOD)kn_yazi(D.F,u0+.25f,u1-.2f,3.05f,.27f,-.235f,TRIM,h);}}
  if(!LOD){if(s>1){kn_boru(D.F,gz*1+.0f+.32f,.1f,H-.45f);kn_klima(D.F,D.l-1.6f,-.5f,3.0f,.95f);kn_b(D.F,.5f,.95f,-.2f,0,.9f,1.7f,hx(0x8f9296));}if(s==1){kn_cop(D.F,gz*1.0f+.2f,-.9f,.05f,h,2);kn_cb(D.P(gz+.1f,-.16f,.1f),D.P(gz+.1f,-.16f,H+1.6f),.11f,hx(0xa3a5a6));}}});
 for(int i=0;i<nt;i++){f a=tl*i,b=a+tl,y=H+rh;if(dis){quad(F.P(a,0,H),F.P(a,d,H),F.P(b,d,y),F.P(b,0,y),UP,rf,SLATE);quad(F.P(b,0,H),F.P(b,d,H),F.P(b,d,y),F.P(b,0,y),F.u3(),hx(0x93a8b3),GLASS);for(int z=0;z<2;z++){f v=z?d:0;kn_u(F.P(a,v,H),F.P(b,v,H),F.P(b,v,y),F.v3()*(z?1:-1),wl,wm,{a,H},{b,H},{b,y});if(!LOD)kn_cb(F.P(a,v,H+.04f)+F.v3()*(z?.06f:-.06f),F.P(b,v,y+.04f)+F.v3()*(z?.06f:-.06f),.09f,ts);}
   if(!LOD){int m=max(3,(int)(d/2));for(int j=0;j<=m;j++){f v=clampf(d*j/m,.05f,d-.05f);kn_b(F,b,b+.09f,v-.05f,v+.05f,H,y,TRIM*.9f,LINE,KO|KA|KR);}kn_b(F,b-.16f,b+.14f,-.08f,d+.08f,y-.04f,y+.13f,GUT,LINE,KHEP);}}
  else{f m=(a+b)/2;for(int q=0;q<2;q++){f e=q?b:a;kn_q(F.P(e,-.2f,H),F.P(e,d+.2f,H),F.P(m,d+.2f,y),F.P(m,-.2f,y),UP,rf,SLATE);if(LOD<2)for(int z=0;z<2;z++){f v=z?d+.2f:-.2f;kn_q(F.P(e,v,H-.2f),F.P(m,v,y-.2f),F.P(m,v,y),F.P(e,v,H),F.v3()*(z?1:-1),ts,LINE);}}
   for(int z=0;z<2;z++){KDuvar K(kn_yuz(F,a,b,0,d,z),tl,H,H+.02f,wl,wm,rh-.02f,tl/2);K.ark=false;if(rh>1.3f){KPen g=p;g.kem=0;g.st=3;kn_pen(K,tl/2-.5f,H+.25f,1.0f,.7f,g,h(20+i,z));}K.ciz();}
   if(!LOD){kn_b(F,m-.14f,m+.14f,-.2f,d+.2f,y-.05f,y+.12f,rf*.8f,LINE,KHEP);kn_b(F,b-.16f,b+.16f,-.1f,d+.1f,H-.05f,H+.12f,GUT,LINE,KHEP);}
   Fr S{F.p(a,0),F.V,F.U},S2{F.p(b,0),F.V,F.U*-1};KEgim e{0,H,rh/(tl/2)};for(int j=0;j<(int)(d/4.5f);j++){f v=d*(j+.5f)/(int)(d/4.5f)-.7f;kn_catipen(S,e,v,tl*.12f,1.4f,tl*.26f);kn_catipen(S2,e,v,tl*.12f,1.4f,tl*.26f);}}
  if(LOD<2&&h.sans(.75f,30,i)){V3 q=F.P(a+tl*(dis?.55f:.5f),d*h.ar(.3f,.7f,31,i),H+rh*(dis?.5f:.96f));kn_sil(q,.9f,.4f,.4f,8,hx(0xb4b2b4));kn_sil(q+UP*.9f,.3f,.62f,.1f,8,hx(0x9a9a9e));}}
 if(tur!=1&&d>11){f u=w-1.3f,v=d-1.6f;V3 q=F.P(u,v,H-.2f);kn_sil(q,5.2f,.5f,.4f,9,tur==0?wl*.95f:hx(0xa3a5a6),tur==0?BRICK:PLAIN,false);if(LOD<2)kn_sil(q+UP*5.2f,.3f,.52f,.52f,9,ts);}}
// küçük alışveriş merkezi: camlı köşe girişi, vitrinler, üst kat giydirme cephe, camlı çatı feneri
static void avm(const Fr&F,f w,f d,int k){OBJ++;KH h=kn_tohum();f H=h.ar(9.4f,11.6f,1);V3 wl=k%2?hx(0xd9cbb0):hx(0xb0674e),sc=SHOP[(k*3+1)%8],ky=k%2?hx(0x45474f):TRIM;Mat wm=k%2?STUCCO:BRICK;f g=4.3f;int kat=max(1,(int)((H-g)/3.0f));f fl=(H-g-.4f)/kat;
 kn_govde(F,0,w,0,d,0,H+.95f,wl,wm,[&](KDuvar&D,int s){int n=max(2,(int)roundf(D.l/4.4f));f gz=D.l/n;if(s==0){f o=D.l/2,ew=min(5.2f,D.l*.34f);kn_lobi(D,o,ew-.5f,3.5f,ky,sc,h,1.5f);int m=max(1,(int)roundf((o-ew/2)/4.4f));for(int z=0;z<2;z++)for(int i=0;i<m;i++){f a=z?o+ew/2:.12f,L=o-ew/2-.12f;kn_vitrin(D,a+L*i/m+.05f,a+L*(i+1)/m-.05f,3.0f,-1,z*m+i&1?sc:h.renk(SHOP,3,z*4+i),TRIM,h.alt(10+z*4+i),(i+z)%2==0);}
    kn_giydirme(D,o-ew/2,o+ew/2,g+.05f,fl,kat,1.3f,.1f,sc,ky,.22f,h,1,.5f);for(int z=0;z<2;z++){f a=z?o+ew/2+.7f:.6f,b=z?D.l-.6f:o-ew/2-.7f;int q=max(1,(int)roundf((b-a)/2.9f));KPen p;p.st=3;p.dog=ky;p.len=0;p.tas=TRIM;p.perde=false;for(int j=0;j<kat;j++)for(int i=0;i<q;i++)kn_pen(D,a+(b-a)*(i+.5f)/q-1.05f,g+fl*j+.6f,2.1f,fl-1.1f,p,h(5+j,z*20+i));}}
   else if(s==1){for(int i=0;i<n;i++){f c=gz*(i+.5f);if(i%2==0)kn_garaj(D,c-1.4f,2.8f,3.1f,hx(0x7d8089),2);else kn_kapi(D,c-.55f,1.1f,2.15f,hx(0x4f6a66),TRIM,6,1,wl,wm,.6f);KPen p;p.st=3;p.len=0;p.dog=ky;for(int j=0;j<kat;j++)kn_pen(D,c-.9f,g+fl*j+.9f,1.8f,1.1f,p,h(9+j,i));if(!LOD&&i%2)kn_klima(D.F,c-.5f,-.5f,g-.9f,1);}}
   else{for(int i=0;i<n;i++){bool on=s==3?i<n/2+1:i>=n/2;f c=gz*(i+.5f);if(on)kn_vitrin(D,gz*i+.1f,gz*(i+1)-.1f,3.0f,-1,sc,TRIM,h.alt(20+s*5+i),false);else kn_pen(D,c-1.0f,1.6f,2.0f,1.2f,KPen{},h(12,i+s*9));KPen p;p.st=3;p.len=0;p.dog=ky;p.perde=false;for(int j=0;j<kat;j++)kn_pen(D,c-1.15f,g+fl*j+.6f,2.3f,fl-1.1f,p,h(13+j,i+s*9));}}
   if(!LOD&&s!=1)for(int i=0;i<=n;i++){f u=clampf(gz*i-.17f,0.f,D.l-.34f);for(auto&q:D.bos(u,u+.34f,g,H))if(q.second-q.first>.3f)kn_b(D.F,u,u+.34f,-.14f,0,g,H-.1f,mix(wl,TRIM,.4f),LINE,KO|KL|KR);}
   D.silme(g-.45f,g-.2f,.12f,TRIM,.12f);D.silme(H-.1f,H+.2f,.2f,TRIM,.18f);});kn_duzcati(F,0,w,0,d,H,.95f,wl,TRIM);
 // giriş kulesi ve tabela
 {f ew=min(5.2f,w*.34f),o=w/2;kn_b(F,o-ew/2-.35f,o+ew/2+.35f,-.12f,.6f,H+.4f,H+2.3f,sc,LINE,KHEP);if(!LOD){kn_b(F,o-ew/2-.45f,o+ew/2+.45f,-.22f,.7f,H+2.3f,H+2.45f,TRIM,LINE,KHEP);kn_yazi(F,o-ew*.36f,o+ew*.4f,H+1.0f,.75f,-.16f,TRIM,h);}}
 f gw=w*.34f,a=w/2-gw/2,b=w/2+gw/2,v0=d*.2f,v1=d*.86f,y0=H+.6f,rh=gw*.42f;V3 gl=hx(0x93a8b3);kn_b(F,a,b,v0,v1,H,y0,TRIM,LINE,KDIK);for(int q=0;q<2;q++){f e=q?b:a;V3 nn=UP+F.u3()*(q?.5f:-.5f);quad(F.P(e,v0,y0),F.P(e,v1,y0),F.P(w/2,v1,y0+rh),F.P(w/2,v0,y0+rh),nn,gl,GLASS);if(!LOD){int m=max(4,(int)((v1-v0)/1.3f));for(int i=0;i<=m;i++){f v=v0+(v1-v0)*i/m;kn_cb(F.P(e,v,y0+.03f),F.P(w/2,v,y0+rh+.03f),.05f,TRIM);}kn_cb(F.P((e+w/2)/2,v0,y0+rh/2+.03f),F.P((e+w/2)/2,v1,y0+rh/2+.03f),.04f,TRIM);}}for(int z=0;z<2;z++)kn_u(F.P(a,z?v1:v0,y0),F.P(b,z?v1:v0,y0),F.P(w/2,z?v1:v0,y0+rh),F.v3()*(z?1:-1),gl*.9f,GLASS);if(LOD<2)kn_b(F,w/2-.12f,w/2+.12f,v0-.05f,v1+.05f,y0+rh-.05f,y0+rh+.14f,TRIM,LINE,KHEP);
 kn_teknik(F,.5f,a-.2f,v0,d-.5f,H,wl,wm,h.alt(2),false);kn_teknik(F,b+.2f,w-.5f,v0,d-.5f,H,wl,wm,h.alt(3),false);}
// kır: ahır / ambar (0 kırmızı ahşap, 1 taş, 2 siyah katranlı ahşap, 3 oluklu sac)
static void ahir(const Fr&F,f w,f d,int k){OBJ++;KH h=kn_tohum();V3 wl=k==0?hx(0x8a4a3c):k==1?hx(0xb5a68c):k==2?hx(0x4c4740):hx(0x9aa3a0),rf=k==1?TIL[1]:k==3?hx(0x8b9094):SLT[k%7],dc=k==0?hx(0xe0d6c4):k==1?hx(0x4f6a5c):hx(0x7a5b42),tr=TRIM*.92f;Mat wm=k==1?STONE:k==3?STUCCO:WOOD;f H=k==3?4.6f:3.6f,rh=w*(k==3?.24f:.42f);KPen p;p.st=2;p.len=k==1?1:3;p.dog=tr;p.tas=k==1?hx(0xcabda6):tr;p.perde=false;
 kn_govde(F,0,w,0,d,0,H,wl,wm,[&](KDuvar&D,int s){if(s<2){f hw=s?1.35f:1.9f,dh=s?2.7f:min(3.3f,H-.15f),c=D.l/2;f x0=c-hw,x1=c+hw;if(LOD==2)D.pano(x0,x1,.05f,dh,-.12f,dc,WOOD);else{D.del(x0,x1,0,dh);f v=LOD?0:.16f;D.pano(x0,x1,0,dh,v,dc,WOOD);if(!LOD){for(int z=0;z<2;z++){f a=z?c+.04f:x0+.05f,b=z?x1-.05f:c-.04f;V3 q[4]={D.P(a,v-.05f,.12f),D.P(b,v-.05f,.12f),D.P(b,v-.05f,dh-.1f),D.P(a,v-.05f,dh-.1f)};auto L=[&](V3 A,V3 B){V3 t=norm(cross(D.dis(),B-A))*.08f;quad(A-t,B-t,B+t,A+t,D.dis(),tr,LINE);};for(int i=0;i<4;i++)L(q[i],q[(i+1)&3]);L(z?q[1]:q[0],z?q[3]:q[2]);L((q[0]+q[3])*.5f,(q[1]+q[2])*.5f);}kn_b(D.F,x0-.18f,x0,-.08f,0,0,dh,tr,LINE,KO|KL|KR);kn_b(D.F,x1,x1+.18f,-.08f,0,0,dh,tr,LINE,KO|KL|KR);kn_b(D.F,x0-1.5f,x1+1.5f,-.14f,0,dh+.02f,dh+.2f,k==1?hx(0x7a5b42):tr);}}
    f lh=min(1.4f,rh*.5f);kn_pen(D,c-.7f,H+.3f,1.4f,lh,[&]{KPen q=p;q.st=2;q.den=false;return q;}(),.9f);if(!LOD&&!s){kn_cb(D.P(c,.2f,H+lh+.75f),D.P(c,-1.3f,H+lh+.75f),.09f,hx(0x5f4a3a));kn_cb(D.P(c,-1.15f,H+lh+.7f),D.P(c,-1.15f,H-.6f),.02f,IRON);}if(!s)for(int z=0;z<2;z++)if(w>9)kn_pen(D,z?D.l-1.5f:.6f,1.4f,.9f,.9f,p,h(1,z));}
   else{int n=max(3,(int)(D.l/3.4f));f gz=D.l/n;for(int i=0;i<n;i++){f c=gz*(i+.5f);if(s==3&&i==n/2){if(LOD==2)D.pano(c-.6f,c+.6f,.05f,2.2f,-.12f,dc,WOOD);else{D.del(c-.6f,c+.6f,0,2.2f);D.pano(c-.6f,c+.6f,0,1.15f,LOD?0:.12f,dc,WOOD);D.pano(c-.6f,c+.6f,1.15f,2.2f,LOD?0:.5f,hx(0x3a343c),LINE);}continue;}kn_pen(D,c-.65f,1.45f,1.3f,.95f,p,h(2,s*20+i));}if(k!=1&&!LOD)for(int i=0;i<=n;i++){f u=clampf(gz*i-.09f,0.f,D.l-.18f);kn_b(D.F,u,u+.18f,-.08f,0,.45f,H-.1f,k==3?wl*.9f:k==0?tr:wl*1.15f,LINE,KO|KL|KR);}else if(k==1&&LOD<2)for(int i=1;i<n;i++){f u=gz*i-.3f;frus(D.F,u,u+.6f,-.6f,0,0,u,u+.6f,-.1f,0,2.6f,wl*.96f,STONE,wl,STONE);}}
   if(k!=1)D.serit(0,.45f,hx(0x9b8f80),STONE);else D.kose(.05f,hx(0xcabda6),0,H-.1f);if(!LOD&&s>1)kn_boru(D.F,.3f,.1f,H-.2f);},1,rh);
 kn_besik(F,0,w,0,d,H,rh,false,rf,k==1?TILE:SLATE,.4f,.35f,k==0||k==2?tr:rf*.85f);f sl=rh/(w/2);KEgim e{0,H+.08f,sl};Fr S{F.p(0,0),F.V,F.U},S2{F.p(w,0),F.V,F.U*-1};if(k==3)for(int i=0;i<(int)(d/3.5f);i++){f v=d*(i+.5f)/(int)(d/3.5f)-.5f;kn_catipen(S,e,v,w*.1f,1.0f,w*.25f);kn_catipen(S2,e,v,w*.1f,1.0f,w*.25f);}else if(h.sans(.5f,3))kn_gunes(S,e,d*.25f,w*.08f,min(8,(int)(d*.5f)),2);
 // havalandırma feneri / rüzgâr gülü
 for(int i=0;i<(k==3?2:1);i++){f v=k==3?d*(.3f+.4f*i):d*.5f,y=H+rh-.35f;if(k==3)kn_b(F,w/2-.55f,w/2+.55f,v-1.2f,v+1.2f,y-.3f,y+.95f,rf*1.05f,LINE,KHEP);else{kn_b(F,w/2-.6f,w/2+.6f,v-.6f,v+.6f,y-.3f,y+1.5f,k==1?hx(0x7a5b42):wl,WOOD,KDIK);Fr C{F.p(w/2-.6f,v-.6f),F.U,F.V};kn_kirma(C,0,1.2f,0,1.2f,y+1.5f,.8f,rf,SLATE,.2f,tr);if(!LOD){for(int s=0;s<4;s++){Fr K=kn_yuz(F,w/2-.6f,w/2+.6f,v-.6f,v+.6f,s);for(int j=0;j<4;j++)kn_b(K,.15f,1.05f,-.06f,0,y+.6f+j*.2f,y+.7f+j*.2f,tr,LINE,KO|KU);}V3 q=F.P(w/2,v,y+2.3f);kn_cb(q,q+UP*1.1f,.03f,IRON);kn_cb(q+UP*.8f-F.v3()*.5f,q+UP*.8f+F.v3()*.5f,.03f,IRON);}}}
 // yanda balyalar, yalak, dayalı merdiven
 if(!LOD){for(int i=0;i<3;i++)kn_b(F,w+.02f,w+.48f,d*.62f+i*1.1f,d*.62f+1.0f+i*1.1f,0,.55f,hx(0xc9ab66),STUCCO,KHEP);kn_b(F,-.48f,-.05f,d*.55f,d*.55f+2,0,.6f,hx(0x8d8f92),LINE,KHEP);}}
static void sundurma(const Fr&F,f w,f d,int k){OBJ++;KH h=kn_tohum();V3 rf=k?hx(0x8b9094):SLT[2],wd=hx(0x7a5b42),wk=hx(0x8a6a4c);int n=max(3,(int)roundf(w/3.4f));KEgim e{d,3.2f,-.17f};(void)e;f yo=4.2f,ya=3.1f;auto yy=[&](f v){return yo+(ya-yo)*v/d;};
 for(int i=0;i<=n;i++)for(int z=0;z<2;z++){f p=LOD==2?.37f:.24f,u=.03f+(w-p-.06f)*i/n,v=z?d-p-.03f:0;kn_b(F,u,u+p,v,v+p,0,yy(v)-.05f,wd,PLAIN,KDIK);if(!LOD){kn_b(F,u-.06f,u+p+.06f,v-.06f,v+p+.06f,0,.25f,hx(0xb5aa98),LINE,KHEP);if(!z){V3 a=F.P(u+p/2,.12f,3.1f);if(i<n)kn_cb(a,F.P(u+p/2+.8f,.12f,3.95f),.06f,wd);if(i)kn_cb(a,F.P(u+p/2-.8f,.12f,3.95f),.06f,wd);}}}
 // arka ve bir yan duvar: tahta kaplama
 kn_b(F,0,w,d-.14f,d,0,ya,wk,WOOD,KHEP);{V3 a=F.P(0,0,0),b=F.P(0,d,0);kn_q(F.P(0,d*.45f,0),b,F.P(0,d,ya),F.P(0,d*.45f,yy(d*.45f)),F.u3()*-1,wk*.96f,WOOD);kn_q(F.P(.12f,d*.45f,0),F.P(.12f,d,0),F.P(.12f,d,ya),F.P(.12f,d*.45f,yy(d*.45f)),F.u3(),wk*.9f,WOOD);kn_b(F,0,.12f,d*.45f-.05f,d*.45f,0,yy(d*.45f),wd,LINE,KO);(void)a;}
 V3 a=F.P(-.35f,d+.35f,yy(d+.35f)+.1f),b=F.P(w+.35f,d+.35f,yy(d+.35f)+.1f),c=F.P(w+.35f,-.45f,yy(-.45f)+.1f),g=F.P(-.35f,-.45f,yy(-.45f)+.1f),dn={0,-.2f,0};quad(a,b,c,g,UP,rf,SLATE);quad(g,c,c+dn,g+dn,F.v3()*-1,TRIM*.9f,LINE);quad(a,b,b+dn,a+dn,F.v3(),GUT,LINE);quad(a,g,g+dn,a+dn,F.u3()*-1,TRIM*.9f,LINE);quad(b,c,c+dn,b+dn,F.u3(),TRIM*.9f,LINE);quad(a+dn,b+dn,c+dn,g+dn,UP*-1,wd,WOOD);
 if(LOD<2){kn_b(F,0,w,.02f,.22f,3.78f,4.02f,wd*.9f,PLAIN,KHEP);}if(!LOD){for(int i=1;i<2*n;i++){f u=w*i/(2*n);kn_cb(F.P(u,-.3f,yy(-.3f)-.02f),F.P(u,d,yy(d)-.02f),.05f,wd);}for(int i=1;i<n;i++)kn_b(F,w*i/n-.05f,w*i/n+.05f,-.4f,d+.3f,yy(d*.5f)+.1f,yy(d*.5f)+.1f,rf,LINE);}
 // balyalar (iki sıra), fıçı, tomruk istifi, çit bölmesi
 for(int i=0;i<4;i++){f u=.6f+i*1.45f;if(u+1.3f>w*.62f)break;int kt=1+h.sec(3,1,i);for(int j=0;j<(LOD==2?1:kt);j++)kn_b(F,u+(j&1)*.1f,u+1.3f+(j&1)*.1f,d-2.1f,d-.9f,LOD==2?0:j*.62f,LOD==2?kt*.62f:(j+1)*.62f-.03f,hx(0xc9ab66)*h.ar(.94f,1.04f,2,i*4+j),STUCCO,KHEP);}
 if(LOD<2){for(int r=0;r<3;r++)for(int i=0;i<4-r;i++){f u=w*.68f+i*.52f+r*.26f;V3 q=F.P(u,d-2.8f,.26f+r*.45f),t=F.v3()*2.2f;cyl(q,q+t,.25f,.25f,7,hx(0x8f7356)*(1-.05f*((i+r)&1)),PLAIN);if(!LOD){V3 n=F.v3()*-1;for(int z=0;z<7;z++){f A=z*.8976f,B=A+.8976f;kn_u(q,q+F.u3()*(cosf(A)*.25f)+UP*(sinf(A)*.25f),q+F.u3()*(cosf(B)*.25f)+UP*(sinf(B)*.25f),n,hx(0xd0b184),PLAIN);}}}for(int i=0;i<2;i++){V3 q=F.P(w-.8f-i*.75f,1.0f,.0f);kn_sil(q,.95f,.3f,.3f,9,i?hx(0x4a6f86):hx(0x8f4f3f));}for(int i=0;i<3;i++)kn_b(F,w*(1-1.f/n)+.2f,w-.2f,.08f,.16f,.35f+i*.4f,.5f+i*.4f,hx(0x9b7a58),WOOD,KHEP);}}

#include "arac.h"
#include "sokak.h"
static vector<int> AG_K,AG_S,AG_KIR;static map<string,vector<int>> AG_AD;static map<int,int> PARKA;/*şablon → park ağırlığı*/
// yüksekte (kat otoparkı) duran araç: modelin orta ayrıntısı şablona gömülür
static void aracDik(const Fr&F,f b){uint32_t h=(uint32_t)lrintf(F.o.x*7+900)*7919u+(uint32_t)lrintf(F.o.z*7+900)*104729u;h^=h>>13;h*=2654435761u;h^=h>>15;int n=15;auto&a=ARAC[h%n];size_t i0=T.size();int l=LOD;LOD=min(2,l+1);a.fn(F,(h>>8)%a.cesit);LOD=l;for(size_t i=i0;i<T.size();i++)for(auto&q:T[i].p)q.y+=b;}
static void aracSablon(){for(auto&a:ARAC){string ad=a.ad;const char*g=ad=="panelvan"||ad=="buyukvan"||ad=="ekargo"||ad=="luton"||ad=="yemekvani"?"ticari":ad=="acikkasa"||ad=="kutukamyon"||ad=="tir"||ad=="damper"||ad=="cop"?"kamyon":ad=="otobus"||ad=="ciftkatli"||ad=="seyahat"?"otobus":ad=="motosiklet"||ad=="motosuruculu"||ad=="scooter"||ad=="kurye"?"motor":ad=="bisiklet"?"bisiklet":ad=="itfaiye"||ad=="forklift"||ad=="traktor"?"is":"araba";int n=min(a.cesit,string(g)=="araba"?6:4);
  for(int k=0;k<n;k++){int s=sablon(g,a.boy,a.en,3,k,5000+(&a-ARAC)*20+k,[&](const Fr&){a.fn(Fr{{0,0},{1,0},{0,1}},k);});for(auto&lo:SB[s].lod)for(auto&z:lo)if(z.m==GLASS||z.m==EMIT)z.m=z.m==GLASS?PLAIN:LINE;/*gece ev penceresi / vitrin gibi yanmasın*/for(auto&lo:SB[s].lod)for(auto&z:lo)for(auto&p:z.p)p.y+=.085f;/*tekerlek asfaltın üstünde (yüzey zeminin 9 cm üstü)*/SB[s].tip=ad;if(a.park&&a.boy<5.5f&&a.boy>2.5f)PARKA[s]=max(1,(int)roundf(a.park*6.f/n));}}}
#if __has_include("ozel.h")
#include "ozel.h"
#else
#define OZT(ad) static void ad(const Fr&F,f w,f d,int k){OBJ++;box(F,2,w-2,3,d-2,0,8,hx(0xb0674e),BRICK,hx(0x9a9aa0),FLAT);quad(F.P(0,0,.12f),F.P(w,0,.12f),F.P(w,d,.12f),F.P(0,d,.12f),UP,hx(0x68646c),ASFALT);}
OZT(petrol)OZT(hastane)OZT(stadyum)OZT(okul)OZT(itfaiye)OZT(polis)OZT(supermarket)OZT(sinema)OZT(otel)OZT(kutuphane)OZT(belediye)OZT(tenis)OZT(futbol)OZT(oyunparki)OZT(pub)OZT(koydukkani)OZT(degirmen)OZT(turbin)OZT(gunestarlasi)OZT(kamp)OZT(golet)
#endif
#include "anit.h"
#if __has_include("dukkan.h")
#include "dukkan.h"
#endif
struct OzTur{const char*ad;f w,d;int cesit;void(*fn)(const Fr&,f,f,int);int say;/*şehirde kaç tane*/f ara;/*aynı türler arası en az, m*/int sok;/*en çok kaç arsanın yerini alır*/};
static const OzTur OZ[]={{"hastane",150,110,2,hastane2,2,900,60},{"avm2",160,120,2,avm2,2,900,60},{"stadyum",190,150,2,stadyum2,2,900,60},{"istasyon",110,45,1,istasyon,1,0,24},{"otogar",90,50,1,otogar,1,0,16},
#if __has_include("dukkan.h")
 {"perakende",90,56,2,perakende,3,500,18},{"supermarket",72,60,3,supermarket2,6,380,16},{"pazar",40,30,1,pazar,2,500,6},{"carsi_kapali",46,30,1,carsi_kapali,1,0,8},{"dtburger",44,36,3,dt_burger,5,330,8},{"dttavuk",42,34,2,dt_tavuk,4,380,8},{"dtkahve",34,28,2,dt_kahve,4,380,6},{"dtpizza",32,26,2,dt_pizza,4,380,6},{"dttaco",34,28,1,dt_taco,3,450,6},{"petrol",40,30,3,petrol2,14,240,7},{"restoran_bahce",24,20,2,restoran_bahce,8,200,4},
#else
 {"supermarket",52,44,3,supermarket,6,380,8},{"petrol",28,22,3,petrol,16,230,5},
#endif
 {"belediye",38,24,1,belediye,1,0,5},{"okul",52,38,2,okul,8,330,8},{"itfaiye",26,20,2,itfaiye,4,480,4},{"polis",24,18,2,polis,4,480,4},{"otel",28,18,2,otel,5,260,4},{"sinema",26,24,2,sinema,3,420,4},{"kutuphane",28,20,2,kutuphane,3,420,4},{"futbol",66,44,2,futbol,6,260,10},{"tenis",38,34,2,tenis,5,300,2},{"oyunparki",20,16,1,oyunparki,14,190,2},{"hv_terminal",260,90,1,hv_terminal,0,0,0},{"hv_apron",260,110,1,hv_apron,0,0,0},{"hv_kule",24,24,1,hv_kule,0,0,0},{"hv_hangar",90,60,2,hv_hangar,0,0,0},{"hv_pist_parca",100,70,4,hv_pist_parca,0,0,0},
 {"pub",15,11,2,pub,0,0,0},{"koydukkani",11,9,2,koydukkani,0,0,0},{"degirmen",14,14,2,degirmen,0,0,0},{"turbin",8,8,3,turbin,0,0,0},{"gunestarlasi",60,40,2,gunestarlasi,0,0,0},{"kamp",44,32,2,kamp,0,0,0},{"golet",46,34,2,golet,0,0,0}};
static void sablonlar(){PKK=true;ETEK=3.4f;for(auto&o:YAPI)for(int k=0;k<o.cesit;k++)sablon(string("y_")+o.ad,o.w,o.d,3,k,9000+(&o-YAPI)*10+k,[&](const Fr&F){o.fn(F,o.w,o.d,k);});
 auto sira=[&](string g,int st,vector<f> ws,int aile,uint64_t t0,function<void(Run&)> ayar,bool uclar,bool ext){
  for(size_t wi=0;wi<ws.size();wi++)for(int uc=uclar?0:3;uc<(uclar?3:4);uc++){f w=ws[wi];rs=t0*7919+13;for(int i=0;i<9;i++)R();Run r=mkRun(st);r.rm=t0%4==3&&st!=1?TILE:SLATE;r.roof=r.rm==SLATE?SLT[t0%7]:TIL[t0%3];ayar(r);r.h=r.nf*r.fl+(st==3?.4f:.15f);
   sablon(g,w,r.d,uc,aile,t0*131+uc*7+wi,[&](const Fr&F){terrace(F,w,r,uc==2?1:0,uc==1||uc==3,uc==2||uc==3,r.wall,ext);});}};
 // sıra evler: 8 aile × 3 en × (ara, sol uç, sağ uç)
 for(int a=0;a<8;a++)sira("teras",a==5?1:0,{4.9f,4.9f,5.8f,5.8f,6.9f},a,100+a,[&](Run&r){r.d=a%4==3?7.4f:8.6f;r.nf=a%3==1?3:2;r.bay=a%2==0;r.dorm=a%3!=0;r.wall=a<4?REDB[a]:a==4?YELB[1]:a==5?CRM[1]:a==6?BRNB[0]:YELB[3];r.wm=a==5?STUCCO:BRICK;r.mans=false;static const int US[]={KS_VIK,KS_GEO,KS_EDW,KS_KOY,KS_VIK,KS_REG,KS_EDW,KS_KOY};r.uslup=US[a];if(a==3)r.nf=2;},true,false);
 for(int a=0;a<3;a++)sira("park",1,{5.6f,6.8f},a,140+a,[&](Run&r){r.d=8.8f;r.nf=3+(a==1);r.mans=a!=2;r.wall=a==0?CRM[0]:a==1?CRM[2]:YELB[0];r.wm=a==2?BRICK:STUCCO;r.bay=false;},true,false);
 for(int a=0;a<3;a++)sira("mews",0,{4.9f,6.0f},a,160+a,[&](Run&r){r.d=7.f;r.nf=2;r.fl=2.75f;r.bay=false;r.dorm=false;r.wall=a==0?PAINT[1]:a==1?REDB[2]:PAINT[0];r.wm=a==1?BRICK:STUCCO;r.uslup=KS_MEWS;},true,false);
 for(int a=0;a<10;a++)sira("carsi",3,{5.2f,6.4f,7.7f},a,200+a,[&](Run&r){r.d=a%3==2?7.2f:8.6f;r.nf=2+(a%2);r.wall=a==0?REDB[0]:a==1?CRM[0]:a==2?YELB[1]:a==3?REDB[3]:a==4?PAINT[2]:a==5?BRNB[1]:a==6?CRM[3]:a==7?REDB[2]:a==8?PAINT[3]:YELB[0];r.wm=(a==1||a==4||a==6||a==8)?STUCCO:BRICK;},false,false);
 for(int a=0;a<6;a++){f w=a%3==0?10.5f:a%3==1?13.f:17.f;sablon("carsiblok",w,8.6f,3,a,300+a,[&](const Fr&F){blockFlats(F,w,8.6f,3+a%3,a%2?pick(CRM):pick(REDB),a%2?STUCCO:BRICK,true,(a*173)&1022);});}
 // ayrıntılı çarşı dükkânları: ön yüz arsa çizgisinden 1,3 m geride, masalar ve kasalar kaldırıma çıkar
 {auto sr=[&](const char*g,f w,f d,int n,int aile,void(*fn)(const Fr&,f,f,int),int no){for(int k=0;k<n;k++)sablon(g,w,d-1.3f,3,aile+k,8000+no*20+k,[&](const Fr&F){fn(Fr{F.p(0,-1.3f),F.U,F.V},w,d,k);});};
  sr("carsi",8,13,6,10,lokanta_sira,0);sr("carsiblok",12,14,4,10,market_sira,1);sr("carsiblok",9,13,2,14,kebapci,2);sr("carsiblok",10,12,2,16,firin,3);sr("carsiblok",14,12,2,18,balikci,4);}
 // ikiz evlerin yarıları (bahçeli semt): sıra ev uçlarıyla aynı yapı, daha geniş; 6 aile
 for(int a=0;a<6;a++)for(int wi=0;wi<2;wi++)for(int uc=1;uc<3;uc++){f w=wi?7.4f:6.3f;rs=a*77+5;for(int i=0;i<9;i++)R();Run r=mkRun(0);r.d=8.6f;r.nf=2;r.bay=a%2==0;r.dorm=a%3==1;r.fl=2.9f;r.wall=a==0?REDB[1]:a==1?PAINT[1]:a==2?REDB[4]:a==3?YELB[2]:a==4?CRM[4]:BRNB[2];r.wm=(a==1||a==4)?STUCCO:BRICK;r.rm=a%2?TILE:SLATE;r.roof=r.rm==TILE?TIL[a%3]:SLT[a%7];r.pitch=.95f;r.h=r.nf*r.fl+.15f;static const int US[]={KS_EDW,KS_ARA,KS_ARA,KS_VIK,KS_ARA,KS_EDW};r.uslup=US[a];r.bay=true;
   sablon("ikiz",w,r.d,uc,a,400+a*11+uc,[&](const Fr&F){terrace(F,w,r,uc==2?1:0,uc==1,uc==2,r.wall,false);});}
 // ayrık evler
 for(int a=0;a<14;a++){bool hp=a%2;f w=a<4?6.0f+a*.5f:8.0f+(a-4)*.75f;rs=a*991+3;for(int i=0;i<9;i++)R();Run r=mkRun(0);r.nf=2+(a>8&&a%3==0);r.fl=3;r.h=r.nf*r.fl;r.d=a%4==0?7.6f:9.2f;if(a%3==1){r.wall=PAINT[a%5];r.wm=STUCCO;}else if(a%3==2){r.wall=CRM[a%5];r.wm=STUCCO;}r.rm=a%4<2?SLATE:TILE;r.roof=r.rm==SLATE?SLT[a%7]:TIL[a%3];r.pitch=.85f;
   sablon("ev",w,r.d,3,a,500+a,[&](const Fr&F){if(hp)hipped(F,w,r,r.wall);else gableFront(F,w,r,r.wall);});}
 // apartman, kule, kampüs, sanayi, AVM
 for(int a=0;a<8;a++){f w=9.5f+a*1.9f,d=a%3==0?7.4f:a%3==1?10.f:13.f;sablon("kule",w,d,3,a,600+a,[&](const Fr&F){blockFlats(F,w,d,7+(a*3)%6,a%3==0?pick(REDB):a%3==1?pick(CRM):pick(PAINT),a%3?STUCCO:BRICK,a%2,(a*211)&1022);});}
 for(int a=0;a<6;a++){f w=11+a*2.4f,d=a%2?8.4f:12.f;sablon("kampus",w,d,3,a,650+a,[&](const Fr&F){blockFlats(F,w,d,3+a%3,a%2?pick(YELB):pick(REDB),BRICK,false,(a*97)&1022);});}
 for(int a=0;a<8;a++){f w=8+a*2.6f,d=a%3==0?8.f:a%3==1?12.f:17.f;sablon("sanayi",w,d,3,a,700+a,[&](const Fr&F){depo(F,w,d,a);});}
 for(int a=0;a<4;a++){f w=12+a*4.f,d=a%2?9.f:15.f;sablon("avm",w,d,3,a,750+a,[&](const Fr&F){avm(F,w,d,a);});}
 for(int a=0;a<6;a++){f w=6.5f+a*.9f;sablon("tekdukkan",w,7.f,3,a,770+a,[&](const Fr&F){smallShop(F,w,7.f,a);});}
 for(int a=0;a<8;a++){f w=8.5f+(a%4)*1.2f,d=15+(a%3)*5.f;sablon("ahir",w,d,3,a%4,840+a,[&](const Fr&F){ahir(F,w,d,a%4);});}
 for(int a=0;a<3;a++){f w=12+a*3.f;sablon("sundurma",w,6,3,a,860+a,[&](const Fr&F){sundurma(F,w,6,a%2);});}
 sablon("kilise",11,24,3,0,790,[&](const Fr&F){church(F);});
 ETEK=0;for(auto&o:OZ)for(int k=0;k<o.cesit;k++)sablon(o.ad,o.w,o.d,3,k,2000+(&o-OZ)*10+k,[&](const Fr&F){o.fn(F,o.w,o.d,k);});
 // doğa ve sokak
 YAPRAK=0;for(auto&a:AGACLAR)for(int k=0;k<a.cesit;k++){int s=sablon("agac",5,5,3,k,6000+(&a-AGACLAR)*20+k,[&](const Fr&){a.fn(Fr{{0,0},{1,0},{0,1}},k);});SB[s].tip=a.ad;f gz=(string(a.ad)=="akcaagac"&&k==1)||(string(a.ad)=="kayin"&&k==2)?.35f:1;for(int i=0;i<(int)roundf(a.sehir*10*gz);i++)(a.boy<11?AG_K:AG_S).push_back(s);for(int i=0;i<(int)roundf(a.kir*10*gz);i++)AG_KIR.push_back(s);AG_AD[a.ad].push_back(s);}
 aracSablon();for(auto&e:SOKAK){string ad=e.ad;string g=ad=="isik"||ad=="isikkol"||ad=="lamba"||ad=="lambacift"?ad:"e_"+ad;int n=g=="isik"||g=="isikkol"?1:e.cesit;for(int k=0;k<n;k++)sablon(g,e.w,e.d,3,k,7000+(&e-SOKAK)*20+k,[&](const Fr&){e.fn(Fr{{0,0},{1,0},{0,1}},k);});}
}
// ------------------------------------------------------------------ yerleşim
struct Yer{int s;f x,y,aci,olcek;int tx,ty,a0,a1;/*arsa aralığı; -1 yok*/f dz=0;/*zeminden ek yükseklik (m)*/int sahip=-1;/*park eden aracın yapısı*/};static vector<Yer> Y;
static void koy(int s,P2 on,P2 yon,f olc,int a0,int a1,int tx=-1,int ty=-1){Yer y;y.s=s;y.x=on.x/M;y.y=on.z/M;y.aci=atan2f(yon.z,yon.x)*180/PI;y.olcek=olc;y.a0=a0;y.a1=a1;y.tx=tx>=0?tx:(int)roundf(y.x);y.ty=ty>=0?ty:(int)roundf(y.y);y.tx=max(0,min(143,y.tx));y.ty=max(0,min(133,y.ty));Y.push_back(y);}
static int enYakin(const string&g,f w,f d,function<bool(const Sablon&)> uy=nullptr,f esnek=1.18f){int b=-1;f m=1e9;for(int i:GR[g]){auto&s=SB[i];if(uy&&!uy(s))continue;f o=w/s.w;if(o<1/esnek||o>esnek)continue;if(s.d*o>d+1.7f)continue;f k=fabsf(logf(o))+R()*.02f;if(k<m){m=k;b=i;}}return b;}
static map<string,int> bosSay,konSay;
static vector<char> arkaVar;
static void binalar(){int n=A.size();vector<char> bit(n,0);
 for(int i=0;i<n;i++){if(bit[i]||A[i].yok)continue;Arsa&a=A[i];bool serit=a.tur=="carsi"||a.tur=="teras"||a.tur=="park_teras"||a.tur=="mews";
  if(serit){int j=i+1;while(j<n){Arsa&p=A[j-1],&q=A[j];f da=fabsf(remainderf(q.aci-p.aci,360));if(q.yok||q.tur!=p.tur||q.k!=p.k||q.yan!=p.yan||fabsf(q.s0-p.s1)>.05f||da>4)break;j++;}
   for(int k=i;k<j;k++)bit[k]=1;vector<f> acc={0};f bina=1e9;for(int k=i;k<j;k++){acc.push_back(acc.back()+A[k].en);bina=min(bina,A[k].bina);}f W=acc.back();
   // sıra boyunca yön
   P2 al=j-i>1?nrm(A[i+1].on()-A[i].on()):P2{-a.yon().z,a.yon().x};
   auto yer=[&](f s,P2&on,P2&yo,int&ka){ka=i;while(ka<j-1&&acc[ka-i+1]<s)ka++;Arsa&l=A[ka];P2 u={-l.yon().z,l.yon().x};if(dot(u,al)<0)u=u*-1;yo=l.yon();on=l.on()+u*(s-(acc[ka-i]+acc[ka-i+1])/2)-yo*(l.geri+R(0,.04f));};
   P2 V=a.yon()*-1;P2 U={V.z,-V.x};bool ayni=dot(U,al)>0;// U: şablonun sol→sağ ekseni
   string g=a.tur=="park_teras"?"park":a.tur;
   if(W<3){bosSay[a.tur]++;continue;}
   int aile=RI(0,99);f hedef=g=="carsi"?R(5.6f,7.2f):R(5.f,6.4f);
   vector<f> par;f s=0;if(g=="carsi"){while(s<W-.01f){f kal=W-s;f w=kal>26&&CH(.30f)?(f[]){9.f,10.f,10.5f,12.f,12.f,13.f,14.f,17.f}[RI(0,7)]:R(5.2f,8.5f);if(kal<8.6f)w=kal;else if(kal-w<5){w=kal/2;}par.push_back(w);s+=w;}}
   else{int m=max(1,(int)roundf(W/hedef));for(int k=0;k<m;k++)par.push_back(W/m);}
   s=0;int son=-1;for(size_t k=0;k<par.size();k++){f w=par[k];P2 on,yo;int ka,k0,k1;P2 b;yer(s+.05f,b,b,k0);yer(s+w-.05f,b,b,k1);yer(s+w/2,on,yo,ka);bool bas=k==0,sn=k+1==par.size();int uc=bas&&sn?1:bas?(ayni?1:2):sn?(ayni?2:1):0;int q=-1;
    if(g=="carsi"){if(w>8.9f)q=enYakin("carsiblok",w,max(bina,8.f)+2,nullptr,1.06f);for(int t=0;t<6&&q<0;t++){int al2=RI(0,15);if(al2==son&&t<5)continue;q=enYakin("carsi",w,bina,[&](const Sablon&x){return x.aile==al2;},1.25f);if(q>=0)son=al2;}if(q<0)q=enYakin("carsi",w,1e9,nullptr,1.5f);if(q>=0&&SB[q].d*w/SB[q].w>bina+3.5f){int z=enYakin("carsi",w,bina+2,nullptr,1.4f);if(z>=0)q=z;}}
    else{int na=g=="teras"?8:3;for(int t=0;t<na&&q<0;t++){int f0=(aile+t)%na;q=enYakin(g,w,bina,[&](const Sablon&x){return x.aile==f0&&x.uc==uc;},1.2f);}if(q<0)q=enYakin(g,w,1e9,[&](const Sablon&x){return x.uc==uc;},1.6f);}
    if(q<0||bina<2.6f)bosSay[a.tur]++;else{koy(q,on,yo,w/SB[q].w,min(k0,k1),max(k0,k1),A[ka].tx,A[ka].ty);konSay[a.tur]++;}
    s+=w;}
   continue;}
  bit[i]=1;f bina=max(a.bina,2.8f);P2 yo=a.yon();P2 on=a.on()-yo*a.geri;P2 V=yo*-1;P2 U={V.z,-V.x};
  if(a.tur=="ikiz"){
   if(a.es>=0&&a.es<n&&!A[a.es].yok){if(a.es<i)continue;Arsa&b=A[a.es];bit[a.es]=1;int al=RI(0,5);f hw=min(min(a.en,b.en)-.9f,8.2f);if(hw<4.6f)hw=min(a.en,b.en);bool ok=false;for(int t=0;t<6&&!ok;t++){int f0=(al+t)%6;for(int z=0;z<2;z++){Arsa&h=z?b:a;P2 bo=P2{a.ex*M,a.ey*M};P2 di=h.on()-bo;if(len(di)<.1f)continue;di=nrm(di);P2 hy=h.yon();P2 hV=hy*-1,hU={hV.z,-hV.x};int uc=dot(di,hU)>0?2:1;int q=enYakin("ikiz",hw,min(a.bina,b.bina)+.8f,[&](const Sablon&x){return x.aile==f0&&x.uc==uc;},1.3f);if(q<0)break;koy(q,bo+di*(hw/2)-hy*h.geri,hy,hw/SB[q].w,z?a.es:i,z?a.es:i,h.tx,h.ty);ok=true;}}
    if(ok){konSay[a.tur]+=2;continue;}}
   f w=a.en-1.6f;if(w<4.6f)w=a.en;w=min(w,10.f);int q=enYakin("ev",w,bina,nullptr,1.25f);if(q<0)q=enYakin("ikiz",w,bina+2,nullptr,1.5f);if(q<0){bosSay[a.tur]++;continue;}koy(q,on,yo,w/SB[q].w,i,i,a.tx,a.ty);konSay[a.tur]++;continue;}
  if(a.tur=="villa"||a.tur=="park_villa"||a.tur=="ucra"){f mx=min(a.en-2.4f,14.5f);vector<pair<int,f>> ad;for(int q:GR["ev"]){auto&s=SB[q];for(f o:{1.08f,1.f,.9f})if(s.w*o<=mx&&s.w*o>=min(mx*.55f,7.5f)&&s.d*o<=bina+1){ad.push_back({q,o});break;}}
   if(ad.empty()){int q=enYakin("ev",max(4.4f,min(a.en-.8f,8.f)),bina+1,nullptr,1.5f);if(q<0){bosSay[a.tur]++;continue;}ad.push_back({q,max(4.4f,min(a.en-.8f,8.f))/SB[q].w});}
   auto c=ad[RI(0,ad.size()-1)];koy(c.first,on,yo,c.second,i,i,a.tx,a.ty);konSay[a.tur]++;continue;}
  string g=a.tur=="park_apartman"?"kampus":a.tur;if(!GR.count(g))continue;
  if(a.tur=="kampus"&&a.en>30&&bina>20&&konSay["kilise"]<3){koy(GR["kilise"][0],on-yo*6,yo,min(1.f,(bina+2)/30.f),i,i,a.tx,a.ty);konSay["kilise"]++;continue;}
  int m=max(1,min(4,(int)roundf(a.en/18)));f pay=a.en/m;int sonq=-1;for(int k=0;k<m;k++){int b=-1;f bs=-1,bo=1;for(int q:GR[g]){auto&s=SB[q];f o=min(1.12f,min((pay-1.2f)/s.w,(bina+1.5f)/s.d));if(o<.8f)continue;f p=min(1.f,s.w*o/pay)+min(1.f,s.d*o/bina)*.6f+R(0,.35f)-(q==sonq?.5f:0);if(p>bs){bs=p;b=q;bo=o;}}
   if(b<0){f w=min(pay-.6f,9.f);string yd=a.tur=="sanayi"||a.tur=="avm"?"tekdukkan":"carsi";b=enYakin(yd,w,bina+1,nullptr,1.7f);if(b>=0)bo=w/SB[b].w;}
   if(b<0){bosSay[a.tur]++;continue;}sonq=b;koy(b,on+U*((k-(m-1)*.5f)*pay),yo,bo,i,i,a.tx,a.ty);konSay[a.tur]++;}}}
// ------------------------------------------------------------------ çevre
static P2 kenarda(const Kenar&e,f s,P2&d){int j=1;while(j+1<(int)e.a.size()&&e.a[j]<s)j++;d=nrm(e.p[j]-e.p[j-1]);return e.p[j-1]+d*(s-e.a[j-1]);}
static bool kopruUstu(const Kenar&e,f s,f pay=1.f){for(auto&k:e.kop)if(s>k.first-pay&&s<k.second+pay)return true;return false;}
static const int GK=20;static map<pair<int,int>,vector<int>> gz;static map<pair<int,int>,vector<pair<P2,f>>> bz;
static void asfaltDizin(){if(!gz.empty())return;for(size_t i=0;i<C.size();i++)if(C[i].t>=2)for(int gx=floorf(C[i].mn.x/GK);gx<=floorf(C[i].mx.x/GK);gx++)for(int gy=floorf(C[i].mn.z/GK);gy<=floorf(C[i].mx.z/GK);gy++)gz[{gx,gy}].push_back(i);}
static bool asfaltta(P2 q){auto it=gz.find({(int)floorf(q.x/GK),(int)floorf(q.z/GK)});if(it==gz.end())return false;for(int i:it->second)if(icinde(C[i].p,q))return true;return false;}
static map<pair<int,int>,vector<int>> kz;static bool kaldirimda(P2 q){if(kz.empty())for(size_t i=0;i<C.size();i++)if(C[i].t<2)for(int gx=floorf(C[i].mn.x/GK);gx<=floorf(C[i].mx.x/GK);gx++)for(int gy=floorf(C[i].mn.z/GK);gy<=floorf(C[i].mx.z/GK);gy++)kz[{gx,gy}].push_back(i);auto it=kz.find({(int)floorf(q.x/GK),(int)floorf(q.z/GK)});if(it==kz.end())return false;for(int i:it->second)if(icinde(C[i].p,q))return true;return false;}
static bool suda(P2 q){for(auto&p:SU)if(icinde(p,q))return true;return false;}
// engel: bina ayak izleri (dönük dikdörtgen)
struct Ayak{P2 c,U,V;f a,b;};static vector<Ayak> AY;static map<pair<int,int>,vector<int>> ayz;
struct Tesviye{P2 c,u;f a,b;/*yarı boy*/f pay;};static vector<Tesviye> TES;static vector<Poly> OZP;/*özel yapıların arsaları (pay dahil)*/static bool ozelde(P2 q){for(auto&p:OZP)if(fabsf(p[0].x-q.x)<180&&fabsf(p[0].z-q.z)<180&&icinde(p,q))return true;return false;}
static bool binada(P2 q,f pay){auto it=ayz.find({(int)floorf(q.x/GK),(int)floorf(q.z/GK)});if(it==ayz.end())return false;for(int i:it->second){auto&k=AY[i];P2 d=q-k.c;if(fabsf(dot(d,k.U))<k.a+pay&&fabsf(dot(d,k.V))<k.b+pay)return true;}return false;}
static void ayaklar(){AY.clear();ayz.clear();for(auto&y:Y){auto&s=SB[y.s];if(s.grup=="agac"||s.grup=="araba"||s.grup=="ticari"||s.grup=="kamyon"||s.grup=="otobus"||s.grup=="motor"||s.grup=="bisiklet"||s.grup=="lamba")continue;P2 yo={cosf(y.aci*PI/180),sinf(y.aci*PI/180)};P2 V=yo*-1,U={V.z,-V.x};f d=s.d*y.olcek;AY.push_back({P2{y.x*M,y.y*M}+V*(d/2),U,V,s.w*y.olcek/2,d/2});int i=AY.size()-1;f r=hypotf(AY[i].a,AY[i].b)+3;for(int gx=floorf((AY[i].c.x-r)/GK);gx<=floorf((AY[i].c.x+r)/GK);gx++)for(int gy=floorf((AY[i].c.z-r)/GK);gy<=floorf((AY[i].c.z+r)/GK);gy++)ayz[{gx,gy}].push_back(i);}}
static bool donelde2(P2 q,f pay=1.5f);static bool halkaMi(size_t i);
// Taşma denetimi: yapının 0,4-4 m yükseklikteki gerçek yüzeyleri asfaltın üstünde mi. Taşan derinliği (m) döner.
static bool esyaMi(const string&g){static const set<string> z={"agac","araba","ticari","kamyon","otobus","motor","bisiklet","lamba","is"};return z.count(g)||g.rfind("e_",0)==0||g.rfind("isik",0)==0||g=="lambacift"||g=="gecit"||g=="fener";}
static bool kirAsfalt(P2 q){for(auto&z:KY){if(halkaMi(&z-&KY[0]))continue;f w=(z.s==1?.31f:z.s==2?.24f:.17f)*M;for(size_t j=0;j+1<z.p.size();j++){P2 a=z.p[j],r=z.p[j+1]-a;f l=dot(r,r);if(l<1e-4f)continue;f t=clampf(dot(q-a,r)/l,0,1);if(len(q-(a+r*t))<w)return true;}}return false;}
static bool genisAsfalt(P2 q);static f v3l(V3 a){return sqrtf(dot(a,a));}
static bool yolda(P2 q){return asfaltta(q)||genisAsfalt(q)||donelde2(q,-.2f)||kirAsfalt(q);}
static vector<vector<P2>> IZ;/*şablon → yerel iz noktaları (u,v)*/
static const vector<P2>&iz(int s){if(IZ.size()<SB.size())IZ.resize(SB.size());auto&v=IZ[s];if(v.empty()){set<pair<int,int>> z;auto ek=[&](V3 p){if(p.y>.4f&&p.y<4.2f)z.insert({(int)lrintf(p.x*4),(int)lrintf(p.z*4)});};for(auto&t:SB[s].lod[0]){V3 a=t.p[0],b=t.p[1],c=t.p[2];int n=clampf(max(v3l(b-a),max(v3l(c-a),v3l(c-b)))/1.0f,1,24);for(int i=0;i<=n;i++)for(int j=0;i+j<=n;j++)ek(a+(b-a)*((f)i/n)+(c-a)*((f)j/n));}for(auto&q:z)v.push_back({q.first/4.f,q.second/4.f});if(v.empty())v.push_back({0,0});}return v;}
static P2 dunya(const Yer&y,P2 l){P2 yo={cosf(y.aci*PI/180),sinf(y.aci*PI/180)},V=yo*-1,U={V.z,-V.x};return P2{y.x*M,y.y*M}+(U*l.x+V*l.z)*y.olcek;}
static int tasan(const Yer&y,int enCok=1<<30){int n=0;for(P2 l:iz(y.s))if(yolda(dunya(y,l))&&++n>=enCok)break;return n;}
static void tasmaDenet(){map<string,pair<int,int>> m;int t=0;for(auto&y:Y){if(esyaMi(SB[y.s].grup))continue;auto&z=m[SB[y.s].grup];z.second++;int n=tasan(y);if(n>2){z.first++;t++;if(getenv("YERLER"))fprintf(stderr,"@tasma %s %.0f %.0f %d/%zu a%d\n",SB[y.s].ad.c_str(),y.x*M,y.y*M,n,iz(y.s).size(),y.a0);}}{int kl=0,cok=0;map<string,int> kg;for(auto&y:Y){if(esyaMi(SB[y.s].grup))continue;int n=0;auto&v=iz(y.s);for(P2 l:v)if(kaldirimda(dunya(y,l)))n++;if(n>2){kl++;if(n*8>(int)v.size()){cok++;kg[SB[y.s].grup]++;}}}fprintf(stderr,"kaldırıma taşan yapı %d (izinin sekizde birinden çoğu %d):",kl,cok);for(auto&z:kg)fprintf(stderr," %s %d",z.first.c_str(),z.second);fprintf(stderr,"\n");}fprintf(stderr,"yola taşan yapı %d:",t);for(auto&z:m)if(z.second.first)fprintf(stderr," %s %d/%d",z.first.c_str(),z.second.first,z.second.second);fprintf(stderr,"\n");}
// Yola taşan binayı düzeltir: önce geri ve yana kaydırır, sonra küçültür, sonra daha küçük şablon dener; olmazsa kaldırır.
static void tasmaDuzelt(){asfaltDizin();ayaklar();auto carp=[&](const Yer&y,int no){int n=0;for(P2 l:iz(y.s)){P2 q=dunya(y,l);auto it=ayz.find({(int)floorf(q.x/GK),(int)floorf(q.z/GK)});if(it==ayz.end())continue;for(int i:it->second)if(i!=no){auto&k=AY[i];P2 d=q-k.c;if(fabsf(dot(d,k.U))<k.a-.15f&&fabsf(dot(d,k.V))<k.b-.15f){n++;break;}}}return(f)n/iz(y.s).size();};
 int no=-1,say=0,kay=0,kuc=0,deg=0,sil=0;f enGeri=0;for(auto&y:Y){auto&g=SB[y.s].grup;if(g=="agac"||g=="araba"||g=="ticari"||g=="kamyon"||g=="otobus"||g=="motor"||g=="bisiklet"||g=="lamba")continue;no++;if(esyaMi(g)||y.a0<0||tasan(y,2)<2)continue;say++;P2 yo={cosf(y.aci*PI/180),sinf(y.aci*PI/180)},V=yo*-1,U={V.z,-V.x};f c0=carp(y,no);
  auto dene=[&](int s,f olc,f geri,f yan){Yer z=y;z.s=s;z.olcek=olc;P2 q=(V*geri+U*yan)*(1/M);z.x+=q.x;z.y+=q.z;return z;};struct Ad{f m,o,b,l;};static vector<Ad> ad;if(ad.empty()){for(f o:{1.f,.95f,.9f,.85f,.8f})for(f b=0;b<3.1f;b+=.25f)for(f l:{0.f,.4f,-.4f,.9f,-.9f,1.5f,-1.5f})ad.push_back({b+(1-o)*14+fabsf(l)*.8f,o,b,l});sort(ad.begin(),ad.end(),[](const Ad&a,const Ad&b){return a.m<b.m;});}
  bool ok=false;for(auto&a:ad){Yer z=dene(y.s,y.olcek*a.o,a.b,a.l);if(tasan(z,2)<2&&carp(z,no)<=c0+.03f){y=z;ok=true;if(a.o<1)kuc++;else kay++;enGeri=max(enGeri,a.b);break;}}
  if(!ok){vector<int> v;for(int s:GR[SB[y.s].grup])if(SB[s].w*SB[s].d<SB[y.s].w*SB[y.s].d*.95f)v.push_back(s);if(GR.count("tekdukkan")&&(SB[y.s].grup=="carsi"||SB[y.s].grup=="carsiblok"))for(int s:GR["tekdukkan"])v.push_back(s);sort(v.begin(),v.end(),[](int a,int b){return SB[a].w*SB[a].d>SB[b].w*SB[b].d;});for(int s:v){for(f o:{1.f,.85f}){for(f b:{0.f,.6f,1.2f,2.f}){for(f l:{0.f,1.f,-1.f,2.f,-2.f}){Yer z=dene(s,o,b,l);if(tasan(z,2)<2&&carp(z,no)<=c0+.03f){y=z;ok=true;deg++;break;}}if(ok)break;}if(ok)break;}if(ok)break;}}
  if(!ok){y.s=-1;sil++;}}
 Y.erase(remove_if(Y.begin(),Y.end(),[](const Yer&y){return y.s<0;}),Y.end());fprintf(stderr,"taşma düzeltme: %d yapı (kaydırılan %d, küçültülen %d, değişen %d, kaldırılan %d), en çok %.2f m geri\n",say,kay,kuc,deg,sil,enGeri);}
static vector<P2> agacP;static map<pair<int,int>,vector<P2>> agz;
static bool agac(P2 p,f araBosluk,bool kucuk){if(ozelde(p)||donelde2(p))return false;int gx=floorf(p.x/GK),gy=floorf(p.z/GK);for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(P2 q:agz[{gx+a,gy+b}])if(len(p-q)<araBosluk)return false;agz[{gx,gy}].push_back(p);f an=R(0,6.28f);auto&L=kucuk||CH(.3f)?AG_K:AG_S;koy(L[RI(0,L.size()-1)],p,{cosf(an),sinf(an)},kucuk?R(.62f,.85f):R(.78f,1.05f),-1,-1);return true;}
static void serit(P2 a,P2 b,f w,f y,V3 c,Mat m=PLAIN){P2 d=b-a;f L=len(d);if(L<.02f)return;d=nrm(d);P2 n=perp(d);quad({a.x+n.x*w/2,y,a.z+n.z*w/2},{b.x+n.x*w/2,y,b.z+n.z*w/2},{b.x-n.x*w/2,y,b.z-n.z*w/2},{a.x-n.x*w/2,y,a.z-n.z*w/2},UP,c,m);}
#include "yol.h"
static vector<string> DOLGU_EK;static vector<int> ARP;/*park ağırlıklı araç listesi*/static int arabaSec(){if(ARP.empty())for(auto&p:PARKA)for(int i=0;i<p.second;i++)ARP.push_back(p.first);static deque<string> son;int s=0;for(int t=0;t<14;t++){s=ARP[RI(0,ARP.size()-1)];bool v=false;for(auto&z:son)if(z==SB[s].tip)v=true;if(!v)break;}son.push_back(SB[s].tip);if(son.size()>6)son.pop_front();return s;}

/*araç: orta nokta, ileri yön*/static void araba(P2 orta,P2 ileri){koy(arabaSec(),orta,perp(ileri)*-1,1,-1,-1);}
static int tipSec(const char*g,const char*t){vector<int> v;for(int i:GR[g])if(SB[i].tip==t||!*t)v.push_back(i);return v.empty()?arabaSec():v[RI(0,v.size()-1)];}
static void parkKur(){size_t n=Y.size();int say=0;for(size_t i=0;i<n;i++){Yer y=Y[i];if(SB[y.s].park.empty())continue;P2 yo={cosf(y.aci*PI/180),sinf(y.aci*PI/180)},V=yo*-1,U={V.z,-V.x};for(auto k:SB[y.s].park){P2 w=P2{y.x*M,y.y*M}+(U*k.p.x+V*k.p.z)*y.olcek,d=U*k.d.x+V*k.d.z;int s=k.tur==0?arabaSec():k.tur==1?tipSec("ticari",CH(.7f)?"panelvan":""):k.tur==2?tipSec("araba","taksi"):k.tur==12?tipSec("araba","polis"):k.tur==13?tipSec("araba","ambulans"):k.tur==14?tipSec("is","itfaiye"):k.tur==21?tipSec("otobus",""):tipSec("kamyon","kutukamyon");koy(s,w,perp(d)*-1,1,y.a0,y.a1,y.tx,y.ty);Y.back().tx=y.tx;Y.back().sahip=i;say++;}}fprintf(stderr,"yapı arsalarındaki araç: %d\n",say);}
static void araba2(P2 orta,P2 ileri){araba(orta,ileri);Y.back().tx=-1;}static vector<P2> HVY;
static const V3 WHITE=hx(0xe6dfd0),YEL=hx(0xb8984f),KERB=hx(0xcfc5b4);
static vector<Tri> CV;// sabit çevre
static void cokUcgen(const Poly&p0,f y,V3 c,Mat m){Poly p=p0;if(alan(p)<0)reverse(p.begin(),p.end());vector<int> v(p.size());iota(v.begin(),v.end(),0);int g=0;while(v.size()>2&&g++<20000){bool k=false;int n=v.size();for(int i=0;i<n;i++){P2 a=p[v[(i+n-1)%n]],b=p[v[i]],d=p[v[(i+1)%n]];f cr=(b.x-a.x)*(d.z-a.z)-(b.z-a.z)*(d.x-a.x);if(cr<=1e-6f){if(cr>-1e-6f){v.erase(v.begin()+i);k=true;break;}continue;}
   bool ic=false;for(int j:v){P2 q=p[j];if(len(q-a)<1e-4f||len(q-b)<1e-4f||len(q-d)<1e-4f)continue;auto S=[](P2 a,P2 b,P2 c){return(b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x);};if(S(a,b,q)>=0&&S(b,d,q)>=0&&S(d,a,q)>=0){ic=true;break;}}if(ic)continue;
   tri({a.x,y,a.z},{b.x,y,b.z},{d.x,y,d.z},UP,c,m,a,b,d);v.erase(v.begin()+i);k=true;break;}if(!k)break;}}
static bool halkaMi(size_t i);static f kyPay(size_t i);
// özel yapılar: yol kenarında, yola dönük; boş araziye ya da birkaç arsanın yerine
static void ozelYapilar(){const f H=2;int gx=145*M/H,gy=135*M/H;vector<char> d((size_t)gx*gy,0);auto dol=[&](const Poly&p,char v){P2 mn={1e9,1e9},mx={-1e9,-1e9};for(P2 q:p){mn={min(mn.x,q.x),min(mn.z,q.z)};mx={max(mx.x,q.x),max(mx.z,q.z)};}for(int y=max(0,(int)(mn.z/H));y<=min(gy-1,(int)(mx.z/H)+1);y++)for(int x=max(0,(int)(mn.x/H));x<=min(gx-1,(int)(mx.x/H)+1);x++)if(icinde(p,{x*H,y*H}))d[(size_t)y*gx+x]=v;};
 auto genis=[&](const Poly&p,f r,char v){for(size_t i=0;i+1<p.size();i++){P2 e=p[i+1]-p[i];f L=len(e);for(f s=0;s<=L;s+=H){P2 q=p[i]+e*(s/max(L,.01f));int k=r/H;for(int y=-k;y<=k;y++)for(int x=-k;x<=k;x++){int X=q.x/H+x,Y=q.z/H+y;if(X>=0&&Y>=0&&X<gx&&Y<gy)d[(size_t)Y*gx+X]=v;}}}};
 for(auto&c:C)dol(c.p,1);for(auto&p:SU){dol(p,1);Poly q=p;q.push_back(p[0]);genis(q,6,1);}for(auto&p:PARK)dol(p,1);for(auto&p:MEZAR)if(p.size()>2)dol(p,1);for(auto&p:RAY)genis(p,7,1);for(auto&k:KN)for(size_t i=0;i<k.p.size();i++)genis({k.p[i],k.p[i]+P2{1,0}},k.g[i]*.5f+4,1);
 for(size_t i=0;i<KY.size();i++)genis(KY[i].p,kyPay(i),1);for(auto&k:KE)genis({k.p,k.p+P2{1,0}},12,1);for(auto&k:CY)genis({k.p,k.p+P2{1,0}},14,1);{P2 my={69*M,70*M};genis({my,my+P2{1,0}},46,1);}
 map<pair<int,int>,vector<int>> az;for(size_t i=0;i<A.size();i++){P2 o=A[i].on();az[{(int)floorf(o.x/40),(int)floorf(o.z/40)}].push_back(i);}
 struct Ad{int e;f s;int y;};vector<Ad> ad;for(size_t i=0;i<E.size();i++)if(E[i].s<4)for(f s=E[i].t0+4;s<E[i].L-E[i].t1-4;s+=7)for(int y=-1;y<2;y+=2)if(!kopruUstu(E[i],s,12))ad.push_back({(int)i,s,y});
 P2 mer={69*M,70*M};
 for(auto&o:OZ){vector<P2> kon;for(int c=0;c<o.say;c++){f bs=-1e9;P2 bo,by;vector<int> bk;
   for(auto&a:ad){if(o.w<60&&R()<.35f)continue;Kenar&e=E[a.e];P2 dr;P2 p=kenarda(e,a.s,dr);P2 n=perp(dr)*(f)a.y;f h=(e.s==1?.4f+.1f:e.s==2?.3f+.2f:.2f+.2f)*M+.4f;P2 on=p+n*h;P2 orta=on+n*(o.d/2);f yk=1e9;for(P2 q:kon)yk=min(yk,len(q-orta));if(yk<o.ara)continue;
    bool ok=true;for(f v=1;v<=o.d&&ok;v+=3)for(f u=-o.w/2+.5f;u<=o.w/2;u+=3){P2 q=on+dr*u+n*v;int X=lrintf(q.x/H),Y=lrintf(q.z/H);if(X<1||Y<1||X>=gx-1||Y>=gy-1||d[(size_t)Y*gx+X]){ok=false;break;}}if(!ok)continue;
    vector<int> sok;int gX=floorf(orta.x/40),gY=floorf(orta.z/40),kk=2+(o.w>70)+(o.w>120);f ceza=0;for(int y=-kk;y<=kk&&ok;y++)for(int x=-kk;x<=kk&&ok;x++){auto it=az.find({gX+x,gY+y});if(it==az.end())continue;for(int j:it->second){Arsa&l=A[j];if(l.yok)continue;P2 ly=l.yon(),lu=perp(ly);bool g=false;for(int z=0;z<9&&!g;z++){P2 q=l.on()+lu*((z%3-1)*(l.en*.5f-.6f))-ly*(l.geri+(l.bina+1)*(z/3)*.5f);P2 t=q-on;g=fabsf(dot(t,dr))<o.w/2+.3f&&dot(t,n)>-.5f&&dot(t,n)<o.d+.8f;}if(!g)continue;if(l.tur=="carsi"||l.tur=="kule"||l.tur=="avm"||l.tur=="kampus"&&o.w<70){ok=false;break;}sok.push_back(j);ceza+=l.tur=="sanayi"?1.6f:1;}}
    if(!ok||(int)sok.size()>o.sok)continue;if(!sok.empty()){auto mm=minmax_element(sok.begin(),sok.end());if(*mm.second-*mm.first+1>(int)sok.size())ceza+=5;}/*oyun dükkân koyduğu satırı tek aralıkla denetler*/f mu=len(orta-mer);f p1=-ceza*1.1f+R(0,3)+min(yk==1e9?800:yk,900.f)*.006f;string g=o.ad;if(g=="belediye"||g=="otel"||g=="sinema"||g=="kutuphane")p1-=mu*.012f;else if(g=="stadyum")p1-=fabsf(mu-620)*.006f;else if(g=="hastane")p1-=fabsf(mu-420)*.006f;else if(g=="petrol")p1+=e.s==1?3:e.s==2?1.5f:-3;else if(g=="futbol"||g=="tenis")p1-=ceza*2;
    if(p1>bs){bs=p1;bo=on;by=n*-1;bk=sok;}}
   if(bs<-1e8){bosSay[o.ad]++;continue;}kon.push_back(bo-by*(o.d/2));int a0=-1,a1=-1;if(!bk.empty()){sort(bk.begin(),bk.end());a0=a1=bk[0];for(int j:bk)if(j==a1+1)a1=j;for(int j:bk)A[j].yok=true;}
   P2 U=perp(by);Poly z;for(int i=0;i<4;i++)z.push_back(bo+U*((i==0||i==3)?-o.w/2-1:o.w/2+1)-by*(i<2?-1.f:o.d+1));dol(z,1);{Poly g;for(int i=0;i<4;i++)g.push_back(bo+U*((i==0||i==3)?-o.w/2-2.6f:o.w/2+2.6f)-by*(i<2?-.2f:o.d+2.8f));OZP.push_back(g);TES.push_back({bo-by*(o.d/2),U,o.w/2,o.d/2,o.w>60?70.f:38.f});}int q=GR[o.ad][c%o.cesit];koy(q,bo,by,1,a0,a1);konSay[o.ad]++;if(getenv("YERLER"))fprintf(stderr,"@%s %.0f %.0f %d %d\n",o.ad,bo.x-by.x*o.d/2,bo.z-by.z*o.d/2,a0,a1);}}
}
// 7) boş arazi: yolun, kaldırımın, binanın, suyun dışında kalan her yer çim ve ağaç; şehir meydanı taş döşeli
static void acikAlan(){const f H=2.f;int gx=145*M/H,gy=135*M/H;vector<f> d((size_t)gx*gy,1e4f);auto at=[&](int x,int y)->f&{return d[(size_t)y*gx+x];};
 auto dol=[&](const Poly&p){P2 mn={1e9,1e9},mx={-1e9,-1e9};for(P2 q:p){mn={min(mn.x,q.x),min(mn.z,q.z)};mx={max(mx.x,q.x),max(mx.z,q.z)};}for(int y=max(0,(int)(mn.z/H));y<=min(gy-1,(int)(mx.z/H)+1);y++)for(int x=max(0,(int)(mn.x/H));x<=min(gx-1,(int)(mx.x/H)+1);x++)if(icinde(p,{x*H,y*H}))at(x,y)=0;};
 for(auto&c:C)dol(c.p);for(auto&p:SU)dol(p);for(auto&p:PARK)dol(p);for(auto&p:MEZAR)if(p.size()>2)dol(p);for(auto&k:AY){Poly p;for(int i=0;i<4;i++)p.push_back(k.c+k.U*((i==0||i==3)?-k.a:k.a)+k.V*(i<2?-k.b:k.b));dol(p);}
 for(auto&p:RAY)for(size_t i=0;i+1<p.size();i++){P2 e=p[i+1]-p[i];f L=len(e);for(f s=0;s<L;s+=1.5f){P2 q=p[i]+e*(s/L);for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){int X=q.x/H+x,Y=q.z/H+y;if(X>=0&&Y>=0&&X<gx&&Y<gy)at(X,Y)=0;}}}
 for(int k=0;k<2;k++){for(int y=1;y<gy;y++)for(int x=1;x<gx-1;x++)at(x,y)=min({at(x,y),at(x-1,y)+H,at(x,y-1)+H,at(x-1,y-1)+H*1.414f,at(x+1,y-1)+H*1.414f});for(int y=gy-2;y>=0;y--)for(int x=gx-2;x>0;x--)at(x,y)=min({at(x,y),at(x+1,y)+H,at(x,y+1)+H,at(x+1,y+1)+H*1.414f,at(x-1,y+1)+H*1.414f});}
 // şehir sınırı: arsaya / asfalta uzak yer kırdır
 vector<char> ic((size_t)gx*gy,0);for(auto&a:A){P2 q=a.on();int r=42/H,X=q.x/H,Y=q.z/H;for(int y=-r;y<=r;y++)for(int x=-r;x<=r;x++)if(x*x+y*y<r*r&&X+x>=0&&Y+y>=0&&X+x<gx&&Y+y<gy)ic[(size_t)(Y+y)*gx+X+x]=1;}
 // taş döşeli yer: çarşı, sokak arası ve kulelerin çevresi + meydan. Sınır ızgaraya değil uzaklık alanına göre kesilir, dişli olmaz
 vector<f> cu((size_t)gx*gy,99);for(auto&a:A)if(!a.yok&&(a.tur=="carsi"||a.tur=="mews"||a.tur=="kule")){P2 e=perp(a.yon());for(f s=-a.en/2;s<=a.en/2+.1f;s+=max(1.f,a.en/3)){P2 q=a.on()-a.yon()*4.f+e*s;int r=24/H,X=q.x/H,Y=q.z/H;for(int y=-r;y<=r;y++)for(int x=-r;x<=r;x++)if(X+x>=0&&Y+y>=0&&X+x<gx&&Y+y<gy){f&z=cu[(size_t)(Y+y)*gx+X+x];z=min(z,len(P2{(X+x)*H,(Y+y)*H}-q));}}}
 // yolun ve kaldırımın altı da dolar: aralarındaki ince yarıklardan çim görünmez
 vector<char> yolA((size_t)gx*gy,0);{vector<f> sak=d;fill(d.begin(),d.end(),1e4f);for(auto&c:C)dol(c.p);for(size_t k=0;k<d.size();k++)yolA[k]=d[k]==0;fill(d.begin(),d.end(),1e4f);for(auto&p:SU)dol(p);for(auto&p:PARK)dol(p);for(size_t k=0;k<d.size();k++)if(d[k]==0)yolA[k]=0;d=sak;}
 P2 my={69*M,70*M};const f E0=1.2f;auto F=[&](int x,int y){return ic[(size_t)y*gx+x]?at(x,y)-E0:-1.f;};OBJ++;
 auto G=[&](int x,int y){return max(48-len(P2{x*H,y*H}-my),min(12.5f-cu[(size_t)y*gx+x],7.f-at(x,y)));};auto tas=[&](int x,int y){return G(x,y)>-1;};
 auto dolu=[&](int x,int y){return ic[(size_t)y*gx+x]&&(at(x,y)>0||yolA[(size_t)y*gx+x]);};auto tam=[&](int x,int y){return dolu(x,y)&&dolu(x+1,y)&&dolu(x+1,y+1)&&dolu(x,y+1);};
 auto cins=[&](int x,int y){int yl=yolA[(size_t)y*gx+x]+yolA[(size_t)y*gx+x+1]+yolA[(size_t)(y+1)*gx+x]+yolA[(size_t)(y+1)*gx+x+1];if(yl==4)return 0;f a=G(x,y),b=G(x+1,y),c=G(x+1,y+1),e=G(x,y+1);if(a>0&&b>0&&c>0&&e>0)return 1;if(a<=0&&b<=0&&c<=0&&e<=0)return 2;return 3;};
 auto bas=[&](const vector<P2>&o,int c){if(c==2)return;/*çim: oyundaki zemin mesh'i zaten aynı çim*/static const V3 R_[]={hx(0x8b837b),hx(0xc4b8a4),hx(0x7f8c5c)};f yk=.022f;for(size_t i=1;i+1<o.size();i++)tri({o[0].x,yk,o[0].z},{o[i].x,yk,o[i].z},{o[i+1].x,yk,o[i+1].z},UP,R_[c],c==2?GRASS:KALDIRIM,o[0],o[i],o[i+1]);};
 auto kes=[&](const vector<P2>&p,const vector<f>&v,vector<P2>&o,vector<f>*g0,vector<f>*g1){o.clear();if(g1)g1->clear();int n=p.size();for(int i=0;i<n;i++){int j=(i+1)%n;if(v[i]>0){o.push_back(p[i]);if(g1)g1->push_back((*g0)[i]);}if((v[i]>0)!=(v[j]>0)){f t=v[i]/(v[i]-v[j]);o.push_back(p[i]+(p[j]-p[i])*t);if(g1)g1->push_back((*g0)[i]+((*g0)[j]-(*g0)[i])*t);}}};
 for(int y=0;y+1<gy;y++)for(int x=0;x+1<gx;x++){vector<P2> p={{x*H,y*H},{x*H+H,y*H},{x*H+H,y*H+H},{x*H,y*H+H}},o,q;int c=cins(x,y);
  if(tam(x,y)&&c<3){int z=1,en=c==0?9:5;while(z<en&&x+z+1<gx&&tam(x+z,y)&&cins(x+z,y)==c)z++;p[1].x=p[2].x=(x+z)*H;bas(p,c);x+=z-1;continue;}
  vector<f> v={F(x,y),F(x+1,y),F(x+1,y+1),F(x,y+1)},g={G(x,y),G(x+1,y),G(x+1,y+1),G(x,y+1)},g2;if(tam(x,y)){o=p;g2=g;}else{if(v[0]<=0&&v[1]<=0&&v[2]<=0&&v[3]<=0)continue;kes(p,v,o,&g,&g2);}
  kes(o,g2,q,nullptr,nullptr);if(q.size()>2)bas(q,1);for(f&z:g2)z=-z;kes(o,g2,q,nullptr,nullptr);if(q.size()>2)bas(q,2);}
 for(int k=0;k<26000;k++){int x=RI(2,gx-3),y=RI(2,gy-3);if(F(x,y)<2.2f)continue;P2 q={x*H+R(-.9f,.9f),y*H+R(-.9f,.9f)};if(len(q-my)<48||tas(x,y))continue;if(fb2(q.x*.03f,q.z*.03f,51)<.42f)continue;agac(q,F(x,y)>7?6.5f:5.4f,F(x,y)<4);}
 // meydan: çeşme, ağaç halkası, banklar
 {V3 o={my.x,0,my.z};V3 st=hx(0xcfc4b0);OBJ++;f q=4.2f;cyl(o,o+V3{0,.6f,0},q,q,32,st,PLAIN);cyl(o+V3{0,.6f,0},o+V3{0,.62f,0},q-.45f,q-.45f,32,hx(0x86a3aa),PLAIN);cyl(o+V3{0,.6f,0},o+V3{0,2.6f,0},.6f,.35f,12,st,PLAIN);cyl(o+V3{0,2.f,0},o+V3{0,2.4f,0},.6f,1.9f,18,st,PLAIN);cyl(o+V3{0,2.6f,0},o+V3{0,4.4f,0},.22f,.1f,10,hx(0x5f7a70),PLAIN);
  for(int i=0;i<16;i++){f a=(i+.5f)*PI/8;P2 dd={cosf(a),sinf(a)};if(i%2==0){Fr F{my+dd*8.5f,perp(dd),dd};OBJ++;box(F,-1.f,1.f,-.25f,.25f,.42f,.52f,hx(0x8a5f3e),WOOD);box(F,-1.f,1.f,.22f,.3f,.52f,1,hx(0x8a5f3e),WOOD);}P2 t=my+dd*19.f;if(!binada(t,2)&&!asfaltta(t)){Fr G{t,dd,perp(dd)};box(G,-1,1,-1,1,0,.3f,st,STONE,hx(0x7f8c5c),GRASS);agac(t,4,true);}}}}
/*sinyal başlığının yeri: şablon tabanı q, dışa bakan yön; u sürüş yönü*/struct SinHam{P2 q,yon;bool kol;int dug,faz;};static vector<SinHam> SINH;static void sinyalYaz(P2 q,P2 yon,bool kol,int dug,int faz){SINH.push_back({q,yon,kol,dug,faz});}
static vector<P2> IGNE;
#include "donel.h"
static bool donelde2(P2 q,f pay){return donelde(q,pay);}
#include "dolgu.h"
static void cevre(){LOD=0;T.clear();
 asfaltDizin();
 const f YB=.03f,YY=.105f;// arsa zemini, yol boyası (asfalt 0.084)
 // 1) arsa zeminleri, çitler, ön bahçe
 /*çit, duvar, çalı: 0,8 m'lik parçalar; yol, kaldırım, su ya da başka yapının üstüne düşen parça çizilmez*/auto engel=[&](P2 q){return asfaltta(q)||kaldirimda(q)||suda(q)||binada(q,-.05f)||ozelde(q);};
 auto citler=[&](const Fr&F,f u0,f u1,f v0,f v1,f y0,f y1,V3 c,Mat m,V3 ct,Mat mt){bool uz=u1-u0>v1-v0;f L=uz?u1-u0:v1-v0;int n=max(1,(int)ceilf(L/.8f));int bas=-1;for(int i=0;i<=n;i++){bool ok=false;if(i<n){f t=(i+.5f)/n;P2 q=uz?F.p(u0+L*t,(v0+v1)/2):F.p((u0+u1)/2,v0+L*t);ok=!engel(q);}if(ok&&bas<0)bas=i;if(!ok&&bas>=0){f a=L*bas/n,b=L*i/n;if(uz)box(F,u0+a,u0+b,v0,v1,y0,y1,c,m,ct,mt);else box(F,u0,u1,v0+a,v0+b,y0,y1,c,m,ct,mt);bas=-1;}}};
 for(size_t i=0;i<A.size();i++){Arsa&a=A[i];if(a.yok)continue;OBJ++;P2 yo=a.yon(),V=yo*-1,U={V.z,-V.x};Fr F{a.on()-U*(a.en/2),U,V};f w=a.en,g=a.geri,b=g+a.bina,D=a.derin;{f d0=b+1.2f;while(d0<D){bool k=false;for(int z=0;z<5;z++)if(ozelde(F.p(w*z/4,d0+.6f)))k=true;if(k)break;d0+=.5f;}D=min(D,max(d0,b));}bool ev=a.tur=="teras"||a.tur=="ikiz"||a.tur=="villa"||a.tur=="park_villa"||a.tur=="ucra"||a.tur=="park_teras";if(w<2.5f||D<2.5f)continue;
  V3 tas=hx(0xb9ab96);if(!ev){}auto Q=[&](f u0,f u1,f v0,f v1,V3 c,Mat m,f YB=.03f){if(m==PAVE)m=KALDIRIM;if(v0==0){v0=-1.6f;u0-=.5f;u1+=.5f;}int n=max(1,(int)ceilf((v1-v0)/5));for(int k=0;k<n;k++){f a0=v0+(v1-v0)*k/n,a1=v0+(v1-v0)*(k+1)/n;if(YB>.04f&&(engel(F.p((u0+u1)/2,(a0+a1)/2))||engel(F.p(u0,(a0+a1)/2))||engel(F.p(u1,(a0+a1)/2))))continue;quad(F.P(u0,a0,YB),F.P(u1,a0,YB),F.P(u1,a1,YB),F.P(u0,a1,YB),UP,c,m,{u0,a0});}};
  if(ev){bool cim=CH(.76f);V3 gc=cim?(CH(.6f)?hx(0x7f8d52):hx(0x8c935a)):hx(0xb3a590);Q(0,w,0,min(b+1.2f,D),tas*.97f,PAVE);if(D>b+1.6f){Q(0,w,b+1.2f,D,gc,cim?GRASS:PAVE);
    V3 fc=CH(.7f)?hx(0x8f6d4f):hx(0x7d6a5c);f v0=b+.3f;if(D-v0>2.4f){citler(F,-.05f,.05f,v0,D,0,1.55f,fc,WOOD,fc,WOOD);citler(F,0,w,D-.05f,D+.05f,0,1.6f,fc*.96f,WOOD,fc*.96f,WOOD);
     if(D-b>6){if(CH(.45f)&&w>4.4f)agac(F.p(CH(.5f)?1.5f:w-1.5f,D-R(1.4f,2.6f)),3.6f,true);if(CH(.35f)&&w>4){OBJ++;f u=CH(.5f)?.3f:w-2.3f;f s0=D-2.1f;bool uy=true;for(f x:{0.f,1.f,2.f})for(f y:{0.f,.9f,1.8f})if(engel(F.p(u+x,s0+y)))uy=false;if(uy){box(F,u,u+2,s0,s0+1.8f,0,1.9f,hx(0x9b7a58),WOOD);quad(F.P(u-.1f,s0-.15f,1.85f),F.P(u+2.1f,s0-.15f,1.85f),F.P(u+2.1f,s0+1.9f,2.4f),F.P(u-.1f,s0+1.9f,2.4f),UP,hx(0x6f6a72),FLAT);}}}
     YAPRAK=1;if(CH(.5f)){V3 gr=GRN[RI(0,5)];V3 bp=F.P(CH(.5f)?.8f:w-.8f,b+R(1.8f,max(1.9f,D-b-.8f)),.5f);if(!engel({bp.x,bp.z}))blob(bp,{.8f,.65f,.8f},gr);}YAPRAK=0;}}
   if(g>1.1f&&w>3.6f){OBJ++;bool yan=CH(.5f);f u0=yan?0:w*.36f,u1=yan?w*.64f:w;if(CH(.5f)){citler(F,u0,u1,.05f,.27f,0,.8f,CH(.5f)?REDB[1]:YELB[1],BRICK,hx(0xcabfad),LINE);}else{V3 cl=GRN[RI(0,3)];citler(F,u0,u1,.06f,.6f,0,.95f,cl,LEAF,cl,LEAF);}if(g>2.4f)Q(u0+.2f,u1-.2f,.7f,g-.3f,hx(0x7f8d52),GRASS,.047f);}}
  else if(a.tur=="sanayi"||a.tur=="avm"){Q(0,w,0,D,hx(0x68646c),ASFALT);if(D-b>5.2f){for(f u=1;u<w-1;u+=2.5f){V3 q0=F.P(u,b+.6f,YB+.015f),q1=F.P(u,b+5.2f,YB+.015f);serit({q0.x,q0.z},{q1.x,q1.z},.1f,YB+.02f,WHITE);if(u<w-3&&CH(.45f))koy(arabaSec(),F.p(u+1.25f,b+2.9f),U,1,(int)i,(int)i);}}}
  else if(a.tur=="kule"||a.tur=="kampus"||a.tur=="park_apartman"){Q(0,w,0,min(D,b+1.5f),tas,PAVE);if(D>b+2)Q(0,w,b+1.5f,D,hx(0x7f8d52),GRASS);for(f u=3;u<w-2&&D-b>4;u+=8)if(CH(.6f))agac(F.p(u,D-1.8f),4.5f,false);}
  else Q(0,w,0,D,hx(0x9f9483),PAVE);}
 vector<Tri> yakin;
 // 2) bordürler: asfalt sınırı
 // 3) yol çizgileri
 vector<vector<pair<f,f>>> kes(E.size());for(auto&s:I)if(s.k>=0&&s.tur=="zebra")kes[s.k].push_back({s.s0*M-3.4f,s.s0*M+3.4f});
 kavsaklar();sehirDonel();sehirYollari();for(size_t i=0;i<DN.size();i++)donelCiz(DN[i],i);dolguZemin();
 OBJ++;for(auto&c:C){if(c.t<2)continue;f yn=alan(c.p)>0?-1:1;int n=c.p.size();for(int i=0;i<n;i++){P2 a=c.p[i],b=c.p[(i+1)%n];f L=len(b-a);if(L<.05f)continue;P2 d=(b-a)*(1/L),dis=perp(d)*yn;int m=max(1,(int)ceilf(L/1.2f));for(int k=0;k<m;k++){P2 p=a+(b-a)*(k/(f)m),q=a+(b-a)*((k+1)/(f)m);{P2 o=(p+q)*.5f;{/*iki yol arasında kalan iğne: asfaltla kapat*/f w=0;for(f z=.3f;z<2.1f;z+=.15f)if(asfaltta(o+dis*z)){w=z;break;}if(w>0&&!donelde(o,.15f)){quad({p.x-dis.x*.1f,.0985f,p.z-dis.z*.1f},{q.x-dis.x*.1f,.0985f,q.z-dis.z*.1f},{q.x+dis.x*(w+.1f),.0985f,q.z+dis.z*(w+.1f)},{p.x+dis.x*(w+.1f),.0985f,p.z+dis.z*(w+.1f)},UP,hx(0x5d5a63),ASFALT);IGNE.push_back(o);continue;}}if(donelde(o,.15f)||asfaltta(o+dis*.12f)||asfaltta(o+dis*.55f)||asfaltta(o+dis*1.05f)||asfaltta(q+dis*.35f)||asfaltta(p+dis*.35f))continue;}P2 p1=p+dis*.3f,q1=q+dis*.3f;f y=.15f;quad({p.x,y,p.z},{q.x,y,q.z},{q1.x,y,q1.z},{p1.x,y,p1.z},UP,KERB,LINE);quad({p.x,.07f,p.z},{q.x,.07f,q.z},{q.x,y,q.z},{p.x,y,p.z},V3{-dis.x,0,-dis.z},KERB*.74f,LINE);}}}
 for(auto&s:I){P2 u={cosf(s.aci*PI/180),sinf(s.aci*PI/180)};P2 c={s.x*M,s.y*M};
  if(s.tur=="zebra"){Kenar&e=E[s.k];P2 d;P2 m=kenarda(e,s.s0*M,d);P2 n=perp(d);f W=s.en*M-.8f,b=s.boy*M;int k=max(3,(int)roundf(W/1.05f));for(int i=0;i<k;i++){f v=-W/2+W*(i+.5f)/k;serit(m+n*v-d*(b/2),m+n*v+d*(b/2),W/k*.52f,YY,WHITE);}for(int z=-1;z<2;z+=2){P2 q=m+d*(z*(b/2+.9f));serit(q-n*(W/2),q+n*(W/2),.3f,YY,WHITE);}}
  if(s.tur=="yolver"&&s.k>=0){Kenar&e=E[s.k];P2 d;P2 m=kenarda(e,s.s0*M,d);P2 n=perp(d);f W=s.en*M*.5f-.4f;f y=dot(c-m,n)>0?1:-1;(void)y;for(f v=.3f;v<W*2;v+=.95f)serit(m+n*(v-W),m+n*(min(v+.55f,2*W)-W),.22f,YY,WHITE);}
  if((s.tur=="cift_sari"||s.tur=="tek_sari")&&s.k>=0){Kenar&e=E[s.k];for(f q=s.s0*M;q<s.s1*M-.05f;q+=3){f r=min(q+3,s.s1*M);P2 d,d2;P2 a=kenarda(e,q,d),b=kenarda(e,r,d2);for(int z=0;z<(s.tur=="cift_sari"?2:1);z++){f o=s.yan*(s.d*M-.28f*z);{bool ig=false;for(f x:{.7f,1.2f,1.7f,2.1f})if(asfaltta((a+b)*.5f+perp(d)*(s.yan*(yariEn(e.s)+x))))ig=true;if(ig)continue;}serit(a+perp(d)*o,b+perp(d2)*o,.1f,YY,YEL);}}}
  if(s.tur=="ada"){OBJ++;Fr F{c-u*(s.boy*M/2)-perp(u)*(s.en*M/2),u,perp(u)};box(F,0,s.boy*M,0,s.en*M,.05f,.22f,KERB,LINE,hx(0xb0a69a),KALDIRIM);}}
 // 4) sokak ağaçları, lambalar, park etmiş araçlar
 for(size_t i=0;i<E.size();i++){Kenar&e=E[i];f h=e.s==1?.4f:e.s==2?.3f:e.s==3?.2f:.1f;h*=M;f k=(e.s==1?.1f:e.s==4?.05f:.2f)*M;if(e.s==4)continue;f ag=R(.35f,.95f);int no=0;for(f s=e.t0+7;s<e.L-e.t1-6;s+=R(8.5f,11)){no++;if(kopruUstu(e,s,6))continue;P2 d;P2 p=kenarda(e,s,d);for(int y=-1;y<2;y+=2){P2 n=perp(d)*y;P2 q=p+n*(h+(k>2.4f?1.25f:.8f));if(suda(q)||donelde(p,2.5f))continue;if((no+(y>0))%4==0){koy(GR["lamba"][0],p+n*(h+.5f),n*-1,.92f,-1,-1);continue;}if(k<1.8f)continue;if(CH(ag*.55f)&&!binada(q,1.5f)&&!asfaltta(q))agac(q,7,true);}}
  if(e.s==2&&!BISIKLET.count(i)){for(int y=-1;y<2;y+=2){f yg=R(.6f,.97f);for(f s=e.t0+11;s<e.L-e.t1-11;s+=R(5.4f,6.4f)){if(kopruUstu(e,s,8)||(!CH(yg)&&HSH(i*13+(int)s,y+21)>=.42f))continue;bool k2=false;for(auto&z:kes[i])if(s>z.first-6&&s<z.second+6)k2=true;for(auto&z:I)if(z.k==(int)i&&z.yan==y&&(z.tur=="cift_sari")&&s>z.s0*M-2.5f&&s<z.s1*M+2.5f)k2=true;if(k2)continue;P2 d;P2 p=kenarda(e,s,d)+perp(d)*(y*(.3f*M-1.02f));{bool ag=false;int gX=floorf(p.x/GK),gY=floorf(p.z/GK);for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(P2 z:agz[{gX+a,gY+b}])if(len(z-p)<3.4f)ag=true;for(auto&z:I)if(z.tur=="ada"&&len(P2{z.x*M,z.y*M}-p)<z.boy*M/2+3.2f)ag=true;if(ag)continue;}/*soldan akış*/if(!donelde(p,7)){/*bir bölümü canlı: gelen araç park eder, park eden çıkar*/if(HSH(i*13+(int)s,y+21)<.42f)CEP.push_back({(int)i,y,s,p,d*(f)y,HSH(i*17+(int)s,y+5)<.62f});else araba(p,d*(f)y);}}}}}
 kaldirimEsya();
 // 6) parklar
 for(auto&p:PARK){P2 c={0,0};f ar=0;int n=p.size();for(int i=0;i<n;i++){P2 a=p[i],b=p[(i+1)%n];f k=a.x*b.z-b.x*a.z;ar+=k;c=c+(a+b)*k;}c=c*(1/(3*ar));ar=fabsf(ar/2);bool cs=ar>900&&icinde(p,c);f r0=cs?clampf(sqrtf(ar)*.11f,5,8):0;P2 ax;{f b=0;for(int i=0;i<n;i++){P2 z=p[(i+1)%n]-p[i];if(len(z)>b){b=len(z);ax=nrm(z);}}}
  OBJ++;cokUcgen(p,.045f,hx(0x7f8c5c),GRASS);V3 yol=hx(0xc9b694);
  auto yolda=[&](P2 q,f pay){P2 z=q-c;if(cs&&pay>.5f&&len(z)<r0+3.4f)return true;f a=dot(z,ax),b=dot(z,perp(ax));f k=sinirUzak(p,q);if(k>3.6f-pay&&k<5.4f+pay&&ar>600)return true;if(!cs)return false;return len(z)<r0+pay||fabsf(a*.8f+b*.6f)<1.05f+pay||fabsf(a*.8f-b*.6f)<1.05f+pay;};
  // çevre yolu
  if(ar>600)for(int i=0;i<n;i++){P2 a=p[i],b=p[(i+1)%n];f L=len(b-a);if(L<.3f)continue;P2 pr=nrm(a-p[(i+n-1)%n]),nx=nrm(p[(i+2)%n]-b),d=nrm(b-a);auto kos=[&](P2 q,P2 d0,P2 d1,f o){P2 n0=perp(d0),n1=perp(d1);P2 m=nrm(n0+n1);return q+m*(o/max(.4f,dot(m,n0)));};P2 a0=kos(a,pr,d,3.6f),a1=kos(a,pr,d,5.4f),b0=kos(b,d,nx,3.6f),b1=kos(b,d,nx,5.4f);if(dot(b0-a0,d)<0||dot(b1-a1,d)<0)continue;int m=max(1,(int)(L/6));for(int k=0;k<m;k++){f s=k/(f)m,t=(k+1)/(f)m;P2 e0=a0+(b0-a0)*s,e1=a0+(b0-a0)*t,g0=a1+(b1-a1)*s,g1=a1+(b1-a1)*t;quad({e0.x,.06f,e0.z},{e1.x,.06f,e1.z},{g1.x,.06f,g1.z},{g0.x,.06f,g0.z},UP,yol,PARKET);}}
  if(cs){for(int z=0;z<2;z++){P2 dd=ax*.6f+perp(ax)*(z?.8f:-.8f);dd=nrm(P2{ax.x*.6f+perp(ax).x*(z?.8f:-.8f),ax.z*.6f+perp(ax).z*(z?.8f:-.8f)});for(int y=-1;y<2;y+=2)for(f s=r0-.5f;s<150;s+=3){P2 q=c+dd*(y*(s+1.5f));if(!icinde(p,q)||sinirUzak(p,q)<1.f)break;serit(c+dd*(y*s),c+dd*(y*(s+3.02f)),2.1f,.068f,yol,PARKET);}}
   for(int i=0;i<32;i++){f a=i*2*PI/32,b=(i+1)*2*PI/32;tri({c.x,.075f,c.z},{c.x+cosf(a)*r0,.075f,c.z+sinf(a)*r0},{c.x+cosf(b)*r0,.075f,c.z+sinf(b)*r0},UP,yol,PARKET);}
   OBJ++;V3 o={c.x,0,c.z};V3 st=hx(0xcfc4b0);f q=r0*.42f;cyl(o,o+V3{0,.6f,0},q,q,28,st,PLAIN);cyl(o+V3{0,.6f,0},o+V3{0,.62f,0},q-.4f,q-.4f,28,hx(0x86a3aa),PLAIN);cyl(o+V3{0,.6f,0},o+V3{0,1.9f,0},.45f,.3f,10,st,PLAIN);cyl(o+V3{0,1.7f,0},o+V3{0,2.f,0},.5f,1.3f,14,st,PLAIN);
   for(int i=0;i<8;i++){f a=i*.785f+.39f;P2 dd={cosf(a),sinf(a)};if(fabsf(fabsf(dot(dd,ax))-.6f)<.14f)continue;Fr F{c+dd*(r0-1),perp(dd),dd};OBJ++;box(F,-.9f,.9f,-.25f,.25f,.42f,.52f,hx(0x8a5f3e),WOOD);box(F,-.9f,.9f,.22f,.3f,.52f,1,hx(0x8a5f3e),WOOD);box(F,-.8f,-.7f,-.2f,.2f,0,.42f,IRON);box(F,.7f,.8f,-.2f,.2f,0,.42f,IRON);}}
  // korkuluk
  if(ar>600)for(int i=0;i<n;i++){P2 a=p[i],b=p[(i+1)%n];f L=len(b-a);if(L<1)continue;P2 d=nrm(b-a),in=perp(d);Fr F{a+in*.35f,d,in};int m=max(1,(int)roundf(L/2.4f));f l=L/m;for(int k=0;k<m;k++){P2 o=F.p((k+.5f)*l,0);if(yolda(o,1.2f)||asfaltta(o)||suda(o))continue;for(f y:{.35f,1.0f})box(F,k*l,(k+1)*l,-.03f,.03f,y,y+.07f,IRON,LINE);for(int z=0;z<4;z++)box(F,(k+z*.25f)*l,(k+z*.25f)*l+.05f,-.03f,.03f,0,1.1f,IRON,LINE);}}
  // ağaçlar: sınır boyu sık, içeride seyrek
  for(int i=0;i<n;i++){P2 a=p[i],b=p[(i+1)%n];f L=len(b-a);if(L<2)continue;P2 d=nrm(b-a);for(f s=R(1,4);s<L;s+=R(5.5f,8.5f)){P2 q=a+d*s+perp(d)*R(1.6f,2.5f);if(icinde(p,q)&&!yolda(q,.7f)&&!asfaltta(q))agac(q,5,false);}}
  int say=ar/95;P2 mn={1e9,1e9},mx={-1e9,-1e9};for(P2 q:p){mn={min(mn.x,q.x),min(mn.z,q.z)};mx={max(mx.x,q.x),max(mx.z,q.z)};}for(int k=0;k<say;k++){P2 q={R(mn.x,mx.x),R(mn.z,mx.z)};if(icinde(p,q)&&sinirUzak(p,q)>6.5f&&!yolda(q,1.2f)&&!asfaltta(q)&&len(q-c)>r0+2.5f&&fb2(q.x*.04f,q.z*.04f,7)>.44f)agac(q,6,false);}}
 acikAlan();CV=T;T.clear();}
// ------------------------------------------------------------------ kır
struct Orman{int16_t s;f x,y,aci,olcek;};static vector<Orman> OR;
static void kirAgac(P2 p,f o,int k=-1){if(ozelde(p))return;Orman r;if(k<0)r.s=AG_KIR[RI(0,AG_KIR.size()-1)];else{static const char*C_[]={"mese","hus","kayin","elma","cam","ladin"};auto&v=AG_AD[C_[k%6]];r.s=v[RI(0,v.size()-1)];}r.x=p.x/M;r.y=p.z/M;r.aci=R(0,360);r.olcek=o;OR.push_back(r);}
static vector<Poly> KP;/*kır yolu ve nehir (önizleme)*/static vector<int> KPt;
static void kirBol(V3 a,V3 b,V3 c,V3 col,Mat m,P2 ua,P2 ub,P2 uc){tri(a,b,c,UP,col,m,ua,ub,uc);}
#include "buyuk.h"
// uzaktaki yerleşimler: var olan kır yolunun üstünde, yan sokaklı küme küme köy ve kasabalar
template<class AT>static void yerlesimler(AT&at,int X0,int Y0,int gx,int gy,f H){
 auto bos=[&](P2 q){int X=lrintf((q.x-X0)/H),Y=lrintf((q.z-Y0)/H);return X>1&&Y>1&&X<gx-2&&Y<gy-2&&at(X,Y)>0;};
 auto isaret=[&](P2 on,P2 e,P2 n,f w,f d,f pay){for(f v=-pay;v<=d+pay;v+=3)for(f u=-w/2-pay;u<=w/2+pay;u+=3){P2 q=on+e*u+n*v;int X=lrintf((q.x-X0)/H),Y=lrintf((q.z-Y0)/H);if(X>=0&&Y>=0&&X<gx&&Y<gy)at(X,Y)=0;}};
 auto rect=[&](P2 on,P2 e,P2 n,f w,f d){for(f v=.5f;v<=d+.1f;v+=min(3.f,d/3))for(f u=-w/2;u<=w/2+.1f;u+=min(3.f,w/3))if(!bos(on+e*u+n*v))return false;return true;};
 struct Sok{Poly p;f y;/*yarı genişlik*/bool ana;};vector<P2> mr;for(auto&k:KE)if(k.tur==2)mr.push_back(k.p);
 struct Aday{int k;f s;};int kur=0,ev=0;for(int t=0;t<6000&&kur<24;t++){int ki=RI(0,KY.size()-1);if(halkaMi(ki))continue;Poly&yol=KY[ki].p;vector<f> ac={0};for(size_t j=1;j<yol.size();j++)ac.push_back(ac.back()+len(yol[j]-yol[j-1]));f s=R(0,ac.back());auto nok=[&](f s,P2&d){int j=1;while(j+1<(int)ac.size()&&ac[j]<s)j++;d=nrm(yol[j]-yol[j-1]);return yol[j-1]+d*(s-ac[j-1]);};P2 d;P2 c=nok(s,d);{bool rampa=false;for(auto&u:UG)if(len(u.c-c)<210)rampa=true;if(rampa)continue;}if(c.x<X0+110||c.z<Y0+110||c.x>X0+232*14-110||c.z>Y0+222*14-110)continue;
  f ya=1e9;for(P2 q:mr)ya=min(ya,len(q-c));if(ya<300)continue;f sh=1e9;for(auto&a:A)sh=min(sh,len(a.on()-c));if(sh<190)continue;mr.push_back(c);kur++;
  int boy=kur<=5?2:CH(.55f)?1:0;f yari=(KY[ki].s==1?.62f:KY[ki].s==2?.48f:.34f)*M/2;for(auto&b:BOL)if(len(b.first-c)<120)yari=max(yari,b.second);f L=boy==2?150:boy==1?95:55;vector<Sok> so;{Poly m;for(f q=max(0.f,s-L);q<=min(ac.back(),s+L);q+=8){P2 z;m.push_back(nok(q,z));}if(m.size()<3)continue;so.push_back({m,yari,true});}
  // yan sokaklar
  int ys=boy==2?RI(6,8):boy==1?RI(3,4):RI(1,2);f adim=2*L/(ys+1);for(int i=0;i<ys;i++){f q=s-L+adim*(i+1)+R(-8,8);if(q<8||q>ac.back()-8)continue;P2 z;P2 b=nok(q,z);int y=i%2?1:-1;if(boy==2&&CH(.5f))y=-y;for(int iki=0;iki<(boy==2&&CH(.6f)?2:1);iki++){P2 n=perp(z)*(f)(iki?-y:y);n=nrm(n+z*R(-.22f,.22f));f u=boy==2?R(90,165):boy==1?R(60,115):R(40,75);Poly m={b};P2 yn=n;f g=0,eg=R(-.012f,.012f);bool kes=false;while(g<u){yn=nrm(yn+perp(yn)*eg*8.f);P2 nx=m.back()+yn*8.f;if(g>10&&!(bos(nx)&&bos(nx+perp(yn)*9.f)&&bos(nx-perp(yn)*9.f))){kes=true;break;}m.push_back(nx);g+=8;}if(m.size()>4)so.push_back({m,2.7f,false});}}
  // arka sokak: iki yan sokağın ucunu bağlar
  if(boy==2)for(size_t i=1;i+1<so.size();i++)for(size_t j=i+1;j<so.size();j++){P2 a=so[i].p[so[i].p.size()*2/3],b=so[j].p[so[j].p.size()*2/3];f l=len(b-a);if(l<38||l>105||so[j].ana||CH(.45f))continue;Poly m;bool ok=true;int k=max(2,(int)(l/8));for(int z=0;z<=k;z++){P2 q=a+(b-a)*(z/(f)k);if(z>1&&z<k-1&&!bos(q))ok=false;m.push_back(q);}if(ok){so.push_back({m,2.5f,false});break;}}
  // yol yüzeyi
  OBJ++;for(auto&o:so){auto ser=[&](f w,f y,V3 c,Mat mt){for(size_t j=0;j+1<o.p.size();j++){auto N=[&](size_t k){return perp(nrm(o.p[min(o.p.size()-1,k+1)]-o.p[k?k-1:0]));};P2 a=N(j)*w,b=N(j+1)*w,p=o.p[j],q=o.p[j+1];quad({p.x+a.x,y,p.z+a.z},{q.x+b.x,y,q.z+b.z},{q.x-b.x,y,q.z-b.z},{p.x-a.x,y,p.z-a.z},UP,c,mt);}};
   if(boy)ser(o.y+1.7f,o.ana?.047f:.05f,hx(0xb0a69a),KALDIRIM);if(!o.ana)ser(o.y,o.y>2.6f?.066f:.064f,boy?hx(0x5d5a63):hx(0xb3a384),boy?ASFALT:PARKET);
   for(size_t j=0;j+1<o.p.size();j++){P2 e=nrm(o.p[j+1]-o.p[j]);isaret(o.p[j]+e*4.f-perp(e)*(o.y+.4f),e,perp(e),8,2*o.y+.8f,0);}}
  auto dene=[&](const string&g,int sb,Sok&o,f q,int y,f setb)->bool{auto&S=SB[sb];vector<f> a={0};for(size_t j=1;j<o.p.size();j++)a.push_back(a.back()+len(o.p[j]-o.p[j-1]));if(q<S.w/2-2||q>a.back()-S.w/2+4)return false;int j=1;while(j+1<(int)a.size()&&a[j]<q)j++;P2 e=nrm(o.p[j]-o.p[j-1]);P2 b=o.p[j-1]+e*(q-a[j-1]);P2 n=perp(e)*(f)y;P2 on=b+n*(o.y+setb);if(!rect(on+n*.8f,e,n,S.w,S.d))return false;koy(sb,on,n*-1,1,-1,-1);Y.back().tx=-1;isaret(on,e,n,S.w,S.d,.8f);return true;};
  auto yerBul=[&](const string&g,f setb,bool ana){for(int t=0;t<70;t++){auto&o=so[ana?0:RI(0,so.size()-1)];int sb=GR[g][RI(0,GR[g].size()-1)];f a=0;for(size_t j=1;j<o.p.size();j++)a+=len(o.p[j]-o.p[j-1]);if(dene(g,sb,o,o.ana?a/2+R(-1,1)*min(a/2,20.f+t*2):R(0,a),CH(.5f)?1:-1,setb))return true;}return false;};
  // önce ortak yapılar
  if(boy)yerBul("kilise",7,false);yerBul("pub",2.2f,true);if(boy||CH(.5f))yerBul("koydukkani",2.2f,true);if(boy==2){yerBul("petrol",2.2f,true);yerBul("okul",3,false);yerBul("supermarket",2.4f,false);}else if(boy==1&&CH(.5f))yerBul("petrol",2.4f,true);if(boy&&CH(.8f))yerBul("futbol",5,false);if(boy&&CH(.6f))yerBul("oyunparki",3,false);if(boy==2)yerBul("itfaiye",2.4f,false);
  // evler: kasabanın çekirdeğinde bitişik dükkân ve sıra ev, dışa doğru ikiz ve bahçeli
  for(auto&o:so){f a=0;for(size_t j=1;j<o.p.size();j++)a+=len(o.p[j]-o.p[j-1]);for(int y=-1;y<2;y+=2){f q=5;while(q<a-3){f uz=o.ana?fabsf(q-a/2):q+30;bool cek=boy==2&&uz<62;if(cek){string g=o.ana&&CH(.75f)?"carsi":"carsi";int sb=GR[g][RI(0,GR[g].size()-1)];f w=SB[sb].w;if(dene(g,sb,o,q+w/2,y,2.0f)){ev++;q+=w+.02f;continue;}q+=3;continue;}
     int sb=CH(.72f)?GR["ev"][boy?RI(0,8):RI(0,12)]:GR["ev"][RI(0,4)];f w=SB[sb].w,sr=R(3.6f,6.5f);if(dene("ev",sb,o,q+w/2,y,sr)){ev++;P2 on={Y.back().x*M,Y.back().y*M};f ac=Y.back().aci*PI/180;P2 yo={cosf(ac),sinf(ac)},V=yo*-1,U={V.z,-V.x};Fr F{on,U,V};OBJ++;f h=w/2+1.6f,dd=SB[sb].d;if(CH(.75f)){bool cali=CH(.6f);V3 fc=CH(.5f)?hx(0x8f6d4f):hx(0xd8cdb8),gg=GRN[RI(0,3)];auto cit=[&](f u0,f u1,f v0,f v1){if(cali)box(F,u0-.35f,u1+.35f,v0-.35f,v1+.35f,0,1.05f,gg,LEAF);else box(F,u0-.05f,u1+.05f,v0-.05f,v1+.05f,0,1.f,fc,WOOD);};cit(-h,-1,-sr+1.6f,-sr+1.6f);cit(1,h,-sr+1.6f,-sr+1.6f);cit(-h,-h,-sr+1.6f,dd+3);}
       quad(F.P(-.8f,-sr+.5f,.045f),F.P(.8f,-sr+.5f,.045f),F.P(.8f,0,.045f),F.P(-.8f,0,.045f),UP,hx(0xb9ab96),KALDIRIM);
       if(CH(.55f)){P2 t=F.p(R(-h,h),dd+R(4,7));if(bos(t))kirAgac(t,R(.6f,1.f));}if(CH(.3f)){P2 t=F.p(h+1.2f,-1);if(bos(t)&&boy){koy(arabaSec(),t+V*3.f,U,1,-1,-1);Y.back().tx=-1;}}
       q+=w+R(3.4f,boy==2?5.f:8.f);}else q+=4;}}}
  // meydan ağaçları
  for(int i=0;i<(boy+1)*9;i++){P2 q=c+P2{R(-L,L),R(-L,L)};if(bos(q)&&bos(q+P2{4,0})&&bos(q-P2{4,0}))kirAgac(q,R(.8f,1.3f));}
  // çevresi: tarla girmesin
  }
 fprintf(stderr,"uzak yerleşim: %d, ev %d\n",kur,ev);}
static void kir(){LOD=0;T.clear();const f H=4;const int X0=-44*14,Y0=-44*14;const int gx=232*14/4+1,gy=222*14/4+1;vector<f> d((size_t)gx*gy,1e4f);vector<char> tr((size_t)gx*gy,0);auto at=[&](int x,int y)->f&{return d[(size_t)y*gx+x];};
 auto dol=[&](const Poly&p,bool tarla){P2 mn={1e9,1e9},mx={-1e9,-1e9};for(P2 q:p){mn={min(mn.x,q.x),min(mn.z,q.z)};mx={max(mx.x,q.x),max(mx.z,q.z)};}for(int y=max(0,(int)((mn.z-Y0)/H));y<=min(gy-1,(int)((mx.z-Y0)/H)+1);y++)for(int x=max(0,(int)((mn.x-X0)/H));x<=min(gx-1,(int)((mx.x-X0)/H)+1);x++)if(icinde(p,{X0+x*H,Y0+y*H})){at(x,y)=0;if(tarla)tr[(size_t)y*gx+x]=1;}};
 auto daire=[&](P2 c,f r){int k=r/H+1,X=(c.x-X0)/H,Y=(c.z-Y0)/H;for(int y=-k;y<=k;y++)for(int x=-k;x<=k;x++)if(x*x+y*y<=r*r/H/H&&X+x>=0&&Y+y>=0&&X+x<gx&&Y+y<gy)at(X+x,Y+y)=0;};
 auto cizgi=[&](const Poly&p,f r,const vector<f>*g){for(size_t i=0;i+1<p.size();i++){P2 e=p[i+1]-p[i];f L=len(e);for(f s=0;s<=L;s+=H){f k=g?((*g)[i]*(1-s/L)+(*g)[i+1]*s/L)*.5f+3:r;daire(p[i]+e*(s/max(L,.01f)),k);}}};
 auto seritCok=[&](const Poly&p,const vector<f>&w,int tip){for(size_t i=0;i+1<p.size();i++){auto N=[&](size_t j){P2 e=nrm(p[min(p.size()-1,j+1)]-p[j?j-1:0]);return perp(e);};P2 a=N(i),b=N(i+1);KP.push_back({p[i]+a*(w[i]/2),p[i+1]+b*(w[i+1]/2),p[i+1]-b*(w[i+1]/2),p[i]-a*(w[i]/2)});KPt.push_back(tip);}};
 for(auto&c:C)dol(c.p,false);for(auto&p:OZP)dol(p,false);for(auto&p:SU)dol(p,false);for(auto&p:PARK)dol(p,false);for(auto&p:MEZAR)if(p.size()>2)dol(p,false);for(auto&a:A)daire(a.on(),16);for(auto&p:RAY)cizgi(p,9,nullptr);
 for(auto&k:KN){cizgi(k.p,0,&k.g);seritCok(k.p,k.g,WATER);}
 for(auto&k:KY){f w=(k.s==1?.62f:k.s==2?.48f:.34f)*M;cizgi(k.p,w/2+3,nullptr);seritCok(k.p,vector<f>(k.p.size(),w),k.s<3?ASFALT:PARKET);}
 auto suYakin=[&](P2 q,f pay){for(auto&k:KN)for(size_t i=0;i<k.p.size();i++)if(len(q-k.p[i])<k.g[i]*.5f+pay)return true;for(auto&p:SU)if(icinde(p,q))return true;return false;};
 havaYeri(at,X0,Y0,gx,gy,H);if(HV){Poly h;for(int i=0;i<4;i++)h.push_back(HVc+HVu*((i==0||i==3)?-HVa-12:HVa+12)+HVv*(i<2?-HVb-12:HVb+12));dol(h,false);OZP.push_back(h);}
 cevreYolu();bolunmusYol();for(size_t i=0;i<DN.size();i++)if(!DN[i].sehir){donelCiz(DN[i],i);daire(DN[i].c,DN[i].ro+4);}for(auto&b:BOL)daire(b.first,b.second+3);havaKur();if(HVY.size()==2)cizgi(HVY,9,nullptr);
 // çiftlik avluları
 for(P2 c:CF){if(suYakin(c,18)||havaIci(c,35))continue;OBJ++;int n=18;V3 col=hx(0xb09b7a);f fz=R(0,9);auto rr=[&](int i){f a=i*2*PI/n;return 21+5*n2(cosf(a)*1.5f+fz,sinf(a)*1.5f+fz,5);};for(int i=0;i<n;i++){f a=i*2*PI/n,b=(i+1)*2*PI/n;tri({c.x,.04f,c.z},{c.x+cosf(a)*rr(i),.04f,c.z+sinf(a)*rr(i)},{c.x+cosf(b)*rr((i+1)%n),.04f,c.z+sinf(b)*rr((i+1)%n)},UP,col,PARKET);}daire(c,26);
  if(CH(.6f)){P2 q=c+P2{R(-9,9),R(-9,9)};V3 o={q.x,0,q.z};OBJ++;cyl(o,o+V3{0,8.5f,0},1.9f,1.9f,14,hx(0xa9b0ae),PLAIN);cyl(o+V3{0,8.5f,0},o+V3{0,10,0},2.f,.2f,14,hx(0x8b9294),PLAIN);}}
 auto yapi=[&](const string&g,int k,P2 orta,f aci,f olc){auto&s=SB[GR[g][k%GR[g].size()]];f a=(aci+90)*PI/180;P2 yo={cosf(a),sinf(a)};koy(GR[g][k%GR[g].size()],orta+yo*(s.d*olc/2),yo,olc,-1,-1);Y.back().tx=-1;daire(orta,max(s.w,s.d)*olc*.6f+3);};
 for(auto&k:CY){if(suYakin(k.p,8)||havaIci(k.p,30))continue;if(k.tur==0)yapi("ev",RI(4,13),k.p,k.aci,1.05f);else if(k.tur==3)yapi("sundurma",RI(0,2),k.p,k.aci,1);else yapi("ahir",k.tur==1?RI(0,7):CH(.6f)?3+4*RI(0,1):RI(0,7),k.p,k.aci,k.tur==1?1.05f:.95f);}
 for(auto&k:KE){if(suYakin(k.p,7)||havaIci(k.p,25))continue;{bool b=false;for(auto&z:BOL)if(len(z.first-k.p)<z.second+5)b=true;if(b)continue;}if(k.tur==2)yapi("kilise",0,k.p,k.aci,.72f);else yapi("ev",k.tur?RI(0,5):RI(3,13),k.p,k.aci,k.tur?R(.86f,.96f):1);
  if(k.tur==2){for(int i=0;i<5;i++)kirAgac(k.p+P2{R(-17,17),R(-17,17)},R(.8f,1.1f));continue;}
  // bahçe: çit ve ağaç
  f a=(k.aci+90)*PI/180;P2 yo={cosf(a),sinf(a)},V=yo*-1,U={V.z,-V.x};Fr F{k.p-U*8.f+yo*8.5f,U,V};OBJ++;V3 fc=CH(.5f)?hx(0x8f6d4f):hx(0xd8cdb8);bool cali=CH(.55f);auto cit=[&](f u0,f u1,f v0,f v1){if(cali)box(F,u0-.4f,u1+.4f,v0-.4f,v1+.4f,0,1.15f,GRN[RI(0,3)],LEAF);else box(F,u0-.05f,u1+.05f,v0-.05f,v1+.05f,0,1.05f,fc,WOOD);};cit(0,6,0,0);cit(9.5f,16,0,0);cit(0,0,0,19);cit(16,16,0,19);cit(0,16,19,19);
  if(CH(.8f))kirAgac(F.p(CH(.5f)?2.5f:13.5f,R(15,17)),R(.7f,1));if(CH(.4f))kirAgac(F.p(R(3,13),17),R(.6f,.9f));daire(k.p,14);}
 yerlesimler(at,X0,Y0,gx,gy,H);
 // tarlalar: hepsi ekili değil; ekin, otlak, koru, meyve bahçesi, bağ, lavanta ve boş çayır karışık
 vector<Poly> KORU;
 for(auto&t:TR){OBJ++;P2 c={0,0};for(P2 q:t.p)c=c+q*(1.f/t.p.size());f a=t.aci*PI/180;P2 u={cosf(a),sinf(a)};int n=t.p.size();
  // yerleşime düşen tarla kalkar; yola, eve, suya taşan küçülür
  {int dl=0,tp=0;P2 mn={1e9,1e9},mx={-1e9,-1e9};for(P2 q:t.p){mn={min(mn.x,q.x),min(mn.z,q.z)};mx={max(mx.x,q.x),max(mx.z,q.z)};}for(f z=mn.z;z<mx.z;z+=8)for(f x=mn.x;x<mx.x;x+=8)if(icinde(t.p,{x,z})){int X=(x-X0)/H,Y=(z-Y0)/H;tp++;if(X<0||Y<0||X>=gx||Y>=gy||at(X,Y)<=0)dl++;}if(tp==0||dl>tp*.07f)continue;}
  Poly p=t.p;for(int i=0;i<n;i++){P2 y=nrm(c-p[i]);for(int k=0;k<14;k++){int X=(p[i].x-X0)/H,Y=(p[i].z-Y0)/H;if(X<0||Y<0||X>=gx||Y>=gy||at(X,Y)>0)break;p[i]=p[i]+y*3.f;}}f ar=fabsf(alan(p));if(ar<260)continue;P2 ic=perp(u);
  f yore=fb2(c.x*.0021f,c.z*.0021f,91);f z=R();int k=yore<.44f?(z<.24f?0:z<.42f?1:z<.62f?2:z<.68f?3:z<.70f?4:z<.72f?5:6):yore<.55f?(z<.46f?0:z<.62f?1:z<.74f?2:z<.80f?3:z<.84f?4:z<.88f?5:6):(z<.62f?0:z<.76f?1:z<.82f?2:z<.86f?3:z<.90f?4:z<.93f?5:6);
  if(k==6){if(CH(.4f))for(int i=0;i<3;i++){P2 q=c+u*R(-20,20)+ic*R(-20,20);if(icinde(p,q))kirAgac(q,R(.9f,1.4f));}continue;}
  if(k==2){KORU.push_back(p);dol(p,true);continue;}
  auto boya=[&](const Poly&pp,f y,V3 col,Mat m){size_t t0=T.size();cokUcgen(pp,y,col,m);if(m==TARLA)for(size_t k=t0;k<T.size();k++)for(int j=0;j<3;j++){P2 q=P2{T[k].p[j].x,T[k].p[j].z}-c;T[k].uv[j][0]=dot(q,ic);T[k].uv[j][1]=dot(q,u);}
   if(y>.3f)for(size_t i=0;i<pp.size();i++){P2 q=pp[i],r=pp[(i+1)%pp.size()];if(len(r-q)<.05f)continue;P2 o=perp(nrm(r-q))*-1;quad({q.x,0,q.z},{r.x,0,r.z},{r.x,y,r.z},{q.x,y,q.z},V3{o.x,0,o.z},col*.82f,PLAIN);}};
  // ekin türleri: renk ve boy
  struct Ek{V3 c;f y;};static const Ek EK[]={{hx(0xcbb06c),.75f},{hx(0xd6c48c),.65f},{hx(0xb99a58),.7f},{hx(0x8a6f55),.05f},{hx(0x9c7a5c),.05f},{hx(0x7c6a58),.05f},{hx(0x7b8f4f),.05f},{hx(0x93a55c),.05f},{hx(0x5f7a48),1.7f},{hx(0xc9b650),.8f},{hx(0xc0a878),.05f},{hx(0x7d9678),.05f},{hx(0xa9a65e),.05f},{hx(0x8c8fa0),.45f},{hx(0xb08a62),.05f},{hx(0x6f8650),.05f}};
  auto ekin=[&](){f z=R();return z<.10f?9:RI(0,15);};auto tint=[&](V3 c){return c*R(.95f,1.05f);};
  bool cit=true;int ek=-1;
  if(k==1){static const V3 OT[]={hx(0x8a9560),hx(0x7f8c5c),hx(0x99a068),hx(0x748555),hx(0xa09c66)};boya(p,.05f,OT[RI(0,4)],GRASS);if(CH(.35f))for(int i=0;i<RI(1,4);i++){P2 q=c+u*R(-30,30)+ic*R(-30,30);if(icinde(p,q)&&sinirUzak(p,q)>5)kirAgac(q,R(1.f,1.5f));}}
  else if(k==0){bool bol=ar>1500&&CH(.42f);if(!bol){ek=ekin();boya(p,EK[ek].y,tint(EK[ek].c),TARLA);}
   else{f mn=1e9,mx=-1e9;for(P2 q:p){f d=dot(q-c,ic);mn=min(mn,d);mx=max(mx,d);}f s=mn;int son=-1;while(s<mx-1){f e=min(mx,s+R(9,30));if(mx-e<7)e=mx;Poly o=p;for(int y=0;y<2;y++){Poly g;P2 nn=y?ic*-1:ic;f lim=y?-e:s;for(size_t i=0;i<o.size();i++){P2 A0=o[i],B0=o[(i+1)%o.size()];f da=dot(A0-c,nn)-lim,db=dot(B0-c,nn)-lim;if(da>=0)g.push_back(A0);if((da>=0)!=(db>=0))g.push_back(A0+(B0-A0)*(da/(da-db)));}o=g;}int q=ekin();for(int z=0;z<4&&q==son;z++)q=ekin();son=q;OBJ++;if(o.size()>2&&fabsf(alan(o))>8)boya(o,min(EK[q].y,.8f),tint(EK[q].c),TARLA);s=e;}}}
  else if(k==5){OBJ++;boya(p,.05f,hx(0x97a066),GRASS);V3 lv=CH(.7f)?hx(0x8b78a6):hx(0xa57f9c);f mn=-90;for(f v=mn;v<90;v+=2.6f)for(f s=-90;s<90;s+=14){P2 q=c+ic*v+u*s,r=c+ic*v+u*(s+13.4f);if(!icinde(p,q)||!icinde(p,r)||sinirUzak(p,q)<2.4f||sinirUzak(p,r)<2.4f)continue;Fr F{q,u,ic};frus(F,0,13.4f,-.75f,.75f,0,.2f,13.2f,-.4f,.4f,.62f,lv,LEAF,lv*1.05f,LEAF);}}
  else if(k==4){OBJ++;boya(p,.05f,hx(0xa79a6a),GRASS);for(f v=-90;v<90;v+=3.6f)for(f s=-90;s<90;s+=16){P2 q=c+ic*v+u*s,r=c+ic*v+u*(s+15.2f);if(!icinde(p,q)||!icinde(p,r)||sinirUzak(p,q)<2.6f||sinirUzak(p,r)<2.6f)continue;Fr F{q,u,ic};frus(F,0,15.2f,-.42f,.42f,.25f,.1f,15.1f,-.32f,.32f,1.35f,GRN[RI(0,3)],LEAF,GRN[2],LEAF);}}
  else if(k==3){boya(p,.05f,hx(0x8f9b62),GRASS);f yy=CH(.5f)?1.f:0;for(f v=-90;v<90;v+=6.4f)for(f s=-90;s<90;s+=6.0f){P2 q=c+ic*v+u*s;if(icinde(p,q)&&sinirUzak(p,q)>3.4f&&!CH(.05f))kirAgac(q,R(.44f,.56f),yy?3:RI(0,3));}}
  // çit: çalı duvarı, aralıklarla ağaç; ahşap çit; taş duvar; bazen hiç
  f cz=R();for(int i=0;i<n;i++){P2 q=p[i],r=p[(i+1)%n];f L=len(r-q);if(L<6)continue;P2 e=(r-q)*(1/L),o=perp(e)*-1;f z=cz<.18f?1:R();Fr F{q+o*1.4f,e,o};V3 g=GRN[RI(0,3)]*R(.92f,1.02f);if(z<.56f){f s=0;while(s<L-1){f l=min(L-s,R(8,17));if(!CH(.1f)){f hh=R(1.f,2.1f),w=R(.5f,.95f);OBJ++;frus(F,s,s+l,-w,w,0,s+.25f,s+l-.25f,-w*.6f,w*.6f,hh,g*R(.95f,1.05f),LEAF,g*1.03f,LEAF);}s+=l;}}
   else if(z<.68f){for(f y0:{.45f,.95f})box(F,0,L,-.04f,.04f,y0,y0+.12f,hx(0x8f6d4f),WOOD);for(f s=0;s<L;s+=4.5f)box(F,s,s+.14f,-.07f,.07f,0,1.2f,hx(0x8f6d4f),WOOD);}
   else if(z<.78f)box(F,0,L,-.25f,.25f,0,1.f,hx(0xb0a58f),STONE,hx(0xc4baa6),LINE);
   if(z<.8f)for(f s=R(4,26);s<L-3;s+=R(13,52))kirAgac(F.p(s,R(-.3f,.6f)),R(.75f,1.25f));}
  if((ek==10||ek==2)&&CH(.8f)){int k=min(22,(int)(ar/380));f y=EK[ek].y;for(int i=0;i<k;i++){P2 q=c+u*R(-60,60)+ic*(roundf(R(-5,5))*11);if(!icinde(p,q)||sinirUzak(p,q)<4)continue;V3 b={q.x,y+.7f,q.z},h={u.x*.65f,0,u.z*.65f};OBJ++;cyl(b-h,b+h,.75f,.75f,10,hx(0xd0b272),STUCCO);}}
  if(ek>=3&&ek<=5&&ar<5200&&CH(.10f)){for(f v=-40;v<40;v+=8.5f){P2 q=c+ic*v;f l=0;while(l<34&&icinde(p,q+u*(l+5))&&icinde(p,q-u*(l+5)))l+=2;if(l<8||sinirUzak(p,q)<4)continue;Fr F{q-u*l,u,ic};OBJ++;const int S=6;for(int i=0;i<S;i++){f a0=PI*i/S,a1=PI*(i+1)/S;auto Q=[&](f uu,f an){return F.P(uu,-cosf(an)*3,sinf(an)*2.9f);};f am=(a0+a1)/2;quad(Q(0,a0),Q(2*l,a0),Q(2*l,a1),Q(0,a1),F.v3()*-cosf(am)+UP*sinf(am),hx(0xdfe0d8),STUCCO);for(int e=0;e<2;e++)tri(F.P(e*2*l,0,0),Q(e*2*l,a0),Q(e*2*l,a1),F.u3()*(e?1:-1),hx(0xcfd0c8),STUCCO);}}}
  dol(p,true);}
 auto uzaklik=[&](){for(int k=0;k<2;k++){for(int y=1;y<gy;y++)for(int x=1;x<gx-1;x++)at(x,y)=min({at(x,y),at(x-1,y)+H,at(x,y-1)+H,at(x-1,y-1)+H*1.414f,at(x+1,y-1)+H*1.414f});for(int y=gy-2;y>=0;y--)for(int x=gx-2;x>0;x--)at(x,y)=min({at(x,y),at(x+1,y)+H,at(x,y+1)+H,at(x+1,y+1)+H*1.414f,at(x-1,y+1)+H*1.414f});}};uzaklik();
 // tek yapılar: gölet, değirmen, rüzgâr türbini, güneş tarlası, kamp yeri
 {vector<P2> kon;auto dik=[&](const char*g,f r,int say,f ara,f o0,f o1,int kume){for(int i=0;i<say;i++)for(int t=0;t<4000;t++){P2 q={R(X0+60,X0+232*14-60),R(Y0+60,Y0+222*14-60)};int X=(q.x-X0)/H,Yy=(q.z-Y0)/H;if(at(X,Yy)<r)continue;bool ok=true;for(P2 z:kon)if(len(z-q)<ara)ok=false;if(!ok)continue;kon.push_back(q);f an=R(0,2*PI);for(int c=0;c<kume;c++){P2 qq=q+P2{cosf(an),sinf(an)}*(f)(c*62.f)+P2{R(-12,12),R(-12,12)};int XX=(qq.x-X0)/H,YY=(qq.z-Y0)/H;if(c&&(XX<2||YY<2||XX>=gx-2||YY>=gy-2||at(XX,YY)<8))continue;f o=R(o0,o1);int s=GR[g][RI(0,GR[g].size()-1)];P2 yo=g==string("turbin")?P2{-.8f,-.6f}:P2{cosf(an),sinf(an)};koy(s,qq+yo*(SB[s].d*o/2),yo,o,-1,-1);Y.back().tx=-1;daire(qq,max(SB[s].w,SB[s].d)*o*.55f+3);}break;}};
  dik("golet",30,9,260,1.f,1.7f,1);uzaklik();dik("gunestarlasi",38,4,400,1,1.15f,1);uzaklik();dik("kamp",30,4,400,1,1,1);uzaklik();dik("degirmen",14,4,420,1,1.1f,1);uzaklik();dik("turbin",12,4,500,1,1.15f,5);uzaklik();}
 for(auto&p:KORU){P2 mn={1e9,1e9},mx={-1e9,-1e9};for(P2 q:p){mn={min(mn.x,q.x),min(mn.z,q.z)};mx={max(mx.x,q.x),max(mx.z,q.z)};}f ar=fabsf(alan(p));vector<P2> v;int cin=CH(.25f)?RI(0,5):-1;for(int k=0;k<ar/9&&v.size()<90;k++){P2 q={R(mn.x,mx.x),R(mn.z,mx.z)};if(!icinde(p,q)||sinirUzak(p,q)<1.5f)continue;bool ok=true;for(P2 z:v)if(len(z-q)<5.4f)ok=false;if(ok){v.push_back(q);kirAgac(q,R(.85f,1.35f),cin);}}}
 // korular ve tek ağaçlar
 map<pair<int,int>,vector<P2>> kg;auto bos=[&](P2 p,f r){int a=floorf(p.x/20),b=floorf(p.z/20);for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(P2 q:kg[{a+i,b+j}])if(len(p-q)<r)return false;kg[{a,b}].push_back(p);return true;};
 int koru=0;for(int k=0;k<420000;k++){P2 q={R(X0+8,X0+232*14-12),R(Y0+8,Y0+222*14-12)};int X=(q.x-X0)/H,Y=(q.z-Y0)/H;f f0=at(X,Y);if(f0<4.5f)continue;f n=fb2(q.x*.0075f,q.z*.0075f,63);{f ke=min({q.x-X0,q.z-Y0,X0+232*14-q.x,Y0+222*14-q.z});n+=.10f*max(0.f,1-ke/260);}/*dünyanın kenarı ormanla kapanır*/if(n>.555f){if(koru<13500&&bos(q,5.3f)){kirAgac(q,R(.85f,1.35f));koru++;}}else if(CH(.012f)&&bos(q,14))kirAgac(q,R(.8f,1.25f));}
 // nehir kıyısı: ağaç ve çalı
 for(auto&k:KN){for(size_t i=1;i+1<k.p.size();i++){P2 e=nrm(k.p[i+1]-k.p[i-1]),o=perp(e);for(int s=-1;s<2;s+=2)if(CH(.33f)){P2 q=k.p[i]+o*(s*(k.g[i]*.5f+R(6,11)));int X=(q.x-X0)/H,Y=(q.z-Y0)/H;if(X<0||Y<0||X>=gx||Y>=gy||q.x>-10&&q.x<144*M&&q.z>-10&&q.z<134*M&&false)continue;bool yk=false;for(auto&r:KY)for(size_t j=0;j+1<r.p.size();j++){P2 z=r.p[j+1]-r.p[j];f t=clampf(dot(q-r.p[j],z)/dot(z,z),0,1);if(len(q-r.p[j]-z*t)<8)yk=true;}if(!yk&&bos(q,6))kirAgac(q,R(.8f,1.2f));}}}
 // yol kenarı ağaçları
 for(auto&r:KY)for(size_t j=0;j+1<r.p.size();j++){P2 z=r.p[j+1]-r.p[j];f L=len(z);P2 e=z*(1/L);for(f s=R(5,30);s<L;s+=R(16,40)){P2 q=r.p[j]+e*s+perp(e)*((CH(.5f)?1:-1)*R(7.5f,10));int X=(q.x-X0)/H,Y=(q.z-Y0)/H;if(X<1||Y<1||X>=gx-1||Y>=gy-1||tr[(size_t)Y*gx+X]||suYakin(q,4))continue;if(q.x>0&&q.x<144*M&&q.z>0&&q.z<134*M&&asfaltta(q))continue;if(binada(q,3))continue;{bool b=false;for(auto&z:BOL)if(fabsf(z.first.x-q.x)<14&&len(z.first-q)<z.second+2)b=true;if(b||havaIci(q,5))continue;}if(bos(q,7))kirAgac(q,R(.8f,1.2f));}}
 // mezarlık: çim, yol, duvar boyu ağaç
 for(auto&p0:MEZAR){Poly p=p0;while(p.size()>2&&len(p[0]-p.back())<.02f)p.pop_back();if(p.size()<3)continue;if(alan(p)<0)reverse(p.begin(),p.end());OBJ++;cokUcgen(p,.03f,hx(0x76845a),GRASS);int n=p.size();for(int i=0;i<n;i++){P2 a=p[i],b=p[(i+1)%n];f L=len(b-a);if(L<3)continue;P2 e=nrm(b-a);for(f s=R(2,6);s<L;s+=R(8,14))kirAgac(a+e*s+perp(e)*2.4f,R(.8f,1.1f));}}
 CV.insert(CV.end(),T.begin(),T.end());fprintf(stderr,"kır: çevre üçgen %zu, ağaç %zu (koru %d)\n",T.size(),OR.size(),koru);T.clear();}
#include "arazi.h"
// ------------------------------------------------------------------ yazma
static const f OL=200;// 5 mm
struct Yaz{FILE*g;template<class X>void v(X x){fwrite(&x,sizeof x,1,g);}};
static int malz(const Tri&t){if(t.m==LEAF)return 5;if(t.m==LAMBA)return 6;if(t.m==EMIT)return 4;if(t.m==GLASS)return 1+(t.o*7+(int)(t.p[0].y/3)*3+(int)floorf(t.p[0].x/2.2f))%3;return 0;}
static void meshYaz(Yaz&w,const vector<Tri>&t,V3 mrk){
 struct K{int16_t p[3];int8_t n[3];uint8_t c[3];int16_t u[2];uint8_t m,s;bool operator==(const K&o)const{return!memcmp(this,&o,sizeof(K));}};struct H{size_t operator()(const K&k)const{const uint8_t*b=(const uint8_t*)&k;size_t h=1469598103934665603ull;for(size_t i=0;i<sizeof(K);i++)h=(h^b[i])*1099511628211ull;return h;}};
 unordered_map<K,int,H> mp;vector<K> v;vector<vector<int>> ix(7);
 for(auto&t0:t){Tri q=t0;V3 fn=cross(q.p[1]-q.p[0],q.p[2]-q.p[0]);if(dot(fn,fn)<1e-10f)continue;V3 an=q.n[0]+q.n[1]+q.n[2];int o[3]={0,1,2};if(dot(fn,an)<0)swap(o[1],o[2]);int m=malz(q);
  for(int k=0;k<3;k++){int j=o[k];K z;memset(&z,0,sizeof z);V3 p=(q.p[j]-mrk)*OL;z.p[0]=lrintf(clampf(p.x,-32000,32000));z.p[1]=lrintf(clampf(p.y,-32000,32000));z.p[2]=lrintf(clampf(p.z,-32000,32000));V3 n=norm(q.n[j]);z.n[0]=lrintf(n.x*127);z.n[1]=lrintf(n.y*127);z.n[2]=lrintf(n.z*127);V3 c=q.c;z.c[0]=clampf(c.x*255+.5f,0,255);z.c[1]=clampf(c.y*255+.5f,0,255);z.c[2]=clampf(c.z*255+.5f,0,255);
   auto uvk=[&](f u){return(int16_t)lrintf(clampf(fmodf(u,300.f)*100,-32000,32000));};if(q.m!=PLAIN&&q.m!=LINE&&q.m!=LEAF&&q.m!=GLASS&&q.m!=EMIT&&q.m!=LAMBA&&q.m!=KALDIRIM&&q.m!=ASFALT&&q.m!=GRASS&&q.m!=PARKET&&q.m!=WATER){z.u[0]=uvk(q.uv[j][0]);z.u[1]=uvk(q.uv[j][1]);}z.m=q.m;z.s=q.m==PLAIN||q.m==LINE?0:q.o%251;auto it=mp.emplace(z,(int)v.size());if(it.second)v.push_back(z);ix[m].push_back(it.first->second);}}
 // sıkışsın diye her dizi bir öncekinden farkıyla ve bayt düzlemleri halinde (önce bütün alt baytlar)
 size_t n=v.size();w.v((int32_t)n);auto d16=[&](auto al){vector<uint8_t> a(n),b(n);int16_t s=0;for(size_t i=0;i<n;i++){int16_t x=al(v[i]);int16_t d=(int16_t)(x-s);s=x;uint16_t z=(uint16_t)((d<<1)^(d>>15));a[i]=z&255;b[i]=z>>8;}fwrite(a.data(),1,n,w.g);fwrite(b.data(),1,n,w.g);};auto d8=[&](auto al){uint8_t s=0;vector<uint8_t> a(n);for(size_t i=0;i<n;i++){uint8_t x=al(v[i]);a[i]=x-s;s=x;}fwrite(a.data(),1,n,w.g);};
 for(int k=0;k<3;k++)d16([&](const K&z){return z.p[k];});for(int k=0;k<3;k++)d8([&](const K&z){return(uint8_t)z.n[k];});for(int k=0;k<3;k++)d8([&](const K&z){return z.c[k];});for(int k=0;k<2;k++)d16([&](const K&z){return z.u[k];});d8([&](const K&z){return z.m;});d8([&](const K&z){return z.s;});
 for(int m=0;m<7;m++){size_t c=ix[m].size();w.v((int32_t)c);vector<uint8_t> pl[4];for(auto&p:pl)p.resize(c);int son=0;for(size_t i=0;i<c;i++){int d=ix[m][i]-son;son=ix[m][i];uint32_t z=((uint32_t)d<<1)^(uint32_t)(d>>31);for(int b=0;b<4;b++)pl[b][i]=z>>(8*b);}for(auto&p:pl)fwrite(p.data(),1,c,w.g);}}
static void metin(Yaz&w,const string&s){w.v((uint8_t)s.size());fwrite(s.data(),1,s.size(),w.g);}
#include "kopru.h"
#include "trafik.h"
static void yaz(const char*yol){Yaz w{fopen(yol,"wb")};fwrite("HDS3",1,4,w.g);w.v((int32_t)A.size());w.v((int32_t)SB.size());Yaz w0{fopen((string(yol)+".yakin").c_str(),"wb")};fwrite("HDY3",1,4,w0.g);/*yakın modeller ayrı dosyada*/for(auto&s:SB){metin(w,s.ad);w.v(s.w);w.v(s.d);w.v(s.h);
  for(int l=0;l<3;l++){auto t=s.lod[l];/*Unity: ön yüz +Z, yukarı +Y (x,z) → (−x,−z)*/for(auto&q:t)for(int k=0;k<3;k++){q.p[k].x*=-1;q.p[k].z*=-1;q.n[k].x*=-1;q.n[k].z*=-1;}meshYaz(l?w:w0,t,{0,0,0});}}fclose(w0.g);
 w.v((int32_t)Y.size());for(auto&y:Y){w.v((int16_t)y.s);w.v(y.x);w.v(y.y);w.v(y.aci);w.v(y.olcek);w.v((int16_t)y.tx);w.v((int16_t)y.ty);w.v((int16_t)y.a0);w.v((int16_t)y.a1);w.v((int16_t)lrintf(clampf(y.dz*100,-3000,3000)));}
 w.v((int32_t)OR.size());for(auto&o:OR){w.v(o.s);w.v(o.x);w.v(o.y);w.v(o.aci);w.v(o.olcek);} // arazi ızgarası: başlangıç, adım (kare), boy; santimetre, satırda bir öncekinden fark
 w.v(YX0/M);w.v(YZ0/M);w.v(YA/M);w.v((int32_t)YNX);w.v((int32_t)YNZ);{size_t N=YG.size();vector<uint8_t> a(N),b(N);for(size_t i=0;i<N;i++){int x=lrintf(YG[i]*100),s=i%YNX?lrintf(YG[i-1]*100):0;int16_t d=x-s;uint16_t z=(uint16_t)((d<<1)^(d>>15));a[i]=z&255;b[i]=z>>8;}fwrite(a.data(),1,N,w.g);fwrite(b.data(),1,N,w.g);}{/*dönel kavşaklar: trafik adanın çevresinden döner*/int n=0;for(auto&d:DN)n+=d.sehir;w.v((int32_t)n);for(auto&d:DN)if(d.sehir){w.v(d.c.x/M);w.v(d.c.z/M);w.v(d.ri/M);w.v(d.ro/M);}}nehirYaz(w);trafikYaz(w);fclose(w.g);
 // sabit çevre ayrı dosyada
 string y2=string(yol)+".cevre";w.g=fopen(y2.c_str(),"wb");fwrite("HDC3",1,4,w.g);const f PB=8*M;map<pair<int,int>,vector<Tri>> pr;for(auto&t:CV){V3 c=(t.p[0]+t.p[1]+t.p[2])*(1/3.f);pr[{(int)floorf(c.x/PB),(int)floorf(c.z/PB)}].push_back(t);}w.v((int32_t)pr.size());for(auto&k:pr){f x=(k.first.first+.5f)*PB,z=(k.first.second+.5f)*PB;w.v(x/M);w.v(z/M);meshYaz(w,k.second,{x,0,z});}fclose(w.g);}
// ------------------------------------------------------------------ önizleme
void renderAll(const char*);
static void onizle(const char*yol){f tx=atof(getenv("TX")),tz=atof(getenv("TZ"));f r=getenv("RR")?atof(getenv("RR")):260;int zl=getenv("ZL")?atoi(getenv("ZL")):0;T.clear();OBJ=100000;
 for(auto&t:CV){P2 c={t.p[0].x-tx,t.p[0].z-tz};if(len(c)<r){Tri q=t;for(auto&p:q.p)p.y+=YUK({p.x,p.z});T.push_back(q);}}size_t tb=T.size();
 auto kat=[&](Poly p,f y,V3 c,Mat m){OBJ++;if(len(p[0]-P2{tx,tz})<r+120)cokUcgen(p,y,c,m);};for(auto&c:C)kat(c.p,c.t==0?.042f:c.t==1?.048f:c.t==2?.084f:c.t==3?.081f:.09f,c.t<2?hx(0xb0a69a):c.t==3?hx(0x8f8576):hx(0x5d5a63),c.t<2?KALDIRIM:c.t==3?PAVE:ASFALT);
 for(auto&s:SU)cokUcgen(s,-SUD,hx(0x5f8086),WATER);
 for(int i=-60;i<60;i++)for(int j=-60;j<60;j++){f x=tx+i*30,z=tz+j*30;f ni=nehirIc({x+15,z+15});if(ni>24)continue;int kk=ni>-24?20:1;f a=30.f/kk;for(int p=0;p<kk;p++)for(int r=0;r<kk;r++){f x1=x+p*a,z1=z+r*a;if(kk>1&&nehirIc({x1+a/2,z1+a/2})>.2f)continue;quad({x1,-.02f,z1},{x1+a,-.02f,z1},{x1+a,-.02f,z1+a},{x1,-.02f,z1+a},UP,hx(0x7f8c5c),GRASS);}}
 for(size_t i=0;i<KP.size();i++)kat(KP[i],KPt[i]==WATER?-SUD:.07f,KPt[i]==WATER?hx(0x5f8086):KPt[i]==ASFALT?hx(0x5d5a63):hx(0xb3a384),(Mat)KPt[i]);
 {vector<Tri> z(T.begin()+tb,T.end());T.resize(tb);araziBol(z);for(auto&t:z){for(auto&p:t.p)p.y+=YUK({p.x,p.z});T.push_back(t);}}
 auto Y2=Y;for(auto&o:OR){Yer y;y.s=o.s;y.x=o.x;y.y=o.y;y.aci=o.aci;y.olcek=o.olcek;Y2.push_back(y);}
 int say=0;for(auto&y:Y2){P2 o={y.x*M,y.y*M};if(len(o-P2{tx,tz})>r)continue;say++;P2 yo={cosf(y.aci*PI/180),sinf(y.aci*PI/180)},V=yo*-1,U={V.z,-V.x};OBJ+=40;f yh=YUK(o)+y.dz;for(auto t:SB[y.s].lod[zl]){for(int k=0;k<3;k++){V3 p=t.p[k]*y.olcek;P2 q=o+U*p.x+V*p.z;t.p[k]={q.x,p.y+yh,q.z};V3 n=t.n[k];P2 m=U*n.x+V*n.z;t.n[k]={m.x,n.y,m.z};}t.o+=OBJ;T.push_back(t);}}
 for(auto&t:T)for(auto&p:t.p){p.x-=tx;p.z-=tz;}fprintf(stderr,"önizleme: %d nesne, %zu üçgen\n",say,T.size());unsetenv("TX");unsetenv("TZ");renderAll(yol);}
// Geniş yolların ve kır adalarının asfaltında kalan ağaçları siler (yol sonradan genişledi).
static bool genisAsfalt(P2 q){for(auto&d:DN)if(!d.sehir){f r=len(q-d.c);if(r>d.ri-1&&r<d.ro+1.5f)return true;}for(auto&b:BOL)if(fabsf(b.first.x-q.x)<b.second&&len(b.first-q)<b.second){bool ada=false;for(auto&d:DN)if(!d.sehir&&len(q-d.c)<d.ri)ada=true;if(!ada)return true;}return false;}
static void yolTemizle(int nb){size_t a=Y.size(),b=OR.size();Y.erase(remove_if(Y.begin()+nb,Y.end(),[&](const Yer&y){auto&g=SB[y.s].grup;if(g=="agac"||g=="lamba"||g.rfind("e_",0)==0){P2 q={y.x*M,y.y*M};for(P2 o:IGNE)if(len(o-q)<1.7f)return true;if(asfaltta(q)&&g!="agac"&&!donelde(q,3))return true;}if(g=="agac")return genisAsfalt({y.x*M,y.y*M});return!esyaMi(g)&&tasan(y,3)>2;}),Y.end());OR.erase(remove_if(OR.begin(),OR.end(),[&](const Orman&o){return genisAsfalt({o.x*M,o.y*M});}),OR.end());fprintf(stderr,"asfalttan silinen ağaç %zu\n",a-Y.size()+b-OR.size());}
// Yapıyı yamaca oturtur: taban, ayak izinin en yüksek noktasında (toprağa gömülmez); aşağıda kalan yanı duvarın eteği kapatır.
// Ayak izinde arazi farkı çok olan yapının arsasını yerinde düzler (sonradan yerleşen kır yapıları ve üst üste gelen tesviyeler).
static void arsaDuzle(){int say=0;for(int tur=0;tur<3;tur++)for(auto&y:Y){auto&s=SB[y.s];if(y.sahip>=0||esyaMi(s.grup)&&s.grup!="is")continue;bool duz=s.grup=="golet"||s.grup=="futbol"||s.grup=="gunestarlasi"||s.grup=="kamp"||s.grup=="tenis"||s.grup=="petrol";f mn=1e9f,mx=-1e9f,to=0;for(int i=0;i<=4;i++)for(int j=0;j<=4;j++){f h=YUK(dunya(y,{(i/4.f-.5f)*s.w,j/4.f*s.d}));mn=min(mn,h);mx=max(mx,h);to+=h/25;}if(mx-mn<(duz?.25f:2.2f))continue;if(!tur)say++;
  P2 o=dunya(y,{0,0}),U=dunya(y,{1,0})-o,V=dunya(y,{0,1})-o,m=dunya(y,{0,s.d*.5f});f ol=len(U);U=U*(1/ol);V=V*(1/len(V));f A2=s.w*ol*.5f+5,B2=s.d*ol*.5f+5,pay=duz?26:16,R=hypotf(A2,B2)+pay;
  for(int j=max(0,(int)((m.z-R-YZ0)/YA));j<=min(YNZ-1,(int)((m.z+R-YZ0)/YA)+1);j++)for(int i=max(0,(int)((m.x-R-YX0)/YA));i<=min(YNX-1,(int)((m.x+R-YX0)/YA)+1);i++){P2 k=P2{YX0+i*YA,YZ0+j*YA}-m;if(nehirIc(k+m)>-9)continue;f dx=max(0.f,fabsf(dot(k,U))-A2),dz=max(0.f,fabsf(dot(k,V))-B2);f t=clampf(1-hypotf(dx,dz)/pay,0,1),w=t*t*(3-2*t);f&g=YG[(size_t)j*YNX+i];if(w>0)g=roundf((g+(to-g)*w)*100)/100;}}
 fprintf(stderr,"arsası yerinde düzlenen yapı %d\n",say);}
static void oturt(){int n=0,gom=0;f en=0;for(auto&y:Y){auto&s=SB[y.s];if(y.sahip>=0||esyaMi(s.grup)&&s.grup!="is")continue;f h0=YUK({y.x*M,y.y*M}),mx=h0;auto say=[&](f u,f v){mx=max(mx,YUK(dunya(y,{u,v})));};for(int i=0;i<=4;i++)for(int j=0;j<=4;j++)say((i/4.f-.5f)*(s.w-.4f),j/4.f*s.d);f d=mx-h0;if(d>.05f){n++;if(d>.4f)gom++;}if(d>2.6f&&getenv("YERLER"))fprintf(stderr,"@dik %s %.0f %.0f %.1f\n",s.ad.c_str(),y.x*M,y.y*M,d);en=max(en,d);y.dz=min(d,3.2f)+(d>.02f?.02f:0);}
 for(auto&y:Y)if(y.sahip>=0){auto&b=Y[y.sahip];y.dz=YUK({b.x*M,b.y*M})+b.dz-YUK({y.x*M,y.y*M})-.03f;}fprintf(stderr,"yamaca oturan yapı %d (40 cm'den çok gömülen %d idi), en çok %.2f m\n",n,gom,en);}
int main(int ac,char**av){oku(av[1]);ico();sablonlar();rs=20261223ull*88172645463325252ull;for(int i=0;i<20;i++)R();ozelYapilar();rs=77ull*88172645463325252ull;for(int i=0;i<20;i++)R();binalar();tasmaDuzelt();ayaklar();doldur();int nb=Y.size();cevre();kir();kiyiKur();yolTemizle(nb);tasmaDenet();parkKur();trafikKur();araziKur();arsaDuzle();oturt();{size_t n=CV.size();araziBol(CV);fprintf(stderr,"çevre üçgen: %zu, bölününce %zu\n",n,CV.size());}
 size_t u[3]={0,0,0};for(auto&y:Y)for(int l=0;l<3;l++)u[l]+=SB[y.s].lod[l].size();fprintf(stderr,"şablon %zu, bina %d, toplam yerleşim %zu, çevre üçgen %zu, bütün şehir LOD0/1/2 üçgen %zu %zu %zu\n",SB.size(),nb,Y.size(),CV.size(),u[0],u[1],u[2]);
 for(auto&s:SB){V3 o[3];f y[3];for(int l=0;l<3;l++){V3 c={0,0,0};f a=0;y[l]=0;for(auto&t:s.lod[l]){V3 k=cross(t.p[1]-t.p[0],t.p[2]-t.p[0]);f w=sqrtf(dot(k,k));c=c+t.c*w;a+=w;for(auto&p:t.p)y[l]=max(y[l],p.y);}o[l]=c*(1/a);}for(int l=1;l<3;l++){V3 d=o[l]-o[0];if(sqrtf(dot(d,d))>.09f||fabsf(y[l]-y[0])>2.2f)fprintf(stderr,"  UYARI %s LOD%d renk farkı %.2f boy %.1f/%.1f\n",s.ad.c_str(),l,sqrtf(dot(d,d)),y[l],y[0]);}}
 map<string,array<size_t,4>> gs;for(auto&s:SB){auto&g=gs[s.grup];g[3]++;for(int l=0;l<3;l++)g[l]+=s.lod[l].size();}for(auto&g:gs)fprintf(stderr,"  %s: %zu şablon, ort. %zu / %zu / %zu üçgen\n",g.first.c_str(),g.second[3],g.second[0]/g.second[3],g.second[1]/g.second[3],g.second[2]/g.second[3]);
 for(auto&b:konSay)fprintf(stderr,"  %s: %d kondu, %d boş\n",b.first.c_str(),b.second,bosSay[b.first]);if(string(av[2])!="-")yaz(av[2]);if(ac>3)onizle(av[3]);}
