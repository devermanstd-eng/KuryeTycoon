// Şehir dışı sanayi bölgesi: kargo aktarma merkezi, şeker, araç, lastik, çimento, süt, mobilya fabrikaları, enerji santrali, geri dönüşüm tesisi
// ve bölge parçaları (giriş takı, trafo, su kulesi). core.h ... tesis.h'den sonra include edilir.
// Her üretici arsanın tamamını çizer: u 0..w, v 0..d, giriş yolu v=0 (-v). Adlar fb_, yardımcılar fbk_ ile başlar. Markalar uydurmadır.
// Duman ağızları dosya sonundaki FB_BACA tablosunda (yerel u,v,y; LOD'dan ve k'den bağımsız).
// Araçlar modele gömülmez: ParkYer türleri 0 otomobil, 1 panelvan, 22 kutu kamyon ve YENİ: 23 tır (16,5 m), 24 damperli kamyon. Yarı römorklar (dorse) duran nesnedir, modele dahildir.
#pragma once
#include "tesis.h"
// ------------------------------------------------------------------ ortak parçalar
static const V3 FB_SAC=hx(0xc9cccd),FB_SACK=hx(0x9b9fa4),FB_KOYU=hx(0x3b3f48),FB_KREM=hx(0xeee9dd),FB_BETON=hx(0xc2bbae),FB_PAS=hx(0x9a5f43),FB_CELIK=hx(0x7f868e),FB_KIR=hx(0xb84136),FB_BEYAZ=hx(0xeeebe2),FB_CATI=hx(0xb5b2ae);
#ifdef FB_OLC
struct FbAgiz{f u,v,y,cap;int tur;};static vector<FbAgiz> FB_AGIZ;
static void fbk_agiz(f u,f v,f y,f cap,int tur){FB_AGIZ.push_back({u,v,y,cap,tur});}
#else
static inline void fbk_agiz(f,f,f,f,int){}
#endif
static set<int> FBK_KORU; // budanmayacak nesneler (uzakta da görünmesi gereken bacalar)
static void fbk_tir(const Fr&F,f u,f v,int yon){ts_ar(F,u,v,yon,23);}
static void fbk_damper(const Fr&F,f u,f v,int yon){ts_ar(F,u,v,yon,24);}
static Fr fbk_yon(const Fr&F,f u,f v,int yon){return anit_don(F,u,v,yon);}
// merdiven: iki kol + seyrek basamak (yüksek bacada ucuz)
static void fbk_mrd(V3 o,V3 n,f h,V3 c,f adim=.8f){if(LOD)return;V3 s=cross(UP,n);for(int i=0;i<2;i++){V3 a=o+s*(i?.26f:-.26f)+n*.16f;kn_cb(a,a+UP*h,.035f,c);}int m=(int)(h/adim);for(int i=0;i<m;i++){V3 a=o+n*.17f+UP*(.35f+i*adim);quad(a-s*.24f-UP*.05f,a+s*.24f-UP*.05f,a+s*.24f+UP*.05f,a-s*.24f+UP*.05f,n,c*1.05f,LINE);}}
// çepeçevre çalışma sahanlığı (halka + korkuluk)
static void fbk_sahanlik(const Fr&F,f u,f v,f r,f en,f y,V3 c,V3 kor,int n=12){if(LOD==2)return;int m=LOD?6:min(n,10);for(int i=0;i<m;i++){f p=i*6.28318f/m,q=(i+1)*6.28318f/m;auto P=[&](f a,f R1,f h){return F.P(u+cosf(a)*R1,v+sinf(a)*R1,y+h);};V3 d=P((p+q)/2,1,0)-F.P(u,v,y);quad(P(p,r,.12f),P(q,r,.12f),P(q,r+en,.12f),P(p,r+en,.12f),UP,c,LINE);quad(P(p,r+en,-.12f),P(q,r+en,-.12f),P(q,r+en,.12f),P(p,r+en,.12f),d,c*.8f,LINE);if(!LOD){quad(P(p,r,-.12f),P(q,r,-.12f),P(q,r+en,-.12f),P(p,r+en,-.12f),UP*-1,c*.6f,LINE);for(int s=1;s<2;s++)quad(P(p,r+en-.03f,.62f+s*.48f),P(q,r+en-.03f,.62f+s*.48f),P(q,r+en-.03f,.70f+s*.48f),P(p,r+en-.03f,.70f+s*.48f),d,kor,LINE),quad(P(p,r+en-.05f,.62f+s*.48f),P(q,r+en-.05f,.62f+s*.48f),P(q,r+en-.05f,.70f+s*.48f),P(p,r+en-.05f,.70f+s*.48f),d*-1,kor*.85f,LINE);{V3 t=norm(P(q,r,0)-P(p,r,0))*.05f,a=P(p,r+en-.02f,.1f);for(int z=-1;z<2;z+=2)quad(a-t,a+t,a+t+UP*1.f,a-t+UP*1.f,d*(f)z,kor,LINE);}}}}
// çalışan baca: gövde + uçta kuşaklar, ağızda bilezik ve is karası. Ağız kotu tam y1. bant: kuşak sayısı
static void fbk_baca(const Fr&F,f u,f v,f y0,f y1,f r0,f r1,int tur,V3 c,V3 b1,V3 b2,int bant=4,f bh=2.2f,int n=14,int sah=1){OBJ++;if(LOD)FBK_KORU.insert(OBJ);V3 q=F.P(u,v,0);f h=y1-y0;auto Rr=[&](f y){return r0+(r1-r0)*(y-y0)/h;};f yb=y1-bant*bh;
 kn_sil(q+UP*y0,yb-y0,r0,Rr(yb),n,c,PLAIN,false);if(LOD==2){if(bant&&r0<1.4f)kn_sil(q+UP*yb,y1-yb,Rr(yb),r1,n,b1,PLAIN,true);else if(bant){kn_sil(q+UP*yb,(y1-yb)*.5f,Rr(yb),Rr((y1+yb)/2),n,b1,PLAIN,false);kn_sil(q+UP*(y1+yb)*.5f,(y1-yb)*.5f,Rr((y1+yb)/2),r1,n,b2,PLAIN,true);}}
 else{for(int i=0;i<bant;i++){f a=yb+i*bh;kn_sil(q+UP*a,bh,Rr(a),Rr(a+bh),n,i&1?b2:b1,PLAIN,false);}
  kn_sil(q+UP*(y1-.45f),.45f,r1+.10f,r1+.14f,n,FB_KOYU*1.25f,PLAIN,true);{int m=LOD?6:n;for(int i=0;i<m;i++){f p=i*6.28318f/m,s=(i+1)*6.28318f/m;kn_u(q+UP*(y1+.02f),q+UP*(y1+.02f)+V3{cosf(p)*r1*.86f,0,sinf(p)*r1*.86f},q+UP*(y1+.02f)+V3{cosf(s)*r1*.86f,0,sinf(s)*r1*.86f},UP,hx(0x211f25),PLAIN);}}
  if(h>14&&r1>.45f)for(int i=0;i<sah;i++){f y=i?y0+h*.5f:yb-.6f;fbk_sahanlik(F,u,v,Rr(y),.85f,y,FB_CELIK,TS_SARI,LOD?6:10);}
  if(!LOD){if(h>9){V3 d=F.v3()*-1;V3 a=q+UP*(y0+.2f)+d*r0,b=q+UP*(y1-.5f)+d*r1;(void)b;int m=(int)(h/8)+1;for(int i=0;i<m;i++){f ya=y0+.2f+(h-1)*i/m,yb2=y0+.2f+(h-1)*(i+1)/m;fbk_mrd(q+UP*ya+d*(Rr(ya)+.02f),d,yb2-ya,IRON*1.3f,1.6f);}(void)a;}
   if(bant==0)for(int i=1;i<3;i++)kn_sil(q+UP*(y0+h*i/3),.16f,Rr(y0+h*i/3)+.05f,Rr(y0+h*i/3)+.05f,n,c*.8f,PLAIN,false);}}
 fbk_agiz(u,v,y1,r1*2,tur);OBJ++;}
// küçük sac çatı bacası (egzoz / havalandırma)
static void fbk_ince(const Fr&F,f u,f v,f y0,f y1,f r,int tur,V3 c=FB_SAC){OBJ++;if(LOD==2)FBK_KORU.insert(OBJ);kn_sil(F.P(u,v,y0),y1-y0,r,r,LOD==2?8:9,c,PLAIN,LOD==2);if(LOD<2){kn_sil(F.P(u,v,y1-.3f),.3f,r+.07f,r+.07f,9,c*.75f,PLAIN,true);if(!LOD){kn_sil(F.P(u,v,y1),.02f,r*.8f,r*.8f,9,hx(0x211f25),PLAIN,true);kn_sil(F.P(u,v,y0),.35f,r+.35f,r+.04f,9,c*.8f,PLAIN,false);}}fbk_agiz(u,v,y1,r*2,tur);OBJ++;}
// şerit pencere (D duvarında, düzlem içi): n göz, bazıları ışıklı
static void fbk_pen(KDuvar&D,f a,f b,f y0,f y1,int n,V3 dog,KH h,int s,f isik=.12f){if(LOD==2){D.pano(a,b,y0,y1,-.12f,mix(TS_CAM,D.c,.2f),GLASS);return;}D.del(a,b,y0,y1);if(LOD){D.pano(a,b,y0,y1,0,TS_CAM,GLASS);return;}f g=(b-a)/n;for(int i=0;i<n;){int j=i+1;bool em=h.sans(isik,900+s,i);while(j<n&&h.sans(isik,900+s,j)==em&&!em)j++;D.pano(a+g*i,a+g*j,y0,y1,.10f,em?hx(0xe6bd78):KN_CAM[h.sec(5,901+s,i)],em?EMIT:GLASS);i=j;}
 D.pano(a,b,y1-.1f,y1,.05f,dog*.8f,LINE);for(int i=0;i<=n;i++){f x=clampf(a+g*i-.05f,a,b-.1f);D.pano(x,x+.1f,y0,y1,.03f,dog,LINE);}kn_b(D.F,a-.08f,b+.08f,-.09f,0,y0-.1f,y0,dog,LINE,KO|KU);}
// yazılar budamadan sonra çizilir (orta uzaklıkta harf çizgileri budanmasın)
static vector<function<void()>> FBK_YAZI;
static void fbk_yaz(const DkD&D,const char*s,f h,V3 c,bool buyuk=false,f on=0,Mat m=LINE){string z=s;int o=OBJ;FBK_YAZI.push_back([=]{int e=OBJ;OBJ=o;ts_yaz(D,z.c_str(),h,c,buyuk,on,m);OBJ=e;});}
static void fbk_bitir(size_t bi,f a1,f a2){if(LOD){vector<Tri> k;size_t j=bi;for(size_t i=bi;i<T.size();i++)if(FBK_KORU.count(T[i].o))k.push_back(T[i]);else T[j++]=T[i];T.resize(j);ts_buda(bi,a1,a2);T.insert(T.end(),k.begin(),k.end());}FBK_KORU.clear();for(auto&y:FBK_YAZI)y();FBK_YAZI.clear();}
// ağaç: en uzakta iki ağaçtan biri
static void fbk_agac(const Fr&F,f u,f v,f h,int i,int ek=0){if(LOD==2&&i%4)return;if(LOD==1){DkK _k(u,v);anit_agac(F,u,v,h*1.06f,(i+ek)%6);return;}ts_agac(F,u,v,LOD==2?h*1.12f:h,(i+ek)%6);}
// fabrika penceresi (duvar üstünde, ucuz): düz ya da kemerli, kayıtlı. h: düz kısmın yüksekliği
static void fbk_fpen(KDuvar&D,f uc,f y,f w,f h,bool kem,V3 dog,V3 tas,f r){Face X{D.F,true};V3 g=r<.10f?hx(0xe6bd78):KN_CAM[min(4,(int)(kn_kes(r*37.7f)*5))];Mat gm=r<.10f?EMIT:GLASS;if(LOD==2){oz_pano(X,uc-w/2,uc+w/2,y,y+h+(kem?w*.3f:0),.12f,mix(TS_CAM,D.c,.2f),GLASS);return;}
 if(LOD){if(kem)oz_kemer(X,uc,w,y,y+h,.04f,g,gm);else oz_pano(X,uc-w/2,uc+w/2,y,y+h,.04f,g,gm);return;}f e=.16f;if(kem){oz_kemer(X,uc,w+2*e,y-e,y+h,.03f,tas,LINE,5);oz_kemer(X,uc,w,y,y+h,.06f,g,gm,5);}else{oz_pano(X,uc-w/2-e,uc+w/2+e,y-e,y+h+e,.03f,tas);oz_pano(X,uc-w/2,uc+w/2,y,y+h,.06f,g,gm);}
 {int nb=kem?2:1;for(int i=1;i<=nb;i++)oz_pano(X,uc-w/2+w*i/(nb+1)-.045f,uc-w/2+w*i/(nb+1)+.045f,y,y+h+(kem?w*.42f:0),.09f,dog);}int m=kem?2:1;for(int i=1;i<=m;i++){f z=kem?y+h*i/2:y+h*.5f;oz_pano(X,uc-w/2,uc+w/2,z-.045f,z+.045f,.12f,dog);}}
// arsa çevresi: seyrek direkli çit (uzun arsalar için)
static void fbk_cevre(const Fr&F,f w,f d,V3 c,std::initializer_list<P2> on,f h=2.1f){OBJ++;const f a=LOD?14.f:14.f;oz_cit(F,.3f,d-.3f,w-.3f,d-.3f,h,0,c,a);oz_cit(F,.3f,.5f,.3f,d-.3f,h,0,c,a);oz_cit(F,w-.3f,.5f,w-.3f,d-.3f,h,0,c,a);for(auto&q:on)oz_cit(F,q.x,.5f,q.z,.5f,1.3f,0,c,12.f);}
// ucuz yükleme kapısı (~60 üçgen): körük, kapak, tampon, numara, ışık
static void fbk_dok(KDuvar&D,f c,int no,V3 kor,int dur,f y0=1.2f){const f y1=y0+2.9f,g=1.3f;V3 si=hx(0x33343c),kc=hx(0xd3d5d4);if(LOD==2){D.pano(c-g-.35f,c+g+.35f,y0-.1f,y1+.45f,-.16f,mix(si,kc,dur?.15f:.55f),PLAIN);return;}
 D.pano(c-g,c+g,y0,y1,-.04f,dur==1?hx(0x6a5240):kc,dur==1?EMIT:LINE);if(!LOD){if(dur==1){D.pano(c-g,c+g,y1-.45f,y1,-.07f,kc,LINE);D.pano(c-.95f,c-.1f,y0,y0+1.25f,-.07f,hx(0xb98652),EMIT);D.pano(c+.05f,c+.95f,y0,y0+1.65f,-.07f,hx(0xc79a62),EMIT);}else{for(int i=1;i<5;i++)D.pano(c-g,c+g,y0+.58f*i-.03f,y0+.58f*i+.03f,-.07f,kc*.8f,LINE);D.pano(c-.3f,c+.3f,y0+1.62f,y0+1.95f,-.105f,TS_CAM,GLASS);}}
 for(int s=0;s<2;s++)kn_b(D.F,s?c+g:c-g-.38f,s?c+g+.38f:c-g,-.55f,0,y0,y1+.42f,si,LINE,LOD?KO:KO|KL|KR);kn_b(D.F,c-g-.0f,c+g+.0f,-.55f,0,y1,y1+.42f,si,LINE,KO|KT);if(!LOD)kn_b(D.F,c-g-.38f,c+g+.38f,-.6f,0,y1+.42f,y1+.5f,si*1.4f,LINE,KO|KU);if(LOD)return;
 for(int s=0;s<2;s++){f x=s?c+g-.25f:c-g-.05f;kn_b(D.F,x,x+.3f,-.3f,0,y0-.75f,y0-.18f,TS_SARI,LINE,KO|KL|KR|KU);}kn_b(D.F,c-g+.1f,c+g-.1f,-.4f,0,y0-.12f,y0-.02f,hx(0x9da1a5),LINE,KO|KU);
 char t[4];sprintf(t,"%d",no);Face X{D.F,true};oz_pano(X,c-.5f,c+.5f,y1+.66f,y1+1.32f,.03f,kor);dk_yaz(dk_dz(X,c,y1+.78f,.055f),t,.42f,DK_KREM);oz_pano(X,c+g+.55f,c+g+.72f,2.4f,2.6f,.04f,dur?hx(0xd9483a):hx(0x63c06a),EMIT);}
// park hâlinde yarı römork: G.U burun yönü, merkez (0,0), 13,6 x 2,5. tip 0 kapalı, 1 iskelet + konteyner, 2 paslanmaz tanker, 3 perdeli
static void fbk_dorse(const Fr&F,f u,f v,int yon,int tip,V3 c,V3 c2){OBJ++;Fr G=fbk_yon(F,u,v,yon);f y=DKY+.03f,L=6.8f,W=1.25f;V3 sa=hx(0x4a4c54);
 if(LOD==2){if(tip==2)kn_b(G,-L,L,-1.15f,1.15f,1.2f,3.5f,c,PLAIN,KHEP);else kn_b(G,-L,L,-W,W,.9f,y+3.95f,c,PLAIN,KHEP);return;}
 kn_b(G,-L+.1f,L-.1f,-.55f,.55f,y+.85f,y+1.12f,sa,LINE,KDIK);
 if(tip==2){sk_boru(2,G.P(-L+.35f,0,y+2.3f),G.P(L-.35f,0,y+2.3f),1.17f,1.17f,LOD?8:12,c,PLAIN,false);for(int s=0;s<2;s++)sk_boru(1,G.P(s?L-.35f:-L+.35f,0,y+2.3f),G.P(s?L:-L,0,y+2.3f),1.17f,.75f,LOD?8:12,c*.92f,PLAIN,true);if(!LOD){for(int i=0;i<3;i++)sk_boru(0,G.P(-3.6f+i*3.6f,0,y+2.3f),G.P(-3.45f+i*3.6f,0,y+2.3f),1.21f,1.21f,12,c2,PLAIN,false);kn_b(G,-L+1,L-1,-.3f,.3f,y+3.47f,y+3.55f,sa*1.4f,LINE,KHEP);for(int i=0;i<3;i++)kn_sil(G.P(-3.4f+i*3.4f,0,y+3.55f),.18f,.27f,.27f,7,sa*1.2f);kn_b(G,-L+.5f,-L+.62f,-1.05f,1.05f,y+1.f,y+1.35f,sa,LINE,KHEP);}}
 else{f yk=y+3.98f,ya=y+(tip==1?1.32f:1.12f);kn_b(G,-L,L,-W,W,ya,yk,c,PLAIN,KHEP|(LOD?0:KT),c*1.04f,PLAIN);for(int s=0;s<2;s++){Face X=mkFace(G.p(0,s?W:-W),G.U,G.V*(s?1:-1));oz_pano(X,-L,L,ya,ya+.18f,.025f,sa*1.2f);if(!LOD){if(tip==1)for(int i=1;i<13;i++)oz_pano(X,-L+i*1.05f-.09f,-L+i*1.05f+.09f,ya+.25f,yk-.12f,.025f,c*.84f);else if(tip==3)for(int i=0;i<9;i++)oz_pano(X,-L+.5f+i*1.55f,-L+.58f+i*1.55f,ya+.2f,yk-.1f,.03f,c*.78f);else{oz_pano(X,-L,L,ya+.55f,ya+1.f,.025f,c2);}if(tip!=1)oz_pano(X,-1.7f+(tip?0:3.f),1.7f+(tip?0:3.f),ya+1.35f,ya+2.25f,.045f,c2);}}
  if(!LOD){Face X=mkFace(G.p(-L,0),G.V,G.U*-1);oz_pano(X,-.03f,.03f,ya,yk,.03f,c*.6f);for(int s=0;s<2;s++){for(int j=0;j<2;j++)oz_pano(X,(s?.35f+j*.4f:-.4f-j*.4f),(s?.4f+j*.4f:-.35f-j*.4f),ya+.1f,yk-.1f,.03f,FB_SAC);oz_pano(X,s?.85f:-1.2f,s?1.2f:-.85f,y+.8f,y+.95f,.03f,hx(0xc0392f),EMIT);}}}
 // dingiller, ayak
 if(LOD)kn_b(G,-L+1.f,-L+4.8f,-1.15f,1.15f,y,y+.9f,hx(0x2b2a30),PLAIN,KDIK);else{for(int s=0;s<2;s++){Face X=mkFace(G.p(0,s?1.2f:-1.2f),G.U,G.V*(s?1:-1));for(int i=0;i<3;i++){f x=-L+1.5f+i*1.35f;oz_disk(X,x,y+.5f,.5f,9,0,hx(0x2b2a30),PLAIN);oz_disk(X,x,y+.5f,.24f,6,.02f,hx(0xa9acb0));}for(int i=0;i<3;i++)kn_b(G,-L+1.05f+i*1.35f,-L+1.95f+i*1.35f,s?.95f:-1.2f,s?1.2f:-.95f,y+.02f,y+.9f,hx(0x26252b),PLAIN,KL|KR);oz_pano(X,-L+5.f,L-3.2f,y+.45f,y+.85f,.02f,sa*1.35f);}for(int s=0;s<2;s++)kn_b(G,L-2.8f,L-2.6f,s?.75f:-.9f,s?.9f:-.75f,y,y+.9f,sa*1.4f,LINE,KDIK);}}
// yığın: düzensiz sırt (pancar, kömür, kireçtaşı, hurda). Uzun kenar boyunca mahya
static void fbk_yigin(const Fr&F0,f u0,f u1,f v0,f v1,f H,V3 c,V3 c2,int tohum,f puruz=.5f,f ya=DKY+.02f){OBJ++;Fr F=F0;if(v1-v0>u1-u0){F={F0.p(0,0),F0.V,F0.U};swap(u0,v0);swap(u1,v1);}f L=u1-u0,W=v1-v0;int n=max(4,(int)(L/(LOD==0?2.4f:LOD==1?4.5f:9.f))),m=LOD==0?6:LOD==1?4:2;
 auto Y=[&](int i,int j)->V3{f a=i/(f)n,b=j/(f)m;f u=u0+L*a,v=v0+W*b;f e=min(min(b,1-b)*W,min(a,1-a)*L)/(W*.5f);bool ken=i==0||j==0||i==n||j==m;f h=ken?0:H*powf(clampf(e,0,1),.8f)*(.86f+.28f*h2((int)(a*24),(int)(b*8),tohum));if(!ken&&LOD<2){u+=(h2(i,j,tohum+3)-.5f)*L/n*puruz;v+=(h2(i,j,tohum+5)-.5f)*W/m*puruz*.6f;}if(ken){f r=min(L,W)*.18f;f du=min(a,1-a)*L,dv=min(b,1-b)*W;if(du<r&&dv<r){f k=(r-du)*(r-dv)/(r*r)*.3f*r;u+=a<.5f?k:-k;v+=b<.5f?k:-k;}}return F.P(u,v,ya+h);};
 for(int i=0;i<n;i++)for(int j=0;j<m;j++){V3 A=Y(i,j),B=Y(i+1,j),C=Y(i+1,j+1),D=Y(i,j+1);f t=h2(i,j,tohum+9);kn_u(A,B,C,UP,mix(c,c2,t),PLAIN);kn_u(A,C,D,UP,mix(c,c2,h2(i,j,tohum+11)),PLAIN);}}
// boru köprüsü: a'dan b'ye (yatay), ayaklı çerçeve + yan yana borular
static void fbk_borular(V3 a,V3 b,int n,const V3*renk,f yer=DKY,f aralik=8,f r=.17f){OBJ++;V3 t=norm(b-a),s=norm(cross(t,UP));f L=sqrtf(dot(b-a,b-a)),W=n*.55f+.3f;if(LOD==2){V3 k=s*(W/2);kn_cb(a+UP*.3f,b+UP*.3f,.35f,renk[0]*.9f);(void)k;return;}
 for(int i=0;i<n;i++){V3 k=s*((i-(n-1)*.5f)*.55f)+UP*.3f;if(LOD)kn_cb(a+k,b+k,r,renk[i]);else sk_boru(0,a+k,b+k,r,r,6,renk[i],PLAIN,false);}
 int m=max(1,(int)(L/aralik));for(int i=0;i<=m;i++){V3 p=a+t*(.3f+(L-.6f)*i/m);for(int q=0;q<2;q++){V3 z=p+s*(W/2)*(q?1.f:-1.f);kn_cb({z.x,yer,z.z},z,.1f,FB_CELIK*.85f);}kn_cb(p-s*(W/2+.2f),p+s*(W/2+.2f),.1f,FB_CELIK*.85f);if(!LOD&&p.y-yer>6)kn_cb(p-s*(W/2)-UP*3,p+s*(W/2)-UP*3,.07f,FB_CELIK*.85f);}}
// torbalı toz filtresi: ayaklar, bunker hunileri, nervürlü gövde
static void fbk_filtre(const Fr&F,f u,f v,f a,f b,f y0,f y1,V3 c){OBJ++;f yh=y0+2.8f;kn_b(F,u,u+a,v,v+b,yh,y1,c,PLAIN,KHEP|KT,c*.85f,LINE);if(LOD==2){kn_b(F,u+.5f,u+a-.5f,v+.4f,v+b-.4f,y0,yh,c*.6f,PLAIN,KDIK);return;}int n=max(1,(int)(a/2.4f));for(int i=0;i<n;i++){f x0=u+a*i/n,x1=u+a*(i+1)/n,m=(x0+x1)/2;V3 A=F.P(x0+.1f,v+.1f,yh),B=F.P(x1-.1f,v+.1f,yh),C=F.P(x1-.1f,v+b-.1f,yh),D=F.P(x0+.1f,v+b-.1f,yh),P=F.P(m,v+b/2,y0+.7f);kn_u(A,B,P,F.v3()*-1,c*.8f,PLAIN);kn_u(D,C,P,F.v3(),c*.8f,PLAIN);kn_u(A,D,P,F.u3()*-1,c*.8f,PLAIN);kn_u(B,C,P,F.u3(),c*.8f,PLAIN);}
 for(int i=0;i<=n;i++)for(int s=0;s<2;s++){f x=clampf(u+a*i/n,u+.12f,u+a-.12f);kn_b(F,x-.11f,x+.11f,s?v+b-.24f:v+.02f,s?v+b-.02f:v+.24f,y0,yh,FB_CELIK,LINE,KDIK);}if(LOD)return;for(int s=0;s<4;s++){Face X=oz_yuz(F,u,u+a,v,v+b,s);f l=s<2?a:b;int m=(int)(l/1.1f);for(int i=1;i<m;i++)oz_pano(X,l*i/m-.06f,l*i/m+.06f,yh,y1-.25f,.05f,c*.82f);oz_pano(X,0,l,y1-.25f,y1,.06f,c*.75f);}for(int s=0;s<2;s++)kn_korkuluk(F.P(u,s?v+b-.1f:v+.1f,y1),F.P(u+a,s?v+b-.1f:v+.1f,y1),1.f,TS_SARI,1.8f);}
// toz siklonu: silindir + huni + çıkış borusu
static void fbk_siklon(const Fr&F,f u,f v,f y0,f y1,f r,V3 c){OBJ++;f h=y1-y0;V3 q=F.P(u,v,0);kn_sil(q+UP*(y0+h*.55f),h*.45f,r,r,12,c,PLAIN,true);{int n=12;kn_sil(q+UP*y0,h*.55f,r*.22f,r,n,c*.92f,PLAIN,false);}if(LOD<2){kn_sil(q+UP*y1,h*.14f,r*.45f,r*.45f,9,c*.85f,PLAIN,true);kn_sil(q+UP*(y0+h*.55f-.1f),.2f,r+.06f,r+.06f,12,c*.75f,PLAIN,false);}}
// yatay tank (ayaklı)
static void fbk_yatik(const Fr&F,f u,f v,int yon,f L,f r,f y,V3 c,V3 bant){OBJ++;Fr G=fbk_yon(F,u,v,yon);f h=y+r+.6f;sk_boru(2,G.P(-L/2,0,h),G.P(L/2,0,h),r,r,14,c);for(int s=0;s<2;s++)sk_boru(2,G.P(s?L/2:-L/2,0,h),G.P(s?L/2+r*.3f:-L/2-r*.3f,0,h),r,r*.55f,14,c*.93f,PLAIN,true);if(LOD==2)return;for(int s=0;s<2;s++)kn_b(G,(s?.28f:-.28f)*L-.25f,(s?.28f:-.28f)*L+.25f,-r*.8f,r*.8f,y-.05f,h-r*.45f,FB_BETON,LINE,KDIK);if(!LOD)for(int i=0;i<2;i++)sk_boru(0,G.P(-L*.12f+i*L*.2f,0,h),G.P(-L*.12f+i*L*.2f+.35f,0,h),r+.03f,r+.03f,14,bant);}
// dik tank: kubbeli üst, kuşak
static void fbk_tank(const Fr&F,f u,f v,f r,f y0,f y1,V3 c,V3 bant,bool ayak=false,bool mrd=false){OBJ++;V3 q=F.P(u,v,0);int n=r>4?20:14;if(ayak){if(LOD<2)for(int i=0;i<4;i++){f a=(i+.5f)*1.5708f;V3 p=F.P(u+cosf(a)*r*.8f,v+sinf(a)*r*.8f,y0);kn_cb(p,p+UP*1.4f,.12f,FB_CELIK);}if(LOD<2)kn_sil(q+UP*(y0+.7f),.7f,r*.3f,r,n,c*.85f,PLAIN,false);y0+=LOD==2?0:1.4f;}
 kn_sil(q+UP*y0,y1-y0,r,r,n,c,PLAIN,false);kn_sil(q+UP*y1,r*.28f,r,r*.35f,n,c*.95f,PLAIN,true);if(bant.x>=0&&LOD<2)kn_sil(q+UP*(y1-(y1-y0)*.22f),min(1.1f,(y1-y0)*.12f),r+.04f,r+.04f,n,bant,PLAIN,false);if(LOD)return;for(int i=1;i<3;i++)kn_sil(q+UP*(y0+(y1-y0)*i*.27f),.1f,r+.035f,r+.035f,n,c*.86f,PLAIN,false);if(mrd)fbk_mrd(q+UP*y0+F.v3()*-r,F.v3()*-1,y1-y0+.8f,FB_CELIK,.6f);}
// panel cephe kuşakları: taban, marka şeridi, dikiş
static void fbk_panel(KDuvar&D,f y0,f y1,V3 ana,f adim=4.f,V3 taban=hx(0x8f8a84)){if(LOD==2){if(y1>y0)D.pano(0,D.l,y0,y1,-.1f,ana,LINE);return;}D.serit(D.y0,D.y0+.7f,taban);if(y1>y0)D.serit(y0,y1,ana);ts_dikis(D,D.y0+.75f,y0-.05f,D.c*.88f,adim);if(D.h>y1+1.2f)ts_dikis(D,y1+.05f,D.h-.1f,D.c*.88f,adim);}
// çatı ışıklığı: uzun sırt feneri
static void fbk_fener(const Fr&F,f u0,f u1,f v0,f v1,f y){kn_b(F,u0,u1,v0,v1,y,y+.5f,hx(0xd9d5cc),LINE,KDIK|KU,hx(0xa9c3cc),GLASS);if(LOD)return;bool U=u1-u0>v1-v0;int n=max(1,(int)((U?u1-u0:v1-v0)/3.f));for(int i=1;i<n;i++){if(U){f x=u0+(u1-u0)*i/n;kn_yer(F,x-.06f,x+.06f,v0,v1,y+.53f,hx(0xd9d5cc),LINE);}else{f x=v0+(v1-v0)*i/n;kn_yer(F,u0,u1,x-.06f,x+.06f,y+.53f,hx(0xd9d5cc),LINE);}}}
// yön / uyarı levhası dizisi yerine: iki yüzlü yazılı ayaklı tabela
static void fbk_tabela(const Fr&F,f u,f v,f y0,f en,f boy,f ayak,V3 a,V3 b,const char*s1,f h1,const char*s2=nullptr,f h2_=0){OBJ++;if(LOD<2)for(int s=0;s<2;s++)kn_b(F,s?u+en/2-.5f:u-en/2+.3f,s?u+en/2-.3f:u-en/2+.5f,v-.1f,v+.1f,y0,y0+ayak,FB_KOYU,LINE,KDIK);kn_b(F,u-en/2,u+en/2,v-.16f,v+.16f,y0+ayak,y0+ayak+boy,a,LINE,KHEP|KT);for(int s=0;s<2;s++){Face X=mkFace(F.p(u,v+(s?.16f:-.16f)),F.U,F.V*(s?1:-1));if(LOD<2)oz_pano(X,-en/2,en/2,y0+ayak,y0+ayak+.16f,.025f,b);f yk=s2?y0+ayak+boy*.52f:y0+ayak+(boy-h1)*.5f+.05f;if(!s)fbk_yaz(dk_dz(X,0,yk,.03f),s1,h1,b,true);if(s2&&!LOD&&!s)fbk_yaz(dk_dz(X,0,y0+ayak+boy*.18f,.03f),s2,h2_,b);}}
// tel çit + ön parça (dikenli üst yok): ts_cevre; yön oklu tır yolu: kesik orta çizgi
static void fbk_yol(const Fr&F,f u0,f v0,f u1,f v1){dk_cizgi(F,u0,v0,u1,v1,DK_CZG,3.5f,5.f);}
// ------------------------------------------------------------------ KARGO AKTARMA MERKEZİ 150 x 90
// Akış: sağ kapı → kantar → ön ve arka yükleme avlusu (saat yönünün tersine dolaşım) → çıkış. Solda büro, personel otoparkı, boş dorse sırası; sağda konteyner sahası ve portal vinç.
static void fbk_konteyner(const Fr&F,f u,f v,f y,V3 c,bool boyV,bool ust){OBJ++;f L=12.2f,W=2.44f,H=2.6f;Fr G=boyV?Fr{F.p(u,v),F.V,F.U}:F.at(u,v);kn_b(G,0,L,0,W,y,y+H,c,PLAIN,KDIK|(ust||LOD<2?KU:0),c*.95f,PLAIN);if(LOD==2)return;for(int s=0;s<2;s++){Face X=oz_yuz(G,0,L,0,W,s);if(!LOD)for(int i=1;i<10;i++)oz_pano(X,L*i/10-.16f,L*i/10+.16f,y+.2f,y+H-.2f,.025f,c*.86f);oz_pano(X,0,L,y+H-.16f,y+H,.045f,c*.72f);if(!LOD)oz_pano(X,0,L,y,y+.16f,.045f,c*.72f);}if(LOD)return;Face X=oz_yuz(G,0,L,0,W,2);oz_pano(X,W/2-.04f,W/2+.04f,y+.1f,y+H-.1f,.03f,c*.6f);for(int i=0;i<4;i++)oz_pano(X,.35f+i*.55f,.42f+i*.55f,y+.15f,y+H-.15f,.03f,hx(0xc9c7c2));}
static void fb_kargo(const Fr&F0,f w,f d,int k){k%=2;const Fr&F=F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 ana=k?hx(0x2d6a8a):hx(0xd9682f),ko=hx(0x33405a),pn=k?hx(0xdfe1de):hx(0xe9e5da),kr=FB_KREM;if(k)ko=hx(0x2f3a44);const f a0=28,a1=128,b0=37,b1=59,H=10.4f;const int nd=18;const f gd=(a1-a0-4)/nd;
 // zemin: beton yanaşma bantları, yeşil, kaldırım
 dk_ada(F,31.f,121.f,.3f,4.2f,1.2f,OZ_CIM,GRASS);dk_ada(F,.3f,2.2f,.3f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,5.f,a0+2.2f,28.6f,31.8f,.6f,OZ_KAL,KALDIRIM);dk_ada(F,2.25f,127.f,d-3.4f,d-.3f,.4f,OZ_CIM,GRASS);
 if(LOD<2){kn_yer(F,30.4f,a1+.0f,b0-17.4f,b0,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,a0,a1,b1,b1+17.4f,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,131.f,148.4f,33.f,87.6f,DKY+.03f,TS_BETZ*1.04f,PLAIN);}else{kn_yer(F,28.f,a1,b0-17.4f,b0,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,a0,a1,b1,b1+17.4f,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,131.f,148.4f,33.f,87.6f,DKY+.03f,TS_BETZ*1.04f,PLAIN);}
 // yollar
 fbk_yol(F,34.f,11.8f,128.f,11.8f);fbk_yol(F,8.f,83.f,128.f,83.f);for(int i=0;i<4;i++){dk_ok(F,44.f+i*22,14.6f,2,3.2f);dk_ok(F,44.f+i*22,80.6f,0,3.2f);}dk_ok(F,137.f,28.5f,1,3.f);dk_ok(F,145.f,18.f,3,3.f);dk_yaya(F,30.6f,33.6f,5.2f,18.4f,false);
 // personel otoparkı (sol ön)
 OBJ++;dk_gozU(F,2.4f+.0f,7.3f,4.6f,10,1,2,2.5f);dk_gozU(F,14.4f,19.3f,4.6f,10,0,0,2.5f);dk_gozU(F,19.3f,24.2f,4.6f,10,0,0,2.5f);for(int i=0;i<10;i++){if(h.sans(.78f,1,i))ts_ar(F,5.85f+i*2.5f,4.85f,3,0);if(h.sans(.74f,2,i))ts_ar(F,5.85f+i*2.5f,16.9f,3,0);if(h.sans(.7f,3,i))ts_ar(F,5.85f+i*2.5f,21.8f,1,0);}dk_ok(F,14.f,10.8f,0);dk_ok(F,24.f,12.6f,2);
 // ---------- ana hol
 KPen p;p.st=3;p.dog=ko;p.tas=kr;p.len=0;p.den=false;p.hafif=true;p.perde=false;OBJ++;
 auto dur=[&](int s,int i){return h.sans(.76f,10,s*20+i)?1:0;};
 kn_govde(F,a0,a1,b0,b1,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s<2){for(int i=0;i<nd;i++)fbk_dok(D,2.f+gd*(i+.5f),s?i+19:i+1,ana,dur(s,i));}else{kn_garaj(D,3.f,4.2f,4.6f,ana,0);if(s==3){kn_garaj(D,14.f,4.2f,4.6f,ana,0);ts_kapi(D,10.f,1.1f,2.2f,ana,kr,6,0,ko,LINE,.2f);}}
  fbk_panel(D,H-3.1f,H-.4f,ana,gd*2);},0,0,15);
 kn_duzcati(F,a0,a1,b0,b1,H-.8f,.8f,pn,ko,FB_CATI);
 // orta ayırma (sorter) holü: yüksek, camlı
 OBJ++;{f s0=66,s1=90,z0=b0+2.5f,z1=b1-2.5f,h1=15.6f;kn_govde(F,s0,s1,z0,z1,H-.8f,h1,ko,PLAIN,[&](KDuvar&D,int s){fbk_pen(D,1.f,D.l-1.f,H+1.2f,H+3.4f,s<2?12:9,kr,h,20+s,.3f);if(LOD<2)D.serit(h1-.7f,h1-.25f,ana);});kn_duzcati(F,s0,s1,z0,z1,h1-.6f,.6f,ko,ana,FB_CATI);for(int i=0;i<3;i++)fbk_fener(F,s0+2.5f+i*7.f,s0+6.5f+i*7.f,z0+2.f,z1-2.f,h1-.6f);}
 // çatı: ışıklık şeritleri, güneş panelleri, havalandırma
 OBJ++;{f y=H-.8f;for(int i=0;i<4;i++)fbk_fener(F,a0+3.f+i*9.f,a0+5.f+i*9.f,b0+2.f,b1-2.f,y);for(int i=0;i<3;i++)anit_gunes(F,a0+5.8f+i*9.f,a0+11.2f+i*9.f,b0+2.f,b1-2.f,y);for(int i=0;i<4;i++)fbk_fener(F,93.f+i*9.f,95.f+i*9.f,b0+2.f,b1-2.f,y);for(int i=0;i<3;i++)anit_gunes(F,95.8f+i*9.f,101.2f+i*9.f,b0+2.f,b1-2.f,y);anit_fan(F,122.8f,b0+4.f,y,3.6f,2.4f,1.8f);anit_fan(F,122.8f,b0+9.f,y,3.6f,2.4f,1.8f);
  fbk_ince(F,124.6f,b0+15.f,y,H+3.4f,.34f,2);fbk_ince(F,126.f,b0+15.f,y,H+3.4f,.34f,2);kn_b(F,123.4f,127.2f,b0+13.4f,b0+16.8f,y,y+1.5f,FB_SACK,LINE,KDIK|KU);}
 // yükleme saçakları ve büyük yazı
 for(int s=0;s<2;s++){Fr G=kn_yuz(F,a0,a1,b0,b1,s);ts_sacak(G,1.4f,a1-a0-1.4f,6.15f,2.6f,ko);for(int i=0;i<nd;i++){f c=2.f+gd*(i+.5f);if(!LOD)for(int q=0;q<2;q++)kn_yer(G,c+(q?1.62f:-1.76f),c+(q?1.76f:-1.62f),-16.8f,-.8f,DKC,TS_SARI,LINE);if(!LOD&&i<nd-1&&i%2)kn_sil(G.P(c+gd/2,-.9f,DKY),1.1f,.15f,.15f,6,TS_SARI,PLAIN,true);}}
 {Face X=mkFace(F.p(a0,b0),F.U,F.V*-1);fbk_yaz(dk_dz(X,21.f,H-2.75f,.05f),"BOZKIR KARGO",2.f,kr,true);fbk_yaz(dk_dz(X,76.f,H-2.6f,.05f),"AKTARMA MERKEZi",1.7f,kr,true);Face Y=mkFace(F.p(a0,b1),F.U,F.V);fbk_yaz(dk_dz(Y,50.f,H-2.75f,.05f),"BOZKIR KARGO",2.f,kr,true);}
 // yanaşmış tırlar ve dorseler
 {V3 DC[]={FB_BEYAZ,ana,hx(0xd8d3c5),ko};for(int s=0;s<2;s++)for(int i=0;i<nd;i++){if(!dur(s,i))continue;f u=s?a1-2.f-gd*(i+.5f):a0+2.f+gd*(i+.5f);int q=(h.sec(10,30,s)+i*7)%10;f v=s?b1+.62f:b0-.62f;if(s==0&&u<36)continue;if(q<4)fbk_tir(F,u,s?v+8.25f:v-8.25f,s?1:3);else if(q<9)fbk_dorse(F,u,s?v+6.8f:v-6.8f,s?1:3,q==8?3:0,DC[q%3],q%3==1?kr:ana);else ts_kamyon(F,u,s?v+4.25f:v-4.25f,s?1:3);}
  // boş dorse sırası (sol arka) ve bekleyen tırlar
  for(int i=0;i<=6;i++)dk_cizgi(F,4.2f+i*3.6f,64.f,4.2f+i*3.6f,79.f,DK_CZG);for(int i=0;i<6;i++)if(i!=3&&(LOD<2||i%4))fbk_dorse(F,6.f+i*3.6f,71.5f,1,i==4?3:i==1?1:0,i==1?hx(0x3f7a72):i==4?hx(0x3f6ea6):DC[i%3],i%3==1?kr:ana);}
 // ---------- büro: üç kat, cam köşe, renkli kule
 OBJ++;{f o0=6,o1=a0,z0=32,z1=56,OH=11.8f;kn_govde(F,o0,o1,z0,z1,0,OH,kr,PLAIN,[&](KDuvar&D,int s){if(s==1){for(int j=0;j<3;j++)fbk_pen(D,2.f,D.l-2.f,1.1f+j*3.7f,2.9f+j*3.7f,8,ko,h,40+j,.25f);}else if(s==0){kn_giydirme(D,.6f,D.l-7.2f,.3f,3.75f,3,1.5f,.12f,ko,hx(0xb9bdc0),.12f,h.alt(5),0,.3f);}else{for(int j=0;j<3;j++)fbk_pen(D,1.5f,D.l-1.5f,1.1f+j*3.7f,2.9f+j*3.7f,10,ko,h,44+s*4+j,.25f);}if(LOD<2)D.serit(0,.35f,FB_BETON);},0,0,7);kn_duzcati(F,o0,o1,z0,z1,OH-.6f,.6f,kr,ko);
  kn_govde(F,o1-6.6f,o1+.12f,z0-1.2f,z0+7.f,0,17.5f,ana,PLAIN,[&](KDuvar&D,int s){if(s==0){fbk_pen(D,2.4f,4.2f,4.4f,13.2f,1,kr,h,60,1.f);}if(LOD<2)D.serit(16.6f,16.95f,kr);ts_dikis(D,.4f,16.5f,ana*.88f,2.2f);});kn_duzcati(F,o1-6.6f,o1+.12f,z0-1.2f,z0+7.f,17.1f,.4f,ana,kr);
  {Face X=mkFace(F.p(o1-3.3f,z0-1.2f),F.U,F.V*-1);OBJ++;for(int i=0;i<3;i++){DkD D=dk_dz(X,0,14.9f,.06f+.0f);f a=-1.7f+i*.95f;vector<P2> q={{a,-.95f},{a+.55f,-.95f},{a+1.5f,0},{a+.95f,0}};dk_cok(D,q,0,kr);dk_cok(D,{{a+.95f,0},{a+1.5f,0},{a+.55f,.95f},{a,.95f}},0,kr);}if(LOD<2){oz_pano(X,-1.3f,1.3f,DKK,2.6f,.07f,ko);for(int s=0;s<2;s++)oz_pano(X,s?.07f:-1.18f,s?1.18f:-.07f,.3f,2.5f,.1f,hx(0xf0d29a),EMIT);}kn_b(X.F,-2.4f,2.4f,-2.2f,0,2.9f,3.2f,ko,LINE,KYUZ|KT);}
  dk_klima(F,o0+3.f,z0+8.f,OH-.6f,3.f,1.8f,1.4f);dk_klima(F,o0+8.f,z0+8.f,OH-.6f,3.f,1.8f,1.4f);anit_gunes(F,o0+2.f,o1-3.f,z0+13.f,z1-1.5f,OH-.6f);}
 // ---------- konteyner sahası + lastik tekerlekli portal vinç
 {static const V3 KC[]={hx(0xb5523a),hx(0x3f6f8f),hx(0x4f8068),hx(0xd9a442),hx(0x8b8f94),hx(0x7a4a5a)};for(int r=0;r<3;r++)for(int i=0;i<4;i++){int n=r==1&&i==1?0:1+h.sec(3,70+r,i);if(LOD==2){if(n)kn_b(F,134.4f+i*2.7f,136.84f+i*2.7f,39.6f+r*14.f,51.8f+r*14.f,DKY,.1f+n*2.62f,KC[h.sec(6,80+r*4+i,n-1)],PLAIN,KHEP);}else for(int j=0;j<n;j++)fbk_konteyner(F,134.4f+i*2.7f,39.6f+r*14.f+((i+j)&1?.15f:0),DKY+.05f+j*2.62f,KC[h.sec(6,80+r*4+i,j)],true,j==n-1);}
  OBJ++;f v=60.8f,y1=13.2f;V3 s=hx(0xe0a930);for(int q=0;q<2;q++){f u=q?147.2f:132.f;for(int z=0;z<2;z++){f vv=v+(z?3.2f:-3.2f);kn_b(F,u-.35f,u+.35f,vv-.35f,vv+.35f,1.4f,y1,s,LINE,KDIK);if(LOD<2){kn_b(F,u-.45f,u+.45f,vv-.9f,vv+.9f,DKY,1.05f,hx(0x2b2a30),PLAIN,KDIK|KU);}}if(LOD<2){kn_b(F,u-.45f,u+.45f,v-4.2f,v+4.2f,1.05f,1.6f,s*.9f,LINE,KHEP|KT);kn_cb(F.P(u,v-3.2f,1.6f),F.P(u,v+3.2f,y1*.6f),.14f,s*.9f);}}
  for(int z=0;z<2;z++)kn_b(F,131.6f,147.6f,v+(z?2.7f:-3.7f),v+(z?3.7f:-2.7f),y1,y1+1.2f,s,LINE,KHEP|KT);for(int q=0;q<2;q++)kn_b(F,q?146.8f:131.6f,q?147.6f:132.4f,v-2.7f,v+2.7f,y1+.1f,y1+1.f,s*.92f,LINE,KDIK|KU);kn_b(F,137.6f,140.8f,v-2.9f,v+2.9f,y1+1.2f,y1+2.6f,ko,LINE,KHEP|KT);
  if(LOD<2){kn_b(F,141.f,142.6f,v-.9f,v+.9f,y1-1.9f,y1-.1f,kr,PLAIN,KHEP|KT);oz_pano(mkFace(F.p(141.8f,v-.9f),F.U,F.V*-1),-.7f,.7f,y1-1.6f,y1-.6f,.03f,TS_CAM,GLASS);for(int q=0;q<4;q++)kn_cb(F.P(138.3f+(q&1)*1.7f,v+(q&2?2.2f:-2.2f),9.6f),F.P(138.3f+(q&1)*1.7f,v+(q&2?2.2f:-2.2f),y1+1.2f),.05f,IRON);kn_b(F,137.9f,140.4f,v-6.f,v+6.f,9.25f,9.6f,s,LINE,KHEP|KT);fbk_konteyner(F,137.93f,v-6.1f,6.6f,KC[1],true,true);if(!LOD){Face X=mkFace(F.p(139.6f,v-3.7f),F.U,F.V*-1);fbk_yaz(dk_dz(X,0,y1+.25f,.03f),"BOZKIR",.7f,ko);}}}
 // ---------- giriş: kantar, kulübe, bariyerler
 ts_kantar(F,135.6f,10.f,27.f);ts_kulube(F,140.4f,5.6f,ana,3.6f,2,3.6f);dk_cizgi(F,132.f,2.f,148.4f,2.f,DK_CZG);if(LOD<2)dk_tara(F,122.f,131.f,24.f,30.f,TS_SARI,1.6f);
 // ön yeşil: künye, bayrak, ağaç; direkler
 fbk_tabela(F,64.f,2.2f,DKK,13.f,2.6f,1.1f,ko,kr,"BOZKIR KARGO",1.1f,"AKTARMA MERKEZi",.5f);for(int i=0;i<3;i++)ts_bayrak(F,74.f+i*1.9f,2.2f,9.f,i==1?kr:ana,i==1?ana:kr,DKK-.1f,1.8f);for(int i=0;i<9;i++)if(i!=3&&i!=4)fbk_agac(F,35.f+i*10.2f,2.3f,5.f+(i%3)*.6f,i,k);for(int i=0;i<8;i++)fbk_agac(F,10.f+i*15.f,d-2.3f,4.4f+(i%3)*.5f,i,1);
 dk_cit(F,6.f,20.6f,30.6f,31.4f,.9f,1);for(int i=0;i<3;i++)anit_direk(F,42.f+i*32.f,18.9f+.0f,10.5f,true);for(int i=0;i<3;i++)anit_direk(F,42.f+i*32.f,77.6f,10.5f,true);anit_direk(F,17.2f,11.8f,7.5f,true);anit_direk(F,129.6f,36.f,11.f,true);anit_direk(F,129.6f,80.f,11.f,true);
 if(LOD<2){dk_bisiklet(F,7.f,29.6f,5);Fr G{F.p(18.f,29.8f),F.U,F.V};sk_bank(G,k);dk_kova(F,20.f,29.8f,ko);sk_hidrant(Fr{F.p(30.8f,24.f),F.U,F.V},0);OBJ++;static const V3 Y[]={hx(0xd9b778),hx(0xc9925a),hx(0xe3dccb)};for(int i=0;i<4;i++)ts_palet(F,122.6f+(i&1)*1.6f,31.4f+(i/2)*1.4f,DKY+.05f,1,Y[i%3],1.f+(i%3)*.35f);}
 fbk_cevre(F,w,d,ko,{P2{30.8f,131.f}});fbk_bitir(bi,.13f,3.8f);}
// <seker>
// silindir yüzüne harf harf yazı (ortası aci yönünde: 0 = ön / -v, saat yönü +u)
static void fbk_yazSil(const Fr&F,f u,f v,f r,f y,f aci,const char*s,f h,V3 c){f L=0,e=h/5;auto gen=[&](char q){return (q==' '?2:strlen(dk_harf(toupper(q)))/5)*e;};for(const char*p=s;*p;p++)L+=gen(*p)+.8f*e;L-=.8f*e;f x=-L/2;f on=LOD==1?r*.055f:LOD?r*.09f:r*.012f+.03f;for(const char*p=s;*p;p++){f g=gen(*p);if(*p!=' '){f a=aci+(x+g/2)/r;P2 n=F.U*sinf(a)-F.V*cosf(a),t=F.U*cosf(a)+F.V*sinf(a);Face X=mkFace(F.p(u,v)+n*r,t,n);char z[2]={*p,0};if(LOD<2)fbk_yaz(dk_dz(X,0,y,on),z,h,c,true);}x+=g+.8f*e;}}
// sulu yuvarlak havuz (durultma): beton halka, su, döner köprü
static void fbk_havuz(const Fr&F,f u,f v,f r,V3 su,f a){OBJ++;ts_bilezik(F,u,v,r-.4f,r,DKY,1.5f,1.0f,18,FB_BETON);oz_daire(F,u,v,r-.38f,LOD==2?1.2f:1.05f,18,su,LOD==2?PLAIN:WATER);if(LOD==2)return;Fr G{F.p(u,v),F.U*cosf(a)+F.V*sinf(a),F.U*-sinf(a)+F.V*cosf(a)};kn_b(G,-.4f,r+.1f,-.45f,.45f,1.62f,1.8f,FB_CELIK,LINE,KHEP|KT);for(int s=0;s<2;s++)kn_korkuluk(G.P(-.3f,s?.42f:-.42f,1.8f),G.P(r,s?.42f:-.42f,1.8f),1.f,TS_SARI,3.2f);kn_sil(G.P(0,0,1.f),1.6f,.6f,.6f,8,FB_CELIK*.9f);}
// hücreli soğutma kulesi (yatık, fanlı): her hücrenin ağzı buhar
static void fbk_sogutma(const Fr&F,f u,f v,int n,f a,f b,f h,V3 c){OBJ++;for(int i=0;i<n;i++){f x=u+i*a;frus(F,x,x+a,v,v+b,DKY,x+(i?0:.4f),x+a-(i==n-1?.4f:0),v+.5f,v+b-.5f,h,c,PLAIN,c*.8f,LINE);kn_sil(F.P(x+a/2,v+b/2,h-.02f),1.5f,min(a,b)*.36f,min(a,b)*.40f,12,c*1.05f,PLAIN,true);if(LOD<2)kn_sil(F.P(x+a/2,v+b/2,h+1.5f),.02f,min(a,b)*.34f,min(a,b)*.34f,12,hx(0x4a4c54),PLAIN,true);fbk_agiz(x+a/2,v+b/2,h+1.5f,min(a,b)*.8f,1);if(!LOD)for(int s=0;s<2;s++)for(int j=0;j<4;j++){f t0=.08f+j*.09f,t1=t0+.05f;f z0=s?v+b-.5f*t0:v+.5f*t0,z1=s?v+b-.5f*t1:v+.5f*t1;V3 o=F.v3()*(s?.05f:-.05f);quad(F.P(x+.5f,z0,DKY+(h-DKY)*t0)+o,F.P(x+a-.5f,z0,DKY+(h-DKY)*t0)+o,F.P(x+a-.5f,z1,DKY+(h-DKY)*t1)+o,F.P(x+.5f,z1,DKY+(h-DKY)*t1)+o,o,c*.6f,LINE);}}}
// ------------------------------------------------------------------ ŞEKER FABRİKASI 150 x 100
// Akış: sağ kapı → kantar → pancar sahası → yıkama / kıyım → difüzyon kuleleri → buharlaştırıcılar → pişirim binası → silolar → paketleme ve sevkiyat (solda).
// Arkada kazan dairesi + büyük baca, kireç ocağı, durultma havuzları.
static void fb_seker(const Fr&F0,f w,f d,int k){k%=2;const Fr&F=F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 ana=k?hx(0x3f7a5c):hx(0xb8463a),kr=FB_KREM,tg=k?hx(0xc3a67e):hx(0xa9614c),ko=FB_KOYU,pn=hx(0xe4dfd2),ts=hx(0xe0d3b8),be=hx(0xd8d1c3);
 // zemin
 dk_ada(F,.3f,126.f,.3f,6.4f,1.2f,OZ_CIM,GRASS);dk_ada(F,49.f,85.f,9.6f,25.f,1.4f,OZ_CIM,GRASS);dk_ada(F,.3f,2.2f,6.6f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,2.25f,100.f,d-3.4f,d-.3f,.5f,OZ_CIM,GRASS);
 kn_yer(F,28.f,47.8f,19.6f,36.f,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,101.f,148.6f,40.f,98.6f,DKY+.03f,TS_BETZ*.96f,PLAIN);if(LOD<2)kn_yer(F,48.f,95.f,35.4f,68.f,DKY+.03f,TS_BET*.95f,PLAIN);
 fbk_yol(F,4.f,30.f,27.f,30.f);fbk_yol(F,50.f,30.f,128.f,30.f);dk_ok(F,60.f,28.2f,2,3.f);dk_ok(F,100.f,28.2f,2,3.f);dk_ok(F,80.f,32.f,0,3.f);dk_ok(F,131.f,34.5f,1,3.f);dk_ok(F,144.6f,20.f,3,3.f);dk_yaya(F,45.f,48.f,9.8f,18.8f,false);
 // otopark (sol ön)
 OBJ++;dk_gozU(F,8.4f,13.2f,5.f,14,1,2,2.5f,false);dk_gozU(F,18.6f,23.4f,5.f,9,0,0,2.5f);for(int i=0;i<14;i++){if(h.sans(.76f,1,i))ts_ar(F,6.25f+i*2.5f,10.7f,3,i==9?1:0);if(i<9&&h.sans(.7f,2,i))ts_ar(F,6.25f+i*2.5f,21.1f,1,0);}
 KPen p;p.st=4;p.dog=kr;p.tas=ts;p.kem=.5f;p.len=2;p.kc=tg*.8f;p.perde=false;p.der=.25f;p.hafif=true;KPen z=p;z.kem=0;z.len=1;KPen q=z;q.st=0;q.perde=true;q.den=true;
 // ---------- pişirim (ana) binası: tuğla, iki kademeli, düşey pencereler
 OBJ++;{f a=48,b=84,c=43,e=66,H=18.6f;kn_govde(F,a,b,c,e,0,H,tg,BRICK,[&](KDuvar&D,int s){if(LOD==2)for(int i=0;i<2;i++)D.pano(1.5f,D.l-1.5f,i?12.9f:8.1f,i?15.6f:11.f,-.35f,mix(TS_CAM,tg,.3f),GLASS);int n=LOD==2?0:s<2?7:4;f g=D.l/max(1,n);for(int i=0;i<n;i++){f x=g*(i+.5f);if((s==0&&i==1)||(s==1&&i==5))kn_garaj(D,x-1.6f,3.2f,4.f,ana,1);else if(s!=2)fbk_fpen(D,x,1.4f,2.2f,3.8f,true,kr,ts,h(3,s*20+i));if(s!=1)fbk_fpen(D,x,8.1f,2.2f,3.f,false,kr,ts,h(4,s*20+i));fbk_fpen(D,x,12.7f,2.2f,2.7f,true,kr,ts,h(5,s*20+i));}
   if(LOD<2)for(int i=0;i<=n;i++){f u=clampf(g*i-.4f,0,D.l-.8f);kn_b(D.F,u,u+.8f,-.3f,0,0,H-1.2f,tg*.93f,BRICK,LOD?KO:KO|KL|KR);}D.silme(H-1.2f,H-.7f,.42f,ts,.42f);D.serit(6.85f,7.1f,ts);});
  kn_duzcati(F,a,b,c,e,H-.2f,.7f,tg,ts,FB_CATI);
  f a2=a+4,b2=b-4,c2=c+5.5f,e2=e-5.5f;kn_govde(F,a2,b2,c2,e2,H-.2f,H+3.6f,pn,PLAIN,[&](KDuvar&D,int s){fbk_pen(D,.8f,D.l-.8f,H+.9f,H+2.9f,s<2?12:5,ko,h,20+s,.35f);});kn_besik(F,a2,b2,c2,e2,H+3.6f,2.4f,true,hx(0x8a8f97),SLATE,.5f,.4f,kr);for(int s=0;s<2;s++){f x=s?b2:a2;kn_u(F.P(x,c2,H+3.6f),F.P(x,e2,H+3.6f),F.P(x,(c2+e2)/2,H+6.f),F.u3()*(s?1:-1),pn,PLAIN);}
  for(int i=0;i<3;i++)fbk_ince(F,a2+4.f+i*10.f,(c2+e2)/2,H+5.4f,H+9.4f,.75f,1,FB_SAC);
  if(LOD<2)for(int i=0;i<3;i++)dk_klima(F,a+6.f+i*10.f,c+1.2f,H-.2f,3.f,1.8f,1.5f);}
 // buharlaştırıcı sırası (ön): dört dik kazan, tepede kalın buhar borusu, çelik platform
 OBJ++;for(int i=0;i<4;i++){OBJ++;f u=60.5f+i*6.f,v=39.2f,t=i*.5f;V3 o=F.P(u,v,0);if(LOD<2){kn_sil(o+UP*DKY,1.6f,1.5f,1.5f,8,FB_BETON,PLAIN,false);kn_sil(o+UP*1.6f,1.1f,1.2f,2.15f,10,FB_SAC*.9f,PLAIN,false);}kn_sil(o+UP*(LOD==2?.1f:2.7f),(LOD==2?11.8f:9.2f)-t,2.15f,2.15f,10,FB_SAC,PLAIN,false);kn_sil(o+UP*(11.9f-t),1.2f,2.15f,.8f,10,FB_SAC*.95f,PLAIN,true);if(!LOD){kn_sil(o+UP*7.6f,.7f,2.2f,2.2f,10,ana,PLAIN,false);kn_sil(o+UP*4.4f,.16f,2.2f,2.2f,10,FB_SACK,PLAIN,false);}
  if(LOD<2){f y=13.f-t;sk_boru(1,o+UP*y,o+UP*(y+1.6f),.55f,.55f,6,FB_SACK);sk_boru(1,o+UP*(y+1.5f),i<3?F.P(u+3.f,v,y+1.3f):F.P(u,43.2f,y+1.4f),.5f,.5f,6,FB_SACK);if(i<3){sk_boru(1,F.P(u+3.f,v,y+1.5f),F.P(u+3.f,v,4.4f),.42f,.42f,6,FB_SACK);sk_boru(1,F.P(u+3.f,v,4.6f),F.P(u+4.2f,v,4.6f),.42f,.42f,6,FB_SACK);}}}
 if(LOD<2){OBJ++;kn_b(F,58.f,81.f,36.2f,36.95f,6.3f,6.45f,FB_CELIK,LINE,KHEP|KT);kn_korkuluk(F.P(58.f,36.25f,6.45f),F.P(81.f,36.25f,6.45f),1.05f,TS_SARI,2.8f);for(int i=0;i<5;i++)dk_dir(F,58.2f+i*5.65f,36.6f,DKY,6.3f,.1f,FB_CELIK);fbk_mrd(F.P(58.f,36.6f,DKY),F.u3()*-1,7.2f,FB_CELIK,.6f);}
 // ---------- difüzyon kuleleri
 for(int i=0;i<2;i++){OBJ++;f u=90.6f,v=45.2f+i*9.6f,r=3.1f,H=29;V3 o=F.P(u,v,0);kn_b(F,u-3.3f,u+3.3f,v-3.3f,v+3.3f,0,1.4f,FB_BETON,LINE,KDIK|KU);kn_sil(o+UP*1.4f,H-1.4f,r,r,18,FB_SAC,PLAIN,false);kn_sil(o+UP*H,1.f,r,1.4f,18,FB_SACK,PLAIN,true);if(LOD<2){kn_sil(o+UP*(H+1.f),1.7f,1.1f,1.1f,10,ana,PLAIN,true);kn_sil(o+UP*(H-3.4f),2.f,r+.07f,r+.07f,18,ana,PLAIN,false);if(!LOD)for(int j=0;j<4;j++)kn_sil(o+UP*(4.f+j*5.6f),.22f,r+.10f,r+.10f,18,FB_SACK,PLAIN,false);for(int j=1;j<2;j++)fbk_sahanlik(F,u,v,r+.1f,1.1f,j?H-.2f:14.5f,FB_CELIK,TS_SARI,14);}
  for(int j=0;j<(LOD?0:4);j++)fbk_mrd(o+F.u3()*(r+.1f)+UP*(1.4f+j*6.8f),F.u3(),6.8f,FB_CELIK,1.3f);}
 if(LOD<2){OBJ++;kn_b(F,90.f,91.2f,49.4f,50.6f,28.8f,28.95f,FB_CELIK,LINE,KHEP|KT);for(int i=0;i<2;i++){sk_boru(1,F.P(87.6f,47.f+i*9.6f,4.f),F.P(84.f,47.f+i*9.6f,4.f),.35f,.35f,8,hx(0x5f8a6a));sk_boru(1,F.P(87.6f,46.f+i*9.6f,16.f),F.P(84.f,46.f+i*9.6f,16.f),.3f,.3f,8,hx(0xc99a3e));}}
 // ---------- yıkama + kıyım binası ve pancar bandı
 OBJ++;{f a=97,b=112,c=43,e=60,H=12.6f;kn_govde(F,a,b,c,e,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s==0){kn_garaj(D,3.f,4.f,4.4f,ana,0);ts_kapi(D,9.f,1.1f,2.2f,ana,kr,6,0,ko,LINE,.2f);}if(s!=2)fbk_pen(D,1.2f,D.l-1.2f,6.2f,7.6f,6,ko,h,30+s,.3f);fbk_panel(D,H-2.2f,H-.5f,ana,3.f);});kn_duzcati(F,a,b,c,e,H-.6f,.6f,pn,ko,FB_CATI);if(LOD<2){anit_fan(F,a+2.f,c+12.f,H-.6f,4.4f,2.2f,1.8f);oz_isiklik(F,a+2.f,c+2.f,H-.6f,8.f,1.8f);}
  {Face X=mkFace(F.p((a+b)/2,c),F.U,F.V*-1);fbk_yaz(dk_dz(X,0,H-1.85f,.05f),"PANCAR",1.f,kr,true);}
  ts_bant(F.P(a+.6f,49.6f,H-2.6f),F.P(92.f,46.4f,24.f),1.8f,2.1f,pn*.95f,ana,0,DKY);
  ts_bant(F.P(127.f,65.4f,1.2f),F.P(110.6f,54.f,9.6f),2.2f,2.4f,hx(0xb9bdb6),ana,3,DKY);if(LOD<2)frus(F,125.4f,129.2f,63.6f,67.4f,DKY,124.6f,130.f,62.8f,68.2f,3.f,FB_CELIK,PLAIN,hx(0x5d5148),PLAIN);}
 // ---------- pancar sahası: dev yığın, istinat duvarları, yığma köprüsü
 {V3 pa=hx(0xb49a78),pb=hx(0x8f7458);fbk_yigin(F,131.f,147.f,47.f,96.f,8.2f,pa,pb,5,.6f,DKY+.04f);fbk_yigin(F,113.f,129.4f,72.f,96.6f,6.2f,pa*.97f,pb,8,.6f,DKY+.04f);OBJ++;kn_b(F,147.4f,148.f,44.f,98.f,0,3.2f,FB_BETON,LINE,KHEP);kn_b(F,112.f,147.4f,97.4f,98.f,0,3.2f,FB_BETON,LINE,KHEP);
  OBJ++;f y=12.4f,u=139.f;ts_bant(F.P(u,43.f,y),F.P(u,93.f,y),1.8f,2.f,pn*.96f,ana,0,0);for(int i=0;i<4;i++){f v=44.f+i*15.6f;for(int s=0;s<2;s++)kn_cb(F.P(u+(s?7.6f:-7.8f),v,DKY),F.P(u+(s?.9f:-.9f),v,y),LOD==2?.22f:.17f,FB_CELIK);if(LOD<2)kn_cb(F.P(u-4.3f,v,y*.52f),F.P(u+4.3f,v,y*.52f),.11f,FB_CELIK);}
  ts_bant(F.P(u,43.f,y),F.P(111.6f,47.f,9.4f),1.6f,1.9f,pn*.96f,ana,1,DKY);
  fbk_damper(F,122.f,58.f,1);fbk_damper(F,117.f,60.4f,1);fbk_damper(F,132.8f,37.6f,1);
  if(!LOD){DkK _k(130,70);for(int i=0;i<5;i++){f x=R(112.5f,131.f),v=R(66.f,72.f);kn_sil(F.P(x,v,DKY+.03f),.4f,.4f,.05f,5,mix(pa,pb,R()),PLAIN,false);}}}
 // ---------- kazan dairesi, filtre, büyük baca
 OBJ++;{f a=48,b=66,c=72,e=88,H=16.4f;kn_govde(F,a,b,c,e,0,H,tg*.97f,BRICK,[&](KDuvar&D,int s){if(LOD==2)for(int i=0;i<2;i++)D.pano(1.5f,D.l-1.5f,i?9.6f:2.f,i?13.f:6.f,-.35f,mix(TS_CAM,tg,.3f),GLASS);int n=LOD==2?0:3;f g=D.l/3;for(int i=0;i<n;i++){f x=g*(i+.5f);if(s==0&&i==1)kn_garaj(D,x-1.6f,3.2f,4.2f,ana,1);else fbk_fpen(D,x,1.4f,2.4f,4.6f,true,kr,ts,h(50+s,i));fbk_fpen(D,x,9.2f,2.4f,3.6f,true,kr,ts,h(54+s,i));}if(LOD<2)for(int i=0;i<=n;i++){f u=clampf(g*i-.4f,0,D.l-.8f);kn_b(D.F,u,u+.8f,-.3f,0,0,H-1.f,tg*.9f,BRICK,LOD?KO:KO|KL|KR);}D.silme(H-1.f,H-.6f,.4f,ts,.4f);});kn_duzcati(F,a,b,c,e,H-.2f,.7f,tg,ts,FB_CATI);kn_govde(F,a+3,b-6,c+4,e-4,H-.2f,H+3.f,pn,PLAIN,[&](KDuvar&D,int s){fbk_pen(D,.6f,D.l-.6f,H+.8f,H+2.2f,5,ko,h,60+s,.3f);});kn_duzcati(F,a+3,b-6,c+4,e-4,H+2.7f,.3f,pn,ko,FB_CATI);fbk_ince(F,b-3.f,c+4.f,H-.2f,H+5.f,.45f,1);
  fbk_filtre(F,69.f,75.4f,8.f,6.4f,DKY,11.6f,FB_SAC);if(LOD<2){kn_b(F,b-.2f,70.6f,77.f,79.4f,9.4f,11.2f,FB_SACK,PLAIN,KHEP|KT);kn_b(F,76.6f,83.6f,77.2f,79.2f,9.2f,11.f,FB_SACK,PLAIN,KHEP|KT);}
  kn_b(F,81.f,89.f,74.4f,82.4f,0,2.f,FB_BETON,LINE,KDIK|KU);fbk_baca(F,85.f,78.4f,2.f,54.f,2.5f,1.55f,0,be,ana,kr,5,2.8f,16,1);}
 // ---------- kireç ocağı: dik fırın, eğik kova hattı, kireçtaşı yığını
 OBJ++;{f u=98.f,v=80.f;V3 o=F.P(u,v,0);kn_sil(o,3.4f,3.2f,3.2f,11,FB_BETON,PLAIN,true);kn_sil(o+UP*3.4f,13.f,2.9f,2.4f,11,hx(0xb9765a),PLAIN,false);kn_sil(o+UP*16.4f,2.2f,2.4f,1.3f,11,FB_SACK,PLAIN,true);if(LOD<2)for(int i=0;i<(LOD?2:5);i++)kn_sil(o+UP*(4.4f+i*(LOD?8.f:2.6f)),.24f,2.98f-i*(LOD?.3f:.1f),2.98f-i*(LOD?.3f:.1f),11,FB_CELIK,PLAIN,false);fbk_sahanlik(F,u,v,2.4f,1.1f,16.3f,FB_CELIK,TS_SARI,12);
  fbk_baca(F,u,v,LOD==2?16.f:18.4f,25.f,.55f,.5f,0,FB_SAC,FB_SAC,FB_SAC,0,1,10,0);
  for(int s=0;s<2;s++)kn_cb(F.P(108.4f,v+(s?.7f:-.7f),.6f),F.P(u+1.6f,v+(s?.7f:-.7f),18.9f),LOD==2?.25f:.16f,ana);if(!LOD)for(int i=0;i<9;i++){f t=(i+.5f)/9;V3 A=F.P(108.4f+(u+1.6f-108.4f)*t,v-.7f,.6f+18.3f*t);kn_cb(A,A+F.v3()*1.4f,.09f,ana);}if(LOD<2){kn_b(F,103.6f,105.6f,v-.62f,v+.62f,6.3f,7.9f,FB_PAS,PLAIN,KHEP|KT);kn_cb(F.P(103.f,v,DKY),F.P(103.f,v,9.4f),.16f,FB_CELIK);}
  fbk_yigin(F,101.6f,111.4f,84.f,96.f,3.8f,hx(0xd9d3c6),hx(0xb9b2a4),3,.6f,DKY+.04f);}
 fbk_sogutma(F,88.4f,87.6f,2,5.f,6.f,5.2f,hx(0xaeb8b4));
 // ---------- şeker siloları: iki dev beton silindir, asansör kulesi, galeri
 for(int i=0;i<2;i++){OBJ++;f u=15.4f,v=44.f+i*21.f,r=9,H=27;V3 o=F.P(u,v,0);if(LOD<2)kn_sil(o,1.2f,r+.35f,r+.35f,24,FB_BETON,PLAIN,true);kn_sil(o+UP*(LOD==2?0:1.2f),H-(LOD==2?0:1.2f),r,r,LOD==2?20:24,hx(0xece6d8),PLAIN,false);kn_sil(o+UP*H,3.2f,r+.35f,1.6f,LOD==2?20:24,hx(0x9aa0a6),PLAIN,true);if(LOD<2){kn_sil(o+UP*(H-.7f),.72f,r+.35f,r+.35f,24,kr*.94f,PLAIN,false);kn_sil(o+UP*3.6f,1.f,r+.05f,r+.05f,24,ana,PLAIN,false);}}
 fbk_yazSil(F,15.4f,44.f,9.f,18.6f,.0f,"TATLISU",2.2f,ana);fbk_yazSil(F,15.4f,44.f,9.f,15.2f,.0f,"sEKER",2.2f,ana);
 OBJ++;{f u=28.6f,v=54.6f;kn_govde(F,u-2.6f,u+2.6f,v-2.8f,v+2.8f,0,34.f,ana,PLAIN,[&](KDuvar&D,int s){if(s!=2)fbk_pen(D,D.l/2-.7f,D.l/2+.7f,4.f,30.f,1,kr,h,70+s,.6f);if(LOD<2)D.serit(32.6f,33.2f,kr);});kn_duzcati(F,u-2.6f,u+2.6f,v-2.8f,v+2.8f,33.4f,.6f,ana,kr);for(int i=0;i<2;i++)ts_bant(F.P(u-2.4f,v+(i?1.4f:-1.4f),29.4f),F.P(15.4f,44.f+i*21.f,29.9f),1.9f,2.3f,pn,ana,0,0);}
 // ---------- paketleme ve sevkiyat ambarı
 OBJ++;{f a=31.4f,b=46.8f,c=36,e=70,H=9.4f;kn_govde(F,a,b,c,e,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s==0)for(int i=0;i<3;i++)fbk_dok(D,2.8f+i*5.f,i+1,ana,i!=1);else if(s==1)kn_garaj(D,5.f,4.2f,4.4f,ana,0);fbk_panel(D,H-2.3f,H-.5f,ana,3.8f);});kn_duzcati(F,a,b,c,e,H-.7f,.7f,pn,ko,FB_CATI);for(int i=0;i<3;i++)fbk_fener(F,a+3.f,b-3.f,c+4.f+i*8.f,c+6.f+i*8.f,H-.7f);Fr G=kn_yuz(F,a,b,c,e,0);ts_sacak(G,.4f,b-a-.4f,6.2f,2.2f,ko);for(int i=0;i<3;i++)ts_dokcizgi(G,2.7f+i*5.f,15.f);Face X=mkFace(F.p(a,c),F.U,F.V*-1);fbk_yaz(dk_dz(X,(b-a)/2,H-1.95f,.05f),"SEVKiYAT",1.1f,kr,true);fbk_tir(F,a+2.7f,c-.62f-8.25f,3);fbk_dorse(F,a+12.7f,c-.62f-6.8f,3,3,kr,ana);}
 // ---------- durultma havuzları, pompa evi
 fbk_havuz(F,14.f,86.4f,7.6f,hx(0x6f8c86),.7f);fbk_havuz(F,33.f,86.4f,7.6f,hx(0x7c8f78),2.4f);if(LOD<2){OBJ++;kn_govde(F,22.2f,25.f,92.f,95.6f,0,3.2f,tg,BRICK,[&](KDuvar&D,int s){if(s==0)ts_kapi(D,.8f,1.1f,2.1f,ana,ts,6,0,ko,LINE,.2f);});kn_duzcati(F,22.2f,25.f,92.f,95.6f,2.9f,.3f,tg,ts);}
 {V3 R3[]={hx(0xc99a3e),hx(0x5f8a6a),FB_SAC,hx(0xa8503f)};fbk_borular(F.P(50.f,69.f,7.2f),F.P(86.f,69.f,7.2f),4,R3,DKY,12.f);}
 // ---------- yönetim: eski üslup, kırma kiremit çatı, saatli giriş
 OBJ++;{f a=53,b=81,c=12.4f,e=22.8f,H=7.2f;V3 dv=hx(0xe9dfc6);kn_govde(F,a,b,c,e,0,H,dv,STUCCO,[&](KDuvar&D,int s){if(LOD==2)for(int i=0;i<2;i++)D.pano(1.f,D.l-1.f,1.3f+i*3.35f,2.8f+i*3.35f,-.3f,mix(TS_CAM,dv,.45f),GLASS);int n=s<2?7:3;f g=D.l/n;for(int j=0;j<2;j++)for(int i=0;i<n;i++){f x=g*(i+.5f);if(s==0&&i==3)continue;oz_pen(Face{D.F,true},x-.75f,1.15f+j*3.35f,1.5f,1.8f,kr);}D.silme(3.5f,3.72f,.1f,ts,.1f);D.silme(H-.25f,H-.02f,.25f,ts,.25f);if(LOD<2)D.serit(0,.5f,ts*.8f,STONE);});kn_kirma(F,a,b,c,e,H,3.f,TIL[1],TILE,.6f);f m=(a+b)/2;
  kn_govde(F,m-3.f,m+3.f,c-1.4f,c+3.f,0,H+1.6f,dv,STUCCO,[&](KDuvar&D,int s){if(s==0){ts_kapi(D,2.1f,1.8f,2.5f,ana,ts,4,2,TIL[1],TILE,.2f);kn_pen(D,1.9f,4.4f,2.2f,2.f,q,h(90));}},0,0,13);{V3 A=F.P(m-3.3f,c-1.5f,H+1.6f),B=F.P(m+3.3f,c-1.5f,H+1.6f),C=F.P(m,c-1.5f,H+3.7f),i=F.v3()*7.f;kn_u(A,B,C,F.v3()*-1,dv,STUCCO);quad(A,C,C+i,A+i,UP,TIL[1],TILE);quad(B,C,C+i,B+i,UP,TIL[1],TILE);}oz_saat(mkFace(F.p(m,c-1.5f),F.U,F.V*-1),0,H+2.35f,.62f);
  kn_yer(F,m-1.6f,m+1.6f,9.7f,c-1.5f,DKK+.06f,OZ_KAL,KALDIRIM);if(LOD<2)for(int s=0;s<2;s++)dk_cit(F,s?m+3.6f:a+.4f,s?b-.4f:m-3.6f,c-1.1f,c-.4f,.9f,1);}
 // ---------- giriş: kantar, kulübe, numune evi
 ts_kantar(F,132.6f,11.f,28.f);ts_kulube(F,138.6f,5.6f,ana,4.2f,2,4.2f);if(LOD<2){OBJ++;kn_govde(F,136.8f,140.6f,16.f,21.f,0,3.4f,pn,PLAIN,[&](KDuvar&D,int s){fbk_pen(D,.5f,D.l-.5f,1.2f,2.4f,3,ko,h,95+s,.5f);D.serit(2.7f,3.4f,ana);});kn_duzcati(F,136.8f,140.6f,16.f,21.f,3.1f,.3f,pn,ko);}
 fbk_tabela(F,101.f,3.4f,DKK,13.f,3.f,1.2f,ana,kr,"TATLISU sEKER",1.1f,"FABRiKASI",.6f);for(int i=0;i<3;i++)ts_bayrak(F,111.f+i*1.9f,3.4f,9.4f,i==1?kr:ana,i==1?ana:kr,DKK-.1f,1.8f);
 for(int i=0;i<6;i++)fbk_agac(F,6.f+i*16.4f,3.5f,5.4f+(i%3)*.8f,i,k);for(int i=0;i<2;i++)fbk_agac(F,51.f+(i&1)*32.f,14.f+i*3.f,4.8f,i*2,2);for(int i=0;i<2;i++)fbk_agac(F,58.f+i*20.f,d-2.2f,4.8f+(i%2)*.4f,i,1);
 anit_direk(F,48.2f,26.6f,9.5f,true);anit_direk(F,96.f,34.f,10.f,true);anit_direk(F,112.6f,66.f,11.f,true);anit_direk(F,3.2f,31.f,8.f,true);if(LOD<2){sk_hidrant(Fr{F.p(48.8f,34.4f),F.U,F.V},0);}
 fbk_cevre(F,w,d,ko,{P2{.5f,126.f}});fbk_bitir(bi,.9f,8.4f);}
// </seker>
// <arac>
// ------------------------------------------------------------------ ARAÇ ÜRETİM FABRİKASI 180 x 120
// Akış: pres (sol arka) → gövde / kaynak → boyahane (yüksek, bacalı) → köprüyle montaj holüne → bitmiş araç sahası (sağ ön) → araç taşıyıcı yükleme (sağ arka). Solda deneme pisti, önde yönetim + sergi salonu.
// kaba otomobil (araç taşıyıcı ve sergi salonu için)
static void fbk_oto(const Fr&F,f u,f v,int yon,f y,V3 c){if(LOD==2)return;Fr G=fbk_yon(F,u,v,yon);kn_b(G,-2.1f,2.1f,-.86f,.86f,y+.28f,y+.86f,c,PLAIN,KHEP);frus(G,-1.5f,1.05f,-.8f,.8f,y+.86f,-1.15f,.45f,-.64f,.64f,y+1.42f,hx(0x3f4a58),PLAIN,c,PLAIN);if(LOD)return;for(int s=0;s<2;s++){Face X=mkFace(G.p(0,s?.86f:-.86f),G.U,G.V*(s?1:-1));for(int i=0;i<2;i++)oz_disk(X,i?1.35f:-1.35f,y+.33f,.33f,7,.03f,hx(0x26252b),PLAIN);}}
// iki katlı araç taşıyıcı yarı römork
static void fbk_tasiyici(const Fr&F,f u,f v,int yon,V3 c,int dolu,KH h,int s0){OBJ++;static const V3 K[]={hx(0xb8402f),hx(0xe8e6df),hx(0x3a5f8a),hx(0x5a5f66),hx(0xd9a03a),hx(0x2c2f36),hx(0x6d8a72)};Fr G=fbk_yon(F,u,v,yon);f y=DKY+.03f;if(LOD==2){kn_b(G,-6.8f,6.8f,-1.2f,1.2f,.6f,3.4f,mix(c,K[1],.5f),PLAIN,KHEP);return;}for(int q=0;q<2;q++){f z=y+(q?2.55f:.85f);kn_b(G,-6.8f,6.8f,-1.25f,1.25f,z-.14f,z,c,LINE,KHEP|KT);for(int i=0;i<3;i++)if(dolu>>(q*3+i)&1)fbk_oto(G,-4.6f+i*4.5f,0,0,z-.02f,K[h.sec(7,s0+q,i)]);}
 for(int i=0;i<4;i++)for(int s=0;s<2;s++)kn_b(G,-6.7f+i*4.42f,-6.5f+i*4.42f,s?1.13f:-1.28f,s?1.28f:-1.13f,y+.85f,y+3.5f,c*.85f,LINE,KDIK);if(!LOD)for(int s=0;s<2;s++){kn_cb(G.P(-6.6f,s?1.19f:-1.19f,y+3.5f),G.P(6.7f,s?1.19f:-1.19f,y+3.5f),.05f,c*.85f);Face X=mkFace(G.p(0,s?1.2f:-1.2f),G.U,G.V*(s?1:-1));for(int i=0;i<3;i++)oz_disk(X,-5.2f+i*1.15f,y+.42f,.42f,8,.02f,hx(0x26252b),PLAIN);}}
// deneme pisti: uzun ekseni V olan oval, dış yarıçap r, düz kısım L; bordürlü
static void fbk_pist(const Fr&F,f u,f v,f r,f L,f en,V3 as){OBJ++;int n=LOD==0?12:LOD==1?7:4;vector<P2> o,i,g;for(int q=0;q<2;q++)for(int j=0;j<=n;j++){f a=(q?3.14159f:0)+3.14159f*j/n;P2 e={cosf(a),sinf(a)};o.push_back({u+e.x*r,v+(q?-L/2:L/2)+e.z*r});i.push_back({u+e.x*(r-en),v+(q?-L/2:L/2)+e.z*(r-en)});g.push_back(e);}int N=o.size();f y=DKK+.05f;for(int k=0;k<N;k++){int j=(k+1)%N;auto P=[&](P2 p,f z){return F.P(p.x,p.z,z);};quad(P(o[k],y),P(o[j],y),P(i[j],y),P(i[k],y),UP,as,ASFALT);if(LOD==2)continue;auto ara=[&](P2 a,P2 b,f t){return a+(b-a)*t;};bool duz=k==n||k==N-1;int m=duz?(LOD?2:8):1;for(int s=0;s<2;s++)for(int z=0;z<m;z++){P2 A=ara(s?i[k]:o[k],s?i[j]:o[j],z/(f)m),B=ara(s?i[k]:o[k],s?i[j]:o[j],(z+1)/(f)m),e0=g[k]*(s?-.5f:.5f),e1=g[j]*(s?-.5f:.5f);quad(P(A,y+.03f),P(B,y+.03f),P(B+e1,y+.03f),P(A+e0,y+.03f),UP,((duz?z:k)&1)?DK_KREM:FB_KIR,LINE);}if(!LOD&&!(k&1)){P2 A=ara(o[k],i[k],.48f),B=ara(o[j],i[j],.48f),C=ara(o[j],i[j],.52f),D=ara(o[k],i[k],.52f);if(!duz)quad(P(A,y+.035f),P(B,y+.035f),P(C,y+.035f),P(D,y+.035f),UP,DK_CZG,LINE);}}
 if(LOD<2)for(int s=0;s<2;s++)for(int z=0;z<(LOD?0:3);z++){f x=u+(s?1:-1)*(r-en/2);kn_yer(F,x-.09f,x+.09f,v-L/2+L*(z+.2f)/3,v-L/2+L*(z+.8f)/3,y+.035f,DK_CZG,LINE);}}
static void fb_arac(const Fr&F0,f w,f d,int k){k%=2;const Fr&F=F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 ana=k?hx(0x8a2f3a):hx(0x23588f),pn=hx(0xeceae4),ko=hx(0x363b46),kr=FB_KREM,vr=k?hx(0xd9a03a):hx(0x3fa0b8),gr=hx(0xc3c7ca);
 // zemin
 dk_ada(F,.3f,118.f,.3f,6.4f,1.2f,OZ_CIM,GRASS);dk_ada(F,2.f,56.f,8.f,67.f,2.f,OZ_CIM,GRASS);dk_ada(F,61.f,111.f,8.4f,33.f,1.4f,OZ_KAL,KALDIRIM);if(LOD<2)kn_yer(F,152.f,178.6f,70.f,118.6f,DKY+.03f,TS_BETZ,PLAIN);dk_ada(F,2.f,150.f,117.f,d-.3f,.4f,OZ_CIM,GRASS);
 fbk_yol(F,60.f,69.2f,150.f,69.2f);dk_cizgi(F,135.f,8.f,135.f,66.f,DK_CZG,3.5f,5.f);fbk_yol(F,62.f,35.6f,132.f,35.6f);dk_ok(F,131.4f,9.f,1,3.f);dk_ok(F,123.f,9.f,3,3.f);dk_ok(F,133.4f,40.f,1,3.f);dk_ok(F,136.8f,52.f,3,3.f);dk_ok(F,58.5f,40.f,3,3.f);
 // ---------- deneme pisti
 fbk_pist(F,29.f,37.6f,23.4f,10.f,6.6f,hx(0x55525a));dk_ada(F,25.f,33.f,24.f,51.f,4.f,DK_ASF*1.06f,ASFALT,DKK+.03f);if(LOD<2){OBJ++;oz_halka(F,29.f,31.f,3.4f,.16f,DKK+.07f,0,6.28318f,20,DK_CZG);kn_yer(F,26.4f,31.6f,42.f,48.6f,DKK+.07f,hx(0x6f9aa8),WATER);for(int i=0;i<(LOD?0:7);i++)ts_koni(F,29.f+3.4f*cosf(i*.9f),31.f+3.4f*sinf(i*.9f),DKK+.05f);kn_govde(F,19.f,23.4f,33.f,42.f,0,4.f,pn,PLAIN,[&](KDuvar&D,int s){if(s==2)fbk_pen(D,.5f,D.l-.5f,1.1f,2.9f,5,ko,h,3,.4f);D.serit(3.1f,3.7f,ana);});kn_duzcati(F,19.f,23.4f,33.f,42.f,3.7f,.3f,pn,ko);}
 for(int i=0;i<2;i++)ts_ar(F,i?49.1f:8.9f,i?42.f:33.f,i?1:3,0);
 // ---------- yönetim binası + silindir sergi salonu
 OBJ++;{f a=72,b=109,c=13,e=27,H=16.2f;kn_govde(F,a,b,c,e,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s==0)kn_giydirme(D,.8f,D.l-.8f,.4f,3.85f,4,1.8f,.14f,ko,gr,.16f,h.alt(5),0,.25f);else for(int j=0;j<4;j++)fbk_pen(D,1.2f,D.l-1.2f,1.2f+j*3.85f,3.1f+j*3.85f,s==1?12:5,ko,h,40+s*4+j,.2f);});kn_duzcati(F,a,b,c,e,H-.6f,.6f,pn,ana);dk_klima(F,a+20.f,c+5.f,H-.6f,3.2f,2.f,1.5f);dk_klima(F,a+26.f,c+5.f,H-.6f,3.2f,2.f,1.5f);
  kn_b(F,a+14.f,b-5.f,c+1.2f,c+1.4f,H+.02f,H+2.9f,ko,LINE,KHEP);fbk_yaz(dk_dz(mkFace(F.p((a+14.f+b-5.f)/2,c+1.2f),F.U,F.V*-1),0,H+.65f,.03f),"KUZGUN",1.7f,kr,true);
  // sergi salonu
  OBJ++;f u=70.f,v=19.f,r=7.6f;int n=LOD==0?18:LOD==1?10:8;kn_sil(F.P(u,v,0),.5f,r+.4f,r+.4f,18,FB_BETON,PLAIN,true);for(int i=0;i<n;i++){f p=i*6.28318f/n,q=(i+1)*6.28318f/n;auto P=[&](f t,f R1,f y){return F.P(u+cosf(t)*R1,v+sinf(t)*R1,y);};V3 dn=P((p+q)/2,1,0)-F.P(u,v,0);quad(P(p,r,.5f),P(q,r,.5f),P(q,r,6.6f),P(p,r,6.6f),dn,i%4==1?hx(0xe6c68c):hx(0x6f8796),i%4==1?EMIT:GLASS);if(!LOD)kn_cb(P(p,r+.05f,.5f),P(p,r+.05f,6.6f),.08f,ko);}kn_sil(F.P(u,v,6.6f),1.3f,r+.7f,r+.7f,18,ana,PLAIN,true);if(LOD<2){kn_sil(F.P(u,v,7.9f),.35f,r-.4f,r-.4f,18,gr,PLAIN,true);kn_sil(F.P(u,v,3.2f),.35f,r+.06f,r+.06f,18,ko,PLAIN,false);}
  kn_b(F,86.f,95.f,9.6f,c,3.7f,4.f,ana,LINE,KYUZ|KT);if(LOD<2){for(int s=0;s<2;s++)oz_sil(F,86.6f+s*7.8f,10.2f,DKK,3.7f,.14f,.14f,7,gr);Face X=mkFace(F.p(90.5f,c),F.U,F.V*-1);oz_pano(X,-1.6f,1.6f,DKK,2.8f,.17f,ko);for(int s=0;s<2;s++)oz_pano(X,s?.08f:-1.45f,s?1.45f:-.08f,.3f,2.65f,.2f,hx(0xf0d29a),EMIT);}}
 // personel otoparkı
 OBJ++;dk_gozU(F,28.f,32.8f,62.f,19,1,3,2.5f);for(int i=0;i<19;i++)if(h.sans(.7f,1,i))ts_ar(F,63.25f+i*2.5f,30.3f,1,0);
 // ---------- holler
 auto hol=[&](f a,f b,f c,f e,f H,int s0,int ndok,int dokyuz){OBJ++;kn_govde(F,a,b,c,e,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s==dokyuz)for(int i=0;i<ndok;i++)fbk_dok(D,4.f+i*5.2f,i+1,ana,h.sans(.5f,s0,i));else if(s<2){kn_garaj(D,D.l*.2f,4.4f,4.8f,ana,0);if(D.l>50)kn_garaj(D,D.l*.72f,4.4f,4.8f,ana,0);}else kn_garaj(D,D.l*.5f-2.2f,4.4f,4.8f,ana,0);
   fbk_pen(D,2.f,D.l-2.f,H-4.4f,H-3.1f,max(4,(int)(D.l/5.f)),ko,h,s0+s,.18f);fbk_panel(D,H-1.9f,H-.4f,ana,6.f);});kn_duzcati(F,a,b,c,e,H-.8f,.8f,pn,ko,hx(0xcdcbc6));};
 hol(8,42,73,97,15.4f,100,6,1);hol(46,104,73,108,12.4f,110,0,-1);hol(60,132,39,65.6f,11.4f,120,9,-1);
 // boyahane: yüksek, düşey nervürlü, cam bant
 OBJ++;{f a=108,b=150,c=73,e=108,H=20.f;kn_govde(F,a,b,c,e,0,H,gr*1.06f,PLAIN,[&](KDuvar&D,int s){if(s==0||s==3)kn_garaj(D,D.l*.62f,4.4f,4.8f,ana,0);fbk_pen(D,1.6f,D.l-1.6f,7.f,9.2f,9,ko,h,130+s,.3f);if(!LOD)for(int i=1;i<14;i++)D.pano(D.l*i/14-.12f,D.l*i/14+.12f,9.6f,H-2.4f,-.05f,gr*.88f,LINE);if(LOD<2){D.serit(H-2.1f,H-.5f,vr);D.serit(0,.7f,hx(0x8f8a84));}else D.pano(0,D.l,H-2.1f,H-.5f,-.1f,vr,LINE);});kn_duzcati(F,a,b,c,e,H-.8f,.8f,gr,ko,hx(0xcdcbc6));
  for(int i=0;i<6;i++){f u=a+5.f+i*6.4f,v=c+12.f;fbk_baca(F,u,v,H-.8f,34.f,1.f,.9f,i%2?1:2,FB_SAC,ana,kr,2,1.7f,12,0);if(LOD<2){OBJ++;kn_b(F,u-1.9f,u+1.9f,v+3.f,v+9.f,H-.8f,H+2.2f,hx(0xb9bdc0),LINE,KDIK|KU);kn_b(F,u-.7f,u+.7f,v+.6f,v+3.f,H-.2f,H+1.2f,FB_SACK,LINE,KL|KR|KU);if(!LOD){Face X=oz_yuz(F,u-1.9f,u+1.9f,v+3.f,v+9.f,1);oz_pano(X,.3f,3.5f,H-.2f,H+1.8f,.04f,hx(0x7f858b));}}else if(!i)kn_b(F,a+3.f,b-3.f,v+3.f,v+9.f,H,H+2.2f,hx(0xb9bdc0),LINE,KHEP);}
  if(LOD<2){sk_boru(1,F.P(a+3.f,c+24.f,H+1.f),F.P(b-3.f,c+24.f,H+1.f),.6f,.6f,8,FB_SAC);for(int i=0;i<3;i++)fbk_fener(F,a+5.f+i*12.f,a+13.f+i*12.f,c+27.f,c+30.f,H-.8f);}anit_gunes(F,a+3.f,b-3.f,c+2.f,c+9.f,H-.8f);
  fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c),F.U,F.V*-1),0,H-6.4f,.09f),"BOYAHANE",2.4f,ana,true);fbk_yaz(dk_dz(mkFace(F.p(b,(c+e)/2),F.V,F.U),0,H-6.4f,.09f),"KUZGUN",3.f,ana,true);}
 // hol yazıları
 fbk_yaz(dk_dz(mkFace(F.p(124.6f,39.f),F.U,F.V*-1),0,3.6f,.05f),"MONTAJ",2.3f,ana,true);fbk_yaz(dk_dz(mkFace(F.p(132.f,48.f),F.V,F.U),0,3.4f,.05f),"KUZGUN",2.4f,ana,true);if(LOD<2){fbk_yaz(dk_dz(mkFace(F.p(25.f,73.f),F.U,F.V*-1),0,11.f-3.6f,.05f),"PRES",2.f,ana);fbk_yaz(dk_dz(mkFace(F.p(80.f,73.f),F.U,F.V*-1),0,5.6f,.05f),"GoVDE",1.9f,ana);}
 // köprüler: gövde → boyahane → montaj
 ts_bant(F.P(103.8f,96.f,7.6f),F.P(108.2f,96.f,7.6f),3.6f,3.2f,pn,ana,0,0);ts_bant(F.P(124.f,73.2f,6.2f),F.P(124.f,65.4f,6.2f),3.8f,3.3f,pn,ana,0,0);ts_bant(F.P(41.8f,84.f,5.f),F.P(46.2f,84.f,5.f),3.2f,3.f,pn,ana,0,0);
 // çatılar: fenerler, güneş tarlası, havalandırma
 OBJ++;{f y=11.4f-.8f;for(int i=0;i<6;i++)fbk_fener(F,65.f+i*11.4f,67.4f+i*11.4f,42.f,62.6f,y);for(int i=0;i<5;i++)anit_gunes(F,69.f+i*11.4f,74.8f+i*11.4f,42.4f,62.6f,y);y=11.6f;for(int i=0;i<2;i++)fbk_fener(F,49.f,101.f,76.f+i*26.4f,78.2f+i*26.4f,y);kn_govde(F,50.f,100.f,86.f,95.f,y,y+4.4f,pn,PLAIN,[&](KDuvar&D,int s){if(s<2)fbk_pen(D,1.f,D.l-1.f,y+1.5f,y+3.3f,12,ko,h,170+s,.25f);else if(LOD<2)D.pano(1.f,D.l-1.f,y+1.f,y+3.4f,-.04f,gr*.8f,LINE);});kn_duzcati(F,50.f,100.f,86.f,95.f,y+4.f,.4f,pn,ana,hx(0xcdcbc6));if(LOD<2)for(int i=0;i<9;i++){kn_sil(F.P(53.f+i*5.5f,90.5f,y+4.f),1.5f,.5f,.5f,8,FB_SAC,PLAIN,false);kn_sil(F.P(53.f+i*5.5f,90.5f,y+5.5f),.5f,.85f,.2f,8,FB_SACK,PLAIN,true);}if(LOD<2)for(int i=0;i<8;i++){f u=52.f+(i%4)*14.6f,v=i<4?80.4f:98.f;kn_b(F,u,u+3.4f,v,v+2.2f,y,y+1.6f,hx(0xb9bdc0),LINE,KDIK|KU);if(!LOD)kn_sil(F.P(u+1.7f,v+1.1f,y+1.6f),.25f,.85f,.85f,8,hx(0x5a5c64),PLAIN,true);}
  y=14.6f;for(int i=0;i<3;i++){kn_b(F,11.f,39.f,78.f+i*6.4f,81.f+i*6.4f,y,y+1.7f,pn,PLAIN,KDIK|KU,hx(0xa9c3cc),GLASS);}for(int i=0;i<2;i++)fbk_ince(F,14.f+i*20.f,75.6f,y,18.2f,.45f,2);}
 fbk_baca(F,44.f,111.6f,0,36.f,1.15f,.8f,0,hx(0xd8d1c3),ana,kr,4,2.2f,12,1);
 // ---------- pres arkası: sac rulo sahası, mal kabul rampaları, yağ tankları
 {if(LOD<2)kn_yer(F,8.f,42.f,97.f,114.f,DKY+.03f,TS_BETZ,PLAIN);OBJ++;for(int i=0;i<(LOD==2?0:5);i++){f u=9.6f+(i%3)*2.2f+(i>2?1.1f:0),y=DKY+(i>2?2.75f:1.f);sk_boru(1,F.P(u,72.6f-3.2f,y),F.P(u,71.f,y),.95f,.95f,10,hx(0xb4b9be),PLAIN,false);for(int s=0;s<2;s++)oz_disk(mkFace(F.p(u,s?71.f:69.4f),F.U,F.V*(s?1:-1)),0,y,.95f,10,0,hx(0x8f959b));if(!LOD)oz_disk(mkFace(F.p(u,69.4f),F.U,F.V*-1),0,y,.38f,8,.03f,hx(0x33343c));}
  Fr G=kn_yuz(F,8,42,73,97,1);ts_sacak(G,1.4f,33.f,6.2f,2.4f,ko);for(int i=0;i<6;i++){f c=4.f+i*5.2f;ts_dokcizgi(G,c,14.f);if(i==1||i==4)fbk_tir(F,42.f-c,97.62f+8.25f,1);else if(i!=3)fbk_dorse(F,42.f-c,97.62f+6.8f,1,i==2?3:0,i==2?ana:FB_BEYAZ,i==2?kr:vr);}
  for(int i=0;i<3;i++)fbk_tank(F,47.6f+i*3.6f,112.6f,1.5f,DKY,6.4f,i==1?kr:FB_SAC,i==1?ana:vr,false,false);}
 // ---------- bitmiş araç sahası
 OBJ++;for(int r=0;r<3;r++){f v0=9.f+r*18.4f;for(int s=0;s<2;s++)dk_gozU(F,v0+s*5.f,v0+4.9f+s*5.f,139.4f,15,0,0,2.5f,s==0);for(int s=0;s<2;s++)for(int i=0;i<15;i++)if(h.sans(r==2?.55f:.9f,140+r,s*20+i))ts_ar(F,140.65f+i*2.5f,v0+2.45f+s*5.f,1,0);}
 for(int i=0;i<2;i++)for(int j=0;j<2;j++)anit_direk(F,148.f+j*20.f,22.2f+i*18.4f,12.f,true,false);if(LOD<2){fbk_tabela(F,158.f,65.2f,DKY,9.f,1.7f,1.f,ana,kr,"SEVKiYAT",.9f);}
 // ---------- araç taşıyıcı yükleme
 for(int i=0;i<=4;i++)dk_cizgi(F,156.f+i*5.4f,78.f,156.f+i*5.4f,98.f,TS_SARI);for(int i=0;i<4;i++)if(i!=2)fbk_tasiyici(F,158.7f+i*5.4f,88.f,1,i==1?hx(0x3a5f8a):FB_KIR,i==0?63:i==1?27:56,h,150+i*3);fbk_tir(F,169.5f,88.f,1);if(LOD<2)dk_tara(F,155.f,177.f,103.f,107.f,TS_SARI,1.6f);
 // ---------- giriş
 ts_kulube(F,127.2f,5.8f,ana,4.f,2,4.f);dk_cizgi(F,120.f,2.f,134.4f,2.f,DK_CZG);fbk_tabela(F,38.f,3.4f,DKK,15.f,3.2f,1.2f,ana,kr,"KUZGUN OTOMOTiV",1.15f,"ARAc FABRiKASI",.6f);for(int i=0;i<5;i++)ts_bayrak(F,96.f+i*2.f,3.4f,10.5f,i&1?kr:ana,i&1?ana:kr,DKK-.1f,2.f);
 {static const f x[]={6,18,52,64,76,88};for(int i=0;i<6;i++)fbk_agac(F,x[i],3.5f,5.6f+(i%3)*.7f,i,k);for(int i=0;i<4;i++)fbk_agac(F,(i&1)?5.f:53.f,i<2?11.f:64.f,5.4f+i*.3f,i,2);for(int i=0;i<3;i++)fbk_agac(F,20.f+i*48.f,118.4f-.2f,3.6f,i*3,1);for(int i=0;i<3;i++)fbk_agac(F,29.f+(i-1)*1.5f,55.f+(i&1)*1.2f,4.6f,i*3+1,3);}
 anit_direk(F,57.4f,24.f,9.5f,true);anit_direk(F,57.4f,52.f,9.5f,true);anit_direk(F,115.f,36.f,9.5f,true);anit_direk(F,152.f,74.f,11.f,true);anit_direk(F,152.f,104.f,11.f,true);if(LOD<2)sk_hidrant(Fr{F.p(112.f,34.f),F.U,F.V},0);
 fbk_cevre(F,w,d,ko,{P2{.5f,118.5f},P2{136.f,179.5f}});fbk_bitir(bi,.5f,8.6f);}
// </arac>
// <lastik>
// ------------------------------------------------------------------ LASTİK FABRİKASI 130 x 90
// Akış: hammadde siloları ve kauçuk balyaları (sol) → karışım kulesi → testere dişli yarı mamul holü → pişirme holü (buharlı, arkada) → mamul ambarı ve sevkiyat (sağ). Kazan dairesi ve iki baca sol arkada.
// dev lastik: ekseni V olan ayakta teker (anıt), jantlı
static void fbk_devlastik(const Fr&F,f u,f v,f y,f r,f en,V3 jant){OBJ++;int n=LOD==0?26:LOD==1?14:10;V3 c=hx(0x2f2e35);f ri=r*.60f,ro=r*.93f;for(int i=0;i<n;i++){f p=i*6.28318f/n,q=(i+1)*6.28318f/n;auto P=[&](f a,f R1,f z){return F.P(u+cosf(a)*R1,v+z,y+r+sinf(a)*R1);};V3 dn=P((p+q)/2,1,0)-P(0,0,0);quad(P(p,r,-en*.36f),P(q,r,-en*.36f),P(q,r,en*.36f),P(p,r,en*.36f),dn,c,PLAIN);for(int s=0;s<2;s++){f z=s?1.f:-1.f;V3 nn=F.v3()*z;quad(P(p,r,z*en*.36f),P(q,r,z*en*.36f),P(q,ro,z*en*.5f),P(p,ro,z*en*.5f),nn+dn*.6f,c*1.12f,PLAIN);quad(P(p,ro,z*en*.5f),P(q,ro,z*en*.5f),P(q,ri,z*en*.5f),P(p,ri,z*en*.5f),nn,c*1.3f,PLAIN);kn_u(P(p,ri,z*en*.38f),P(q,ri,z*en*.38f),P(0,0,z*en*.44f),nn,(i*5/n)&1?jant:jant*.9f,PLAIN);if(!LOD)quad(P(p,ri,z*en*.5f),P(q,ri,z*en*.5f),P(q,ri,z*en*.38f),P(p,ri,z*en*.38f),dn*-1,c*.8f,PLAIN);}
  if(!LOD&&(i&1))for(int s=0;s<2;s++){f z=s?en*.05f:-en*.33f;quad(P(p,r+.10f,z),P(q,r+.10f,z),P(q,r+.10f,z+en*.28f),P(p,r+.10f,z+en*.28f),dn,c*.72f,PLAIN);}}
 if(!LOD){for(int s=0;s<2;s++){Face X=mkFace(F.p(u,v+(s?1:-1)*en*.44f),F.U,F.V*(s?1:-1));oz_disk(X,0,y+r,r*.15f,10,.04f,c*1.5f);for(int i=0;i<5;i++){f a=i*1.2566f+.6f;oz_disk(X,cosf(a)*r*.38f,y+r+sinf(a)*r*.38f,r*.11f,7,.03f+.03f*(1-.86f),hx(0x55545e));}}}}
// yerde lastik istifi (düşey kule): n lastik
static void fbk_istif(const Fr&F,f u,f v,f y,int n,f r=.52f){V3 c=hx(0x323139);f e=.26f;if(LOD){kn_b(F,u-r*.85f,u+r*.85f,v-r*.85f,v+r*.85f,y,y+n*e,c,PLAIN,KHEP);return;}for(int i=0;i<n;i+=2){f h=min(2,n-i)*e;kn_sil(F.P(u+((i>>1)&1?.04f:-.03f),v,y+i*e),h-.05f,r,r*.94f,8,c*(1.f+.14f*((i>>1)&1)),PLAIN,i+2>=n);}kn_sil(F.P(u,v,y+n*e-.04f),.02f,r*.5f,r*.5f,7,hx(0x1b1a1f),PLAIN,true);}
static void fb_lastik(const Fr&F0,f w,f d,int k){k%=2;const Fr&F=F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 ana=k?hx(0xc8472f):hx(0xe0a62e),ko=hx(0x34353d),kr=FB_KREM,pn=hx(0xd9d6cc),tg=hx(0x9a5a48),gr=hx(0xa9adb0),dm=hx(0x6f747c);
 const f a0=36,a1=100,b0=36,b1=66,H=8.4f,rh=3.4f;const int nt=8;const f tl=(a1-a0)/nt;
 dk_ada(F,.3f,102.f,.3f,6.4f,1.2f,OZ_CIM,GRASS);dk_ada(F,84.f,101.f,6.4f,20.f,2.f,OZ_CIM,GRASS);dk_ada(F,50.f,82.f,9.4f,25.f,1.2f,OZ_KAL,KALDIRIM);dk_ada(F,.3f,2.4f,6.6f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,2.5f,127.6f,d-3.2f,d-.3f,.5f,OZ_CIM,GRASS);
 kn_yer(F,101.6f,127.4f,24.f,41.f,DKY+.03f,TS_BETZ,PLAIN);if(LOD<2){kn_yer(F,4.f,34.f,28.f,60.f,DKY+.03f,TS_BETZ*.95f,PLAIN);}
 fbk_yol(F,5.f,28.f+2.f,100.f,30.f);dk_ok(F,60.f,28.2f,2,3.f);dk_ok(F,88.f,31.8f,0,3.f);dk_ok(F,108.f,14.f,1,3.f);dk_ok(F,119.f,14.f,3,3.f);dk_yaya(F,46.f,49.6f,9.8f,24.f,false);
 OBJ++;dk_gozU(F,8.f,12.8f,5.f,16,1,2,2.5f,false);dk_gozU(F,18.8f,23.6f,5.f,16,0,0,2.5f);for(int i=0;i<16;i++){if(h.sans(.75f,1,i))ts_ar(F,6.25f+i*2.5f,10.4f,3,i==7?1:0);if(h.sans(.6f,2,i))ts_ar(F,6.25f+i*2.5f,21.2f,1,0);}
 // ---------- testere dişli hol
 OBJ++;kn_govde(F,a0,a1,b0,b1,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s==0){for(int i=0;i<nt;i++){f x=tl*(i+.5f);if(i==1||i==6)kn_garaj(D,x-2.1f,4.2f,4.6f,ana,0);else fbk_pen(D,x-2.7f,x+2.7f,1.6f,4.6f,4,ko,h,10+i,.25f);}}else fbk_pen(D,1.5f,D.l-1.5f,4.f,5.6f,8,ko,h,20+s,.2f);if(LOD<2){D.serit(0,.7f,tg*.9f,BRICK);D.serit(H-1.f,H-.3f,ko);for(int i=1;i<nt&&s==0;i++)kn_b(D.F,tl*i-.22f,tl*i+.22f,-.26f,0,0,H-.3f,ko,LINE,LOD?KO:KO|KL|KR);}},0,0,13);
 for(int i=0;i<nt;i++){f x0=a0+tl*i,x1=x0+tl,y=H+rh,xm=x1-1.2f;OBJ++;quad(F.P(x0,b0,H),F.P(x0,b1,H),F.P(xm,b1,y),F.P(xm,b0,y),UP,dm,LINE);quad(F.P(x1,b0,H),F.P(x1,b1,H),F.P(xm,b1,y),F.P(xm,b0,y),F.u3()+UP*.3f,hx(0x9db4bf),GLASS);for(int s=0;s<2;s++){f v=s?b1:b0;kn_u(F.P(x0,v,H),F.P(x1,v,H),F.P(xm,v,y),F.v3()*(s?1:-1),s?pn:ana,PLAIN);}if(LOD==2)continue;
  kn_b(F,xm-.22f,xm+.18f,b0-.15f,b1+.1f,y-.05f,y+.16f,ko,LINE,KHEP);{V3 o=F.v3()*-.1f;kn_cb(F.P(x0,b0,H+.06f)+o,F.P(xm,b0,y+.06f)+o,.12f,ko);}if(!LOD){auto Q=[&](f t,f v,f e){return F.P(x1+(xm-x1)*t+e*.94f,v,H+rh*t+e*.33f);};for(int j=1;j<8;j++){f v=b0+(b1-b0)*j/8;quad(Q(0,v-.07f,.05f),Q(0,v+.07f,.05f),Q(1,v+.07f,.05f),Q(1,v-.07f,.05f),F.u3(),ko,LINE);f t=.0f;(void)t;V3 A=F.P(x0,v,H+.03f),B=F.P(xm,v,y+.03f),z=F.v3()*.05f;if(j&1)quad(A-z,B-z,B+z,A+z,UP,dm*.85f,LINE);}
   Face X=mkFace(F.p(x1-2.6f,b0),F.U,F.V*-1);oz_disk(X,0,H+1.05f,.72f,12,.04f,ko);oz_disk(X,0,H+1.05f,.40f,10,.07f,kr);oz_disk(X,0,H+1.05f,.16f,6,.1f,ko);}}
 // ---------- pişirme holü: buhar bacaları sırası
 OBJ++;{f c=b1,e=80,HH=13.2f;kn_govde(F,a0,a1,c,e,0,HH,ko*1.25f,PLAIN,[&](KDuvar&D,int s){if(s==0){D.y0=H;return;}if(s==1)for(int i=0;i<3;i++)kn_garaj(D,8.f+i*22.f,4.2f,4.6f,ana,0);fbk_pen(D,1.6f,D.l-1.6f,7.6f,9.4f,s==1?16:4,kr,h,30+s,.55f);if(LOD<2)D.serit(HH-1.5f,HH-.5f,ana);else D.pano(0,D.l,HH-1.5f,HH-.4f,-.1f,ana,LINE);ts_dikis(D,.2f,7.2f,ko*1.1f,4.f);},0,0,15);kn_duzcati(F,a0,a1,c,e,HH-.6f,.6f,ko*1.25f,ana,FB_CATI);
  for(int i=0;i<6;i++){f u=a0+5.f+i*10.8f,v=c+5.f;fbk_ince(F,u,v,HH-.6f,HH+5.4f,.62f,1,FB_SAC);if(LOD<2){OBJ++;kn_b(F,u-1.6f,u+1.6f,v-1.6f,v+1.6f,HH-.6f,HH+.9f,gr,LINE,KDIK|KU);if(i<5)sk_boru(1,F.P(u+1.6f,v+3.6f,HH+.6f),F.P(u+10.f,v+3.6f,HH+.6f),.3f,.3f,6,i&1?ana:FB_SACK);if(i<5)kn_b(F,u+4.f,u+6.8f,v+4.4f,v+7.f,HH-.6f,HH+1.1f,hx(0xb9bdc0),LINE,KDIK|KU);}}}
 // ---------- karışım kulesi: kademeli, silolar, filtre
 OBJ++;{f a=14,b=33,c=43,e=60,HK=29.f;kn_govde(F,a,b,c,e,0,HK,gr,PLAIN,[&](KDuvar&D,int s){if(s==0)kn_garaj(D,11.5f,4.f,4.6f,ana,0);for(int j=0;j<4;j++)fbk_pen(D,1.4f,D.l-1.4f,8.f+j*4.6f,9.5f+j*4.6f,5,ko,h,50+s*4+j,.3f);if(LOD<2){D.serit(0,.7f,hx(0x8f8a84));D.serit(HK-2.6f,HK-.5f,ko);ts_dikis(D,.8f,HK-2.7f,gr*.88f,4.2f);}else D.pano(0,D.l,HK-2.6f,HK-.5f,-.1f,ko,LINE);});kn_duzcati(F,a,b,c,e,HK-.7f,.7f,gr,ana,FB_CATI);
  kn_govde(F,a+3,b-6,c+4,e-3,HK-.7f,HK+4.4f,ko,PLAIN,[&](KDuvar&D,int s){fbk_pen(D,.8f,D.l-.8f,HK+.9f,HK+2.6f,4,ana,h,70+s,.4f);});kn_duzcati(F,a+3,b-6,c+4,e-3,HK+4.f,.4f,ko,ana,FB_CATI);fbk_ince(F,b-3.f,c+5.f,HK-.7f,HK+6.4f,.5f,2);fbk_ince(F,b-3.f,c+8.f,HK-.7f,HK+6.4f,.5f,2);
  Face X=mkFace(F.p((a+b)/2,c),F.U,F.V*-1);fbk_yaz(dk_dz(X,0,HK-2.3f,.05f),"DEVRAN",1.5f,ana,true);fbk_yaz(dk_dz(mkFace(F.p(a,(c+e)/2),F.V,F.U*-1),0,HK-2.3f,.05f),"DEVRAN",1.5f,ana,true);
  // is karası ve kimyasal silolar (ön), pnömatik borular
  for(int i=0;i<4;i++){f u=a+2.f+i*3.f+(i>2?.0f:0),v=39.2f;fbk_tank(F,u-1.f+i*.3f,v,1.45f,DKY,15.2f,i<2?hx(0x4a4b53):kr,i<2?ana:ko,true,i==0);if(LOD<2){OBJ++;f x=u-1.f+i*.3f;sk_boru(1,F.P(x,v,15.4f),F.P(x,v,18.6f),.2f,.2f,6,FB_SACK);sk_boru(1,F.P(x,v,18.5f),F.P(x,c,20.2f),.2f,.2f,6,FB_SACK);}}
  // kauçuk balyaları
  if(LOD<2)for(int i=0;i<6;i++)ts_palet(F,5.f+(i%2)*1.8f,40.f+(i/2)*2.f,DKY+.05f,1,i%3==1?hx(0x6d5138):hx(0xb58a52),1.f+(i%3)*.3f);
  ts_bant(F.P(b-.4f,53.f,9.6f),F.P(a0+5.f,53.f,9.6f),2.4f,2.4f,gr,ana,0,0);}
 // ---------- kazan dairesi ve bacalar
 OBJ++;{f a=12,b=31,c=65,e=77,HK=9.6f;kn_govde(F,a,b,c,e,0,HK,tg,BRICK,[&](KDuvar&D,int s){int n=s<2?4:3;if(LOD==2)n=0;for(int i=0;i<n;i++){f x=D.l*(i+.5f)/n;if(s==0&&i==2)kn_garaj(D,x-1.7f,3.4f,4.4f,ko,1);else fbk_fpen(D,x,1.4f,2.2f,4.6f,true,kr,kr,h(80+s,i));}D.serit(HK-1.f,HK-.6f,kr);});kn_duzcati(F,a,b,c,e,HK-.2f,.6f,tg,kr,FB_CATI);if(LOD<2){oz_isiklik(F,a+3.f,c+3.f,HK-.2f,8.f,2.4f);fbk_ince(F,a+15.f,c+4.f,HK-.2f,HK+3.f,.4f,1);}else fbk_agiz(a+15.f,c+4.f,HK+3.f,.8f,1);
  for(int i=0;i<2;i++){f u=16.6f+i*9.6f,v=82.f;OBJ++;kn_b(F,u-2.1f,u+2.1f,v-2.1f,v+2.1f,0,2.f,FB_BETON,LINE,KDIK|KU);fbk_baca(F,u,v,2.f,i?37.f:45.f,1.55f,1.05f,0,hx(0xd3cbbb),i?ko:ana,kr,4,2.6f,14,1);if(LOD<2){OBJ++;kn_b(F,u-.7f,u+.7f,e-.1f,v-1.2f,4.2f,6.f,FB_SACK,PLAIN,KL|KR|KU|KT);}}}
 // ---------- mamul ambarı, rampalar, tırlar
 OBJ++;{f a=102,b=127,c=41.6f,e=80,HK=10.4f;kn_govde(F,a,b,c,e,0,HK,pn,PLAIN,[&](KDuvar&D,int s){if(s==0)for(int i=0;i<4;i++)fbk_dok(D,3.8f+i*5.8f,i+1,ko,i!=2);else if(s==1)kn_garaj(D,10.f,4.2f,4.6f,ana,0);fbk_panel(D,HK-2.8f,HK-.5f,ana,5.f);});kn_duzcati(F,a,b,c,e,HK-.8f,.8f,pn,ko,FB_CATI);for(int i=0;i<3;i++)fbk_fener(F,a+3.f,b-3.f,c+16.f+i*7.f,c+18.f+i*7.f,HK-.8f);anit_gunes(F,a+3.f,b-3.f,c+2.f,c+14.f,HK-.8f);Fr G=kn_yuz(F,a,b,c,e,0);ts_sacak(G,.6f,b-a-.6f,6.1f,2.4f,ko);for(int i=0;i<4;i++)ts_dokcizgi(G,3.8f+i*5.8f,15.f);fbk_tir(F,a+3.8f,c-.62f-8.25f,3);fbk_dorse(F,a+9.6f,c-.62f-6.8f,3,3,ko,ana);fbk_tir(F,a+21.2f,c-.62f-8.25f,3);
  fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c),F.U,F.V*-1),0,HK-2.45f,.05f),"DEVRAN LASTiK",1.6f,ko,true);ts_bant(F.P(a0+62.f,73.f,8.f),F.P(a+1.f,73.f,7.f),2.4f,2.4f,gr,ana,0,0);}
 // ---------- lastik istif sahası
 {OBJ++;if(LOD==2){kn_b(F,64.f,77.4f,82.f,83.05f,DKY,1.5f,hx(0x38373f),PLAIN,KHEP);kn_b(F,4.4f,10.6f,51.f,56.4f,DKY,1.7f,hx(0x38373f),PLAIN,KHEP);}else{for(int i=0;i<11;i++)fbk_istif(F,64.6f+i*1.22f,82.55f,DKY+.02f,4+h.sec(4,90,i));for(int r=0;r<4;r++)for(int i=0;i<5;i++)fbk_istif(F,5.f+i*1.22f,51.6f+r*1.3f,DKY+.05f,5+h.sec(4,91+r,i));for(int i=0;i<4;i++)fbk_istif(F,86.f+i*1.6f,83.4f,DKY+.02f,3+(i&1),.75f);}}
 // ---------- yönetim: iki kat, cam + koyu çerçeve
 OBJ++;{f a=52,b=80,c=13,e=23.4f,HK=8.2f;kn_govde(F,a,b,c,e,0,HK,kr,PLAIN,[&](KDuvar&D,int s){if(s==0){kn_giydirme(D,.8f,18.f,.35f,3.6f,2,1.45f,.12f,ko,ko,.12f,h.alt(5),0,.3f);for(int j=0;j<2;j++)fbk_pen(D,20.f,27.f,1.2f+j*3.6f,3.f+j*3.6f,4,ko,h,100+j,.3f);}else for(int j=0;j<2;j++)fbk_pen(D,1.2f,D.l-1.2f,1.2f+j*3.6f,3.f+j*3.6f,s==1?10:4,ko,h,104+s*2+j,.3f);});kn_duzcati(F,a,b,c,e,HK-.6f,.6f,kr,ana);dk_klima(F,a+4.f,c+4.f,HK-.6f,3.f,1.8f,1.4f);kn_b(F,a+7.f,a+13.f,c-2.4f,c,3.3f,3.6f,ana,LINE,KYUZ|KT);if(LOD<2){for(int s=0;s<2;s++)oz_sil(F,a+7.4f+s*5.2f,c-2.f,DKK,3.3f,.1f,.1f,7,ko);Face X=mkFace(F.p(a+10.f,c),F.U,F.V*-1);oz_pano(X,-1.2f,1.2f,DKK,2.6f,.17f,ko);for(int s=0;s<2;s++)oz_pano(X,s?.07f:-1.08f,s?1.08f:-.07f,.3f,2.45f,.2f,hx(0xf0d29a),EMIT);}}
 // ---------- anıt lastik, tabela, giriş
 OBJ++;kn_b(F,88.4f,96.6f,11.6f,15.4f,0,1.1f,FB_BETON,LINE,KHEP);fbk_devlastik(F,92.5f,13.5f,.9f,4.7f,2.9f,kr);for(int s=0;s<(LOD==2?0:2);s++)frus(F,s?94.6f:87.8f+.8f,s?96.4f:90.4f,12.4f,14.6f,1.1f,s?95.6f:88.6f,s?96.2f:89.4f,12.7f,14.3f,2.6f,FB_BETON,LINE,FB_BETON,LINE);fbk_tabela(F,68.f,3.4f,DKK,13.f,2.8f,1.2f,ko,ana,"DEVRAN LASTiK",1.05f,"LASTiK FABRiKASI",.55f);
 ts_kulube(F,113.4f,6.f,ana,4.f,2,4.f);ts_kantar(F,122.6f,8.f,23.f);dk_cizgi(F,105.f,2.2f,120.f,2.2f,DK_CZG);for(int i=0;i<3;i++)ts_bayrak(F,80.f+i*2.f,3.4f,9.f,i==1?ko:ana,i==1?ana:kr,DKK-.1f,1.8f);
 for(int i=0;i<4;i++)fbk_agac(F,8.f+i*14.f,3.5f,5.4f+(i%3)*.6f,i,k);for(int i=0;i<4;i++)fbk_agac(F,36.f+i*9.f+(i>1?22.f:0),d-1.9f,4.2f+(i&1)*.4f,i*2,1);fbk_agac(F,99.f,17.6f,5.f,3,2);
 anit_direk(F,48.f,27.f,9.5f,true);anit_direk(F,101.f,32.f,10.f,true);anit_direk(F,3.6f,62.f,9.f,true);if(LOD<2)sk_hidrant(Fr{F.p(82.8f,28.f),F.U,F.V},0);
 fbk_cevre(F,w,d,ko,{P2{.5f,102.f}});fbk_bitir(bi,.45f,5.f);}
// </lastik>
// <cimento>
// ------------------------------------------------------------------ ÇİMENTO FABRİKASI 120 x 90
// Akış: kırılmış kireçtaşı (sağ arka) → kemerli ham madde ambarı → farin değirmeni → ön ısıtıcı kule → döner fırın → soğutucu → klinker kubbesi → çimento değirmeni → silolar → dökme / torbalı sevkiyat (önde).
// yarım silindir çatılı ambar (mahya U boyunca)
static void fbk_kemerli(const Fr&F,f u0,f u1,f v0,f v1,f y0,f H,V3 c,V3 uc){OBJ++;int n=LOD==0?12:LOD==1?8:5;f m=(v0+v1)/2,r=(v1-v0)/2;auto P=[&](int i,f u){f a=3.14159f*i/n;return F.P(u,m-cosf(a)*r,y0+sinf(a)*(H-y0));};for(int i=0;i<n;i++){V3 dn=(P(i,0)+P(i+1,0))*.5f-F.P(0,m,y0);quad(P(i,u0),P(i,u1),P(i+1,u1),P(i+1,u0),dn,c,LINE);for(int s=0;s<2;s++){f u=s?u1:u0;kn_u(F.P(u,m,y0),P(i,u),P(i+1,u),F.u3()*(s?1:-1),uc,PLAIN);}}if(y0>.3f)kn_b(F,u0,u1,v0,v1,0,y0,FB_BETON,LINE,KDIK);if(LOD)return;int q=(int)((u1-u0)/5);for(int j=0;j<=q;j++){f u=u0+(u1-u0-.3f)*j/q;for(int i=0;i<n;i++){V3 k=norm((P(i,0)+P(i+1,0))*.5f-F.P(0,m,y0))*.12f;quad(P(i,u)+k,P(i,u+.3f)+k,P(i+1,u+.3f)+k,P(i+1,u)+k,k,c*.84f,LINE);}}}
static void fb_cimento(const Fr&F0,f w,f d,int k){k%=2;const Fr&F=F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 ana=k?hx(0x3a7a6c):hx(0x2f6b9c),ko=hx(0x4a4e57),kr=FB_KREM,be=hx(0xcdc6b8),bk=hx(0xb3ab9c),sr=k?hx(0xd98a3a):hx(0xd9b23a);
 dk_ada(F,.3f,90.f,.3f,5.6f,1.2f,OZ_CIM,GRASS);dk_ada(F,.3f,2.2f,5.8f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,30.f,52.f,8.6f,22.f,1.2f,OZ_CIM,GRASS);dk_ada(F,2.3f,88.f,d-2.4f,d-.3f,.4f,OZ_CIM,GRASS);kn_yer(F,18.f,118.4f,34.f,87.f,DKY+.03f,TS_BETZ*1.03f,PLAIN);
 fbk_yol(F,4.f,28.4f,118.f,28.4f);dk_ok(F,60.f,26.4f,2,3.f);dk_ok(F,78.f,30.4f,0,3.f);dk_ok(F,95.f,18.f,1,3.f);dk_ok(F,108.f,18.f,3,3.f);
 OBJ++;dk_gozU(F,7.f,11.8f,4.6f,9,1,1,2.5f,false);dk_gozU(F,17.6f,22.4f,4.6f,9,0,0,2.5f);for(int i=0;i<9;i++){if(h.sans(.75f,1,i))ts_ar(F,5.85f+i*2.5f,9.4f,3,0);if(h.sans(.6f,2,i))ts_ar(F,5.85f+i*2.5f,20.f,1,i==4?1:0);}
 // ---------- ön ısıtıcı kule: çelik iskelet, beş kat, çift sıra siklon, dik gaz borusu
 {const f u=27.f,v=62.f,a=5.4f;const int kt=LOD==2?1:5;const f fl=9.2f,H=fl*5+1.2f;OBJ++;ts_kafes(F,u,v,a,a,DKY,H,5,FB_CELIK,.32f);if(LOD==2){for(int i=1;i<=5;i++)kn_b(F,u-a-.4f,u+a+.4f,v-a-.4f,v+a+.4f,fl*i+.4f,fl*i+1.1f,bk,LINE,KHEP);kn_b(F,u-3.4f,u+3.4f,v-3.4f,v+3.4f,6.f,H-1,be*.95f,PLAIN,KDIK);}(void)kt;
  if(LOD<2)for(int i=1;i<=5;i++){OBJ++;f y=fl*i+.7f;kn_b(F,u-a-.5f,u+a+.5f,v-a-.5f,v+a+.5f,y,y+.35f,bk,LINE,KHEP|KT);if(!LOD)for(int s=0;s<4;s++){Face X=oz_yuz(F,u-a-.4f,u+a+.4f,v-a-.4f,v+a+.4f,s);for(int q=0;q<2;q++)oz_levha(X.F.P(0,0,y+.8f+q*.5f),X.F.P(2*a+.8f,0,y+.8f+q*.5f),X.F.P(2*a+.8f,0,y+.9f+q*.5f),X.F.P(0,0,y+.9f+q*.5f),X.F.v3()*-1,TS_SARI);}
   for(int z=0;z<2;z++){f cu=u+(z?2.5f:-2.5f),cv=v+((i&1)?1.2f:-1.2f),yb=y-6.6f;V3 o=F.P(cu,cv,0);V3 c=i&1?hx(0xc49a72):hx(0xb0855f);kn_sil(o+UP*yb,3.4f,.5f,1.9f,LOD?8:12,c*.92f,PLAIN,false);kn_sil(o+UP*(yb+3.4f),2.6f,1.9f,1.9f,LOD?8:12,c,PLAIN,true);if(!LOD)sk_boru(0,F.P(cu,cv,yb+.4f),F.P(u,cv+(i&1?-1.6f:1.6f),yb-1.4f),.38f,.38f,6,c*.85f);if(i<5)sk_boru(1,o+UP*(yb+6.f),o+UP*(yb+9.4f),.8f,.8f,8,c*.88f);}}
  kn_b(F,u-a+.6f,u+a-.6f,v-a+.6f,v+a-.6f,H-.2f,H+3.4f,ana,PLAIN,KHEP,ko,LINE);if(LOD<2)fbk_yaz(dk_dz(mkFace(F.p(u,v-a+.6f),F.U,F.V*-1),0,H+.9f,.05f),"KAYABAsI",1.5f,kr,true);
  // asansör kulesi ve aşağı inen gaz borusu
  OBJ++;kn_b(F,u+a+.7f,u+a+3.1f,v+1.4f,v+4.f,0,H+4.6f,be,PLAIN,KHEP,ana,LINE);sk_boru(2,F.P(u-a-1.8f,v,H-1.f),F.P(u-a-1.8f,v,10.f),1.05f,1.05f,10,FB_SACK);sk_boru(1,F.P(u-a-1.8f,v,H-1.6f),F.P(u-2.f,v,H-1.6f),1.05f,1.05f,10,FB_SACK);}
 // ---------- elektrofiltre ve ana baca
 fbk_filtre(F,7.f,57.6f,12.6f,8.4f,DKY,15.4f,be);OBJ++;kn_b(F,18.8f,21.2f,60.8f,63.2f,8.6f,11.2f,FB_SACK,PLAIN,KHEP|KT);kn_b(F,9.6f,17.4f,71.6f,79.4f,0,2.2f,FB_BETON,LINE,KDIK|KU);fbk_baca(F,13.5f,75.5f,2.2f,62.f,2.3f,1.5f,0,hx(0xd8d1c3),FB_KIR,kr,5,3.f,16,1);if(LOD<2)kn_b(F,12.4f,14.6f,65.8f,73.8f,9.6f,12.f,FB_SACK,PLAIN,KHEP|KT);
 // ---------- döner fırın: eğik boru, bileziklere oturan ayaklar, çevirme dişlisi
 {OBJ++;V3 A=F.P(32.f,62.f,14.6f),B=F.P(80.f,62.f,10.2f),t=B-A;auto P=[&](f q){return A+t*q;};V3 kc=hx(0x8a6a58);if(LOD==2)sk_boru(2,A,B,2.1f,2.1f,7,kc);else{for(int i=0;i<4;i++)sk_boru(1,P(i*.25f),P(i*.25f+.25f),2.05f,2.05f,LOD?10:16,i==3?hx(0xa8573d):i==2?hx(0x9a6049):kc);static const f z[]={.13f,.5f,.86f};for(int i=0;i<3;i++){sk_boru(1,P(z[i]-.012f),P(z[i]+.012f),2.5f,2.5f,LOD?10:16,FB_SACK,PLAIN,true);if(!LOD)sk_boru(0,P(z[i]+.012f),P(z[i]-.012f),2.5f,2.5f,16,FB_SACK,PLAIN,true);}sk_boru(1,P(.56f),P(.58f),2.75f,2.75f,LOD?10:18,sr,PLAIN,true);if(!LOD)sk_boru(0,P(.58f),P(.56f),2.75f,2.75f,18,sr,PLAIN,true);}
  static const f z[]={.13f,.5f,.86f};for(int i=0;i<3;i++){OBJ++;f u=32.f+48.f*z[i],y=14.6f-4.4f*z[i]-2.6f;frus(F,u-1.7f,u+1.7f,59.2f,64.8f,0,u-1.3f,u+1.3f,59.6f,64.4f,y-.6f,FB_BETON,LINE,FB_BETON,LINE);if(LOD<2)for(int s=0;s<2;s++)kn_b(F,u-1.1f,u+1.1f,s?63.f:59.8f,s?64.2f:61.f,y-.6f,y+.9f,ko,LINE,KHEP);}if(!LOD){kn_b(F,58.4f,61.4f,65.f,67.4f,0,6.6f,FB_BETON,LINE,KDIK|KU);kn_b(F,58.8f,61.f,64.6f,66.8f,6.6f,8.4f,ana,LINE,KHEP);}
  // soğutucu + kontrol
  kn_govde(F,79.4f,91.f,57.f,67.f,0,14.2f,be,PLAIN,[&](KDuvar&D,int s){fbk_pen(D,1.f,D.l-1.f,9.8f,11.2f,5,ko,h,10+s,.6f);if(s==0)kn_garaj(D,3.8f,4.f,4.4f,ana,0);if(LOD<2)D.serit(12.4f,13.5f,ana);});kn_duzcati(F,79.4f,91.f,57.f,67.f,13.8f,.4f,be,ko,FB_CATI);if(LOD<2)for(int i=0;i<3;i++)sk_boru(1,F.P(82.f+i*3.4f,57.2f,3.f),F.P(82.f+i*3.4f,55.2f,3.f),.8f,.9f,9,ana,PLAIN,true);fbk_ince(F,88.6f,64.4f,13.8f,21.f,.7f,2);}
 // ---------- klinker kubbesi
 {OBJ++;f u=105.6f,v=62.f,r=9.4f;V3 o=F.P(u,v,0);int n=22;kn_sil(o,6.6f,r,r,n,be,PLAIN,false);kn_sil(o+UP*6.6f,4.4f,r+.25f,r*.72f,n,FB_SACK,PLAIN,false);kn_sil(o+UP*11.f,3.f,r*.72f,r*.22f,n,FB_SACK*.96f,PLAIN,true);if(LOD<2){kn_sil(o+UP*13.9f,1.8f,1.7f,1.7f,10,ana,PLAIN,true);kn_sil(o+UP*5.3f,.8f,r+.06f,r+.06f,n,ana,PLAIN,false);if(!LOD)for(int i=0;i<11;i++){f a=i*.5712f;V3 e=F.u3()*cosf(a)+F.v3()*sinf(a),s=cross(UP,e);V3 A=o+e*(r+.1f);quad(A-s*.3f,A+s*.3f,A+s*.3f+UP*5.2f,A-s*.3f+UP*5.2f,e,be*.9f,LINE);}}ts_bant(F.P(90.6f,62.f,7.f),F.P(105.6f,62.f,14.4f),2.2f,2.4f,be,ana,0,0);}
 // ---------- ham madde ambarı, farin değirmeni, kırma taş yığını
 fbk_kemerli(F,42.f,86.f,71.4f,86.f,2.4f,12.2f,hx(0xa9b0b4),be);if(LOD<2)for(int s=0;s<2;s++){Face X=mkFace(F.p(s?86.f:42.f,78.7f),F.V,F.U*(s?1:-1));oz_pano(X,-2.4f,2.4f,DKY,5.4f,.06f,ana);}
 fbk_yigin(F,92.f,117.6f,73.6f,87.4f,6.f,hx(0xcfc7b6),hx(0xa79f90),4,.6f,DKY+.05f);ts_bant(F.P(93.f,79.6f,5.f),F.P(85.f,78.7f,10.2f),2.f,2.2f,be,ana,1,DKY);
 OBJ++;{f a=22,b=36,c=72.4f,e=85.4f,H=19.f;kn_govde(F,a,b,c,e,0,H,be*.97f,PLAIN,[&](KDuvar&D,int s){if(s==0||s==1)kn_garaj(D,5.f,4.f,4.6f,ana,0);for(int j=0;j<2;j++)fbk_pen(D,1.4f,D.l-1.4f,7.4f+j*5.f,8.9f+j*5.f,4,ko,h,20+s*2+j,.3f);if(LOD<2)D.serit(H-1.8f,H-.5f,ana);ts_dikis(D,.2f,H-1.9f,be*.86f,3.5f);});kn_duzcati(F,a,b,c,e,H-.5f,.5f,be,ko,FB_CATI);fbk_siklon(F,a+4.f,c+5.f,H-.5f,H+7.f,2.f,be);fbk_ince(F,b-3.f,c+4.f,H-.5f,H+5.f,.55f,2);ts_bant(F.P(42.4f,78.7f,8.f),F.P(b-.4f,78.7f,14.f),2.2f,2.3f,be,ana,0,0);}
 // farin silosu
 {OBJ++;f u=11.f,v=44.f;V3 o=F.P(u,v,0);kn_sil(o,32.f,5.2f,5.2f,20,be*1.04f,PLAIN,false);kn_sil(o+UP*32.f,1.6f,5.4f,1.4f,20,FB_SACK,PLAIN,true);if(LOD<2){kn_sil(o+UP*27.4f,2.6f,5.25f,5.25f,20,ana,PLAIN,false);kn_sil(o+UP*33.5f,1.8f,1.1f,1.1f,8,FB_SACK,PLAIN,true);}ts_bant(F.P(11.f,46.f,33.6f),F.P(23.4f,57.4f,38.2f),1.8f,2.1f,be,ana,0,0);}
 // ---------- çimento siloları: dört beton silo, altı araç geçitli, üstte galeri ve yazı
 {for(int i=0;i<4;i++){OBJ++;f u=27.f+i*9.6f,v=41.4f,r=4.4f;V3 o=F.P(u,v,0);if(LOD<2){for(int q=0;q<4;q++)kn_b(F,u+(q&1?2.5f:-3.5f),u+(q&1?3.5f:-2.5f),v+(q&2?2.4f:-3.4f),v+(q&2?3.4f:-2.4f),0,5.6f,FB_BETON,LINE,KDIK);kn_sil(o+UP*5.f,.7f,r+.1f,r+.1f,18,FB_BETON*.95f,PLAIN,false);{int n=LOD?8:14;for(int z=0;z<n;z++){f p=z*6.28318f/n,q=(z+1)*6.28318f/n;kn_u(o+UP*5.f,o+UP*5.f+V3{cosf(p)*r,0,sinf(p)*r},o+UP*5.f+V3{cosf(q)*r,0,sinf(q)*r},UP*-1,FB_BETON*.6f,PLAIN);}}kn_sil(o+UP*3.9f,1.2f,.5f,1.3f,8,FB_SACK,PLAIN,false);}
   kn_sil(o+UP*(LOD==2?0:5.6f),LOD==2?26.f:20.4f,r,r,18,hx(0xdcd6ca),PLAIN,true);if(!LOD)for(int q=0;q<3;q++)kn_sil(o+UP*(10.f+q*5.f),.14f,r+.05f,r+.05f,18,be*.88f,PLAIN,false);if(LOD<2)kn_sil(o+UP*24.4f,1.f,r+.06f,r+.06f,18,sr,PLAIN,false);}
  OBJ++;kn_govde(F,23.6f,59.4f,39.f,43.8f,26.f,30.f,ana,PLAIN,[&](KDuvar&D,int s){if(s<2)fbk_pen(D,1.f,D.l-1.f,28.6f,29.4f,14,kr,h,40+s,.4f);},0,0,15);kn_duzcati(F,23.6f,59.4f,39.f,43.8f,29.7f,.3f,ana,kr,FB_CATI);for(int i=0;i<4;i++){char z[2]={"KAYA"[i],0};fbk_yazSil(F,27.f+i*9.6f,41.4f,4.4f,16.6f,0,z,4.2f,ana);}if(LOD<2)for(int i=0;i<2;i++)fbk_filtre(F,33.f+i*14.f,39.6f,4.f,3.6f,29.9f,35.f,FB_SACK);
  fbk_dorse(F,36.6f,41.4f,3,2,FB_SAC,ana);fbk_dorse(F,55.8f,38.4f,3,2,hx(0xe3ddcf),sr);if(LOD<2)for(int i=0;i<3;i++){dk_cizgi(F,31.8f+i*9.6f,30.6f,31.8f+i*9.6f,36.f,TS_SARI);}}
 // ---------- çimento değirmeni ve torbalama / sevkiyat
 OBJ++;{f a=64,b=81,c=37,e=50,H=15.4f;kn_govde(F,a,b,c,e,0,H,be,PLAIN,[&](KDuvar&D,int s){if(s==0)kn_garaj(D,6.4f,4.2f,4.8f,ana,0);for(int j=0;j<2;j++)fbk_pen(D,1.4f,D.l-1.4f,6.6f+j*3.8f,8.f+j*3.8f,5,ko,h,50+s*2+j,.3f);if(LOD<2)D.serit(H-1.8f,H-.5f,ana);});kn_duzcati(F,a,b,c,e,H-.6f,.6f,be,ko,FB_CATI);fbk_filtre(F,a+2.f,c+3.f,7.f,5.f,H-.6f,H+6.6f,FB_SACK);fbk_ince(F,b-3.6f,c+5.f,H-.6f,H+9.f,.6f,2);
  ts_bant(F.P(101.f,55.4f,7.4f),F.P(b-.4f,46.f,11.f),2.f,2.2f,be,ana,1,DKY);ts_bant(F.P(a+.4f,43.6f,12.f),F.P(59.f,41.6f,26.6f),1.8f,2.f,be,ana,0,0);
  a=86;b=114;c=39.f;e=52.6f;H=8.8f;OBJ++;kn_govde(F,a,b,c,e,0,H,kr,PLAIN,[&](KDuvar&D,int s){if(s==0)for(int i=0;i<4;i++)fbk_dok(D,4.f+i*6.6f,i+1,ana,i==1||i==2);fbk_panel(D,H-2.2f,H-.5f,ana,4.7f);});kn_duzcati(F,a,b,c,e,H-.7f,.7f,kr,ko,FB_CATI);fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c),F.U,F.V*-1),0,H-1.9f,.05f),"KAYABAsI ciMENTO",1.2f,kr,true);for(int i=0;i<2;i++)fbk_fener(F,a+3.f+i*12.f,a+11.f+i*12.f,c+5.f,c+7.f,H-.7f);if(LOD<2)for(int i=0;i<4;i++)ts_palet(F,112.8f-(i&1)*1.6f+2.6f,40.f+(i/2)*1.5f,DKY+.05f,1,hx(0xd9d2c2),1.f);
  fbk_dorse(F,a+10.6f,c-.62f-6.8f,3,0,kr,ana);ts_kamyon(F,a+17.2f,c-.62f-4.25f,3);fbk_damper(F,103.f,71.f,2);fbk_damper(F,68.f,30.2f,0);}
 // ---------- büro, tabela, giriş
 OBJ++;{f a=33,b=50,c=11,e=20.4f,H=7.8f;kn_govde(F,a,b,c,e,0,H,kr,PLAIN,[&](KDuvar&D,int s){for(int j=0;j<2;j++)fbk_pen(D,1.f,D.l-1.f,1.2f+j*3.5f,2.9f+j*3.5f,s<2?7:4,ko,h,70+s*2+j,.3f);if(LOD<2)D.serit(3.5f,3.9f,ana);});kn_duzcati(F,a,b,c,e,H-.5f,.5f,kr,ana);kn_b(F,a+6.4f,a+10.6f,c-1.8f,c,2.95f,3.2f,ana,LINE,KYUZ|KT);if(LOD<2){Face X=mkFace(F.p(a+8.5f,c),F.U,F.V*-1);oz_pano(X,-1.f,1.f,DKK,2.6f,.08f,ko);for(int s=0;s<2;s++)oz_pano(X,s?.06f:-.9f,s?.9f:-.06f,.3f,2.45f,.11f,hx(0xf0d29a),EMIT);}dk_klima(F,a+3.f,c+4.f,H-.5f,3.f,1.8f,1.4f);}
 fbk_tabela(F,66.f,3.f,DKK,14.f,2.8f,1.2f,ana,kr,"KAYABAsI ciMENTO",1.f,"FABRiKASI",.55f);for(int i=0;i<3;i++)ts_bayrak(F,77.f+i*2.f,3.f,9.f,i==1?kr:ana,i==1?ana:kr,DKK-.1f,1.8f);ts_kantar(F,97.6f,7.f,23.f);ts_kulube(F,103.6f,5.6f,ana,4.f,2,4.f);
 for(int i=0;i<4;i++)fbk_agac(F,8.f+i*13.6f,3.f,5.2f+(i%3)*.5f,i,k);fbk_agac(F,50.6f-.8f,9.8f,4.2f,1,2);for(int i=0;i<3;i++)fbk_agac(F,44.f+i*15.f,d-1.8f,3.4f,i,1);
 anit_direk(F,28.6f,14.6f,9.f,true);anit_direk(F,84.f,34.f,10.f,true);anit_direk(F,89.f,69.6f,10.f,true);if(LOD<2)sk_hidrant(Fr{F.p(61.6f,33.f),F.U,F.V},0);
 fbk_cevre(F,w,d,ko,{P2{.5f,90.f}});fbk_bitir(bi,.5f,6.6f);}
// </cimento>
// <enerji>
// ------------------------------------------------------------------ ENERJİ SANTRALİ 110 x 80 (doğal gaz çevrim) ve trafo parçaları
// güç trafosu: kazan, radyatörler, genleşme tankı, üç buşing. merkez (u,v), uzun ekseni U; s ölçek
static void fbk_guctrafo(const Fr&F,f u,f v,f y,f s,V3 c){OBJ++;Fr G=F.at(u,v);kn_b(G,-2.6f*s,2.6f*s,-1.9f*s,1.9f*s,0,y+.25f,FB_BETON,LINE,KDIK|KU);y+=.25f;kn_b(G,-1.6f*s,1.6f*s,-.8f*s,.8f*s,y+.15f,y+2.5f*s,c,PLAIN,KHEP);if(LOD==2)return;for(int z=0;z<2;z++){if(LOD)kn_b(G,-1.4f*s,1.4f*s,z?.8f*s:-1.4f*s,z?1.4f*s:-.8f*s,y+.4f,y+2.2f*s,c*.85f,PLAIN,KHEP);else for(int i=0;i<7;i++)kn_b(G,(-1.4f+i*.42f)*s,(-1.4f+i*.42f+.2f)*s,z?.8f*s:-1.4f*s,z?1.4f*s:-.8f*s,y+.4f,y+2.2f*s,c*.85f,PLAIN,KHEP);}
 sk_boru(1,G.P(-1.9f*s,.3f*s,y+3.1f*s),G.P(.4f*s,.3f*s,y+3.1f*s),.36f*s,.36f*s,9,c*1.06f,PLAIN,true);for(int i=0;i<3;i++){V3 o=G.P((-.9f+i*.9f)*s,-.35f*s,y+2.5f*s);kn_sil(o,1.25f*s,.17f*s,.10f*s,7,hx(0x8c4a35),PLAIN,true);if(!LOD)for(int j=0;j<3;j++)kn_sil(o+UP*((.2f+j*.34f)*s),.09f*s,.27f*s,.2f*s,7,hx(0xa45a42),PLAIN,true);}}
// kafes direk (yüksek gerilim): gövde + üç çapraz kol
static void fbk_pilon(const Fr&F,f u,f v,f H,V3 c){OBJ++;ts_kafes(F,u,v,1.9f*H/26,.55f*H/26,DKY,H*.62f,4,c,.11f);ts_kafes(F,u,v,.55f*H/26,.3f*H/26,H*.62f,H,3,c,.09f);if(LOD==2){kn_cb(F.P(u,v,DKY),F.P(u,v,H),.3f,c);for(int i=0;i<3;i++){f y=H*(.64f+i*.13f),L=(4.2f-(i==1?-.6f:i*.5f))*H/26;kn_b(F,u-L,u+L,v-.3f,v+.3f,y,y+.6f,c,LINE,KHEP);}return;}for(int i=0;i<3;i++){f y=H*(.64f+i*.13f),L=(4.2f-(i==1?-.6f:i*.5f))*H/26;for(int s=0;s<2;s++){f e=s?1.f:-1.f;kn_cb(F.P(u,v-.3f,y),F.P(u+e*L,v,y+.25f),.07f,c);kn_cb(F.P(u,v+.3f,y),F.P(u+e*L,v,y+.25f),.07f,c);kn_cb(F.P(u,v,y+1.3f*H/26),F.P(u+e*L,v,y+.25f),.06f,c);if(!LOD)kn_sil(F.P(u+e*L*.94f,v,y-1.2f*H/26),1.3f*H/26,.12f,.12f,6,hx(0x8c4a35),PLAIN,true);}}}
// şalt portalı: iki ayak + kiriş, asılı izolatörler (U boyunca)
static void fbk_portal(const Fr&F,f u0,f u1,f v,f H,V3 c){OBJ++;for(int s=0;s<2;s++){f u=s?u1:u0;if(LOD==2){kn_cb(F.P(u,v,0),F.P(u,v,H),.25f,c);continue;}ts_kafes(F,u,v,.7f,.3f,DKY,H,LOD?1:4,c,.08f);}kn_b(F,u0-.4f,u1+.4f,v-.28f,v+.28f,H-.5f,H,c,LINE,KHEP|KT);if(LOD==2)return;int n=(int)((u1-u0)/2.2f);for(int i=0;i<n;i++){f u=u0+(u1-u0)*(i+.5f)/n;kn_sil(F.P(u,v,H-1.7f),1.2f,.14f,.14f,6,hx(0x8c4a35),PLAIN,true);}}
// şalt donanımı: ayak üstünde kesici / ayırıcı üçlüsü
static void fbk_salt(const Fr&F,f u,f v,f ara,V3 c){if(LOD==2)return;OBJ++;for(int i=0;i<3;i++){f x=u+i*ara;kn_b(F,x-.14f,x+.14f,v-.14f,v+.14f,0,2.3f,c,LINE,KDIK);kn_sil(F.P(x,v,2.3f),1.7f,.2f,.14f,LOD?5:7,hx(0x8c4a35),PLAIN,true);if(!LOD)for(int j=0;j<3;j++)kn_sil(F.P(x,v,2.5f+j*.5f),.1f,.32f,.25f,7,hx(0xa45a42),PLAIN,true);}kn_cb(F.P(u,v,2.2f),F.P(u+2*ara,v,2.2f),.09f,c);}
// hiperbolik soğutma kulesi: ağzı açık, iç yüzü görünür
static void fbk_kule(const Fr&F,f u,f v,f r,f H,V3 c,V3 bant){OBJ++;if(LOD==2)FBK_KORU.insert(OBJ);int n=LOD==0?30:LOD==1?18:10,m=LOD==0?9:LOD==1?5:3;f yb=LOD==2?0:4.6f;auto Rr=[&](f y){f t=(y/H-.76f)/.76f;return r*.60f*sqrtf(1+t*t*1.85f);};auto P=[&](int i,f y,f d=0){f a=i*6.28318f/n;return F.P(u+cosf(a)*(Rr(y)-d),v+sinf(a)*(Rr(y)-d),y);};auto N=[&](int i){f a=i*6.28318f/n;return F.u3()*cosf(a)+F.v3()*sinf(a);};
 for(int j=0;j<m;j++){f y0=yb+(H-yb)*j/m,y1=yb+(H-yb)*(j+1)/m;V3 k=j==m-1?bant:c*(1.f-.02f*(j&1));for(int i=0;i<n;i++){size_t z=T.size();quad(P(i,y0),P(i+1,y0),P(i+1,y1),P(i,y1),N(i)+N(i+1),k,PLAIN);if(T.size()==z+2){V3 a=N(i),b=N(i+1);T[z].n[0]=a;T[z].n[1]=T[z].n[2]=b;T[z+1].n[0]=a;T[z+1].n[1]=b;T[z+1].n[2]=a;}if(j>=m-(LOD==0?3:1))quad(P(i,y0,.5f),P(i+1,y0,.5f),P(i+1,y1,.5f),P(i,y1,.5f),(N(i)+N(i+1))*-1,c*.62f,PLAIN);}}
 for(int i=0;i<n;i++){quad(P(i,H),P(i+1,H),P(i+1,H,.5f),P(i,H,.5f),UP,bant*.95f,LINE);kn_u(F.P(u,v,H*.72f),P(i,H*.72f,.5f),P(i+1,H*.72f,.5f),UP,hx(0x55545c),PLAIN);if(LOD<2){f a=(i+.5f)*6.28318f/n;V3 q=F.P(u+cosf(a)*(Rr(yb)+.9f),v+sinf(a)*(Rr(yb)+.9f),.6f);kn_cb(q,P(i,yb,.3f),.24f,c*.86f);kn_cb(q,P(i+1,yb,.3f),.24f,c*.86f);}}
 if(LOD<2){ts_bilezik(F,u,v,Rr(yb)+1.2f,Rr(yb)+1.8f,DKY,1.2f,.8f,30,FB_BETON);kn_sil(F.P(u,v,DKY),3.8f,Rr(yb)-1.6f,Rr(yb)-1.6f,18,hx(0x3c4048),PLAIN,true);}fbk_agiz(u,v,H,Rr(H)*2-1,1);OBJ++;}
static void fb_enerji(const Fr&F0,f w,f d,int k){k%=2;const Fr&F=F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 ana=k?hx(0xc06a35):hx(0x2f7f78),ko=FB_KOYU,kr=FB_KREM,pn=hx(0xdcdcd4),ck=hx(0x8b949b),sr=hx(0xe2b040);
 dk_ada(F,.3f,60.f,.3f,6.f,1.2f,OZ_CIM,GRASS);dk_ada(F,74.f,109.4f,.3f,6.f,1.2f,OZ_CIM,GRASS);dk_ada(F,.3f,2.2f,6.2f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,2.4f,44.f,26.f,d-.4f,3.f,OZ_CIM,GRASS);dk_ada(F,30.f,55.f,8.6f,22.4f,1.2f,OZ_KAL,KALDIRIM);kn_yer(F,80.f,108.6f,26.f,78.6f,DKY+.04f,hx(0xb5aa98),PAVE);if(LOD<2)kn_yer(F,46.f,78.f,38.f,78.6f,DKY+.03f,TS_BETZ,PLAIN);
 fbk_yol(F,4.f,24.2f,78.f,24.2f);dk_ok(F,64.f,14.f,1,3.f);dk_ok(F,70.6f,14.f,3,3.f);dk_ok(F,50.f,30.f,1,3.f);
 OBJ++;dk_gozU(F,8.f,12.8f,5.f,9,1,2,2.5f,false);for(int i=0;i<9;i++)if(h.sans(.75f,1,i))ts_ar(F,6.25f+i*2.5f,10.4f,3,i==7?1:0);
 fbk_kule(F,22.6f,52.f,17.f,48.f,hx(0xd9d3c7),ana);
 if(LOD<2){OBJ++;for(int i=0;i<2;i++)sk_boru(1,F.P(38.f,48.f+i*3.f,1.4f),F.P(47.2f,48.f+i*3.f,1.4f),.75f,.75f,9,i?ana:hx(0x6f97a8));}
 // ---------- türbin binası
 OBJ++;{f a=47,b=76,c=40,e=56,H=15.6f;kn_govde(F,a,b,c,e,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s==0){kn_garaj(D,3.f,5.f,6.f,ana,0);fbk_pen(D,10.f,27.f,2.f,8.4f,8,ko,h,10,.45f);}else if(s==3)kn_garaj(D,5.5f,4.6f,5.f,ana,0);fbk_pen(D,1.6f,D.l-1.6f,10.2f,11.8f,s<2?9:5,ko,h,12+s,.25f);fbk_panel(D,H-2.8f,H-.5f,ana,3.6f);});kn_duzcati(F,a,b,c,e,H-.7f,.7f,pn,ko,FB_CATI);for(int i=0;i<3;i++)fbk_fener(F,a+3.f+i*9.f,a+8.f+i*9.f,c+3.f,c+5.4f,H-.7f);if(LOD<2)for(int i=0;i<4;i++){kn_sil(F.P(a+4.f+i*7.f,c+10.f,H-.7f),1.6f,.7f,.7f,9,FB_SAC,PLAIN,false);kn_sil(F.P(a+4.f+i*7.f,c+10.f,H+.9f),.5f,1.05f,.3f,9,FB_SACK,PLAIN,true);}
  fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c),F.U,F.V*-1),0,H-2.45f,.05f),"OVA ENERJi SANTRALi",1.5f,kr,true);}
 // ---------- iki atık ısı kazanı: dilimli gövde, hava girişi, baca
 for(int i=0;i<2;i++){OBJ++;f a=48.6f+i*14.4f,b=a+9.6f;kn_b(F,a,b,56.f,59.6f,1.4f,8.f,ck,PLAIN,KL|KR|KU|KT);{V3 A=F.P(a,59.6f,1.4f);(void)A;frus(F,a+1.2f,b-1.2f,59.6f,60.f,1.f,a+1.2f,b-1.2f,59.6f,60.f,8.f,ck,PLAIN,ck,PLAIN);}
  kn_b(F,a,b,60.f,70.f,1.2f,18.4f,i?pn*.95f:pn,PLAIN,KHEP|KT,ck,LINE);if(LOD<2){for(int q=0;q<(LOD?2:4);q++)for(int s=2;s<4;s++){Face X=oz_yuz(F,a,b,60.f,70.f,s);oz_pano(X,.4f+q*(LOD?6.f:2.8f),.8f+q*(LOD?6.f:2.8f),1.2f,18.4f,.12f,ko);}for(int s=0;s<4;s++){Face X=oz_yuz(F,a,b,60.f,70.f,s);oz_pano(X,0,s<2?9.6f:10.f,12.6f,13.2f,.15f,ana);oz_pano(X,0,s<2?9.6f:10.f,17.6f,18.4f,.15f,ko);}for(int q=0;q<3;q++)sk_boru(1,F.P(a+1.8f+q*3.f,61.4f,18.4f+1.f),F.P(a+1.8f+q*3.f,68.6f,19.4f),.8f,.8f,9,FB_SAC,PLAIN,true);kn_b(F,a+.4f,a+.7f,60.4f,69.6f,18.4f,19.6f,ko,LINE,KDIK);if(!LOD){kn_korkuluk(F.P(b-.1f,60.f,18.4f),F.P(b-.1f,70.f,18.4f),1.1f,TS_SARI,2.f);fbk_mrd(F.P(b+.1f,65.f,DKY),F.u3(),18.6f,FB_CELIK,.9f);}}
  kn_b(F,a+1.4f,b-1.4f,69.9f,71.6f,6.f,14.f,ck,PLAIN,KHEP|KT);fbk_baca(F,(a+b)/2,73.6f,0,42.f,2.1f,1.75f,0,hx(0xd3cfc4),FB_KIR,kr,4,2.8f,16,1);}
 // ---------- yakıt tankları, sıvı amonyak
 for(int i=0;i<2;i++)fbk_yatik(F,50.f+i*9.f,34.f,0,6.6f,1.3f,DKY+.05f,i?kr:FB_SAC,ana);
 // ---------- şalt sahası
 for(int i=0;i<2;i++)fbk_guctrafo(F,84.6f,46.f+i*10.f,DKY,1.25f,i?hx(0x7f8d86):hx(0x86938d));if(LOD<2)kn_b(F,81.f,88.4f,50.8f,51.2f,0,5.2f,FB_BETON,LINE,KHEP);
 for(int i=0;i<3;i++)fbk_portal(F,92.f,106.f,34.f+i*16.f,10.5f,FB_CELIK*1.15f);for(int i=0;i<3;i++)fbk_salt(F,94.f,38.5f+i*8.f+(i==2?1.6f:0),2.4f,FB_CELIK);fbk_salt(F,101.4f,43.f,2.f,FB_CELIK);fbk_salt(F,101.4f,58.f,2.f,FB_CELIK);
 if(LOD<2){OBJ++;for(int i=0;i<3;i++){f u=94.4f+i*4.4f;kn_cb(F.P(u,34.f,8.8f),F.P(u,50.f,8.8f),.05f,hx(0x4a4d54));kn_cb(F.P(u,50.f,8.8f),F.P(u,66.f,8.8f),.05f,hx(0x4a4d54));if(!LOD)kn_cb(F.P(84.2f+i*.9f,45.6f,5.2f),F.P(u,50.f,8.8f),.045f,hx(0x4a4d54));}}
 fbk_pilon(F,99.f,73.6f,27.f,FB_CELIK*1.2f);
 if(LOD<2)for(int s=0;s<2;s++)oz_cit(F,80.4f,26.6f,s?80.4f:108.4f,s?78.4f:26.6f,2.2f,0,sr*.9f,LOD?14.f:9.f);
 // ---------- kumanda binası
 OBJ++;{f a=33,b=53,c=11.4f,e=21,H=8.f;kn_govde(F,a,b,c,e,0,H,kr,PLAIN,[&](KDuvar&D,int s){if(s==0)kn_giydirme(D,6.f,D.l-.8f,.35f,3.55f,2,1.5f,.12f,ko,ko,.1f,h.alt(5),0,.4f);else for(int j=0;j<2;j++)fbk_pen(D,1.f,D.l-1.f,1.2f+j*3.5f,2.9f+j*3.5f,s==1?8:4,ko,h,60+s*2+j,.35f);},0,0,15);kn_duzcati(F,a,b,c,e,H-.5f,.5f,kr,ana);kn_b(F,a+.8f,a+5.2f,c-.35f,c+3.f,0,H+2.6f,ana,PLAIN,KHEP|0);dk_ikon(dk_dz(mkFace(F.p(a+3.f,c-.35f),F.U,F.V*-1),0,H+.4f,.05f),2.6f,DKI_SIMSEK,0,sr);if(LOD<2){Face X=mkFace(F.p(a+3.f,c-.35f),F.U,F.V*-1);oz_pano(X,-1.f,1.f,DKK,2.6f,.05f,ko);for(int s=0;s<2;s++)oz_pano(X,s?.06f:-.88f,s?.88f:-.06f,.3f,2.45f,.08f,hx(0xf0d29a),EMIT);}dk_klima(F,a+9.f,c+4.f,H-.5f,3.f,1.8f,1.4f);anit_gunes(F,a+13.f,b-1.f,c+1.4f,e-1.4f,H-.5f);if(!LOD)kn_canak(F,b-1.f,e-1.f,H+1.4f);}
 fbk_tabela(F,46.f,3.2f,DKK,13.f,2.7f,1.2f,ana,kr,"OVA ENERJi",1.1f,"ELEKTRiK SANTRALi",.55f);for(int i=0;i<3;i++)ts_bayrak(F,82.f+i*2.f,3.2f,9.f,i==1?kr:ana,i==1?ana:kr,DKK-.1f,1.8f);ts_kulube(F,67.f,6.f,ana,3.8f,2,3.8f);
 for(int i=0;i<3;i++)fbk_agac(F,8.f+i*13.f,3.2f,5.2f+(i%3)*.5f,i,k);for(int i=0;i<2;i++)fbk_agac(F,92.f+i*9.f,3.2f,4.8f,i*3,2);{static const f x[]={7.f,40.f,7.f,40.4f},y[]={31.f,30.f,74.f,75.f};for(int i=0;i<4;i++)fbk_agac(F,x[i],y[i],5.2f+(i&1)*.6f,i,1);}
 anit_direk(F,58.f,22.f,9.f,true);anit_direk(F,78.6f,36.f,10.f,true);anit_direk(F,46.f,58.f,9.f,true);if(LOD<2)sk_hidrant(Fr{F.p(57.f,37.f),F.U,F.V},0);
 fbk_cevre(F,w,d,ko,{P2{.5f,60.f},P2{74.f,109.5f}});fbk_bitir(bi,.3f,4.f);}
// </enerji>
// <sut>
// ------------------------------------------------------------------ SÜT FABRİKASI 100 x 70
// Akış: süt tankeri kabul sundurması (sol) → paslanmaz tanklar → işleme holü → soğuk depo (sağ, rampalı) → soğutuculu kamyonlar.
// dev süt şişesi (tabela kulesi): cam gövde, süt, kapak, etiket
static void fbk_sise(const Fr&F,f u,f v,f y,f H,V3 kap,V3 yz){OBJ++;f r=H*.17f;V3 o=F.P(u,v,y);V3 c=hx(0xf3efe6);int n=18;if(LOD<2){kn_sil(o,H*.03f,r*.92f,r,n,c,PLAIN,false);kn_sil(o+UP*(H*.03f),H*.55f,r,r,n,c,PLAIN,false);kn_sil(o+UP*(H*.58f),H*.18f,r,r*.52f,n,c,PLAIN,false);kn_sil(o+UP*(H*.76f),H*.14f,r*.52f,r*.50f,n,hx(0xc9d8dc),PLAIN,false);kn_sil(o+UP*(H*.90f),H*.03f,r*.62f,r*.62f,n,c*.95f,PLAIN,true);kn_sil(o+UP*(H*.93f),H*.07f,r*.60f,r*.56f,n,kap,PLAIN,true);kn_sil(o+UP*(H*.18f),H*.26f,r+.05f,r+.05f,n,kap,PLAIN,false);}else{kn_sil(o,H*.6f,r,r,14,c,PLAIN,false);kn_sil(o+UP*(H*.6f),H*.3f,r,r*.5f,14,c,PLAIN,false);kn_sil(o+UP*(H*.9f),H*.1f,r*.6f,r*.6f,14,kap,PLAIN,true);}(void)yz;}
static void fb_sut(const Fr&F0,f w,f d,int k){k%=2;const Fr&F=F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 ana=k?hx(0x4f8f56):hx(0x2f74b0),ko=hx(0x3a4452),kr=hx(0xf2eee4),pn=hx(0xf1ede3),sy=hx(0x35343d),pas=hx(0xd5d9db);
 dk_ada(F,.3f,70.f,.3f,5.6f,1.2f,OZ_CIM,GRASS);dk_ada(F,.3f,2.2f,5.8f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,2.4f,97.8f,d-2.8f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,34.f,58.f,8.4f,29.f,1.4f,OZ_KAL,KALDIRIM);kn_yer(F,70.f,97.6f,18.f,34.f,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,4.f,30.f,26.f,65.f,DKY+.03f,TS_BETZ*1.04f,PLAIN);
 fbk_yol(F,4.f,21.8f,33.f,21.8f);dk_ok(F,75.f,10.f,1,3.f);dk_ok(F,87.f,10.f,3,3.f);dk_ok(F,20.f,23.4f,2,3.f);dk_yaya(F,31.f,33.8f,9.4f,19.f,false);
 OBJ++;dk_gozU(F,7.2f,12.f,4.6f,10,1,2,2.5f,false);dk_gozU(F,14.8f+.0f,19.6f,4.6f,10,0,0,2.5f);for(int i=0;i<10;i++){if(h.sans(.7f,1,i))ts_ar(F,5.85f+i*2.5f,9.6f,3,0);if(h.sans(.5f,2,i))ts_ar(F,5.85f+i*2.5f,17.2f,1,i==4?1:0);}
 // ---------- işleme holü: inek desenli cephe
 OBJ++;{f a=30,b=70,c=30,e=58,H=9.8f;kn_govde(F,a,b,c,e,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s==1){kn_garaj(D,6.f,4.f,4.4f,ana,0);kn_garaj(D,28.f,4.f,4.4f,ana,0);fbk_pen(D,2.f,D.l-2.f,5.8f,7.f,9,ko,h,10,.3f);}else if(s==2)fbk_pen(D,2.f,D.l-2.f,5.6f,7.f,7,ko,h,11,.3f);if(LOD<2){D.serit(0,.8f,ana);D.serit(H-.9f,H-.2f,ana);}else D.pano(0,D.l,H-1.f,H-.1f,-.1f,ana,LINE);
   // benekler
   if(s==0||s==2){DkD Z{D.F.P(0,-.0f,0),D.F.u3(),UP,D.F.v3()*-1};static const f L[][5]={{3.4f,6.6f,2.4f,1.3f,.3f},{9.8f,3.6f,1.9f,1.5f,-.5f},{17.2f,7.f,1.7f,1.1f,.2f},{23.6f,4.6f,2.6f,1.7f,.5f},{31.f,7.f,2.1f,1.2f,-.3f},{36.4f,3.6f,2.f,1.6f,.4f}};if(LOD<2||s==0)for(int i=0;i<6;i++){if(L[i][0]>D.l-3.f)continue;f cx=L[i][0],cy=L[i][1];if(s==2&&(cy<7.f&&cy>4.f))cy=3.2f;if(s==2&&cy>6.f)cy=3.f;int n=LOD==2?6:LOD?10:22;f o=LOD==2?.1f:.04f;auto Q=[&](int q){f t=q*6.28318f/n,m=1.f+.16f*sinf(t*3+i*1.7f)+.10f*sinf(t*2+i);return Z.P(cx+cosf(t+L[i][4])*L[i][2]*m,cy+sinf(t)*L[i][3]*m,o);};for(int q=0;q<n;q++)tri(Z.P(cx,cy,o),Q(q),Q(q+1),Z.n,sy,PLAIN);}}});
  kn_duzcati(F,a,b,c,e,H-.7f,.7f,pn,ana,FB_CATI);for(int i=0;i<3;i++)fbk_fener(F,a+3.f+i*12.6f,a+5.2f+i*12.6f,c+3.f,e-10.f,H-.7f);if(LOD<2){OBJ++;for(int i=0;i<3;i++){anit_fan(F,a+7.f+i*12.6f,c+4.f,H-.7f,4.8f,2.4f,1.8f);kn_b(F,a+7.4f+i*12.6f,a+11.4f+i*12.6f,c+10.f,c+14.f,H-.7f,H+1.f,pas,LINE,KDIK|KU);}}
  sk_boru(1,F.P(a+2.f,e-6.6f,H+.5f),F.P(b-2.f,e-6.6f,H+.5f),.35f,.35f,8,pas);sk_boru(1,F.P(a+2.f,e-5.4f,H+.4f),F.P(b-2.f,e-5.4f,H+.4f),.25f,.25f,8,ana);for(int i=0;i<2;i++)fbk_ince(F,a+13.f+i*13.f,e-3.f,H-.7f,H+3.6f,.45f,1,pas);}
 // ---------- süt tozu / yoğurt kulesi
 OBJ++;{f a=56,b=69.4f,c=46,e=57.4f,H=19.f;kn_govde(F,a,b,c,e,9.f,H,ana,PLAIN,[&](KDuvar&D,int s){for(int j=0;j<2;j++)fbk_pen(D,1.6f,D.l-1.6f,10.6f+j*3.4f,12.f+j*3.4f,4,kr,h,20+s*2+j,.4f);if(LOD<2)D.serit(H-.8f,H-.2f,kr);});kn_duzcati(F,a,b,c,e,H-.5f,.5f,ana,kr,FB_CATI);fbk_ince(F,a+4.f,c+5.f,H-.5f,H+4.f,.5f,1,pas);fbk_ince(F,a+7.f,c+5.f,H-.5f,H+4.f,.5f,1,pas);fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c),F.U,F.V*-1),0,H-2.4f,.09f),"ALAcAYIR",1.35f,kr,true);}
 // ---------- paslanmaz tanklar: çift sıra, köprü platform
 for(int i=0;i<2;i++)for(int j=0;j<3;j++){f u=20.f+i*5.6f,v=38.f+j*5.8f;fbk_tank(F,u,v,2.35f,DKY,13.6f,pas*(i?1.f:.97f),j==1?kr:ana,true,i==0&&j==0);}
 if(LOD<2){OBJ++;kn_b(F,22.2f,23.4f,35.6f,52.f,14.4f,14.55f,FB_CELIK,LINE,KHEP|KT);for(int s=0;s<2;s++)kn_korkuluk(F.P(s?23.4f:22.2f,35.6f,14.55f),F.P(s?23.4f:22.2f,52.f,14.55f),1.05f,TS_SARI,2.8f);for(int j=0;j<3;j++)sk_boru(1,F.P(25.6f,38.f+j*5.8f,1.2f),F.P(30.2f,38.f+j*5.8f,1.2f),.2f,.2f,6,pas);sk_boru(1,F.P(28.6f,37.f,1.2f),F.P(28.6f,51.f,1.2f),.22f,.22f,6,pas);sk_boru(1,F.P(28.6f,50.4f,1.2f),F.P(28.6f,50.4f,8.f),.22f,.22f,6,pas);sk_boru(1,F.P(28.6f,50.4f,7.9f),F.P(30.2f,50.4f,7.9f),.22f,.22f,6,pas);}
 // ---------- tanker kabul sundurması
 OBJ++;{f a=4.4f,b=15.6f,c=33.f,e=50.f;for(int i=0;i<3;i++)for(int j=0;j<3;j++)if(LOD<2)dk_dir(F,a+.4f+i*5.2f,c+1.f+j*7.5f,0,6.f,.14f,ko);kn_b(F,a,b,c,e,6.f,6.8f,ana,LINE,KHEP|KT,kr,LINE);if(LOD<2)for(int i=0;i<2;i++)kn_b(F,a+2.f+i*5.4f,a+3.8f+i*5.4f,c+2.f,c+10.f,6.8f,7.f,hx(0xa9c3cc),GLASS,KHEP);fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c),F.U,F.V*-1),0,6.12f,.05f),"SuT KABUL",.55f,kr,true);fbk_dorse(F,7.4f,42.4f,1,2,pas,ana);fbk_dorse(F,12.6f,40.4f,1,2,kr,ana);if(!LOD)for(int i=0;i<2;i++){kn_b(F,9.7f+i*5.2f,10.3f+i*5.2f,48.f,48.6f,DKY,1.5f,ana,LINE,KHEP);}}
 // ---------- soğuk depo: rampalar, soğutma grupları
 OBJ++;{f a=70,b=96,c=35.f,e=60,H=11.6f;kn_govde(F,a,b,c,e,0,H,ana,PLAIN,[&](KDuvar&D,int s){if(s==0)for(int i=0;i<4;i++)fbk_dok(D,3.8f+i*6.1f,i+1,ko,i!=1);else if(s==1)kn_garaj(D,10.f,4.2f,4.4f,kr,0);if(LOD<2){D.serit(0,.7f,hx(0x8f8a84));D.serit(H-3.f,H-.6f,kr);}else D.pano(0,D.l,H-3.f,H-.6f,-.1f,kr,LINE);ts_dikis(D,.8f,H-3.1f,ana*.88f,3.2f);});kn_duzcati(F,a,b,c,e,H-.6f,.6f,ana,kr,FB_CATI);fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c),F.U,F.V*-1),0,H-2.6f,.05f),"SOgUK DEPO",1.6f,ana,true);for(int i=0;i<3;i++)anit_fan(F,a+3.f+i*7.6f,c+4.f,H-.6f,5.4f,2.7f,2.f);anit_gunes(F,a+2.f,b-2.f,c+11.f,e-3.f,H-.6f);Fr G=kn_yuz(F,a,b,c,e,0);ts_sacak(G,.6f,b-a-.6f,6.1f,2.2f,ko);for(int i=0;i<4;i++)ts_dokcizgi(G,3.8f+i*6.1f,14.f);
  ts_kamyon(F,a+3.8f,c-.62f-4.25f,3);fbk_tir(F,a+16.f,c-.62f-8.25f,3);fbk_dorse(F,a+22.1f,c-.62f-6.8f,3,0,kr,ana);}
 // ---------- kazan ve baca, arıtma, soğutma
 OBJ++;{f a=31.f,b=43.f,c=58.2f,e=64.6f,H=6.2f;kn_govde(F,a,b,c,e,0,H,pn*.95f,PLAIN,[&](KDuvar&D,int s){if(s==1)kn_garaj(D,4.f,3.4f,3.8f,ana,0);else if(s>1)fbk_pen(D,1.f,D.l-1.f,3.f,4.4f,3,ko,h,40+s,.3f);if(LOD<2)D.serit(H-.9f,H-.2f,ana);},0,0,14);kn_duzcati(F,a,b,c,e,H-.4f,.4f,pn,ko,FB_CATI);fbk_baca(F,46.4f,62.f,0,26.f,1.f,.75f,0,hx(0xd8d4ca),ana,kr,4,1.7f,12,1);if(LOD<2)kn_b(F,42.8f,45.6f,61.4f,62.6f,3.6f,4.8f,FB_SACK,PLAIN,KHEP|KT);}
 fbk_sogutma(F,51.f,59.6f,2,4.4f,4.8f,4.4f,hx(0xb4bdb8));fbk_havuz(F,14.f,59.4f,5.6f,hx(0x7f9a94),.9f);
 // ---------- büro + satış mağazası
 OBJ++;{f a=36,b=56,c=13,e=26,H=7.6f;kn_govde(F,a,b,c,e,0,H,kr,PLAIN,[&](KDuvar&D,int s){if(s==0){kn_giydirme(D,.8f,11.f,.35f,3.4f,1,1.5f,.1f,ana,ana,.1f,h.alt(5),0,.8f);fbk_pen(D,12.4f,19.f,1.2f,2.8f,4,ko,h,50,.3f);fbk_pen(D,1.f,19.f,4.5f,6.f,8,ko,h,51,.3f);}else for(int j=0;j<2;j++)fbk_pen(D,1.f,D.l-1.f,1.2f+j*3.3f,2.8f+j*3.3f,s==1?8:5,ko,h,52+s*2+j,.3f);if(LOD<2)D.serit(3.75f,4.15f,ana);});kn_duzcati(F,a,b,c,e,H-.5f,.5f,kr,ana);awning(kn_yuz(F,a,b,c,e,0),.8f,11.f,.05f,1.5f,3.7f,3.1f,.2f,ana,AWN);dk_klima(F,a+12.f,c+5.f,H-.5f,3.f,1.8f,1.4f);}
 dk_ada(F,58.6f,66.6f,9.f,17.f,3.9f,OZ_CIM,GRASS);OBJ++;kn_sil(F.P(62.6f,13.f,0),.9f,2.8f,2.7f,16,FB_BETON,PLAIN,true);fbk_sise(F,62.6f,13.f,.9f,14.f,ana,kr);fbk_yazSil(F,62.6f,13.f,2.43f,4.6f,.0f,"SuT",1.7f,kr);
 fbk_tabela(F,45.f,3.f,DKK,13.f,2.7f,1.2f,ana,kr,"ALAcAYIR SuT",1.1f,"FABRiKASI",.55f);for(int i=0;i<3;i++)ts_bayrak(F,56.f+i*2.f,3.f,8.6f,i==1?kr:ana,i==1?ana:kr,DKK-.1f,1.7f);ts_kulube(F,81.f,6.f,ana,3.8f,2,3.8f);ts_kantar(F,93.f,5.f,18.f);
 for(int i=0;i<4;i++)fbk_agac(F,7.f+i*9.4f,3.f,5.f+(i%3)*.5f,i,k);for(int i=0;i<4;i++)fbk_agac(F,24.f+i*18.f,d-1.7f,3.3f,i,1);for(int i=0;i<2;i++)fbk_agac(F,60.4f+i*4.6f,15.4f-i*.6f,3.2f,i+1,2);
 anit_direk(F,32.4f,24.6f,9.f,true);anit_direk(F,69.f,22.f,9.f,true);if(LOD<2)sk_hidrant(Fr{F.p(60.f,27.f),F.U,F.V},0);
 fbk_cevre(F,w,d,ko,{P2{.5f,70.f}});fbk_bitir(bi,.45f,4.2f);}
// </sut>
// <mobilya>
// ------------------------------------------------------------------ MOBİLYA FABRİKASI 100 x 70
// Akış: tomruk ve kereste sahası (sol) → bıçkı + kurutma fırını → üç beşik çatılı üretim holü → boya / montaj → ambar (sağ) → sevkiyat; önde sergi salonu. Talaş: siklon + silo → kazan.
// tomruk istifi: ekseni V, L boyunda, piramit
static void fbk_tomruk(const Fr&F,f u,f v,int n,f L,f r,V3 c){OBJ++;f W=n*r*2;if(LOD==2){V3 A=F.P(u,v,DKY),B=F.P(u+W,v,DKY),C=F.P(u+W/2,v,DKY+W*.62f),i=F.v3()*L;kn_u(A,B,C,F.v3()*-1,hx(0xc9a273),PLAIN);kn_u(A+i,B+i,C+i,F.v3(),hx(0xc9a273),PLAIN);quad(A,C,C+i,A+i,UP,c,PLAIN);quad(B,C,C+i,B+i,UP,c,PLAIN);return;}for(int j=0;j<n;j++)for(int i=0;i<n-j;i++){if(LOD&&j>0&&j<n-1&&i>0&&i<n-j-1)continue;f x=u+r+i*2*r+j*r,y=DKY+r+j*r*1.74f,dz=((i*7+j*3)%5-2)*.12f;V3 a=F.P(x,v+dz,y),b=F.P(x,v+L+dz,y);sk_boru(1,a,b,r*.97f,r*.93f,7,c*(1.f-.07f*((i+j)%3)),PLAIN,false);for(int s=0;s<2;s++)oz_disk(mkFace(s?P2{b.x,b.z}:P2{a.x,a.z},F.U,F.V*(s?1:-1)),0,y,r*.95f,7,.005f,hx(0xd8b384)*(1.f-.05f*(i&1)),PLAIN);}}
// kereste istifi: çıtalı katlar
static void fbk_kereste(const Fr&F,f u,f v,f a,f b,int kat,V3 c){OBJ++;if(LOD){kn_b(F,u,u+a,v,v+b,DKY,DKY+kat*.62f,c,WOOD,KHEP);return;}for(int i=0;i<kat;i++){f y=DKY+i*.62f;kn_b(F,u,u+a,v,v+b,y+.12f,y+.6f,c*(1.f-.06f*(i%2)),WOOD,i==kat-1?KHEP:KDIK);for(int q=0;q<3;q++)kn_b(F,u+a*(.08f+q*.4f),u+a*(.08f+q*.4f)+.14f,v+.03f,v+b-.03f,y,y+.12f,c*.6f,LINE,KO|KA);}}
static void fb_mobilya(const Fr&F0,f w,f d,int k){k%=2;const Fr&F=F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 ana=k?hx(0x9a4a38):hx(0x3f6b4c),ko=hx(0x3b3a40),kr=FB_KREM,ah=hx(0xb98652),ak=hx(0x8a5f3c),pn=hx(0xe6dcc6),dm=k?hx(0x6f6a72):hx(0x5f6f68),tm=hx(0x8a6446);
 dk_ada(F,.3f,68.f,.3f,5.4f,1.2f,OZ_CIM,GRASS);dk_ada(F,.3f,2.2f,5.6f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,2.4f,97.8f,d-2.8f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,33.f,67.f,8.f,30.f,1.4f,OZ_KAL,KALDIRIM);kn_yer(F,74.f,97.6f,18.f,36.f,DKY+.03f,TS_BETZ,PLAIN);kn_yer(F,3.f,30.f,27.f,66.f,DKY+.03f,hx(0xa8977f),PAVE);
 fbk_yol(F,4.f,23.6f,32.f,23.6f);dk_ok(F,20.f,25.f,2,3.f);dk_ok(F,75.f,10.f,1,3.f);dk_ok(F,87.f,10.f,3,3.f);dk_yaya(F,30.f,32.8f,9.f,19.f,false);
 OBJ++;dk_gozU(F,7.f,11.8f,4.6f,10,1,2,2.5f,false);dk_gozU(F,16.f,20.8f,4.6f,10,0,0,2.5f);for(int i=0;i<10;i++){if(h.sans(.75f,1,i))ts_ar(F,5.85f+i*2.5f,9.4f,3,0);if(h.sans(.55f,2,i))ts_ar(F,5.85f+i*2.5f,18.4f,1,i==2?1:0);}
 // ---------- üretim holü: üç beşik çatı (mahya V boyunca), ahşap alınlık
 {const f a=33,b0=34,b1=60,tw=13,H=7.4f,rh=3.6f;OBJ++;kn_govde(F,a,a+3*tw,b0,b1,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s<2)for(int i=0;i<3;i++){f x=tw*(i+.5f);if((s==0&&i==1)||(s==1&&i!=1))kn_garaj(D,x-2.2f,4.4f,4.6f,ana,0);else fbk_pen(D,x-4.6f,x+4.6f,2.f,4.8f,6,ko,h,10+s*3+i,.4f);}else fbk_pen(D,2.f,D.l-2.f,3.4f,5.2f,8,ko,h,20+s,.3f);if(LOD<2){D.serit(0,.8f,hx(0x8f8a84));D.serit(H-.7f,H-.2f,ana);}});
  for(int i=0;i<3;i++){OBJ++;f x0=a+tw*i,x1=x0+tw,m=(x0+x1)/2;for(int s=0;s<2;s++){f v=s?b1:b0;kn_u(F.P(x0,v,H),F.P(x1,v,H),F.P(m,v,H+rh),F.v3()*(s?1:-1),ah,WOOD,{0,0},{tw,0},{tw/2,rh});}for(int s=0;s<2;s++){f x=s?x1:x0;V3 A=F.P(x,b0-.6f,H),B=F.P(x,b1+.6f,H),C=F.P(m,b1+.6f,H+rh+.05f),D=F.P(m,b0-.6f,H+rh+.05f);quad(A,B,C,D,UP,dm*(s?.96f:1.02f),LINE);if(LOD<2){V3 dn=UP*-.35f;for(int q=0;q<2;q++)quad(q?B:A,q?C:D,(q?C:D)+dn,(q?B:A)+dn,F.v3()*(q?1:-1),kr,LINE);auto P=[&](f t,f vv){return F.P(x+(m-x)*t,vv,H+rh*t+.10f);};for(int j=0;j<3;j++){f v=b0+3.5f+j*7.6f;quad(P(.35f,v),P(.35f,v+4.f),P(.78f,v+4.f),P(.78f,v),UP,hx(0xa9c3cc),GLASS);}if(!LOD)for(int j=0;j<=6;j++){f v=b0-.3f+(b1-b0+.5f)*j/6;auto Q=[&](f t,f vv){return F.P(x+(m-x)*t,vv,H+rh*t+.06f);};quad(Q(0,v-.05f),Q(0,v+.05f),Q(1,v+.05f),Q(1,v-.05f),UP,dm*.8f,LINE);}}}
   if(LOD<2){kn_b(F,m-.25f,m+.25f,b0-.6f,b1+.6f,H+rh-.02f,H+rh+.2f,ko,LINE,KHEP);Face X=mkFace(F.p(m,b0),F.U,F.V*-1);oz_disk(X,0,H+1.4f,.8f,12,.04f,kr);oz_disk(X,0,H+1.4f,.62f,12,.07f,TS_CAM,GLASS);if(!LOD)for(int q=0;q<2;q++)oz_pano(X,q?-.62f:-.05f,q?.62f:.05f,q?H+1.35f:H+.78f,q?H+1.45f:H+2.02f,.1f,kr);}}}
 // ---------- talaş emiş boruları, siklonlar, silo, kazan ve baca
 {OBJ++;if(LOD<2)for(int i=0;i<3;i++){f x=39.5f+i*13.f;kn_sil(F.P(x+3.2f,55.f,8.8f),4.2f,.45f,.45f,9,FB_SAC,PLAIN,false);sk_boru(1,F.P(x+3.2f,55.f,12.8f),F.P(76.f,55.f,12.8f+i*.0f),.45f,.45f,8,FB_SAC);if(i==0)continue;}else sk_boru(2,F.P(42.7f,55.f,12.8f),F.P(76.f,55.f,12.8f),.5f,.5f,4,FB_SAC);
  if(LOD<2)ts_kafes(F,78.6f,55.f,2.8f,2.8f,DKY,11.f,2,FB_CELIK,.13f);else kn_b(F,76.f,81.2f,52.4f,57.6f,0,11.f,FB_CELIK,LINE,KDIK);kn_b(F,75.6f,81.6f,52.f,58.f,11.f,11.3f,FB_CELIK,LINE,KHEP|KT);for(int i=0;i<2;i++)fbk_siklon(F,77.f+i*3.4f,55.f,11.3f,19.f,1.5f,FB_SAC);fbk_tank(F,86.4f,56.f,3.1f,DKY,17.f,ah*.95f,kr,true,true);if(LOD<2){sk_boru(1,F.P(80.4f,55.f,19.8f),F.P(86.4f,56.f,20.4f),.4f,.4f,8,FB_SAC);sk_boru(1,F.P(86.4f,56.f,17.6f),F.P(86.4f,56.f,20.5f),.4f,.4f,8,FB_SAC);}
  OBJ++;kn_govde(F,90.4f,97.f,51.f,60.f,0,6.f,hx(0xa8644f),BRICK,[&](KDuvar&D,int s){if(s==0)kn_garaj(D,1.6f,3.2f,3.8f,ana,1);else fbk_pen(D,1.f,D.l-1.f,2.6f,4.4f,3,kr,h,30+s,.5f);D.serit(5.2f,5.6f,kr);});kn_duzcati(F,90.4f,97.f,51.f,60.f,5.7f,.5f,hx(0xa8644f),kr,FB_CATI);fbk_baca(F,93.6f,63.2f,0,27.f,1.05f,.8f,0,hx(0xa8644f),kr,hx(0xa8644f),3,1.8f,12,1);if(LOD<2)kn_b(F,93.f,94.2f,60.f,62.4f,3.4f,4.6f,FB_SACK,PLAIN,KHEP|KT);}
 // ---------- ambar ve sevkiyat
 OBJ++;{f a=74.6f,b=97,c=36.6f,e=49.4f,H=9.f;kn_govde(F,a,b,c,e,0,H,ana,PLAIN,[&](KDuvar&D,int s){if(s==0)for(int i=0;i<3;i++)fbk_dok(D,4.2f+i*7.f,i+1,ak,i!=2);if(LOD<2){D.serit(0,.7f,hx(0x8f8a84));D.serit(H-2.4f,H-.5f,ah,WOOD);}else D.pano(0,D.l,H-2.4f,H-.5f,-.1f,ah,WOOD);ts_dikis(D,.8f,H-2.5f,ana*.88f,3.6f);});kn_duzcati(F,a,b,c,e,H-.6f,.6f,ana,kr,FB_CATI);fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c),F.U,F.V*-1),0,H-2.1f,.05f),"SEVKiYAT",1.25f,kr,true);anit_gunes(F,a+2.f,b-2.f,c+2.f,e-2.f,H-.6f);Fr G=kn_yuz(F,a,b,c,e,0);ts_sacak(G,.6f,b-a-.6f,6.1f,2.f,ko);for(int i=0;i<3;i++)ts_dokcizgi(G,4.2f+i*7.f,14.f);fbk_tir(F,a+4.2f,c-.62f-8.25f,3);fbk_dorse(F,a+11.2f,c-.62f-6.8f,3,3,ana,kr);}
 // ---------- kereste sahası: tomruklar, istifler, kurutma fırınları, sundurma
 for(int i=0;i<2;i++)for(int j=0;j<2;j++)fbk_tomruk(F,4.4f+i*6.f,28.8f+j*8.4f,i==j?5:4,6.8f,.52f,i?tm:tm*1.08f);
 for(int i=0;i<3;i++)for(int j=0;j<2;j++)fbk_kereste(F,18.f+i*4.f,29.f+j*4.f,3.4f,2.8f,2+h.sec(3,40+i,j),(i+j)&1?hx(0xd0a672):hx(0xc4935c));
 OBJ++;{f a=17.6f,b=30.f,c=39.4f,e=47.6f;for(int i=0;i<3;i++)for(int s=0;s<2;s++)if(LOD<2)dk_dir(F,a+.4f+i*5.8f,s?e-.4f:c+.4f,0,s?5.6f:4.8f,.16f,ak);quad(F.P(a-.4f,c-.6f,4.8f),F.P(b+.4f,c-.6f,4.8f),F.P(b+.4f,e+.5f,5.7f),F.P(a-.4f,e+.5f,5.7f),UP,dm,LINE);if(LOD<2){quad(F.P(a-.4f,c-.6f,4.7f),F.P(b+.4f,c-.6f,4.7f),F.P(b+.4f,e+.5f,5.6f),F.P(a-.4f,e+.5f,5.6f),UP*-1,ak,WOOD);kn_b(F,a-.4f,b+.4f,c-.68f,c-.55f,4.5f,4.86f,kr,LINE,KHEP);}for(int i=0;i<3;i++)fbk_kereste(F,a+.8f+i*3.9f,c+2.f,3.2f,4.6f,4+(i&1),i&1?hx(0xc4935c):hx(0xd0a672));}
 OBJ++;{f a=5.f,b=29.f,c=52.f,e=62.f,H=6.6f;kn_govde(F,a,b,c,e,0,H,pn*.96f,PLAIN,[&](KDuvar&D,int s){if(s==0)for(int i=0;i<4;i++)kn_garaj(D,1.2f+i*5.8f,4.2f,4.4f,i==1?ak:ana,0);if(LOD<2)D.serit(H-1.f,H-.3f,ah,WOOD);});kn_duzcati(F,a,b,c,e,H-.5f,.5f,pn,ko,FB_CATI);for(int i=0;i<4;i++)fbk_ince(F,a+3.2f+i*5.8f,c+6.6f,H-.5f,H+2.4f,.42f,1,FB_SAC);if(LOD<2)fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c),F.U,F.V*-1),0,H-1.f,.05f),"KURUTMA",.65f,kr);}
 // ---------- sergi salonu: lamine ahşap taşıyıcılı cam cephe, geniş saçak
 OBJ++;{f a=37,b=65,c=12.4f,e=27,H=7.4f;kn_govde(F,a,b,c,e,0,H,kr,PLAIN,[&](KDuvar&D,int s){if(s==0){D.del(1.f,D.l-1.f,.35f,H-.9f);D.pano(1.f,D.l-1.f,.35f,H-.9f,LOD==2?-.1f:.25f,LOD==2?hx(0xb9a57f):hx(0xe3bb7d),LOD==2?GLASS:EMIT);if(LOD<2){int n=9;for(int i=0;i<=n;i++){f x=1.f+(D.l-2.f)*i/n;D.pano(clampf(x-.07f,1.f,D.l-1.14f),clampf(x+.07f,1.14f,D.l-1.f),.35f,H-.9f,.12f,ko,LINE);}D.pano(1.f,D.l-1.f,3.5f,3.7f,.1f,ko,LINE);static const V3 M[]={hx(0xb0593f),hx(0x3f7680),hx(0xc99a44),hx(0x6d8a5a),hx(0x8a5f3c)};if(!LOD)for(int i=0;i<8;i++){f x=2.f+i*3.1f;D.pano(x,x+1.9f,.5f,1.05f,.2f,M[i%5],EMIT);D.pano(x,x+1.9f,1.05f,1.55f,.22f,M[i%5]*.8f,EMIT);D.pano(x+.2f,x+1.7f,3.8f,4.6f+(i%3)*.3f,.2f,M[(i+2)%5],EMIT);}}}else for(int j=0;j<2;j++)fbk_pen(D,1.2f,D.l-1.2f,1.2f+j*3.2f,2.8f+j*3.2f,s==1?9:5,ko,h,60+s*2+j,.3f);},0,0,15);
  kn_b(F,a-1.2f,b+1.2f,c-2.8f,e+.4f,H,H+.55f,ah,WOOD,KHEP|KT,FB_CATI,FLAT);if(LOD<2){for(int i=0;i<6;i++){f x=a+.6f+i*(b-a-1.2f)/5;V3 o=F.P(x,c-2.3f,DKK);kn_cb(o,F.P(x,c-2.3f,H),.17f,ak,WOOD);kn_cb(F.P(x,c-2.3f,H-2.2f),F.P(x,c-.1f,H-.1f),.12f,ak,WOOD);}Face X=mkFace(F.p((a+b)/2,c),F.U,F.V*-1);oz_pano(X,-1.4f,1.4f,DKK,2.8f,.1f,ana);for(int s=0;s<2;s++)oz_pano(X,s?.07f:-1.26f,s?1.26f:-.07f,.3f,2.65f,.13f,hx(0xf6dba6),EMIT);}
  kn_b(F,a+4.f,b-4.f,c-2.5f,c-2.2f,H+.55f,H+2.7f,ana,LINE,KHEP);fbk_yaz(dk_dz(mkFace(F.p((a+b)/2,c-2.5f),F.U,F.V*-1),0,H+.95f,.03f),"cINARALTI",1.3f,kr,true);dk_klima(F,a+6.f,e-5.f,H+.55f,3.f,1.8f,1.4f);dk_klima(F,a+18.f,e-5.f,H+.55f,3.f,1.8f,1.4f);}
 fbk_tabela(F,20.f,2.9f,DKK,13.f,2.7f,1.2f,ana,kr,"cINARALTI",1.15f,"MOBiLYA FABRiKASI",.55f);for(int i=0;i<3;i++)ts_bayrak(F,60.f+i*2.f,2.9f,8.6f,i==1?kr:ana,i==1?ana:kr,DKK-.1f,1.7f);ts_kulube(F,81.f,6.f,ana,3.8f,2,3.8f);
 fbk_agac(F,6.f,3.f,5.f,0,k);for(int i=0;i<3;i++)fbk_agac(F,32.f+i*10.f,3.f,5.6f+(i&1)*.6f,i+1,k);for(int i=0;i<4;i++)fbk_agac(F,12.f+i*20.f,d-1.7f,3.3f,i,1);for(int i=0;i<2;i++)fbk_agac(F,34.8f+i*32.f-(i?1.4f:0),28.f,4.4f,i+1,2);
 anit_direk(F,31.f,26.f,9.f,true);anit_direk(F,70.f,24.f,9.f,true);anit_direk(F,31.4f,50.f,9.f,true);if(LOD<2){sk_hidrant(Fr{F.p(68.f,31.f),F.U,F.V},0);}
 fbk_cevre(F,w,d,ko,{P2{.5f,68.f}});fbk_bitir(bi,.4f,4.f);}
// </mobilya>
// <geri>
// ------------------------------------------------------------------ GERİ DÖNÜŞÜM TESİSİ 90 x 70
// Akış: kantar → boşaltma (açık cepheli hol) → bantla ayırma holü → ayrılmış malzeme bölmeleri (sol) → presli balyalar (sağ) → sevkiyat. Hurda vinci, biyogaz kubbesi, küçük kazan bacası.
// üç oklu dönüşüm simgesi (D düzleminde, yarıçap r)
static void fbk_dongu(const DkD&D,f r,f on,V3 c){for(int i=0;i<3;i++){f a=1.5708f+i*2.0944f;auto P=[&](f x,f y){f cs=cosf(a),sn=sinf(a);return P2{(x*cs-y*sn)*r,(x*sn+y*cs)*r};};dk_cok(D,{P(.44f,-.58f),P(.72f,-.58f),P(.72f,.12f),P(.44f,.12f)},on,c);dk_cok(D,{P(.24f,.12f),P(.92f,.12f),P(.58f,.62f)},on,c);}}
static void fbk_balya(const Fr&F,f u,f v,int nu,int nk,V3 c,V3 c2,int t){OBJ++;if(LOD){kn_b(F,u,u+nu*1.5f,v,v+1.2f,DKY,DKY+nk*1.1f,mix(c,c2,.4f),PLAIN,KHEP);return;}for(int j=0;j<nk;j++)for(int i=0;i<nu-(j==nk-1?1:0);i++){f x=u+i*1.5f+h2(i,j,t)*.08f,y=DKY+j*1.1f,z=v+h2(i,j,t+4)*.1f;V3 q=mix(c,c2,h2(i,j,t+7));kn_b(F,x,x+1.42f,z,z+1.15f,y,y+1.06f,q,PLAIN,KHEP);for(int b=0;b<2;b++)for(int s=0;s<2;s++)oz_pano(mkFace(F.p(x,s?z+1.15f:z),F.U,F.V*(s?1:-1)),.35f+b*.66f,.41f+b*.66f,y,y+1.06f,.02f,q*.55f);}}
static void fb_geridonusum(const Fr&F0,f w,f d,int k){k%=2;const Fr&F=F0;const size_t bi=T.size();OBJ++;KH h=kn_tohum();ts_zemin(F,w,d);
 V3 ana=k?hx(0x2f7a8a):hx(0x4a8a46),ko=hx(0x3a3f42),kr=FB_KREM,pn=hx(0xdfe0d6),sr=hx(0xe2ae3a);
 dk_ada(F,.3f,58.f,.3f,5.4f,1.2f,OZ_CIM,GRASS);dk_ada(F,.3f,2.2f,5.6f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,2.4f,87.8f,d-2.6f,d-.3f,.5f,OZ_CIM,GRASS);dk_ada(F,30.f,52.f,8.f,20.4f,1.4f,OZ_KAL,KALDIRIM);kn_yer(F,3.f,88.4f,31.f,67.f,DKY+.03f,TS_BETZ*1.03f,PLAIN);
 fbk_yol(F,4.f,25.6f,86.f,25.6f);dk_ok(F,40.f,23.8f,2,3.f);dk_ok(F,56.f,27.4f,0,3.f);dk_ok(F,65.f,12.f,1,3.f);dk_ok(F,75.6f,12.f,3,3.f);
 OBJ++;dk_gozU(F,7.f,11.8f,4.6f,9,1,3,2.5f,false);for(int i=0;i<9;i++)if(h.sans(.75f,1,i))ts_ar(F,5.85f+i*2.5f,9.4f,3,i==6?1:0);
 // ---------- ayırma holü: solda kapalı, sağda açık boşaltma ağzı
 OBJ++;{f a=28,b=66,c=36,e=58,H=11.2f;kn_govde(F,a,b,c,e,0,H,pn,PLAIN,[&](KDuvar&D,int s){if(s==0)D.ark=false;if(s==0)for(int i=0;i<2;i++)ts_hangar(D,23.f+i*7.2f,6.2f,7.f,ana,true);if(s==1)kn_garaj(D,6.f,4.2f,4.8f,ana,0);if(s!=0)fbk_pen(D,2.f,D.l-2.f,5.8f,7.f,8,ko,h,10+s,.3f);else fbk_pen(D,2.f,20.f,5.4f,6.8f,6,ko,h,9,.4f);fbk_panel(D,H-3.f,H-.4f,ana,3.8f);});kn_duzcati(F,a,b,c,e,H-.7f,.7f,pn,ko,FB_CATI);if(!LOD){OBJ++;oz_yer(F,a+22.6f,a+37.f,c+.4f,c+8.f,DKY+.06f,hx(0x8f8a84),PLAIN);kn_b(F,a+22.4f,a+37.2f,c+8.f,c+8.3f,0,7.4f,hx(0x8d8a80),PLAIN,KO);for(int s=0;s<2;s++)kn_b(F,s?a+37.2f:a+22.1f,s?a+37.5f:a+22.4f,c+.4f,c+8.f,0,7.4f,hx(0x7d7a72),PLAIN,KL|KR);kn_b(F,a+22.4f,a+37.2f,c+.4f,c+8.f,7.3f,7.4f,hx(0x5d5a56),PLAIN,KT);fbk_yigin(F,a+23.4f,a+36.4f,c+3.6f,c+7.9f,2.6f,hx(0x8f9a86),hx(0xc0a07a),21,.6f,DKY+.08f);}
  fbk_yaz(dk_dz(mkFace(F.p(a+12.5f,c),F.U,F.V*-1),0,H-2.5f,.05f),"DoNGu",1.8f,kr,true);{DkD D=dk_dz(mkFace(F.p(a+3.6f,c),F.U,F.V*-1),0,H-1.7f,.05f);if(LOD<2)fbk_dongu(D,1.35f,0,kr);}
  for(int i=0;i<2;i++)anit_gunes(F,a+3.f+i*17.f,a+17.f+i*17.f,c+3.f,c+12.f,H-.7f);for(int i=0;i<3;i++)fbk_fener(F,a+4.f+i*11.6f,a+11.f+i*11.6f,c+14.6f,c+16.8f,H-.7f);if(LOD<2)anit_fan(F,a+30.f,c+18.4f,H-.7f,4.8f,2.4f,1.7f);fbk_filtre(F,a+8.f,e+.2f,7.f,4.6f,DKY,9.6f,hx(0xb9c0bb));fbk_ince(F,a+18.f,e+2.6f,0,15.f,.55f,2);if(LOD<2)sk_boru(1,F.P(a+15.f,e+2.6f,8.f),F.P(a+18.f,e+2.6f,8.f),.45f,.45f,8,FB_SAC);}
 // ---------- ayrılmış malzeme bölmeleri: beton ayraçlar, üstleri örtülü, renk renk yığın
 {static const V3 C[][2]={{hx(0x5f9a72),hx(0x3f7a56)},{hx(0xd9c6a0),hx(0xb99a6a)},{hx(0x5f8fc0),hx(0xe0e2e0)},{hx(0xa9afb4),hx(0x7d848a)}};static const char*A[]={"CAM","KAgIT","PLASTiK","METAL"};for(int i=0;i<5;i++)kn_b(F,3.4f,17.f,32.f+i*8.f,32.5f+i*8.f,0,4.f,FB_BETON,LINE,KHEP);OBJ++;kn_b(F,3.f,3.38f,31.9f,64.6f,0,5.6f,FB_BETON*.96f,LINE,KHEP);for(int i=0;i<4;i++){fbk_yigin(F,3.8f,15.6f,32.8f+i*8.f,39.8f+i*8.f,3.4f,C[i][0],C[i][1],30+i,.6f,DKY+.05f);if(LOD<2){OBJ++;kn_b(F,16.4f,16.9f,32.1f+i*8.f,40.05f+i*8.f,4.f,5.1f,ana,LINE,KHEP|KT);fbk_yaz(dk_dz(mkFace(F.p(16.9f,36.2f+i*8.f),F.V,F.U),0,4.22f,.03f),A[i],.62f,kr);}}}
 ts_bant(F.P(21.f,46.f,2.2f),F.P(28.4f,46.f,7.f),1.7f,1.8f,pn,ana,1,DKY);if(LOD<2)frus(F,19.f,21.6f,44.8f,47.2f,DKY,18.6f,22.f,44.4f,47.6f,2.8f,FB_CELIK,PLAIN,ko,PLAIN);
 // ---------- balyalar (sağ)
 {static const V3 C[][2]={{hx(0xc9a877),hx(0xb08a58)},{hx(0x7fa7c9),hx(0xd9dcd8)},{hx(0xb9bdc0),hx(0x8f959b)},{hx(0xc9b98f),hx(0xa98a62)}};for(int i=0;i<4;i++)fbk_balya(F,70.6f,33.6f+i*2.7f,5,3-(i&1),C[i][0],C[i][1],50+i);for(int i=0;i<2;i++)fbk_balya(F,80.4f,33.8f+i*2.9f,4,2+i,C[(i+1)%4][0],C[(i+1)%4][1],60+i);}
 // ---------- hurda yığını ve kepçeli vinç
 fbk_yigin(F,70.f,87.f,47.f,56.4f,3.6f,hx(0x9a6a4c),hx(0x6f757b),41,.9f,DKY+.05f);{OBJ++;f u=75.f,v=45.8f;kn_b(F,u-1.7f,u+1.7f,v-1.5f,v+1.5f,DKY,1.1f,hx(0x2b2a30),PLAIN,KHEP);if(LOD<2){kn_b(F,u-1.4f,u+1.6f,v-1.2f,v+1.2f,1.2f,2.8f,sr,PLAIN,KHEP|KT);kn_b(F,u-1.3f,u+.1f,v+.1f,v+1.1f,2.8f,4.3f,ko,PLAIN,KHEP,sr,LINE);kn_cb(F.P(u+.8f,v,2.6f),F.P(u+4.f,v+2.4f,8.2f),.26f,sr);kn_cb(F.P(u+4.f,v+2.4f,8.2f),F.P(u+7.6f,v+5.f,6.8f),.2f,sr);kn_cb(F.P(u+1.8f,v+.6f,2.9f),F.P(u+3.f,v+1.6f,6.f),.12f,FB_SAC);kn_cb(F.P(u+7.6f,v+5.f,6.8f),F.P(u+7.6f,v+5.f,5.4f),.09f,ko);for(int i=0;i<4;i++){f a=i*1.57f+.4f;kn_cb(F.P(u+7.6f,v+5.f,5.5f),F.P(u+7.6f+cosf(a)*.9f,v+5.f+sinf(a)*.9f,4.8f),.12f,ko);kn_cb(F.P(u+7.6f+cosf(a)*.9f,v+5.f+sinf(a)*.9f,4.8f),F.P(u+7.6f+cosf(a)*.35f,v+5.f+sinf(a)*.35f,3.9f),.1f,ko);}}else kn_cb(F.P(u,v,1.f),F.P(u+5.f,v+3.f,8.f),.3f,sr);}
 // ---------- biyogaz kubbesi ve kazan
 {OBJ++;f u=78.f,v=62.f,r=4.9f;V3 o=F.P(u,v,0);kn_sil(o,3.2f,r,r,18,FB_BETON,PLAIN,false);kn_sil(o+UP*3.2f,1.9f,r+.12f,r*.80f,18,ana,PLAIN,false);kn_sil(o+UP*5.1f,1.2f,r*.80f,r*.42f,18,ana*1.04f,PLAIN,false);kn_sil(o+UP*6.3f,.35f,r*.42f,.1f,18,ana*1.06f,PLAIN,true);OBJ++;kn_govde(F,66.8f,71.8f,59.6f,65.4f,0,4.2f,pn,PLAIN,[&](KDuvar&D,int s){if(s==0)kn_garaj(D,1.2f,2.6f,3.f,ana,0);if(LOD<2)D.serit(3.4f,3.9f,ana);});kn_duzcati(F,66.8f,71.8f,59.6f,65.4f,3.9f,.3f,pn,ko,FB_CATI);fbk_baca(F,70.f,63.6f,3.8f,21.f,.62f,.5f,0,FB_SAC,ana,kr,3,1.5f,11,0);if(LOD<2)sk_boru(1,F.P(71.6f,61.6f,2.2f),F.P(73.4f,61.6f,2.2f),.25f,.25f,6,sr);}
 // ---------- büro + bilgilendirme, giriş
 OBJ++;{f a=32,b=50,c=10.4f,e=18.6f,H=7.2f;kn_govde(F,a,b,c,e,0,H,kr,PLAIN,[&](KDuvar&D,int s){if(s==0){kn_giydirme(D,.8f,8.f,.35f,3.2f,2,1.5f,.1f,ko,ko,.1f,h.alt(5),0,.5f);for(int j=0;j<2;j++)fbk_pen(D,9.4f,17.2f,1.2f+j*3.2f,2.8f+j*3.2f,5,ko,h,60+j,.3f);}else for(int j=0;j<2;j++)fbk_pen(D,1.f,D.l-1.f,1.2f+j*3.2f,2.8f+j*3.2f,s==1?7:3,ko,h,62+s*2+j,.3f);if(LOD<2&&s)D.serit(3.3f,3.7f,ana);});kn_duzcati(F,a,b,c,e,H-.5f,.5f,kr,ana);if(LOD<2)kn_yer(F,a+.8f,b-.8f,c+.8f,e-.8f,H-.46f,OZ_CIM,GRASS);else kn_yer(F,a,b,c,e,H+.05f,OZ_CIM,GRASS);dk_klima(F,a+12.f,c+3.f,H-.5f,2.6f,1.6f,1.4f);}
 {static const V3 B[]={hx(0x3f8a56),hx(0x3f6ea6),hx(0xe2b040),hx(0x9a9ea2)};if(LOD<2)for(int i=0;i<4;i++){OBJ++;f u=53.6f,v=9.f+i*2.4f;kn_b(F,u,u+1.5f,v,v+1.8f,DKY,1.6f,B[i],PLAIN,KHEP);kn_b(F,u-.05f,u+1.55f,v-.05f,v+1.85f,1.6f,1.85f,B[i]*.75f,LINE,KHEP);if(!LOD)oz_disk(mkFace(F.p(u+1.5f,v+.9f),F.V,F.U),0,1.05f,.34f,10,.03f,ko);}}
 ts_kantar(F,61.6f,8.f,22.f);ts_kulube(F,70.4f,6.f,ana,4.f,2,4.f);fbk_tabela(F,18.f,2.9f,DKK,14.f,2.7f,1.2f,ana,kr,"DoNGu",1.15f,"GERi DoNusuM TESiSi",.55f);for(int i=0;i<3;i++)ts_bayrak(F,50.f+i*2.f,2.9f,8.6f,i==1?kr:ana,i==1?ana:kr,DKK-.1f,1.7f);
 // ezilmiş araç istifi, bekleyen toplama kamyonları, cam kumbaraları
 {static const V3 K[]={hx(0x9a4a3c),hx(0x5f7f94),hx(0xb9b2a2),hx(0x7a8a5c),hx(0xc09a4a)};for(int i=0;i<2;i++)for(int j=0;j<3;j++){OBJ++;f u=81.6f+i*4.7f,v=43.6f,y=DKY+.05f+j*.95f;if(LOD==2){if(!j)kn_b(F,u-2.f,u+2.f,v-.8f,v+.8f,DKY,2.8f,K[i],PLAIN,KHEP);continue;}V3 c=K[(i*2+j)%5];frus(F,u-2.1f+.1f*(j&1),u+2.05f,v-.86f,v+.84f,y,u-1.95f,u+1.9f+.1f*(j&1),v-.8f,v+.8f,y+.55f,c,PLAIN,c*1.08f,PLAIN);frus(F,u-1.2f,u+.9f,v-.74f,v+.74f,y+.55f,u-1.f,u+.7f,v-.62f,v+.62f,y+.9f,hx(0x3f4650),PLAIN,c*.9f,PLAIN);}
  for(int i=0;i<=3;i++)dk_cizgi(F,6.f+i*3.6f,14.6f,6.f+i*3.6f,22.8f,TS_SARI);for(int i=0;i<3;i++)if(i!=1)ts_kamyon(F,7.8f+i*3.6f,18.8f,3);
  for(int i=0;i<3;i++){OBJ++;f u=21.f+i*2.4f,v=20.4f;static const V3 Q[]={hx(0x3f8a56),hx(0xe6e2d6),hx(0x8a5a3a)};kn_sil(F.P(u,v,DKY),1.3f,.8f,.9f,LOD==2?8:12,Q[i],PLAIN,false);kn_sil(F.P(u,v,DKY+1.3f),.6f,.9f,.35f,LOD==2?8:12,Q[i]*1.06f,PLAIN,true);if(!LOD)for(int z=0;z<2;z++)oz_disk(mkFace(F.p(u,v+(z?.8f:-.8f)),F.U,F.V*(z?1:-1)),0,1.05f,.2f,8,.12f,ko);}}
 fbk_damper(F,56.f,30.2f,3);ts_kamyon(F,82.4f,29.6f,2);fbk_dorse(F,24.6f,58.f,1,1,hx(0x4f8068),ana);
 for(int i=0;i<2;i++)fbk_agac(F,5.6f+i*22.6f,2.9f,5.f,i,k);for(int i=0;i<2;i++)fbk_agac(F,35.f+i*8.f,2.9f,5.4f,i+1,k);for(int i=0;i<4;i++)fbk_agac(F,12.f+i*18.f,d-1.7f,3.3f,i,1);
 anit_direk(F,28.4f,22.f,9.f,true);anit_direk(F,68.4f,31.6f,9.f,true);if(LOD<2)sk_hidrant(Fr{F.p(52.6f,21.4f),F.U,F.V},0);
 fbk_cevre(F,w,d,ko,{P2{.5f,58.f}});fbk_bitir(bi,.35f,4.f);}
// ------------------------------------------------------------------ BÖLGE PARÇALARI
// sanayi bölgesi giriş takı 24 x 8: yol V boyunca altından geçer (u 4..20 taşıt yolu, serbest yükseklik 5,8 m)
static void fb_kapi(const Fr&F,f w,f d,int k){k%=2;const size_t bi=T.size();OBJ++;V3 ana=k?hx(0xb4512f):hx(0x2f5f7c),ko=FB_KOYU,kr=FB_KREM,sr=hx(0xe2ae3a);ts_zemin(F,w,d);f m=w/2;for(int s=0;s<2;s++)dk_ada(F,s?w-3.9f:.12f,s?w-.12f:3.9f,.12f,d-.12f,.4f,OZ_KAL,KALDIRIM);dk_cizgi(F,m-.12f,.2f,m-.12f,d-.2f,DK_CZG);dk_cizgi(F,m+.12f,.2f,m+.12f,d-.2f,DK_CZG);for(int s=0;s<2;s++)dk_cizgi(F,s?w-4.2f:4.2f,.2f,s?w-4.2f:4.2f,d-.2f,DK_CZG);
 // ayaklar: tuğla kaide, çelik kafes gövde, üstte dişli çark
 for(int s=0;s<2;s++){OBJ++;f a=s?w-3.3f:.7f,b=a+2.6f;kn_b(F,a-.2f,b+.2f,2.4f,5.6f,0,1.5f,hx(0xa35c49),BRICK,KHEP,TS_TAS,LINE);kn_b(F,a,b,2.6f,5.4f,1.5f,9.6f,ana,PLAIN,KHEP,ko,LINE);if(LOD<2){for(int z=0;z<2;z++){Face X=mkFace(F.p((a+b)/2,z?5.4f:2.6f),F.U,F.V*(z?1:-1));oz_pano(X,-.95f,.95f,1.9f,5.6f,.03f,ana*.8f);if(!LOD)for(int q=0;q<6;q++)oz_pano(X,-.8f,.8f,2.15f+q*.56f,2.4f+q*.56f,.05f,q&1?sr:kr);}dk_agacsaksi(F,s?a-.75f:b+.55f,1.5f,TS_KOMUR);}}
 // kiriş: iki yüzlü levha, altında çelik makas
 OBJ++;kn_b(F,3.3f,w-3.3f,3.3f,4.7f,6.8f,9.f,ko,LINE,KHEP|KT);kn_b(F,2.9f,w-2.9f,3.15f,4.85f,9.f,9.25f,sr,LINE,KHEP|KT);if(LOD<2){for(int z=0;z<2;z++){f v=z?4.5f:3.5f;kn_cb(F.P(3.3f,v,5.95f),F.P(w-3.3f,v,5.95f),.09f,ana);if(!LOD)for(int i=0;i<10;i++){f x0=3.3f+(w-6.6f)*i/10,x1=3.3f+(w-6.6f)*(i+1)/10;kn_cb(F.P(x0,v,i&1?6.8f:5.95f),F.P(x1,v,i&1?5.95f:6.8f),.05f,ana);}}}
 for(int z=0;z<2;z++){Face X=mkFace(F.p(m,z?4.7f:3.3f),F.U,F.V*(z?1:-1));fbk_yaz(dk_dz(X,0,7.3f,.03f),"SANAYi BoLGESi",1.25f,kr,true);}
 {OBJ++;for(int z=0;z<2;z++){Face X=mkFace(F.p(m,z?4.35f:3.65f),F.U,F.V*(z?1:-1));int n=LOD==0?20:LOD?10:8;oz_disk(X,0,10.5f,1.25f,n,0,sr);if(LOD<2){DkD D=dk_dz(X,0,10.5f,0);int t=LOD?0:10;for(int i=0;i<t;i++){f a=i*.6283f;auto P=[&](f R1,f b){return P2{cosf(a+b)*R1,sinf(a+b)*R1};};dk_cok(D,{P(1.2f,-.15f),P(1.58f,-.11f),P(1.58f,.11f),P(1.2f,.15f)},0,sr);}oz_disk(X,0,10.5f,.62f,12,.03f,ko);oz_disk(X,0,10.5f,.3f,8,.06f,kr);}}kn_b(F,m-.9f,m+.9f,3.66f,4.34f,9.25f,9.8f,sr,LINE,KHEP);}
 if(LOD<2)for(int i=0;i<4;i++){f u=6.f+i*4.f;kn_b(F,u-.35f,u+.35f,3.f,3.3f,9.3f,9.55f,hx(0xf4dfa6),LAMBA,KHEP);}
 fbk_bitir(bi,.05f,.4f);}
// küçük trafo 10 x 8: çitli beton alan, güç trafosu, köşk, tehlike levhası
static void fb_trafo(const Fr&F,f w,f d,int k){k%=2;const size_t bi=T.size();OBJ++;V3 ana=k?hx(0x8a9a5a):hx(0x6f8a7c),kr=FB_KREM,sr=hx(0xe2ae3a);ts_zemin(F,w,d,OZ_KAL,KALDIRIM);kn_yer(F,.9f,w-.9f,.9f,d-.9f,DKY+.04f,hx(0xb5aa98),PAVE);fbk_guctrafo(F,3.7f,4.9f,DKY,.95f,hx(0x86938d));
 OBJ++;kn_govde(F,6.9f,9.f,2.6f,6.8f,0,2.9f,kr,PLAIN,[&](KDuvar&D,int s){if(s==2){D.pano(.4f,1.9f,.2f,2.3f,-.04f,ana,LINE);D.pano(2.2f,3.7f,.2f,2.3f,-.04f,ana,LINE);if(!LOD)for(int q=0;q<2;q++)for(int j=0;j<3;j++)D.pano(.6f+q*1.8f,1.7f+q*1.8f,.5f+j*.22f,.6f+j*.22f,-.07f,ana*.7f,LINE);}if(LOD<2)D.serit(2.4f,2.7f,ana);});kn_b(F,6.7f,9.2f,2.4f,7.f,2.9f,3.1f,ana,LINE,KHEP|KT);
 {OBJ++;for(int i=0;i<3;i++)if(LOD<2)kn_cb(F.P(2.845f+i*.855f,4.57f,3.95f),F.P(5.6f+i*.4f,6.9f,6.6f),.035f,FB_KOYU);oz_sil(F,6.f,7.f,0,7.6f,.16f,.11f,8,hx(0x8a6a4c),WOOD,true);if(LOD<2){kn_b(F,4.9f,7.1f,6.92f,7.08f,6.7f,6.9f,hx(0x6b4a34),WOOD,KHEP|KT);for(int i=0;i<3;i++)kn_sil(F.P(5.1f+i*.9f,7.f,6.9f),.32f,.09f,.06f,6,hx(0x8c4a35),PLAIN,true);}}
 if(LOD<2){OBJ++;f h=2.2f;for(int s=0;s<4;s++){f a0=.5f,a1=w-.5f,b0=.5f,b1=d-.5f;if(s==0)oz_cit(F,a0,b0,a1,b0,h,1,FB_KOYU,3.f);else if(s==1)oz_cit(F,a0,b1,a1,b1,h,1,FB_KOYU,3.f);else oz_cit(F,s==2?a0:a1,b0,s==2?a0:a1,b1,h,1,FB_KOYU,3.f);}Face X=mkFace(F.p(3.f,.42f),F.U,F.V*-1);oz_pano(X,-.7f,.7f,.75f,2.05f,.03f,sr);dk_ikon(dk_dz(X,0,1.48f,.06f),.8f,DKI_SIMSEK,0,FB_KOYU);if(!LOD)fbk_yaz(dk_dz(X,0,.83f,.06f),"TEHLiKE",.17f,FB_KOYU);}
 fbk_bitir(bi,.03f,.5f);}
// bölge su kulesi 12 x 12: boru gövdeli küresel depo, 31 m
static void fb_su_kulesi(const Fr&F,f w,f d,int k){k%=2;const size_t bi=T.size();OBJ++;V3 ana=k?hx(0xb4512f):hx(0x2f7f9a),kr=hx(0xeae6da),sr=TS_SARI;ts_zemin(F,w,d,OZ_CIM,GRASS);f u=w/2,v=d/2;V3 o=F.P(u,v,0);kn_yer(F,u-1.f,u+1.f,.3f,v-2.f,DKY+.04f,OZ_KAL,KALDIRIM);kn_sil(o,.5f,3.2f,3.f,16,FB_BETON,PLAIN,true);
 OBJ++;int n=LOD==0?22:LOD==1?21:20;kn_sil(o+UP*.5f,3.2f,2.5f,1.35f,n,kr,PLAIN,false);kn_sil(o+UP*3.7f,15.4f,1.35f,1.35f,n,kr,PLAIN,false);static const f R1[]={1.35f,2.9f,4.6f,5.4f,5.5f,5.1f,4.1f,2.4f,.5f},Y[]={19.1f,20.6f,22.2f,24.f,25.8f,27.4f,28.9f,29.9f,30.3f};OBJ++;for(int i=0;i<8;i++){if(LOD==2&&(i&1))continue;int j=LOD==2?i+2:i+1;kn_sil(o+UP*Y[i],Y[j]-Y[i],R1[i],R1[j],n,i==3||(LOD==2&&i==2)?ana:kr*(i<3?.97f:1.f),PLAIN,j==8);}
 if(LOD<2){fbk_sahanlik(F,u,v,1.3f,1.1f,18.4f,FB_CELIK,sr,10);kn_sil(o+UP*30.3f,.5f,.6f,.6f,8,FB_CELIK,PLAIN,true);for(int i=0;i<10&&!LOD;i++){f a=i*.6283f,b=a+.6283f;V3 A=F.P(u+cosf(a)*1.9f,v+sinf(a)*1.9f,30.f),B=F.P(u+cosf(b)*1.9f,v+sinf(b)*1.9f,30.f);kn_cb(A,A+UP*1.1f,.035f,sr);kn_cb(A+UP*1.1f,B+UP*1.1f,.035f,sr);}kn_cb(o+UP*30.6f,o+UP*32.f,.05f,IRON);kn_sil(o+UP*32.f,.3f,.13f,.13f,6,hx(0xe0453a),EMIT,true);
  Face X=mkFace(F.p(u,v-2.1f),F.U,F.V*-1);oz_pano(X,-.5f,.5f,.5f,2.5f,.12f,ana);for(int i=0;i<3;i++)fbk_mrd(F.P(u+1.36f,v,3.8f+i*4.9f),F.u3(),4.9f,FB_CELIK,.8f);}
 fbk_yazSil(F,u,v,5.42f,24.25f,0,"SANAYi BoLGESi",1.05f,hx(0xf4f0e4));fbk_yazSil(F,u,v,5.42f,24.25f,3.14159f,"SANAYi BoLGESi",1.05f,hx(0xf4f0e4));
 if(LOD<2){OBJ++;kn_b(F,9.f,10.8f,8.6f,10.6f,0,2.3f,kr,PLAIN,KHEP,ana,LINE);oz_pano(mkFace(F.p(9.9f,8.6f),F.U,F.V*-1),-.45f,.45f,.15f,1.95f,.03f,ana);}ts_agac(F,2.4f,9.4f,3.6f,1);dk_cali(F,2.2f,2.6f,.7f,2);dk_cali(F,9.6f,2.4f,.8f,1);
 oz_cit(F,.3f,.4f,4.6f,.4f,1.9f,0,FB_KOYU,3.f);oz_cit(F,7.4f,.4f,w-.3f,.4f,1.9f,0,FB_KOYU,3.f);oz_cit(F,.3f,d-.3f,w-.3f,d-.3f,1.9f,0,FB_KOYU,4.f);oz_cit(F,.3f,.4f,.3f,d-.3f,1.9f,0,FB_KOYU,4.f);oz_cit(F,w-.3f,.4f,w-.3f,d-.3f,1.9f,0,FB_KOYU,4.f);fbk_bitir(bi,.05f,.9f);}
// </geri>
// <tablo>
// ------------------------------------------------------------------ duman ağızları (yerel u, v, kot; cap: ağız çapı m). tur: 0 gri duman, 1 beyaz buhar, 2 ince egzoz
// Modeldeki bacalarla birebir; bütün LOD ve renk çeşitlerinde aynı (önizleyicide "baca" komutu denetler ve bu tabloyu basar).
static const struct{const char*ad;f u,v,y;f cap;int tur;}FB_BACA[]={
 {"fb_kargo",124.60f,52.00f,13.80f,0.68f,2},
 {"fb_kargo",126.00f,52.00f,13.80f,0.68f,2},
 {"fb_seker",56.00f,54.50f,28.00f,1.50f,1},
 {"fb_seker",66.00f,54.50f,28.00f,1.50f,1},
 {"fb_seker",76.00f,54.50f,28.00f,1.50f,1},
 {"fb_seker",63.00f,76.00f,21.40f,0.90f,1},
 {"fb_seker",85.00f,78.40f,54.00f,3.10f,0},
 {"fb_seker",98.00f,80.00f,25.00f,1.00f,0},
 {"fb_seker",90.90f,90.60f,6.70f,4.00f,1},
 {"fb_seker",95.90f,90.60f,6.70f,4.00f,1},
 {"fb_arac",113.00f,85.00f,34.00f,1.80f,2},
 {"fb_arac",119.40f,85.00f,34.00f,1.80f,1},
 {"fb_arac",125.80f,85.00f,34.00f,1.80f,2},
 {"fb_arac",132.20f,85.00f,34.00f,1.80f,1},
 {"fb_arac",138.60f,85.00f,34.00f,1.80f,2},
 {"fb_arac",145.00f,85.00f,34.00f,1.80f,1},
 {"fb_arac",14.00f,75.60f,18.20f,0.90f,2},
 {"fb_arac",34.00f,75.60f,18.20f,0.90f,2},
 {"fb_arac",44.00f,111.60f,36.00f,1.60f,0},
 {"fb_lastik",41.00f,71.00f,18.60f,1.24f,1},
 {"fb_lastik",51.80f,71.00f,18.60f,1.24f,1},
 {"fb_lastik",62.60f,71.00f,18.60f,1.24f,1},
 {"fb_lastik",73.40f,71.00f,18.60f,1.24f,1},
 {"fb_lastik",84.20f,71.00f,18.60f,1.24f,1},
 {"fb_lastik",95.00f,71.00f,18.60f,1.24f,1},
 {"fb_lastik",30.00f,48.00f,35.40f,1.00f,2},
 {"fb_lastik",30.00f,51.00f,35.40f,1.00f,2},
 {"fb_lastik",27.00f,69.00f,12.60f,0.80f,1},
 {"fb_lastik",16.60f,82.00f,45.00f,2.10f,0},
 {"fb_lastik",26.20f,82.00f,37.00f,2.10f,0},
 {"fb_cimento",13.50f,75.50f,62.00f,3.00f,0},
 {"fb_cimento",88.60f,64.40f,21.00f,1.40f,2},
 {"fb_cimento",33.00f,76.40f,24.00f,1.10f,2},
 {"fb_cimento",77.40f,42.00f,24.40f,1.20f,2},
 {"fb_enerji",22.60f,52.00f,48.00f,21.20f,1},
 {"fb_enerji",53.40f,73.60f,42.00f,3.50f,0},
 {"fb_enerji",67.80f,73.60f,42.00f,3.50f,0},
 {"fb_sut",43.00f,55.00f,13.40f,0.90f,1},
 {"fb_sut",56.00f,55.00f,13.40f,0.90f,1},
 {"fb_sut",60.00f,51.00f,23.00f,1.00f,1},
 {"fb_sut",63.00f,51.00f,23.00f,1.00f,1},
 {"fb_sut",46.40f,62.00f,26.00f,1.50f,0},
 {"fb_sut",53.20f,62.00f,5.90f,3.52f,1},
 {"fb_sut",57.60f,62.00f,5.90f,3.52f,1},
 {"fb_mobilya",93.60f,63.20f,27.00f,1.60f,0},
 {"fb_mobilya",8.20f,58.60f,9.00f,0.84f,1},
 {"fb_mobilya",14.00f,58.60f,9.00f,0.84f,1},
 {"fb_mobilya",19.80f,58.60f,9.00f,0.84f,1},
 {"fb_mobilya",25.60f,58.60f,9.00f,0.84f,1},
 {"fb_geridonusum",46.00f,60.60f,15.00f,1.10f,2},
 {"fb_geridonusum",70.00f,63.60f,21.00f,1.00f,0},
};
// ------------------------------------------------------------------ uret.cpp OZ tablosu için satırlar {ad, w, d, çeşit, işlev, say, ara, sok} (say / ara / sok yerleşime göre ayarlanacak)
// {"fb_kargo",150,90,2,fb_kargo,1,600,30},
// {"fb_seker",150,100,2,fb_seker,1,600,30},
// {"fb_arac",180,120,2,fb_arac,1,600,30},
// {"fb_lastik",130,90,2,fb_lastik,1,600,30},
// {"fb_cimento",120,90,2,fb_cimento,1,600,30},
// {"fb_sut",100,70,2,fb_sut,1,600,30},
// {"fb_mobilya",100,70,2,fb_mobilya,1,600,30},
// {"fb_enerji",110,80,2,fb_enerji,1,600,30},
// {"fb_geridonusum",90,70,2,fb_geridonusum,1,600,30},
// {"fb_kapi",24,8,2,fb_kapi,1,600,30},
// {"fb_trafo",10,8,2,fb_trafo,1,600,30},
// {"fb_su_kulesi",12,12,2,fb_su_kulesi,1,600,30},
// </tablo>
// FB_SON
