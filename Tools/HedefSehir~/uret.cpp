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
struct Sablon{string ad;string grup;f w,d,h;int uc;/*0 ara,1 sol uç,2 sağ uç,3 ayrık*/int aile;vector<Tri> lod[3];};
static vector<Sablon> SB;static map<string,vector<int>> GR;
template<class Fn>static int sablon(string grup,f w,f d,int uc,int aile,uint64_t tohum,Fn fn){Sablon s;s.grup=grup;s.w=w;s.d=d;s.uc=uc;s.aile=aile;char b[64];sprintf(b,"%s_%02zu",grup.c_str(),GR[grup].size());s.ad=b;
 for(int l=0;l<3;l++){T.clear();obs.clear();LOD=l;BLB=0;APT=aile;OBJ=1;rs=tohum*0x9E3779B97F4A7C15ull^88172645463325252ull;for(int i=0;i<20;i++)R();Fr F{{-w/2,0},{1,0},{0,1}};fn(F);s.lod[l]=T;}
 s.h=0;for(auto&t:s.lod[0])for(auto&p:t.p)s.h=max(s.h,p.y);T.clear();LOD=0;GR[grup].push_back(SB.size());SB.push_back(s);return SB.size()-1;}
static void depo(const Fr&F,f w,f d,int k){OBJ++;V3 wl=k%3==0?pick(REDB):k%3==1?hx(0x9aa3a6):hx(0xc9bda6);Mat wm=k%3==0?BRICK:STUCCO;f h=R(6,8);box(F,0,w,0,d,0,h,wl,wm,hx(0xa19c9b),FLAT);V3 rf=k%2?hx(0x7d8089):hx(0x8c8078);if(wm!=BRICK)box(F,-.05f,w+.05f,-.05f,d+.05f,0,.9f,hx(0x8f7a6c),BRICK,hx(0xa19c9b),LINE); // tuğla subasman
 int n=max(2,(int)roundf(w/7));f s=w/n;for(int i=0;i<n;i++){f a=i*s,b=a+s,y=h+s*.32f;if(k%2){quad(F.P(a,0,h),F.P(a,d,h),F.P(b,d,y),F.P(b,0,y),UP,rf,SLATE);quad(F.P(b,0,h),F.P(b,d,h),F.P(b,d,y),F.P(b,0,y),F.u3(),hx(0x93a8b3),GLASS);for(int z=0;z<2;z++)tri(F.P(a,z?d:0,h),F.P(b,z?d:0,h),F.P(b,z?d:0,y),F.v3()*(z?1:-1),wl,wm,{a,h},{b,h},{b,y});
   if(LOD<2){for(int z=0;z<2;z++){f v=z?d+.04f:-.04f;quad(F.P(a,v,h-.05f),F.P(b,v,y-.05f),F.P(b,v,y+.12f),F.P(a,v,h+.12f),F.v3()*(z?1:-1),TRIM*.85f,LINE);}box(F,b-.12f,b+.06f,0,d,y-.06f,y+.1f,GUT,LINE);}
   if(!LOD)for(f v=d/6;v<d-.5f;v+=d/6)quad(F.P(b+.03f,v-.06f,h+.1f),F.P(b+.03f,v+.06f,h+.1f),F.P(b+.03f,v+.06f,y-.08f),F.P(b+.03f,v-.06f,y-.08f),F.u3(),TRIM*.9f,LINE);}
  else{f m=(a+b)/2;for(int q=0;q<2;q++){f e=q?b:a;quad(F.P(e,-.2f,h),F.P(e,d+.2f,h),F.P(m,d+.2f,y),F.P(m,-.2f,y),UP+F.u3()*(q?.5f:-.5f),rf,SLATE);if(LOD<2)for(int z=0;z<2;z++){f v=z?d+.2f:-.2f;quad(F.P(e,v,h-.2f),F.P(m,v,y-.2f),F.P(m,v,y),F.P(e,v,h),F.v3()*(z?1:-1),TRIM*.9f,LINE);}}
   for(int z=0;z<2;z++)tri(F.P(a,z?d:0,h),F.P(b,z?d:0,h),F.P(m,z?d:0,y),F.v3()*(z?1:-1),wl,wm,{a,h},{b,h},{m,y});if(LOD<2){box(F,m-.13f,m+.13f,-.2f,d+.2f,y-.05f,y+.13f,rf*.8f,LINE);box(F,m-.55f,m+.55f,d*.5f-.6f,d*.5f+.6f,y-.25f,y+.55f,hx(0xb4b2b4),LINE);}}}
 Face X[4]={mkFace(F.p(0,0),F.U,F.V*-1),mkFace(F.p(0,d),F.U,F.V),mkFace(F.p(0,0),F.V,F.U*-1),mkFace(F.p(w,0),F.V,F.U)};V3 dc=pick(SHOP);if(LOD<2&&k%2==0)for(int z=2;z<4;z++)box(X[z].F,0,d,-.2f,0,h-.18f,h+.02f,GUT,LINE); // oluk
 for(int z=0;z<4;z++){f l=z<2?w:d;int m=max(1,(int)(l/4.5f));for(int i=0;i<m;i++){f u=l*(i+.5f)/m;Fr&G=X[z].F;V3 o=G.v3()*-1;if(z==0&&i%2==0){box(G,u-1.7f,u+1.7f,-.12f,0,0,3.6f,TRIM*.9f,LINE);quad(G.P(u-1.5f,-.15f,.05f),G.P(u+1.5f,-.15f,.05f),G.P(u+1.5f,-.15f,3.4f),G.P(u-1.5f,-.15f,3.4f),o,dc,WOOD);
    if(!LOD)for(int q=1;q<5;q++)quad(G.P(u-1.5f,-.18f,q*.68f),G.P(u+1.5f,-.18f,q*.68f),G.P(u+1.5f,-.18f,q*.68f+.07f),G.P(u-1.5f,-.18f,q*.68f+.07f),o,dc*.75f,LINE);box(G,u-1.8f,u+1.8f,-.6f,0,3.75f,3.92f,GUT,LINE);if(i)window(X[z],u-1.1f,h-1.75f,2.2f,1.1f,2);else box(G,u-1.6f,u+1.6f,-.16f,0,4.2f,5.f,dc,LINE);}
   else{window(X[z],u-1.3f,h-2.6f,2.6f,1.4f,2);if(z==0||(z==1&&i==0))backDoor(X[z],u-.5f,1.0f,2.15f,dc*.85f,true);}}} // ilk kapının üstü tabela
}
static void avm(const Fr&F,f w,f d,int k){OBJ++;f h=R(9,12);V3 wl=k%2?hx(0xd9cbb0):hx(0xb0674e);Mat wm=k%2?STUCCO:BRICK;box(F,0,w,0,d,0,h,wl,wm,hx(0xa19c9b),FLAT);V3 sc=SHOP[(k*3+1)%8];for(int s=0;s<4;s++){f l=s<2?w:d;Face X=s==0?mkFace(F.p(0,0),F.U,F.V*-1):s==1?mkFace(F.p(0,d),F.U,F.V):s==2?mkFace(F.p(0,0),F.V,F.U*-1):mkFace(F.p(w,0),F.V,F.U);box(X.F,0,l,-.1f,.3f,h,h+.9f,wl,wm,TRIM,LINE);int n=max(2,(int)(l/3.4f));V3 o=X.F.v3()*-1;
  auto D=[&](f a0,f a1,f y0,f y1,f v,V3 c,Mat m){quad(X.F.P(a0,-v,y0),X.F.P(a1,-v,y0),X.F.P(a1,-v,y1),X.F.P(a0,-v,y1),o,c,m);};
  for(int i=0;i<n;i++){f u0=l*i/n+.25f,uw=l/n-.5f;bool em=CH(.5f);V3 g=glassC();if(s==1){if(i%2==0){D(u0+uw/2-1.3f,u0+uw/2+1.3f,0,3.1f,.05f,TRIM*.9f,LINE);D(u0+uw/2-1.15f,u0+uw/2+1.15f,.05f,2.95f,.085f,hx(0x7d8089),WOOD);}else backDoor(X,u0+uw/2-.5f,1.0f,2.15f,sc*.85f,true);}
   else{bool dr=s==0&&(i==n/2||(n%2==0&&i==n/2-1));D(u0,u0+uw,dr?.08f:.45f,3.2f,.06f,em?hx(0xdcae68):g,em?EMIT:GLASS);if(dr)for(int q=0;q<2;q++)shopDoor(X,u0+uw*.5f*q,uw*.5f,3.2f,sc*.8f,.06f);else if(LOD<2)box(X.F,u0+uw/2-.05f,u0+uw/2+.05f,-.12f,0,.45f,3.2f,hx(0x3c3b45),LINE);}
   if(s!=1||i%2==0)window(X,u0+.2f,5,uw-.4f,h-6.2f,2);if(!LOD&&i&&s!=1)box(X.F,l*i/n-.16f,l*i/n+.16f,-.14f,0,4.2f,h,mix(wl,TRIM,.35f),LINE);}
  if(s!=1)box(X.F,s?0.f:-.3f,s?l:l+.3f,-.35f,0,3.3f,4.2f,sc,LINE);if(s==0)awning(X.F,.3f,l-.3f,.1f,2,3.3f,2.6f,.28f,AWC[k%6],AWN);}
 f gw=w*.36f,a=w/2-gw/2,b=w/2+gw/2,v0=d*.15f,v1=d*.85f,y0=h+.6f,y1=h+gw*.4f;V3 gl=hx(0x93a8b3);box(F,a,b,v0,v1,h,y0,TRIM,LINE);for(int q=0;q<2;q++){f e=q?b:a;V3 nn=UP+F.u3()*(q?.5f:-.5f);quad(F.P(e,v0,y0),F.P(e,v1,y0),F.P(w/2,v1,y1),F.P(w/2,v0,y1),nn,gl,GLASS);V3 u3={0,.05f,0};
  if(LOD<2)for(int i=0;i<=4;i++){f v=v0+(v1-v0-.14f)*i/4;quad(F.P(e,v,y0)+u3,F.P(e,v+.14f,y0)+u3,F.P(w/2,v+.14f,y1)+u3,F.P(w/2,v,y1)+u3,nn,TRIM,LINE);}}
 for(int z=0;z<2;z++){f v=z?v1:v0;tri(F.P(a,v,y0),F.P(b,v,y0),F.P(w/2,v,y1),F.v3()*(z?1:-1),TRIM,PLAIN);f g=gw*.14f,vo=z?v+.04f:v-.04f;tri(F.P(a+g*1.6f,vo,y0+.12f),F.P(b-g*1.6f,vo,y0+.12f),F.P(w/2,vo,y1-g*.7f),F.v3()*(z?1:-1),gl*.85f,GLASS);} // camlı kalkan
 if(LOD<2)for(int i=0;i<3;i++){f v=d*(.22f+.24f*i);bool sag=i&1;f u=sag?w-1.0f-1.6f:1.0f;if((sag?u:w-(u+1.6f))<b+.2f)continue;box(F,u,u+1.6f,v,v+1.2f,h+.1f,h+1.1f,hx(0xb4b2b4),LINE);box(F,u+.2f,u+1.4f,v+.15f,v+1.05f,h+1.1f,h+1.18f,hx(0x5a5963),LINE);}}
// kır: ahır / ambar (0 kırmızı ahşap, 1 taş, 2 siyah katranlı ahşap, 3 oluklu sac), açık sundurma
static void ahir(const Fr&F,f w,f d,int k){OBJ++;V3 wl=k==0?hx(0x8a4a3c):k==1?hx(0xb5a68c):k==2?hx(0x4c4740):hx(0x9aa3a0);Mat wm=k==1?STONE:k==3?STUCCO:WOOD;V3 rf=k==1?TIL[1]:k==3?hx(0x8b9094):SLT[k%7];f h=k==3?4.6f:3.6f,y=h+w*(k==3?.24f:.42f);
 box(F,0,w,0,d,0,h,wl,wm);if(k!=1)box(F,-.06f,w+.06f,-.06f,d+.06f,0,.45f,hx(0x9b8f80),LINE);for(int z=0;z<2;z++)tri(F.P(0,z?d:0,h),F.P(w,z?d:0,h),F.P(w/2,z?d:0,y),F.v3()*(z?1:-1),wl,wm,{0,h},{w,h},{w/2,y});f sl=(y-h)/(w*.5f),ye=h-.35f*sl+.08f;
 for(int q=0;q<2;q++){f x=q?w+.35f:-.35f;slope(F.P(x,-.35f,ye),F.P(x,d+.35f,ye),F.P(w/2,d+.35f,y+.08f),F.P(w/2,-.35f,y+.08f),rf,k==1?TILE:SLATE);boxEave(F.P(x,-.35f,ye),F.P(x,d+.35f,ye),F.u3()*(q?-1:1),.35f,sl,true,true);}
 if(LOD<2){box(F,w/2-.15f,w/2+.15f,-.37f,d+.37f,y-.02f,y+.2f,rf*.8f,LINE);if(k==3)for(int i=0;i<2;i++)box(F,w/2-.5f,w/2+.5f,d*(.3f+.4f*i)-.6f,d*(.3f+.4f*i)+.6f,y-.2f,y+.6f,rf*1.05f,LINE);}
 V3 dc=k==0?hx(0xe0d6c4):k==1?hx(0x4f6a5c):hx(0x7a5b42),tr=TRIM*.92f;for(int z=0;z<2;z++){Face A=z?mkFace(F.p(0,d),F.U,F.V):mkFace(F.p(0,0),F.U,F.V*-1);V3 o=A.F.v3()*-1;auto D=[&](f a0,f a1,f y0,f y1,f v,V3 c,Mat m){quad(A.F.P(a0,-v,y0),A.F.P(a1,-v,y0),A.F.P(a1,-v,y1),A.F.P(a0,-v,y1),o,c,m);};
  f hw=z?1.3f:1.9f,dh=z?2.7f:3.3f;D(w/2-hw,w/2+hw,0,dh,.09f,tr,LINE);for(int s=0;s<2;s++){f a0=s?w/2+.05f:w/2-hw+.18f,a1=s?w/2+hw-.18f:w/2-.05f;D(a0,a1,.05f,dh-.2f,.125f,dc,WOOD);if(!LOD){V3 p=A.F.P(a0,-.155f,.1f),q=A.F.P(a1,-.155f,dh-.3f),t={0,.2f,0};if(s){p=A.F.P(a1,-.155f,.1f);q=A.F.P(a0,-.155f,dh-.3f);}quad(p,q,q+t*.7f,p+t*.7f,o,tr,LINE);}}
  f lh=min(1.35f,(y-h)*.55f);D(w/2-.7f,w/2+.7f,h+.22f,h+.22f+lh,.09f,tr,LINE);D(w/2-.56f,w/2+.56f,h+.32f,h+.12f+lh,.125f,dc*.9f,WOOD);} // samanlık kapağı
 for(int s=0;s<2;s++){Face X=s?mkFace(F.p(w,0),F.V,F.U):mkFace(F.p(0,0),F.V,F.U*-1);int n=max(2,(int)(d/4.5f));for(int i=0;i<n;i++)window(X,d*(i+.5f)/n-.6f,1.5f,1.2f,.9f,2);}}
// LOD2'de direkler 0.37 m: daha incesi atla() ile siliniyor ve çatı havada kalıyordu
static void sundurma(const Fr&F,f w,f d,int k){OBJ++;V3 rf=k?hx(0x8b9094):SLT[2],wd=hx(0x7a5b42);for(int i=0;i<=3;i++)for(int z=0;z<2;z++){f p=LOD==2?.37f:.25f,u=w*i/3-(i==3?p:0);box(F,u,u+p,z?d-p:0,z?d:p,0,z?3.1f:4.1f,wd,PLAIN);}box(F,0,w,d-.12f,d,0,3.1f,hx(0x8a6a4c),WOOD);
 V3 a=F.P(-.4f,d+.4f,3.15f),b=F.P(w+.4f,d+.4f,3.15f),c=F.P(w+.4f,-.5f,4.3f),e=F.P(-.4f,-.5f,4.3f),dn={0,-.18f,0};slope(a,b,c,e,rf,SLATE);quad(e,c,c+dn,e+dn,F.v3()*-1,TRIM*.9f,LINE);quad(a+dn,b+dn,c+dn,e+dn,UP*-1,wd,WOOD); // ön alın ve alt yüz: çatı kâğıt gibi durmasın
 if(LOD<2)box(F,0,w,.03f,.22f,3.85f,4.08f,wd*.9f,PLAIN);for(int i=0;i<5;i++){f u=w*(.12f+i*.17f);box(F,u,u+1.3f,d-2.2f,d-.9f,0,1.2f+(i%2)*1.1f,hx(0xc9ab66),STUCCO);}}
#if __has_include("ozel.h")
#include "ozel.h"
#else
#define OZT(ad) static void ad(const Fr&F,f w,f d,int k){OBJ++;box(F,2,w-2,3,d-2,0,8,hx(0xb0674e),BRICK,hx(0x9a9aa0),FLAT);quad(F.P(0,0,.12f),F.P(w,0,.12f),F.P(w,d,.12f),F.P(0,d,.12f),UP,hx(0x68646c),ASFALT);}
OZT(petrol)OZT(hastane)OZT(stadyum)OZT(okul)OZT(itfaiye)OZT(polis)OZT(supermarket)OZT(sinema)OZT(otel)OZT(kutuphane)OZT(belediye)OZT(tenis)OZT(futbol)OZT(oyunparki)OZT(pub)OZT(koydukkani)OZT(degirmen)OZT(turbin)OZT(gunestarlasi)OZT(kamp)OZT(golet)
#endif
struct OzTur{const char*ad;f w,d;int cesit;void(*fn)(const Fr&,f,f,int);int say;/*şehirde kaç tane*/f ara;/*aynı türler arası en az, m*/int sok;/*en çok kaç arsanın yerini alır*/};
static const OzTur OZ[]={{"hastane",78,52,2,hastane,3,620,16},{"stadyum",124,92,2,stadyum,2,900,22},{"belediye",38,24,1,belediye,1,0,5},{"okul",52,38,2,okul,8,330,8},{"supermarket",52,44,3,supermarket,6,380,8},{"petrol",28,22,3,petrol,16,230,5},{"itfaiye",26,20,2,itfaiye,4,480,4},{"polis",24,18,2,polis,4,480,4},{"otel",28,18,2,otel,5,260,4},{"sinema",26,24,2,sinema,3,420,4},{"kutuphane",28,20,2,kutuphane,3,420,4},{"futbol",66,44,2,futbol,6,260,10},{"tenis",38,34,2,tenis,5,300,2},{"oyunparki",20,16,1,oyunparki,14,190,2},
 {"pub",15,11,2,pub,0,0,0},{"koydukkani",11,9,2,koydukkani,0,0,0},{"degirmen",14,14,2,degirmen,0,0,0},{"turbin",8,8,3,turbin,0,0,0},{"gunestarlasi",60,40,2,gunestarlasi,0,0,0},{"kamp",44,32,2,kamp,0,0,0},{"golet",46,34,2,golet,0,0,0}};
static void sablonlar(){
 auto sira=[&](string g,int st,vector<f> ws,int aile,uint64_t t0,function<void(Run&)> ayar,bool uclar,bool ext){
  for(size_t wi=0;wi<ws.size();wi++)for(int uc=uclar?0:3;uc<(uclar?3:4);uc++){f w=ws[wi];rs=t0*7919+13;for(int i=0;i<9;i++)R();Run r=mkRun(st);r.rm=t0%4==3&&st!=1?TILE:SLATE;r.roof=r.rm==SLATE?SLT[t0%7]:TIL[t0%3];ayar(r);r.h=r.nf*r.fl+(st==3?.4f:.15f);
   sablon(g,w,r.d,uc,aile,t0*131+uc*7+wi,[&](const Fr&F){terrace(F,w,r,uc==2?1:0,uc==1||uc==3,uc==2||uc==3,r.wall,ext);});}};
 // sıra evler: 8 aile × 3 en × (ara, sol uç, sağ uç)
 for(int a=0;a<8;a++)sira("teras",a==5?1:0,{4.9f,5.8f,6.9f},a,100+a,[&](Run&r){r.d=a%4==3?7.4f:8.6f;r.nf=a%3==1?3:2;r.bay=a%2==0;r.dorm=a%3!=0;r.wall=a<4?REDB[a]:a==4?YELB[1]:a==5?CRM[1]:a==6?BRNB[0]:YELB[3];r.wm=a==5?STUCCO:BRICK;r.mans=false;},true,false);
 for(int a=0;a<3;a++)sira("park",1,{5.6f,6.8f},a,140+a,[&](Run&r){r.d=8.8f;r.nf=3+(a==1);r.mans=a!=2;r.wall=a==0?CRM[0]:a==1?CRM[2]:YELB[0];r.wm=a==2?BRICK:STUCCO;r.bay=false;},true,false);
 for(int a=0;a<3;a++)sira("mews",0,{4.9f,6.0f},a,160+a,[&](Run&r){r.d=7.f;r.nf=2;r.fl=2.75f;r.bay=false;r.dorm=false;r.wall=a==0?PAINT[1]:a==1?REDB[2]:PAINT[0];r.wm=a==1?BRICK:STUCCO;},true,false);
 for(int a=0;a<10;a++)sira("carsi",3,{5.2f,6.4f,7.7f},a,200+a,[&](Run&r){r.d=a%3==2?7.2f:8.6f;r.nf=2+(a%2);r.wall=a==0?REDB[0]:a==1?CRM[0]:a==2?YELB[1]:a==3?REDB[3]:a==4?PAINT[2]:a==5?BRNB[1]:a==6?CRM[3]:a==7?REDB[2]:a==8?PAINT[3]:YELB[0];r.wm=(a==1||a==4||a==6||a==8)?STUCCO:BRICK;},false,false);
 for(int a=0;a<6;a++){f w=a%3==0?10.5f:a%3==1?13.f:17.f;sablon("carsiblok",w,8.6f,3,a,300+a,[&](const Fr&F){blockFlats(F,w,8.6f,3+a%3,a%2?pick(CRM):pick(REDB),a%2?STUCCO:BRICK,true,(a*173)&1022);});}
 // ikiz evlerin yarıları (bahçeli semt): sıra ev uçlarıyla aynı yapı, daha geniş; 6 aile
 for(int a=0;a<6;a++)for(int wi=0;wi<2;wi++)for(int uc=1;uc<3;uc++){f w=wi?7.4f:6.3f;rs=a*77+5;for(int i=0;i<9;i++)R();Run r=mkRun(0);r.d=8.6f;r.nf=2;r.bay=a%2==0;r.dorm=a%3==1;r.fl=2.9f;r.wall=a==0?REDB[1]:a==1?PAINT[1]:a==2?REDB[4]:a==3?YELB[2]:a==4?CRM[4]:BRNB[2];r.wm=(a==1||a==4)?STUCCO:BRICK;r.rm=a%2?TILE:SLATE;r.roof=r.rm==TILE?TIL[a%3]:SLT[a%7];r.pitch=.95f;r.h=r.nf*r.fl+.15f;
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
 for(auto&o:OZ)for(int k=0;k<o.cesit;k++)sablon(o.ad,o.w,o.d,3,k,2000+(&o-OZ)*10+k,[&](const Fr&F){o.fn(F,o.w,o.d,k);});
 // doğa ve sokak
 for(int a=0;a<10;a++){YAPRAK=0;sablon("agac",5,5,3,a,800+a,[&](const Fr&){tree({0,0},a<4?6.2f+a*.3f:7.5f+a*.35f,a<8?a:a-6);});}
 for(int a=0;a<12;a++)sablon("araba",4.4f,1.8f,3,a,900+a*3,[&](const Fr&){car({0,0},{1,0},a%6==5?1:0);});
 sablon("lamba",1,1,3,0,960,[&](const Fr&){lamp({0,0},{0,-1});});
 for(auto&t:SB.back().lod[0])if(fabsf(t.c.x-hx(0xd8d0bd).x)<1e-4f)t.m=LAMBA;for(int l=1;l<3;l++)SB.back().lod[l]=SB.back().lod[0];
}
// ------------------------------------------------------------------ yerleşim
struct Yer{int s;f x,y,aci,olcek;int tx,ty,a0,a1;/*arsa aralığı; -1 yok*/};static vector<Yer> Y;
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
   vector<f> par;f s=0;if(g=="carsi"){while(s<W-.01f){f kal=W-s;f w=kal>26&&CH(.16f)?(f[]){10.5f,13.f,17.f}[RI(0,2)]:R(5.2f,7.8f);if(kal<8.6f)w=kal;else if(kal-w<5){w=kal/2;}par.push_back(w);s+=w;}}
   else{int m=max(1,(int)roundf(W/hedef));for(int k=0;k<m;k++)par.push_back(W/m);}
   s=0;int son=-1;for(size_t k=0;k<par.size();k++){f w=par[k];P2 on,yo;int ka,k0,k1;P2 b;yer(s+.05f,b,b,k0);yer(s+w-.05f,b,b,k1);yer(s+w/2,on,yo,ka);bool bas=k==0,sn=k+1==par.size();int uc=bas&&sn?1:bas?(ayni?1:2):sn?(ayni?2:1):0;int q=-1;
    if(g=="carsi"){if(w>9)q=enYakin("carsiblok",w,bina);for(int t=0;t<6&&q<0;t++){int al2=RI(0,9);if(al2==son&&t<5)continue;q=enYakin("carsi",w,bina,[&](const Sablon&x){return x.aile==al2;},1.25f);if(q>=0)son=al2;}if(q<0)q=enYakin("carsi",w,1e9,nullptr,1.5f);if(q>=0&&SB[q].d*w/SB[q].w>bina+3.5f){int z=enYakin("carsi",w,bina+2,nullptr,1.4f);if(z>=0)q=z;}}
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
static bool asfaltta(P2 q){auto it=gz.find({(int)floorf(q.x/GK),(int)floorf(q.z/GK)});if(it==gz.end())return false;for(int i:it->second)if(icinde(C[i].p,q))return true;return false;}
static bool suda(P2 q){for(auto&p:SU)if(icinde(p,q))return true;return false;}
// engel: bina ayak izleri (dönük dikdörtgen)
struct Ayak{P2 c,U,V;f a,b;};static vector<Ayak> AY;static map<pair<int,int>,vector<int>> ayz;
static vector<Poly> OZP;/*özel yapıların arsaları (pay dahil)*/static bool ozelde(P2 q){for(auto&p:OZP)if(fabsf(p[0].x-q.x)<180&&fabsf(p[0].z-q.z)<180&&icinde(p,q))return true;return false;}
static bool binada(P2 q,f pay){auto it=ayz.find({(int)floorf(q.x/GK),(int)floorf(q.z/GK)});if(it==ayz.end())return false;for(int i:it->second){auto&k=AY[i];P2 d=q-k.c;if(fabsf(dot(d,k.U))<k.a+pay&&fabsf(dot(d,k.V))<k.b+pay)return true;}return false;}
static void ayaklar(){for(auto&y:Y){auto&s=SB[y.s];if(s.grup=="agac"||s.grup=="araba"||s.grup=="lamba")continue;P2 yo={cosf(y.aci*PI/180),sinf(y.aci*PI/180)};P2 V=yo*-1,U={V.z,-V.x};f d=s.d*y.olcek;AY.push_back({P2{y.x*M,y.y*M}+V*(d/2),U,V,s.w*y.olcek/2,d/2});int i=AY.size()-1;f r=hypotf(AY[i].a,AY[i].b)+3;for(int gx=floorf((AY[i].c.x-r)/GK);gx<=floorf((AY[i].c.x+r)/GK);gx++)for(int gy=floorf((AY[i].c.z-r)/GK);gy<=floorf((AY[i].c.z+r)/GK);gy++)ayz[{gx,gy}].push_back(i);}}
static vector<P2> agacP;static map<pair<int,int>,vector<P2>> agz;
static bool agac(P2 p,f araBosluk,bool kucuk){if(ozelde(p))return false;int gx=floorf(p.x/GK),gy=floorf(p.z/GK);for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(P2 q:agz[{gx+a,gy+b}])if(len(p-q)<araBosluk)return false;agz[{gx,gy}].push_back(p);int k=CH(.1f)?RI(6,9):kucuk?RI(0,3):RI(0,7);f an=R(0,6.28f);koy(GR["agac"][k],p,{cosf(an),sinf(an)},kucuk?R(.72f,.95f):R(.85f,1.15f),-1,-1);return true;}
static void serit(P2 a,P2 b,f w,f y,V3 c,Mat m=PLAIN){P2 d=b-a;f L=len(d);if(L<.02f)return;d=nrm(d);P2 n=perp(d);quad({a.x+n.x*w/2,y,a.z+n.z*w/2},{b.x+n.x*w/2,y,b.z+n.z*w/2},{b.x-n.x*w/2,y,b.z-n.z*w/2},{a.x-n.x*w/2,y,a.z-n.z*w/2},UP,c,m);}
static const V3 WHITE=hx(0xe6dfd0),YEL=hx(0xb8984f),KERB=hx(0xcfc5b4);
static vector<Tri> CV;// sabit çevre
static void cokUcgen(const Poly&p0,f y,V3 c,Mat m){Poly p=p0;if(alan(p)<0)reverse(p.begin(),p.end());vector<int> v(p.size());iota(v.begin(),v.end(),0);int g=0;while(v.size()>2&&g++<20000){bool k=false;int n=v.size();for(int i=0;i<n;i++){P2 a=p[v[(i+n-1)%n]],b=p[v[i]],d=p[v[(i+1)%n]];f cr=(b.x-a.x)*(d.z-a.z)-(b.z-a.z)*(d.x-a.x);if(cr<=1e-6f){if(cr>-1e-6f){v.erase(v.begin()+i);k=true;break;}continue;}
   bool ic=false;for(int j:v){P2 q=p[j];if(len(q-a)<1e-4f||len(q-b)<1e-4f||len(q-d)<1e-4f)continue;auto S=[](P2 a,P2 b,P2 c){return(b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x);};if(S(a,b,q)>=0&&S(b,d,q)>=0&&S(d,a,q)>=0){ic=true;break;}}if(ic)continue;
   tri({a.x,y,a.z},{b.x,y,b.z},{d.x,y,d.z},UP,c,m,a,b,d);v.erase(v.begin()+i);k=true;break;}if(!k)break;}}
// özel yapılar: yol kenarında, yola dönük; boş araziye ya da birkaç arsanın yerine
static void ozelYapilar(){const f H=2;int gx=145*M/H,gy=135*M/H;vector<char> d((size_t)gx*gy,0);auto dol=[&](const Poly&p,char v){P2 mn={1e9,1e9},mx={-1e9,-1e9};for(P2 q:p){mn={min(mn.x,q.x),min(mn.z,q.z)};mx={max(mx.x,q.x),max(mx.z,q.z)};}for(int y=max(0,(int)(mn.z/H));y<=min(gy-1,(int)(mx.z/H)+1);y++)for(int x=max(0,(int)(mn.x/H));x<=min(gx-1,(int)(mx.x/H)+1);x++)if(icinde(p,{x*H,y*H}))d[(size_t)y*gx+x]=v;};
 auto genis=[&](const Poly&p,f r,char v){for(size_t i=0;i+1<p.size();i++){P2 e=p[i+1]-p[i];f L=len(e);for(f s=0;s<=L;s+=H){P2 q=p[i]+e*(s/max(L,.01f));int k=r/H;for(int y=-k;y<=k;y++)for(int x=-k;x<=k;x++){int X=q.x/H+x,Y=q.z/H+y;if(X>=0&&Y>=0&&X<gx&&Y<gy)d[(size_t)Y*gx+X]=v;}}}};
 for(auto&c:C)dol(c.p,1);for(auto&p:SU){dol(p,1);Poly q=p;q.push_back(p[0]);genis(q,6,1);}for(auto&p:PARK)dol(p,1);for(auto&p:MEZAR)if(p.size()>2)dol(p,1);for(auto&p:RAY)genis(p,7,1);for(auto&k:KN)for(size_t i=0;i<k.p.size();i++)genis({k.p[i],k.p[i]+P2{1,0}},k.g[i]*.5f+4,1);
 for(auto&k:KY)genis(k.p,7,1);for(auto&k:KE)genis({k.p,k.p+P2{1,0}},12,1);for(auto&k:CY)genis({k.p,k.p+P2{1,0}},14,1);{P2 my={69*M,70*M};genis({my,my+P2{1,0}},46,1);}
 map<pair<int,int>,vector<int>> az;for(size_t i=0;i<A.size();i++){P2 o=A[i].on();az[{(int)floorf(o.x/40),(int)floorf(o.z/40)}].push_back(i);}
 struct Ad{int e;f s;int y;};vector<Ad> ad;for(size_t i=0;i<E.size();i++)if(E[i].s<4)for(f s=E[i].t0+4;s<E[i].L-E[i].t1-4;s+=7)for(int y=-1;y<2;y+=2)if(!kopruUstu(E[i],s,12))ad.push_back({(int)i,s,y});
 P2 mer={69*M,70*M};
 for(auto&o:OZ){vector<P2> kon;for(int c=0;c<o.say;c++){f bs=-1e9;P2 bo,by;vector<int> bk;
   for(auto&a:ad){if(o.w<60&&R()<.35f)continue;Kenar&e=E[a.e];P2 dr;P2 p=kenarda(e,a.s,dr);P2 n=perp(dr)*(f)a.y;f h=(e.s==1?.4f+.1f:e.s==2?.3f+.2f:.2f+.2f)*M+.4f;P2 on=p+n*h;P2 orta=on+n*(o.d/2);f yk=1e9;for(P2 q:kon)yk=min(yk,len(q-orta));if(yk<o.ara)continue;
    bool ok=true;for(f v=1;v<=o.d&&ok;v+=3)for(f u=-o.w/2+.5f;u<=o.w/2;u+=3){P2 q=on+dr*u+n*v;int X=lrintf(q.x/H),Y=lrintf(q.z/H);if(X<1||Y<1||X>=gx-1||Y>=gy-1||d[(size_t)Y*gx+X]){ok=false;break;}}if(!ok)continue;
    vector<int> sok;int gX=floorf(orta.x/40),gY=floorf(orta.z/40),kk=2+(o.w>70);f ceza=0;for(int y=-kk;y<=kk&&ok;y++)for(int x=-kk;x<=kk&&ok;x++){auto it=az.find({gX+x,gY+y});if(it==az.end())continue;for(int j:it->second){Arsa&l=A[j];if(l.yok)continue;P2 ly=l.yon(),lu=perp(ly);bool g=false;for(int z=0;z<9&&!g;z++){P2 q=l.on()+lu*((z%3-1)*(l.en*.5f-.6f))-ly*(l.geri+(l.bina+1)*(z/3)*.5f);P2 t=q-on;g=fabsf(dot(t,dr))<o.w/2+.3f&&dot(t,n)>-.5f&&dot(t,n)<o.d+.8f;}if(!g)continue;if(l.tur=="carsi"||l.tur=="kule"||l.tur=="avm"||l.tur=="kampus"&&o.w<70){ok=false;break;}sok.push_back(j);ceza+=l.tur=="sanayi"?1.6f:1;}}
    if(!ok||(int)sok.size()>o.sok)continue;if(!sok.empty()){auto mm=minmax_element(sok.begin(),sok.end());if(*mm.second-*mm.first+1>(int)sok.size())ceza+=5;}/*oyun dükkân koyduğu satırı tek aralıkla denetler*/f mu=len(orta-mer);f p1=-ceza*1.1f+R(0,3)+min(yk==1e9?800:yk,900.f)*.006f;string g=o.ad;if(g=="belediye"||g=="otel"||g=="sinema"||g=="kutuphane")p1-=mu*.012f;else if(g=="stadyum")p1-=fabsf(mu-620)*.006f;else if(g=="hastane")p1-=fabsf(mu-420)*.006f;else if(g=="petrol")p1+=e.s==1?3:e.s==2?1.5f:-3;else if(g=="futbol"||g=="tenis")p1-=ceza*2;
    if(p1>bs){bs=p1;bo=on;by=n*-1;bk=sok;}}
   if(bs<-1e8){bosSay[o.ad]++;continue;}kon.push_back(bo-by*(o.d/2));int a0=-1,a1=-1;if(!bk.empty()){sort(bk.begin(),bk.end());a0=a1=bk[0];for(int j:bk)if(j==a1+1)a1=j;for(int j:bk)A[j].yok=true;}
   P2 U=perp(by);Poly z;for(int i=0;i<4;i++)z.push_back(bo+U*((i==0||i==3)?-o.w/2-1:o.w/2+1)-by*(i<2?-1.f:o.d+1));dol(z,1);{Poly g;for(int i=0;i<4;i++)g.push_back(bo+U*((i==0||i==3)?-o.w/2-2.6f:o.w/2+2.6f)-by*(i<2?-.2f:o.d+2.8f));OZP.push_back(g);}int q=GR[o.ad][c%o.cesit];koy(q,bo,by,1,a0,a1);konSay[o.ad]++;if(getenv("YERLER"))fprintf(stderr,"@%s %.0f %.0f %d %d\n",o.ad,bo.x-by.x*o.d/2,bo.z-by.z*o.d/2,a0,a1);}}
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
 auto G=[&](int x,int y){return max(48-len(P2{x*H,y*H}-my),min(17-cu[(size_t)y*gx+x],8.5f-at(x,y)));};auto tas=[&](int x,int y){return G(x,y)>-1;};
 auto dolu=[&](int x,int y){return ic[(size_t)y*gx+x]&&(at(x,y)>0||yolA[(size_t)y*gx+x]);};auto tam=[&](int x,int y){return dolu(x,y)&&dolu(x+1,y)&&dolu(x+1,y+1)&&dolu(x,y+1);};
 auto cins=[&](int x,int y){int yl=yolA[(size_t)y*gx+x]+yolA[(size_t)y*gx+x+1]+yolA[(size_t)(y+1)*gx+x]+yolA[(size_t)(y+1)*gx+x+1];if(yl==4)return 0;f a=G(x,y),b=G(x+1,y),c=G(x+1,y+1),e=G(x,y+1);if(a>0&&b>0&&c>0&&e>0)return 1;if(a<=0&&b<=0&&c<=0&&e<=0)return 2;return 3;};
 auto bas=[&](const vector<P2>&o,int c){static const V3 R_[]={hx(0x8b837b),hx(0xc4b8a4),hx(0x7f8c5c)};f yk=.022f;for(size_t i=1;i+1<o.size();i++)tri({o[0].x,yk,o[0].z},{o[i].x,yk,o[i].z},{o[i+1].x,yk,o[i+1].z},UP,R_[c],c==2?GRASS:KALDIRIM,o[0],o[i],o[i+1]);};
 auto kes=[&](const vector<P2>&p,const vector<f>&v,vector<P2>&o,vector<f>*g0,vector<f>*g1){o.clear();if(g1)g1->clear();int n=p.size();for(int i=0;i<n;i++){int j=(i+1)%n;if(v[i]>0){o.push_back(p[i]);if(g1)g1->push_back((*g0)[i]);}if((v[i]>0)!=(v[j]>0)){f t=v[i]/(v[i]-v[j]);o.push_back(p[i]+(p[j]-p[i])*t);if(g1)g1->push_back((*g0)[i]+((*g0)[j]-(*g0)[i])*t);}}};
 for(int y=0;y+1<gy;y++)for(int x=0;x+1<gx;x++){vector<P2> p={{x*H,y*H},{x*H+H,y*H},{x*H+H,y*H+H},{x*H,y*H+H}},o,q;int c=cins(x,y);
  if(tam(x,y)&&c<3){int z=1,en=c==0?9:5;while(z<en&&x+z+1<gx&&tam(x+z,y)&&cins(x+z,y)==c)z++;p[1].x=p[2].x=(x+z)*H;bas(p,c);x+=z-1;continue;}
  vector<f> v={F(x,y),F(x+1,y),F(x+1,y+1),F(x,y+1)},g={G(x,y),G(x+1,y),G(x+1,y+1),G(x,y+1)},g2;if(tam(x,y)){o=p;g2=g;}else{if(v[0]<=0&&v[1]<=0&&v[2]<=0&&v[3]<=0)continue;kes(p,v,o,&g,&g2);}
  kes(o,g2,q,nullptr,nullptr);if(q.size()>2)bas(q,1);for(f&z:g2)z=-z;kes(o,g2,q,nullptr,nullptr);if(q.size()>2)bas(q,2);}
 for(int k=0;k<26000;k++){int x=RI(2,gx-3),y=RI(2,gy-3);if(F(x,y)<2.2f)continue;P2 q={x*H+R(-.9f,.9f),y*H+R(-.9f,.9f)};if(len(q-my)<48||tas(x,y))continue;if(fb2(q.x*.03f,q.z*.03f,51)<.42f)continue;agac(q,F(x,y)>7?6.5f:5.4f,F(x,y)<4);}
 // meydan: çeşme, ağaç halkası, banklar
 {V3 o={my.x,0,my.z};V3 st=hx(0xcfc4b0);OBJ++;f q=4.2f;cyl(o,o+V3{0,.6f,0},q,q,32,st,PLAIN);cyl(o+V3{0,.6f,0},o+V3{0,.62f,0},q-.45f,q-.45f,32,hx(0x86a3aa),PLAIN);cyl(o+V3{0,.6f,0},o+V3{0,2.6f,0},.6f,.35f,12,st,PLAIN);cyl(o+V3{0,2.f,0},o+V3{0,2.4f,0},.6f,1.9f,18,st,PLAIN);cyl(o+V3{0,2.6f,0},o+V3{0,4.4f,0},.22f,.1f,10,hx(0x5f7a70),PLAIN);
  for(int i=0;i<16;i++){f a=(i+.5f)*PI/8;P2 dd={cosf(a),sinf(a)};if(i%2==0){Fr F{my+dd*8.5f,perp(dd),dd};OBJ++;box(F,-1.f,1.f,-.25f,.25f,.42f,.52f,hx(0x8a5f3e),WOOD);box(F,-1.f,1.f,.22f,.3f,.52f,1,hx(0x8a5f3e),WOOD);}P2 t=my+dd*19.f;if(!binada(t,2)&&!asfaltta(t)){Fr G{t,dd,perp(dd)};box(G,-1,1,-1,1,0,.3f,st,STONE,hx(0x7f8c5c),GRASS);agac(t,4,true);}}}}
static void cevre(){LOD=0;T.clear();
 for(size_t i=0;i<C.size();i++)if(C[i].t>=2)for(int gx=floorf(C[i].mn.x/GK);gx<=floorf(C[i].mx.x/GK);gx++)for(int gy=floorf(C[i].mn.z/GK);gy<=floorf(C[i].mx.z/GK);gy++)gz[{gx,gy}].push_back(i);
 const f YB=.03f,YY=.105f;// arsa zemini, yol boyası (asfalt 0.084)
 // 1) arsa zeminleri, çitler, ön bahçe
 for(size_t i=0;i<A.size();i++){Arsa&a=A[i];if(a.yok)continue;OBJ++;P2 yo=a.yon(),V=yo*-1,U={V.z,-V.x};Fr F{a.on()-U*(a.en/2),U,V};f w=a.en,g=a.geri,b=g+a.bina,D=a.derin;{f d0=b+1.2f;while(d0<D){bool k=false;for(int z=0;z<5;z++)if(ozelde(F.p(w*z/4,d0+.6f)))k=true;if(k)break;d0+=.5f;}D=min(D,max(d0,b));}bool ev=a.tur=="teras"||a.tur=="ikiz"||a.tur=="villa"||a.tur=="park_villa"||a.tur=="ucra"||a.tur=="park_teras";if(w<2.5f||D<2.5f)continue;
  V3 tas=hx(0xb9ab96);if(!ev){}auto Q=[&](f u0,f u1,f v0,f v1,V3 c,Mat m,f YB=.03f){if(m==PAVE)m=KALDIRIM;if(v0==0){v0=-1.6f;u0-=.5f;u1+=.5f;}int n=max(1,(int)ceilf((v1-v0)/5));for(int k=0;k<n;k++){f a0=v0+(v1-v0)*k/n,a1=v0+(v1-v0)*(k+1)/n;quad(F.P(u0,a0,YB),F.P(u1,a0,YB),F.P(u1,a1,YB),F.P(u0,a1,YB),UP,c,m,{u0,a0});}};
  if(ev){bool cim=CH(.76f);V3 gc=cim?(CH(.6f)?hx(0x7f8d52):hx(0x8c935a)):hx(0xb3a590);Q(0,w,0,min(b+1.2f,D),tas*.97f,PAVE);if(D>b+1.6f){Q(0,w,b+1.2f,D,gc,cim?GRASS:PAVE);
    V3 fc=CH(.7f)?hx(0x8f6d4f):hx(0x7d6a5c);f v0=b+.3f;if(D-v0>2.4f){box(F,-.05f,.05f,v0,D,0,1.55f,fc,WOOD);box(F,0,w,D-.05f,D+.05f,0,1.6f,fc*.96f,WOOD);
     if(D-b>6){if(CH(.45f)&&w>4.4f)agac(F.p(CH(.5f)?1.5f:w-1.5f,D-R(1.4f,2.6f)),3.6f,true);if(CH(.35f)&&w>4){OBJ++;f u=CH(.5f)?.3f:w-2.3f;f s0=D-2.1f;box(F,u,u+2,s0,s0+1.8f,0,1.9f,hx(0x9b7a58),WOOD);quad(F.P(u-.1f,s0-.15f,1.85f),F.P(u+2.1f,s0-.15f,1.85f),F.P(u+2.1f,s0+1.9f,2.4f),F.P(u-.1f,s0+1.9f,2.4f),UP,hx(0x6f6a72),FLAT);}}
     YAPRAK=1;if(CH(.5f)){V3 gr=GRN[RI(0,5)];blob(F.P(CH(.5f)?.8f:w-.8f,b+R(1.8f,max(1.9f,D-b-.8f)),.5f),{.8f,.65f,.8f},gr);}YAPRAK=0;}}
   if(g>1.1f&&w>3.6f){OBJ++;bool yan=CH(.5f);f u0=yan?0:w*.36f,u1=yan?w*.64f:w;if(CH(.5f)){box(F,u0,u1,.05f,.27f,0,.8f,CH(.5f)?REDB[1]:YELB[1],BRICK,hx(0xcabfad),LINE);}else box(F,u0,u1,.06f,.6f,0,.95f,GRN[RI(0,3)],LEAF);if(g>2.4f)Q(u0+.2f,u1-.2f,.7f,g-.3f,hx(0x7f8d52),GRASS,.047f);}}
  else if(a.tur=="sanayi"||a.tur=="avm"){Q(0,w,0,D,hx(0x68646c),ASFALT);if(D-b>5.2f){for(f u=1;u<w-1;u+=2.5f){V3 q0=F.P(u,b+.6f,YB+.015f),q1=F.P(u,b+5.2f,YB+.015f);serit({q0.x,q0.z},{q1.x,q1.z},.1f,YB+.02f,WHITE);if(u<w-3&&CH(.45f))koy(GR["araba"][RI(0,11)],F.p(u+1.25f,b+2.9f),U,1,(int)i,(int)i);}}}
  else if(a.tur=="kule"||a.tur=="kampus"||a.tur=="park_apartman"){Q(0,w,0,min(D,b+1.5f),tas,PAVE);if(D>b+2)Q(0,w,b+1.5f,D,hx(0x7f8d52),GRASS);for(f u=3;u<w-2&&D-b>4;u+=8)if(CH(.6f))agac(F.p(u,D-1.8f),4.5f,false);}
  else Q(0,w,0,D,hx(0x9f9483),PAVE);}
 vector<Tri> yakin;
 // 2) bordürler: asfalt sınırı
 OBJ++;for(auto&c:C){if(c.t<2)continue;f yn=alan(c.p)>0?-1:1;int n=c.p.size();for(int i=0;i<n;i++){P2 a=c.p[i],b=c.p[(i+1)%n];f L=len(b-a);if(L<.05f)continue;P2 d=(b-a)*(1/L),dis=perp(d)*yn;int m=max(1,(int)ceilf(L/1.2f));for(int k=0;k<m;k++){P2 p=a+(b-a)*(k/(f)m),q=a+(b-a)*((k+1)/(f)m);{P2 o=(p+q)*.5f;if(asfaltta(o+dis*.12f)||asfaltta(o+dis*.55f)||asfaltta(o+dis*1.05f)||asfaltta(q+dis*.35f)||asfaltta(p+dis*.35f))continue;}P2 p1=p+dis*.3f,q1=q+dis*.3f;f y=.15f;quad({p.x,y,p.z},{q.x,y,q.z},{q1.x,y,q1.z},{p1.x,y,p1.z},UP,KERB,LINE);quad({p.x,.07f,p.z},{q.x,.07f,q.z},{q.x,y,q.z},{p.x,y,p.z},V3{-dis.x,0,-dis.z},KERB*.74f,LINE);}}}
 // 3) yol çizgileri
 vector<vector<pair<f,f>>> kes(E.size());for(auto&s:I)if(s.k>=0&&s.tur=="zebra")kes[s.k].push_back({s.s0*M-3.4f,s.s0*M+3.4f});
 for(size_t i=0;i<E.size();i++){Kenar&e=E[i];if(e.s>3)continue;for(f s=e.t0+4;s+2.3f<e.L-e.t1-4;s+=4.6f){bool k=false;for(auto&z:kes[i])if(s+2.3f>z.first&&s<z.second)k=true;if(k)continue;P2 d;P2 p=kenarda(e,s,d),q=kenarda(e,s+2.3f,d);serit(p,q,.18f,YY,WHITE);if(e.s==1){for(int y=-1;y<2;y+=2){P2 n=perp(d)*(y*.2f*M);if((int)(s/4.6f)%2==0)serit(p+n,q+n,.12f,YY,WHITE*.94f);}}}}
 for(auto&s:I){P2 u={cosf(s.aci*PI/180),sinf(s.aci*PI/180)};P2 c={s.x*M,s.y*M};
  if(s.tur=="zebra"){Kenar&e=E[s.k];P2 d;P2 m=kenarda(e,s.s0*M,d);P2 n=perp(d);f W=s.en*M-.8f,b=s.boy*M;int k=max(3,(int)roundf(W/1.05f));for(int i=0;i<k;i++){f v=-W/2+W*(i+.5f)/k;serit(m+n*v-d*(b/2),m+n*v+d*(b/2),W/k*.52f,YY,WHITE);}for(int z=-1;z<2;z+=2){P2 q=m+d*(z*(b/2+.9f));serit(q-n*(W/2),q+n*(W/2),.3f,YY,WHITE);}}
  if(s.tur=="yolver"&&s.k>=0){Kenar&e=E[s.k];P2 d;P2 m=kenarda(e,s.s0*M,d);P2 n=perp(d);f W=s.en*M*.5f-.4f;f y=dot(c-m,n)>0?1:-1;(void)y;for(f v=.3f;v<W*2;v+=.95f)serit(m+n*(v-W),m+n*(min(v+.55f,2*W)-W),.22f,YY,WHITE);}
  if((s.tur=="cift_sari"||s.tur=="tek_sari")&&s.k>=0){Kenar&e=E[s.k];for(f q=s.s0*M;q<s.s1*M-.05f;q+=3){f r=min(q+3,s.s1*M);P2 d,d2;P2 a=kenarda(e,q,d),b=kenarda(e,r,d2);for(int z=0;z<(s.tur=="cift_sari"?2:1);z++){f o=s.yan*(s.d*M-.28f*z);serit(a+perp(d)*o,b+perp(d2)*o,.1f,YY,YEL);}}}
  if(s.tur=="ada"){OBJ++;Fr F{c-u*(s.boy*M/2)-perp(u)*(s.en*M/2),u,perp(u)};box(F,0,s.boy*M,0,s.en*M,.05f,.22f,KERB,LINE,hx(0xb0a69a),KALDIRIM);}}
 // 4) sokak ağaçları, lambalar, park etmiş araçlar
 for(size_t i=0;i<E.size();i++){Kenar&e=E[i];f h=e.s==1?.4f:e.s==2?.3f:e.s==3?.2f:.1f;h*=M;f k=(e.s==1?.1f:e.s==4?.05f:.2f)*M;if(e.s==4)continue;f ag=R(.35f,.95f);int no=0;for(f s=e.t0+7;s<e.L-e.t1-6;s+=R(8.5f,11)){no++;if(kopruUstu(e,s,6))continue;P2 d;P2 p=kenarda(e,s,d);for(int y=-1;y<2;y+=2){P2 n=perp(d)*y;P2 q=p+n*(h+(k>2.4f?1.25f:.8f));if(suda(q))continue;if((no+(y>0))%4==0){koy(GR["lamba"][0],p+n*(h+.5f),n*-1,.92f,-1,-1);continue;}if(k<1.8f)continue;if(CH(ag*.55f)&&!binada(q,1.5f)&&!asfaltta(q))agac(q,7,true);}}
  if(e.s==2){for(int y=-1;y<2;y+=2){f yg=R(.6f,.97f);for(f s=e.t0+11;s<e.L-e.t1-11;s+=R(5.4f,6.4f)){if(kopruUstu(e,s,8)||!CH(yg))continue;bool k2=false;for(auto&z:kes[i])if(s>z.first-6&&s<z.second+6)k2=true;for(auto&z:I)if(z.k==(int)i&&z.yan==y&&(z.tur=="cift_sari")&&s>z.s0*M-2.5f&&s<z.s1*M+2.5f)k2=true;if(k2)continue;P2 d;P2 p=kenarda(e,s,d)+perp(d)*(y*(.3f*M-1.02f));{bool ag=false;int gX=floorf(p.x/GK),gY=floorf(p.z/GK);for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(P2 z:agz[{gX+a,gY+b}])if(len(z-p)<3.4f)ag=true;for(auto&z:I)if(z.tur=="ada"&&len(P2{z.x*M,z.y*M}-p)<z.boy*M/2+3.2f)ag=true;if(ag)continue;}/*soldan akış*/koy(GR["araba"][RI(0,11)],p,perp(d)*(f)y,R(.94f,1.f),-1,-1);}}}}
 // 5) rıhtım ve köprüler
 auto kopruYakin=[&](P2 q,f pay){for(auto&b:B){Kenar&e=E[b.k];for(f s=max(0.f,b.s0*M-10);s<min(e.L,b.s1*M+10);s+=3){P2 d;P2 p=kenarda(e,s,d);if(fabsf(dot(q-p,d))<2.2f&&fabsf(dot(q-p,perp(d)))<b.tabla*M/2+pay)return true;}}return false;};
 for(auto&p:SU){f acc=0;int n=p.size(),say=0;OBJ++;for(int i=0;i<n;i++){P2 a=p[i],b=p[(i+1)%n];f L=len(b-a);if(L<.1f)continue;P2 d=(b-a)*(1/L),dis=perp(d)*-1;if((a.x<8&&b.x<8)||(a.x>143*M-6&&b.x>143*M-6))continue;int m=max(1,(int)roundf(L/2.8f));for(int k=0;k<m;k++){P2 q=a+(b-a)*(k/(f)m),r=a+(b-a)*((k+1)/(f)m),o=(q+r)*.5f;acc+=L/m;if(kopruYakin(o,.6f)||asfaltta(o+dis*.4f))continue;
    Fr F{q,d,dis};f l=L/m;box(F,-.02f,l+.02f,-.1f,.42f,-.25f,.95f,hx(0xb5aa99),STONE,hx(0xd3c9b8),LINE);quad(F.P(-.9f,.4f,.035f),F.P(l+.9f,.4f,.035f),F.P(l+.9f,4.6f,.035f),F.P(-.9f,4.6f,.035f),UP,hx(0xb0a69a),KALDIRIM);
    if(acc>9){acc=0;say++;P2 t=o+dis*2.f;if(!asfaltta(t)&&!binada(t,1.4f)){if(say%3==0)koy(GR["lamba"][0],t,dis,.92f,-1,-1);else agac(t,6,true);}}}}}
 for(auto&b:B){Kenar&e=E[b.k];OBJ++;f hw=b.tabla*M/2;V3 st=hx(0xbcb09c);for(f s=b.s0*M;s<b.s1*M;s+=3){f r=min(s+3,b.s1*M);P2 d,d2;P2 p=kenarda(e,s,d),q=kenarda(e,r,d2);f l=len(q-p);if(l<.1f)continue;P2 u=nrm(q-p);for(int y=-1;y<2;y+=2){Fr F{p+perp(u)*(y*hw),u,perp(u)*(f)y};box(F,-.02f,l+.02f,-.1f,.35f,-.25f,1.05f,st,STONE,hx(0xd8cdba),LINE);box(F,-.02f,l+.02f,-.18f,.43f,.0f,.22f,hx(0xd8cdba),LINE);}}
  int m=max(2,(int)roundf((b.s1-b.s0)*M/18));for(int k=0;k<=m;k++){P2 d;P2 p=kenarda(e,(b.s0+(b.s1-b.s0)*k/m)*M,d);for(int y=-1;y<2;y+=2){Fr F{p+perp(d)*(y*hw),d,perp(d)*(f)y};box(F,-.6f,.6f,-.3f,.6f,-.25f,1.6f,st*1.03f,STONE,hx(0xd8cdba),LINE);V3 c=F.P(0,.15f,1.6f);cyl(c,c+V3{0,1.9f,0},.07f,.05f,5,IRON,LINE);YAPRAK=1;size_t t0=T.size();blob(c+V3{0,2.15f,0},{.26f,.3f,.26f},hx(0xf0dfb0),0);for(size_t z=t0;z<T.size();z++)T[z].m=LAMBA;YAPRAK=0;}}}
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
static void kirAgac(P2 p,f o,int k=-1){if(ozelde(p))return;Orman r;static const int YES[]={0,1,2,3,4,8,9,8,5};r.s=GR["agac"][k>=0?k:CH(.07f)?RI(6,7):YES[RI(0,8)]];r.x=p.x/M;r.y=p.z/M;r.aci=R(0,360);r.olcek=o;OR.push_back(r);}
static vector<Poly> KP;/*kır yolu ve nehir (önizleme)*/static vector<int> KPt;
static void kirBol(V3 a,V3 b,V3 c,V3 col,Mat m,P2 ua,P2 ub,P2 uc){tri(a,b,c,UP,col,m,ua,ub,uc);}
// uzaktaki yerleşimler: var olan kır yolunun üstünde, yan sokaklı küme küme köy ve kasabalar
template<class AT>static void yerlesimler(AT&at,int X0,int Y0,int gx,int gy,f H){
 auto bos=[&](P2 q){int X=lrintf((q.x-X0)/H),Y=lrintf((q.z-Y0)/H);return X>1&&Y>1&&X<gx-2&&Y<gy-2&&at(X,Y)>0;};
 auto isaret=[&](P2 on,P2 e,P2 n,f w,f d,f pay){for(f v=-pay;v<=d+pay;v+=3)for(f u=-w/2-pay;u<=w/2+pay;u+=3){P2 q=on+e*u+n*v;int X=lrintf((q.x-X0)/H),Y=lrintf((q.z-Y0)/H);if(X>=0&&Y>=0&&X<gx&&Y<gy)at(X,Y)=0;}};
 auto rect=[&](P2 on,P2 e,P2 n,f w,f d){for(f v=.5f;v<=d+.1f;v+=min(3.f,d/3))for(f u=-w/2;u<=w/2+.1f;u+=min(3.f,w/3))if(!bos(on+e*u+n*v))return false;return true;};
 struct Sok{Poly p;f y;/*yarı genişlik*/bool ana;};vector<P2> mr;for(auto&k:KE)if(k.tur==2)mr.push_back(k.p);
 struct Aday{int k;f s;};int kur=0,ev=0;for(int t=0;t<6000&&kur<24;t++){int ki=RI(0,KY.size()-1);Poly&yol=KY[ki].p;vector<f> ac={0};for(size_t j=1;j<yol.size();j++)ac.push_back(ac.back()+len(yol[j]-yol[j-1]));f s=R(0,ac.back());auto nok=[&](f s,P2&d){int j=1;while(j+1<(int)ac.size()&&ac[j]<s)j++;d=nrm(yol[j]-yol[j-1]);return yol[j-1]+d*(s-ac[j-1]);};P2 d;P2 c=nok(s,d);if(c.x<X0+110||c.z<Y0+110||c.x>X0+232*14-110||c.z>Y0+222*14-110)continue;
  f ya=1e9;for(P2 q:mr)ya=min(ya,len(q-c));if(ya<300)continue;f sh=1e9;for(auto&a:A)sh=min(sh,len(a.on()-c));if(sh<190)continue;mr.push_back(c);kur++;
  int boy=kur<=5?2:CH(.55f)?1:0;f yari=(KY[ki].s==1?.62f:KY[ki].s==2?.48f:.34f)*M/2;f L=boy==2?150:boy==1?95:55;vector<Sok> so;{Poly m;for(f q=max(0.f,s-L);q<=min(ac.back(),s+L);q+=8){P2 z;m.push_back(nok(q,z));}if(m.size()<3)continue;so.push_back({m,yari,true});}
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
       if(CH(.55f)){P2 t=F.p(R(-h,h),dd+R(4,7));if(bos(t))kirAgac(t,R(.6f,1.f));}if(CH(.3f)){P2 t=F.p(h+1.2f,-1);if(bos(t)&&boy){koy(GR["araba"][RI(0,11)],t+V*3.f,U,1,-1,-1);Y.back().tx=-1;}}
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
 // çiftlik avluları
 for(P2 c:CF){if(suYakin(c,18))continue;OBJ++;int n=18;V3 col=hx(0xb09b7a);f fz=R(0,9);auto rr=[&](int i){f a=i*2*PI/n;return 21+5*n2(cosf(a)*1.5f+fz,sinf(a)*1.5f+fz,5);};for(int i=0;i<n;i++){f a=i*2*PI/n,b=(i+1)*2*PI/n;tri({c.x,.04f,c.z},{c.x+cosf(a)*rr(i),.04f,c.z+sinf(a)*rr(i)},{c.x+cosf(b)*rr((i+1)%n),.04f,c.z+sinf(b)*rr((i+1)%n)},UP,col,PARKET);}daire(c,26);
  if(CH(.6f)){P2 q=c+P2{R(-9,9),R(-9,9)};V3 o={q.x,0,q.z};OBJ++;cyl(o,o+V3{0,8.5f,0},1.9f,1.9f,14,hx(0xa9b0ae),PLAIN);cyl(o+V3{0,8.5f,0},o+V3{0,10,0},2.f,.2f,14,hx(0x8b9294),PLAIN);}}
 auto yapi=[&](const string&g,int k,P2 orta,f aci,f olc){auto&s=SB[GR[g][k%GR[g].size()]];f a=(aci+90)*PI/180;P2 yo={cosf(a),sinf(a)};koy(GR[g][k%GR[g].size()],orta+yo*(s.d*olc/2),yo,olc,-1,-1);Y.back().tx=-1;daire(orta,max(s.w,s.d)*olc*.6f+3);};
 for(auto&k:CY){if(suYakin(k.p,8))continue;if(k.tur==0)yapi("ev",RI(4,13),k.p,k.aci,1.05f);else if(k.tur==3)yapi("sundurma",RI(0,2),k.p,k.aci,1);else yapi("ahir",k.tur==1?RI(0,7):CH(.6f)?3+4*RI(0,1):RI(0,7),k.p,k.aci,k.tur==1?1.05f:.95f);}
 for(auto&k:KE){if(suYakin(k.p,7))continue;if(k.tur==2)yapi("kilise",0,k.p,k.aci,.72f);else yapi("ev",k.tur?RI(0,5):RI(3,13),k.p,k.aci,k.tur?R(.86f,.96f):1);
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
 for(auto&r:KY)for(size_t j=0;j+1<r.p.size();j++){P2 z=r.p[j+1]-r.p[j];f L=len(z);P2 e=z*(1/L);for(f s=R(5,30);s<L;s+=R(16,40)){P2 q=r.p[j]+e*s+perp(e)*((CH(.5f)?1:-1)*R(7.5f,10));int X=(q.x-X0)/H,Y=(q.z-Y0)/H;if(X<1||Y<1||X>=gx-1||Y>=gy-1||tr[(size_t)Y*gx+X]||suYakin(q,4))continue;if(q.x>0&&q.x<144*M&&q.z>0&&q.z<134*M&&asfaltta(q))continue;if(binada(q,3))continue;if(bos(q,7))kirAgac(q,R(.8f,1.2f));}}
 // mezarlık: çim, yol, duvar boyu ağaç
 for(auto&p0:MEZAR){Poly p=p0;while(p.size()>2&&len(p[0]-p.back())<.02f)p.pop_back();if(p.size()<3)continue;if(alan(p)<0)reverse(p.begin(),p.end());OBJ++;cokUcgen(p,.03f,hx(0x76845a),GRASS);int n=p.size();for(int i=0;i<n;i++){P2 a=p[i],b=p[(i+1)%n];f L=len(b-a);if(L<3)continue;P2 e=nrm(b-a);for(f s=R(2,6);s<L;s+=R(8,14))kirAgac(a+e*s+perp(e)*2.4f,R(.8f,1.1f));}}
 CV.insert(CV.end(),T.begin(),T.end());fprintf(stderr,"kır: çevre üçgen %zu, ağaç %zu (koru %d)\n",T.size(),OR.size(),koru);T.clear();}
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
 w.v((int32_t)v.size());for(int k=0;k<3;k++)for(auto&z:v)w.v(z.p[k]);for(int k=0;k<3;k++)for(auto&z:v)w.v(z.n[k]);for(int k=0;k<3;k++)for(auto&z:v)w.v(z.c[k]);for(int k=0;k<2;k++)for(auto&z:v)w.v(z.u[k]);for(auto&z:v)w.v(z.m);for(auto&z:v)w.v(z.s);
 for(int m=0;m<7;m++){w.v((int32_t)ix[m].size());int son=0;for(int i:ix[m]){w.v((int32_t)(i-son));son=i;}}}
static void metin(Yaz&w,const string&s){w.v((uint8_t)s.size());fwrite(s.data(),1,s.size(),w.g);}
static void yaz(const char*yol){Yaz w{fopen(yol,"wb")};fwrite("HDS2",1,4,w.g);w.v((int32_t)A.size());w.v((int32_t)SB.size());for(auto&s:SB){metin(w,s.ad);w.v(s.w);w.v(s.d);w.v(s.h);
  for(int l=0;l<3;l++){auto t=s.lod[l];/*Unity: ön yüz +Z, yukarı +Y (x,z) → (−x,−z)*/for(auto&q:t)for(int k=0;k<3;k++){q.p[k].x*=-1;q.p[k].z*=-1;q.n[k].x*=-1;q.n[k].z*=-1;}meshYaz(w,t,{0,0,0});}}
 w.v((int32_t)Y.size());for(auto&y:Y){w.v((int16_t)y.s);w.v(y.x);w.v(y.y);w.v(y.aci);w.v(y.olcek);w.v((int16_t)y.tx);w.v((int16_t)y.ty);w.v((int16_t)y.a0);w.v((int16_t)y.a1);}
 const f PB=8*M;map<pair<int,int>,vector<Tri>> pr;for(auto&t:CV){V3 c=(t.p[0]+t.p[1]+t.p[2])*(1/3.f);pr[{(int)floorf(c.x/PB),(int)floorf(c.z/PB)}].push_back(t);}w.v((int32_t)pr.size());for(auto&k:pr){f x=(k.first.first+.5f)*PB,z=(k.first.second+.5f)*PB;w.v(x/M);w.v(z/M);meshYaz(w,k.second,{x,0,z});}w.v((int32_t)OR.size());for(auto&o:OR){w.v(o.s);w.v(o.x);w.v(o.y);w.v(o.aci);w.v(o.olcek);}fclose(w.g);}
// ------------------------------------------------------------------ önizleme
void renderAll(const char*);
static void onizle(const char*yol){f tx=atof(getenv("TX")),tz=atof(getenv("TZ"));f r=getenv("RR")?atof(getenv("RR")):260;int zl=getenv("ZL")?atoi(getenv("ZL")):0;T.clear();OBJ=100000;
 for(auto&t:CV){P2 c={t.p[0].x-tx,t.p[0].z-tz};if(len(c)<r)T.push_back(t);}
 auto kat=[&](Poly p,f y,V3 c,Mat m){OBJ++;if(len(p[0]-P2{tx,tz})<r+120)cokUcgen(p,y,c,m);};for(auto&c:C)kat(c.p,c.t==0?.042f:c.t==1?.048f:c.t==2?.084f:c.t==3?.081f:.09f,c.t<2?hx(0xb0a69a):c.t==3?hx(0x8f8576):hx(0x5d5a63),c.t<2?KALDIRIM:c.t==3?PAVE:ASFALT);
 for(auto&s:SU)cokUcgen(s,.02f,hx(0x5f8086),WATER);
 for(int i=-60;i<60;i++)for(int j=-60;j<60;j++){f x=tx+i*30,z=tz+j*30;quad({x,-.02f,z},{x+30,-.02f,z},{x+30,-.02f,z+30},{x,-.02f,z+30},UP,hx(0x7f8c5c),GRASS);}
 for(size_t i=0;i<KP.size();i++)kat(KP[i],KPt[i]==WATER?.018f:.07f,KPt[i]==WATER?hx(0x5f8086):KPt[i]==ASFALT?hx(0x5d5a63):hx(0xb3a384),(Mat)KPt[i]);
 auto Y2=Y;for(auto&o:OR){Yer y;y.s=o.s;y.x=o.x;y.y=o.y;y.aci=o.aci;y.olcek=o.olcek;Y2.push_back(y);}
 int say=0;for(auto&y:Y2){P2 o={y.x*M,y.y*M};if(len(o-P2{tx,tz})>r)continue;say++;P2 yo={cosf(y.aci*PI/180),sinf(y.aci*PI/180)},V=yo*-1,U={V.z,-V.x};OBJ+=40;for(auto t:SB[y.s].lod[zl]){for(int k=0;k<3;k++){V3 p=t.p[k]*y.olcek;P2 q=o+U*p.x+V*p.z;t.p[k]={q.x,p.y,q.z};V3 n=t.n[k];P2 m=U*n.x+V*n.z;t.n[k]={m.x,n.y,m.z};}t.o+=OBJ;T.push_back(t);}}
 for(auto&t:T)for(auto&p:t.p){p.x-=tx;p.z-=tz;}fprintf(stderr,"önizleme: %d nesne, %zu üçgen\n",say,T.size());unsetenv("TX");unsetenv("TZ");renderAll(yol);}
int main(int ac,char**av){oku(av[1]);ico();sablonlar();rs=20261223ull*88172645463325252ull;for(int i=0;i<20;i++)R();ozelYapilar();rs=77ull*88172645463325252ull;for(int i=0;i<20;i++)R();binalar();ayaklar();int nb=Y.size();cevre();kir();
 size_t u[3]={0,0,0};for(auto&y:Y)for(int l=0;l<3;l++)u[l]+=SB[y.s].lod[l].size();fprintf(stderr,"şablon %zu, bina %d, toplam yerleşim %zu, çevre üçgen %zu, bütün şehir LOD0/1/2 üçgen %zu %zu %zu\n",SB.size(),nb,Y.size(),CV.size(),u[0],u[1],u[2]);
 for(auto&s:SB){V3 o[3];f y[3];for(int l=0;l<3;l++){V3 c={0,0,0};f a=0;y[l]=0;for(auto&t:s.lod[l]){V3 k=cross(t.p[1]-t.p[0],t.p[2]-t.p[0]);f w=sqrtf(dot(k,k));c=c+t.c*w;a+=w;for(auto&p:t.p)y[l]=max(y[l],p.y);}o[l]=c*(1/a);}for(int l=1;l<3;l++){V3 d=o[l]-o[0];if(sqrtf(dot(d,d))>.09f||fabsf(y[l]-y[0])>2.2f)fprintf(stderr,"  UYARI %s LOD%d renk farkı %.2f boy %.1f/%.1f\n",s.ad.c_str(),l,sqrtf(dot(d,d)),y[l],y[0]);}}
 map<string,array<size_t,4>> gs;for(auto&s:SB){auto&g=gs[s.grup];g[3]++;for(int l=0;l<3;l++)g[l]+=s.lod[l].size();}for(auto&g:gs)fprintf(stderr,"  %s: %zu şablon, ort. %zu / %zu / %zu üçgen\n",g.first.c_str(),g.second[3],g.second[0]/g.second[3],g.second[1]/g.second[3],g.second[2]/g.second[3]);
 for(auto&b:konSay)fprintf(stderr,"  %s: %d kondu, %d boş\n",b.first.c_str(),b.second,bosSay[b.first]);if(string(av[2])!="-")yaz(av[2]);if(ac>3)onizle(av[3]);}
