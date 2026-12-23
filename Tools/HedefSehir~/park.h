// Yapı arsalarındaki araçlar modele gömülmez: yeri kaydedilir, yerleşimde trafikteki araç modelleri ayrı ayrı konur (her biri farklı model ve renk).
#pragma once
#include "core.h"
struct ParkYer{P2 p,d;int tur;/*0 otomobil, 1 hafif ticari, 2 taksi, 12 polis, 13 ambulans, 14 itfaiye, 21 otobüs, 22 kamyon*/};static vector<ParkYer> PKY;static bool PKK=false;
static bool pkKayit(P2 p,P2 d,int tur,f b=0){if(!PKK||b>.35f)return false;if(LOD==0)PKY.push_back({p,d,tur});return true;}
