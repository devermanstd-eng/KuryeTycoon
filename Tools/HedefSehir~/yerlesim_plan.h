// Ulaşım ve sanayi yerleşiminin PLANI (u413): demiryolu, gar, tramvay hattı, sanayi bölgeleri. Yapılar ve yollar yerleşmeden ÖNCE çalışır (ulPlan),
// yerleri ayırır; çizim, trafik bağı ve ikili dosyalar yerlesim_ulasim.h'de. Koordinatlar metre (kare × 14).
#pragma once
// ------------------------------------------------------------------ çokgen çizgi yardımcıları
static vector<P2> ulYumusak(vector<P2> v,vector<f> R,f ad=2.f){vector<P2> o={v[0]};for(size_t i=1;i+1<v.size();i++){P2 a=nrm(v[i]-v[i-1]),b=nrm(v[i+1]-v[i]);f c=clampf(dot(a,b),-1,1),t=acosf(c);if(t<.004f){o.push_back(v[i]);continue;}f r=R[min(i,R.size()-1)],k=r*tanf(t/2),mx=.495f*min(len(v[i]-v[i-1]),len(v[i+1]-v[i]));if(k>mx){k=mx;r=k/tanf(t/2);}f s=(a.x*b.z-a.z*b.x)>0?1:-1;P2 A=v[i]-a*k,O=A+perp(a)*(s*r);int n=max(2,(int)ceilf(r*t/ad));for(int j=0;j<=n;j++){f q=s*t*j/n;P2 e=A-O;o.push_back(O+P2{e.x*cosf(q)-e.z*sinf(q),e.x*sinf(q)+e.z*cosf(q)});}}o.push_back(v.back());return o;}
static vector<P2> ulEsit(const vector<P2>&p,f ad){f L=0;for(size_t i=0;i+1<p.size();i++)L+=len(p[i+1]-p[i]);int n=max(1,(int)roundf(L/ad));vector<P2> o={p[0]};f h=L/n,k=0,s=0;size_t i=0;for(int j=1;j<n;j++){f t=h*j;while(i+1<p.size()&&s+(k=len(p[i+1]-p[i]))<t){s+=k;i++;}o.push_back(p[i]+(p[i+1]-p[i])*((t-s)/max(k,1e-5f)));}o.push_back(p.back());return o;}
static P2 ulYon(const vector<P2>&p,int i,bool kapali=false){int n=p.size();if(kapali)return nrm(p[(i+1)%n]-p[(i+n-1)%n]);return nrm(p[min(n-1,i+1)]-p[max(0,i-1)]);}
static f ulUzak(const vector<P2>&p,P2 q,int*kim=nullptr){f m=1e18;int b=0;for(size_t i=0;i<p.size();i++){P2 d=p[i]-q;f l=dot(d,d);if(l<m){m=l;b=i;}}if(kim)*kim=b;return sqrtf(m);}
// ------------------------------------------------------------------ demiryolu: çift hat, kuzey kenarından güney kenarına; şehir tepelerinin altından tünelle
static vector<P2> ULR;/*iki hattın ortası, 4 m aralıklı*/static const f UL_TUN[4]={-203,427,1379,2037};/*arazi ızgarasının (7 m) üstünde; tünel ağızlarının z'si: [0,1] kuzey, [2,3] güney tüneli*/
static bool ulTunel(f z){return(z>UL_TUN[0]&&z<UL_TUN[1])||(z>UL_TUN[2]&&z<UL_TUN[3]);}
static const P2 UL_GARY={1874,985};/*garın ön ortası (cephe batıya, şehre)*/static const f UL_GARX=UL_GARY.x+32.75f;/*30,65 ve 34,85 hatlarının ortası*/
static const f UL_DURZ[2]={-330,2190};/*banliyö durakları*/
// ------------------------------------------------------------------ tramvay: gidiş dönüş tek halka; iki uçta dönüş halkası. Şehirde ana caddelerin iki iç şeridi
static vector<P2> ULC;/*orta çizgi, güneyden gara*/static vector<P2> ULT;/*ray çizgisi, kapalı*/static set<int> ULTE;/*tramvaylı kenarlar*/struct UlDurak{const char*ad;P2 p,d;/*orta çizgide yer, garın yönü*/int e;f s;};static vector<UlDurak> ULD;
static bool tramKenar(int i){return ULTE.count(i)>0;}static const f UL_TKAPI=33.f;/*durağın iki yanında şeridin raya kaydığı yarı boy*/
/*tramvaylı caddede otomobil dış şeritte; durakta peron dış şeridi kapatır, şerit raya kayar*/static f ulSerit(int e,f s,f o){f a=0;for(auto&d:ULD)if(d.e==e)a=max(a,1-sstep(20.f,UL_TKAPI,fabsf(d.s-s)));return o+(1.6f-o)*a;}
// ------------------------------------------------------------------ sanayi bölgeleri: çevre yolundan çıkan kendi yolu, iki yanında tesisler
struct UlTesis{const char*ad;f a;/*yol boyunca başlangıç*/int yan;f geri;};struct UlBolge{const char*ad;P2 c;/*çevre yolunda*/P2 n;/*dışarı*/int m;/*+yan yönü*/f a0,L;vector<UlTesis> t;P2 P(f a,f v)const{return c+n*a+perp(n)*(v*m);}};
static vector<UlBolge> ULB;static int ULK0=-1;static bool ulYolu(size_t i){return ULK0>=0&&(int)i>=ULK0;}static const f UL_BY=4.4f,UL_BK=3.2f;/*bölge yolunun yarı eni, kaldırım*/
static f ulBolgeUzak(P2 q){f m=1e9;for(auto&b:ULB)m=min(m,len(b.P(b.a0+b.L*.5f,0)-q));return m;}
static const OzTur*ulOz(const char*g){for(auto&o:OZ)if(!strcmp(o.ad,g))return&o;return nullptr;}
static void ulKoy(const char*g,int k,P2 on,P2 yo){auto&v=GR[g];koy(v[k%v.size()],on,yo,1,-1,-1);Y.back().tx=-1;}
static void ulAyir(P2 c,P2 u,f a,f b,f pay,f duz){P2 v=perp(u);OZP.push_back({c-u*(a+pay)-v*(b+pay),c+u*(a+pay)-v*(b+pay),c+u*(a+pay)+v*(b+pay),c-u*(a+pay)+v*(b+pay)});if(duz>0)TES.push_back({c,u,a,b,duz});}
static int ulDugum(vector<P2>&N,P2 q){for(size_t i=0;i<N.size();i++)if(len(N[i]-q)<1.5f)return i;N.push_back(q);return N.size()-1;}
static void ulPlan(){
 // --- demiryolu
 {vector<P2> k={{1850,-640},{1822,-260},{1846,150},{1850,480},{1882,700},{UL_GARX,860},{UL_GARX,1070},{UL_GARX,1250},{1897,1480},{1900,1720},{1935,1950},{1985,2495}};ULR=ulEsit(ulYumusak(k,{900}),4);
  RAY.clear();Poly p;for(P2 q:ULR){if(!ulTunel(q.z)){p.push_back(q);}else if(!p.empty()){RAY.push_back(p);p.clear();}}if(!p.empty())RAY.push_back(p);
  for(auto&r:RAY)for(size_t i=0;i+1<r.size();i+=6){size_t j=min(r.size()-1,i+6);P2 d=nrm(r[j]-r[i]);ulAyir((r[i]+r[j])*.5f,d,len(r[j]-r[i])/2,9,0,0);}
  /*tünel ağzı: yarmanın ve alın bloğunun yeri*/for(int k=0;k<4;k++){int i;i=0;while(i+1<(int)ULR.size()&&ULR[i].z<UL_TUN[k])i++;ulAyir({ULR[i].x,UL_TUN[k]+(k&1?10.f:-10.f)},{0,1},31,18,0,0);}
  ulAyir({UL_GARY.x+30,UL_GARY.z},{0,1},62,31,3,0);TES.push_back({{UL_GARY.x+24,UL_GARY.z},{0,1},72,40,60});for(f z:UL_DURZ){int i;i=0;while(i+1<(int)ULR.size()&&ULR[i].z<z)i++;P2 d=ulYon(ULR,i);ulAyir(ULR[i],d,34,15,1,0);}}
 // --- tramvay yolu: ana caddelerde en kısa yol, uçlarda kendi yatağı
 {vector<P2> N;map<int,vector<array<f,3>>> G;vector<array<int,2>> uc(E.size());for(size_t i=0;i<E.size();i++){uc[i]={ulDugum(N,E[i].p[0]),ulDugum(N,E[i].p.back())};if(E[i].s!=1)continue;G[uc[i][0]].push_back({(f)uc[i][1],E[i].L,(f)i});G[uc[i][1]].push_back({(f)uc[i][0],E[i].L,(f)i});}
  auto en=[&](P2 q){int b=-1;f m=1e9;for(auto&g:G){f l=len(N[g.first]-q);if(l<m){m=l;b=g.first;}}return b;};int bas=en({1143,1769}),son=en({1797.5f,1334.8f});map<int,f> d;map<int,pair<int,int>> on;set<pair<f,int>> h={{0,bas}};d[bas]=0;while(!h.empty()){auto z=*h.begin();h.erase(h.begin());for(auto&g:G[z.second]){int v=g[0];f u=z.first+g[1];if(!d.count(v)||u<d[v]){d[v]=u;on[v]={z.second,(int)g[2]};h.insert({u,v});}}}
  vector<pair<int,bool>> yo;for(int v=son;v!=bas;v=on[v].first)yo.push_back({on[v].second,uc[on[v].second][1]==v});reverse(yo.begin(),yo.end());vector<P2> p;for(auto&y:yo){ULTE.insert(y.first);auto q=E[y.first].p;if(!y.second)reverse(q.begin(),q.end());for(P2 z:q)if(p.empty()||len(z-p.back())>.5f)p.push_back(z);}
  /*sadeleştir; keskin köşenin çevresindeki ara noktalar kalkar ki kurp sığsın*/auto sade=[&](auto&&oz,int a,int b,vector<char>&k)->void{f m=0;int c=-1;for(int i=a+1;i<b;i++){P2 e=p[b]-p[a];f t=clampf(dot(p[i]-p[a],e)/max(dot(e,e),1e-6f),0,1),u=len(p[i]-p[a]-e*t);if(u>m){m=u;c=i;}}if(m>.35f){k[c]=1;oz(oz,a,c,k);oz(oz,c,b,k);}};vector<char> k(p.size(),0);k[0]=k.back()=1;sade(sade,0,p.size()-1,k);vector<P2> q;for(size_t i=0;i<p.size();i++)if(k[i])q.push_back(p[i]);
  vector<f> aci(q.size(),0);for(size_t i=1;i+1<q.size();i++)aci[i]=acosf(clampf(dot(nrm(q[i]-q[i-1]),nrm(q[i+1]-q[i])),-1,1));vector<P2> z;for(size_t i=0;i<q.size();i++){bool at_=false;for(size_t j=0;j<q.size();j++)if(j!=i&&aci[j]>.42f&&aci[i]<aci[j]&&len(q[j]-q[i])<30*tanf(aci[j]/2)+9)at_=true;if(!at_||i==0||i+1==q.size())z.push_back(q[i]);}
  /*uçlar: güneyde yolun batısında, kuzeydoğuda garın önünde*/vector<P2> t={{1100,1853},{1136.5f,1812}};t.insert(t.end(),z.begin(),z.end());t.push_back({1880,1408.7f});t.push_back({1878.5f,1072});t.push_back({1855,1025});vector<f> R;for(size_t i=0;i<t.size();i++){f a=i&&i+1<t.size()?acosf(clampf(dot(nrm(t[i]-t[i-1]),nrm(t[i+1]-t[i])),-1,1)):0;R.push_back(a>.42f?25.5f:a>.2f?60.f:140.f);}
  ULC=ulEsit(ulYumusak(t,R,1.5f),2);
  // halka: sağ ray gider, dönüş halkası, sağ ray (ters yönde) döner, öbür halka
  const f o=UL_TRAM_OFS,Rr=23.f;auto halka=[&](P2 a,P2 d,vector<P2>&c){/*a: ortadaki uç, d: gidiş. Sağ raydan çıkıp sola dönen gözyaşı*/P2 s=perp(d)*SAG;f y=o+Rr,x=sqrtf(4*Rr*Rr-y*y),al=atan2f(x,y);P2 O=a+d*x,C1=a+s*(o+Rr),C2=a-s*(o+Rr);int n1=max(3,(int)(Rr*(PI/2-al)/2));(void)n1;auto nok=[&](P2 m,f u,f v){return m+d*u+s*v;};f b=asinf(x/(2*Rr));/*küçük yay açısı*/int m=max(4,(int)ceilf(Rr*b/2));for(int i=1;i<=m;i++){f q=b*i/m;c.push_back(nok(C1,Rr*sinf(q),-Rr*cosf(q)));}f A0=PI/2+b;/*büyük halka: O çevresinde, sağdaki temastan soldakine önden*/int M_=max(20,(int)ceilf(Rr*(2*A0)/2));for(int i=1;i<M_;i++){f q=A0-2*A0*i/M_;c.push_back(nok(O,Rr*cosf(q),Rr*sinf(q)));}for(int i=0;i<=m;i++){f q=b*(m-i)/m;c.push_back(nok(C2,Rr*sinf(q),Rr*cosf(q)));}};
  vector<P2> c;int n=ULC.size();for(int i=0;i<n;i++)c.push_back(ULC[i]+perp(ulYon(ULC,i))*(SAG*o));halka(ULC.back(),ulYon(ULC,n-1),c);for(int i=n-1;i>=0;i--)c.push_back(ULC[i]-perp(ulYon(ULC,i))*(SAG*o));halka(ULC[0],ulYon(ULC,0)*-1,c);c.push_back(c[0]);ULT=ulEsit(c,3);ULT.pop_back();
  // duraklar
  struct Dk{const char*ad;P2 q;};static const Dk DK_[]={{"GAR",{1878.5f,1112}},{"HASTANE",{1725,1269}},{"DOgU cARsI",{1477,1124}},{"cINAR",{1317,1117}},{"MERKEZ",{1155,1235}},{"PAZAR",{1120,1415}},{"OKUL",{1160,1595}},{"GuNEY KAPI",{1148,1735}}};for(auto&k:DK_){UlDurak u{k.ad,{0,0},{0,0},-1,0};f m=1e9;for(int e:ULTE){auto&K=E[e];for(f s=K.t0;s<K.L-K.t1;s+=1){P2 dd;f l=len(kenarda(K,s,dd)-k.q);if(l<m){m=l;u.e=e;}}}if(m<12){Kenar&K=E[u.e];u.s=(K.t0+K.L-K.t1)*.5f-(!strcmp(k.ad,"MERKEZ")?8:0);P2 dd;u.p=kenarda(K,u.s,dd);}else{u.e=-1;u.p=k.q;}int i;f z=ulUzak(ULC,u.p,&i);(void)z;u.p=ULC[i];u.d=ulYon(ULC,i);ULD.push_back(u);}
  if(getenv("YERLER"))for(int e:ULTE)fprintf(stderr,"@tkenar %d boy %.0f t %.0f %.0f sınıf %d  %.0f,%.0f > %.0f,%.0f\n",e,E[e].L,E[e].t0,E[e].t1,(int)E[e].s,E[e].p[0].x,E[e].p[0].z,E[e].p.back().x,E[e].p.back().z);
  /*yatak yeri: şehir dışındaki parçalar*/for(size_t i=0;i+1<ULT.size();i+=4){P2 q=ULT[i];bool ic=false;for(int e:ULTE){P2 dd;auto&K=E[e];for(f s=0;s<=K.L;s+=6)if(len(kenarda(K,s,dd)-q)<8)ic=true;}if(!ic)ulAyir(q,ulYon(ULT,i),7,3.4f,0,0);}
  /*gar yolu*/ulAyir({1868,1150},{0,1},225,5.5f,0,0);}
 // --- sanayi bölgeleri
 {ULB={{"LOJiSTiK",{1989,1047},{.99f,-.14f},1,100,165,{{"fb_kargo",0,1,0},{"fb_mobilya",0,-1,0},{"fb_su_kulesi",110,-1,8}}},
   {"AgIR SANAYi",{1454,5},{.17f,-.99f},1,205,232,{{"fb_cimento",0,1,0},{"fb_geridonusum",128,1,0},{"fb_enerji",0,-1,0},{"fb_trafo",116,-1,2},{"fb_su_kulesi",134,-1,6}}},
   {"OTOMOTiV",{122,1545},{-.6f,.8f},1,150,190,{{"fb_arac",0,1,0},{"fb_lastik",0,-1,0},{"fb_su_kulesi",140,-1,8},{"fb_trafo",160,-1,4}}},
   {"GIDA",{44,695},{-.95f,-.31f},-1,110,165,{{"fb_seker",0,1,0},{"fb_sut",0,-1,0},{"fb_trafo",110,-1,4},{"fb_su_kulesi",128,-1,6}}}};
  /*yolun başı çevre yolunun ekseninde*/vector<P2> h;for(size_t i=0;i<KY.size();i++)if(halkaMi(i)){auto q=ulEsit(KY[i].p,3);h.insert(h.end(),q.begin(),q.end());}ULK0=KY.size();int no=0;
  for(auto&b:ULB){b.n=nrm(b.n);int i;ulUzak(h,b.c,&i);b.c=h[i];KirYol y;y.s=2;f son=b.a0+b.L+6;for(f a=0;a<=son;a+=10)y.p.push_back(b.P(a,0));KY.push_back(y);f dm[2]={0,0};for(auto&t:b.t){auto*o=ulOz(t.ad);dm[t.yan<0]=max(dm[t.yan<0],o->d+t.geri);}f hw=UL_BY+UL_BK;P2 c=b.P(b.a0+b.L*.5f,(dm[0]-dm[1])*.5f);ulAyir(c,b.n,b.L/2,(dm[0]+dm[1])/2+hw,5,120);
   for(auto&t:b.t){auto*o=ulOz(t.ad);P2 v=perp(b.n)*(f)(b.m*t.yan);ulKoy(t.ad,no,b.P(b.a0+t.a+o->w/2,t.yan*(hw+t.geri)),v*-1);if(getenv("YERLER"))fprintf(stderr,"@%s %.0f %.0f\n",t.ad,Y.back().x*M,Y.back().y*M);}
   /*tak: yol u 4..20 arasından geçer*/{P2 v=perp(b.n);P2 yo=b.n*-1,V=b.n,U={V.z,-V.x};(void)v;ulKoy("fb_kapi",no,b.P(b.a0-22,0),yo);(void)U;}no++;}}
 // --- banliyö durağından en yakın kır yoluna toprak yol
 for(f z:UL_DURZ){int i=0;while(i+1<(int)ULR.size()&&ULR[i].z<z)i++;P2 d=ulYon(ULR,i),v=perp(d);f m=1e9;P2 he={0,0},bs={0,0};for(int y=-1;y<2;y+=2){P2 o=ULR[i]+v*(y*27.f);for(int k=0;k<ULK0;k++)if(!halkaMi(k)&&KY[k].s<3)for(P2 q:ulEsit(KY[k].p,4)){if(dot(q-ULR[i],v)*y<30)continue;f l=len(q-o);if(l<m){m=l;he=q;bs=o;}}}
  if(m<420){KirYol y;y.s=3;P2 yn=nrm(bs-ULR[i]);y.p=ulEsit(ulYumusak({bs-d*24.f,bs+d*14.f+yn*0.f,he},{14.f}),6);if(dot(he-bs,d)<0)y.p=ulEsit(ulYumusak({bs+d*24.f,bs-d*14.f,he},{14.f}),6);KY.push_back(y);for(size_t j=0;j+2<y.p.size();j+=2)ulAyir(y.p[j+1],nrm(y.p[j+2]-y.p[j]),8,4,0,0);fprintf(stderr,"durak yolu %.0f m: %.0f %.0f > %.0f %.0f\n",m,bs.x,bs.z,he.x,he.z);}else fprintf(stderr,"UYARI durak yolu yok\n");}
 // --- gar
 ulKoy("gar",0,UL_GARY,{-1,0});
 /*ayrılan yere düşen çiftlik kurulmaz*/{size_t n=CF.size();CF.erase(remove_if(CF.begin(),CF.end(),[](P2 c){for(auto&p:OZP){if(icinde(p,c))return true;for(size_t i=0;i<p.size();i++){P2 a=p[i],e=p[(i+1)%p.size()]-a;f t=clampf(dot(c-a,e)/max(dot(e,e),1e-4f),0,1);if(len(c-a-e*t)<26)return true;}}return false;}),CF.end());fprintf(stderr,"kaldırılan çiftlik %zu\n",n-CF.size());}
 fprintf(stderr,"ulaşım planı: demiryolu %zu nokta, tramvay halkası %.0f m, durak %zu, tramvaylı kenar %zu, sanayi bölgesi %zu\n",ULR.size(),ULT.size()*len(ULT[1]-ULT[0]),ULD.size(),ULTE.size(),ULB.size());}
