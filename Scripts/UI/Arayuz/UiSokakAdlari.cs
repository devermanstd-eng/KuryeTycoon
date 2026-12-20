using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u188: düz haritada sokak adları, harita uygulamalarındaki gibi yolun üstünde ve yola paralel. Adlar planda var
    /// (SehirPlani.Yollar[].ad); eskiden hiçbiri yazılmıyordu, yalnız semt ve dükkân adları vardı.
    ///  • Her adlı yolun ortasına (uzun yollarda ~24 karede bir) bir yer seçilir; yolun o kısmı yeterince düzse.
    ///  • Yazı ancak ekranda o yol parçasına sığıyorsa yazılır: uzaktayken yalnız ana yollar ve caddeler, yaklaştıkça sokaklar,
    ///    en yakında ara sokaklar (yakınlaştıkça yeni katman açılır).
    ///  • Öteki etiketlerle (kurye, dükkân, yer adı) ve birbirleriyle çakışan ad yazılmaz; aynı ad ekranda yakın iki kez yazılmaz.
    ///  • Yalnız tepeden bakarken (kamera eğimi düşük); eğik 3D görünümde yazılmaz. "Yer adlarını göster" ayarına uyar.
    /// Yalnız görseldir: kayda ve oyun mantığına dokunmaz.
    /// </summary>
    public partial class GameUI
    {
        class SokakYeri
        {
            public string ad;
            public string anahtar;          // u321: genişlik önbelleğinin anahtarı (sinif + "|" + ad), bir kez kurulur
            public int sinif;
            public Vector3 orta, a, b;      // dünya: yazının ortası ve yazının sığacağı parçanın iki ucu
            public Vector2Int kare;
        }

        class SokakEtiket
        {
            public Label yazi;
            public string ad;
            public string anahtar;          // u321: yazdığı yerin genişlik anahtarı
            public int sinif;
        }

        VisualElement katSokak;
        List<SokakYeri> sokakYerleri;
        readonly List<SokakEtiket> sokakEtiketleri = new List<SokakEtiket>();
        readonly List<Rect> sokakDolu = new List<Rect>();
        readonly List<(string ad, Vector2 p)> sokakYazilan = new List<(string, Vector2)>();
        readonly Dictionary<string, float> sokakGenislik = new Dictionary<string, float>();

        const float SokakAralik = 24f;      // uzun yolda iki ad arası (kare)
        const float SokakYariParca = 7f;    // yazının sığması gereken parçanın yarısı (kare)
        const float SokakDuzluk = 0.88f;    // parçanın kiriş / yay oranı: daha kıvrıksa oraya yazılmaz

        void SokakKatmaniKur()
        {
            katSokak = U.Gecirgen(null, "katman");   // dil:yok
            katEtiket.Insert(0, katSokak);           // öteki bütün harita yazılarının altında
        }

        static float SokakYaziBoyu(int sinif) => sinif == SehirPlani.Ana ? 12f : sinif == SehirPlani.Cadde ? 11f : 10f;

        /// <summary>Bir karenin ekrandaki boyu (piksel) bu sınırı geçince o sınıfın adları yazılmaya başlar.</summary>
        static float SokakEsik(int sinif) => sinif == SehirPlani.Ana ? 3.5f : sinif == SehirPlani.Cadde ? 5f : sinif == SehirPlani.Sokak ? 9f : 16f;

        void SokakYerleriniKur()
        {
            sokakYerleri = new List<SokakYeri>();
            if (!CityMap.Organik) return;
            var yollar = SehirPlani.Yollar;
            for (int i = 0; i < yollar.Count; i++)
            {
                var c = yollar[i];
                if (c == null || string.IsNullOrEmpty(c.ad) || c.Sayi < 2) continue;
                int n = c.Sayi;
                var bir = new float[n];
                for (int k = 1; k < n; k++) bir[k] = bir[k - 1] + Vector2.Distance(c[k - 1], c[k]);
                float L = bir[n - 1];
                if (L < 3f) continue;

                var yerler = new List<float>();
                if (L <= SokakAralik * 1.5f) yerler.Add(L / 2f);
                else for (float s = SokakAralik / 2f; s < L - 4f; s += SokakAralik) yerler.Add(s);

                foreach (float s in yerler)
                {
                    float yari = Mathf.Min(SokakYariParca, s, L - s);
                    if (yari < 1.2f) continue;
                    var pa = Nokta(c, bir, s - yari);
                    var pb = Nokta(c, bir, s + yari);
                    if (Vector2.Distance(pa, pb) < 2f * yari * SokakDuzluk) continue;   // kıvrık parça: yazı yola oturmaz
                    var po = Nokta(c, bir, s);
                    sokakYerleri.Add(new SokakYeri
                    {
                        ad = c.ad, sinif = c.Sinif, anahtar = c.Sinif + "|" + c.ad,
                        orta = CityMap.ToWorld(po), a = CityMap.ToWorld(pa), b = CityMap.ToWorld(pb),
                        kare = Vector2Int.RoundToInt(po)
                    });
                }
            }
            // Önce ana yollar: çakışmada büyük yolun adı kalır
            sokakYerleri.Sort((x, y) => x.sinif.CompareTo(y.sinif));
        }

        static Vector2 Nokta(SehirPlani.Cizgi c, float[] bir, float s)
        {
            int n = c.Sayi;
            if (s <= 0f) return c[0];
            for (int k = 1; k < n; k++)
                if (bir[k] >= s)
                {
                    float L = bir[k] - bir[k - 1];
                    return L < 1e-5f ? c[k] : Vector2.Lerp(c[k - 1], c[k], (s - bir[k - 1]) / L);
                }
            return c[n - 1];
        }

        Vector2 SokakEkran(Camera cam, Vector3 w)
        {
            var sp = cam.WorldToScreenPoint(w);
            return new Vector2(sp.x / uiScale, (Screen.height - sp.y) / uiScale);
        }

        /// <summary>EtiketleriYerlestir'in sonunda: öteki etiketler yerleştikten sonra (onların yerini dolu sayar).</summary>
        void SokakAdlariYerlestir(Camera cam)
        {
            int kullanilan = 0;
            var mc = MapCamera.I;
            bool goster = katSokak != null && cam != null && mc != null && CityMap.Organik && ShowLandmarks && mc.Tilt01 < 0.6f;
            if (goster)
            {
                if (sokakYerleri == null) SokakYerleriniKur();
                sokakDolu.Clear();
                sokakDolu.AddRange(labelPlaced);
                sokakYazilan.Clear();

                // Bir karenin ekrandaki boyu (ekranın ortasında)
                var isin = cam.ScreenPointToRay(new Vector3(Screen.width / 2f, Screen.height / 2f, 0f));
                var merkez = new Plane(Vector3.forward, Vector3.zero).Raycast(isin, out float uz) ? isin.GetPoint(uz) : Vector3.zero;
                float karePx = Vector2.Distance(SokakEkran(cam, new Vector3(merkez.x, merkez.y, 0f)), SokakEkran(cam, new Vector3(merkez.x + 1f, merkez.y, 0f)));
                var alan = new Rect(0f, 0f, etiketAlani.width, etiketAlani.height);

                foreach (var y in sokakYerleri)
                {
                    if (karePx < SokakEsik(y.sinif)) continue;
                    var po = SokakEkran(cam, y.orta) - etiketAlani.position;
                    if (!alan.Contains(po)) continue;
                    var pa = SokakEkran(cam, y.a) - etiketAlani.position;
                    var pb = SokakEkran(cam, y.b) - etiketAlani.position;
                    float boy = SokakYaziBoyu(y.sinif);
                    float w = SokakGenisligi(y, boy);
                    if (Vector2.Distance(pa, pb) < w + 10f) continue;   // yol parçası ekranda yazıya yetmiyor

                    var d = pb - pa;
                    float aci = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg;
                    if (aci > 90f) aci -= 180f; else if (aci <= -90f) aci += 180f;   // yazı hiç ters durmasın

                    // aynı ad ekranda yakında yazıldıysa tekrar yazma
                    bool tekrar = false;
                    foreach (var (ad, p) in sokakYazilan)
                        if (ad == y.ad && (p - po).sqrMagnitude < 220f * 220f) { tekrar = true; break; }
                    if (tekrar) continue;

                    // döndürülmüş yazının kapladığı kutu
                    float h = boy + 4f, rad = aci * Mathf.Deg2Rad;
                    float cs = Mathf.Abs(Mathf.Cos(rad)), sn = Mathf.Abs(Mathf.Sin(rad));
                    float kw = w * cs + h * sn, kh = w * sn + h * cs;
                    var kutu = new Rect(po.x - kw / 2f, po.y - kh / 2f, kw, kh);
                    var kontrol = new Rect(kutu.x + etiketAlani.x, kutu.y + etiketAlani.y, kutu.width, kutu.height);
                    bool dolu = false;
                    foreach (var o in sokakDolu) if (o.Overlaps(kontrol)) { dolu = true; break; }
                    if (dolu) continue;
                    sokakDolu.Add(kontrol);
                    sokakYazilan.Add((y.ad, po));

                    var e = kullanilan < sokakEtiketleri.Count ? sokakEtiketleri[kullanilan] : YeniSokakEtiketi();
                    kullanilan++;
                    SokakEtiketiYaz(e, y, po, w, h, aci);
                    if (kullanilan >= 90) break;
                }
            }
            for (int i = kullanilan; i < sokakEtiketleri.Count; i++) U.Goster(sokakEtiketleri[i].yazi, false);
        }

        SokakEtiket YeniSokakEtiketi()
        {
            var e = new SokakEtiket { yazi = U.Yazi(katSokak, "", "sokak-adi") };   // dil:yok
            sokakEtiketleri.Add(e);
            return e;
        }

        /// <summary>u321: anahtar yerde hazır (eskiden her aday için her karede sinif + "|" + ad birleştiriliyordu).</summary>
        float SokakGenisligi(SokakYeri y, float boy)
        {
            if (sokakGenislik.TryGetValue(y.anahtar, out float w)) return w;
            return y.ad.Length * boy * 0.56f + 6f;
        }

        void SokakEtiketiYaz(SokakEtiket e, SokakYeri y, Vector2 po, float w, float h, float aci)
        {
            // önceki yazının ölçülen genişliği (düzen bir önceki karede hesaplandı)
            if (e.ad != null && U.Gorunur(e.yazi))
            {
                float olculen = e.yazi.resolvedStyle.width;
                if (olculen > 1f && !float.IsNaN(olculen) && e.anahtar != null) sokakGenislik[e.anahtar] = olculen;   // u321: hazır anahtar
                if (sokakGenislik.Count > 2000) sokakGenislik.Clear();
            }
            if (e.ad != y.ad || e.sinif != y.sinif)
            {
                e.ad = y.ad;
                e.sinif = y.sinif;
                e.anahtar = y.anahtar;   // u321
                U.Metin(e.yazi, y.ad);
                e.yazi.style.fontSize = SokakYaziBoyu(y.sinif);
                U.Sinif(e.yazi, "ana", y.sinif <= SehirPlani.Cadde);   // dil:yok
            }
            bool acik = CityMap.I == null || CityMap.I.IsUnlocked(y.kare);
            e.yazi.style.opacity = acik ? 1f : 0.5f;
            e.yazi.style.translate = new Translate(po.x - w / 2f, po.y - h / 2f);
            e.yazi.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            U.Goster(e.yazi, true);
        }
    }
}
