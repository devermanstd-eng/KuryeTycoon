// Dönel kavşaklar (ada). Şehirde: yeri olan büyük kavşaklar; kırda: çevre yolu ile ana yolların kesişimi. Sağdan akış: saat yönünün tersine dönülür.
struct Donel{P2 c;f ri,ro;bool sehir;vector<P2> kol;/*dışa yön*/};static vector<Donel> DN;
static bool adaDugum(int v){for(auto&d:DN)if(d.sehir&&len(d.c-KV[v].p)<2)return true;return false;}
static bool halkaMi(size_t i){static vector<char> h;if(h.size()!=KY.size()){h.clear();for(auto&k:KY){f L=0;for(size_t j=0;j+1<k.p.size();j++)L+=len(k.p[j+1]-k.p[j]);h.push_back(k.s==3&&L>1500);}}return h[i];}
static f kyPay(size_t i){return halkaMi(i)?21.f:KY[i].s==1?13.f:8.f;}
static bool donelde(P2 q,f pay){for(auto&d:DN)if(fabsf(q.x-d.c.x)<40&&len(q-d.c)<d.ro+pay)return true;return false;}
static void sehirDonel(){int n=0;vector<pair<f,int>> s;for(size_t i=0;i<KV.size();i++){auto&k=KV[i];int a=0,b=0;for(auto&z:k.b){a+=z.s==1;b+=z.s<=2;}if(k.b.size()<3||b<1)continue;s.push_back({-(f)(a*2+b+(int)k.b.size())+HSH(i,41)*1.5f,(int)i});}sort(s.begin(),s.end());
 for(auto&w:s){auto&k=KV[w.second];if(n>=4)break;/*u405: ada seyrek; kalan kavşaklar ışıklı ya da yol ver*/bool uz=true;for(auto&d:DN)if(len(d.c-k.p)<420)uz=false;if(!uz)continue;int a=0;for(auto&z:k.b)a+=z.s==1;for(f ri:{a>1?7.5f:6.f,5.f}){f ro=ri+(a>1&&ri>5?8.2f:6.f);bool ok=true;for(int j=0;j<40&&ok;j++){f t=j*2*PI/40;for(f r:{ro*.5f,ro,ro+1.5f}){P2 q=k.p+P2{cosf(t),sinf(t)}*r;if(binada(q,.4f)||suda(q)||ozelde(q)){ok=false;break;}}}for(auto&z:k.b)if(kopruUstu(E[z.e],z.bas?2.f:E[z.e].L-2,ro+6))ok=false;/*en az üç kol yeterince uzun*/for(auto&z:k.b)if(E[z.e].L<ro+5)ok=false;if(!ok)continue;Donel d{k.p,ri,ro,true};for(auto&z:k.b)d.kol.push_back(z.d);DN.push_back(d);k.isik=false;n++;break;}}
 fprintf(stderr,"şehirde dönel kavşak %d\n",n);}
static void donelCiz(const Donel&d,int no){OBJ++;if(getenv("YERLER"))fprintf(stderr,"@donel%d %.0f %.0f\n",d.sehir,d.c.x,d.c.z);const f y=d.sehir?.087f:.118f;int n=max(28,(int)(d.ro*3.2f));auto P=[&](f r,f a,f h){return V3{d.c.x+cosf(a)*r,h,d.c.z+sinf(a)*r};};auto halka=[&](f r0,f r1,f h,V3 c,Mat m,f h1=-1){if(h1<0)h1=h;for(int i=0;i<n;i++){f a=i*2*PI/n,b=(i+1)*2*PI/n;V3 q0=P(r0,a,h),q1=P(r0,b,h),q2=P(r1,b,h1),q3=P(r1,a,h1);V3 nn=norm(V3{cosf((a+b)/2)*(h-h1)/max(.1f,r1-r0),1,sinf((a+b)/2)*(h-h1)/max(.1f,r1-r0)});quad(q0,q1,q2,q3,nn,c,m);}};
 auto kolda=[&](f a,f pay){for(P2 k:d.kol){f z=fabsf(remainderf(a-atan2f(k.z,k.x),2*PI));if(z*d.ro<pay)return true;}return false;};
 if(!d.sehir)halka(d.ri-.02f,d.ro,y,hx(0x5d5a63),ASFALT);/*şehirde asfaltı ve dış bordürü yol alanından (yolag.h)*/
 // dış kaldırım ve bordür (kolların arasında)
 const int nb=n;if(!d.sehir)for(int i=0;i<nb;i++){f a=i*2*PI/nb,b=(i+1)*2*PI/nb,m=(a+b)/2;if(d.sehir){P2 v={cosf(m),sinf(m)};bool yol=false;for(f r:{.1f,.6f,1.2f,2.2f})if(asfaltta(d.c+v*(d.ro+r)))yol=true;if(yol)continue;}else if(kolda(m,17.f))continue;quad(P(d.ro,a,y+.05f),P(d.ro,b,y+.05f),P(d.ro+.3f,b,y+.05f),P(d.ro+.3f,a,y+.05f),UP,KERB,LINE);if(d.sehir)quad(P(d.ro+.3f,a,y+.03f),P(d.ro+.3f,b,y+.03f),P(d.ro+2.3f,b,y+.03f),P(d.ro+2.3f,a,y+.03f),UP,hx(0xb0a69a),KALDIRIM);}
 // ada: bordür, taş kuşak, tümsek çim
 f r2=d.ri-.35f,r3=d.ri-(d.sehir?1.3f:2.4f);halka(r2,d.ri,.24f,KERB,LINE);for(int i=0;i<n;i++){f a=i*2*PI/n,b=(i+1)*2*PI/n;quad(P(d.ri,a,y),P(d.ri,b,y),P(d.ri,b,.24f),P(d.ri,a,.24f),V3{cosf(a),0,sinf(a)},KERB*.8f,LINE);}
 halka(r3,r2,.25f,hx(0x9d6a5a),PAVE);f th=d.sehir?.75f:1.8f;halka(r3*.5f,r3,th*.8f,hx(0x7f8c5c),GRASS,.26f);halka(0,r3*.5f,th,hx(0x84915f),GRASS,th*.8f);
 // şerit çizgisi, dönüş okları, yol ver
 if(d.ro-d.ri>7.5f){f r=(d.ri+d.ro)/2;for(int i=0;i<n;i+=2){f a=i*2*PI/n,b=a+1.2f*PI/n;quad(P(r-.07f,a,y+.018f),P(r-.07f,b,y+.018f),P(r+.07f,b,y+.018f),P(r+.07f,a,y+.018f),UP,BOYA,PLAIN);}}
 for(P2 k:d.kol){f a=atan2f(k.z,k.x);f en=d.sehir?3.2f:11.f;/*giren aracın yarısı*/for(f o=.4f;o<en;o+=1.1f){f t=a-SAG*o/d.ro,t2=t-SAG*.6f/d.ro;/*yaklaşan aracın sağı*/quad(P(d.ro-.55f,t,y+.018f),P(d.ro-.55f,t2,y+.018f),P(d.ro-.2f,t2,y+.018f),P(d.ro-.2f,t,y+.018f),UP,BOYA,PLAIN);}
  // yön levhası adada, giren aracın karşısında
  auto it=GR.find("e_tabela");if(it!=GR.end()&&it->second.size()>4){P2 q=d.c+k*(d.ri-.8f);koy(it->second[4],q,perp(k*-1)*-SAG,1,-1,-1);if(!d.sehir)Y.back().tx=-1;}}
 // ada süsü
 auto es=[&](const char*g,P2 q,P2 yo){if(GR.count(g)){koy(GR[g][no%GR[g].size()],q,yo,1,-1,-1);if(!d.sehir)Y.back().tx=-1;}};
 if(d.sehir){if(no%3==0&&d.ri>5)es("e_heykel",d.c+P2{0,1.7f},{0,1});else if(no%3==1&&d.ri>5.8f)es("e_fiskiye",d.c+P2{0,3.3f},{0,1});else koy(AG_K[no%AG_K.size()],d.c,{1,0},.8f,-1,-1);for(int i=0;i<6;i++){f a=i*PI/3+.4f;P2 v={cosf(a),sinf(a)};es("e_cicek",d.c+v*(d.ri*.62f),v);}}
 else{for(int i=0;i<9;i++){f a=i*2*PI/9+no;P2 v={cosf(a),sinf(a)};int s=AG_KIR[(no*31+i*17)%AG_KIR.size()];koy(s,d.c+v*(d.ri*(i%3?.55f:.25f)),v,.8f,-1,-1);Y.back().tx=-1;}for(int i=0;i<6;i++){f a=i*PI/3;P2 v={cosf(a),sinf(a)};es("lamba",d.c+v*(d.ro+1.f),v*-1);}}}
