// Hedef şehir üreticisi: oyunun kendi arsa / yol verisinden (veri.txt) örnek şehrin görünümünde
//  1) bina, ağaç, araç, lamba şablonları (3 LOD), 2) bunların yerleşimi, 3) sabit çevre mesh'i (bahçe, bordür, yol çizgisi, rıhtım, köprü, park)
// üretir ve tek ikili dosyaya yazar (hedef_sehir.bytes, gzip'siz; paketle.py sıkıştırır). İkinci iş: aynı veriden önizleme resmi.
//   ./uret veri.txt cikti.ham              → veri
//   TX=.. TZ=.. DI=.. PI=.. ./uret veri.txt - resim.ppm → önizleme (TX, TZ metre = kare × 14)
#include "yapilar.h"
vector<Tri> T;int OBJ=1;bool NS=false;int LOD=0,YAPRAK=0;f PITCH=47,DIST=330,FOVS=23.f;
bool inWater(P2){return false;}V3 groundCol(P2){return{1,1,1};}
static const f M=14.f;static const f PI=3.14159265f;
struct Arsa{string tur;int k,yan;f s0,s1,x,y,aci,en,derin,geri,bina;int tx,ty,kose,es;f ex,ey;P2 on()const{return{x*M,y*M};}P2 yon()const{return{cosf(aci*PI/180),sinf(aci*PI/180)};}};
struct Kenar{int s;f t0,t1,L;vector<pair<f,f>> kop;Poly p;vector<f> a;/*yay*/};
struct Cok{int t;Poly p;P2 mn,mx;};struct Isaret{string tur;int k,yan;f s0,s1,d,x,y,aci,en,boy;};struct Kopru{int k;f s0,s1,tabla;int sinif;};
static vector<Arsa> A;static vector<Kenar> E;static vector<Cok> C;static vector<Isaret> I;static vector<Kopru> B;static vector<Poly> SU,PARK,RAY,MEZAR;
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
  if(w=="RAY"||w=="MEZAR"){int m;g>>m;Poly p(m);for(auto&q:p){g>>q.x>>q.z;q=q*M;}(w=="RAY"?RAY:MEZAR).push_back(p);}
  if(w=="SU"||w=="PARK"){int m;g>>m;Poly p=P(m);if(alan(p)<0)reverse(p.begin(),p.end());(w=="SU"?SU:PARK).push_back(p);}}}}
// ------------------------------------------------------------------ şablonlar
struct Sablon{string ad;string grup;f w,d,h;int uc;/*0 ara,1 sol uç,2 sağ uç,3 ayrık*/int aile;vector<Tri> lod[3];};
static vector<Sablon> SB;static map<string,vector<int>> GR;
template<class Fn>static int sablon(string grup,f w,f d,int uc,int aile,uint64_t tohum,Fn fn){Sablon s;s.grup=grup;s.w=w;s.d=d;s.uc=uc;s.aile=aile;char b[64];sprintf(b,"%s_%02zu",grup.c_str(),GR[grup].size());s.ad=b;
 for(int l=0;l<3;l++){T.clear();obs.clear();LOD=l;BLB=0;APT=aile;OBJ=1;rs=tohum*0x9E3779B97F4A7C15ull^88172645463325252ull;for(int i=0;i<20;i++)R();Fr F{{-w/2,0},{1,0},{0,1}};fn(F);s.lod[l]=T;}
 s.h=0;for(auto&t:s.lod[0])for(auto&p:t.p)s.h=max(s.h,p.y);T.clear();LOD=0;GR[grup].push_back(SB.size());SB.push_back(s);return SB.size()-1;}
static void depo(const Fr&F,f w,f d,int k){OBJ++;V3 wl=k%3==0?pick(REDB):k%3==1?hx(0x9aa3a6):hx(0xc9bda6);Mat wm=k%3==0?BRICK:STUCCO;f h=R(6,8);box(F,0,w,0,d,0,h,wl,wm,hx(0xa19c9b),FLAT);V3 rf=k%2?hx(0x7d8089):hx(0x8c8078);
 int n=max(2,(int)roundf(w/7));f s=w/n;for(int i=0;i<n;i++){f a=i*s,b=a+s,y=h+s*.32f;if(k%2){quad(F.P(a,0,h),F.P(a,d,h),F.P(b,d,y),F.P(b,0,y),UP,rf,SLATE);quad(F.P(b,0,h),F.P(b,d,h),F.P(b,d,y),F.P(b,0,y),F.u3(),hx(0x93a8b3),GLASS);for(int z=0;z<2;z++)tri(F.P(a,z?d:0,h),F.P(b,z?d:0,h),F.P(b,z?d:0,y),F.v3()*(z?1:-1),wl,wm,{a,h},{b,h},{b,y});}
  else{f m=(a+b)/2;quad(F.P(a,-.2f,h),F.P(a,d+.2f,h),F.P(m,d+.2f,y),F.P(m,-.2f,y),UP-F.u3()*.5f,rf,SLATE);quad(F.P(b,-.2f,h),F.P(b,d+.2f,h),F.P(m,d+.2f,y),F.P(m,-.2f,y),UP+F.u3()*.5f,rf,SLATE);for(int z=0;z<2;z++)tri(F.P(a,z?d:0,h),F.P(b,z?d:0,h),F.P(m,z?d:0,y),F.v3()*(z?1:-1),wl,wm,{a,h},{b,h},{m,y});}}
 Face X[4]={mkFace(F.p(0,0),F.U,F.V*-1),mkFace(F.p(0,d),F.U,F.V),mkFace(F.p(0,0),F.V,F.U*-1),mkFace(F.p(w,0),F.V,F.U)};for(int z=0;z<4;z++){f l=z<2?w:d;int m=max(1,(int)(l/4.5f));for(int i=0;i<m;i++){f u=l*(i+.5f)/m;if(z==0&&i%2==0){box(X[z].F,u-1.7f,u+1.7f,-.1f,0,0,3.6f,TRIM*.9f,LINE);V3 c=pick(SHOP);quad(X[z].F.P(u-1.5f,-.13f,.05f),X[z].F.P(u+1.5f,-.13f,.05f),X[z].F.P(u+1.5f,-.13f,3.4f),X[z].F.P(u-1.5f,-.13f,3.4f),X[z].F.v3()*-1,c,WOOD);}else window(X[z],u-1.3f,h-2.6f,2.6f,1.4f,2);}}}
static void avm(const Fr&F,f w,f d,int k){OBJ++;f h=R(9,12);V3 wl=k%2?hx(0xd9cbb0):hx(0xb0674e);Mat wm=k%2?STUCCO:BRICK;box(F,0,w,0,d,0,h,wl,wm,hx(0xa19c9b),FLAT);V3 sc=SHOP[(k*3+1)%8];for(int s=0;s<4;s++){f l=s<2?w:d;Face X=s==0?mkFace(F.p(0,0),F.U,F.V*-1):s==1?mkFace(F.p(0,d),F.U,F.V):s==2?mkFace(F.p(0,0),F.V,F.U*-1):mkFace(F.p(w,0),F.V,F.U);box(X.F,0,l,-.1f,.3f,h,h+.9f,wl,wm,TRIM,LINE);int n=max(2,(int)(l/3.4f));
  for(int i=0;i<n;i++){f u0=l*i/n+.25f,uw=l/n-.5f;quad(X.F.P(u0,-.05f,.3f),X.F.P(u0+uw,-.05f,.3f),X.F.P(u0+uw,-.05f,3.2f),X.F.P(u0,-.05f,3.2f),X.F.v3()*-1,CH(.5f)?hx(0xdcae68):glassC(),EMIT);window(X,u0+.2f,5,uw-.4f,h-6.2f,2);}box(X.F,.1f,l-.1f,-.35f,0,3.3f,4.2f,sc,LINE);if(s==0){V3 ac=AWC[k%6];quad(X.F.P(.3f,-.1f,3.3f),X.F.P(l-.3f,-.1f,3.3f),X.F.P(l-.3f,-2,2.6f),X.F.P(.3f,-2,2.6f),UP,ac,AWN);}}
 f gw=w*.36f;box(F,w/2-gw/2,w/2+gw/2,d*.15f,d*.85f,h,h+.6f,TRIM,LINE);quad(F.P(w/2-gw/2,d*.15f,h+.6f),F.P(w/2-gw/2,d*.85f,h+.6f),F.P(w/2,d*.85f,h+gw*.4f),F.P(w/2,d*.15f,h+gw*.4f),UP-F.u3()*.5f,hx(0x93a8b3),GLASS);quad(F.P(w/2+gw/2,d*.15f,h+.6f),F.P(w/2+gw/2,d*.85f,h+.6f),F.P(w/2,d*.85f,h+gw*.4f),F.P(w/2,d*.15f,h+gw*.4f),UP+F.u3()*.5f,hx(0x93a8b3),GLASS);
 for(int z=0;z<2;z++)tri(F.P(w/2-gw/2,z?d*.85f:d*.15f,h+.6f),F.P(w/2+gw/2,z?d*.85f:d*.15f,h+.6f),F.P(w/2,z?d*.85f:d*.15f,h+gw*.4f),F.v3()*(z?1:-1),TRIM,PLAIN);}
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
 sablon("kilise",11,24,3,0,790,[&](const Fr&F){church(F);});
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
 for(int i=0;i<n;i++){if(bit[i])continue;Arsa&a=A[i];bool serit=a.tur=="carsi"||a.tur=="teras"||a.tur=="park_teras"||a.tur=="mews";
  if(serit){int j=i+1;while(j<n){Arsa&p=A[j-1],&q=A[j];f da=fabsf(remainderf(q.aci-p.aci,360));if(q.tur!=p.tur||q.k!=p.k||q.yan!=p.yan||fabsf(q.s0-p.s1)>.05f||da>4)break;j++;}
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
   if(a.es>=0&&a.es<n){if(a.es<i)continue;Arsa&b=A[a.es];bit[a.es]=1;int al=RI(0,5);f hw=min(min(a.en,b.en)-.9f,8.2f);if(hw<4.6f)hw=min(a.en,b.en);bool ok=false;for(int t=0;t<6&&!ok;t++){int f0=(al+t)%6;for(int z=0;z<2;z++){Arsa&h=z?b:a;P2 bo=P2{a.ex*M,a.ey*M};P2 di=h.on()-bo;if(len(di)<.1f)continue;di=nrm(di);P2 hy=h.yon();P2 hV=hy*-1,hU={hV.z,-hV.x};int uc=dot(di,hU)>0?2:1;int q=enYakin("ikiz",hw,min(a.bina,b.bina)+.8f,[&](const Sablon&x){return x.aile==f0&&x.uc==uc;},1.3f);if(q<0)break;koy(q,bo+di*(hw/2)-hy*h.geri,hy,hw/SB[q].w,z?a.es:i,z?a.es:i,h.tx,h.ty);ok=true;}}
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
static bool binada(P2 q,f pay){auto it=ayz.find({(int)floorf(q.x/GK),(int)floorf(q.z/GK)});if(it==ayz.end())return false;for(int i:it->second){auto&k=AY[i];P2 d=q-k.c;if(fabsf(dot(d,k.U))<k.a+pay&&fabsf(dot(d,k.V))<k.b+pay)return true;}return false;}
static void ayaklar(){for(auto&y:Y){auto&s=SB[y.s];if(s.grup=="agac"||s.grup=="araba"||s.grup=="lamba")continue;P2 yo={cosf(y.aci*PI/180),sinf(y.aci*PI/180)};P2 V=yo*-1,U={V.z,-V.x};f d=s.d*y.olcek;AY.push_back({P2{y.x*M,y.y*M}+V*(d/2),U,V,s.w*y.olcek/2,d/2});int i=AY.size()-1;f r=hypotf(AY[i].a,AY[i].b)+3;for(int gx=floorf((AY[i].c.x-r)/GK);gx<=floorf((AY[i].c.x+r)/GK);gx++)for(int gy=floorf((AY[i].c.z-r)/GK);gy<=floorf((AY[i].c.z+r)/GK);gy++)ayz[{gx,gy}].push_back(i);}}
static vector<P2> agacP;static map<pair<int,int>,vector<P2>> agz;
static bool agac(P2 p,f araBosluk,bool kucuk){int gx=floorf(p.x/GK),gy=floorf(p.z/GK);for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(P2 q:agz[{gx+a,gy+b}])if(len(p-q)<araBosluk)return false;agz[{gx,gy}].push_back(p);int k=CH(.1f)?RI(6,9):kucuk?RI(0,3):RI(0,7);f an=R(0,6.28f);koy(GR["agac"][k],p,{cosf(an),sinf(an)},kucuk?R(.72f,.95f):R(.85f,1.15f),-1,-1);return true;}
static void serit(P2 a,P2 b,f w,f y,V3 c,Mat m=PLAIN){P2 d=b-a;f L=len(d);if(L<.02f)return;d=nrm(d);P2 n=perp(d);quad({a.x+n.x*w/2,y,a.z+n.z*w/2},{b.x+n.x*w/2,y,b.z+n.z*w/2},{b.x-n.x*w/2,y,b.z-n.z*w/2},{a.x-n.x*w/2,y,a.z-n.z*w/2},UP,c,m);}
static const V3 WHITE=hx(0xe6dfd0),YEL=hx(0xb8984f),KERB=hx(0xcfc5b4);
static vector<Tri> CV;// sabit çevre
static void cokUcgen(const Poly&p0,f y,V3 c,Mat m){Poly p=p0;if(alan(p)<0)reverse(p.begin(),p.end());vector<int> v(p.size());iota(v.begin(),v.end(),0);int g=0;while(v.size()>2&&g++<20000){bool k=false;int n=v.size();for(int i=0;i<n;i++){P2 a=p[v[(i+n-1)%n]],b=p[v[i]],d=p[v[(i+1)%n]];f cr=(b.x-a.x)*(d.z-a.z)-(b.z-a.z)*(d.x-a.x);if(cr<=1e-6f){if(cr>-1e-6f){v.erase(v.begin()+i);k=true;break;}continue;}
   bool ic=false;for(int j:v){P2 q=p[j];if(len(q-a)<1e-4f||len(q-b)<1e-4f||len(q-d)<1e-4f)continue;auto S=[](P2 a,P2 b,P2 c){return(b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x);};if(S(a,b,q)>=0&&S(b,d,q)>=0&&S(d,a,q)>=0){ic=true;break;}}if(ic)continue;
   tri({a.x,y,a.z},{b.x,y,b.z},{d.x,y,d.z},UP,c,m,a,b,d);v.erase(v.begin()+i);k=true;break;}if(!k)break;}}
// 7) boş arazi: yolun, kaldırımın, binanın, suyun dışında kalan her yer çim ve ağaç; şehir meydanı taş döşeli
static void acikAlan(){const f H=2.f;int gx=145*M/H,gy=135*M/H;vector<f> d((size_t)gx*gy,1e4f);auto at=[&](int x,int y)->f&{return d[(size_t)y*gx+x];};
 auto dol=[&](const Poly&p){P2 mn={1e9,1e9},mx={-1e9,-1e9};for(P2 q:p){mn={min(mn.x,q.x),min(mn.z,q.z)};mx={max(mx.x,q.x),max(mx.z,q.z)};}for(int y=max(0,(int)(mn.z/H));y<=min(gy-1,(int)(mx.z/H)+1);y++)for(int x=max(0,(int)(mn.x/H));x<=min(gx-1,(int)(mx.x/H)+1);x++)if(icinde(p,{x*H,y*H}))at(x,y)=0;};
 for(auto&c:C)dol(c.p);for(auto&p:SU)dol(p);for(auto&p:PARK)dol(p);for(auto&p:MEZAR)if(p.size()>2)dol(p);for(auto&k:AY){Poly p;for(int i=0;i<4;i++)p.push_back(k.c+k.U*((i==0||i==3)?-k.a:k.a)+k.V*(i<2?-k.b:k.b));dol(p);}
 for(auto&p:RAY)for(size_t i=0;i+1<p.size();i++){P2 e=p[i+1]-p[i];f L=len(e);for(f s=0;s<L;s+=1.5f){P2 q=p[i]+e*(s/L);for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){int X=q.x/H+x,Y=q.z/H+y;if(X>=0&&Y>=0&&X<gx&&Y<gy)at(X,Y)=0;}}}
 for(int k=0;k<2;k++){for(int y=1;y<gy;y++)for(int x=1;x<gx-1;x++)at(x,y)=min({at(x,y),at(x-1,y)+H,at(x,y-1)+H,at(x-1,y-1)+H*1.414f,at(x+1,y-1)+H*1.414f});for(int y=gy-2;y>=0;y--)for(int x=gx-2;x>0;x--)at(x,y)=min({at(x,y),at(x+1,y)+H,at(x,y+1)+H,at(x+1,y+1)+H*1.414f,at(x-1,y+1)+H*1.414f});}
 // şehir sınırı: arsaya / asfalta uzak yer kırdır
 vector<char> ic((size_t)gx*gy,0);for(auto&a:A){P2 q=a.on();int r=42/H,X=q.x/H,Y=q.z/H;for(int y=-r;y<=r;y++)for(int x=-r;x<=r;x++)if(x*x+y*y<r*r&&X+x>=0&&Y+y>=0&&X+x<gx&&Y+y<gy)ic[(size_t)(Y+y)*gx+X+x]=1;}
 P2 my={69*M,70*M};const f E0=1.2f;auto F=[&](int x,int y){return ic[(size_t)y*gx+x]?at(x,y)-E0:-1.f;};OBJ++;
 for(int y=0;y+1<gy;y++)for(int x=0;x+1<gx;x++){f v[4]={F(x,y),F(x+1,y),F(x+1,y+1),F(x,y+1)};if(v[0]<=0&&v[1]<=0&&v[2]<=0&&v[3]<=0)continue;P2 p[4]={{x*H,y*H},{x*H+H,y*H},{x*H+H,y*H+H},{x*H,y*H+H}};bool mey=len(p[0]-my)<48;if(v[0]>0&&v[1]>0&&v[2]>0&&v[3]>0){int z=1;while(z<5&&x+z+1<gx&&F(x+z+1,y)>0&&F(x+z+1,y+1)>0&&(len(P2{(x+z)*H,y*H}-my)<48)==mey)z++;f yk=.022f,X1=(x+z)*H;V3 c=mey?hx(0xc4b8a4):hx(0x7f8c5c);Mat mm=mey?KALDIRIM:GRASS;tri({p[0].x,yk,p[0].z},{X1,yk,p[0].z},{X1,yk,p[2].z},UP,c,mm);tri({p[0].x,yk,p[0].z},{X1,yk,p[2].z},{p[0].x,yk,p[2].z},UP,c,mm);x+=z-1;continue;}vector<P2> o;for(int i=0;i<4;i++){int j=(i+1)%4;if(v[i]>0)o.push_back(p[i]);if((v[i]>0)!=(v[j]>0))o.push_back(p[i]+(p[j]-p[i])*(v[i]/(v[i]-v[j])));}
  f yk=.022f;for(size_t i=1;i+1<o.size();i++)tri({o[0].x,yk,o[0].z},{o[i].x,yk,o[i].z},{o[i+1].x,yk,o[i+1].z},UP,mey?hx(0xc4b8a4):hx(0x7f8c5c),mey?KALDIRIM:GRASS,o[0],o[i],o[i+1]);}
 for(int k=0;k<26000;k++){int x=RI(2,gx-3),y=RI(2,gy-3);if(F(x,y)<2.2f)continue;P2 q={x*H+R(-.9f,.9f),y*H+R(-.9f,.9f)};if(len(q-my)<48)continue;if(fb2(q.x*.03f,q.z*.03f,51)<.42f)continue;agac(q,F(x,y)>7?6.5f:5.4f,F(x,y)<4);}
 // meydan: çeşme, ağaç halkası, banklar
 {V3 o={my.x,0,my.z};V3 st=hx(0xcfc4b0);OBJ++;f q=4.2f;cyl(o,o+V3{0,.6f,0},q,q,32,st,PLAIN);cyl(o+V3{0,.6f,0},o+V3{0,.62f,0},q-.45f,q-.45f,32,hx(0x86a3aa),PLAIN);cyl(o+V3{0,.6f,0},o+V3{0,2.6f,0},.6f,.35f,12,st,PLAIN);cyl(o+V3{0,2.f,0},o+V3{0,2.4f,0},.6f,1.9f,18,st,PLAIN);cyl(o+V3{0,2.6f,0},o+V3{0,4.4f,0},.22f,.1f,10,hx(0x5f7a70),PLAIN);
  for(int i=0;i<16;i++){f a=(i+.5f)*PI/8;P2 dd={cosf(a),sinf(a)};if(i%2==0){Fr F{my+dd*8.5f,perp(dd),dd};OBJ++;box(F,-1.f,1.f,-.25f,.25f,.42f,.52f,hx(0x8a5f3e),WOOD);box(F,-1.f,1.f,.22f,.3f,.52f,1,hx(0x8a5f3e),WOOD);}P2 t=my+dd*19.f;if(!binada(t,2)&&!asfaltta(t)){Fr G{t,dd,perp(dd)};box(G,-1,1,-1,1,0,.3f,st,STONE,hx(0x7f8c5c),GRASS);agac(t,4,true);}}}}
static void cevre(){LOD=0;T.clear();
 for(size_t i=0;i<C.size();i++)if(C[i].t>=2)for(int gx=floorf(C[i].mn.x/GK);gx<=floorf(C[i].mx.x/GK);gx++)for(int gy=floorf(C[i].mn.z/GK);gy<=floorf(C[i].mx.z/GK);gy++)gz[{gx,gy}].push_back(i);
 const f YB=.03f,YY=.105f;// arsa zemini, yol boyası (asfalt 0.084)
 // 1) arsa zeminleri, çitler, ön bahçe
 for(size_t i=0;i<A.size();i++){Arsa&a=A[i];OBJ++;P2 yo=a.yon(),V=yo*-1,U={V.z,-V.x};Fr F{a.on()-U*(a.en/2),U,V};f w=a.en,g=a.geri,b=g+a.bina,D=a.derin;bool ev=a.tur=="teras"||a.tur=="ikiz"||a.tur=="villa"||a.tur=="park_villa"||a.tur=="ucra"||a.tur=="park_teras";if(w<2.5f||D<2.5f)continue;
  V3 tas=hx(0xb9ab96);auto Q=[&](f u0,f u1,f v0,f v1,V3 c,Mat m,f YB=.03f){int n=max(1,(int)ceilf((v1-v0)/5));for(int k=0;k<n;k++){f a0=v0+(v1-v0)*k/n,a1=v0+(v1-v0)*(k+1)/n;quad(F.P(u0,a0,YB),F.P(u1,a0,YB),F.P(u1,a1,YB),F.P(u0,a1,YB),UP,c,m,{u0,a0});}};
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
 OBJ++;for(auto&c:C){if(c.t<2)continue;f yn=alan(c.p)>0?-1:1;int n=c.p.size();for(int i=0;i<n;i++){P2 a=c.p[i],b=c.p[(i+1)%n];f L=len(b-a);if(L<.05f)continue;P2 d=(b-a)*(1/L),dis=perp(d)*yn;int m=max(1,(int)ceilf(L/2.5f));for(int k=0;k<m;k++){P2 p=a+(b-a)*(k/(f)m),q=a+(b-a)*((k+1)/(f)m);if(asfaltta((p+q)*.5f+dis*.12f))continue;P2 p1=p+dis*.3f,q1=q+dis*.3f;f y=.15f;quad({p.x,y,p.z},{q.x,y,q.z},{q1.x,y,q1.z},{p1.x,y,p1.z},UP,KERB,LINE);quad({p.x,.07f,p.z},{q.x,.07f,q.z},{q.x,y,q.z},{p.x,y,p.z},V3{-dis.x,0,-dis.z},KERB*.74f,LINE);}}}
 // 3) yol çizgileri
 vector<vector<pair<f,f>>> kes(E.size());for(auto&s:I)if(s.k>=0&&s.tur=="zebra")kes[s.k].push_back({s.s0*M-3.4f,s.s0*M+3.4f});
 for(size_t i=0;i<E.size();i++){Kenar&e=E[i];if(e.s>3)continue;for(f s=e.t0+4;s+2.3f<e.L-e.t1-4;s+=4.6f){bool k=false;for(auto&z:kes[i])if(s+2.3f>z.first&&s<z.second)k=true;if(k)continue;P2 d;P2 p=kenarda(e,s,d),q=kenarda(e,s+2.3f,d);serit(p,q,.18f,YY,WHITE);if(e.s==1){for(int y=-1;y<2;y+=2){P2 n=perp(d)*(y*.2f*M);if((int)(s/4.6f)%2==0)serit(p+n,q+n,.12f,YY,WHITE*.94f);}}}}
 for(auto&s:I){P2 u={cosf(s.aci*PI/180),sinf(s.aci*PI/180)};P2 c={s.x*M,s.y*M};
  if(s.tur=="zebra"){Kenar&e=E[s.k];P2 d;P2 m=kenarda(e,s.s0*M,d);P2 n=perp(d);f W=s.en*M-.8f,b=s.boy*M;int k=max(3,(int)roundf(W/1.05f));for(int i=0;i<k;i++){f v=-W/2+W*(i+.5f)/k;serit(m+n*v-d*(b/2),m+n*v+d*(b/2),W/k*.52f,YY,WHITE);}for(int z=-1;z<2;z+=2){P2 q=m+d*(z*(b/2+.9f));serit(q-n*(W/2),q+n*(W/2),.3f,YY,WHITE);}}
  if(s.tur=="yolver"&&s.k>=0){Kenar&e=E[s.k];P2 d;P2 m=kenarda(e,s.s0*M,d);P2 n=perp(d);f W=s.en*M*.5f-.4f;f y=dot(c-m,n)>0?1:-1;(void)y;for(f v=.3f;v<W*2;v+=.95f)serit(m+n*(v-W),m+n*(min(v+.55f,2*W)-W),.22f,YY,WHITE);}
  if((s.tur=="cift_sari"||s.tur=="tek_sari")&&s.k>=0){Kenar&e=E[s.k];for(f q=s.s0*M;q<s.s1*M-.05f;q+=3){f r=min(q+3,s.s1*M);P2 d,d2;P2 a=kenarda(e,q,d),b=kenarda(e,r,d2);for(int z=0;z<(s.tur=="cift_sari"?2:1);z++){f o=s.yan*(s.d*M-.28f*z);serit(a+perp(d)*o,b+perp(d2)*o,.1f,YY,YEL);}}}
  if(s.tur=="ada"){OBJ++;Fr F{c-u*(s.boy*M/2)-perp(u)*(s.en*M/2),u,perp(u)};box(F,0,s.boy*M,0,s.en*M,.05f,.22f,KERB,LINE,hx(0xb0a69a),KALDIRIM);}}
 // 4) sokak ağaçları, lambalar, park etmiş araçlar
 for(size_t i=0;i<E.size();i++){Kenar&e=E[i];f h=e.s==1?.4f:e.s==2?.3f:e.s==3?.2f:.1f;h*=M;f k=(e.s==1?.1f:e.s==4?.05f:.2f)*M;if(e.s==4)continue;f ag=R(.35f,.95f);int no=0;for(f s=e.t0+7;s<e.L-e.t1-6;s+=R(8.5f,11)){no++;if(kopruUstu(e,s,6))continue;P2 d;P2 p=kenarda(e,s,d);for(int y=-1;y<2;y+=2){P2 n=perp(d)*y;P2 q=p+n*(h+.75f);if(suda(q))continue;if((no+(y>0))%4==0){koy(GR["lamba"][0],p+n*(h+.5f),n*-1,.92f,-1,-1);continue;}if(k<1.8f)continue;if(CH(ag*.55f)&&!binada(q,1.5f)&&!asfaltta(q))agac(q,7,true);}}
  if(e.s==2){for(int y=-1;y<2;y+=2){f yg=R(.6f,.97f);for(f s=e.t0+11;s<e.L-e.t1-11;s+=R(5.4f,6.4f)){if(kopruUstu(e,s,8)||!CH(yg))continue;bool k2=false;for(auto&z:kes[i])if(s>z.first-6&&s<z.second+6)k2=true;for(auto&z:I)if(z.k==(int)i&&z.yan==y&&(z.tur=="cift_sari")&&s>z.s0*M-2.5f&&s<z.s1*M+2.5f)k2=true;if(k2)continue;P2 d;P2 p=kenarda(e,s,d)+perp(d)*(y*(.3f*M-1.02f));/*soldan akış*/koy(GR["araba"][RI(0,11)],p,perp(d)*(f)y,R(.94f,1.f),-1,-1);}}}}
 // 5) rıhtım ve köprüler
 auto kopruYakin=[&](P2 q,f pay){for(auto&b:B){Kenar&e=E[b.k];for(f s=max(0.f,b.s0*M-10);s<min(e.L,b.s1*M+10);s+=3){P2 d;P2 p=kenarda(e,s,d);if(fabsf(dot(q-p,d))<2.2f&&fabsf(dot(q-p,perp(d)))<b.tabla*M/2+pay)return true;}}return false;};
 for(auto&p:SU){f acc=0;int n=p.size(),say=0;OBJ++;for(int i=0;i<n;i++){P2 a=p[i],b=p[(i+1)%n];f L=len(b-a);if(L<.1f)continue;P2 d=(b-a)*(1/L),dis=perp(d)*-1;if((a.x<8&&b.x<8)||(a.x>143*M-6&&b.x>143*M-6))continue;int m=max(1,(int)roundf(L/2.8f));for(int k=0;k<m;k++){P2 q=a+(b-a)*(k/(f)m),r=a+(b-a)*((k+1)/(f)m),o=(q+r)*.5f;acc+=L/m;if(kopruYakin(o,.6f)||asfaltta(o+dis*.4f))continue;
    Fr F{q,d,dis};f l=L/m;box(F,-.02f,l+.02f,-.1f,.42f,-.25f,.95f,hx(0xb5aa99),STONE,hx(0xd3c9b8),LINE);quad(F.P(-.02f,.4f,.035f),F.P(l+.02f,.4f,.035f),F.P(l+.02f,4.6f,.035f),F.P(-.02f,4.6f,.035f),UP,hx(0xb0a69a),KALDIRIM);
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
// ------------------------------------------------------------------ yazma
static const f OL=200;// 5 mm
struct Yaz{FILE*g;template<class X>void v(X x){fwrite(&x,sizeof x,1,g);}};
static int malz(const Tri&t){if(t.m==LEAF)return 5;if(t.m==LAMBA)return 6;if(t.m==EMIT)return 4;if(t.m==GLASS)return 1+(t.o*7+(int)(t.p[0].y/3)*3+(int)floorf(t.p[0].x/2.2f))%3;return 0;}
static void meshYaz(Yaz&w,const vector<Tri>&t,V3 mrk){
 struct K{int16_t p[3];int8_t n[3];uint8_t c[3];int16_t u[2];uint8_t m,s;bool operator==(const K&o)const{return!memcmp(this,&o,sizeof(K));}};struct H{size_t operator()(const K&k)const{const uint8_t*b=(const uint8_t*)&k;size_t h=1469598103934665603ull;for(size_t i=0;i<sizeof(K);i++)h=(h^b[i])*1099511628211ull;return h;}};
 unordered_map<K,int,H> mp;vector<K> v;vector<vector<int>> ix(7);
 for(auto&t0:t){Tri q=t0;V3 fn=cross(q.p[1]-q.p[0],q.p[2]-q.p[0]);if(dot(fn,fn)<1e-10f)continue;V3 an=q.n[0]+q.n[1]+q.n[2];int o[3]={0,1,2};if(dot(fn,an)<0)swap(o[1],o[2]);int m=malz(q);
  for(int k=0;k<3;k++){int j=o[k];K z;memset(&z,0,sizeof z);V3 p=(q.p[j]-mrk)*OL;z.p[0]=lrintf(clampf(p.x,-32000,32000));z.p[1]=lrintf(clampf(p.y,-32000,32000));z.p[2]=lrintf(clampf(p.z,-32000,32000));V3 n=norm(q.n[j]);z.n[0]=lrintf(n.x*127);z.n[1]=lrintf(n.y*127);z.n[2]=lrintf(n.z*127);V3 c=q.c;z.c[0]=clampf(c.x*255+.5f,0,255);z.c[1]=clampf(c.y*255+.5f,0,255);z.c[2]=clampf(c.z*255+.5f,0,255);
   auto uvk=[&](f u){return(int16_t)lrintf(clampf(fmodf(u,300.f)*100,-32000,32000));};if(q.m!=PLAIN&&q.m!=LINE&&q.m!=LEAF&&q.m!=GLASS&&q.m!=EMIT&&q.m!=LAMBA&&q.m!=KALDIRIM&&q.m!=ASFALT&&q.m!=GRASS&&q.m!=PARKET){z.u[0]=uvk(q.uv[j][0]);z.u[1]=uvk(q.uv[j][1]);}z.m=q.m;z.s=q.m==PLAIN||q.m==LINE?0:q.o%251;auto it=mp.emplace(z,(int)v.size());if(it.second)v.push_back(z);ix[m].push_back(it.first->second);}}
 w.v((int32_t)v.size());for(int k=0;k<3;k++)for(auto&z:v)w.v(z.p[k]);for(int k=0;k<3;k++)for(auto&z:v)w.v(z.n[k]);for(int k=0;k<3;k++)for(auto&z:v)w.v(z.c[k]);for(int k=0;k<2;k++)for(auto&z:v)w.v(z.u[k]);for(auto&z:v)w.v(z.m);for(auto&z:v)w.v(z.s);
 for(int m=0;m<7;m++){w.v((int32_t)ix[m].size());int son=0;for(int i:ix[m]){w.v((int32_t)(i-son));son=i;}}}
static void metin(Yaz&w,const string&s){w.v((uint8_t)s.size());fwrite(s.data(),1,s.size(),w.g);}
static void yaz(const char*yol){Yaz w{fopen(yol,"wb")};fwrite("HDS1",1,4,w.g);w.v((int32_t)A.size());w.v((int32_t)SB.size());for(auto&s:SB){metin(w,s.ad);w.v(s.w);w.v(s.d);w.v(s.h);
  for(int l=0;l<3;l++){auto t=s.lod[l];/*Unity: ön yüz +Z, yukarı +Y (x,z) → (−x,−z)*/for(auto&q:t)for(int k=0;k<3;k++){q.p[k].x*=-1;q.p[k].z*=-1;q.n[k].x*=-1;q.n[k].z*=-1;}meshYaz(w,t,{0,0,0});}}
 w.v((int32_t)Y.size());for(auto&y:Y){w.v((int16_t)y.s);w.v(y.x);w.v(y.y);w.v(y.aci);w.v(y.olcek);w.v((int16_t)y.tx);w.v((int16_t)y.ty);w.v((int16_t)y.a0);w.v((int16_t)y.a1);}
 const f PB=8*M;map<pair<int,int>,vector<Tri>> pr;for(auto&t:CV){V3 c=(t.p[0]+t.p[1]+t.p[2])*(1/3.f);pr[{(int)floorf(c.x/PB),(int)floorf(c.z/PB)}].push_back(t);}w.v((int32_t)pr.size());for(auto&k:pr){f x=(k.first.first+.5f)*PB,z=(k.first.second+.5f)*PB;w.v(x/M);w.v(z/M);meshYaz(w,k.second,{x,0,z});}fclose(w.g);}
// ------------------------------------------------------------------ önizleme
void renderAll(const char*);
static void onizle(const char*yol){f tx=atof(getenv("TX")),tz=atof(getenv("TZ"));f r=getenv("RR")?atof(getenv("RR")):260;int zl=getenv("ZL")?atoi(getenv("ZL")):0;T.clear();OBJ=100000;
 for(auto&t:CV){P2 c={t.p[0].x-tx,t.p[0].z-tz};if(len(c)<r)T.push_back(t);}
 auto kat=[&](Poly p,f y,V3 c,Mat m){OBJ++;if(len(p[0]-P2{tx,tz})<r+120)cokUcgen(p,y,c,m);};for(auto&c:C)kat(c.p,c.t==0?.042f:c.t==1?.048f:c.t==2?.084f:c.t==3?.081f:.09f,c.t<2?hx(0xb0a69a):c.t==3?hx(0x8f8576):hx(0x5d5a63),c.t<2?KALDIRIM:c.t==3?PAVE:ASFALT);
 for(auto&s:SU)cokUcgen(s,.02f,hx(0x5f8086),WATER);
 for(int i=-14;i<14;i++)for(int j=-14;j<14;j++){f x=tx+i*30,z=tz+j*30;quad({x,-.02f,z},{x+30,-.02f,z},{x+30,-.02f,z+30},{x,-.02f,z+30},UP,hx(0x9f9483),PLAIN);}
 int say=0;for(auto&y:Y){P2 o={y.x*M,y.y*M};if(len(o-P2{tx,tz})>r)continue;say++;P2 yo={cosf(y.aci*PI/180),sinf(y.aci*PI/180)},V=yo*-1,U={V.z,-V.x};OBJ+=40;for(auto t:SB[y.s].lod[zl]){for(int k=0;k<3;k++){V3 p=t.p[k]*y.olcek;P2 q=o+U*p.x+V*p.z;t.p[k]={q.x,p.y,q.z};V3 n=t.n[k];P2 m=U*n.x+V*n.z;t.n[k]={m.x,n.y,m.z};}t.o+=OBJ;T.push_back(t);}}
 for(auto&t:T)for(auto&p:t.p){p.x-=tx;p.z-=tz;}fprintf(stderr,"önizleme: %d nesne, %zu üçgen\n",say,T.size());unsetenv("TX");unsetenv("TZ");renderAll(yol);}
int main(int ac,char**av){oku(av[1]);ico();sablonlar();rs=20261223ull*88172645463325252ull;for(int i=0;i<20;i++)R();binalar();ayaklar();int nb=Y.size();cevre();
 size_t u[3]={0,0,0};for(auto&y:Y)for(int l=0;l<3;l++)u[l]+=SB[y.s].lod[l].size();fprintf(stderr,"şablon %zu, bina %d, toplam yerleşim %zu, çevre üçgen %zu, bütün şehir LOD0/1/2 üçgen %zu %zu %zu\n",SB.size(),nb,Y.size(),CV.size(),u[0],u[1],u[2]);
 for(auto&s:SB){V3 o[3];f y[3];for(int l=0;l<3;l++){V3 c={0,0,0};f a=0;y[l]=0;for(auto&t:s.lod[l]){V3 k=cross(t.p[1]-t.p[0],t.p[2]-t.p[0]);f w=sqrtf(dot(k,k));c=c+t.c*w;a+=w;for(auto&p:t.p)y[l]=max(y[l],p.y);}o[l]=c*(1/a);}for(int l=1;l<3;l++){V3 d=o[l]-o[0];if(sqrtf(dot(d,d))>.09f||fabsf(y[l]-y[0])>2.2f)fprintf(stderr,"  UYARI %s LOD%d renk farkı %.2f boy %.1f/%.1f\n",s.ad.c_str(),l,sqrtf(dot(d,d)),y[l],y[0]);}}
 map<string,array<size_t,4>> gs;for(auto&s:SB){auto&g=gs[s.grup];g[3]++;for(int l=0;l<3;l++)g[l]+=s.lod[l].size();}for(auto&g:gs)fprintf(stderr,"  %s: %zu şablon, ort. %zu / %zu / %zu üçgen\n",g.first.c_str(),g.second[3],g.second[0]/g.second[3],g.second[1]/g.second[3],g.second[2]/g.second[3]);
 for(auto&b:konSay)fprintf(stderr,"  %s: %d kondu, %d boş\n",b.first.c_str(),b.second,bosSay[b.first]);if(string(av[2])!="-")yaz(av[2]);if(ac>3)onizle(av[3]);}
