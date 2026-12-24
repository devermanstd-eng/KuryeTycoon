using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Hedef şehrin havası: bulutlar, yağmur, kar, dolu, yaprak, sis, şimşek, gökkuşağı. Yoğunlukları <see cref="HedefHava"/> verir,
    /// modeller <see cref="HavaModelleri"/>'nde, hareket ve boya gölgelendiricide (Resources/Gorsel/HavaVfx.hlsl).
    ///  • Taneler: her tür tek mesh (yüzlerce kopya) ve tek çizim çağrısı. Çizim kopyaları derinlik katmanıdır (kutu boyu 4..512
    ///    kare); görüşe uyan 2-3 katman devrededir, yakınlaşıp uzaklaşınca ekrandaki sıklık aynı kalır.
    ///  • Bulutlar: 20 biçim, üç ayrıntı düzeyi. Doğar, süzülür, biçim değiştirir, dağılır. Kamera alçalınca saydamlaşır, sokakta yalnız
    ///    gölgesi kalır. Gölge küçük bir dokuya basılıp ekranda çarpılır (HavaGolge.shader): her uzaklıkta, gölge haritasından bağımsız.
    ///  • Sıçrama, halka, dolu ve saçak damlası yer / çatı yüksekliğini iki dokudan okur (arazi: işlemciden bir kez, binalar: ekran
    ///    kartında bir kez).
    /// Hedef şehir ya da hava efektleri kapalıyken hiçbir şey çizmez (<see cref="Ciziyor"/> false): eski Hava3D ve WeatherFx çalışır.
    /// </summary>
    [DefaultExecutionOrder(300)]      // MapCamera'dan sonra: yağış kameranın bu karedeki yerine göre
    public class HavaVfx : MonoBehaviour
    {
        public static HavaVfx I { get; private set; }

        /// <summary>Hedef şehirde hava bu sistemde: eski Hava3D ve WeatherFx'in bulutu, yağışı, yaprağı ve rüzgâr çizgisi susar.</summary>
        public static bool Ciziyor => I != null && !I.bozuk && HedefHava.Acik && WeatherFx.Enabled && Gorsel3D.Active;

        /// <summary>Bulutların yere düşen gölgesi (HedefToon'daki gürültü lekesi yerine gerçek bulut biçimi).</summary>
        public static bool GolgeAcik = true;

        const float BulutAz = 9f, BulutCok = 13f;      // bulut tabanının yüksekliği (kare)
        const float Pay = 30f;                          // haritaların ve bulutların şehir dışına taşması
        const int KatmanAz = 2, KatmanCok = 9;          // kutu 2^2 .. 2^9

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null) return;
            var go = new GameObject("Hava (hedef şehir)");
            DontDestroyOnLoad(go);
            go.AddComponent<HavaVfx>();
        }

        // ================================================================ taneler

        class Tane
        {
            public Mesh mesh;
            public Material mat;
            public int kopya;                // en çok kopya (miktar 1'de)
            public float kutuAz, kutuCok;    // hangi katmanlarda
            public Matrix4x4[] dizi;
        }

        Tane yagmur, damla, tac, halka, sacak, kristal, topak, topakUzak, tipi, dolu, yaprak, cicek, kagit, ruzgar, sicak;

        static readonly int TurId = Shader.PropertyToID("_Tur"), MiktarId = Shader.PropertyToID("_Miktar"), SaydamId = Shader.PropertyToID("_Saydam"),
            HizId = Shader.PropertyToID("_Hiz"), YatikId = Shader.PropertyToID("_Yatik"), BoyId = Shader.PropertyToID("_Boy"),
            PikselAzId = Shader.PropertyToID("_PikselAz"), PikselCokId = Shader.PropertyToID("_PikselCok"), YalpaId = Shader.PropertyToID("_Yalpa"),
            RenkId = Shader.PropertyToID("_Renk"), Renk2Id = Shader.PropertyToID("_Renk2"), CakmaId = Shader.PropertyToID("_Cakma"),
            KonturId = Shader.PropertyToID("_Kontur"), SisId = Shader.PropertyToID("_Sis"), CullId = Shader.PropertyToID("_Cull"),
            ZYazId = Shader.PropertyToID("_ZYaz"), MaskeId = Shader.PropertyToID("_RenkMaske"), GucId = Shader.PropertyToID("_Guc"),
            OdakId = Shader.PropertyToID("_HV_Odak"), KayId = Shader.PropertyToID("_HV_Kay"), RuzgarId = Shader.PropertyToID("_HV_Ruzgar"),
            BakId = Shader.PropertyToID("_HV_Bak"), AlanId = Shader.PropertyToID("_HV_Alan"), IsikId = Shader.PropertyToID("_HV_Isik"),
            SimsekYerId = Shader.PropertyToID("_HV_SimsekYer"), AcikId = Shader.PropertyToID("_HV_BulutAcik"), KoyuId = Shader.PropertyToID("_HV_BulutKoyu"),
            GunesId = Shader.PropertyToID("_HV_Gunes"), ZeminDokuId = Shader.PropertyToID("_HV_ZeminDoku"), CatiDokuId = Shader.PropertyToID("_HV_CatiDoku"),
            GolgeDokuId = Shader.PropertyToID("_HV_GolgeDoku"), GeceId = Shader.PropertyToID("_GT_Gece");

        Shader taneSh, bulutSh, golgeSh, kartSh;
        bool hazir, bozuk;
        float bekle;

        static List<HavaModelleri.Ag> Cesit(int say, Func<int, HavaModelleri.Ag> kur)
        {
            var l = new List<HavaModelleri.Ag>();
            for (int i = 0; i < say; i++) l.Add(kur(i));
            return l;
        }

        Material Malzeme(int tur, int sira)
        {
            var m = new Material(taneSh) { name = "Hava tane " + tur, enableInstancing = true, renderQueue = sira, hideFlags = HideFlags.HideAndDontSave };
            m.SetFloat(TurId, tur);
            return m;
        }

        /// <summary>Bir tane türü. hiz: iniş ya da çevrim hızı, yatik: rüzgâr payı, boy: kutunun payı, pAz/pCok: ekranda en az / en çok piksel.</summary>
        Tane T(string ad, int tur, List<HavaModelleri.Ag> cesit, int sayi, int kopya, float kutuAz, float kutuCok,
               float hiz, float yatik, float boy, float pAz, float pCok, float yalpa, Vector4 renk, Vector4 renk2)
        {
            var m = Malzeme(tur, 3085 + (tur == 5 ? 1 : 0));
            m.name = "Hava " + ad;
            m.SetFloat(CullId, tur == 1 || tur == 4 || tur == 7 ? 2f : 0f);      // hacimli taneler: derinlik yazılmadığı için arka yüz çizilmez
            m.SetFloat(HizId, hiz); m.SetFloat(YatikId, yatik); m.SetFloat(BoyId, boy);
            m.SetFloat(PikselAzId, pAz); m.SetFloat(PikselCokId, pCok); m.SetFloat(YalpaId, yalpa);
            m.SetVector(RenkId, renk); m.SetVector(Renk2Id, renk2);
            return new Tane
            {
                mesh = HavaModelleri.Cogalt(cesit, sayi, tur * 2 + sayi).Kur("Hava_" + ad), mat = m, kopya = kopya, kutuAz = kutuAz, kutuCok = kutuCok,
                dizi = new Matrix4x4[(KatmanCok - KatmanAz + 1) * kopya]
            };
        }

        static Vector4 R(float r, float g, float b, float a) => new Vector4(r, g, b, a);

        void TaneleriKur()
        {
            var M = HavaModelleri.KristalSayi;
            var su = R(0.70f, 0.86f, 1.00f, 0.92f);
            // <tablo>  (ad, tür, çeşitler, sayı, kopya, kutu az, kutu çok, hız, rüzgâr payı, boy, piksel az, piksel çok, yalpa, renk, kenar)
            yagmur = T("yagmur", 0, Cesit(1, i => HavaModelleri.Damla()), 900, 3, 4, 512, 7.5f, 1.6f, 0.050f, 0.8f, 2.1f, 0f, R(0.90f, 0.96f, 1.00f, 0.76f), R(0.30f, 0.38f, 0.66f, 0.50f));
            damla = T("damla", 1, Cesit(1, i => HavaModelleri.DamlaYakin(8, 7)), 90, 1, 4, 16, 6.0f, 1.6f, 0.0028f, 2.4f, 5.6f, 0f, su, su);
            tac = T("tac", 2, Cesit(1, i => HavaModelleri.Tac()), 150, 2, 4, 16, 1f, 0f, 0.0040f, 2.4f, 8.0f, 0f, R(0.93f, 0.98f, 1.00f, 0.95f), R(0.46f, 0.58f, 0.84f, 0.80f));
            halka = T("halka", 3, Cesit(3, HavaModelleri.Halka), 200, 2, 4, 16, 1f, 0f, 0.0052f, 2.0f, 9.0f, 0f, R(0.92f, 0.97f, 1.00f, 0.85f), R(0.36f, 0.46f, 0.74f, 0.80f));
            sacak = T("sacak", 4, Cesit(1, i => HavaModelleri.DamlaYakin(5, 4)), 260, 2, 4, 32, 1f, 0f, 0.0030f, 2.0f, 7.0f, 0f, su, su);
            kristal = T("kristal", 5, Cesit(M, HavaModelleri.Kristal), 160, 1, 4, 32, 0.62f, 0.55f, 0.0078f, 8.5f, 21.0f, 0.95f, R(1, 1, 1, 1), R(1, 1, 1, 1));
            topak = T("topak", 5, Cesit(3, HavaModelleri.Topak), 480, 2, 4, 64, 0.72f, 0.55f, 0.0042f, 3.4f, 9.5f, 0.35f, R(1, 1, 1, 1), R(1, 1, 1, 1));
            topakUzak = T("topakUzak", 5, Cesit(1, i => HavaModelleri.TopakUzak()), 1400, 2, 4, 512, 0.80f, 0.55f, 0.0020f, 1.5f, 4.2f, 0f, R(1, 1, 1, 1), R(1, 1, 1, 1));
            tipi = T("tipi", 0, Cesit(1, i => HavaModelleri.Damla()), 900, 1, 4, 512, 1.6f, 3.2f, 0.055f, 0.8f, 2.6f, 0f, R(1.00f, 1.00f, 1.00f, 0.80f), R(0.62f, 0.68f, 0.88f, 0.40f));
            dolu = T("dolu", 7, Cesit(3, HavaModelleri.Dolu), 130, 2, 4, 64, 1f, 1f, 0.0040f, 2.0f, 6.0f, 0f, R(1, 1, 1, 1), R(1, 1, 1, 1));
            yaprak = T("yaprak", 8, Cesit(4, HavaModelleri.Yaprak), 90, 2, 4, 32, 1f, 0.9f, 0.0085f, 4.5f, 15.0f, 0f, R(1, 1, 1, 1), R(1, 1, 1, 1));
            cicek = T("cicek", 8, Cesit(2, i => HavaModelleri.Yaprak(4 + i)), 110, 2, 4, 32, 0.8f, 0.8f, 0.0058f, 3.6f, 11.0f, 0f, R(1, 1, 1, 1), R(1, 1, 1, 1));
            kagit = T("kagit", 8, Cesit(1, i => HavaModelleri.Yaprak(6)), 24, 1, 4, 16, 1.2f, 1.1f, 0.0095f, 6.0f, 19.0f, 0f, R(1, 1, 1, 1), R(1, 1, 1, 1));
            ruzgar = T("ruzgar", 9, Cesit(3, HavaModelleri.RuzgarCizgi), 26, 1, 4, 256, 0.34f, 1f, 0.30f, 0.8f, 2.4f, 0f, R(1.00f, 1.00f, 1.00f, 0.55f), R(1, 1, 1, 1));
            sicak = T("sicak", 13, Cesit(1, i => HavaModelleri.SicakCizgi()), 90, 1, 4, 64, 0.30f, 0f, 0.050f, 1.4f, 4.5f, 0f, R(1.00f, 0.95f, 0.82f, 0.22f), R(1, 1, 1, 1));
            // </tablo>
        }

        void Awake() { I = this; }

        // Boş kalan genel doku gri okunur; bulut yokken çizgiler sönmesin
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void MaskeBosalt() => Shader.SetGlobalTexture(MaskeDokuId, Texture2D.blackTexture);

        void OnDestroy()
        {
            MaskeBosalt();
            if (maskeDoku != null) maskeDoku.Release();
            if (I == this) I = null;
            if (golgeDoku != null) golgeDoku.Release();
            if (catiDoku != null) catiDoku.Release();
            if (komut != null) komut.Release();
        }

        // ================================================================ bulutlar

        /// <summary>Bulutun bir kartı: atlas hücresi, buluta göre yeri ve kendine özgü biçimi. Bulutların çoğu birkaç karttan birleşir.</summary>
        struct Parca
        {
            public int hucre;                       // 0-21 beyaz, 22-29 fırtına, 30-35 tül (Tools/HavaBulut~/kart.py)
            public Vector2 yer;                     // bulutun boyuna göre
            public float z, olcek, yansi, egim, basik, tohum;
        }

        const int KartBeyaz = 22, KartFirtina = 8, KartTul = 6, KartSinir = 256;
        Material kartMat;                           // yoksa eski bulut modelleri çizilir
        Matrix4x4[] kartDizi, kartGolge;
        readonly List<(float uzak, Matrix4x4 m)> kartlar = new List<(float, Matrix4x4)>();

        class Bulut
        {
            public int tur;
            public Vector2 yer;
            public float z, boy, boyZ, aci, koyu, hiz, omur, yas, tohum;
            public bool gidiyor;
            public float buyume;
            public Parca[] parca;
        }

        readonly List<Bulut> bulutlar = new List<Bulut>();
        System.Random zar = new System.Random(11);            // oyunun Random'ına dokunmaz
        Task<HavaModelleri.HazirBulut> hazirIs;                 // önceden üretilmiş bulutlar (hava_bulut.bytes)
        Task<HavaModelleri.Ag[]> bulutIs;                       // yedek: dosya yoksa ya da bozuksa arka planda hesaplanır
        Task<ushort[]> zeminIs;
        Mesh[] bulutMesh;                                       // [tur * 3 + lod]
        Material bDerin, bRenk, bKontur, tDerin, tRenk, sisMat, golgeMat, simsekMat, kusakMat;
        Mesh[] simsekMesh;
        Mesh kusakMesh, ekranMesh;

        const int KopyaSinir = 48;
        Matrix4x4[][] bDizi;                                    // [tur * 3 + lod]
        int[] bSay;
        Matrix4x4[][] gDizi;                                    // gölge: [tur]
        int[] gSay;

        RenderTexture golgeDoku, catiDoku;
        Texture2D zeminDoku;
        CommandBuffer komut;
        HedefSehir.Yer[] catiKaynak;
        const int ZeminBoy = 512;

        float A(float a, float b) => a + (b - a) * (float)zar.NextDouble();

        static float AlanX0 => -Pay;
        static float AlanEn => CityMap.Width + Pay * 2f;
        static float AlanBoy => CityMap.Height + Pay * 2f;

        /// <summary>Gölgelendiriciler, malzemeler, tane mesh'leri; bulutları ve arazi dokusunu arka planda başlatır.</summary>
        void Kur()
        {
            if (hazir || bozuk) return;
            if (taneSh == null)
            {
                taneSh = Shader.Find("KuryeTycoon/HavaVfx");
                bulutSh = Shader.Find("KuryeTycoon/HavaBulut");
                golgeSh = Shader.Find("KuryeTycoon/HavaGolge");
                kartSh = Shader.Find("KuryeTycoon/HavaBulutKart");
                if (taneSh == null || bulutSh == null || golgeSh == null || !taneSh.isSupported || !bulutSh.isSupported || !golgeSh.isSupported)
                {
                    bozuk = true;
                    Debug.LogWarning("Kurye Tycoon · hava: HavaVfx / HavaBulut / HavaGolge gölgelendiricisi bulunamadı ya da derlenmedi. Eski hava çizilir.");
                    return;
                }
                var dosya = Resources.Load<TextAsset>("YeniSehir/hava_bulut");
                if (dosya != null)
                {
                    var gz = dosya.bytes;
                    hazirIs = Task.Run(() => HavaModelleri.HazirBulut.Coz(gz));
                    Resources.UnloadAsset(dosya);
                }
                else BulutHesapla();
                float x0 = AlanX0, en = AlanEn, boy = AlanBoy;
                zeminIs = Task.Run(() =>
                {
                    var r = new ushort[ZeminBoy * ZeminBoy];
                    for (int j = 0; j < ZeminBoy; j++)
                        for (int i = 0; i < ZeminBoy; i++)
                            r[j * ZeminBoy + i] = Mathf.FloatToHalf(HedefSehir.Yukseklik(x0 + (i + 0.5f) / ZeminBoy * en, x0 + (j + 0.5f) / ZeminBoy * boy));
                    return r;
                });
                return;
            }
            if (!BulutHazir || !zeminIs.IsCompleted) return;
            if (hazirIs != null && hazirIs.IsFaulted)
            {
                Debug.LogWarning("Kurye Tycoon · hava: hava_bulut.bytes okunamadı (" + hazirIs.Exception?.GetBaseException().Message + "); bulutlar hesaplanıyor. Tools/HavaBulut~/uret.py ile yeniden üretin.");
                hazirIs = null;
                BulutHesapla();
                return;
            }
            if ((bulutIs != null && bulutIs.IsFaulted) || zeminIs.IsFaulted)
            {
                bozuk = true;
                Debug.LogWarning("Kurye Tycoon · hava: modeller kurulamadı (" + (zeminIs.IsFaulted ? zeminIs.Exception : bulutIs.Exception) + "). Eski hava çizilir.");
                return;
            }

            int bs = HavaModelleri.BulutSayi * HavaModelleri.LodSayi;
            bulutMesh = new Mesh[bs];
            for (int i = 0; i < bs; i++)
            {
                string ad = "Hava_bulut" + i / HavaModelleri.LodSayi + "_L" + i % HavaModelleri.LodSayi;
                bulutMesh[i] = hazirIs != null ? hazirIs.Result.Kur(i, ad) : bulutIs.Result[i].Kur(ad);
            }
            bDizi = new Matrix4x4[bs][];
            for (int i = 0; i < bs; i++) bDizi[i] = new Matrix4x4[KopyaSinir];
            bSay = new int[bs];
            hazirIs = null;
            gDizi = new Matrix4x4[HavaModelleri.BulutSayi][];
            for (int i = 0; i < gDizi.Length; i++) gDizi[i] = new Matrix4x4[KopyaSinir];
            gSay = new int[HavaModelleri.BulutSayi];
            bulutIs = null;

            zeminDoku = new Texture2D(ZeminBoy, ZeminBoy, TextureFormat.RHalf, false, true) { name = "Hava zemin", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.HideAndDontSave };
            zeminDoku.SetPixelData(zeminIs.Result, 0);
            zeminDoku.Apply(false, true);
            zeminIs = null;

            // Saydam sıranın sonunda (3080+): su ve cam bulutun yazdığı derinliğe takılmasın.
            // çizim sırası: gölge < taneler < bulut derinliği < bulut < kontur < tül < sis < gökkuşağı < şimşek
            bDerin = BulutMalzeme("derin", 3090, 2f, 1f, 0f, 0f);
            bRenk = BulutMalzeme("renk", 3091, 2f, 0f, 15f, 0f);
            bKontur = BulutMalzeme("kontur", 3092, 1f, 0f, 15f, 1f);
            tDerin = BulutMalzeme("tül derin", 3093, 2f, 1f, 0f, 0f);
            tRenk = BulutMalzeme("tül", 3094, 2f, 0f, 15f, -1f);     // kontur −1: kenarı iki kademe incelen tül
            var kartIsik = Resources.Load<Texture2D>("Gorsel/HavaBulutIsik");
            var kartYogun = Resources.Load<Texture2D>("Gorsel/HavaBulutYogun");
            if (kartSh != null && kartSh.isSupported && kartIsik != null && kartYogun != null)
            {
                kartMat = new Material(kartSh) { name = "Hava bulut kartı", enableInstancing = true, renderQueue = 3091, hideFlags = HideFlags.HideAndDontSave };
                kartMat.SetTexture("_HV_KartIsik", kartIsik);
                kartMat.SetTexture("_HV_KartYogun", kartYogun);
                kartDizi = new Matrix4x4[KartSinir];
                kartGolge = new Matrix4x4[KartSinir];
            }
            else Debug.LogWarning("Kurye Tycoon · hava: HavaBulutKart gölgelendiricisi ya da dokuları yok; eski bulut modelleri çizilir.");
            sisMat = BulutMalzeme("sis", 3084, 2f, 0f, 15f, 0f);
            sisMat.SetFloat(SisId, 1f);
            golgeMat = new Material(golgeSh) { name = "Hava bulut gölgesi", enableInstancing = true, renderQueue = 3080, hideFlags = HideFlags.HideAndDontSave };
            kusakMat = Malzeme(11, 3095);
            simsekMat = Malzeme(12, 3096);
            kusakMesh = HavaModelleri.Gokkusagi().Kur("Hava_gokkusagi");
            simsekMesh = new Mesh[HavaModelleri.SimsekSayi];
            for (int i = 0; i < simsekMesh.Length; i++) simsekMesh[i] = HavaModelleri.Simsek(i).Kur("Hava_simsek" + i);
            ekranMesh = new Mesh { name = "Hava ekran", hideFlags = HideFlags.HideAndDontSave };
            ekranMesh.vertices = new[] { new Vector3(-1f, -1f, 0f), new Vector3(-1f, 1f, 0f), new Vector3(1f, 1f, 0f), new Vector3(1f, -1f, 0f) };
            ekranMesh.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            komut = new CommandBuffer { name = "Hava haritaları" };
            TaneleriKur();
            hazir = true;
        }

        bool BulutHazir => hazirIs != null ? hazirIs.IsCompleted : bulutIs != null && bulutIs.IsCompleted;

        void BulutHesapla()
        {
            bulutIs = Task.Run(() =>
            {
                var r = new HavaModelleri.Ag[HavaModelleri.BulutSayi * HavaModelleri.LodSayi];
                for (int i = 0; i < r.Length; i++) r[i] = HavaModelleri.Bulut(i / HavaModelleri.LodSayi, i % HavaModelleri.LodSayi);
                return r;
            });
        }

        Material BulutMalzeme(string ad, int sira, float cull, float zYaz, float maske, float kontur)
        {
            var m = new Material(bulutSh) { name = "Hava bulut " + ad, enableInstancing = true, renderQueue = sira, hideFlags = HideFlags.HideAndDontSave };
            m.SetFloat(CullId, cull); m.SetFloat(ZYazId, zYaz); m.SetFloat(MaskeId, maske); m.SetFloat(KonturId, kontur);
            return m;
        }

        /// <summary>Binaların yüksekliği: en uzak modelleri yukarıdan bir kez basılır. Doku kaybolursa ya da şehir yeniden kurulursa yinelenir.</summary>
        void CatiHaritasi()
        {
            var yerler = HedefSehir.Yerler;
            if (yerler == null || (catiKaynak == yerler && catiDoku != null && catiDoku.IsCreated())) return;
            int boy = GrafikKalitesi.Seviye == GrafikKalitesi.Dusuk ? 1024 : 2048;
            if (catiDoku == null) catiDoku = Doku(boy, RenderTextureFormat.RHalf, FilterMode.Point, "Hava çatı");
            catiDoku.Create();
            komut.Clear();
            komut.SetRenderTarget(catiDoku);
            komut.ClearRenderTarget(false, true, new Color(-8f, 0f, 0f, 0f));      // en yüksek kalır: taban her yerden aşağıda
            foreach (var y in yerler)
            {
                var s = HedefSehir.SablonBilgisi(y.sablon);
                if (s == null || s.uzak == null || y.arsa0 < 0 && s.boy < 4f) continue;        // araç, çöp kutusu: yer sayılır
                if (s.ad.StartsWith("agac", StringComparison.Ordinal)) continue;
                // City3D.HedefYerlestir ile aynı yer: ön yüzün ortası, yüz açısı aci − 90, metre → kare
                var m = Matrix4x4.TRS(new Vector3(y.x, y.y, -HedefSehir.Yukseklik(y.x, y.y) - y.ek),
                                      Quaternion.Euler(0f, 0f, y.aci - 90f) * Quaternion.Euler(-90f, 0f, 0f), Vector3.one * (y.olcek / 14f));
                for (int a = 0; a < s.uzak.subMeshCount; a++) komut.DrawMesh(s.uzak, m, golgeMat, a, 1);
            }
            Graphics.ExecuteCommandBuffer(komut);
            catiKaynak = yerler;
        }

        static RenderTexture Doku(int boy, RenderTextureFormat bicim, FilterMode suzgec, string ad) =>
            new RenderTexture(boy, boy, 0, bicim, RenderTextureReadWrite.Linear) { name = ad, wrapMode = TextureWrapMode.Clamp, filterMode = suzgec, useMipMap = false, hideFlags = HideFlags.HideAndDontSave };

        // ---------------------------------------------------------------- her kare

        float zaman, dususZaman;
        Vector2 kay, ruzgarYon = new Vector2(0.94f, 0.34f);
        float ruzgarHiz;
        Camera kamera;
        Bounds sinir;
        Vector3 odak;
        float yaricap = 20f, kamYuk = 100f, uzaklik = 100f, katman;
        int kare;

        void LateUpdate()
        {
            HedefHava.BulutGolgesiModelden = Ciziyor && GolgeAcik;   // yerdeki leke gölge ile bulut modelinin gölgesi üst üste binmesin
            var mc = MapCamera.I;
            kamera = Camera.main;
            if (!Ciziyor || mc == null || kamera == null || CityMap.I == null || HedefSehir.Yerler == null) return;
            if (!hazir)
            {
                bekle -= Time.unscaledDeltaTime;
                if (bekle > 0f && taneSh != null && !BulutHazir) return;
                bekle = 0.25f;
                Kur();
                if (!hazir) return;
            }
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) return;     // modeller açılışta hazırlanır, oyun başlayınca çizilir
            var pr = kamera.pixelRect;
            if (!mc.GroundPoint(kamera, pr.center, out var o)) return;
            kare++;

            // duraklayınca zaman durur, oyun hızıyla yumuşakça hızlanır
            // bulut, rüzgâr ve şimşek oyun hızıyla akar; yağmur ve kar tanesinin düşüşü gerçek görünsün diye en çok 2 kat
            float gdt = HedefHava.Duraklat ? 0f : Mathf.Min(Time.unscaledDeltaTime, 0.1f);
            float dt = gdt * Mathf.Clamp(HedefHava.Hiz, 1f, GameClock.CanliHizSiniri);
            zaman += dt;
            // yağmurun iniş hızı değişebilir (çisenti yavaş): damlalar sıçramasın diye yol toplanır
            dususZaman += gdt * Mathf.Clamp(HedefHava.Hiz, 1f, 2f) * Mathf.Lerp(1f, 0.56f, HedefHava.Cisenti) * (1f + 0.2f * HedefHava.Firtina);
            if (dususZaman > 1800f) dususZaman -= 1800f;
            if (zaman > 1800f) zaman -= 1800f;                  // kayan nokta inceliği korunsun

            var tr = kamera.transform;
            var ileri = tr.forward;
            odak = new Vector3(o.x, o.y, -HedefSehir.Yukseklik(o.x, o.y));
            kamYuk = Mathf.Max(0.5f, odak.z - tr.position.z);
            uzaklik = Vector3.Distance(tr.position, odak);
            float yari = kamera.orthographic ? kamera.orthographicSize : uzaklik * Mathf.Tan(kamera.fieldOfView * 0.5f * Mathf.Deg2Rad);
            yaricap = yari * Mathf.Max(1f, kamera.aspect);
            katman = Mathf.Log(yaricap * 2.7f, 2f);
            sinir = new Bounds(odak, Vector3.one * 2000f);

            float guc = Mathf.Clamp01(HedefHava.Ruzgar);
            var hy = HedefHava.RuzgarYon;
            if (hy.sqrMagnitude > 1e-4f) ruzgarYon = Vector2.Lerp(ruzgarYon, hy.normalized, 1f - Mathf.Exp(-dt * 0.5f)).normalized;
            // esinti: iki yavaş dalga
            float esinti = 0.75f + 0.25f * Mathf.Sin(zaman * 0.6f) * Mathf.Sin(zaman * 0.23f + 1f);
            ruzgarHiz = (0.12f + guc * 1.9f) * esinti;
            float olcek = Mathf.Sqrt(Mathf.Pow(2f, katman) * 0.125f);           // uzakta büyük katman: aynı ekran hızı
            kay += ruzgarYon * (ruzgarHiz * olcek * dt);
            if (kay.sqrMagnitude > 4e6f) kay = Vector2.zero;

            float gece = Mathf.Clamp01(Shader.GetGlobalFloat(GeceId));
            SimsekIlerle(dt);
            Shader.SetGlobalVector(OdakId, new Vector4(odak.x, odak.y, odak.z, yaricap));
            Shader.SetGlobalVector(KayId, new Vector4(kay.x, kay.y, zaman, dususZaman));
            Shader.SetGlobalVector(RuzgarId, new Vector4(ruzgarYon.x * ruzgarHiz * olcek, ruzgarYon.y * ruzgarHiz * olcek, guc, 0f));
            float iz = Mathf.Max(0.2f, ileri.z);
            Shader.SetGlobalVector(BakId, new Vector4(-ileri.x / iz, -ileri.y / iz, kamYuk, 0f));
            Shader.SetGlobalVector(AlanId, new Vector4(AlanX0, AlanX0, 1f / AlanEn, 1f / AlanBoy));
            Shader.SetGlobalVector(IsikId, new Vector4(gece, HedefHava.Simsek, 0f, 0f));
            Shader.SetGlobalVector(SimsekYerId, new Vector4(simsekYer.x, simsekYer.y, simsekYer.z, HedefHava.Simsek));
            Shader.SetGlobalVector(AcikId, HedefHava.BulutAcik);       // Vector: sRGB sayılar olduğu gibi gider
            Shader.SetGlobalVector(KoyuId, HedefHava.BulutKoyu);
            var g = RenderSettings.sun;
            Vector3 gunes = g != null ? -g.transform.forward : new Vector3(-0.8f, -0.33f, -0.74f);
            Shader.SetGlobalVector(GunesId, gunes);

            CatiHaritasi();
            Shader.SetGlobalTexture(ZeminDokuId, zeminDoku);
            if (catiDoku != null) Shader.SetGlobalTexture(CatiDokuId, catiDoku);

            Yagis();
            BulutIlerle(dt);
            BulutCiz();
            BulutGolgesi(gece, g);
            SisCiz();
            Kusak(dt);
            SimsekCiz();
        }

        // ---------------------------------------------------------------- yağış ve savrulanlar

        void Yagis()
        {
            float kalite = GrafikKalitesi.HavaCarpani;
            float ince = Mathf.Clamp01(HedefHava.Cisenti), y = Mathf.Clamp01(HedefHava.Yagmur), firtina = Mathf.Clamp01(HedefHava.Firtina);
            // çisenti: kısa, ince ve saydam; sağanak: uzun ve sık
            yagmur.mat.SetFloat(BoyId, Mathf.Lerp(0.050f, 0.022f, ince) * (1f + 0.35f * firtina) * Mathf.Lerp(1f, 0.55f, Yumusak(8f, 55f, yaricap)));
            // uzaktan bütün şehrin üstünde: kısa ve soluk, harita okunsun
            float uzakta = Yumusak(8f, 55f, yaricap);
            yagmur.mat.SetFloat(PikselCokId, Mathf.Lerp(2.1f, 1.3f, uzakta));
            float geceSay = Mathf.Lerp(1f, 0.78f, Shader.GetGlobalFloat(GeceId));
            yagmur.mat.SetFloat(SaydamId, Mathf.Lerp(1f, 0.75f, ince) * Mathf.Lerp(1f, 0.62f, uzakta) * geceSay);
            Ciz(yagmur, y * kalite);
            // yerdeki taç ve halka yalnız sokakta: uzaklaşınca ekranda en az piksele oturup şehir ölçeğinde dev halka oluyordu
            float sokak = 1f - Yumusak(4.5f, 9f, yaricap);
            tac.mat.SetFloat(SaydamId, sokak * geceSay);
            halka.mat.SetFloat(SaydamId, sokak * 0.8f * geceSay);
            Ciz(damla, y * (1f - ince * 0.7f) * kalite);
            if (sokak > 0.02f) Ciz(tac, y * (1f - ince * 0.8f) * kalite);
            if (sokak > 0.02f) Ciz(halka, Mathf.Clamp01(y * 1.1f) * kalite);
            Ciz(sacak, Mathf.Clamp01(Mathf.Max(y * 1.2f, HedefHava.Erime)) * kalite);

            float kar = Mathf.Clamp01(HedefHava.Kar), savrul = Mathf.Clamp01(HedefHava.Tipi);
            // kar yarı saydam: arkasındaki şehir okunur
            kristal.mat.SetFloat(SaydamId, 0.80f * geceSay);
            topak.mat.SetFloat(SaydamId, 0.74f * geceSay);
            topakUzak.mat.SetFloat(SaydamId, Mathf.Lerp(0.72f, 0.50f, uzakta) * geceSay);
            Ciz(kristal, kar * (1f - 0.5f * savrul) * Mathf.Max(0.5f, kalite));
            Ciz(topak, kar * kalite);
            Ciz(topakUzak, kar * kalite);
            Ciz(tipi, savrul * kalite);
            Ciz(dolu, Mathf.Clamp01(HedefHava.Dolu) * kalite);

            float r = Mathf.Clamp01(HedefHava.Ruzgar), kuru = 1f - Mathf.Clamp01(kar * 1.5f);
            float savrulan = Mathf.Clamp01((r - 0.45f) * 0.9f) * kuru;
            Ciz(yaprak, Mathf.Clamp01(Mathf.Max(HedefHava.YaprakDokum, savrulan * 0.6f)) * Mathf.Max(0.5f, kalite));
            Ciz(cicek, Mathf.Clamp01(HedefHava.CicekYaprak) * Mathf.Max(0.5f, kalite));
            Ciz(kagit, savrulan * (1f - y * 0.7f));
            Ciz(ruzgar, Mathf.Clamp01((r - 0.38f) * 1.7f));
            Ciz(sicak, Mathf.Clamp01(HedefHava.Sicak) * Mathf.Max(0.4f, kalite));
        }

        /// <summary>Tane türünü çizer: görüşe uyan katmanlar × kopyalar tek çağrıda. Katmanın ağırlığı sıklığıdır.</summary>
        void Ciz(Tane t, float miktar)
        {
            if (miktar <= 0.004f) return;
            int n = 0;
            for (int k = KatmanAz; k <= KatmanCok; k++)
            {
                float kutu = 1 << k;
                if (kutu < t.kutuAz || kutu > t.kutuCok) continue;
                float ag = Mathf.Clamp01(1.3f - Mathf.Abs(k - Mathf.Max(katman, KatmanAz)));
                if (ag <= 0.01f) continue;
                for (int c = 0; c < t.kopya; c++)
                {
                    float pay = Mathf.Clamp01(miktar * t.kopya - c) * ag;
                    if (pay <= 0.005f) break;
                    var m = Matrix4x4.identity;
                    m.m03 = kutu; m.m13 = pay; m.m23 = c + k * 0.317f;
                    t.dizi[n++] = m;
                }
            }
            if (n == 0) return;
            Graphics.RenderMeshInstanced(Ayar(t.mat), t.mesh, 0, t.dizi, n);
        }

        RenderParams Ayar(Material m) => new RenderParams(m)
        {
            camera = kamera, worldBounds = sinir, layer = gameObject.layer, shadowCastingMode = ShadowCastingMode.Off, receiveShadows = false,
            lightProbeUsage = LightProbeUsage.Off, reflectionProbeUsage = ReflectionProbeUsage.Off, motionVectorMode = MotionVectorGenerationMode.Camera
        };

        // ---------------------------------------------------------------- bulutların yaşamı

        /// <summary>0 beyaz, 1 yağmur / fırtına, 2 tül.</summary>
        static int Sinif(int tur) => tur < HavaModelleri.BeyazSayi ? 0 : tur < HavaModelleri.BeyazSayi + HavaModelleri.FirtinaSayi ? 1 : 2;

        readonly int[] hedefSay = new int[3];

        void BulutIlerle(float dt)
        {
            float ortu = Mathf.Clamp01(HedefHava.Bulut), koyu = Mathf.Clamp01(HedefHava.KoyuBulut);
            float az = GrafikKalitesi.Seviye == GrafikKalitesi.Dusuk ? 0.6f : 1f;
            var hedef = hedefSay;
            hedef[0] = Mathf.RoundToInt((3f + ortu * 44f) * (1f - koyu * 0.75f) * az);
            hedef[1] = Mathf.RoundToInt(ortu * koyu * 22f * az);
            hedef[2] = Mathf.RoundToInt((2f + 5f * Mathf.Clamp01(1f - Mathf.Abs(ortu - 0.4f) * 2f)) * (1f - koyu));
            bool ilk = bulutlar.Count == 0;
            for (int s = 0; s < 3; s++)
            {
                int var_ = 0;
                foreach (var b in bulutlar) if (!b.gidiyor && Sinif(b.tur) == s) var_++;
                for (int i = 0; i < bulutlar.Count && var_ > hedef[s]; i++)
                    if (!bulutlar[i].gidiyor && Sinif(bulutlar[i].tur) == s) { bulutlar[i].gidiyor = true; var_--; }
                // kare başına en çok iki yeni bulut: hava dönünce hepsi birden belirmesin
                for (int i = 0; var_ < hedef[s] && (ilk || i < 2); i++, var_++) Ekle(s, ilk);
            }
            float kayma = 0.10f + Mathf.Clamp01(HedefHava.Ruzgar) * 0.55f;
            for (int i = bulutlar.Count - 1; i >= 0; i--)
            {
                var b = bulutlar[i];
                b.yas += dt;
                if (b.yas > b.omur) b.gidiyor = true;
                b.buyume = Mathf.MoveTowards(b.buyume, b.gidiyor ? 0f : 1f, dt * 0.16f);
                if (b.gidiyor && b.buyume <= 0f) { bulutlar.RemoveAt(i); continue; }
                b.yer += ruzgarYon * (kayma * b.hiz * dt);
                if (b.yer.x < AlanX0 - 4f || b.yer.y < AlanX0 - 4f || b.yer.x > AlanX0 + AlanEn + 4f || b.yer.y > AlanX0 + AlanBoy + 4f) b.gidiyor = true;
                b.koyu = Mathf.MoveTowards(b.koyu, Sinif(b.tur) == 1 ? 0.55f + 0.45f * koyu : koyu * 0.55f, dt * 0.1f);
            }
        }

        void Ekle(int sinif, bool ilk)
        {
            int tur = sinif == 0 ? zar.Next(HavaModelleri.BeyazSayi) : sinif == 1 ? HavaModelleri.BeyazSayi + zar.Next(HavaModelleri.FirtinaSayi)
                    : HavaModelleri.BeyazSayi + HavaModelleri.FirtinaSayi + zar.Next(HavaModelleri.TulSayi);
            float en = sinif == 1 ? A(15f, 23f) : sinif == 2 ? A(18f, 28f) : tur < 3 ? A(5f, 8f) : A(9f, 15f);
            var b = new Bulut
            {
                tur = tur, boy = en, boyZ = en * (sinif == 1 ? A(0.62f, 0.8f) : sinif == 2 ? 0.6f : A(0.7f, 0.95f)), aci = A(-0.6f, 0.6f) + (zar.Next(2) == 0 ? 0f : Mathf.PI),
                z = -(sinif == 2 ? A(17f, 19f) : A(BulutAz, BulutCok)), hiz = A(0.9f, 1.1f), omur = A(110f, 240f), yas = ilk ? A(0f, 90f) : 0f,
                tohum = A(0f, 6f), buyume = ilk ? 1f : 0f, koyu = sinif == 1 ? 0.7f : 0f
            };
            b.parca = Parcala(sinif, tur < 3 && sinif == 0);
            // ötekilerden uzak bir yer (12 deneme)
            float enIyi = float.MinValue;
            for (int k = 0; k < 12; k++)
            {
                var p = new Vector2(A(AlanX0, AlanX0 + AlanEn), A(AlanX0, AlanX0 + AlanBoy));
                float bosluk = 99f;
                foreach (var d in bulutlar)
                    if (Sinif(d.tur) == 2 == (sinif == 2)) bosluk = Mathf.Min(bosluk, Vector2.Distance(p, d.yer) - (en + d.boy) * 0.5f);
                if (bosluk > enIyi) { enIyi = bosluk; b.yer = p; }
                if (bosluk > 1f) break;
            }
            bulutlar.Add(b);
        }

        /// <summary>Buluta kendine özgü biçimini verir: bir ana kart, çoğunda yanında ve üstünde birkaç küçük kart daha.</summary>
        Parca[] Parcala(int sinif, bool kucuk)
        {
            int bas = sinif == 0 ? 0 : sinif == 1 ? KartBeyaz : KartBeyaz + KartFirtina, cok = sinif == 0 ? KartBeyaz : sinif == 1 ? KartFirtina : KartTul;
            double r = zar.NextDouble();
            int say = sinif == 2 ? 1 + zar.Next(2) : kucuk ? (r < 0.75 ? 1 : 2) : sinif == 1 ? 2 + zar.Next(3) : r < 0.30 ? 1 : r < 0.70 ? 2 : r < 0.92 ? 3 : 4;
            var p = new Parca[say];
            for (int i = 0; i < say; i++)
            {
                float aci = A(0f, Mathf.PI * 2f), uzak = i == 0 ? 0f : A(0.28f, 0.62f);
                p[i] = new Parca
                {
                    hucre = bas + zar.Next(cok),
                    yer = new Vector2(Mathf.Cos(aci) * uzak, Mathf.Sin(aci) * uzak * 0.6f),
                    z = i == 0 ? 0f : A(-0.06f, 0.05f),
                    olcek = i == 0 ? A(0.90f, 1.12f) : A(0.42f, 0.82f),
                    yansi = zar.Next(2) == 0 ? 1f : -1f,
                    egim = A(-0.20f, 0.20f),
                    basik = A(0.78f, 1.22f),
                    tohum = A(0f, 40f)
                };
            }
            return p;
        }

        // HavaBulutKart.shader > vert ile aynı düzen
        static Matrix4x4 KartMatris(Vector2 yer, float z, float yariEn, in Parca p, float buyume, float saydam, float koyu)
        {
            var m = Matrix4x4.identity;
            m.m00 = yariEn; m.m01 = p.hucre; m.m02 = p.tohum; m.m03 = yer.x;
            m.m10 = p.yansi; m.m11 = buyume; m.m12 = p.egim; m.m13 = yer.y;
            m.m20 = saydam; m.m21 = koyu; m.m22 = p.basik; m.m23 = z;
            return m;
        }

        /// <summary>Hacimli bulut kartları: uzaktan yakına tek çizim. Gölge haritası da aynı kartlardan çıkar.</summary>
        void KartCiz(Vector3 kp, Vector3 ileri, float uzakGor)
        {
            kartlar.Clear();
            kartGolgeSay = 0;
            foreach (var b in bulutlar)
            {
                int sinif = Sinif(b.tur);
                float buyu = Yumusak(0f, 1f, b.buyume), a = Yumusak(1.7f, 4.2f, kamYuk / -b.z);
                foreach (var p in b.parca)
                {
                    float yari = b.boy * p.olcek * 0.68f * Mathf.Lerp(0.75f, 1f, buyu);
                    var yer = b.yer + p.yer * b.boy;
                    float z = b.z + (p.z - 0.16f * p.olcek) * b.boy;
                    if (sinif != 2 && kartGolgeSay < KartSinir) kartGolge[kartGolgeSay++] = KartMatris(yer, b.z, yari, p, buyu, 1f, 0f);
                    if (a <= 0.01f || kartlar.Count >= KartSinir) continue;
                    var v = new Vector3(yer.x, yer.y, z) - kp;
                    float derin = Vector3.Dot(v, ileri);
                    if (!kamera.orthographic && derin < 0.5f) continue;
                    // kamera alçaldıkça saydamlaşır; ekranın ortasındaki önce, kenardaki sonra
                    float yan = (v - ileri * derin).magnitude / (kamera.orthographic ? yaricap : derin * yaricap / Mathf.Max(0.01f, uzaklik));
                    float s = a * Mathf.Lerp(Yumusak(0.20f, 0.85f, yan), 1f, uzakGor) * (sinif == 2 ? 0.85f : sinif == 1 ? 0.94f : 0.98f);
                    if (s <= 0.02f) continue;
                    kartlar.Add((derin, KartMatris(yer, z, yari, p, buyu, s, b.koyu)));
                }
            }
            if (kartlar.Count == 0) { Shader.SetGlobalTexture(MaskeDokuId, Texture2D.blackTexture); return; }
            kartlar.Sort((x, y) => y.uzak.CompareTo(x.uzak));
            for (int i = 0; i < kartlar.Count; i++) kartDizi[i] = kartlar[i].m;
            Graphics.RenderMeshInstanced(Ayar(kartMat), ekranMesh, 0, kartDizi, kartlar.Count);

            // bina çizgileri bulutun üstüne çıkmasın: örtülen yerin küçük maskesi
            if (maskeDoku == null) maskeDoku = Doku(512, RenderTextureFormat.R8, FilterMode.Bilinear, "Hava bulut maskesi");
            if (!maskeDoku.IsCreated()) maskeDoku.Create();
            Shader.SetGlobalMatrix(MaskeVPId, GL.GetGPUProjectionMatrix(kamera.projectionMatrix, true) * kamera.worldToCameraMatrix);
            Shader.SetGlobalVector(MaskeSagId, kamera.transform.right);
            Shader.SetGlobalVector(MaskeUstId, kamera.transform.up);
            komut.Clear();
            komut.SetRenderTarget(maskeDoku);
            komut.ClearRenderTarget(false, true, Color.clear);
            komut.DrawMeshInstanced(ekranMesh, 0, kartMat, 2, kartDizi, kartlar.Count);
            Graphics.ExecuteCommandBuffer(komut);
            Shader.SetGlobalTexture(MaskeDokuId, maskeDoku);
        }

        int kartGolgeSay;
        RenderTexture maskeDoku;
        static readonly int MaskeDokuId = Shader.PropertyToID("_HV_BulutMaske"), MaskeVPId = Shader.PropertyToID("_HV_MaskeVP"),
            MaskeSagId = Shader.PropertyToID("_HV_MaskeSag"), MaskeUstId = Shader.PropertyToID("_HV_MaskeUst");

        static float Yumusak(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3f - 2f * x); }

        Matrix4x4 BulutMatris(Vector2 yer, float z, float boy, float boyZ, float aci, float saydam, float koyu, float tohum)
        {
            // T·Rz·S; boş gözlerde gölgelendiricinin verisi (HavaVfx.hlsl > bulut)
            var m = Matrix4x4.identity;
            float c = Mathf.Cos(aci) * boy, s = Mathf.Sin(aci) * boy;
            m.m00 = c; m.m01 = -s; m.m02 = tohum; m.m03 = yer.x;
            m.m10 = s; m.m11 = c; m.m12 = 0f; m.m13 = yer.y;
            m.m20 = saydam; m.m21 = koyu; m.m22 = boyZ; m.m23 = z;
            return m;
        }

        void BulutCiz()
        {
            Array.Clear(bSay, 0, bSay.Length);
            Array.Clear(gSay, 0, gSay.Length);
            float birim = (kamera.orthographic ? kamera.pixelHeight / (2f * kamera.orthographicSize) : kamera.pixelHeight / (2f * Mathf.Tan(kamera.fieldOfView * 0.5f * Mathf.Deg2Rad)));
            int kaba = GrafikKalitesi.Seviye == GrafikKalitesi.Dusuk ? 1 : 0;
            var kp = kamera.transform.position;
            var ileri = kamera.transform.forward;
            float uzakGor = Yumusak(2.6f, 5.0f, kamYuk / BulutCok);          // çok uzaktan ortadaki bulut da tam görünür
            if (kartMat != null) { KartCiz(kp, ileri, uzakGor); return; }
            foreach (var b in bulutlar)
            {
                float yuz = -b.z;
                float boy = b.boy * Mathf.Lerp(0.35f, 1f, Yumusak(0f, 1f, b.buyume)), boyZ = b.boyZ * Mathf.Lerp(0.15f, 1f, Yumusak(0f, 1f, b.buyume));
                int g = b.tur;
                if (Sinif(b.tur) != 2 && gSay[g] < KopyaSinir) gDizi[g][gSay[g]++] = BulutMatris(b.yer, b.z, boy, boyZ, b.aci, 1f, 0f, b.tohum);

                // kamera alçaldıkça saydamlaşır; ekranın ortasındaki önce, kenardaki sonra
                float a = Yumusak(1.7f, 4.2f, kamYuk / yuz) * Yumusak(0f, 0.5f, b.buyume);
                if (a <= 0.01f) continue;
                var v = new Vector3(b.yer.x, b.yer.y, b.z) - kp;
                float derin = Vector3.Dot(v, ileri);
                if (!kamera.orthographic && derin < 0.5f) continue;
                float yan = (v - ileri * derin).magnitude / (kamera.orthographic ? yaricap : derin * yaricap / Mathf.Max(0.01f, uzaklik));
                a *= Mathf.Lerp(Yumusak(0.20f, 0.85f, yan), 1f, uzakGor);
                if (a <= 0.02f) continue;
                float px = kamera.orthographic ? b.boy * birim : b.boy * birim / derin;
                int lod = Mathf.Min(2, (px > 330f ? 0 : px > 120f ? 1 : 2) + kaba);
                int y = b.tur * HavaModelleri.LodSayi + lod;
                if (bSay[y] < KopyaSinir) bDizi[y][bSay[y]++] = BulutMatris(b.yer, b.z, boy, boyZ, b.aci, Sinif(b.tur) == 2 ? a * 0.50f : Sinif(b.tur) == 1 ? a * 0.80f : a * 0.96f, b.koyu, b.tohum);
            }
            RenderParams rd = Ayar(bDerin), rr = Ayar(bRenk), rk = Ayar(bKontur), td = Ayar(tDerin), tr = Ayar(tRenk);
            for (int i = 0; i < bSay.Length; i++)
            {
                if (bSay[i] == 0) continue;
                bool tul = Sinif(i / HavaModelleri.LodSayi) == 2;
                Graphics.RenderMeshInstanced(tul ? td : rd, bulutMesh[i], 0, bDizi[i], bSay[i]);
                Graphics.RenderMeshInstanced(tul ? tr : rr, bulutMesh[i], 0, bDizi[i], bSay[i]);
                if (!tul) Graphics.RenderMeshInstanced(rk, bulutMesh[i], 0, bDizi[i], bSay[i]);
            }
        }

        void BulutGolgesi(float gece, Light g)
        {
            if (!GolgeAcik) return;
            // kapalı havada gölge silinir, gece ve güneş yokken hiç yok
            float guc = (1f - gece) * (1f - 0.75f * Yumusak(0.55f, 0.95f, HedefHava.Bulut)) * (g != null && g.enabled ? 1f : 0f);
            if (guc <= 0.03f) return;
            int s = GrafikKalitesi.Seviye;
            int boy = s == GrafikKalitesi.Yuksek ? 1024 : s == GrafikKalitesi.Orta ? 768 : 384;
            if (golgeDoku == null || golgeDoku.width != boy)
            {
                if (golgeDoku != null) golgeDoku.Release();
                golgeDoku = Doku(boy, RenderTextureFormat.R8, FilterMode.Bilinear, "Hava bulut gölgesi");
            }
            bool yeni = !golgeDoku.IsCreated();
            if (yeni) golgeDoku.Create();
            // bulut yavaş: düşük ve orta kalitede birkaç karede bir yeter
            if (yeni || s == GrafikKalitesi.Yuksek || kare % (s == GrafikKalitesi.Orta ? 2 : 4) == 0)
            {
                komut.Clear();
                komut.SetRenderTarget(golgeDoku);
                komut.ClearRenderTarget(false, true, Color.clear);
                if (kartMat != null && kartGolgeSay > 0) komut.DrawMeshInstanced(ekranMesh, 0, kartMat, 1, kartGolge, kartGolgeSay);
                for (int i = 0; i < gSay.Length; i++)
                    if (gSay[i] > 0) komut.DrawMeshInstanced(bulutMesh[i * HavaModelleri.LodSayi + 2], 0, golgeMat, 0, gDizi[i], gSay[i]);
                Graphics.ExecuteCommandBuffer(komut);
            }
            Shader.SetGlobalTexture(GolgeDokuId, golgeDoku);
            golgeMat.SetFloat(GucId, guc);
            Graphics.RenderMesh(Ayar(golgeMat), ekranMesh, 0, Matrix4x4.identity);
        }

        // ---------------------------------------------------------------- sis kümeleri

        struct SisYer { public Vector2 yer; public float boy, aci, faz, esik; public int tur; }
        readonly List<SisYer> sisler = new List<SisYer>();
        Matrix4x4[][] sDizi;
        readonly int[] sSay = new int[HavaModelleri.SisSayi];

        /// <summary>Nehir boyunca (sis önce orada toplanır) ve şehre seyrek serpilmiş yerler.</summary>
        void SisYerleri()
        {
            sDizi = new Matrix4x4[HavaModelleri.SisSayi][];
            for (int i = 0; i < sDizi.Length; i++) sDizi[i] = new Matrix4x4[KopyaSinir];
            sisler.Clear();
            var r = new System.Random(23);
            for (int deneme = 0; deneme < 4000 && sisler.Count < 100; deneme++)
            {
                int x = r.Next(CityMap.Width), y = r.Next(CityMap.Height);
                bool su = CityMap.WaterAt(x, y);
                if (!su && deneme % 60 != 0) continue;
                var p = new Vector2(x, y);
                bool yakin = false;
                foreach (var d in sisler) if (Vector2.Distance(d.yer, p) < 3.2f) { yakin = true; break; }
                if (yakin) continue;
                sisler.Add(new SisYer { yer = p, boy = 5f + 4f * (float)r.NextDouble(), aci = 6.28f * (float)r.NextDouble(), faz = 6.28f * (float)r.NextDouble(), esik = su ? 0.05f : 0.45f, tur = sisler.Count % HavaModelleri.SisSayi });
            }
        }

        void SisCiz()
        {
            float sis = Mathf.Clamp01(HedefHava.Sis);
            if (sis <= 0.03f) return;
            if (sDizi == null) SisYerleri();
            Array.Clear(sSay, 0, sSay.Length);
            float yakin = Mathf.Lerp(0.55f, 1f, Yumusak(2f, 12f, kamYuk));      // sokakta manzarayı kapatmasın
            foreach (var d in sisler)
            {
                float a = Yumusak(d.esik, d.esik + 0.4f, sis) * yakin * 0.62f;
                if (a <= 0.02f || sSay[d.tur] >= KopyaSinir) continue;
                var p = d.yer + new Vector2(Mathf.Sin(zaman * 0.05f + d.faz), Mathf.Cos(zaman * 0.04f + d.faz * 1.3f)) * 1.1f;
                float n = 1f + 0.10f * Mathf.Sin(zaman * 0.11f + d.faz);
                sDizi[d.tur][sSay[d.tur]++] = BulutMatris(p, -HedefSehir.Yukseklik(p.x, p.y) + 0.12f, d.boy * n, d.boy * 0.62f * n, d.aci, a, 0f, d.faz);
            }
            var rp = Ayar(sisMat);
            int ilk = HavaModelleri.BeyazSayi + HavaModelleri.FirtinaSayi + HavaModelleri.TulSayi;
            for (int i = 0; i < sSay.Length; i++)
                if (sSay[i] > 0) Graphics.RenderMeshInstanced(rp, bulutMesh[(ilk + i) * HavaModelleri.LodSayi + (uzaklik < 30f ? 0 : 1)], 0, sDizi[i], sSay[i]);
        }

        // ---------------------------------------------------------------- gökkuşağı

        float kusakGuc, kusakBoy;
        Vector2 kusakYer;
        readonly Matrix4x4[] tekDizi = new Matrix4x4[1];

        void Kusak(float dt)
        {
            float hedef = Mathf.Clamp01(HedefHava.Gokkusagi);
            var ileri = kamera.transform.forward;
            var duz = new Vector2(ileri.x, ileri.y);
            duz = duz.sqrMagnitude > 1e-4f ? duz.normalized : Vector2.up;
            // görüşün uzak yanında durur, kamerayla ağır ağır gelir (gerçek gökkuşağı gibi bakana göredir)
            // şehir ölçeğinde ve uzakta: ayakları görüşün kenarında, sokak yakınlığında görünmez (bir meydanı çevreleyen halka gibi durmasın)
            var yer = new Vector2(odak.x, odak.y) + duz * (yaricap * 0.30f);
            float boy = Mathf.Clamp(yaricap * 0.80f, 12f, 90f);
            hedef *= Yumusak(8f, 18f, yaricap);
            float k = kusakGuc < 0.02f ? 1f : 1f - Mathf.Exp(-Time.unscaledDeltaTime * 3f);
            kusakYer = Vector2.Lerp(kusakYer, yer, k);
            kusakBoy = Mathf.Lerp(kusakBoy, boy, k);
            kusakGuc = Mathf.MoveTowards(kusakGuc, hedef, Mathf.Max(dt, 0.001f) * 0.25f);
            if (kusakGuc <= 0.02f) return;
            var m = Matrix4x4.TRS(new Vector3(kusakYer.x, kusakYer.y, -HedefSehir.Yukseklik(kusakYer.x, kusakYer.y) + 0.1f),
                                  Quaternion.Euler(0f, 0f, Mathf.Atan2(duz.y, duz.x) * Mathf.Rad2Deg - 90f), Vector3.one * kusakBoy);
            kusakMat.SetFloat(SaydamId, kusakGuc * 0.26f);
            tekDizi[0] = m;
            Graphics.RenderMeshInstanced(Ayar(kusakMat), kusakMesh, 0, tekDizi, 1);
        }

        // ---------------------------------------------------------------- şimşek

        Vector3 simsekYer;
        float simsekT = 99f, sonSimsek;
        int simsekNo;
        Matrix4x4 simsekMatris = Matrix4x4.identity;
        readonly Matrix4x4[] simsekDizi = new Matrix4x4[1];

        /// <summary>
        /// Çakma: öncü (0–0,09 sn, soluk kol yere iner), ana çakma, kısa sönme, ikinci çakma, dallar önce kaybolarak sönme (0,6 sn).
        /// Yeni şimşeği HedefHava.Simsek'in yükselmesinden anlar; yerini SimsekYeri'nden alır. Duraklatmada donmaz, biter.
        /// </summary>
        void SimsekIlerle(float dt)
        {
            float s = HedefHava.Simsek;
            if (s > sonSimsek + 0.2f)
            {
                var y = HedefHava.SimsekYeri;
                bool ayni = simsekT < 0.45f && (y - simsekYer).sqrMagnitude < 0.01f;
                if (ayni) simsekT = 0.09f;                       // aynı yere yeniden çakma: yalnız parlar
                else
                {
                    if (y == Vector3.zero)                         // yer verilmedi: görünen alanda bir yer
                    {
                        float a = A(0f, 6.28f), u = yaricap * A(0.15f, 0.6f);
                        y = new Vector3(odak.x + Mathf.Cos(a) * u, odak.y + Mathf.Sin(a) * u * 0.6f, 0f);
                        y.z = -HedefSehir.Yukseklik(y.x, y.y);
                    }
                    simsekYer = y;
                    simsekT = 0f;
                    simsekNo = zar.Next(HavaModelleri.SimsekSayi);
                    float boy = Mathf.Max(BulutAz + 1.5f, yaricap * 0.16f);       // çok uzaktan da görünsün
                    simsekMatris = Matrix4x4.TRS(y, Quaternion.Euler(0f, 0f, A(0f, 360f)), new Vector3(boy * 1.35f, boy * 1.35f, boy));
                }
            }
            sonSimsek = s;
            simsekT += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
        }

        void SimsekCiz()
        {
            if (simsekT > 0.6f) return;
            float t = simsekT, ulas = Mathf.Clamp01(t / 0.09f), parlak;
            if (t < 0.09f) parlak = 0.15f;
            else if (t < 0.17f) parlak = 1f;
            else if (t < 0.22f) parlak = 0.30f;
            else if (t < 0.30f) parlak = 0.85f;
            else parlak = Mathf.Max(0f, 0.75f * (1f - (t - 0.30f) / 0.30f));
            simsekMat.SetVector(CakmaId, new Vector4(ulas + 0.001f, parlak, 1.3f, t < 0.09f ? 0.5f : 0f));
            simsekDizi[0] = simsekMatris;
            Graphics.RenderMeshInstanced(Ayar(simsekMat), simsekMesh[simsekNo], 0, simsekDizi, 1);
        }
    }
}
