// Boşluk doldurma: şehir içinde binasız kalan yerlere (blok içleri, çarşı arkaları, köşeler) bina, otopark, garaj sırası, avlu ve ağaç kümesi.
// Yol ve arsa düzenine dokunmaz; yalnız görüntü.
static vector<char> DOL;static const f DH=1.5f;static int DGX,DGY;
static bool dbos(P2 q){int x=lrintf(q.x/DH),y=lrintf(q.z/DH);return x>0&&y>0&&x<DGX-1&&y<DGY-1&&!DOL[(size_t)y*DGX+x];}
static bool drect(P2 c,P2 u,f a,f b){P2 v=perp(u);for(f r=-b;r<=b+.01f;r+=min(DH,b))for(f p=-a;p<=a+.01f;p+=min(DH,a))if(!dbos(c+u*p+v*r))return false;return true;}
static void dyaz(P2 c,P2 u,f a,f b,f pay){P2 v=perp(u);for(f r=-b-pay;r<=b+pay;r+=DH*.7f)for(f p=-a-pay;p<=a+pay;p+=DH*.7f){P2 q=c+u*p+v*r;int x=lrintf(q.x/DH),y=lrintf(q.z/DH);if(x>=0&&y>=0&&x<DGX&&y<DGY)DOL[(size_t)y*DGX+x]=1;}}
struct Otopark{P2 c,u;f a,b;};static vector<Otopark> OTO;struct Avlu{P2 c,u;f a,b;int tur;P2 on={0,0};/*bağlandığı yol noktası*/};static vector<Avlu> AVL;
static void doldur(){DGX=145*M/DH;DGY=135*M/DH;DOL.assign((size_t)DGX*DGY,0);
 auto poli=[&](const Poly&p,char v){P2 mn={1e9,1e9},mx={-1e9,-1e9};for(P2 q:p){mn={min(mn.x,q.x),min(mn.z,q.z)};mx={max(mx.x,q.x),max(mx.z,q.z)};}for(int y=max(0,(int)(mn.z/DH));y<=min(DGY-1,(int)(mx.z/DH)+1);y++)for(int x=max(0,(int)(mn.x/DH));x<=min(DGX-1,(int)(mx.x/DH)+1);x++)if(icinde(p,{x*DH,y*DH}))DOL[(size_t)y*DGX+x]=v;};
 for(auto&c:C)poli(c.p,1);for(auto&p:SU){poli(p,1);for(size_t i=0;i<p.size();i++){P2 a=p[i],b=p[(i+1)%p.size()];f L=len(b-a);for(f s=0;s<L;s+=2)dyaz(a+(b-a)*(s/L),{1,0},5,5,0);}}for(auto&p:PARK)poli(p,1);for(auto&p:MEZAR)if(p.size()>2)poli(p,1);for(auto&p:OZP)poli(p,1);for(auto&p:RAY)for(size_t i=0;i+1<p.size();i++){P2 e=p[i+1]-p[i];f L=len(e);for(f s=0;s<=L;s+=2)dyaz(p[i]+e*(s/max(L,.01f)),{1,0},6,6,0);}
 for(size_t kk=0;kk<KY.size();kk++)for(size_t i=0;i+1<KY[kk].p.size();i++){auto&k=KY[kk];f py=kyPay(kk);P2 e=k.p[i+1]-k.p[i];f L=len(e);for(f s=0;s<=L;s+=3){P2 q=k.p[i]+e*(s/max(L,.01f));if(q.x>0&&q.z>0&&q.x<144*M&&q.z<134*M)dyaz(q,{1,0},py,py,0);}}
 for(auto&k:AY)dyaz(k.c,k.U,k.a,k.b,1.6f);{P2 my={69*M,70*M};for(int y=0;y<DGY;y++)for(int x=0;x<DGX;x++)if(len(P2{x*DH,y*DH}-my)<44)DOL[(size_t)y*DGX+x]=1;}
 // ev bahçeleri dolu sayılır (arka bahçe en çok 14 m)
 for(auto&a:A){if(a.yok)continue;bool ev=a.tur=="teras"||a.tur=="ikiz"||a.tur=="villa"||a.tur=="park_villa"||a.tur=="ucra"||a.tur=="park_teras"||a.tur=="sanayi"||a.tur=="avm"||a.tur=="kule"||a.tur=="kampus";f g=a.geri+a.bina;f D=ev?min(a.derin,g+14.f):g+1;P2 V=a.yon()*-1,U={V.z,-V.x};dyaz(a.on()+V*(D/2),U,a.en/2,D/2,.2f);}
 // şehir içi: arsaya yakın yer
 vector<char> ic((size_t)DGX*DGY,0);for(auto&a:A){P2 q=a.on();int r=78/DH,X=q.x/DH,Y=q.z/DH;for(int y=-r;y<=r;y+=1)for(int x=-r;x<=r;x+=1)if(x*x+y*y<r*r&&X+x>=0&&Y+y>=0&&X+x<DGX&&Y+y<DGY)ic[(size_t)(Y+y)*DGX+X+x]=1;}
 // en yakın yolun yönü
 map<pair<int,int>,vector<pair<P2,P2>>> yn;for(auto&e:E)for(f s=0;s<e.L;s+=6){P2 d;P2 p=kenarda(e,s,d);yn[{(int)floorf(p.x/30),(int)floorf(p.z/30)}].push_back({p,d});}
 auto yol=[&](P2 q,P2&d,P2&on)->f{f m=1e9;int X=floorf(q.x/30),Y=floorf(q.z/30);for(int a=-2;a<3;a++)for(int b=-2;b<3;b++){auto it=yn.find({X+a,Y+b});if(it!=yn.end())for(auto&z:it->second){f l=len(z.first-q);if(l<m){m=l;d=z.second;on=z.first;}}}return m;};
 P2 mer={69*M,70*M};int say=0,oto=0,gar=0,avl=0;
 auto dene=[&](const char*g,int deneme,int cok,f enUzak,f merR0,f merR1,f pay)->int{if(!GR.count(g))return 0;int k=0;for(int t=0;t<deneme&&k<cok;t++){P2 q={R(20,143*M),R(20,133*M)};if(!ic[(size_t)(int)(q.z/DH)*DGX+(int)(q.x/DH)]||!dbos(q))continue;f mu=len(q-mer);if(mu<merR0||mu>merR1)continue;P2 d,on;f uz=yol(q,d,on);if(uz>enUzak)continue;int s=GR[g][RI(0,GR[g].size()-1)];auto&S=SB[s];P2 yo=perp(d);if(dot(on-q,yo)<0)yo=yo*-1;if(!drect(q,d,S.w/2+pay,S.d/2+pay))continue;/*yola doğru kaydır*/while(drect(q+yo*1.f,d,S.w/2+pay,S.d/2+pay)&&dot(on-q,yo)>S.d/2+3)q=q+yo*1.f;P2 bas=q+yo*(S.d/2);koy(s,bas,yo,1,-1,-1);P2 V=yo*-1,U={V.z,-V.x};AY.push_back({q,U,V,S.w/2,S.d/2});int ai=AY.size()-1;f r=hypotf(S.w,S.d)/2+3;for(int gx=floorf((q.x-r)/GK);gx<=floorf((q.x+r)/GK);gx++)for(int gy=floorf((q.z-r)/GK);gy<=floorf((q.z+r)/GK);gy++)ayz[{gx,gy}].push_back(ai);dyaz(q,d,S.w/2,S.d/2,2.4f);{bool acik=true;P2 e=on-bas;f l=len(e);for(f t=3;t<l-10&&acik;t+=2)if(!dbos(bas+e*(t/l)))acik=false;AVL.push_back({q,d,S.w/2+2.2f,S.d/2+2.2f,0,acik?on:P2{0,0}});if(acik)for(f t=0;t<l;t+=1.5f)dyaz(bas+e*(t/l),d,1.6f,1.6f,0);}k++;}return k;};
 auto otopark=[&](int ust){for(f b:{17.f,8.5f})for(int t=0;t<60000&&oto<ust;t++){P2 q={R(20,143*M),R(20,133*M)};if(!dbos(q)||!ic[(size_t)(int)(q.z/DH)*DGX+(int)(q.x/DH)])continue;P2 d,on;if(yol(q,d,on)>b+30)continue;f a=R(9,24);if(!drect(q,d,a,b))continue;OTO.push_back({q,d,a,b});dyaz(q,d,a,b,1.5f);oto++;}};otopark(24);
 for(const char*g:{"y_fabrika","y_ofis","y_loft","y_blok60","y_modern_apart","y_otel_kule"})say+=dene(g,90000,g==string("y_fabrika")?5:g==string("y_otel_kule")?6:g==string("y_ofis")?22:30,g==string("y_fabrika")?80:60,g==string("y_fabrika")?450:60,g==string("y_otel_kule")?520:1100,2);
 for(auto&g:DOLGU_EK)say+=dene(g.c_str(),50000,16,60,60,1000,2);
 for(const char*g:{"carsiblok","kampus","sanayi"})say+=dene(g,70000,g==string("sanayi")?40:60,55,60,1000,1.8f);
 // otoparklar: önce birkaç büyük, binalardan sonra kalan yere
 otopark(95);
 // garaj sıraları ve küçük arka yapılar
 for(const char*g:{"y_garaj","y_atolye","tekdukkan"})gar+=dene(g,60000,70,70,0,1200,.8f);
 // küçük avlular: oturma, çiçeklik, ağaç
 for(int t=0;t<90000&&avl<420;t++){P2 q={R(20,143*M),R(20,133*M)};if(!dbos(q)||!ic[(size_t)(int)(q.z/DH)*DGX+(int)(q.x/DH)])continue;P2 d,on;if(yol(q,d,on)>60||!binada(q,12))continue;f a=R(4,9),b=R(3.5f,7);if(!drect(q,d,a,b))continue;AVL.push_back({q,d,a,b,1+RI(0,3)});dyaz(q,d,a,b,2);avl++;}
 fprintf(stderr,"boşluk dolgusu: bina %d, otopark %d, küçük yapı %d, avlu %d\n",say,oto,gar,avl);}
// zemini ve küçük eşyası (cevre içinde çağrılır)
static void dolguZemin(){V3 as=hx(0x68646c),tas=hx(0xc4b8a4),cim=hx(0x7f8c5c);
 auto yer=[&](P2 c,P2 u,f a,f b,f y,V3 col,Mat m){P2 v=perp(u);OBJ++;int n=max(1,(int)ceilf(a/4));for(int i=0;i<n;i++){f p=-a+2*a*i/n,q=-a+2*a*(i+1)/n;auto P=[&](f x,f z){P2 w=c+u*x+v*z;return V3{w.x,y,w.z};};quad(P(p,-b),P(q,-b),P(q,b),P(p,b),UP,col,m);}};
 auto es=[&](const char*g,P2 q,P2 yo){if(GR.count(g)&&!GR[g].empty())koy(GR[g][RI(0,GR[g].size()-1)],q,yo,1,-1,-1);};
 for(auto&o:OTO){P2 v=perp(o.u);yer(o.c,o.u,o.a+.6f,o.b+.6f,.031f,hx(0xb0a69a),KALDIRIM);yer(o.c,o.u,o.a,o.b,.046f,as,ASFALT);bool cift=o.b>12;for(int s=-1;s<2;s+=2){if(!cift&&s>0)continue;for(int kat=0;kat<(cift?1:1);kat++)for(f x=-o.a+1.4f;x+2.5f<o.a-1;x+=2.5f){P2 q=o.c+o.u*x+v*(s*(o.b-.2f)),r=q-v*(s*4.9f);serit(q,r,.1f,.062f,BOYA);if(CH(.62f))araba(o.c+o.u*(x+1.25f)+v*(s*(o.b-2.7f)),v*(f)(CH(.6f)?s:-s));}}
  if(cift)for(f x=-o.a+1.4f;x+2.5f<o.a-1;x+=2.5f)for(int s=-1;s<2;s+=2)if(o.b>16){P2 q=o.c+o.u*x,r=q+v*(s*4.9f);serit(q,r,.1f,.062f,BOYA);if(CH(.6f))araba(o.c+o.u*(x+1.25f)+v*(s*2.6f),v*(f)(CH(.5f)?1:-1));}
  for(int s=-1;s<2;s+=2)for(f x=-o.a+1.6f;x<o.a-1;x+=3.2f){P2 q=o.c+o.u*x+v*(s*(o.b+1.05f));if(asfaltta(q)||kaldirimda(q)||binada(q,.7f)||ozelde(q)||suda(q))continue;if((int)((x+o.a)/3.2f)%4==2)agac(q,6,true);else bahce("b_dip",q,v*(f)-s,1);}/*otoparkın iki yanı ekili*/es("lamba",o.c+o.u*(o.a+.3f),o.u*-1);}
 for(auto&a:AVL){P2 v=perp(a.u);if(a.tur==0){if(a.on.x>0){P2 yo=perp(a.u);if(dot(a.on-a.c,yo)<0)yo=yo*-1;P2 s=a.c+yo*a.b,e=a.on-s;f l=len(e);int n=max(1,(int)(l/5));if(l>3)for(int i=0;i<n;i++)serit(s+e*(i/(f)n),s+e*((i+1)/(f)n),2.8f,.036f,hx(0xb0a69a),KALDIRIM);}yer(a.c,a.u,a.a,a.b,.034f,tas*R(.95f,1.02f),KALDIRIM);continue;}/*bina dibi bitkileri: cevre()*/
  bool y=a.tur==1||a.tur==4;yer(a.c,a.u,a.a,a.b,.033f,y?cim:tas,y?GRASS:KALDIRIM);
  /*taş kenarlık*/for(int z=-1;z<2;z+=2){serit(a.c-a.u*a.a+v*(z*a.b),a.c+a.u*a.a+v*(z*a.b),.3f,.05f,hx(0xd2c8b6));serit(a.c-v*a.b+a.u*(z*a.a),a.c+v*a.b+a.u*(z*a.a),.3f,.05f,hx(0xd2c8b6));}
  if(y){agac(a.c,4.5f,min(a.a,a.b)<5.5f);for(int i=0;i<4;i++)bahce("b_cali",a.c+a.u*((i&1?1:-1)*(a.a-1.2f))+v*((i&2?1:-1)*(a.b-1.1f)),v*(i&2?-1.f:1.f));for(int z=-1;z<2;z+=2)if(a.a>5)bahce("b_dip",a.c+v*(z*(a.b-.7f)),v*(f)-z);es("e_bank",a.c+a.u*(a.a*.45f),v);for(int i=0;i<3;i++)bahce("b_cayir",a.c+a.u*R(-a.a*.6f,a.a*.6f)+v*R(-a.b*.5f,a.b*.5f),v);}
  else if(a.tur==2){if(a.a>5.5f){bahce("b_ada",a.c,v);bahce("b_masa",a.c+a.u*(a.a-1.6f),v);bahce("b_masa",a.c-a.u*(a.a-1.6f),v);}else{bahce("b_masa",a.c-a.u*1.4f,v);bahce("b_masa",a.c+a.u*1.4f,v);}for(int z=-1;z<2;z+=2)bahce("b_saksi",a.c+a.u*(z*(a.a-1))+v*(a.b-.6f),v*-1);}
  else{bahce("b_konteyner",a.c-a.u*(a.a*.6f)+v*(a.b-.8f),v*-1);bahce("b_konteyner",a.c-a.u*(a.a*.6f-1.7f)+v*(a.b-.8f),v*-1);bahce("b_kasa",a.c+a.u*(a.a*.3f)+v*(a.b-.8f),v*-1);if(a.a>5)araba(a.c-v*(a.b*.35f),a.u);es("e_bisikletlik",a.c+a.u*(a.a*.6f)-v*(a.b*.5f),v);}}
}
