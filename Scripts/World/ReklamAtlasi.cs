using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Bütün reklam afişleri tek dokuda (<see cref="ReklamPanolari"/> kullanır). 32 göz × 3 biçim (yatay 2:1, dikey 2:3, şerit 8:1).
    /// <see cref="MarkaDokusu"/> ile aynı yol: görünmez bir UIDocument, PanelSettings.targetTexture ile ara dokuya çizilir, birkaç kare
    /// sonra mipmap'li son dokuya kopyalanır, belge ve ara doku atılır. Son doku hep aynı nesne; yenilenirken eski afişler görünür.
    /// Afişin kenarına değen her şey düz renk ya da boydan boya banttır: panonun oranı afişinkinden farklıysa gölgelendirici kenar
    /// pikselini uzatır, afiş ezilmez.
    /// Doluluk (u422): çizim yayınlanmadan ölçülür. Panel boş çıktıysa beklenir, sonra baştan denenir; yine boş kalan göz yazısız yedek
    /// afişle (<see cref="YedekCiz"/>) doldurulur. Oyun sürerken doku birkaç saniyede bir yoklanır: içeriği silindiyse yeniden çizilir.
    /// Oyuncunun ve rakiplerin kartı armayla, ötekiler Resources/UI/Arma simgeleriyle. Gerçek marka yok.
    /// </summary>
    public class ReklamAtlasi : MonoBehaviour
    {
        public enum Bicim { Yatay, Dikey, Serit }

        public const int RakipGozu = 4, DukkanGozu = 12, GenelGozu = 14;
        public const int SenIlk = 0, RakipIlk = 1, DukkanIlk = RakipIlk + RakipGozu, GenelIlk = DukkanIlk + DukkanGozu, Kiralik = GenelIlk + GenelGozu;
        /// <summary>Göz sayısı (32).</summary>
        public const int Goz = Kiralik + 1;

        const int Boy = 2048;               // panel birimi; doku bunun Olcek katı
        const float Pay = 2.5f;             // komşu afişten renk sızmasın (panel birimi)
        // Bu düzen ReklamPano.shader > Dilim'de de yazılı: birlikte değişir. Biçim başına göz ölçüsü, satırdaki göz sayısı ve ilk satırın yeri. Yatay 4 satır (512), dikey 3 (768), şerit 8 (512): toplam 1792
        static readonly int[] GozEn = { 256, 170, 512 }, GozBoy = { 128, 256, 64 }, Satirda = { 8, 12, 4 }, IlkY = { 0, 512, 1280 };

        struct Afis
        {
            public string ad, soz;
            public Color vurgu;
            public string simge;
            public bool armali;
            public ArmaVeri arma;
            public int duzen;                // 0 krem zemin + alt bant, 1 renkli zemin, 2 renkli blok + krem
        }

        static readonly Color Krem = new Color(0.965f, 0.925f, 0.835f), Koyu = new Color(0.22f, 0.17f, 0.26f);

        RenderTexture son, ara;
        PanelSettings panel;
        UIDocument belge;
        Coroutine cizim;
        bool cizildi, hazir, hataYazildi, tekrar, yoklaniyor;
        float tekrarZamani, yoklamaZamani;
        readonly bool[] bos = new bool[3 * Goz];
        const int EnCokDeneme = 4;
        const float YoklamaArasi = 4f;      // sn
        Shop[] dukkanlar;
        float olcek = 1.5f;
        readonly List<Yazi> yazilar = new List<Yazi>();

        struct Yazi { public Label l; public float en, boy, enKucuk, enBuyuk; public int satir; }

        public Texture Doku => son;
        /// <summary>En az bir kez çizildi.</summary>
        public bool Hazir => hazir;
        /// <summary>Hiç çizilmedi ya da doku belleği düştü (ekran kartı sıfırlandı).</summary>
        public bool YenilemeGerek => cizim == null &&
            (!cizildi || (tekrar && Time.unscaledTime >= tekrarZamani) || (hazir && (son == null || !son.IsCreated())));
        /// <summary>Kaç kez yayınlandı (0: henüz hiç).</summary>
        public int Surum { get; private set; }
        /// <summary>Son yayında: panelden boş çıktığı için yedek afişle doldurulan ve ona rağmen boş ölçülen afiş sayısı, deneme sayısı.</summary>
        public int YedekSay { get; private set; }
        public int BosSay { get; private set; }
        public int Deneme { get; private set; }

        /// <summary>Panonun göstereceği afiş gerçekten çizili mi.</summary>
        public bool Dolu(int bicim, int goz) => hazir && !bos[bicim * Goz + goz];

        /// <summary>Panonun en / boy oranına en yakın biçim.</summary>
        public static Bicim BicimSec(float oran) => oran < 1.1f ? Bicim.Dikey : oran < 4f ? Bicim.Yatay : Bicim.Serit;

        static Rect GozYeri(int bicim, int goz) =>
            new Rect(goz % Satirda[bicim] * GozEn[bicim], IlkY[bicim] + goz / Satirda[bicim] * GozBoy[bicim], GozEn[bicim], GozBoy[bicim]);

        // ---------------------------------------------------------------- çizim akışı

        /// <summary>Atlası yeniden çizer (birkaç kare sürer).</summary>
        public void Ciz(Shop[] secilen)
        {
            dukkanlar = secilen;
            if (!isActiveAndEnabled) { cizildi = false; return; }
            if (!tekrar) Deneme = 0;
            tekrar = false;
            if (cizim != null) { StopCoroutine(cizim); Kapat(); }
            cizildi = true;
            cizim = StartCoroutine(CizAkisi());
        }

        void OnDisable()
        {
            if (cizim == null) return;       // nesne kapanınca eş yordam durur: açılınca yeniden çizilsin
            StopCoroutine(cizim);
            Kapat();
            cizildi = false;
            tekrar = false;
        }

        void OnDestroy()
        {
            Kapat();
            if (son != null) { son.Release(); Destroy(son); }
        }

        IEnumerator CizAkisi()
        {
            if (son == null)
            {
                olcek = GrafikKalitesi.Seviye == GrafikKalitesi.Dusuk || SystemInfo.maxTextureSize < 4096 ? 1f : 1.5f;
                son = DokuYap("Reklam atlası", true);   // dil:yok
            }
            Deneme++;
            ara = DokuYap("Reklam atlası (ara)", false);   // dil:yok
            BelgeYap();
            for (int i = 0; i < 5 && belge.rootVisualElement == null; i++) yield return null;
            var kok = belge.rootVisualElement;
            bool kuruldu = kok != null;
            if (kuruldu)
            {
                try { Diz(kok); }
                catch (Exception ex)
                {
                    if (!hataYazildi) Debug.LogError($"Reklam atlası çizilemedi: {ex.GetType().Name}: {ex.Message}\n{ex.StackTrace}");
                    hataYazildi = true;
                    kuruldu = false;
                }
            }
            if (kuruldu)
            {
                // MarkaDokusu ile aynı sıra: düzen otursun, yazılar sığdırılsın, panel ara dokuya çizilsin
                yield return null;
                yield return null;
                foreach (var y in yazilar) Sigdir(y);
                // panel gerçekten çizilene dek (yükleme, odak kaybı ya da kamerasız karelerde gecikebilir)
                for (int tur = 0; tur < 6; tur++)
                {
                    for (int i = 0; i < 8; i++) yield return null;
                    if (Olc(ara) == 0) break;
                }
            }
            int eksik = kuruldu ? Olc(ara) : 3 * Goz;
            if (eksik > 0 && Deneme < EnCokDeneme)
            {
                // eski afişler görünmeye devam eder; belge atılır, biraz sonra baştan
                Kapat();
                tekrar = true;
                tekrarZamani = Time.unscaledTime + Deneme;
                yield break;
            }
            Aktar(eksik);
            Kapat();
        }

        void Kapat()
        {
            cizim = null;
            yazilar.Clear();
            if (belge != null) { belge.gameObject.SetActive(false); Destroy(belge.gameObject); belge = null; }
            if (panel != null) { panel.targetTexture = null; Destroy(panel); panel = null; }
            if (ara != null) { ara.Release(); Destroy(ara); ara = null; }
        }

        /// <summary>Ara dokuyu yayınlar; eksik: ara dokuda boş kalan afiş (hepsi boşsa yalnız yedekler çizilir).</summary>
        void Aktar(int eksik)
        {
            var once = RenderTexture.active;
            if (!son.IsCreated()) son.Create();
            if (eksik < 3 * Goz)
            {
                if (MarkaDokusu.DikeyCevir) Graphics.Blit(ara, son, new Vector2(1f, -1f), new Vector2(0f, 1f));
                else Graphics.Blit(ara, son);
            }
            YedekSay = eksik;
            if (eksik > 0) YedekCiz(eksik >= 3 * Goz);
            son.GenerateMips();
            RenderTexture.active = once;
            BosSay = Olc(son);
            hazir = true;
            Surum++;
            yoklamaZamani = Time.unscaledTime + YoklamaArasi;
            if (eksik > 0) Debug.LogWarning($"Kurye Tycoon · reklam atlası: {Deneme} denemede {eksik} afiş panelden boş çıktı, yedek afiş çizildi.");
        }

        // ---------------------------------------------------------------- doluluk

        const int OlcuBoy = 256;            // ölçüm dokusu: en küçük afiş 64 × 8 piksel

        /// <summary>Dokuyu küçültüp okur, tek renk kalan afişleri <see cref="bos"/>'a yazar ve sayar.</summary>
        int Olc(RenderTexture kaynak)
        {
            if (kaynak == null || !kaynak.IsCreated()) { for (int i = 0; i < bos.Length; i++) bos[i] = true; return bos.Length; }
            var once = RenderTexture.active;
            var kucuk = RenderTexture.GetTemporary(OlcuBoy, OlcuBoy, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Default);
            if (kaynak == ara && MarkaDokusu.DikeyCevir) Graphics.Blit(kaynak, kucuk, new Vector2(1f, -1f), new Vector2(0f, 1f));
            else Graphics.Blit(kaynak, kucuk);
            RenderTexture.active = kucuk;
            var oku = new Texture2D(OlcuBoy, OlcuBoy, TextureFormat.RGBA32, false);
            oku.ReadPixels(new Rect(0f, 0f, OlcuBoy, OlcuBoy), 0, 0, false);
            RenderTexture.active = once;
            RenderTexture.ReleaseTemporary(kucuk);
            int n = BosSayisi(oku.GetPixels32(), OlcuBoy, bos);
            Destroy(oku);
            return n;
        }

        /// <summary>Afişin iç bölümünde renk değişmiyorsa boştur (her afişte en az bant, daire ya da blok vardır). p: alt satırdan başlar.</summary>
        static int BosSayisi(Color32[] p, int boy, bool[] sonuc)
        {
            int n = 0;
            float k = boy / (float)Boy;
            for (int b = 0; b < 3; b++)
                for (int g = 0; g < Goz; g++)
                {
                    var y = GozYeri(b, g);
                    int x0 = Mathf.CeilToInt(y.x * k + 0.5f), x1 = Mathf.FloorToInt(y.xMax * k - 0.5f);
                    int y0 = Mathf.CeilToInt((Boy - y.yMax) * k + 0.5f), y1 = Mathf.FloorToInt((Boy - y.y) * k - 0.5f);
                    int enAz = 255 * 3, enCok = 0;
                    for (int j = y0; j < y1; j++)
                        for (int i = x0; i < x1; i++)
                        {
                            var c = p[j * boy + i];
                            int t = c.r + c.g + c.b;
                            if (t < enAz) enAz = t;
                            if (t > enCok) enCok = t;
                        }
                    bool bosMu = enCok - enAz < 24;
                    if (sonuc != null) sonuc[b * Goz + g] = bosMu;
                    if (bosMu) n++;
                }
            return n;
        }

        /// <summary>
        /// Yayındaki dokunun içeriği duruyor mu (ReklamPanolari saniyede bir çağırır; kendisi 4 sn'de bir bakar). Doku nesnesi sağlam
        /// göründüğü hâlde içeriği silinebilir (ekran kartı değişimi, uyku, editörde yeniden yükleme). Okuma ekran kartını bekletmez.
        /// </summary>
        public void Yokla()
        {
            if (!hazir || cizim != null || tekrar || yoklaniyor || Time.unscaledTime < yoklamaZamani) return;
            yoklamaZamani = Time.unscaledTime + YoklamaArasi;
            if (son == null || !son.IsCreated() || !SystemInfo.supportsAsyncGPUReadback) return;
            int mip = 3, boy = son.width >> mip;          // 3072 → 384, 2048 → 256
            int surum = Surum;
            yoklaniyor = true;
            UnityEngine.Rendering.AsyncGPUReadback.Request(son, mip, TextureFormat.RGBA32, istek =>
            {
                if (this == null) return;
                yoklaniyor = false;
                if (istek.hasError || surum != Surum || cizim != null) return;
                var veri = istek.GetData<Color32>();
                if (veri.Length < boy * boy) return;
                int n = BosSayisi(veri.ToArray(), boy, null);
                if (n <= BosSay) return;
                Debug.LogWarning($"Kurye Tycoon · reklam atlası: dokunun içeriği silinmiş ({n} afiş boş), yeniden çiziliyor.");
                cizildi = false;
            });
        }

        // ---------------------------------------------------------------- yedek afiş

        /// <summary>Panel çizemediyse: afişin zemini, bandı ve simgesi doğrudan dokuya çizilir (yazısız). hepsi değilse yalnız boş gözler.</summary>
        void YedekCiz(bool hepsi)
        {
            Afis[] genel = GenelAfisler();
            RenderTexture.active = son;
            GL.PushMatrix();
            GL.LoadPixelMatrix(0f, Boy, Boy, 0f);          // panel gibi: sol üst köşe (0, 0)
            if (hepsi) GL.Clear(true, true, Krem.linear);
            for (int g = 0; g < Goz; g++)
            {
                Afis a;
                try { a = Al(g, genel); }
                catch (Exception) { a = genel[g % genel.Length]; }
                for (int b = 0; b < 3; b++)
                {
                    if (!hepsi && !bos[b * Goz + g]) continue;
                    var y = GozYeri(b, g);
                    bool renkli = a.duzen == 1;
                    Dolgu(y, renkli ? a.vurgu : Krem);
                    float s = Mathf.Min(y.width, y.height) * 0.72f;
                    var orta = new Rect(y.center.x - s * 0.5f, y.center.y - s * 0.5f, s, s);
                    Dolgu(new Rect(y.x, y.yMax - y.height * 0.1f, y.width, y.height * 0.1f), renkli ? Krem : a.vurgu);
                    var doku = a.armali ? null : UiArma.SimgeDokusu(Array.IndexOf(UiArma.Simgeler, a.simge));
                    if (doku != null) Resim(orta, doku, renkli ? Krem : a.vurgu);
                    else Dolgu(new Rect(orta.x + s * 0.2f, orta.y + s * 0.2f, s * 0.6f, s * 0.6f), renkli ? Krem : a.vurgu);
                }
            }
            GL.PopMatrix();
        }

        static void Dolgu(Rect r, Color c) => Resim(r, Texture2D.whiteTexture, c);

        // Graphics.DrawTexture rengi iki katıyla çarpar: (0,5; 0,5; 0,5; 0,5) dokunun kendisi
        static void Resim(Rect r, Texture t, Color c) =>
            Graphics.DrawTexture(r, t, new Rect(0f, 0f, 1f, 1f), 0, 0, 0, 0, new Color(c.r * 0.5f, c.g * 0.5f, c.b * 0.5f, 0.5f));

        RenderTexture DokuYap(string adi, bool sonMu)
        {
            int b = Mathf.RoundToInt(Boy * olcek);
            // Ara doku: yuvarlak köşe kırpması için şablon (24 bit derinlik)
            var rt = new RenderTexture(b, b, sonMu ? 0 : 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Default)
            {
                name = adi,
                hideFlags = HideFlags.DontSave,
                useMipMap = sonMu,
                autoGenerateMips = false,
                filterMode = sonMu ? FilterMode.Trilinear : FilterMode.Bilinear,
                anisoLevel = sonMu ? 4 : 0,
                wrapMode = TextureWrapMode.Clamp,
            };
            rt.Create();
            return rt;
        }

        void BelgeYap()
        {
            panel = ScriptableObject.CreateInstance<PanelSettings>();
            panel.name = "Reklam atlası paneli";   // dil:yok
            panel.hideFlags = HideFlags.DontSave;
            panel.scaleMode = PanelScaleMode.ConstantPixelSize;
            panel.scale = olcek;
            panel.sortingOrder = -1001;
            panel.clearColor = true;
            panel.colorClearValue = Krem;
            panel.targetTexture = ara;
            panel.SetScreenToPanelSpaceFunction(_ => new Vector2(float.NaN, float.NaN));   // ekrandaki fareyi görmesin
            var tema = Resources.Load<ThemeStyleSheet>("UI/Arayuz/Tema");   // dil:yok
            if (tema != null) panel.themeStyleSheet = tema;
            var go = new GameObject("Reklam atlası belgesi");
            go.SetActive(false);
            go.transform.SetParent(transform, false);
            belge = go.AddComponent<UIDocument>();
            belge.panelSettings = panel;
            go.SetActive(true);
        }

        // ---------------------------------------------------------------- reklam metinleri

        static Color R(float r, float g, float b) => new Color(r, g, b);

        static Afis Genel(string ad, string soz, string simge, Color vurgu, int duzen) =>
            new Afis { ad = ad, soz = soz, simge = simge, vurgu = vurgu, duzen = duzen };

        /// <summary>Uydurma markalar. Her çizimde kurulur: dil değişince metinler de değişir.</summary>
        static Afis[] GenelAfisler() => new[]
        {
            Genel(Dil.L("Fincan Kahve"), Dil.L("Güne bir fincan mola"), "kupa", R(0.55f, 0.34f, 0.24f), 2),
            Genel(Dil.L("Dost Pati"), Dil.L("Mamalar burada, kuyruklar havada"), "pati", R(0.90f, 0.55f, 0.27f), 0),
            Genel(Dil.L("Filiz Bahçe"), Dil.L("Balkonuna bahar gelsin"), "yaprak", R(0.36f, 0.56f, 0.35f), 1),
            Genel(Dil.L("Kapı Komşu Emlak"), Dil.L("Aradığın ev bir sokak ötede"), "ev", R(0.72f, 0.33f, 0.29f), 2),
            Genel(Dil.L("Pırıl Mücevher"), Dil.L("Işıltın hep seninle"), "elmas", R(0.41f, 0.36f, 0.60f), 1),
            Genel(Dil.L("Rota Tatil"), Dil.L("Valizini hazırla, gerisi bizde"), "kagit_ucak", R(0.27f, 0.56f, 0.68f), 0),
            Genel(Dil.L("Günebakan Enerji"), Dil.L("Çatın çalışsın, faturan küçülsün"), "gunes", R(0.88f, 0.65f, 0.21f), 2),
            Genel(Dil.L("Pedal Bisiklet"), Dil.L("Trafiği geç, şehri gör"), "bisiklet", R(0.24f, 0.55f, 0.50f), 0),
            Genel(Dil.L("Kıvılcım Elektronik"), Dil.L("Şarjın bitmesin, keyfin kaçmasın"), "simsek", R(0.25f, 0.33f, 0.55f), 1),
            Genel(Dil.L("Mavi Hat"), Dil.L("Uzaklar bir telefon kadar yakın"), "dunya", R(0.25f, 0.47f, 0.73f), 2),
            Genel(Dil.L("Siper Sigorta"), Dil.L("Sen yola bak, aklın kalmasın"), "kalkan", R(0.34f, 0.43f, 0.50f), 0),
            Genel(Dil.L("Tıkır Saat"), Dil.L("Zamanın tadını çıkar"), "kronometre", R(0.63f, 0.28f, 0.37f), 1),
            Genel(Dil.L("Perde Arası Sineması"), Dil.L("Bu akşam ışıklar sönüyor"), "yildiz", R(0.47f, 0.26f, 0.45f), 2),
            Genel(Dil.L("Köz Ocakbaşı"), Dil.L("Ateşin başında yerin hazır"), "alev", R(0.80f, 0.37f, 0.22f), 1),
        };

        static string RakipSozu(int i) =>
            i == 0 ? Dil.L("Dakikalar içinde kapında") : i == 1 ? Dil.L("Özenle taşır, gülerek getirir") : i == 2 ? Dil.L("Cebini yormayan teslimat") : Dil.L("Şehrin yeni kuryesi");

        static Afis DukkanAfisi(Shop s, int i)
        {
            string simge, soz;
            if (s.def.eczane) { simge = "kalp"; soz = Dil.L("Sağlığın için yanı başında"); }
            else if (s.def.isMarket) { simge = "canta"; soz = Dil.L("Dolabın boşsa biz varız"); }
            else if (s.def.hotFood)
            {
                string ad = s.Name.ToLowerInvariant();
                simge = ad.Contains("burger") ? "burger" : ad.Contains("pizza") ? "pizza" : "catal_bicak";
                soz = Dil.L("Sıcak sıcak, tam vaktinde");
            }
            else if (s.Name.ToLowerInvariant().Contains("sushi")) { simge = "catal_bicak"; soz = Dil.L("Bir mola hepimize iyi gelir"); }
            else { simge = "kupa"; soz = Dil.L("Bir mola hepimize iyi gelir"); }
            return new Afis { ad = s.Name, soz = soz, simge = simge, vurgu = Yumusat(s.def.color), duzen = i % 3 };
        }

        /// <summary>Çok açık ya da çok parlak dükkân rengi krem üstünde kaybolmasın.</summary>
        static Color Yumusat(Color c)
        {
            Color.RGBToHSV(c, out float h, out float s, out float v);
            c = Color.HSVToRGB(h, Mathf.Min(s, 0.75f), Mathf.Clamp(v, 0.3f, s < 0.15f ? 0.45f : 0.88f));
            c.a = 1f;
            return c;
        }

        Afis Al(int goz, Afis[] genel)
        {
            if (goz == Kiralik) return Genel(Dil.L("BU PANO KİRALIK"), Dil.L("Senin reklamın da burada görünsün"), "pin", R(0.45f, 0.40f, 0.48f), 0);
            if (goz >= GenelIlk) return genel[goz - GenelIlk];
            if (goz >= DukkanIlk)
            {
                var s = dukkanlar != null && goz - DukkanIlk < dukkanlar.Length ? dukkanlar[goz - DukkanIlk] : null;
                return s != null && s.def != null ? DukkanAfisi(s, goz) : genel[(goz - DukkanIlk) % genel.Length];
            }
            if (goz >= RakipIlk)
            {
                int i = goz - RakipIlk;
                var r = RivalCompany.I != null ? RivalCompany.I.RakipAt(i) : null;
                if (r == null) return genel[i % genel.Length];
                var v = new ArmaVeri { simge = -1, desen = 0, ana = Krem, ikincil = r.renk, simgeRenk = Koyu, ad = r.ad };
                return new Afis { ad = r.ad, soz = RakipSozu(i), vurgu = U.A(r.renk, 1f), armali = true, arma = v, duzen = 1 };
            }
            return new Afis { ad = CompanyProfile.Name, soz = Dil.L("Siparişin emin ellerde"), vurgu = U.A(CompanyProfile.Primary, 1f), armali = true, arma = ArmaVeri.Simdiki, duzen = 0 };
        }

        // ---------------------------------------------------------------- afiş düzeni

        void Diz(VisualElement kok)
        {
            yazilar.Clear();
            kok.pickingMode = PickingMode.Ignore;
            var font = UITheme.UIFont;
            if (font != null) kok.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(font));
            Yerlestir(kok, new Rect(0f, 0f, Boy, Boy));
            var genel = GenelAfisler();
            for (int g = 0; g < Goz; g++)
            {
                var a = Al(g, genel);
                for (int b = 0; b < 3; b++) Kart(kok, GozYeri(b, g), (Bicim)b, a);
            }
        }

        static void Yerlestir(VisualElement e, Rect r)
        {
            e.style.position = Position.Absolute;
            e.style.left = r.x; e.style.top = r.y; e.style.width = r.width; e.style.height = r.height;
        }

        static VisualElement Kutu(VisualElement ust, Rect r, Color renk)
        {
            var e = new VisualElement { pickingMode = PickingMode.Ignore };
            Yerlestir(e, r);
            renk.a = 1f;
            e.style.backgroundColor = renk;
            ust.Add(e);
            return e;
        }

        void Kart(VisualElement kok, Rect yer, Bicim b, Afis a)
        {
            bool renkli = a.duzen == 1;
            var zemin = renkli ? a.vurgu : Krem;
            var k = Kutu(kok, yer, zemin);
            k.style.overflow = Overflow.Hidden;
            Rect simge, ad, soz, blok, bant;
            if (b == Bicim.Yatay)
            {
                blok = new Rect(0f, 0f, 84f, 128f); bant = new Rect(0f, 117f, 256f, 11f);
                simge = new Rect(8f, 26f, 68f, 68f);
                ad = new Rect(90f, 6f, 160f, 62f); soz = new Rect(90f, 68f, 160f, 48f);
            }
            else if (b == Bicim.Dikey)
            {
                blok = new Rect(0f, 0f, 170f, 118f); bant = new Rect(0f, 243f, 170f, 13f);
                simge = new Rect(40f, 14f, 90f, 90f);
                ad = new Rect(6f, 120f, 158f, 64f); soz = new Rect(6f, 185f, 158f, 56f);
            }
            else
            {
                blok = new Rect(0f, 0f, 76f, 64f); bant = new Rect(0f, 58f, 512f, 6f);
                simge = new Rect(15f, 8f, 46f, 46f);
                ad = new Rect(86f, 6f, 206f, 50f); soz = new Rect(302f, 6f, 200f, 50f);
            }
            if (a.duzen == 0) Kutu(k, bant, a.vurgu);
            if (a.duzen == 2) Kutu(k, blok, a.vurgu);
            if (a.armali)
            {
                var arma = UiArma.Kur(k);
                Yerlestir(arma, simge);
                float kose = simge.width * 0.22f;
                arma.style.borderTopLeftRadius = kose; arma.style.borderTopRightRadius = kose;
                arma.style.borderBottomLeftRadius = kose; arma.style.borderBottomRightRadius = kose;
                UiArma.Boya(arma, a.arma);
            }
            else
            {
                // düzen 0: renkli daire + krem simge · 1: krem daire + renkli simge · 2: renkli blokta büyük krem simge
                var daire = Kutu(k, simge, a.duzen == 1 ? Krem : a.vurgu);
                float yari = simge.width * 0.5f;
                daire.style.borderTopLeftRadius = yari; daire.style.borderTopRightRadius = yari;
                daire.style.borderBottomLeftRadius = yari; daire.style.borderBottomRightRadius = yari;
                var doku = UiArma.SimgeDokusu(Array.IndexOf(UiArma.Simgeler, a.simge));
                if (doku != null)
                {
                    var s = new VisualElement { pickingMode = PickingMode.Ignore };
                    float tas = a.duzen == 2 ? simge.width * 0.12f : 0f;       // resimde simge ortadaki %70'te
                    Yerlestir(s, new Rect(-tas, -tas, simge.width + 2f * tas, simge.height + 2f * tas));
                    s.style.backgroundImage = new StyleBackground(doku);
                    s.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
                    s.style.unityBackgroundImageTintColor = a.duzen == 1 ? a.vurgu : Krem;
                    daire.Add(s);
                }
            }
            var renk = Okunur(zemin);
            var hiza = b == Bicim.Dikey ? TextAnchor.MiddleCenter : TextAnchor.MiddleLeft;
            YaziEkle(k, a.ad, ad, renk, hiza, true, 9f, b == Bicim.Serit ? 38f : 40f, b == Bicim.Serit ? 1 : 2);
            YaziEkle(k, a.soz, soz, renk, hiza, false, 8f, b == Bicim.Serit ? 20f : 21f, b == Bicim.Serit ? 2 : 3);
        }

        void YaziEkle(VisualElement ust, string metin, Rect r, Color renk, TextAnchor hiza, bool kalin, float enKucuk, float enBuyuk, int satir)
        {
            metin = (metin ?? "").Trim();
            if (metin.Length == 0) return;
            var l = new Label(metin) { pickingMode = PickingMode.Ignore };
            if (kalin) U.Kalinlastir(l);
            Yerlestir(l, r);
            l.style.color = renk;
            l.style.marginLeft = 0; l.style.marginRight = 0; l.style.marginTop = 0; l.style.marginBottom = 0;
            l.style.paddingLeft = 0; l.style.paddingRight = 0; l.style.paddingTop = 0; l.style.paddingBottom = 0;
            l.style.whiteSpace = satir > 1 ? WhiteSpace.Normal : WhiteSpace.NoWrap;
            l.style.overflow = Overflow.Hidden;
            l.style.unityTextAlign = hiza;
            l.style.fontSize = enBuyuk;
            ust.Add(l);
            yazilar.Add(new Yazi { l = l, en = r.width, boy = r.height, enKucuk = enKucuk, enBuyuk = enBuyuk, satir = satir });
        }

        /// <summary>Kutuya sığan en büyük boy: en uzun sözcük bir satıra, bütün metin izin verilen satır sayısına sığmalı.</summary>
        static void Sigdir(Yazi y)
        {
            var l = y.l;
            if (l == null || l.panel == null) return;
            float simdi = l.resolvedStyle.fontSize;
            if (!(simdi > 0f)) return;
            float Olc(string s) => l.MeasureTextSize(s, 0f, VisualElement.MeasureMode.Undefined, 0f, VisualElement.MeasureMode.Undefined).x / simdi;
            float tam = Olc(l.text), sozcuk = tam;
            if (y.satir > 1)
            {
                sozcuk = 0f;
                foreach (var s in l.text.Split(' ')) if (s.Length > 0) sozcuk = Mathf.Max(sozcuk, Olc(s));
            }
            if (!(tam > 0f) || !(sozcuk > 0f)) return;
            float boy = y.enBuyuk;
            for (; boy > y.enKucuk; boy -= 0.5f)
            {
                if (sozcuk * boy > y.en * 0.97f) continue;
                float satir = tam * boy <= y.en * 0.97f ? 1f : Mathf.Ceil(tam * boy / y.en * 1.15f);      // kırılan satır tam dolmaz
                if (satir <= y.satir && satir * boy * 1.25f <= y.boy) break;
            }
            l.style.fontSize = boy;
        }

        static Color Okunur(Color zemin) => 0.2126f * zemin.r + 0.7152f * zemin.g + 0.0722f * zemin.b > 0.52f ? Koyu : Krem;
    }
}
