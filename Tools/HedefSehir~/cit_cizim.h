// Bahçe çitinin çizimi: uret.cpp'deki çit yerleşimi (citler, kır evi, kır yapısı) kutu yerine bunu çağırır; ölçüler ve kesme kuralları orada kalır.
// Çevre mesh'ine ince, koyuca bir çekirdek girer (çok uzakta çiti o gösterir). Tahtalar, direkler, harpuşta b_cit_* şablonu olarak OR listesine dizilir:
// oyunda HedefOrman toplu çizer, yalnız yakında gösterir. Modül boyu 2,4 ve 0,8 m; parça tam sığsın diye hepsi aynı oranda (en çok birkaç %) ölçeklenir.
// Çalı çit (LEAF) olduğu gibi kutu: bitkiler sonraya bırakıldı.
#pragma once
static size_t citModul=0;static f citBoy=0;
static void citKutu(const Fr&F,f u0,f u1,f v0,f v1,f y0,f y1,V3 c,Mat m,V3 ct,Mat mt){if((m!=WOOD&&m!=BRICK)||y0!=0){box(F,u0,u1,v0,v1,y0,y1,c,m,ct,mt);return;}bool uz=u1-u0>v1-v0;f L=uz?u1-u0:v1-v0;f o=uz?(v0+v1)/2:(u0+u1)/2;if(L<.5f){box(F,u0,u1,v0,v1,y0,y1,c,m,ct,mt);return;}
 const char*ad;int tur;if(m==WOOD){ad="b_cit_t";tur=y1<1.3f?(c.x>.7f?3:2):c.x>.52f?0:1;f e=.006f,h=tur==3?0:y1-.25f;auto kt=[&](f a,f b,V3 k){if(uz)box(F,u0,u1,o-e,o+e,a,b,k,PLAIN,k,PLAIN);else box(F,o-e,o+e,v0,v1,a,b,k,PLAIN,k,PLAIN);};if(tur==3){/*alt çıta 0,35 m'nin üstünde: yol denetimi alçak düz yüzeyi havada yol sayar*/kt(.345f,.395f,c);kt(.795f,.845f,c);}else kt(0,h,c*.80f);}
 else{ad="b_cit_d";tur=(c.x>.68f?2:0)+(y1>1.1f?1:0);f q=.115f;if(uz)box(F,u0,u1,o-q,o+q,y0,y1-.02f,c,m,ct,mt);else box(F,o-q,o+q,v0,v1,y0,y1-.02f,c,m,ct,mt);}
 int n=max(1,(int)roundf(L/.8f));f s=L/(n*.8f),x=0;P2 yo=uz?F.V:F.U;for(int i=0;i<n;){int b=n-i>=3?3:1;f w=b*.8f*s,t=x+w/2;bahce(ad,uz?F.p(u0+t,o):F.p(o,v0+t),yo,tur*2+(b==1),s);x+=w;i+=b;citModul++;}citBoy+=L;}
static void citKutu(const Fr&F,f u0,f u1,f v0,f v1,f y0,f y1,V3 c,Mat m){citKutu(F,u0,u1,v0,v1,y0,y1,c,m,c,m);}
// arazi kurulduktan sonra: her modül yamacın eğimine en yakın çeşide geçer (basamak yerine sürekli iniş). Arazi yüksekliği araziKur'dan sonra bilinir
static f YUK(P2 q);
static void citEgim(){size_t n=0,dik=0;f en=0;for(auto&o:OR){auto&s=SB[o.s];if(s.grup!="b_cit_t"&&s.grup!="b_cit_d")continue;auto&g=GR[s.grup];int k=o.s-g[0];f L=ES_CITB[k&1]*o.olcek,a=o.aci*PI/180;P2 V={-cosf(a),-sinf(a)},U={V.z,-V.x},q={o.x*M,o.y*M};f e=(YUK(q+U*(L/2))-YUK(q-U*(L/2)))/L;if(e<0){o.aci+=o.aci>0?-180.f:180.f;e=-e;}int b=0;for(int i=1;i<ES_EGSAY;i++)if(fabsf(ES_EGIM[i]-e)<fabsf(ES_EGIM[b]-e))b=i;o.s=g[b*8+(k&7)];n+=b>0;dik+=e>.32f;en=max(en,fabsf(ES_EGIM[b]-e)*L);}fprintf(stderr,"çit modülü %zu (%.0f m), eğime yatan %zu, 0,32'den dik %zu, modül arası en çok basamak %.2f m\n",citModul,citBoy,n,dik,en);}
