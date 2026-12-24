// Çit ve bahçe kaydı (u420): çizim, yollar kesinleşince kenar.h > kenarTemiz() içinde yapılır.
struct KCit{Fr F;/*U çit boyunca*/f L,w;/*yarı kalınlık*/int obj;function<void(const Fr&,f,f)> ciz;int no=0;/*kapalı bahçe zinciri (bahcecit.h)*/bool kir=false;/*tarla / otlak sınırı (kir)*/};static vector<KCit> KCT;static int KCNO=0;
struct KBahce{Fr F;f u0,u1,v0,v1;/*v0 ön*/f g0,g1;/*ön çitteki kapı aralığı*/bool cali,arka;V3 c;int kim,obj;f ev0,ev1,evv0,evv1;/*evin yeri*/};static vector<KBahce> KBH;static int KIM=0;
static void citKutu(const Fr&,f,f,f,f,f,f,V3,Mat,V3,Mat);/*cit_cizim.h*/
template<class Fn>static void kcEkle(const Fr&F,f L,f w,Fn fn){KCT.push_back({F,L,w,OBJ,fn,KCNO});}
/*boyu F.U yönünde kutu çit; v0..v1 kalınlığı*/static void kcKutu(const Fr&F,f L,f v0,f v1,f y0,f y1,V3 c,Mat m,V3 ct,Mat mt){f o=(v0+v1)/2,w=(v1-v0)/2;kcEkle(Fr{F.p(0,o),F.U,F.V},L,w,[=](const Fr&K,f a,f b){citKutu(K,a,b,-w,w,y0,y1,c,m,ct,mt);});}
