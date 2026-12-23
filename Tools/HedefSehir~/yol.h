// Yol donatısı: kavşak bulma, şerit çizgileri, oklar, dur çizgisi, sarı kutu, otobüs şeridi, bisiklet yolu, trafik ışıkları, menhol ve yamalar.
// Trafik soldan akar. Boyalar tek katman (YY), asfalt ayrıntıları bir alt katmanda (YA2).
static const f SOL=1;/*soldan akış: ileri yönün solu perp(d)*/static set<int> BISIKLET;static vector<P2> IS;
static f HSH(int a,int b){uint32_t k=(uint32_t)a*374761393u+(uint32_t)b*668265263u+77u;k=(k^(k>>13))*1274126177u;k^=k>>16;return(k&0xffffff)/16777216.f;}
static const f YA2=.094f,YB2=.105f;static const V3 BOYA=hx(0xefe9dc),SARI=hx(0xd9a83e),KIRMIZI_YOL=hx(0x8d4a43),YESIL_YOL=hx(0x567a62);
struct Bacak{int e;bool bas;/*kenarın başı mı*/P2 p;P2 d;/*kavşaktan dışarı*/f t;/*kavşak payı*/f h;/*taşıt yarı eni*/int s;f dur=0;/*dur çizgisinin düğüme uzaklığı*/int faz=0;};struct Kavsak{P2 p;vector<Bacak> b;bool isik=false;};static vector<Kavsak> KV;static vector<array<int,2>> KVE;/*kenar → baş/son kavşak*/
static f yariEn(int s){return(s==1?.4f:s==2?.3f:s==3?.2f:.1f)*M;}
static f kaldirimEn(int s){return(s==1?.1f:s==4?.05f:.2f)*M;}
static void kavsaklar(){KVE.assign(E.size(),{-1,-1});for(size_t i=0;i<E.size();i++)for(int u=0;u<2;u++){Kenar&e=E[i];P2 q=u?e.p.back():e.p[0];int k=-1;for(size_t j=0;j<KV.size();j++)if(len(KV[j].p-q)<1.5f){k=j;break;}if(k<0){k=KV.size();Kavsak z;z.p=q;KV.push_back(z);}P2 d;f t=u?e.t1:e.t0;P2 r=kenarda(e,u?max(0.f,e.L-t-3):min(e.L,t+3),d);(void)r;KV[k].b.push_back({(int)i,!u,q,u?d*-1:d,t,yariEn(e.s),e.s});KVE[i][u]=k;}
 int n=0;for(auto&k:KV){int a=0,c=0;for(auto&b:k.b){a+=b.s==1;c+=b.s<=2;}k.isik=k.b.size()>=3&&(a>=2||(a>=1&&c>=2)||(c>=3&&k.b.size()>=3));n+=k.isik;}fprintf(stderr,"kavşak %zu, ışıklı %d\n",KV.size(),n);}
static void ok(P2 p,P2 d,int yon/*1 düz 2 sol 4 sağ*/,V3 c=BOYA){P2 n=perp(d);auto B=[&](f a,f b){return p+d*a+n*b;};serit(p-d*1.6f,p+d*((yon&1)?.9f:.3f),.17f,YB2,c);auto uc=[&](P2 q,P2 y,f en,f boy){P2 m=perp(y);P2 a=q+m*en,b=q-m*en,t=q+y*boy;tri({a.x,YB2,a.z},{b.x,YB2,b.z},{t.x,YB2,t.z},UP,c,PLAIN);};if(yon&1)uc(B(.9f,0),d,.42f,1.1f);
 for(int s=0;s<2;s++)if(yon&(s?4:2)){f z=s?-1.f:1.f;P2 q=B(yon&1?-.2f:.3f,0);P2 r=q+d*.3f+n*(z*.62f);serit(q+n*(z*.08f),r,.17f,YB2,c);P2 y=nrm(d*.25f+n*z);uc(r,y,.36f,.75f);}}
// kesikli / düz çizgi, kenar eğrisini izler
static void kenarSerit(const Kenar&e,f a,f b,f o,f en,V3 c,f dolu=0,f bos=0,f y=YB2){if(b-a<.4f)return;if(dolu<=0){f ad=4;for(f s=a;s<b-.05f;s+=ad){f r=min(s+ad,b);P2 d,d2;P2 p=kenarda(e,s,d),q=kenarda(e,r,d2);serit(p+perp(d)*o,q+perp(d2)*o,en,y,c);}}else for(f s=a;s+dolu<=b;s+=dolu+bos){P2 d,d2;P2 p=kenarda(e,s,d),q=kenarda(e,s+dolu,d2);serit(p+perp(d)*o,q+perp(d2)*o,en,y,c);}}
struct CepYer{int e,y;f s;P2 p,d;bool dolu;};static vector<CepYer> CEP;
static void sinyalYaz(P2 q,P2 yon,bool kol,int dug,int faz);
static void sehirYollari(){vector<vector<pair<f,f>>> kes(E.size());for(auto&s:I)if(s.k>=0&&s.tur=="zebra")kes[s.k].push_back({s.s0*M-3.6f,s.s0*M+3.6f});
 for(size_t i=0;i<E.size();i++){Kenar&e=E[i];if(e.s>3)continue;f a=e.t0+1.2f,b=e.L-e.t1-1.2f;vector<pair<f,f>> par;sort(kes[i].begin(),kes[i].end());f s=a;for(auto&z:kes[i]){if(z.first>s)par.push_back({s,z.first});s=max(s,z.second);}if(b>s)par.push_back({s,b});Kavsak*kb[2]={KVE[i][0]>=0?&KV[KVE[i][0]]:nullptr,KVE[i][1]>=0?&KV[KVE[i][1]]:nullptr};f L=b-a;f h=yariEn(e.s);
  // dur bölgesi: kavşağa yaklaşırken orta çizgi düz
  f sb=kb[0]&&kb[0]->isik&&L>24?min(16.f,L*.35f):0,ss=kb[1]&&kb[1]->isik&&L>24?min(16.f,L*.35f):0;
  for(auto&z:par){f m0=max(z.first,a+sb),m1=min(z.second,b-ss);
   if(e.s==1){for(f o:{-.13f,.13f})kenarSerit(e,z.first,z.second,o,.11f,BOYA);/*dört şerit*/for(int y=-1;y<2;y+=2){f o=y*h*.5f;kenarSerit(e,m0,m1,o,.12f,BOYA,2.4f,3.6f);if(z.first<a+sb)kenarSerit(e,z.first,min(z.second,a+sb),o,.12f,BOYA);if(z.second>b-ss)kenarSerit(e,max(z.first,b-ss),z.second,o,.12f,BOYA);kenarSerit(e,z.first,z.second,y*(h-.28f),.09f,BOYA*.95f);}}
   else if(e.s==2){kenarSerit(e,m0,m1,0,.13f,BOYA,3,3);if(z.first<a+sb)kenarSerit(e,z.first,min(z.second,a+sb),0,.13f,BOYA);if(z.second>b-ss)kenarSerit(e,max(z.first,b-ss),z.second,0,.13f,BOYA);}
   else if(L>26)kenarSerit(e,z.first+2,z.second-2,0,.11f,BOYA*.96f,1.8f,4.2f);}
  // otobüs şeridi (geniş ana yolların bir bölümü) ve bisiklet yolu
  if(e.s==1&&L>70&&HSH(i,3)<.45f){for(auto&z:par){f p0=max(z.first,a+20),p1=min(z.second,b-20);if(p1-p0<18)continue;for(int y=-1;y<2;y+=2){for(f s=p0;s<p1-.1f;s+=5){f r=min(s+5,p1);P2 d,d2;P2 p=kenarda(e,s,d),q=kenarda(e,r,d2);p=p+perp(d)*(y*h*.75f);q=q+perp(d2)*(y*h*.75f);serit(p,q,h*.5f-.75f,YA2,KIRMIZI_YOL,ASFALT);}
#if __has_include("sokak.h")
     for(f s=p0+7;s<p1-7;s+=38){P2 d;P2 p=kenarda(e,s,d);sk_yazi_bus(p+perp(d)*(y*h*.75f),d*(f)(y*SOL),YB2);}
#endif
    }}}
  else if(e.s==2&&L>60&&HSH(i,5)<.35f)for(auto&z:par){f p0=max(z.first,a+4),p1=min(z.second,b-4);if(p1-p0<14)continue;for(int y=-1;y<2;y+=2){for(f s=p0;s<p1-.1f;s+=5){f r=min(s+5,p1);P2 d,d2;P2 p=kenarda(e,s,d),q=kenarda(e,r,d2);p=p+perp(d)*(y*(h-.75f));q=q+perp(d2)*(y*(h-.75f));serit(p,q,1.2f,YA2,YESIL_YOL,ASFALT);}kenarSerit(e,p0,p1,y*(h-1.45f),.1f,BOYA,1.2f,1.2f);BISIKLET.insert(i);}}
  // menhol, ızgara, yama, çatlak
  for(f s=a+R(5,16);s<b-4;s+=R(14,30)){P2 d;P2 p=kenarda(e,s,d);P2 n=perp(d);bool kz=false;for(auto&z:kes[i])if(s>z.first-1&&s<z.second+1)kz=true;if(kz)continue;
#if __has_include("sokak.h")
    f o=R(-h*.7f,h*.7f);f z=R();if(z<.42f)sk_menhol(p+n*(h*.25f*(CH(.5f)?1:-1)),d,YA2);else if(z<.66f)sk_yama(p+n*o,d,YA2);else sk_catlak(p+n*o,d,YA2);for(int y=-1;y<2;y+=2)if(CH(.5f))sk_izgara(p+n*(y*(h-.32f)),d,YA2);
#endif
  }}
 // kavşaklar: dur çizgisi, oklar, ışıklar, sarı kutu
 for(auto&k:KV){if(k.b.size()<3)continue;f a0=atan2f(k.b[0].d.z,k.b[0].d.x);int en=0;for(size_t i=1;i<k.b.size();i++)if(k.b[i].s<k.b[en].s)en=i;a0=atan2f(k.b[en].d.z,k.b[en].d.x);
  for(auto&b:k.b){Kenar&e=E[b.e];if(e.s>3)continue;f L=e.L-e.t0-e.t1;if(L<14)continue;f z=b.t+1.0f;for(auto&q:kes[b.e]){f s0=b.bas?q.first:e.L-q.second,s1=b.bas?q.second:e.L-q.first;if(s0<b.t+7)z=max(z,s1+.6f);}b.dur=z;f s=b.bas?z:e.L-z;P2 d;P2 p=kenarda(e,s,d);P2 dis=b.bas?d:d*-1;/*kavşaktan uzağa*/P2 gel=dis*-1;/*yaklaşan araç yönü*/P2 sol=perp(gel)*SOL;
   if(!k.isik)continue;f h=b.h;serit(p+sol*.15f,p+sol*(h-.3f),.38f,YB2,BOYA);
   // oklar: şerit başına
   if(L>30)for(int g=0;g<(b.s==1?2:1);g++){f s2=b.bas?z+6+g*13:e.L-z-6-g*13;if(s2<4||s2>e.L-4)continue;P2 d2;P2 q=kenarda(e,s2,d2);P2 ge=b.bas?d2*-1:d2,so=perp(ge)*SOL;if(b.s==1){ok(q+so*(h*.75f),ge,3);ok(q+so*(h*.25f),ge,5);}else if(b.s==2&&h>3.5f)ok(q+so*(h*.5f),ge,7);}
   // trafik ışığı: dur çizgisinin solunda; geniş yolda karşı kolda konsollu ikinci
   f fa=fabsf(remainderf(atan2f(dis.z,dis.x)-a0,PI));int faz=fa<PI/4?0:1;b.faz=faz;int dugNo=&k-&KV[0];auto koyI=[&](const char*g,P2 q){if(!GR.count(g))return;auto&v=GR[g];int t=v[0];sinyalYaz(q,sol*-1,g[4]=='k',dugNo,faz);/*u sürüş yönü, v yoldan dışarı: lamba yaklaşan araca bakar*/koy(t,q,sol*-1,1,-1,-1);IS.push_back(q);};
   if(kopruUstu(e,s,1))continue;f kw=kaldirimEn(b.s);koyI("isik",p+sol*(h+min(.7f,kw*.5f)));if(b.s==1){P2 q=k.p-dis*(b.t+.5f);(void)q;koyI("isik",p-sol*(h+min(.7f,kw*.5f)));}
   if(b.s==1&&h>4)koyI("isikkol",p+sol*(h+min(.9f,kw*.5f))-dis*.9f);}
 }
 for(auto&s:I)if(s.tur=="sari_kutu"){P2 u={cosf(s.aci*PI/180),sinf(s.aci*PI/180)},v=perp(u),c={s.x*M,s.y*M};f a=max(3.4f,s.en*M*.5f-.4f),b=max(3.4f,s.boy*M*.5f-.4f);a=min(a,8.f);b=min(b,8.f);auto P=[&](f x,f y){return c+u*x+v*y;};serit(P(-a,-b),P(a,-b),.14f,YB2,SARI);serit(P(-a,b),P(a,b),.14f,YB2,SARI);serit(P(-a,-b),P(-a,b),.14f,YB2,SARI);serit(P(a,-b),P(a,b),.14f,YB2,SARI);
  for(f t=-(a+b)+1.4f;t<a+b;t+=1.6f){/*x - y = t*/f x0=max(-a,t-b),x1=min(a,t+b);if(x1-x0>.3f)serit(P(x0,x0-t),P(x1,x1-t),.1f,YB2,SARI);x0=max(-a,t-b);x1=min(a,t+b);/*x + y = t*/if(x1-x0>.3f)serit(P(x0,t-x0),P(x1,t-x1),.1f,YB2,SARI);}}
}

// kaldırım eşyası: durak, bank, çöp kutusu, tabela, posta kutusu, bisikletlik, saksı, park metre, şarj, baba, tel direği
static void kaldirimEsya(){int say=0;auto k1=[&](const char*g,P2 q,P2 sol,int k=-1){if(!GR.count(g)||GR[g].empty())return;auto&v=GR[g];koy(v[k>=0?k%v.size():RI(0,v.size()-1)],q,sol*-1,1,-1,-1);say++;};vector<P2> durak;
 for(size_t i=0;i<E.size();i++){Kenar&e=E[i];if(e.s>3)continue;f h=yariEn(e.s),kw=kaldirimEn(e.s),a=e.t0+9,b=e.L-e.t1-9;for(int y=-1;y<2;y+=2){f s=a+R(0,12);while(s<b){P2 d;P2 p=kenarda(e,s,d);P2 ile=d*(f)(y*SOL),sol=perp(ile)*SOL;/*bu yakanın sürüş yönü ve dışı*/f adim=R(11,24);if(kopruUstu(e,s,8)||donelde2(p)){s+=adim;continue;}P2 q=p+sol*(h+.62f);bool cars=false;{int X=floorf(q.x/GK),Z=floorf(q.z/GK);for(int m=-1;m<2;m++)for(int n=-1;n<2;n++)for(P2 z:agz[{X+m,Z+n}])if(len(z-q)<2.2f)cars=true;}for(P2 z:IS)if(len(z-q)<3)cars=true;if(cars||suda(q)){s+=3;continue;}
   f z=HSH(i*7+(int)s,y+9);bool dar=kw<2;
   if(!dar&&e.s<=2&&s>a+16&&s<b-16){bool yk=false;for(P2 w:durak)if(len(w-q)<230)yk=true;if(!yk){durak.push_back(q);k1("e_durak",p+sol*(h+kw*.72f),sol);k1("e_durakbayrak",p+sol*(h+.5f)+ile*4.f,sol);P2 k=p+sol*(h-1.3f);
#ifdef SK_BOYA_VAR
#endif
      sk_yazi(k-ile*3.f,ile,YB2,"BUS",1.7f,2.2f,SARI);serit(k-ile*9.f+sol*-1.2f,k+ile*9.f+sol*-1.2f,.13f,YB2,SARI);s+=26;continue;}}
   if(z<.13f)k1("e_cop",q,sol);else if(z<.27f)k1("e_tabela",p+sol*(h+.38f),sol,(int)(HSH(i,(int)s)*12)%12==2?3:(int)(HSH(i,(int)s)*12));else if(z<.36f&&!dar)k1("e_bank",p+sol*(h+kw-.5f),sol*-1);else if(z<.42f)k1("e_babalar",p+sol*(h+.35f),sol);else if(z<.47f&&!dar)k1("e_bisikletlik",p+sol*(h+1.1f),sol);else if(z<.54f&&!dar)k1("e_saksi",q,sol);else if(z<.59f)k1("e_posta",q,sol);else if(z<.62f&&!dar)k1("e_telkulube",p+sol*(h+.8f),sol);else if(z<.68f)k1("e_pano",p+sol*(h+kw-.35f),sol);else if(z<.72f&&e.s==2)k1("e_parkmetre",q,sol);else if(z<.76f&&!dar)k1("e_sarj",q,sol);else if(z<.79f)k1("e_hidrant",q,sol);else if(z<.84f&&!dar&&e.s<3)k1("e_kafe",p+sol*(h+kw-.9f),sol);else if(z<.89f)k1("e_bidon",p+sol*(h+kw-.45f),sol);else if(z<.912f&&!dar&&e.s<3)k1("e_atm",p+sol*(h+kw-.75f),sol);
   s+=adim;}}
  // yol çalışması: birkaç sokakta
  if(e.s==3&&e.L>90&&HSH(i,21)<.035f){P2 d;P2 p=kenarda(e,e.L*.5f,d);k1("e_yolcalisma",p+perp(d)*(h-1.6f),perp(d));}}
 fprintf(stderr,"kaldırım eşyası %d, durak %zu\n",say,durak.size());}
