// Kavşak ve geçit planı (u411): çizimden ÖNCE kurulur, hem çizim (yol.h) hem trafik ağı (trafik.h) hem yaya ağı (yaya.h) bunu okur.
//  • küme: çok kısa kenarla bağlı kavşaklar tek düğümdür (TREP); kısa kenarda dur çizgisi, ışık, geçit olmaz (TKISA).
//  • ışıklı kümede her kol: dur çizgisi → 1 m → 3 m zebra → kavşak. Kol kısaysa yalnız dur çizgisi.
//  • GC: bütün yaya geçitleri (dug: ışıklı kümenin düğümü, −1 ışıksız). ada: ortada sığınak (şeritler çevresinden dolanır: seritKay).
//  • DR: otobüs durakları (sağ kaldırım, akış yönünde).
struct Gecit{int e;f s;P2 m,d;f h/*taşıt yarı eni*/,b/*zebranın boyu*/;int dug;bool ada;int uc;/*0 baş, 1 son, -1 yol ortası*/};
struct Durak{int e,y;f s;P2 p/*yol ekseni*/,ile,sag;f h;bool camli;f geri;/*bankın kenarından camlı durağa*/};
static vector<Gecit> GC;static vector<Durak> DR;static vector<vector<pair<f,f>>> KES;
static set<int> TKISA;static vector<int> TREP;static int trep(int v){while(TREP[v]!=v)v=TREP[v];return v;}
static bool adaDugum(int v);static bool kirDevam(P2 q);/*levha.h*/
static const f ZB=3.f,ADAE=1.5f;/*zebra boyu, sığınak eni*/
static Bacak*bacak(int e,int u){int v=KVE[e][u];if(v<0)return nullptr;for(auto&b:KV[v].b)if(b.e==e&&b.bas==!u)return&b;return nullptr;}
static void kavsakPlan(){TREP.resize(KV.size());for(size_t i=0;i<KV.size();i++)TREP[i]=i;KES.assign(E.size(),{});
 /*küme en çok üç kavşak (uzun halkalar tek düğüm olmasın); ışıklı ile ışıksız ancak iç içeyse birleşir*/vector<int> boyK(KV.size(),1);vector<pair<f,int>> ks;for(size_t i=0;i<E.size();i++){auto&e=E[i];int a=KVE[i][0],b=KVE[i][1];if(e.s>3||a<0||b<0)continue;bool ada=adaDugum(a)||adaDugum(b);if(e.L<5||(!ada&&e.L-e.t0-e.t1<8&&KV[a].b.size()>1&&KV[b].b.size()>1))ks.push_back({e.L-e.t0-e.t1,(int)i});}
 /*kütük: çıkmaz sayılmayacak kadar kısa (30 m altı), devamı olmayan kol. Işık, yaya geçidi, ok ve dur çizgisi almaz; trafik girmez*/int kutuk=0;for(size_t i=0;i<E.size();i++){auto&e=E[i];int a=KVE[i][0],b=KVE[i][1];if(e.s>3||e.L>=30||a<0||b<0)continue;for(int u=0;u<2;u++){auto&v=KV[u?b:a];if(v.b.size()==1&&KV[u?a:b].b.size()>2&&!kirDevam(v.p)){TKISA.insert(i);kutuk++;if(getenv("YERLER"))fprintf(stderr,"@kutuk %.0f %.0f %.0f m\n",v.p.x,v.p.z,e.L);break;}}}fprintf(stderr,"kütük yol (ışıksız, geçitsiz) %d\n",kutuk);
 sort(ks.begin(),ks.end());for(auto&k:ks){int i=k.second;auto&e=E[i];int a=trep(KVE[i][0]),b=trep(KVE[i][1]);if(e.L>=5){if(boyK[a]+boyK[b]>3&&a!=b)continue;if(KV[KVE[i][0]].isik!=KV[KVE[i][1]].isik&&k.first>2)continue;}TKISA.insert(i);if(a!=b){TREP[a]=b;boyK[b]+=boyK[a];}}
 {map<int,bool> is;for(size_t v=0;v<KV.size();v++)is[trep(v)]=is[trep(v)]||KV[v].isik;for(size_t v=0;v<KV.size();v++){KV[v].isik=is[trep(v)]&&!adaDugum(v);}}
 auto ekle=[&](int e,f s,int dug,bool ada,int uc){Gecit g;g.e=e;g.s=s;g.m=kenarda(E[e],s,g.d);g.h=yariEn(E[e].s);g.b=ZB;g.dug=dug;g.ada=ada;g.uc=uc;GC.push_back(g);if(ada&&getenv("YERLER"))fprintf(stderr,"@siginak %.0f %.0f uc%d\n",g.m.x,g.m.z,uc);KES[e].push_back({s-ZB/2-.6f,s+ZB/2+.6f});};
 vector<array<bool,2>> zeb(E.size(),{false,false});
 for(size_t v=0;v<KV.size();v++)for(auto&b:KV[v].b){auto&e=E[b.e];b.dur=min(b.t+1,max(b.t*.5f,e.L*.5f-2.2f));if(e.s>3||TKISA.count(b.e))continue;f U=e.L-e.t0-e.t1;if(!KV[v].isik||KV[v].b.size()<2)continue;if(U<20)continue;
   bool ada=e.s==2&&U>52&&!BISSEC.count(b.e)&&!kopruUstu(e,b.bas?b.t+3:e.L-b.t-3,14);/*kümede ya da dar açılı komşu kolda dönen araç sığınağa girerdi*/for(size_t w=0;w<KV.size();w++)if(w!=v&&trep(w)==trep(v))ada=false;for(auto&c:KV[v].b)if(&c!=&b&&dot(c.d,b.d)>.5f)ada=false;f z=b.t+.8f+ZB/2;ekle(b.e,b.bas?z:e.L-z,trep(v),ada,!b.bas);zeb[b.e][!b.bas]=true;b.dur=z+ZB/2+1.f;}
 // plandaki zebralar: ışıklı kolda yenisi var; ışıksız kolda ve yol ortasında kalır
 for(auto&s:I)if(s.tur=="zebra"&&s.k>=0){auto&e=E[s.k];if(e.s>3||TKISA.count(s.k))continue;f q=s.s0*M;int u=q<e.t0+9?0:q>e.L-e.t1-9?1:-1;if(u>=0&&KVE[s.k][u]>=0&&(KV[KVE[s.k][u]].isik||zeb[s.k][u]||adaDugum(KVE[s.k][u])))continue;if(u>=0&&e.L-e.t0-e.t1<16)continue;
   if(u>=0){auto*b=bacak(s.k,u);f d=u?e.L-q:q;if(b){d=max(d,b->t+.8f+ZB/2);b->dur=d+ZB/2+1.2f;}q=u?e.L-d:d;zeb[s.k][u]=true;}ekle(s.k,q,-1,false,u);}
 // yol ortası zebra (ışıksız): uzun toplayıcı yollarda, sığınaklı
 for(size_t i=0;i<E.size();i++){auto&e=E[i];f U=e.L-e.t0-e.t1;if(TKISA.count(i)||!(e.s==2&&U>105)||HSH(i,61)>.6f)continue;f s=e.L*(.46f+.08f*HSH(i,62));bool ok=!kopruUstu(e,s,16);for(auto&g:GC)if(g.e==(int)i&&fabsf(g.s-s)<36)ok=false;if(ok)ekle(i,s,-1,!BISSEC.count(i),-1);}
 for(auto&k:KES)sort(k.begin(),k.end());int is=0,ad=0;for(auto&g:GC){is+=g.dug>=0;ad+=g.ada;}map<int,int> kb;for(size_t v=0;v<KV.size();v++)if(KV[v].isik)kb[trep(v)]++;int eb=0;for(auto&k:kb)eb=max(eb,k.second);fprintf(stderr,"yaya geçidi %zu (ışıklı %d, sığınaklı %d); ışıklı küme %zu, en büyük %d kavşak\n",GC.size(),is,ad,kb.size(),eb);}
/*sığınağın geçit ortasından uca boyu; ic: kavşağa bakan parça kısa*/static bool adaIc(const Gecit&g,int z){return g.uc>=0&&(g.uc==0)==(z<0);}static f adaUc(const Gecit&g,int z){return ZB/2+.1f+(adaIc(g,z)?0.f:2.5f);}
static bool geciteYakin(int e,f s,f pay){for(auto&g:GC)if(g.e==e&&fabsf(g.s-s)<ZB/2+(g.ada?4.f:0)+pay)return true;return false;}
// şeridin yol ekseninden uzaklığı: sığınağın yanında dışa açılır
static f seritKay(int e,f s,f o){if(tramKenar(e))return ulSerit(e,s,o);if(E[e].s!=2)return o;f a=0;for(auto&g:GC)if(g.e==e&&g.ada){f u=fabsf(g.s-s);a=max(a,1-sstep(4.5f,19.f,u));}return o+(2.42f-o)*a;}
// ---------------------------------------------------------------- otobüs durakları
static bool durakta(P2 q,f pay){for(auto&d:DR){P2 v=q-d.p;f a=dot(v,d.ile),b=dot(v,d.sag);if(fabsf(a)<10.5f+pay&&b>d.h-3.2f-pay&&b<d.h+(d.camli?d.geri+2.f:1.4f)+pay)return true;}return false;}
static bool gecitUcunda(P2 q,f pay){for(auto&g:GC){P2 v=q-g.m;if(fabsf(v.x)>12||fabsf(v.z)>12)continue;if(fabsf(dot(v,g.d))<g.b/2+pay&&fabsf(dot(v,perp(g.d)))<g.h+3.2f)return true;}return false;}
static void durakPlan(){P2 mer={69*M,70*M};struct Ad{f p;Durak d;};vector<Ad> ad;
 for(size_t i=0;i<E.size();i++){auto&e=E[i];if(e.s>2||TKISA.count(i)||tramKenar(i))continue;f h=yariEn(e.s),kw=kaldirimEn(e.s);for(int y=-1;y<2;y+=2){/*y: durağın yanı; akış yönü d·y·SAG*/f a=e.t0+20,b=e.L-e.t1-20;for(f s=a;s<=b;s+=4){if(kopruUstu(e,s,14)||geciteYakin(i,s,12))continue;Durak d;P2 dd;d.e=i;d.y=y;d.s=s;d.p=kenarda(e,s,dd);d.ile=dd*(f)(y*SAG);d.sag=dd*0+perp(dd)*(f)y;d.h=h;if(donelde2(d.p,16))continue;
    /*18 m kutu boyunca yol düz mü*/P2 d1,d2;kenarda(e,s-9,d1);kenarda(e,s+9,d2);if(dot(d1,d2)<.985f)continue;bool su=false;for(f t:{-9.f,0.f,9.f})if(suda(d.p+dd*t+d.sag*(h+3)))su=true;if(su)continue;
    /*camlı durak: arkasında yer var mı*/d.geri=kw>2?1.05f:1.15f;d.camli=true;for(f t=-4.2f;t<=4.3f;t+=1.4f)for(f v=.4f;v<=d.geri+2.f;v+=.6f){P2 q=d.p+d.ile*t+d.sag*(h+v);if(binada(q,.15f)||asfaltta(q)||ozelde(q)||(otoGirisF&&otoGirisF(q)))d.camli=false;}
    bool yol=false;for(f t=-8;t<=8;t+=2)if(asfaltta(d.p+d.ile*t+d.sag*(h+1.f)))yol=true;if(yol)continue;
    f sonra=(y*SAG>0?s-e.t0:e.L-e.t1-s);/*kavşaktan sonraki durak yeğlenir*/f p=(d.camli?6.f:0)+(e.s==1?3.f:0)-min(sonra,60.f)*.05f+HSH(i*3+y,(int)s)*1.5f;ad.push_back({p,d});}}}
 sort(ad.begin(),ad.end(),[](const Ad&a,const Ad&b){return a.p>b.p;});int cam=0;f enUzak=0;(void)enUzak;
 for(auto&a:ad){auto&d=a.d;if(arsaAgziYakin(d.p,13))continue;/*arsa ağzının önünde durak olmaz*/f mr=len(d.p-mer),ara=mr<520?150.f:mr<900?205.f:270.f;bool ok=true;for(auto&o:DR){f u=len(o.p-d.p);if(dot(o.ile,d.ile)>.2f?u<(o.e==d.e?ara:ara*.8f):u<26){ok=false;break;}}if(!ok)continue;DR.push_back(d);cam+=d.camli;}
 fprintf(stderr,"otobüs durağı %zu (camlı %d)\n",DR.size(),cam);}
// bordür geçidin ucunda alçalır
static bool rampada(P2 q){for(auto&g:GC){P2 v=q-g.m;if(fabsf(v.x)>10||fabsf(v.z)>10)continue;if(fabsf(dot(v,g.d))<g.b/2+.1f&&fabsf(fabsf(dot(v,perp(g.d)))-g.h)<1.2f)return true;}return false;}
// durağın döşemesine düşen çit, çalı, tarh kalkar (T: o ana kadarki çevre)
static void durakTemizle(){auto ic=[&](P2 q,f pay){for(auto&d:DR){P2 v=q-d.p;if(!d.camli||fabsf(v.x)>14||fabsf(v.z)>14)continue;f a=dot(v,d.ile),b=dot(v,d.sag);if(fabsf(a)<5.f+pay&&b>d.h+.2f&&b<d.h+d.geri+2.05f+pay)return true;}return false;};
 size_t n=T.size();T.erase(remove_if(T.begin(),T.end(),[&](const Tri&t){if(max({t.p[0].y,t.p[1].y,t.p[2].y})<.17f)return false;return ic({(t.p[0].x+t.p[1].x+t.p[2].x)/3,(t.p[0].z+t.p[1].z+t.p[2].z)/3},.1f);}),T.end());size_t m=OR.size();OR.erase(remove_if(OR.begin(),OR.end(),[&](const Orman&o){return SB[o.s].ad.rfind("b_yer",0)!=0&&ic({o.x*M,o.y*M},.5f);}),OR.end());
 fprintf(stderr,"durak yeri açıldı: %zu üçgen, %zu bahçe eşyası\n",n-T.size(),m-OR.size());}
