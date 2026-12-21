using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ödül duvarının TOON denemesi (ana menü garajının toon haliyle aynı tarz; anahtar AnaMenuGaraj.ToonEtkin). Toon seçiliyse VE
    /// toon render'ı üretilmişse (Resources/UI/OdulDuvariToon/sahne.png; Blender: Kurye Tycoon > Blender > Ödül duvarını üret
    /// (toon deneme)) duvar dokuları o klasörden okunur (dosya yoksa orijinaline düşer: OdulDuvariYerlesim.Doku), perdeye
    /// "od-toon" sınıfı ve OdulDuvariToon.uss eklenir, yazılar el yazısı (Comic Relief), render tuvaline (odSahne) fırça filtresi
    /// takılır. Canlı katmanlar (Painter2D kedi, örümcek, ağ, takvim; yumuşak lekeler) buradaki yardımcılarla düz / kademeli
    /// renklere çekilir: parlaklık dört kademeye yuvarlanır, gölgeler siyah değil lacivert-mor, yumuşak parıltılar sert halkalı.
    /// Toon kapalıyken (ya da render yokken) Acik false: her yardımcı orijinal değeri aynen döndürür (görünüm bayt bayt aynı).
    /// </summary>
    static class OdToon
    {
        /// <summary>Kurulu perdenin toon olup olmadığı (OdPerdeKur yazar; canlı katmanlar çizerken okur).</summary>
        public static bool Acik;

        static int arananSurum = int.MinValue;
        static bool renderVar;
        static Texture2D leke, golge, parilti;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            Acik = false;
            arananSurum = int.MinValue;
            renderVar = false;
        }

        /// <summary>Toon seçili ve toon render'ı var (Resources/UI/OdulDuvariToon/sahne.png). Stil değişince yeniden bakılır.</summary>
        public static bool Etkin
        {
            get
            {
                if (!AnaMenuGaraj.ToonEtkin) return false;
                int s = AnaMenuGaraj.Surum;
                if (s != arananSurum)
                {
                    arananSurum = s;
                    renderVar = Resources.Load<Texture2D>("UI/OdulDuvariToon/sahne") != null;
                }
                return renderVar;
            }
        }

        // u371: üst kısım (Geri, başlık, özet, açıklama) ve yakın görünümün paneli kendi dokularından (Resources/UI/OdulArayuz/
        // *_toon.png; Tools/odul_arayuz_gorselleri.py; OdulDuvariToon.uss): ArayuzToon'daki odul_tabela, odul_anahtarlik ve
        // odul_panel kullanılmıyor; yakın görünümün Kapat düğmesi kalktığı için pirinc_plaka da gerekmiyor. Kalan: üstüne
        // gelince çıkan kutu (odul_sergi).
        static readonly string[] esyaAdlari = { "odul_sergi" };

        /// <summary>u366: toon arayüzün ödül duvarı eşyaları üretilmiş mi (Resources/UI/ArayuzToon/; hepsi gerekli). Perde her
        /// kurulduğunda bakılır (az: perde yalnız açılışta, dil ya da stil değişince kurulur).</summary>
        public static bool EsyalarVar
        {
            get
            {
                foreach (var ad in esyaAdlari)
                    if (Resources.Load<Texture2D>("UI/ArayuzToon/" + ad) == null) return false;
                return true;
            }
        }

        // Python'daki (odul_duvari.py > AYAR_TOON > toon_kademe) alttaki dört kademe: koyudan açığa, gölgeler lacivert-mor
        static readonly Color[] Kademe =
        {
            new Color(0.41f, 0.42f, 0.66f), new Color(0.56f, 0.57f, 0.79f), new Color(0.71f, 0.72f, 0.89f), new Color(0.89f, 0.89f, 0.98f),
        };
        static readonly Color Taban = new Color(0.030f, 0.032f, 0.075f);
        /// <summary>Düşen gölgelerin rengi (render'daki toon_golge_renk ile aynı lacivert).</summary>
        public static readonly Color GolgeRenk = new Color(0.10f, 0.09f, 0.26f);

        /// <summary>Doygunluğu artırılmış renk (render'daki toon_doygunluk).</summary>
        static Color Doygun(Color c)
        {
            float g = (c.r + c.g + c.b) / 3f;
            const float k = 1.36f;
            return new Color(Mathf.Clamp01(g + (c.r - g) * k), Mathf.Clamp01(g + (c.g - g) * k), Mathf.Clamp01(g + (c.b - g) * k), c.a);
        }

        /// <summary>Işık çarpanının (0–1) düştüğü kademe rengi (sert: ara değer yok).</summary>
        static Color KademeRengi(float carpan)
        {
            int i = carpan < 0.50f ? 0 : carpan < 0.66f ? 1 : carpan < 0.82f ? 2 : 3;
            return Kademe[i];
        }

        /// <summary>Temel renk × ışık çarpanı (orijinal: c × carpan, alfa 1). Toon'da: doygun renk × çarpanın kademesi (lacivert
        /// gölge), en koyusu siyah değil koyu lacivert.</summary>
        public static Color Boya(Color c, float carpan)
        {
            if (!Acik) return new Color(c.r * carpan, c.g * carpan, c.b * carpan, 1f);
            var d = Doygun(c);
            var k = KademeRengi(carpan);
            var s = new Color(d.r * k.r, d.g * k.g, d.b * k.b, 1f);
            return new Color(s.r + (1f - s.r) * Taban.r, s.g + (1f - s.g) * Taban.g, s.b + (1f - s.b) * Taban.b, 1f);
        }

        /// <summary>Işıktan bağımsız sabit renk (örümceğin gövdesi gibi): toon'da orta kademede düz, doygun.</summary>
        public static Color Duz(Color c)
        {
            if (!Acik) return c;
            var b = Boya(c, 0.74f);
            return new Color(b.r, b.g, b.b, c.a);
        }

        /// <summary>Siyah yarı saydam düşen gölge (orijinal: (0, 0, 0, alfa)). Toon'da düz lacivert, daha belirgin.</summary>
        public static Color Golge(float alfa)
        {
            if (!Acik) return new Color(0f, 0f, 0f, alfa);
            return new Color(GolgeRenk.r, GolgeRenk.g, GolgeRenk.b, Mathf.Clamp01(alfa * 2.2f));
        }

        /// <summary>Sürekli bir ışık / saydamlık değerini (0–1) toon'da kademeye yuvarlar (sert basamaklar); kapalıyken aynen.</summary>
        public static float Basamak(float x, int n = 4)
        {
            if (!Acik || n < 2) return x;
            x = Mathf.Clamp01(x);
            if (x <= 0.001f) return 0f;
            return Mathf.Max(1f / n, Mathf.Round(x * n) / n);
        }

        /// <summary>Yumuşak leke dokusunun (AnaMenuGaraj.Pus) toon karşılığı: beyaz, üç sert halkalı disk (ortası dolu, dışa doğru
        /// iki basamakla solar). Toon kapalıyken verilen doku aynen.</summary>
        public static Texture2D Leke(Texture2D orijinal)
        {
            if (!Acik) return orijinal;
            if (leke == null) leke = Halkali("OdToon_leke", Color.white, new[] { 0.34f, 0.62f, 0.92f }, new[] { 1f, 0.42f, 0.16f });
            return leke;
        }

        /// <summary>Odak görünümündeki ödülün arkasındaki gölge: toon'da düz lacivert, sert kenarlı iki basamak.</summary>
        public static Texture2D OdakGolge(Texture2D orijinal)
        {
            if (!Acik) return orijinal;
            if (golge == null) golge = Halkali("OdToon_golge", GolgeRenk, new[] { 0.62f, 0.86f }, new[] { 0.70f, 0.34f });
            return golge;
        }

        /// <summary>Asılı ödülün arkasındaki pırıltı: toon'da sıcak sarı, sert halkalı.</summary>
        public static Texture2D Parilti(Texture2D orijinal)
        {
            if (!Acik) return orijinal;
            if (parilti == null) parilti = Halkali("OdToon_parilti", new Color(1f, 0.86f, 0.45f), new[] { 0.40f, 0.70f, 0.95f }, new[] { 0.80f, 0.42f, 0.16f });
            return parilti;
        }

        /// <summary>Ortadan dışa sert halkalar: yaricap[i] (0–1) içinde alfa[i] (dıştan içe ilk tutan). Kenarda 1 piksellik yumuşatma.</summary>
        static Texture2D Halkali(string ad, Color renk, float[] yaricap, float[] alfa)
        {
            const int N = 128;
            var t = new Texture2D(N, N, TextureFormat.RGBA32, false)
            {
                name = ad,   // dil:yok
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear,
                hideFlags = HideFlags.DontSave,
            };
            var px = new Color32[N * N];
            float pikselYari = 1f / N;
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float dx = (x + 0.5f) / N * 2f - 1f, dy = (y + 0.5f) / N * 2f - 1f;
                    float d = Mathf.Sqrt(dx * dx + dy * dy);
                    float a = 0f;
                    for (int i = yaricap.Length - 1; i >= 0; i--)
                    {
                        // halkanın içi: alfa[i]; sınırda bir piksellik geçiş (diş olmasın)
                        float w = Mathf.Clamp01((yaricap[i] - d) / (2f * pikselYari) + 0.5f);
                        a = Mathf.Lerp(a, alfa[i], w);
                    }
                    px[y * N + x] = new Color(renk.r, renk.g, renk.b, a);
                }
            t.SetPixels32(px);
            t.Apply(false, true);
            return t;
        }
    }

    public partial class GameUI
    {
        static StyleSheet odToonStil;
        /// <summary>Perde kurulurken toon muydu (değişince perde yeniden kurulur: dokular ve stil öbür klasörden).</summary>
        bool odToonKurulan;

        /// <summary>OdPerdeKur'dan: toon açıksa perdeye sınıf, stil ve el yazısı (sonradan kurulan yazılar için saniyede bir).</summary>
        void OdToonKur()
        {
            OdToon.Acik = OdToon.Etkin;
            odToonKurulan = OdToon.Acik;
            if (!OdToon.Acik || odPerde == null) return;
            if (odToonStil == null) odToonStil = Resources.Load<StyleSheet>("UI/Arayuz/OdulDuvariToon");
            if (odToonStil != null) odPerde.styleSheets.Add(odToonStil);
            else Debug.LogWarning("Ödül duvarı toon stili bulunamadı: Resources/UI/Arayuz/OdulDuvariToon.uss");
            odPerde.AddToClassList("od-toon");
            // u366: üstüne gelince çıkan bilgi kutusu sahnenin eşyası (kurulum_form.py > esya_odul_sergi: Resources/UI/ArayuzToon/;
            // u371: üst kısım ve yakın panel OdulArayuz dokularından). Yoksa sınıf eklenmez: kutu USS'ten (klasikle aynı)
            odPerde.EnableInClassList("od-esyali", OdToon.EsyalarVar);
            odSonYenileme = -10f;   // stil değişince yeniden kurulduysa duvar hemen dolsun
            var perde = odPerde;
            AmToonYaziUygula(perde);
            perde.schedule.Execute(() => { if (perde.panel != null && OdToon.Acik) AmToonYaziUygula(perde); }).Every(1000);
        }

        /// <summary>Her kare (OdulDuvariYenile): toon açıksa render tuvaline fırça filtresi (yazılara ve düğmelere değil); ekran
        /// kapalıysa ya da toon değilse söker.</summary>
        void OdToonFirca(bool acik)
        {
            if (odSahne == null) return;
            if (acik && odToonKurulan && odSahneli)
            {
                // odSahne zaten ekran boyunda (perdeyi kaplar, resim background-position ile kayar): filtre doğru alana takılır.
                // Sahneye oturtulan çocuk tuvaller (odc-tuval: OdcOlcekle) ekrandan taşabilir: kap kırpsın ki filtre alanı
                // ekran boyunu aşmasın (ana menüde taşan tuvale takılan filtre altta filtresiz şerit bırakıyordu)
                if (odSahne.style.overflow.value != Overflow.Hidden) odSahne.style.overflow = Overflow.Hidden;
                FircaFiltre.Uygula(odSahne, Time.unscaledTime);
            }
            else FircaFiltre.Kaldir(odSahne);
        }
    }
}
