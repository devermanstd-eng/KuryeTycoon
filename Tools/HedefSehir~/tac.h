// Ağaç tacı ve boş çim (yerleşim, çit ve yol kesinleştikten sonra; uret.cpp main: evOnuSon'dan hemen sonra).
//   tacSon     ağacın uzaklığı gövdeye göre değil TAÇ YARIÇAPINA göre denetlenir: tacı yapıya (ev, çadır, türbin ...) giren, asfaltın üstüne
//              1,5 m'den çok sarkan, raya 2,5 m'den yakın gelen ya da gövdesi çitin üstünde duran ağaç önce küçülür; %75'ten çok küçülmesi
//              gerekiyorsa dar taçlı türe (kavak, huş, fidan) döner; o da sığmazsa kalkar. Günlükte TAÇ DENETİMİ satırı: önce → sonra.
//   dogaDolgu  30 m'lik gözlerde yapı, yol, tarla, ağaç, su, ray olmayan büyük çıplak çime doğal dolgu: koru öbeği, çalı, kır çiçekli
//              çayır tutamı. Hepsi OR listesinde (kopyalı çizim, uzakta çizilmez). Tarlanın çitsiz kenarına ot / çalı bordürü.
#pragma once
static bool tacYapida(P2 q,f r){for(int h=0;h<2;h++){f rr=r*(h?.5f:.9f);for(int k=0;k<12;k++){f t=k*PI/6+h*.26f;P2 z=q+P2{cosf(t),sinf(t)}*rr;auto it=YZ_.find({(int)floorf(z.x/GK),(int)floorf(z.z/GK)});if(it!=YZ_.end())for(int j:it->second)if(Y[j].olcek>.01f&&govde(Y[j].s,yerel(Y[j],z)))return true;}}return false;}
/*bu yerde tacın alabileceği en büyük yarıçap (r'den büyük dönmez)*/static f tacSinir(P2 q,f r){f lim=min(r,max(.3f,kAsf(q)+1.45f));/*5 cm pay: eşitlikte yuvarlama denetimi şaşırtmasın*/while(lim>.6f&&ulHatta(q,lim+2.5f))lim-=.4f;if(tacYapida(q,lim)){f a=.3f,b=lim;for(int i=0;i<7;i++){f m=(a+b)/2;(tacYapida(q,m)?b:a)=m;}lim=a;}return lim;}
static void tacSon(){yapiDizin();struct Ag{bool or_;size_t i;};vector<Ag> A;for(size_t i=0;i<Y.size();i++)if(SB[Y[i].s].grup=="agac"&&Y[i].olcek>.01f)A.push_back({false,i});for(size_t i=0;i<OR.size();i++)if(OR[i].s>=0&&SB[OR[i].s].grup=="agac")A.push_back({true,i});
 int on[4]={0,0,0,0},son[4]={0,0,0,0},kuc=0,dar=0,kalk=0,kay=0;vector<char> ysil(Y.size(),0);
 auto olc=[&](P2 q,f r,int*z){z[0]+=tacYapida(q,r);z[1]+=kAsf(q)<r-1.5f;z[2]+=ulHatta(q,r+2.5f);z[3]+=citVar(q,{0,0},.8f,-1);};
 static const char*DAR[]={"kavak","hus","genc"};
 for(auto&a:A){int16_t s=a.or_?OR[a.i].s:(int16_t)Y[a.i].s;f ol=a.or_?OR[a.i].olcek:Y[a.i].olcek;P2 q=a.or_?P2{OR[a.i].x*M,OR[a.i].y*M}:P2{Y[a.i].x*M,Y[a.i].y*M};f r=kTac(s)*ol;olc(q,r,on);
  /*gövde çitin / duvarın üstünde: yana çek*/if(citVar(q,{0,0},.8f,-1)){for(int k=0;k<8;k++){f t=k*PI/4;P2 z=q+P2{cosf(t),sinf(t)}*1.6f;if(citVar(z,{0,0},1.1f,-1)||kAsf(z)<1.2f||kKal(z)<.3f||tacYapida(z,.8f)||suda(z))continue;q=z;kay++;break;}}
  f lim=tacSinir(q,r),k=lim/r;bool kal=false;
  if(k<.75f){/*dar taçlı tür: boyu aşağı yukarı aynı kalsın*/bool oldu=false;for(const char*ad:DAR){auto it=AG_AD.find(ad);if(it==AG_AD.end()||oldu)continue;for(int s2:it->second){f o2=min(ol*SB[s].h/max(1.f,SB[s2].h),1.15f);if(o2<.5f)continue;if(kTac(s2)*o2<=lim){s=s2;ol=o2;oldu=true;dar++;break;}}}
   if(!oldu){if(k>=.5f){ol*=k;kuc++;}else{kal=true;kalk++;}}}
  else if(k<.999f){ol*=k;kuc++;}
  if(a.or_){auto&o=OR[a.i];if(kal)o.s=-1;else{o.s=s;o.olcek=ol;o.x=q.x/M;o.y=q.z/M;}}else{auto&y=Y[a.i];if(kal)ysil[a.i]=1;else{y.s=s;y.olcek=ol;y.x=q.x/M;y.y=q.z/M;}}
  if(!kal)olc(q,kTac(s)*ol,son);}
 OR.erase(remove_if(OR.begin(),OR.end(),[](const Orman&o){return o.s<0;}),OR.end());{int w=0;vector<int> yeni(Y.size(),-1);for(size_t i=0;i<Y.size();i++)if(!ysil[i])yeni[i]=w++;w=0;for(size_t i=0;i<Y.size();i++)if(!ysil[i]){Yer y=Y[i];if(y.sahip>=0)y.sahip=yeni[y.sahip];Y[w++]=y;}Y.resize(w);}
 fprintf(stderr,"TAÇ DENETİMİ (%zu ağaç): tacı yapıya giren %d → %d, asfalta 1,5 m'den çok sarkan %d → %d, raya 2,5 m'den yakın %d → %d, gövdesi çitte %d → %d; küçültülen %d, dar taçlı türe dönen %d, yana çekilen %d, kaldırılan %d\n",A.size(),on[0],son[0],on[1],son[1],on[2],son[2],on[3],son[3],kuc,dar,kay,kalk);}

// ---------------------------------------------------------------- boş çim ve tarla kenarı
static void dogaDolgu(){yapiDizin();f x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(auto&t:CV)for(auto&p:t.p){x0=min(x0,p.x);x1=max(x1,p.x);z0=min(z0,p.z);z1=max(z1,p.z);}const f G=2.f;int nx=(int)((x1-x0)/G)+2,nz=(int)((z1-z0)/G)+2;if(nx<4||nz<4||(size_t)nx*nz>40000000)return;
 /*2 m ızgara: 1 tarla, 2 dik / yüksek şey (çit, duvar, çalı duvarı, yapı parçası), 4 ağaç ya da eşya, 8 çim dışı zemin*/vector<uint8_t> g((size_t)nx*nz,0);auto I=[&](P2 q){int a=clampf((q.x-x0)/G,0,nx-1),b=clampf((q.z-z0)/G,0,nz-1);return(size_t)b*nx+a;};
 for(auto&t:CV){f ym=max({t.p[0].y,t.p[1].y,t.p[2].y});uint8_t b=t.m==TARLA?1:ym>.45f?2:t.m==GRASS||t.m==GROUND?0:8;if(!b)continue;P2 a={t.p[0].x,t.p[0].z},c={t.p[1].x,t.p[1].z},d={t.p[2].x,t.p[2].z};f L=max({len(c-a),len(d-a),len(d-c)});int n=max(1,(int)(L/1.2f));for(int i=0;i<=n;i++)for(int j=0;i+j<=n;j++){P2 q=a+(c-a)*((f)i/n)+(d-a)*((f)j/n);g[I(q)]|=b;}}
 for(auto&o:OR){P2 q={o.x*M,o.y*M};g[I(q)]|=4;}
 auto bosMu=[&](P2 q,f r){if(kAsf(q)<r||kKal(q)<r*.5f||kOto(q)<r*.5f||suda(q)||nehirIc(q)>-(r+2)/*nehrin kır kolu SU listesinde değil*/||ozelde(q)||ulHatta(q,r+10))return false;int k=(int)(r/G);int a=(q.x-x0)/G,b=(q.z-z0)/G;if(a-k<0||b-k<0||a+k>=nx||b+k>=nz)return false;for(int j=-k;j<=k;j++)for(int i=-k;i<=k;i++)if(g[(size_t)(b+j)*nx+a+i])return false;
  for(int dz=-1;dz<2;dz++)for(int dx=-1;dx<2;dx++){auto it=YZ_.find({(int)floorf(q.x/GK)+dx,(int)floorf(q.z/GK)+dz});if(it!=YZ_.end())for(int j:it->second){P2 d=P2{Y[j].x*M,Y[j].y*M}-q;if(len(d)<r+hypotf(SB[Y[j].s].w,SB[Y[j].s].d)*.5f*Y[j].olcek)return false;}}return true;};
 // 1) boş büyük çim: 30 m göz, yarıçapı 13 m boş olan yere öbek
 const f GZ=30;int bos0=0,dolu=0,agSay=0,caliSay=0,cayirSay=0;static const char*KIR[]={"mese","hus","kayin","akcaagac","ihlamur","cam","elma","kiraz"};
 for(f z=z0+GZ;z<z1-GZ;z+=GZ)for(f x=x0+GZ;x<x1-GZ;x+=GZ){int hx_=(int)(x/GZ),hz_=(int)(z/GZ);P2 q={x+(h2(hx_,hz_,301)-.5f)*GZ*.5f,z+(h2(hx_,hz_,302)-.5f)*GZ*.5f};if(!bosMu(q,13))continue;bos0++;f tip=h2(hx_,hz_,303),yog=fb2(q.x*.006f,q.z*.006f,77);if(yog<.38f&&tip<.5f)continue;/*bazı açıklıklar çayır olarak kalsın*/dolu++;
   int tur=(int)(fb2(q.x*.003f,q.z*.003f,78)*7.99f)%8;auto&v=AG_AD[KIR[tur]];int na=tip<.34f?0:tip<.72f?2+(int)(h2(hx_,hz_,304)*3):5+(int)(h2(hx_,hz_,304)*4);
   for(int i=0;i<na&&!v.empty();i++){f a=i*2.4f+tip*9,r=2.5f+3.3f*sqrtf(i+.3f);P2 p=q+P2{cosf(a),sinf(a)}*min(r,11.f);Orman o;o.s=v[(int)(h2(i,hx_*31+hz_,305)*v.size())%v.size()];o.x=p.x/M;o.y=p.z/M;o.aci=h2(i,hx_+hz_*7,306)*360;o.olcek=.62f+.5f*h2(i,hx_-hz_,307);OR.push_back(o);agSay++;g[I(p)]|=4;}
   int nc=2+(int)(h2(hx_,hz_,308)*4);for(int i=0;i<nc;i++){f a=i*2.1f+tip*5,r=3+9*h2(i,hx_*3+hz_,309);P2 p=q+P2{cosf(a),sinf(a)}*r;bahce("b_cali",p,P2{cosf(a*3),sinf(a*3)},(int)(h2(i,hx_,310)*4),.9f+.5f*h2(i,hz_,311));caliSay++;}
   int ny=5+(int)(h2(hx_,hz_,312)*6);for(int i=0;i<ny;i++){f a=i*2.39996f,r=2+10.5f*sqrtf((i+.5f)/ny);P2 p=q+P2{cosf(a),sinf(a)}*r;bahce("b_cayir",p,P2{cosf(a*2),sinf(a*2)},(int)(h2(i,hx_+9,313)*6),1.f+.5f*h2(i,hz_+3,314));cayirSay++;}}
 // 2) tarlanın çitsiz kenarı: ot / çalı bordürü (tarla gözü, komşusu çim, yakında çit ya da duvar yok)
 int kenar=0,bordur=0;for(int b=2;b<nz-2;b++)for(int a=2;a<nx-2;a++){if(!(g[(size_t)b*nx+a]&1))continue;bool sinir=false,cit=false;for(int j=-1;j<2&&!cit;j++)for(int i=-1;i<2;i++){uint8_t k=g[(size_t)(b+j)*nx+a+i];if(k&2){cit=true;break;}if(!(k&1))sinir=true;}if(!sinir||cit)continue;kenar++;if((a+b*3)%2)continue;
   P2 q={x0+(a+.5f)*G+(h2(a,b,320)-.5f)*1.2f,z0+(b+.5f)*G+(h2(a,b,321)-.5f)*1.2f};if(kAsf(q)<2||kKal(q)<.5f||suda(q)||nehirIc(q)>-2||citVar(q,{0,0},2.2f,-1))continue;f t=h2(a,b,322);bahce(t<.2f?"b_cali":"b_cayir",q,P2{cosf(t*40),sinf(t*40)},(int)(t*97)%4,t<.2f?.8f+t*2:1.1f+t*.5f);bordur++;}
 {size_t n=OR.size();OR.erase(remove_if(OR.begin(),OR.end(),[](const Orman&o){return nehirIc({o.x*M,o.y*M})>-1;}),OR.end());fprintf(stderr,"suda ya da kıyı çizgisinde duran ağaç %zu, kaldırıldı\n",n-OR.size());}
 fprintf(stderr,"DOĞA DOLGUSU: 13 m yarıçapı boş 30 m gözü %d, dolan %d (ağaç %d, çalı %d, çayır tutamı %d); çitsiz tarla kenarı gözü %d, bordür %d\n",bos0,dolu,agSay,caliSay,cayirSay,kenar,bordur);}
