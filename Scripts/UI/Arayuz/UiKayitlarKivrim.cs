using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kâğıdın sağ alt köşesinin hava akımıyla KIVRILIP kalkması (Kayıtlı oyunlar sahnesindeki duvar takvimi). Eski yöntem
    /// köşeyi dikdörtgen kesip döndürüyordu (yamuk, yapay); burada kâğıt ağ (mesh) olarak eğilir:
    ///  • Kat çizgisi köşeyi çapraz keser; çizginin ötesindeki üçgen, çizgiden uzaklaştıkça artan bir açıyla öne kalkar
    ///    (eğrilik kat çizgisinde en çok, uçta düzleşir). Kamera karşıdan baktığı için kalkan kâğıt kat çizgisine doğru
    ///    KISALIR (izdüşüm): ağın köşeleri bu eğriye göre kayar, dokusu sahne resminin o bölgesidir (boş kâğıt, aynı ışık).
    ///  • Altında kalan yaprak görünür (sahnenin aynı parçası, gölgede: uca doğru koyulaşır) ve kalkan köşenin gölgesi
    ///    kâğıdın dışına, duvara yumuşak kenarla düşer (ışık yukarıdan: gölge aşağı ve hafif sağa; kalktıkça uzar ve dağılır).
    ///  • Kalkan yüzde ışık geçişi: kat çizgisinin yanında hafif koyu bir bant (kıvrımın içi), uca doğru açılan parlaklık.
    ///  • Kenarlarda 1 piksellik saydam saçak (ağ kenarı tırtıklı görünmesin).
    /// Dört ağ sırayla çizilir (alt yaprak, gölge, kalkan yüz, parlaklık). Kalkma 0 iken hiçbir şey çizilmez: sahne
    /// render'daki hâliyle görünür. Öğe alt kapta durur: ışık anahtarının karanlık örtüsü üstünden geçer.
    /// </summary>
    public class KycKivrimEl : VisualElement
    {
        /// <summary>Kat çizgisinden uca şerit sayısı ve şerit boyunca bölme sayısı.</summary>
        public const int N = 10, M = 6;
        /// <summary>Tam kalkmada uçtaki eğim (radyan; ~60°).</summary>
        const float AciEnCok = 1.05f;

        /// <summary>Sahne resmi (sahne.png): kâğıdın dokusu buradan.</summary>
        public Texture2D doku;
        /// <summary>Tuvalin boyu (px) ve bu öğenin tuvaldeki sol üst köşesi: doku koordinatı = (ex + x) / dg, (ey + y) / dy.</summary>
        public float dg = 1f, dy = 1f, ex, ey;
        /// <summary>Kâğıdın sağ alt köşesi (öğe içinde, px) ve kat çizgisinin köşeye uzaklığı (px).</summary>
        public Vector2 kose;
        public float enCok = 1f;

        float kalkma;
        readonly float[] p = new float[N + 1], h = new float[N + 1];
        readonly List<Vertex> kv = new List<Vertex>(160);
        readonly List<ushort> ki = new List<ushort>(720);

        public KycKivrimEl()
        {
            pickingMode = PickingMode.Ignore;
            style.position = Position.Absolute;
            generateVisualContent += Ciz;
        }

        /// <summary>Kalkmanın üst sınırı: 1 eski tam kalkma; u252'den beri tepe 1,3'e kadar çıkar (köşe daha belirgin kalkar).</summary>
        public const float KalkmaEnCok = 1.35f;

        /// <summary>Kalkma (0 düz – 1 eski tam; en çok KalkmaEnCok). Değişince yeniden çizilir.</summary>
        public float Kalkma
        {
            get => kalkma;
            set
            {
                value = Mathf.Clamp(value, 0f, KalkmaEnCok);
                if (Mathf.Abs(value - kalkma) < 0.0004f) return;
                kalkma = value;
                MarkDirtyRepaint();
            }
        }

        /// <summary>Boy ya da yer değişti: yeniden çiz.</summary>
        public void Yenile() => MarkDirtyRepaint();

        /// <summary>
        /// Kıvrımın kesiti: kat çizgisinden s kadar ötedeki noktanın karşıdan görünen uzaklığı (p) ve kâğıttan yüksekliği (h),
        /// N + 1 örnek (px). Eğim θ(s) = Θ · (1 − (1 − s/D)²): eğrilik katta en çok. Dönüş: p(D) / D (üstündeki yazının
        /// kısalma oranı).
        /// </summary>
        public static float Profil(float k, float D, float[] p, float[] h)
        {
            float aci = Mathf.Clamp(k, 0f, KalkmaEnCok) * AciEnCok, adim = D / N;
            p[0] = 0f;
            h[0] = 0f;
            for (int i = 1; i <= N; i++)
            {
                float f = (i - 0.5f) / N, th = aci * (1f - (1f - f) * (1f - f));
                p[i] = p[i - 1] + Mathf.Cos(th) * adim;
                h[i] = h[i - 1] + Mathf.Sin(th) * adim;
            }
            return D > 0f ? p[N] / D : 1f;
        }

        static Color32 Gri(float ton, byte alfa = 255)
        {
            byte c = (byte)Mathf.RoundToInt(Mathf.Clamp01(ton) * 255f);
            return new Color32(c, c, c, alfa);
        }

        static Color32 Duz(byte ton, float alfa) => new Color32(ton, ton, ton, (byte)Mathf.RoundToInt(Mathf.Clamp01(alfa) * 255f));

        /// <summary>Köşe ekler: yer (öğe içinde, px), dokudaki yeri (asıl: sahnede bu noktanın düzken durduğu yer), renk.</summary>
        void Ekle(Vector2 yer, Vector2 asil, Color32 renk)
        {
            kv.Add(new Vertex
            {
                position = new Vector3(yer.x, yer.y, Vertex.nearZ),
                tint = renk,
                uv = new Vector2((ex + asil.x) / dg, 1f - (ey + asil.y) / dy),   // dokunun üst satırı resmin üstü
            });
        }

        /// <summary>Üçgen ekler; köşe sırası ekranda saat yönü olacak biçimde düzeltilir (y aşağı).</summary>
        void Ucgen(int a, int b, int c)
        {
            Vector3 A = kv[a].position, B = kv[b].position, C = kv[c].position;
            float capraz = (B.x - A.x) * (C.y - A.y) - (B.y - A.y) * (C.x - A.x);
            ki.Add((ushort)a);
            if (capraz >= 0f) { ki.Add((ushort)b); ki.Add((ushort)c); }
            else { ki.Add((ushort)c); ki.Add((ushort)b); }
        }

        void Yaz(MeshGenerationContext mgc, Texture2D d)
        {
            if (kv.Count >= 3 && ki.Count >= 3)
            {
                var md = mgc.Allocate(kv.Count, ki.Count, d);
                for (int i = 0; i < kv.Count; i++) md.SetNextVertex(kv[i]);
                for (int i = 0; i < ki.Count; i++) md.SetNextIndex(ki[i]);
            }
            kv.Clear();
            ki.Clear();
        }

        void Ciz(MeshGenerationContext mgc)
        {
            float k = kalkma, D = enCok;
            if (k <= 0.001f || doku == null || D < 2f || dg < 2f || dy < 2f) return;
            Profil(k, D, p, h);
            const float r2 = 0.70710678f;
            // n: kat çizgisinden köşeye (sağ alt); t: kat çizgisi boyunca (sağ üst). F: kat çizgisinin ortası.
            Vector2 n = new Vector2(r2, r2), t = new Vector2(r2, -r2), F = kose - n * D;
            kv.Clear();
            ki.Clear();

            // 1) alttaki yaprak: köşe üçgeninin sahnedeki hâli (üstündeki arayüz yazısını örter), uca doğru gölgede
            Vector2 A = F - t * D, B = F + t * D, C = kose + n * 1.5f;
            Ekle(A, A, Gri(1f));
            Ekle(B, B, Gri(1f));
            Ekle(C, C, Gri(1f - 0.22f * k));
            Ucgen(0, 1, 2);
            Yaz(mgc, doku);

            // 2) kalkan köşenin gölgesi: kenar zinciri (alt kenar → uç → sağ kenar) yüksekliğe göre aşağı / sağa kayar; dışında
            //    yumuşak saçak (alfa 0'a iner). Kat çizgisinin uçlarında yükseklik 0: gölge de yok.
            float hN = Mathf.Max(0.001f, h[N]), ga = 0.30f * k;
            Ekle(F, F, Duz(0, ga));
            int E = 2 * N + 1;
            for (int e = 0; e < E; e++)
            {
                int i = e <= N ? e : 2 * N - e;
                float yan = e < N ? -1f : e > N ? 1f : 0f, s = D * i / N;
                Vector2 yer = F + t * (yan * (D - s)) + n * p[i] + new Vector2(0.30f, 0.62f) * h[i];
                Vector2 dis = yan < 0f ? new Vector2(0f, 1f) : yan > 0f ? new Vector2(1f, 0f) : n;
                float a = ga * Mathf.SmoothStep(0f, 1f, h[i] / hN);
                Ekle(yer, yer, Duz(0, a));
                Ekle(yer + dis * (1.5f + 0.55f * h[i]), yer, Duz(0, 0f));
            }
            for (int e = 0; e < E - 1; e++)
            {
                int a0 = 1 + 2 * e, a1 = a0 + 2;
                Ucgen(0, a0, a1);
                Ucgen(a0, a0 + 1, a1 + 1);
                Ucgen(a0, a1 + 1, a1);
            }
            Yaz(mgc, null);

            // 3) kalkan yüz: şeritler kat çizgisine paralel; her şerit izdüşümüne (p) çekilir, dokusu düzkenki yerinden. Katın
            //    yanında hafif koyu bant; iki kenarda 1,2 px saydam saçak.
            int S = M + 3;
            for (int i = 0; i <= N; i++)
            {
                float f = (float)i / N, s = D * f, yari = D - s;
                float bant = Mathf.Sin(Mathf.PI * Mathf.Min(1f, f * 1.3f)), ton = 1f - 0.12f * k * bant * bant;   // sin²: katta keskin çizgi oluşmaz
                for (int j = 0; j < S; j++)
                {
                    float u;
                    byte alfa = 255;
                    if (j == 0) { u = -(yari + 1.2f); alfa = 0; }
                    else if (j == S - 1) { u = yari + 1.2f; alfa = 0; }
                    else u = yari * (2f * (j - 1) / M - 1f);
                    Ekle(F + t * u + n * p[i], F + t * u + n * s, Gri(ton, alfa));
                }
            }
            for (int i = 0; i < N; i++)
                for (int j = 0; j < S - 1; j++)
                {
                    int a0 = i * S + j, b0 = a0 + S;
                    Ucgen(a0, a0 + 1, b0 + 1);
                    Ucgen(a0, b0 + 1, b0);
                }
            Yaz(mgc, doku);

            // 4) parlaklık: kalkan yüz uca doğru ışığa döner (beyaz, uca doğru artan saydamlık)
            int S2 = M + 1;
            for (int i = 0; i <= N; i++)
            {
                float f = (float)i / N, yari = D - D * f;
                float a = 0.20f * k * Mathf.Pow(f, 1.6f);
                for (int j = 0; j < S2; j++)
                {
                    Vector2 yer = F + t * (yari * (2f * j / M - 1f)) + n * p[i];
                    Ekle(yer, yer, Duz(255, a));
                }
            }
            for (int i = 0; i < N; i++)
                for (int j = 0; j < S2 - 1; j++)
                {
                    int a0 = i * S2 + j, b0 = a0 + S2;
                    Ucgen(a0, a0 + 1, b0 + 1);
                    Ucgen(a0, b0 + 1, b0);
                }
            Yaz(mgc, null);
        }
    }

    /// <summary>
    /// Takvim köşesinin kıvrımı (UiKayitlarCanli.cs çağırır: KkvKur, KkvYerles, KkvCanlandir, KkvSifirla). Yeri
    /// yerlesim.json > canli > takvim: x1 / y1 (= px / py) kâğıdın sağ alt köşesi, x0 / y0 kıvrımın en çok uzandığı yer.
    ///  • Ağ (KycKivrimEl) kâğıdı eğer ve gölgeler; takvimin arayüzde çizilen rakamları kâğıtla birlikte kısalsın diye
    ///    çizimin bir kopyası (UiKayitlarYazi.cs > KyzTakvimKosesi) kat çizgisinin ötesini gösteren bir kırpma kabında durur:
    ///    kap kat çizgisine dik döndürülür, içi çizgiye doğru ölçeklenir (kısalma oranı ağınkiyle aynı), en içte ters
    ///    döndürülür (dış döndür · ölçekle · iç döndür). Kalkma 0 iken hepsi gizli.
    ///  • u252: daha sık ve belirgin (~1,5 kat): 9,5–21,5 sn'de bir (eski 14–32; rüzgârlı havada yarısı); kalkma tepesi 0,72–1,3
    ///    (eski 0,55–1) ve kıvrılan üçgen ~%15 büyük. Köşe ~1,3 sn'de yumuşakça kalkar, tepede hafifçe titrer, ~2 sn'de
    ///    yavaşlayarak iner. Her seferinde yüksekliği biraz farklı.
    /// </summary>
    public partial class GameUI
    {
        ScKesit kkvYer;
        VisualElement kkvKok, kkvKirp, kkvOlcek, kkvTers;
        KycKivrimEl kkvAg;
        /// <summary>Kat çizgisinin ortası (tuvalde, px) ve kırpma kabının yarı boyu (px): takvim kopyası bunlara göre hizalanır.</summary>
        Vector2 kkvKat;
        float kkvYari;
        float kkvBas = -100f, kkvSure = 4f, kkvTepe = 1f, kkvSonraki, kkvYazilan = -1f;
        /// <summary>Takvim köşesi kendiliğinden kalksın mı (u253: kapalı).</summary>
        static readonly bool KkvAcik = false;
        readonly float[] kkvP = new float[KycKivrimEl.N + 1], kkvH = new float[KycKivrimEl.N + 1];

        static VisualElement KkvKap(VisualElement ust)
        {
            var e = new VisualElement { pickingMode = PickingMode.Ignore };
            e.style.position = Position.Absolute;
            ust.Add(e);
            return e;
        }

        /// <summary>KycKur'dan: kıvrımın öğeleri alt kapta (yazıların üstünde, şirket rengi katmanlarının altında).</summary>
        void KkvKur(ScKesit yer)
        {
            if (yer == null || !yer.Gecerli || kycAlt == null || kysDoku == null) return;
            kkvYer = yer;
            kkvKok = KkvKap(kycAlt);
            kkvAg = new KycKivrimEl { doku = kysDoku };
            kkvKok.Add(kkvAg);
            kkvKirp = KkvKap(kkvKok);
            kkvKirp.style.overflow = Overflow.Hidden;
            kkvOlcek = KkvKap(kkvKirp);
            kkvTers = KkvKap(kkvOlcek);
            KyzTakvimKosesi(kkvTers);   // KANCA: takvim çiziminin kopyası (rakamlar kâğıtla birlikte kısalır)
            kkvKok.style.opacity = 0f;
            kkvYazilan = 0f;
        }

        /// <summary>KycYerles'ten (ekran boyu değişti): ağın ve kırpma kabının yeri.</summary>
        void KkvYerles(float dg, float dy)
        {
            if (kkvKok == null || kkvYer == null) return;
            var k = kkvYer;
            float g = (k.x1 - k.x0) * dg, y = (k.y1 - k.y0) * dy, pay = Mathf.Max(g, y) * 0.6f;
            float sol = k.x0 * dg - pay, ust = k.y0 * dy - pay;
            kkvKok.style.left = sol;
            kkvKok.style.top = ust;
            kkvKok.style.width = g + 2f * pay;
            kkvKok.style.height = y + 2f * pay;
            // kat çizgisi kenarları köşeden ~1,07 × kenar uzaklıkta keser (u252: 0,66 → 0,76; kıvrılan üçgen ~%15 büyük)
            float D = Mathf.Min(g, y) * 0.76f;
            var kose = new Vector2(k.x1 * dg - sol, k.y1 * dy - ust);
            kkvAg.style.left = 0f;
            kkvAg.style.top = 0f;
            kkvAg.style.width = g + 2f * pay;
            kkvAg.style.height = y + 2f * pay;
            kkvAg.dg = dg;
            kkvAg.dy = dy;
            kkvAg.ex = sol;
            kkvAg.ey = ust;
            kkvAg.kose = kose;
            kkvAg.enCok = D;
            kkvAg.Yenile();

            // kırpma kabı: sol kenarının ortası kat çizgisinin ortasında (F), +45° dönük: yerel x ekseni köşeye bakar
            const float r2 = 0.70710678f;
            Vector2 F = kose - new Vector2(r2, r2) * D;
            kkvKat = new Vector2(sol + F.x, ust + F.y);
            kkvYari = D + 3f;
            foreach (var e in new[] { kkvKirp, kkvOlcek, kkvTers })
            {
                e.style.width = D + 3f;
                e.style.height = 2f * kkvYari;
                e.style.left = 0f;
                e.style.top = 0f;
                e.style.transformOrigin = new TransformOrigin(0f, kkvYari, 0f);
            }
            kkvKirp.style.left = F.x;
            kkvKirp.style.top = F.y - kkvYari;
            kkvKirp.style.rotate = new Rotate(new Angle(45f, AngleUnit.Degree));
            kkvTers.style.rotate = new Rotate(new Angle(-45f, AngleUnit.Degree));
            kkvYazilan = -1f;
            KkvYaz(kkvAg.Kalkma);
        }

        /// <summary>Kalkmanın zamana göre biçimi (u: 0–1 → 0–1): yumuşak kalkış, tepede hafif titreme, yavaşlayarak iniş.</summary>
        static float KkvEgri(float u)
        {
            if (u <= 0f || u >= 1f) return 0f;
            if (u < 0.32f) return Mathf.SmoothStep(0f, 1f, u / 0.32f);
            if (u < 0.48f) return 1f - 0.10f * Mathf.Sin((u - 0.32f) / 0.16f * Mathf.PI);
            float v = (u - 0.48f) / 0.52f;
            return 1f - v * v * v * (v * (6f * v - 15f) + 10f);
        }

        /// <summary>Kalkmayı ağa ve yazı kopyasına yazar (yalnız değişince).</summary>
        void KkvYaz(float k)
        {
            if (kkvKok == null || kkvAg == null) return;
            if (k < 0.002f) k = 0f;
            if (Mathf.Abs(k - kkvYazilan) < 0.0005f) return;
            kkvYazilan = k;
            kkvAg.Kalkma = k;
            kkvKok.style.opacity = k > 0f ? 1f : 0f;
            if (k <= 0f) return;
            float oran = KycKivrimEl.Profil(k, kkvAg.enCok, kkvP, kkvH);
            kkvOlcek.style.scale = new Scale(new Vector3(oran, 1f, 1f));
        }

        /// <summary>KycCanlandir'dan her adımda: zamanı gelince köşe bir kez kalkıp iner.</summary>
        void KkvCanlandir(float simdi, float ruzgar)
        {
            if (kkvKok == null) return;
            // u253: takvim sayfasının kalkması kapalı (oyuncu istemedi); açmak için KkvAcik = true
            if (!KkvAcik) { KkvYaz(0f); return; }
            if (simdi >= kkvSonraki)
            {
                var r = kycRastgele ?? new System.Random();
                kkvBas = simdi;
                kkvSure = 3.4f + (float)r.NextDouble() * 1.6f;
                kkvTepe = 0.72f + 0.58f * (float)r.NextDouble();   // u252: 0,55–1 → 0,72–1,3
                kkvSonraki = simdi + kkvSure + (9.5f + (float)r.NextDouble() * 12f) * (ruzgar >= 0.3f ? 0.5f : 1f);   // u252: 14–32 sn → 9,5–21,5 sn
            }
            KkvYaz(kkvTepe * KkvEgri((simdi - kkvBas) / Mathf.Max(0.1f, kkvSure)));
        }

        /// <summary>Ekran yeni açıldı: ilk kıvrım birkaç saniye sonra.</summary>
        void KkvBekle(float simdi)
        {
            var r = kycRastgele ?? new System.Random();
            kkvBas = -100f;
            kkvSonraki = simdi + 3.5f + (float)r.NextDouble() * 4.5f;
            KkvYaz(0f);
        }

        /// <summary>KycSifirla'dan: öğeler ekranla birlikte gitti.</summary>
        void KkvSifirla()
        {
            kkvYer = null;
            kkvKok = kkvKirp = kkvOlcek = kkvTers = null;
            kkvAg = null;
            kkvBas = -100f;
            kkvSonraki = 0f;
            kkvYazilan = -1f;
        }
    }
}
