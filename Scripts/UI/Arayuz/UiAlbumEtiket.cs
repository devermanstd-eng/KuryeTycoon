using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u372: ödül duvarının pano plakaları (sayfa adı "Faturalar · 4/4", ödül adı + bonus, sayfa bonusu zemini): RENK SEÇENEĞİ ve
    /// yazıların plakaya SIĞDIRILMASI.
    ///
    /// RENK. Plakaların rengi kodda ya da USS'te DEĞİL: Blender sahnesinin render'ında (Tools/Blender/odul_duvari.py > M_TAHTA,
    /// "kara tahta" #121614 / #1B201E; sönük sahnede neredeyse siyah, sayfa lambasının ışık katmanı isik_&lt;s&gt;.png üstüne
    /// gelince koyu yeşil görünür). Blender'ı yeniden çalıştırmadan seçenek deneyebilmek için: <see cref="OdEtiketRengi"/> 0
    /// değilse her plakanın ön yüzünün tam üstüne (aynı dikdörtgen: yerlesim.txt > baslik / levha / etiket) düz renkli bir örtü
    /// konur (od-plaka; render'daki plakanın kalınlığı ve gölgesi çevresinde kalır). Örtü ışık katmanlarının üstünde olduğu
    /// için ışığı kendisi izler: sayfasının lambası sönükse loş, oda ışığı kapalıysa karanlık (OdPlakaIsik, her kare; yalnız
    /// değişince yazar). Yazı renkleri seçeneğe göre USS'ten (OdulDuvari.uss > ".od-renkli.od-renk-&lt;ad&gt;"). 0 → örtü yok,
    /// sınıf yok: bugünkü görünüm bayt bayt aynı. Erman bir renk seçince kalıcı çözüm M_TAHTA'yı o renge çekip sahneyi yeniden
    /// üretmek (o zaman burası 0'a döner); örtü yalnız denemek / geçici kullanmak için.
    ///
    /// SIĞDIRMA. Duvardaki yazılar duvarla birlikte ölçeklenir (OdOlcekle) ama 9 px'in altına inmez; plakalar ise küçülür:
    /// uzun metin ("kuruluş faturalarına +1 gün süre", "Sayfa tamam: komisyon +%3.") satır kırıp plakadan taşıyordu. Artık her
    /// plakanın yazısı gerçek yazı tipiyle ölçülür (SigOlc / SigSatir, UiRozetToonArayuz.cs) ve plakaya TAMAMEN sığacak en
    /// büyük boy seçilir: önce asıl boy; sığmıyorsa küçülür ya da (izin varsa) iki satıra kırılır: hangisi daha okunaklıysa
    /// (fazladan her satır için boy cezası). Ad ve bonus ayrı ayrı küçülebilir: ad öteki plakalardakiyle aynı boyda kalır, uzun
    /// bonus satırı küçülür. Metin, plaka boyu, asıl boy ya da yazı tipi değişmedikçe yeniden ölçülmez.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>
        /// Pano plakalarının rengi (sıra: <see cref="OdEtiketRenkAdlari"/>): 0 yeşil (bugünkü; render'daki kara tahta, örtü yok),
        /// 1 lacivert, 2 bordo, 3 antrasit, 4 ceviz, 5 hardal, 6 kara tahta + tebeşir, 7 krem kâğıt + kahve yazı.
        /// u374, DOKULU (düz renk yerine Resources/UI/OdulArayuz/plaka_&lt;ad&gt;.png; Tools/odul_arayuz_gorselleri.py > plaka):
        /// panoya uygun: 8 açık çam (pano çıtasının tonu), 9 bal rengi vernik, 10 koyu kraft karton, 11 kahve deri;
        /// gri metalik: 12 fırçalanmış alüminyum, 13 çelik / gun-metal, 14 mat nikel (eskitilmiş), 15 galvaniz.
        /// u375: Erman 13 (çelik / gun-metal) seçti; diğerleri yedekte. Geçersiz değer 0 sayılır. Değiştirince ödül duvarını kapatıp açmak yeter (perde yeniden kurulur).
        /// </summary>
        static int OdEtiketRengi = 13;

        /// <summary>USS sınıfının eki (".od-renk-&lt;ad&gt;"): yazı renkleri OdulDuvari.uss'te.</summary>
        static readonly string[] OdEtiketRenkAdlari = { "yesil", "lacivert", "bordo", "antrasit", "ceviz", "hardal", "karatahta", "krem",
            "cam", "bal", "kraft", "deri", "aluminyum", "celik", "nikel", "galvaniz" };   // dil:yok
        /// <summary>Plakanın ön yüzünün rengi (lamba yanarken). [0] kullanılmaz (örtü yok). Dokulu seçeneklerde (8+) dokunun
        /// ortalama rengi: doku yüklenemezse örtü bu düz renkle çizilir (yazı renkleri yine okunur).</summary>
        static readonly Color[] OdEtiketRenkGovde =
        {
            OdRgb(47, 72, 62), OdRgb(30, 44, 82), OdRgb(104, 32, 44), OdRgb(54, 56, 62),
            OdRgb(92, 60, 36), OdRgb(204, 158, 56), OdRgb(34, 38, 40), OdRgb(238, 226, 198),
            OdRgb(208, 172, 118), OdRgb(182, 120, 52), OdRgb(122, 92, 60), OdRgb(96, 58, 38),
            OdRgb(190, 194, 200), OdRgb(64, 76, 92), OdRgb(150, 144, 128), OdRgb(166, 174, 180),
        };
        /// <summary>İlk dokulu seçenek: bundan sonrakilerin zemini USS'ten gelen doku (".od-renk-&lt;ad&gt; .od-plaka" > background-image,
        /// 9 dilim); kod yalnız dokunun boyama rengini (ışık) yazar.</summary>
        const int OdEtiketIlkDokulu = 8;
        /// <summary>Seçili seçeneğin dokusu Resources'ta var mı (OdPlakaKur bakar). Yoksa düz renge düşülür.</summary>
        bool odPlakaDokulu;

        /// <summary>Lambası sönük sayfada örtünün parlaklığı (yanarken 1): sönük sahnedeki pano ile ışıklı panonun oranı kadar.</summary>
        const float OdPlakaSonukCarpan = 0.55f;

        static Color OdRgb(int r, int g, int b) => new Color(r / 255f, g / 255f, b / 255f, 1f);

        static int OdEtiketRenkSirasi => OdEtiketRengi > 0 && OdEtiketRengi < OdEtiketRenkAdlari.Length && OdEtiketRengi < OdEtiketRenkGovde.Length ? OdEtiketRengi : 0;

        sealed class OdPlaka
        {
            public VisualElement e;
            public int s;
            public float yazilan = -1f;
        }

        readonly List<OdPlaka> odPlakalar = new List<OdPlaka>();

        /// <summary>
        /// OdDuvarKur'dan (ışık ve canlılık katmanlarından sonra, başlıklardan ve ödüllerden ÖNCE: örtüler onların altında):
        /// renk seçiliyse plaka örtülerini kurar ve perdeye renk sınıflarını yazar. Seçenek 0 ise ya da duvar sahnesiz
        /// (yedek çizim: plakalar render'da yok) ise hiçbir şey kurmaz, sınıfları kaldırır.
        /// </summary>
        void OdPlakaKur(List<UstalikAlbumu.Kart> kartlar, int sayfaSayisi)
        {
            odPlakalar.Clear();
            int r = odSahneli ? OdEtiketRenkSirasi : 0;
            if (odPerde != null)
            {
                U.Sinif(odPerde, "od-renkli", r > 0);
                for (int i = 0; i < OdEtiketRenkAdlari.Length; i++) U.Sinif(odPerde, "od-renk-" + OdEtiketRenkAdlari[i], i == r && r > 0);
            }
            // dokulu seçenek: doku Resources'ta varsa "od-dokulu" → USS dokuyu bağlar; yoksa (içe aktarılmamış) düz renk
            odPlakaDokulu = r >= OdEtiketIlkDokulu && Resources.Load<Texture2D>("UI/OdulArayuz/plaka_" + OdEtiketRenkAdlari[r]) != null;   // dil:yok
            if (odPerde != null) U.Sinif(odPerde, "od-dokulu", odPlakaDokulu);
            if (r <= 0 || odDuvar == null) return;
            var kap = U.Gecirgen(odDuvar, "od-plaka-kap");
            void Ekle(int s, float x, float y, float g, float h, bool vida)
            {
                if (g <= 0f || h <= 0f) return;
                var e = U.Gecirgen(kap, "od-plaka");
                OdKonumla(e, x, y, g, h);
                if (vida)
                {
                    // sayfa adı plakasının iki vidası render'da plakanın üstünde: örtü kapattığı için yeniden çizilir
                    U.Gecirgen(e, "od-plaka-vida", "sol");
                    U.Gecirgen(e, "od-plaka-vida", "sag");
                }
                odPlakalar.Add(new OdPlaka { e = e, s = s });
            }
            for (int s = 0; s < sayfaSayisi; s++)
            {
                if (OdulDuvariYerlesim.Basliklar.TryGetValue(s, out var br)) Ekle(s, br.x, br.y, br.width, br.height, true);
                if (OdulDuvariYerlesim.Levhalar.TryGetValue(s, out var lr)) Ekle(s, lr.x, lr.y, lr.width, lr.height, false);
            }
            var et = OdulDuvariYerlesim.Etiket;
            foreach (var k in kartlar)
            {
                var yv = OdulDuvariYerlesim.Bul(k.id);
                if (yv == null) continue;
                Ekle(k.sayfa, yv.x + et.x, yv.y + yv.h + et.y, yv.g + et.width, et.height, false);
            }
            OdPlakaIsik(1f);
        }

        /// <summary>
        /// OdCanlandir'dan her kare: örtülerin rengi = seçilen renk × sayfa lambasının parlaklığı × odanın aydınlığı (ışık
        /// anahtarı kapalıyken asılı ödüllerle aynı loş ton: odcKaranlikOdul). Üst kenar biraz açık, alt kenar koyu (ince pah).
        /// Yalnız değişince yazar.
        /// </summary>
        void OdPlakaIsik(float oda)
        {
            if (odPlakalar.Count == 0) return;
            int r = OdEtiketRenkSirasi;
            if (r <= 0) return;
            var govde = OdEtiketRenkGovde[r];
            float karanlik = 1f - Mathf.Clamp01(oda);
            foreach (var p in odPlakalar)
            {
                if (p.e == null) continue;
                bool lambaVar = false;
                float sev = 1f;
                foreach (var i in odIsiklar) if (i.s == p.s) { lambaVar = true; sev = i.seviye; break; }
                if (!lambaVar) sev = 1f;   // ışık katmanı olmayan sayfa: sahne nasıl çizildiyse (sönük sayılmaz)
                float carpan = Mathf.Lerp(OdPlakaSonukCarpan, 1f, Mathf.Clamp01(sev));
                float anahtar = carpan * 10f + karanlik;
                if (Mathf.Abs(anahtar - p.yazilan) < 0.004f) continue;
                p.yazilan = anahtar;
                var los = Color.Lerp(Color.white, odcKaranlikOdul, karanlik);
                var c = new Color(govde.r * carpan * los.r, govde.g * carpan * los.g, govde.b * carpan * los.b, 1f);
                if (odPlakaDokulu)
                {
                    // doku rengi kendinde taşır: yalnız ışıkla çarpılır (pah da dokuda: USS'te kenarlık 0)
                    p.e.style.backgroundColor = Color.clear;
                    p.e.style.unityBackgroundImageTintColor = new Color(carpan * los.r, carpan * los.g, carpan * los.b, 1f);
                    continue;
                }
                p.e.style.backgroundColor = c;
                var ust = new Color(Mathf.Min(1f, c.r * 1.16f + 0.03f), Mathf.Min(1f, c.g * 1.16f + 0.03f), Mathf.Min(1f, c.b * 1.16f + 0.03f), 1f);
                var alt = new Color(c.r * 0.70f, c.g * 0.70f, c.b * 0.70f, 1f);
                p.e.style.borderTopColor = ust;
                p.e.style.borderLeftColor = c;
                p.e.style.borderRightColor = c;
                p.e.style.borderBottomColor = alt;
            }
        }

        // ------------------------------------------------------------------ yazıları plakaya sığdırma

        /// <summary>Bir plakanın yazısı: kutu (plaka), üst yazı (ad / başlık / bonus), varsa alt yazı (bonus / ilerleme), duvar
        /// pikselinde asıl boyları, üst yazının en çok satırı, kutunun yazıya ayrılan payı (vida, çerçeve payı düşülmüş).</summary>
        sealed class OdSig
        {
            public VisualElement kutu;
            public Label ust, alt;
            public float ustBoy, altBoy, enOran, boyOran;
            public int enCokSatir;
            public string anahtar;
        }

        readonly List<OdSig> odSigler = new List<OdSig>();
        /// <summary>Duvarın ekrandaki ölçeği (panel px / duvar px); OdOlcekle yazar. 0: henüz ölçeklenmedi.</summary>
        float odOlcek;
        /// <summary>Asıl boy bundan küçük olmaz (OdOlcekle'deki eski alt sınır); sığdırırken en çok buna kadar küçülür.</summary>
        const float OdSigTabanEnAz = 9f, OdSigEnKucuk = 6f;
        /// <summary>Fazladan her satırın boy cezası: iki satır ancak tek satırdan en az bu kadar büyük yazabiliyorsa seçilir.</summary>
        const float OdSigSatirCezasi = 0.88f;

        /// <summary>OdDuvarKur'dan: yazıyı kaydeder (boyu artık OdOlcekle değil OdSigdir yazar) ve plakası yerleşince sığdırır.</summary>
        void OdSigEkle(VisualElement kutu, Label ust, float ustBoy, Label alt, float altBoy, int enCokSatir, float enOran, float boyOran)
        {
            if (kutu == null || ust == null) return;
            var g = new OdSig { kutu = kutu, ust = ust, alt = alt, ustBoy = ustBoy, altBoy = altBoy, enCokSatir = Mathf.Max(1, enCokSatir), enOran = enOran, boyOran = boyOran };
            odSigler.Add(g);
            kutu.RegisterCallback<GeometryChangedEvent>(_ => OdSigdir(g));
        }

        /// <summary>OdOlcekle'den (duvarın ölçeği değişti) ve OdYenile'den (metin değişmiş olabilir): hepsi yeniden denetlenir.</summary>
        void OdSigHepsi()
        {
            foreach (var g in odSigler) OdSigdir(g);
        }

        /// <summary>Yazının kendi kenar boşlukları (sarı hap gibi: iç boşluk + kenarlık + dış boşluk), yatay / dikey toplam.</summary>
        static Vector2 OdSigPay(Label l)
        {
            var rs = l.resolvedStyle;
            float x = rs.paddingLeft + rs.paddingRight + rs.borderLeftWidth + rs.borderRightWidth + rs.marginLeft + rs.marginRight;
            float y = rs.paddingTop + rs.paddingBottom + rs.borderTopWidth + rs.borderBottomWidth + rs.marginTop + rs.marginBottom;
            return new Vector2(float.IsNaN(x) ? 0f : x, float.IsNaN(y) ? 0f : y);
        }

        void OdSigdir(OdSig g)
        {
            if (g == null || g.kutu == null || g.ust == null || g.kutu.panel == null || g.ust.panel == null || odOlcek <= 0f) return;
            if (g.kutu.resolvedStyle.display == DisplayStyle.None) return;   // gizli levha: görünür olunca yerleşim olayıyla gelir
            var cr = g.kutu.contentRect;
            float en = cr.width * g.enOran, boy = cr.height * g.boyOran;
            if (float.IsNaN(en) || float.IsNaN(boy) || en < 8f || boy < 6f) return;
            bool altVar = g.alt != null && !string.IsNullOrEmpty(g.alt.text) && g.alt.resolvedStyle.display != DisplayStyle.None;
            Vector2 payUst = g.ust != g.kutu ? OdSigPay(g.ust) : Vector2.zero;
            Vector2 payAlt = altVar ? OdSigPay(g.alt) : Vector2.zero;
            en -= Mathf.Max(payUst.x, payAlt.x);
            boy -= payUst.y + payAlt.y;
            if (en < 6f || boy < 5f) return;
            float t0 = Mathf.Max(OdSigTabanEnAz, Mathf.Round(g.ustBoy * odOlcek * 2f) / 2f);
            float s0 = Mathf.Max(OdSigTabanEnAz, Mathf.Round(g.altBoy * odOlcek * 2f) / 2f);
            var fd = g.ust.resolvedStyle.unityFontDefinition;
            string yaziTipi = (fd.fontAsset != null ? fd.fontAsset.name : "") + "/" + (fd.font != null ? fd.font.name : "");
            string anahtar = g.ust.text + "|" + (altVar ? g.alt.text : "") + "|" + en.ToString("F1") + "|" + boy.ToString("F1") + "|" + t0.ToString("F1") + "|" + s0.ToString("F1") + "|" + yaziTipi;
            if (anahtar == g.anahtar) return;
            if (string.IsNullOrEmpty(g.ust.text))
            {
                // boş yazı (henüz doldurulmadı): asıl boy
                g.anahtar = anahtar;
                g.ust.style.fontSize = t0;
                return;
            }
            var ou = SigOlc(g.ust);
            if (ou == null) return;   // henüz yerleşmedi: sonraki olayda
            var oa = altVar ? SigOlc(g.alt) : null;
            if (altVar && oa == null) return;
            g.anahtar = anahtar;

            // Üst ve alt yazı AYRI ayrı küçülebilir (ad öteki plakalardakiyle aynı boyda kalsın, uzun bonus satırı küçülsün):
            // bütün (kU, kA) çiftleri denenir; puan = √kU × kA × ceza^(fazladan satır). Alt yazı üsttekinden büyük olamaz.
            float kuEnAz = Mathf.Min(1f, OdSigEnKucuk / t0), kaEnAz = Mathf.Min(1f, OdSigEnKucuk / s0);
            float enIyi = -1f, secKu = kuEnAz, secKa = kaEnAz;
            int secU = 0, secA = 0;
            for (float ku = 1f; ku >= kuEnAz - 0.001f; ku -= 0.025f)
            {
                float t = t0 * ku;
                int nu = SigSatir(ou, t, en);
                if (nu < 1 || nu > g.enCokSatir) continue;
                float hu = nu * ou.satirY * t / ou.f0;
                if (hu > boy) continue;
                if (oa == null)
                {
                    float puan = ku * Mathf.Pow(OdSigSatirCezasi, nu - 1);
                    if (puan > enIyi) { enIyi = puan; secKu = ku; secU = nu; secA = 0; }
                    if (nu == 1) break;   // ku azalıyor: bundan sonrası daha küçük, daha iyi olamaz
                    continue;
                }
                for (float ka = 1f; ka >= kaEnAz - 0.001f; ka -= 0.025f)
                {
                    float sa = s0 * ka;
                    if (sa > t + 0.01f) continue;
                    int na = SigSatir(oa, sa, en);
                    if (na < 1 || na > 2) continue;
                    if (hu + na * oa.satirY * sa / oa.f0 > boy) continue;
                    float puan = Mathf.Sqrt(ku) * ka * Mathf.Pow(OdSigSatirCezasi, nu + na - 2);
                    if (puan > enIyi) { enIyi = puan; secKu = ku; secKa = ka; secU = nu; secA = na; }
                    if (na == 1) break;   // ka azalıyor: tek satıra indi, bundan sonrası daha küçük
                }
            }
            // hiçbiri sığmadıysa (çok uzun tek sözcük, çok küçük pencere): en küçük boy, satır kırma serbest
            float tb = Mathf.Floor(t0 * secKu * 4f) / 4f, sb = Mathf.Min(tb, Mathf.Floor(s0 * secKa * 4f) / 4f);
            g.ust.style.fontSize = tb;
            g.ust.style.whiteSpace = secU == 1 ? WhiteSpace.NoWrap : WhiteSpace.Normal;
            if (g.alt != null)
            {
                g.alt.style.fontSize = sb;
                g.alt.style.whiteSpace = secA == 1 ? WhiteSpace.NoWrap : WhiteSpace.Normal;
            }
        }
    }
}
