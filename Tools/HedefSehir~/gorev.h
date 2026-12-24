// Görevli araçların yeri (u423): park eden polis yalnız karakol, belediye, meydan, gar ve otogar önünde durur. Zar kullanmaz: şehrin geri kalanı oynamaz.
// parkSon'dan hemen önce çalışır; sığmayan aracı parkSon kaydırır ya da kaldırır.
#pragma once
/*aracın modelini değiştirir, ortası yerinde kalır*/static void aracDegis(Yer&y,int s){auto k=pkIz(y);P2 V=P2{cosf(y.aci*PI/180),sinf(y.aci*PI/180)}*-1,q=k.o-V*(SB[s].d*y.olcek*.5f);y.s=s;y.x=q.x/M;y.y=q.z/M;}
static bool hizmetMi(const string&t){return t=="taksi"||t=="uygulama"||t=="polis"||t=="ambulans";}
static void gorevKoy(){vector<int> sivil,pol;for(int i:GR["araba"]){if(SB[i].tip=="polis")pol.push_back(i);else if(!hizmetMi(SB[i].tip)&&SB[i].tip!="ustuacik"&&SB[i].d<1.86f&&SB[i].w<4.75f)sivil.push_back(i);}if(pol.empty()||sivil.empty())return;int cik=0,kar=0,on=0;
 for(size_t i=0;i<Y.size();i++){auto&y=Y[i];if(SB[y.s].grup!="araba"||SB[y.s].tip!="polis")continue;if(y.sahip>=0&&SB[Y[y.sahip].s].grup=="polis"){kar++;continue;}aracDegis(y,sivil[(int)(HSH(i,71)*sivil.size()*.999f)]);cik++;}
 static const char*yer[]={"belediye","meydan_buyuk","meydan_saat","gar","otogar"};int no=0;for(auto a:yer){int m=-1;for(size_t i=0;i<Y.size();i++)if(SB[Y[i].s].grup==a){m=i;break;}if(m<0)continue;P2 V=P2{cosf(Y[m].aci*PI/180),sinf(Y[m].aci*PI/180)}*-1,o=P2{Y[m].x*M,Y[m].y*M}+V*6.f;int en=-1;f eu=70;for(size_t i=0;i<Y.size();i++){auto&s=SB[Y[i].s];if(s.grup!="araba"||hizmetMi(s.tip))continue;f u=len(pkIz(Y[i]).o-o);if(u<eu){eu=u;en=i;}}
  if(en<0){fprintf(stderr,"UYARI polis yeri yok: %s\n",a);continue;}aracDegis(Y[en],pol[(no*3)%pol.size()]);no++;on++;if(getenv("YERLER"))fprintf(stderr,"@polis %s %.0f %.0f (%.0f m)\n",a,pkIz(Y[en]).o.x,pkIz(Y[en]).o.z,eu);}
 fprintf(stderr,"park eden polis: karakolda %d, belediye / meydan / gar önünde %d; sokaktan sivile dönen %d\n",kar,on,cik);}
/*taksi, uygulama aracı ve polis şablonları (oyunda sayıları ayrı tutulur)*/static void hizmetYaz(Yaz&w){for(const char*a:{"taksi","uygulama","polis"}){vector<int> t;for(int i:GR["araba"])if(SB[i].tip==a)t.push_back(i);w.v((int32_t)t.size());for(int i:t)w.v((int32_t)i);}}
