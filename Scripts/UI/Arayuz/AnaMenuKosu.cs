using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon
{
    /// <summary>
    /// u199: ana menünün gerçek zamanlı 3D arka planı: scooter'lı kurye akşamüstü sonsuz bir şehir caddesinde sürekli ilerler
    /// (sonsuz koşu oyunlarındaki gibi); menü (logo, düğmeler) bunun üstünde. Statik görsel (Resources/UI/AnaMenu/arka.png) yedek:
    /// sahne kurulamazsa, ayar kapalıysa (Ayarlar > Grafik), grafik kalitesi Düşük'se ya da 3D ışık (Gorsel3D) yoksa o gösterilir.
    ///
    /// Kullanım (UiAnaMenu.cs, her kare): <see cref="Surdur"/>(goster) sahne hazır ve görünürse true döner (arayüz o zaman
    /// görseli gizler, zeminini saydam yapar). Çağrı kesilince (oyun başladı, arayüz kaldırıldı) sahne kendini yok eder:
    /// kamera, ışık, ekran efektleri, bütün nesneler ve üretilen malzemeler gider; oyunun kamerasına ve şehrine dokunulmaz.
    ///
    /// Sahne:
    ///  • Yol 10 m'lik dilimlerden (Resources/SehirPaketi/Yollar: Yol_cadde_01 / Yol_cadde_agacli, arada Yol_kavsak_cc kavşağı ve
    ///    yan sokak). Dilimler halka hâlinde: kuryenin arkasında kalan dilim öne taşınır (nesne yaratılıp silinmez). İki yanda
    ///    bitişik blok binaları (SehirPaketi/Binalar/Blok_duz_*: tam 10 m, önü +Z); öne taşınan dilimin binaları yedeklerle
    ///    değişir, cadde kendini tekrar etmez. Kaynaklar adla tek tek yüklenir (bütün bina klasörü değil).
    ///  • Kurye: koddan kurulan scooter ve oyunun stilize kuryesi (AnaMenuKosuModel.cs), son oyunun şirket renginde (Renkler).
    ///    İki şerit arasında gezinir, yavaş arabayı ve park etmiş arabayı sollar (şerit değiştirirken yatar, gidon döner),
    ///    karşı şeritten arabalar geçer (KuryeAraclari/Arac_polo_6n2; tekerleri döner).
    ///  • Akşamüstü: alçak sıcak güneş (gölgeli), üç tonlu ortam ışığı, yanan pencere / vitrin / tabela / lamba malzemeleri
    ///    (adlarına göre ışıyan kopya: Cam2_, Cam3_, Vitrin_, Yazi_, YIsik…), lamba ışıltıları ve yerde ışık havuzları, uzakta
    ///    pus perdeleri (Resources/Gorsel/MenuSahne.shader), ekran efektleri (ton eşleme, ışıma, hafif alan derinliği).
    ///  • Kamera kuryenin sol arkasında, hafif sallanır; kurye ekranın sağında kalır (ortada menü paneli var).
    /// u202 yakın plan modeller (Resources/MenuKosu/, Tools/Blender/menu_kosu_modeller.py; Kurye Tycoon > Blender > Ana menü
    /// sahnesinin modellerini üret): varsa (YeniModeller) sahne onlarla kurulur: vitrinli / tenteli / balkonlu cephe modülleri
    /// (Bina_1..5, Bina_Park), dokulu yol dilimleri (Yol_A, Yol_B, Yol_Gecit), kaldırımda donatılar (lamba, ağaç, bank, çöp kutusu,
    /// yangın musluğu, saksı, baba, yaya geçidinde trafik lambası), arabalar (Araba_1..3), sürüş pozunda kuryeli scooter
    /// (KuryeScooter) ve ara sıra sollanan rakip kurye. FBX'lerin kendi malzemelerine güvenilmez: malzeme adından
    /// (MK_ad_rrggbb_pNN_mNN[_eNN]) URP/Lit kurulur (ModelMalzemesi). Kamera, akış, şeritler, trafik ve havuz mantığı aynı.
    /// Modeller yoksa eski sahne (harita modelleri, koddan scooter) kurulur.
    /// Yerleşim: dünyada oyunun haritasından uzakta (Merkez), kendi katmanında (Katman): kamera yalnız bu katmanı çizer,
    /// ekran efektleri yalnız bu katmandaki Volume'dan gelir (oyunun maket efektleri karışmaz). Oyunun güneşi bu sırada
    /// kapalıdır (Gorsel3D.MenuSahnesi). Ölçü metre, yukarı +Y, cadde +Z yönünde.
    /// </summary>
    public class AnaMenuKosu : MonoBehaviour
    {
        const string PrefKey = "KuryeTycoon.AnaMenu3B";   // dil:yok
        /// <summary>Sahnenin katmanı (Unity'nin hazır "TransparentFX" katmanı; oyun kullanmıyor).</summary>
        public const int Katman = 1;
        static readonly Vector3 Merkez = new Vector3(0f, -5000f, 0f);

        const float Dilim = 10f;            // yol karosu ve blok binası (m)
        const int DilimSayisi = 24;         // 240 m (uzak ucu pusun içinde)
        const int KavsakAraligi = 8;        // her 8 dilimde bir kavşak
        const int ArkaDilim = 3;            // kuryenin arkasında tutulan dilim
        const float EskiYolUst = 0.10f;     // asfaltın üstü (eski harita karolarında)
        public const string ModelKlasoru = "MenuKosu";   // dil:yok
        const float Hiz = 13f;              // kuryenin hızı (m/sn)
        static readonly float[] Seritler = { 0.95f, 2.75f };   // kuryenin gezindiği iki iz (yolun sağ yarısı)
        const float KarsiSerit = -3.2f;     // karşıdan gelenler (dış şerit: kameranın solundan geçer)
        const float ParkX = 3.45f;
        const float KameraX = -1.5f;        // kamera kuryenin solunda (karşı yönün iç şeridinin üstünde): kurye ekranın sağında
        static readonly Color Pus = new Color(0.86f, 0.58f, 0.48f);
        static readonly Vector3 GuneseDogru = new Vector3(-0.22f, 0.40f, 0.89f);

        static AnaMenuKosu ornek;
        static bool basarisiz;
        static float sonIstek;
        static Color istenenAna = new Color(0.94f, 0.48f, 0.10f), istenenIkinci = new Color(1f, 0.95f, 0.85f);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { ornek = null; basarisiz = false; sonIstek = 0f; }

        /// <summary>Ayarlar > Grafik: ana menüde hareketli 3D sahne (varsayılan açık). Kapalıyken statik görsel.</summary>
        public static bool Etkin
        {
            get => PlayerPrefs.GetInt(PrefKey, 1) == 1;
            set { PlayerPrefs.SetInt(PrefKey, value ? 1 : 0); PlayerPrefs.Save(); }
        }

        /// <summary>Sahne kurulabilir mi: ayar açık, daha önce hata vermedi, 3D ışık çalışıyor, grafik kalitesi Düşük değil.</summary>
        public static bool Kullanilabilir => Etkin && !basarisiz && Gorsel3D.Active && GrafikKalitesi.Seviye != GrafikKalitesi.Dusuk;

        /// <summary>
        /// Ana menü her kare çağırır. goster: sahne şu an ekranda mı (şirket kurulumu gibi opak ekranlarda false: kamera durur).
        /// Sahne hazır ve çiziliyorsa true (hazırlanırken birkaç kare false: o sırada statik görsel görünür).
        /// </summary>
        public static bool Surdur(bool goster)
        {
            if (!Kullanilabilir || GameBootstrap.I == null || GameBootstrap.I.Started) { Kapat(); return false; }
            sonIstek = Time.realtimeSinceStartup;
            if (ornek == null)
            {
                var go = new GameObject("Ana menü sahnesi (3D)");   // dil:yok
                ornek = go.AddComponent<AnaMenuKosu>();
            }
            ornek.istenenGorunur = goster;
            return ornek.hazir && goster;
        }

        /// <summary>Kuryenin şirket renkleri (son oyunun renkleri; kayıt yoksa varsayılan turuncu / krem).</summary>
        public static void Renkler(Color ana, Color ikinci)
        {
            ana.a = 1f; ikinci.a = 1f;
            if (ana == istenenAna && ikinci == istenenIkinci) return;
            istenenAna = ana; istenenIkinci = ikinci;
            if (ornek != null && ornek.scooter != null) ornek.scooter.Renkler(ana, ikinci);
        }

        /// <summary>Sahneyi tamamen kaldırır (yoksa bir şey yapmaz).</summary>
        public static void Kapat()
        {
            if (ornek == null) return;
            var o = ornek;
            ornek = null;
            o.Yoket();
            Destroy(o.gameObject);
        }

        // ------------------------------------------------------------------ örnek

        class DilimVeri
        {
            public Transform kok;
            public bool kavsak;
            public Transform yolA, yolB;          // düz ve ağaçlı (yalnız biri açık)
            public Transform solYuva, sagYuva;    // binaların oturduğu yer (ön-orta-taban; cepheye dönük)
            public Transform solBina, sagBina;
            public float z;
            public bool sabitYol;                 // u202: yeni yol dilimi ters çevrilmez (şerit çizgileri simetrik değil)
        }

        class Araba
        {
            public Transform kok;
            public readonly List<Transform> tekerler = new List<Transform>();
            public readonly List<Material> govde = new List<Material>();
            public float x, z, v;
            public int tur;      // 0 karşıdan gelen, 1 bizim yönde yavaş, 2 park etmiş
            public bool aktif;
            public bool yalnizYavas;   // u202: rakip kurye (yalnız bizim yönde, yavaş)
        }

        bool hazir, istenenGorunur, yokEdildi;
        Camera kamera;
        Light isik;
        Volume efekt;
        VolumeProfile profil;
        Transform dunya, yedekKok, zemin;
        readonly List<DilimVeri> dilimler = new List<DilimVeri>();
        readonly List<Transform> yedekBinalar = new List<Transform>();
        readonly List<GameObject> binaPrefablar = new List<GameObject>();
        readonly List<Araba> arabalar = new List<Araba>();
        readonly List<Transform> pusPerdeleri = new List<Transform>();
        readonly List<float> pusUzaklik = new List<float>();
        readonly List<Material> uretilenMalzemeler = new List<Material>();
        readonly Dictionary<Material, Material> aksamMalzemesi = new Dictionary<Material, Material>();
        GameObject yolDuz, yolAgacli, yolKavsak, yolGecit;
        readonly List<GameObject> arabaPrefablar = new List<GameObject>();
        // u202: yakın plan modeller
        bool yeniModeller;
        float yolUst = EskiYolUst;      // asfaltın üstü
        float yolYari = Dilim * 0.5f;   // yol karosunun yarı genişliği (binaların cephesi burada)
        GameObject scooterPrefab;
        readonly Dictionary<string, GameObject> donatilar = new Dictionary<string, GameObject>();
        readonly Dictionary<string, Material> modelMalzemesi = new Dictionary<string, Material>();
        readonly List<KosuScooter> rakipler = new List<KosuScooter>();
        const float KaldirimUst = 0.15f, AsfaltYari = 4.4f;   // yeni yol modelinde (menu_kosu_modeller.py ile aynı)
        Material isiltiMat, havuzMat, zeminMat;
        public KosuScooter scooter;
        int ilkDilim, binaSira;
        float enOnZ;
        // sürüş
        float sx = Seritler[0], sz, vx, hiz = Hiz, yatis, yatisHizi, tekerAci, zaman, seritZamani = 5f, sonrakiAraba = 2f, kamX = KameraX, kamXHizi;
        int hedefSerit;
        Color oAmbGok, oAmbUfuk, oAmbZemin;
        AmbientMode oAmbMod;
        bool ortamAlindi;

        void Awake()
        {
            transform.position = Merkez;
            StartCoroutine(Kur());
        }

        bool Adim(System.Action a)
        {
            if (yokEdildi) return false;
            try { a(); return true; }
            catch (System.Exception e)
            {
                Debug.LogWarning("Kurye Tycoon · ana menünün 3D sahnesi kurulamadı, statik görsel kullanılıyor: " + e);   // dil:yok
                basarisiz = true;
                return false;
            }
        }

        /// <summary>Kurulum birkaç kareye yayılır (menü açılırken takılma olmasın); bitene kadar statik görsel görünür.</summary>
        IEnumerator Kur()
        {
            if (!Adim(VarliklariYukle)) yield break;
            yield return null;
            if (!Adim(OrtamKur)) yield break;
            yield return null;
            for (int i = 0; i < DilimSayisi; i++)
            {
                int k = i;
                if (!Adim(() => DilimKur(k))) yield break;
                if (i % 2 == 1) yield return null;
            }
            if (!Adim(YedekleriKur)) yield break;
            yield return null;
            if (!Adim(KuryeVeArabalariKur)) yield break;
            yield return null;
            if (yokEdildi) yield break;
            Adim(() =>
            {
                KosuMesh.Katman(gameObject, Katman);
                Ilerle(0.016f);
                hazir = true;
            });
        }

        void Update()
        {
            if (yokEdildi) return;
            if (basarisiz || !Kullanilabilir || GameBootstrap.I == null || GameBootstrap.I.Started
                || Time.realtimeSinceStartup - sonIstek > 0.75f)
            {
                if (ornek == this) Kapat();
                else { Yoket(); Destroy(gameObject); }
                return;
            }
            if (!hazir) return;
            bool g = istenenGorunur;
            if (kamera.enabled != g)
            {
                kamera.enabled = g;
                isik.enabled = g;
                Gorsel3D.MenuSahnesi = g;
                if (g) OrtamUygula(); else OrtamGeriAl();
            }
            if (!g) return;
            Ilerle(Mathf.Min(Time.unscaledDeltaTime, 0.05f));
        }

        void OnDestroy() { Yoket(); }

        void Yoket()
        {
            if (yokEdildi) return;
            yokEdildi = true;
            hazir = false;
            Gorsel3D.MenuSahnesi = false;
            OrtamGeriAl();
            if (scooter != null) scooter.Yoket();
            foreach (var r in rakipler) r.Yoket();
            rakipler.Clear();
            modelMalzemesi.Clear();
            foreach (var m in uretilenMalzemeler) if (m != null) Destroy(m);
            uretilenMalzemeler.Clear();
            aksamMalzemesi.Clear();
            if (profil != null)
            {
                foreach (var c in profil.components) if (c != null) Destroy(c);
                Destroy(profil);
                profil = null;
            }
            KosuMesh.Bosalt();
            if (ornek == this) ornek = null;
        }

        // ------------------------------------------------------------------ kurulum

        void VarliklariYukle()
        {
            if (YeniModelleriYukle()) return;
            const string yollar = City3D.PackFolder + "/Yollar/";   // dil:yok
            yolDuz = Resources.Load<GameObject>(yollar + "Yol_cadde_01");   // dil:yok
            if (yolDuz == null) yolDuz = Resources.Load<GameObject>(yollar + "Yol_lane_01");   // dil:yok
            if (yolDuz == null) throw new System.InvalidOperationException("yol modeli yok (Resources/" + yollar + "Yol_cadde_01)");   // dil:yok
            yolAgacli = Resources.Load<GameObject>(yollar + "Yol_cadde_agacli");   // dil:yok
            if (yolAgacli == null) yolAgacli = yolDuz;
            yolKavsak = Resources.Load<GameObject>(yollar + "Yol_kavsak_cc");   // dil:yok

            // Blok binaları adla yüklenir: Blok_duz_<kat>k_<sıra>. Orta boylar daha sık; en çok 14 ayrı model.
            var adaylar = new List<string>();
            int[] katlar = { 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 9 };
            foreach (int kat in katlar)
                for (int v = 1; v <= 8; v++) adaylar.Add("Blok_duz_" + kat + "k_" + v);   // dil:yok
            for (int i = adaylar.Count - 1; i > 0; i--)
            {
                int j = Random.Range(0, i + 1);
                (adaylar[i], adaylar[j]) = (adaylar[j], adaylar[i]);
            }
            var gorulen = new HashSet<string>();
            foreach (var ad in adaylar)
            {
                if (binaPrefablar.Count >= 14) break;
                if (!gorulen.Add(ad)) continue;
                var p = Resources.Load<GameObject>(City3D.PackFolder + "/Binalar/" + ad);   // dil:yok
                if (p != null) binaPrefablar.Add(p);
            }
            if (binaPrefablar.Count == 0)
            {
                // blok binası yoksa: stilize paketin binaları
                foreach (var ad in new[] { "Bina_Apartman", "Bina_Dukkan", "Bina_Berhaz", "Bina_Kose" })   // dil:yok
                {
                    var p = Resources.Load<GameObject>(CharacterVisuals.StilizeFolder + "/" + ad);
                    if (p != null) binaPrefablar.Add(p);
                }
            }
            if (binaPrefablar.Count == 0) throw new System.InvalidOperationException("bina modeli yok (Resources/" + City3D.PackFolder + "/Binalar/Blok_duz_*)");   // dil:yok
            var polo = Resources.Load<GameObject>(CharacterVisuals.CarFolder + "/Arac_polo_6n2");   // dil:yok
            if (polo != null) arabaPrefablar.Add(polo);
        }

        /// <summary>
        /// u202: yakın plan modeller (Resources/MenuKosu). Yol, en az üç cephe ve scooter varsa bu set kullanılır (true);
        /// eksikse eski harita modelleriyle devam edilir.
        /// </summary>
        bool YeniModelleriYukle()
        {
            GameObject Yukle(string ad) => Resources.Load<GameObject>(ModelKlasoru + "/" + ad);
            var yolA = Yukle("Yol_A");   // dil:yok
            var sc = Yukle("KuryeScooter");   // dil:yok
            var binalar = new List<GameObject>();
            for (int i = 1; i <= 8; i++)
            {
                var b = Yukle("Bina_" + i);   // dil:yok
                if (b != null) binalar.Add(b);
            }
            if (yolA == null || sc == null || binalar.Count < 3) return false;
            yeniModeller = true;
            yolUst = 0f;
            yolDuz = yolA;
            yolAgacli = Yukle("Yol_B");   // dil:yok
            if (yolAgacli == null) yolAgacli = yolDuz;
            yolGecit = Yukle("Yol_Gecit");   // dil:yok
            yolKavsak = null;            // yan sokak yok: kavşak diliminde yaya geçidi
            scooterPrefab = sc;
            // cepheler karışık sırada; park seyrek (her turda bir)
            for (int i = binalar.Count - 1; i > 0; i--)
            {
                int j = Random.Range(0, i + 1);
                (binalar[i], binalar[j]) = (binalar[j], binalar[i]);
            }
            binaPrefablar.AddRange(binalar);
            var park = Yukle("Bina_Park");   // dil:yok
            if (park != null) binaPrefablar.Add(park);
            binaPrefablar.AddRange(binalar);
            for (int i = 1; i <= 4; i++)
            {
                var a = Yukle("Araba_" + i);   // dil:yok
                if (a != null) arabaPrefablar.Add(a);
            }
            foreach (var ad in new[] { "Lamba", "Agac_1", "Agac_2", "Bank", "Cop", "Musluk", "Saksi", "Trafik", "Baba" })   // dil:yok
            {
                var d = Yukle("Donati_" + ad);   // dil:yok
                if (d != null) donatilar[ad] = d;
            }
            return true;
        }

        /// <summary>
        /// u202: malzeme adından URP/Lit malzeme (FBX'in içe aktarılan malzemesi yerine; ad her zaman korunur).
        /// MK_&lt;ad&gt;_&lt;rrggbb&gt;_p&lt;pürüzlülük %&gt;_m&lt;metal %&gt;[_e&lt;ışıma ×10&gt;]; ad "Doku…" ise Resources/MenuKosu/doku_… dokusu.
        /// SirketRengi* ve tanınmayan adlar olduğu gibi kalır (şirket rengi scooter'da, araba boyası arabada ayrıca kopyalanır).
        /// </summary>
        Material ModelMalzemesi(Material m)
        {
            if (m == null) return null;
            string n = m.name;
            if (!n.StartsWith("MK_")) return AksamMat(m);   // dil:yok
            if (modelMalzemesi.TryGetValue(n, out var var_)) return var_;
            Material sonuc = m;
            var p = n.Split('_');
            if (p.Length >= 5 && p[2].Length == 6 && ColorUtility.TryParseHtmlString("#" + p[2], out var renk))
            {
                float puruz = 0.6f, metal = 0f, isima = 0f;
                for (int i = 3; i < p.Length; i++)
                {
                    if (p[i].Length < 2 || !int.TryParse(p[i].Substring(1), out int v)) continue;
                    if (p[i][0] == 'p') puruz = v / 100f;
                    else if (p[i][0] == 'm') metal = v / 100f;
                    else if (p[i][0] == 'e') isima = v / 10f;
                }
                sonuc = KosuMesh.LitMalzeme(n, renk, 1f - puruz, metal);
                if (p[1].StartsWith("Doku"))   // dil:yok
                {
                    var doku = Resources.Load<Texture2D>(ModelKlasoru + "/doku_" + p[1].Substring(4).ToLowerInvariant());   // dil:yok
                    if (doku != null)
                    {
                        if (sonuc.HasProperty("_BaseMap")) sonuc.SetTexture("_BaseMap", doku);
                        sonuc.mainTexture = doku;
                    }
                    else sonuc.color = p[1].Contains("Asfalt") ? new Color(0.16f, 0.16f, 0.17f) : new Color(0.50f, 0.49f, 0.47f);   // dil:yok
                }
                if (isima > 0f)
                {
                    sonuc.EnableKeyword("_EMISSION");
                    sonuc.SetColor("_EmissionColor", new Color(renk.r * isima, renk.g * isima, renk.b * isima, 1f));
                    sonuc.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
                }
                uretilenMalzemeler.Add(sonuc);
            }
            modelMalzemesi[n] = sonuc;
            return sonuc;
        }

        /// <summary>Yeni modelin bütün malzemelerini adlarından kurulanlarla değiştirir; FBX'in eklediği Animator atılır.</summary>
        void ModelMalzemeleri(GameObject go)
        {
            foreach (var a in go.GetComponentsInChildren<Animator>(true)) Destroy(a);
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                var sm = r.sharedMaterials;
                for (int i = 0; i < sm.Length; i++) sm[i] = ModelMalzemesi(sm[i]);
                r.sharedMaterials = sm;
            }
        }

        Material SahneMat(string ad, Color renk, bool toplamali, bool yumusak, int sira)
        {
            var sh = Shader.Find("KuryeTycoon/MenuSahne");   // dil:yok
            if (sh == null) throw new System.InvalidOperationException("shader yok: KuryeTycoon/MenuSahne (Resources/Gorsel/MenuSahne.shader)");   // dil:yok
            var m = new Material(sh) { name = ad, hideFlags = HideFlags.DontSave, renderQueue = sira };
            m.SetColor("_Renk", renk);   // dil:yok
            m.SetFloat("_Yumusak", yumusak ? 1f : 0f);   // dil:yok
            m.SetFloat("_Src", (float)BlendMode.SrcAlpha);   // dil:yok
            m.SetFloat("_Dst", (float)(toplamali ? BlendMode.One : BlendMode.OneMinusSrcAlpha));   // dil:yok
            uretilenMalzemeler.Add(m);
            return m;
        }

        Transform Yuzey(string ad, Transform ust, Mesh mesh, Material mat)
        {
            var go = new GameObject(ad);
            go.transform.SetParent(ust, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            return go.transform;
        }

        void OrtamKur()
        {
            dunya = new GameObject("Cadde").transform;   // dil:yok
            dunya.SetParent(transform, false);
            yedekKok = new GameObject("Yedek binalar").transform;   // dil:yok
            yedekKok.SetParent(transform, false);

            // kamera: yalnız bu katman, oyunun kamerasının üstünde
            var kgo = new GameObject("Menü kamerası");   // dil:yok
            kgo.transform.SetParent(transform, false);
            kamera = kgo.AddComponent<Camera>();
            kamera.enabled = false;
            kamera.clearFlags = CameraClearFlags.SolidColor;
            kamera.backgroundColor = Pus;
            kamera.cullingMask = 1 << Katman;
            kamera.fieldOfView = 52f;
            kamera.nearClipPlane = 0.3f;
            kamera.farClipPlane = 340f;
            kamera.depth = 60f;
            kamera.allowHDR = true;
            kamera.useOcclusionCulling = false;
            var veri = kamera.GetUniversalAdditionalCameraData();
            if (veri != null)
            {
                veri.renderPostProcessing = true;
                veri.renderShadows = true;
                veri.stopNaN = true;
                veri.antialiasing = GrafikKalitesi.KenarYumusatma;
                veri.volumeLayerMask = 1 << Katman;      // oyunun maket efektleri (tilt-shift) bu kameraya uygulanmaz
            }

            // akşam güneşi: caddenin ucundan, hafif soldan, alçakta
            var igo = new GameObject("Akşam güneşi");   // dil:yok
            igo.transform.SetParent(transform, false);
            isik = igo.AddComponent<Light>();
            isik.enabled = false;
            isik.type = LightType.Directional;
            isik.color = new Color(1f, 0.66f, 0.40f);
            isik.intensity = 1.5f;
            isik.shadows = GrafikKalitesi.YumusakGolge ? LightShadows.Soft : LightShadows.Hard;
            isik.shadowStrength = 0.82f;
            igo.transform.rotation = Quaternion.LookRotation(-GuneseDogru.normalized, Vector3.up);

            // ekran efektleri (yalnız bu katmanda)
            var vgo = new GameObject("Menü ekran efektleri") { layer = Katman };   // dil:yok
            vgo.transform.SetParent(transform, false);
            efekt = vgo.AddComponent<Volume>();
            efekt.isGlobal = true;
            efekt.priority = 20f;
            profil = ScriptableObject.CreateInstance<VolumeProfile>();
            profil.hideFlags = HideFlags.DontSave;
            var ton = profil.Add<Tonemapping>(true);
            ton.mode.Override(TonemappingMode.Neutral);
            var renk = profil.Add<ColorAdjustments>(true);
            renk.postExposure.Override(0.10f);
            renk.contrast.Override(12f);
            renk.saturation.Override(14f);
            var beyaz = profil.Add<WhiteBalance>(true);
            beyaz.temperature.Override(10f);
            if (GrafikKalitesi.Isima)
            {
                var isima = profil.Add<Bloom>(true);
                isima.intensity.Override(0.6f);
                isima.threshold.Override(0.95f);
                isima.scatter.Override(0.7f);
            }
            var kose = profil.Add<Vignette>(true);
            kose.intensity.Override(0.30f);
            kose.smoothness.Override(0.5f);
            if (GrafikKalitesi.Seviye == GrafikKalitesi.Yuksek)
            {
                // hafif alan derinliği: uzak cadde yumuşar, menü öne çıkar
                var derinlik = profil.Add<DepthOfField>(true);
                derinlik.mode.Override(DepthOfFieldMode.Gaussian);
                derinlik.gaussianStart.Override(45f);
                derinlik.gaussianEnd.Override(140f);
                derinlik.gaussianMaxRadius.Override(0.9f);
            }
            efekt.sharedProfile = profil;

            // gökyüzü: kameraya bağlı, uzak düzlemin hemen önünde dikey geçiş; güneşin battığı yerde sıcak hale
            var gokMat = SahneMat("Gök", Color.white, false, false, 2900);   // dil:yok
            var gokRenk = new[] { Pus, Pus, new Color(1f, 0.64f, 0.38f), new Color(0.96f, 0.50f, 0.46f), new Color(0.52f, 0.37f, 0.62f), new Color(0.16f, 0.16f, 0.36f) };
            var gokYer = new[] { 0f, 0.60f, 0.65f, 0.72f, 0.83f, 1f };   // ufuk: kamera 9° aşağı bakıyor
            var gok = Yuzey("Gök", kamera.transform, KosuMesh.Gok(900f, 420f, gokRenk, gokYer), gokMat);   // dil:yok
            gok.localPosition = new Vector3(0f, 0f, 318f);
            var haleMat = SahneMat("Güneş halesi", new Color(1f, 0.72f, 0.40f, 0.85f), true, true, 2905);   // dil:yok
            var hale = Yuzey("Güneş halesi", transform, KosuMesh.Dortgen("birim", 1f, 1f, Color.white, Color.white), haleMat);   // dil:yok
            haleTransform = hale;
            hale.localScale = new Vector3(260f, 260f, 1f);

            // pus perdeleri: caddeyi enine kesen yarı saydam düzlemler (kameradan sabit uzaklıkta, uzaklaştıkça yoğun)
            float[] uzak = { 62f, 90f, 122f, 158f, 198f, 236f };
            float[] alfa = { 0.08f, 0.12f, 0.17f, 0.24f, 0.34f, 0.50f };
            var pusMesh = KosuMesh.Dortgen("pus", 420f, 110f, new Color(1f, 1f, 1f, 1f), new Color(1f, 1f, 1f, 0.45f));   // dil:yok
            for (int i = 0; i < uzak.Length; i++)
            {
                var m = SahneMat("Pus " + i, new Color(Pus.r, Pus.g, Pus.b, alfa[i]), false, false, 2950 + i);   // dil:yok
                var p = Yuzey("Pus " + i, transform, pusMesh, m);   // dil:yok
                pusPerdeleri.Add(p);
                pusUzaklik.Add(uzak[i]);
            }

            // zemin: yolun ve binaların altında koyu düzlem (aralardan boşluk görünmesin)
            zeminMat = KosuMesh.LitMalzeme("Menü zemini", new Color(0.15f, 0.14f, 0.16f), 0.1f, 0f);   // dil:yok
            uretilenMalzemeler.Add(zeminMat);
            zemin = Yuzey("Zemin", transform, KosuMesh.Dortgen("zemin", 700f, 700f, Color.white, Color.white), zeminMat);   // dil:yok
            zemin.localRotation = Quaternion.Euler(90f, 0f, 0f);
            zemin.GetComponent<Renderer>().receiveShadows = true;

            isiltiMat = SahneMat("Lamba ışıltısı", new Color(1f, 0.78f, 0.46f, 0.85f), true, true, 3000);   // dil:yok
            havuzMat = SahneMat("Işık havuzu", new Color(1f, 0.74f, 0.44f, 0.20f), true, true, 2990);   // dil:yok
        }

        Transform haleTransform;

        void OrtamUygula()
        {
            if (!ortamAlindi)
            {
                ortamAlindi = true;
                oAmbMod = RenderSettings.ambientMode;
                oAmbGok = RenderSettings.ambientSkyColor;
                oAmbUfuk = RenderSettings.ambientEquatorColor;
                oAmbZemin = RenderSettings.ambientGroundColor;
            }
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.50f, 0.44f, 0.64f);
            RenderSettings.ambientEquatorColor = new Color(0.64f, 0.46f, 0.42f);
            RenderSettings.ambientGroundColor = new Color(0.26f, 0.20f, 0.20f);
        }

        void OrtamGeriAl()
        {
            if (!ortamAlindi) return;
            ortamAlindi = false;
            RenderSettings.ambientMode = oAmbMod;
            RenderSettings.ambientSkyColor = oAmbGok;
            RenderSettings.ambientEquatorColor = oAmbUfuk;
            RenderSettings.ambientGroundColor = oAmbZemin;
        }

        // ---- akşam malzemeleri: adına göre ışıyan kopya (paylaşılan malzeme dosyası değişmez)

        Material AksamMat(Material m)
        {
            if (m == null) return null;
            if (aksamMalzemesi.TryGetValue(m, out var var_)) return var_;
            string n = m.name;
            Color c = Color.black;
            bool isir = true;
            if (n.StartsWith("Cam2_")) c = new Color(1f, 0.74f, 0.42f) * 1.5f;   // dil:yok
            else if (n.StartsWith("Cam3_")) c = new Color(1f, 0.84f, 0.58f) * 0.85f;   // dil:yok
            else if (n.StartsWith("Vitrin_")) c = new Color(1f, 0.80f, 0.52f) * 1.7f;   // dil:yok
            else if (n.StartsWith("Yazi_")) c = (m.HasProperty("_BaseColor") ? m.GetColor("_BaseColor") : Color.white) * 1.5f;   // dil:yok
            else if (n.StartsWith("YIsik") || n.StartsWith("Isik_") || n.StartsWith("Sari_isik") || n.StartsWith("TSari_isik")) c = new Color(1f, 0.80f, 0.50f) * 3.5f;   // dil:yok
            else if (n.StartsWith("AracFar")) c = new Color(1f, 0.93f, 0.78f) * 2.4f;   // dil:yok
            else if (n.StartsWith("AracStop") && !n.StartsWith("AracStopKoyu")) c = new Color(1f, 0.12f, 0.08f) * 1.5f;   // dil:yok
            else isir = false;
            Material sonuc = m;
            if (isir && m.HasProperty("_EmissionColor"))   // dil:yok
            {
                c.a = 1f;
                sonuc = new Material(m) { name = n, hideFlags = HideFlags.DontSave };
                sonuc.EnableKeyword("_EMISSION");   // dil:yok
                sonuc.SetColor("_EmissionColor", c);   // dil:yok
                sonuc.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
                uretilenMalzemeler.Add(sonuc);
            }
            aksamMalzemesi[m] = sonuc;
            return sonuc;
        }

        void Aksamla(GameObject go)
        {
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                var sm = r.sharedMaterials;
                bool degisti = false;
                for (int i = 0; i < sm.Length; i++)
                {
                    var y = AksamMat(sm[i]);
                    if (y != sm[i]) { sm[i] = y; degisti = true; }
                }
                if (degisti) r.sharedMaterials = sm;
            }
        }

        static Bounds Sinir(GameObject go, out bool var_)
        {
            var rs = go.GetComponentsInChildren<Renderer>(true);
            var_ = rs.Length > 0;
            if (!var_) return new Bounds(Vector3.zero, Vector3.zero);
            var b = rs[0].bounds;
            for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
            return b;
        }

        /// <summary>Modeli bir sarmanın içine kurar (dünya orijininde ölçülür). Çarpıştırıcılar atılır, katman ve akşam malzemeleri verilir.</summary>
        GameObject Ornekle(GameObject prefab, Transform sarma)
        {
            var go = Instantiate(prefab, sarma, false);
            go.name = prefab.name;
            go.transform.localPosition = Vector3.zero;
            go.transform.localRotation = Quaternion.identity;
            foreach (var c in go.GetComponentsInChildren<Collider>(true)) Destroy(c);
            if (yeniModeller) ModelMalzemeleri(go); else Aksamla(go);
            return go;
        }

        /// <summary>Bina: sarmanın orijini cephenin orta-alt noktası, cephe +Z'ye bakar; genişlik 10 m değilse ölçeklenir.</summary>
        Transform BinaSar(GameObject prefab)
        {
            var sarma = new GameObject(prefab.name).transform;
            var go = Ornekle(prefab, sarma);
            if (yeniModeller)
            {
                // yeni cephe modüllerinin orijini zaten cephenin orta-alt noktası (tente ve balkon öne taşar: ölçülmez)
                KosuMesh.Katman(sarma.gameObject, Katman);
                return sarma;
            }
            var b = Sinir(go, out bool var_);
            if (var_)
            {
                go.transform.localPosition = new Vector3(-b.center.x, -b.min.y, -b.max.z);
                if (b.size.x > 0.5f && Mathf.Abs(b.size.x - Dilim) > 0.75f) sarma.localScale = Vector3.one * (Dilim / b.size.x);
            }
            KosuMesh.Katman(sarma.gameObject, Katman);
            return sarma;
        }

        Transform BinaAl()
        {
            if (yedekBinalar.Count > 0)
            {
                int i = Random.Range(0, yedekBinalar.Count);
                var t = yedekBinalar[i];
                yedekBinalar.RemoveAt(i);
                t.gameObject.SetActive(true);
                return t;
            }
            return BinaSar(binaPrefablar[binaSira++ % binaPrefablar.Count]);
        }

        static void Yerlestir(Transform bina, Transform yuva)
        {
            bina.SetParent(yuva, false);
            bina.localPosition = Vector3.zero;
            bina.localRotation = Quaternion.identity;
        }

        static Transform Yuva(Transform ust, Vector3 yer, float donus)
        {
            var t = new GameObject("Yuva").transform;   // dil:yok
            t.SetParent(ust, false);
            t.localPosition = yer;
            t.localRotation = Quaternion.Euler(0f, donus, 0f);
            return t;
        }

        /// <summary>Yol karosu: sarmanın orijini karonun ortası (yükseklik modeldeki gibi). Düz karoda lamba başına ışıltı ve ışık havuzu.</summary>
        Transform YolSar(GameObject prefab, Transform ust, bool lambali)
        {
            var sarma = new GameObject(prefab.name).transform;
            var go = Ornekle(prefab, sarma);
            var b = Sinir(go, out bool var_);
            if (var_)
            {
                if (yeniModeller)
                {
                    // yeni yol dilimi: orijin ortada, boyu (Z) 10 m; yarı genişliği binaların cephe çizgisi
                    yolYari = Mathf.Max(b.extents.x, Dilim * 0.5f);
                }
                else
                {
                    go.transform.localPosition = new Vector3(-b.center.x, 0f, -b.center.z);
                    float boy = Mathf.Max(b.size.x, b.size.z);
                    if (boy > 0.5f && Mathf.Abs(boy - Dilim) > 0.75f) sarma.localScale = Vector3.one * (Dilim / boy);
                }
            }
            foreach (var r in go.GetComponentsInChildren<Renderer>(true)) r.shadowCastingMode = ShadowCastingMode.Off;   // yol gölge atmaz (yalnız alır)
            if (lambali)
            {
                // lamba başı: ışık malzemeli alt mesh'in ortası (karo başına bir lamba)
                var noktalar = new List<Vector3>();
                foreach (var mf in go.GetComponentsInChildren<MeshFilter>(true))
                {
                    var mesh = mf.sharedMesh;
                    var r = mf.GetComponent<Renderer>();
                    if (mesh == null || r == null) continue;
                    var sm = r.sharedMaterials;
                    for (int i = 0; i < sm.Length && i < mesh.subMeshCount; i++)
                    {
                        if (sm[i] == null || !sm[i].name.StartsWith("YIsik")) continue;   // dil:yok
                        Vector3 p = mf.transform.TransformPoint(mesh.GetSubMesh(i).bounds.center);
                        bool yakin = false;
                        foreach (var q in noktalar) if ((q - p).sqrMagnitude < 0.6f) yakin = true;   // hafif model (LOD) aynı lambayı tekrar vermesin
                        if (!yakin) noktalar.Add(p);
                    }
                }
                var birim = KosuMesh.Dortgen("birim", 1f, 1f, Color.white, Color.white);   // dil:yok
                foreach (var p in noktalar)
                {
                    var isilti = Yuzey("Lamba ışıltısı", sarma, birim, isiltiMat);   // dil:yok
                    Vector3 yerel = sarma.InverseTransformPoint(p);
                    isilti.localPosition = yerel + new Vector3(0f, -0.06f, 0f);
                    isilti.localScale = new Vector3(2.4f, 2.4f, 1f);
                    var havuz = Yuzey("Işık havuzu", sarma, birim, havuzMat);   // dil:yok
                    havuz.localPosition = new Vector3(yerel.x, 0.26f, yerel.z);
                    havuz.localRotation = Quaternion.Euler(90f, 0f, 0f);
                    havuz.localScale = new Vector3(9f, 9f, 1f);
                }
            }
            sarma.SetParent(ust, false);
            KosuMesh.Katman(sarma.gameObject, Katman);
            return sarma;
        }

        void DilimKur(int i)
        {
            var d = new DilimVeri { z = (i - ArkaDilim) * Dilim };
            d.kok = new GameObject("Dilim " + i).transform;   // dil:yok
            d.kok.SetParent(dunya, false);
            d.kok.localPosition = new Vector3(0f, 0f, d.z);
            d.kavsak = yolKavsak != null && i % KavsakAraligi == KavsakAraligi / 2;
            if (d.kavsak)
            {
                YolSar(yolKavsak, d.kok, false);
                // yan sokak: iki yana ikişer karo, sokağa bakan birer çift bina, ucunda görüşü kapatan bina
                foreach (float yon in new[] { -1f, 1f })
                {
                    for (int k = 1; k <= 2; k++)
                    {
                        var kol = YolSar(yolDuz, d.kok, false);
                        kol.localPosition = new Vector3(yon * Dilim * k, 0f, 0f);
                        kol.localRotation = Quaternion.Euler(0f, 90f, 0f);
                    }
                    Yerlestir(BinaAl(), Yuva(d.kok, new Vector3(yon * 20f, 0f, 5f), 180f));
                    Yerlestir(BinaAl(), Yuva(d.kok, new Vector3(yon * 20f, 0f, -5f), 0f));
                    Yerlestir(BinaAl(), Yuva(d.kok, new Vector3(yon * 25f, 0f, 0f), yon < 0f ? 90f : -90f));
                }
            }
            else
            {
                // u202: yeni sette her 8 dilimde bir yaya geçidi (trafik lambalı); öbür dilimlerde iki yol çeşidi
                bool gecit = yeniModeller && yolGecit != null && i % KavsakAraligi == KavsakAraligi / 2;
                d.yolA = YolSar(gecit ? yolGecit : yolDuz, d.kok, !yeniModeller);
                d.yolB = !gecit && yolAgacli != yolDuz ? YolSar(yolAgacli, d.kok, !yeniModeller) : null;
                d.sabitYol = yeniModeller;
                if (yeniModeller) DonatilariKur(d, i, gecit);
                // bina cephesi yola bakar: soldaki +X'e (Y'de +90), sağdaki −X'e
                d.solYuva = Yuva(d.kok, new Vector3(-yolYari, 0f, 0f), 90f);
                d.sagYuva = Yuva(d.kok, new Vector3(yolYari, 0f, 0f), -90f);
                d.solBina = BinaAl(); Yerlestir(d.solBina, d.solYuva);
                d.sagBina = BinaAl(); Yerlestir(d.sagBina, d.sagYuva);
                YolSec(d);
            }
            dilimler.Add(d);
            enOnZ = d.z;
        }

        void YolSec(DilimVeri d)
        {
            bool agacli = d.yolB != null && Random.value < 0.45f;
            d.yolA.gameObject.SetActive(!agacli);
            if (d.yolB != null) d.yolB.gameObject.SetActive(agacli);
            // lamba karonun tek yanında: karo rastgele ters çevrilir (lambalar iki yana dağılsın)
            var don = Quaternion.Euler(0f, !d.sabitYol && Random.value < 0.5f ? 180f : 0f, 0f);
            d.yolA.localRotation = don;
            if (d.yolB != null) d.yolB.localRotation = don;
        }

        void YedekleriKur()
        {
            for (int i = 0; i < 8; i++)
            {
                var b = BinaSar(binaPrefablar[binaSira++ % binaPrefablar.Count]);
                b.SetParent(yedekKok, false);
                b.gameObject.SetActive(false);
                yedekBinalar.Add(b);
            }
        }

        /// <summary>Öne taşınan dilim: binaları yedeklerle değişir, yol türü ve lamba yanı yeniden seçilir.</summary>
        void DilimiYenile(DilimVeri d)
        {
            if (d.kavsak) return;
            d.solBina = Degistir(d.solBina, d.solYuva);
            d.sagBina = Degistir(d.sagBina, d.sagYuva);
            YolSec(d);
        }

        Transform Degistir(Transform eski, Transform yuva)
        {
            if (yedekBinalar.Count == 0) return eski;
            var yeni = BinaAl();
            Yerlestir(yeni, yuva);
            eski.SetParent(yedekKok, false);
            eski.gameObject.SetActive(false);
            yedekBinalar.Add(eski);
            return yeni;
        }

        /// <summary>
        /// u202: dilimin kaldırım donatıları (bir kez kurulur, dilimle birlikte taşınır). Lamba iki dilimde bir, sırayla sol ve
        /// sağ kaldırımda (başındaki "Isik" çocuğuna ışıltı ve yerde ışık havuzu); lambasız yanda ağaç; cephe önünde bank / saksı,
        /// bordür kenarında çöp kutusu / yangın musluğu / baba. Yaya geçidinde iki yanda trafik lambası.
        /// Modellerin önü +Z: soldaki kaldırımda yola (+X) dönmek için Y'de +90, sağda −90.
        /// </summary>
        void DonatilariKur(DilimVeri d, int sira, bool gecit)
        {
            float bordur = AsfaltYari + 0.22f;            // kaldırımın yol kenarı
            float kenarX = bordur + 0.55f, cepheX = yolYari - 0.75f;
            var birim = KosuMesh.Dortgen("birim", 1f, 1f, Color.white, Color.white);   // dil:yok
            Transform Koy(string ad, float x, float z, float donus)
            {
                if (!donatilar.TryGetValue(ad, out var prefab)) return null;
                var sarma = new GameObject(prefab.name).transform;
                Ornekle(prefab, sarma);
                sarma.SetParent(d.kok, false);
                sarma.localPosition = new Vector3(x, KaldirimUst, z);
                sarma.localRotation = Quaternion.Euler(0f, donus, 0f);
                return sarma;
            }
            if (gecit)
            {
                // bize bakan lamba sağda (geçidin önünde), karşı yöne bakan solda
                Koy("Trafik", kenarX - 0.2f, -2.4f, 180f);   // dil:yok
                Koy("Trafik", -(kenarX - 0.2f), 2.4f, 0f);   // dil:yok
                return;
            }
            int lambaYani = sira % 2 == 0 ? (sira % 4 == 0 ? -1 : 1) : 0;
            foreach (int yan in new[] { -1, 1 })
            {
                float don = yan < 0 ? 90f : -90f;
                if (yan == lambaYani)
                {
                    var lamba = Koy("Lamba", yan * kenarX, 0f, don);   // dil:yok
                    if (lamba != null)
                    {
                        Transform isik = null;
                        foreach (var tr in lamba.GetComponentsInChildren<Transform>(true)) if (tr.name == "Isik") { isik = tr; break; }   // dil:yok
                        Vector3 yer = isik != null ? d.kok.InverseTransformPoint(isik.position) : new Vector3(yan * (kenarX - 1.05f), KaldirimUst + 4.9f, 0f);
                        var isilti = Yuzey("Lamba ışıltısı", d.kok, birim, isiltiMat);   // dil:yok
                        isilti.localPosition = yer;
                        isilti.localScale = new Vector3(2.6f, 2.6f, 1f);
                        var havuz = Yuzey("Işık havuzu", d.kok, birim, havuzMat);   // dil:yok
                        havuz.localPosition = new Vector3(yer.x, yolUst + 0.03f, yer.z);
                        havuz.localRotation = Quaternion.Euler(90f, 0f, 0f);
                        havuz.localScale = new Vector3(10f, 10f, 1f);
                    }
                }
                else if (Random.value < 0.62f)
                    Koy(Random.value < 0.6f ? "Agac_1" : "Agac_2", yan * (kenarX + 0.1f), Random.Range(-2.5f, 2.5f), Random.Range(0f, 360f));   // dil:yok
                float zar = Random.value;
                if (zar < 0.22f) Koy("Bank", yan * (cepheX - 0.1f), Random.Range(-3f, 3f), don);   // dil:yok
                else if (zar < 0.42f) Koy("Saksi", yan * cepheX, Random.Range(-3.5f, 3.5f), don + 90f);   // dil:yok
                zar = Random.value;
                float kz = Random.Range(3.2f, 4.4f) * (Random.value < 0.5f ? -1f : 1f);
                if (zar < 0.20f) Koy("Cop", yan * (kenarX + 0.15f), kz, don);   // dil:yok
                else if (zar < 0.34f) Koy("Musluk", yan * (kenarX - 0.1f), kz, don);   // dil:yok
                else if (zar < 0.50f) { Koy("Baba", yan * (kenarX - 0.2f), kz, 0f); Koy("Baba", yan * (kenarX - 0.2f), kz - Mathf.Sign(kz) * 1.6f, 0f); }   // dil:yok
            }
        }

        void KuryeVeArabalariKur()
        {
            if (yeniModeller && scooterPrefab != null) scooter = KosuScooter.ModeldenKur(scooterPrefab, transform, Katman, ModelMalzemesi);
            if (scooter == null) scooter = KosuScooter.Kur(transform, Katman);
            scooter.Renkler(istenenAna, istenenIkinci);
            // far ışıltısı ve önündeki yola düşen ışık
            var birim = KosuMesh.Dortgen("birim", 1f, 1f, Color.white, Color.white);   // dil:yok
            var farIsilti = Yuzey("Far ışıltısı", scooter.onTakim, birim, isiltiMat);   // dil:yok
            farIsilti.localPosition = scooter.farYerel;
            farIsilti.localScale = new Vector3(0.9f, 0.9f, 1f);
            var farHavuz = Yuzey("Far havuzu", scooter.kok, birim, havuzMat);   // dil:yok
            farHavuz.localPosition = new Vector3(0f, 0.04f, 4.2f);
            farHavuz.localRotation = Quaternion.Euler(90f, 0f, 0f);
            farHavuz.localScale = new Vector3(4.5f, 8f, 1f);
            // u203: sürücü için yumuşak dolgu ışığı (kameranın yanından, sol arkadan yukarıdan): koyu şirket renginde ve binaların
            // gölgesinde de kask, omuzlar ve mont seçilsin. Gölgesiz, kısa menzilli nokta ışık; scooter'la birlikte gider.
            var dolguGo = new GameObject("Sürücü dolgu ışığı");   // dil:yok
            dolguGo.transform.SetParent(scooter.kok, false);
            dolguGo.transform.localPosition = new Vector3(-1.6f, 2.6f, -2.4f);
            var dolgu = dolguGo.AddComponent<Light>();
            dolgu.type = LightType.Point;
            dolgu.color = new Color(1f, 0.90f, 0.78f);
            dolgu.intensity = 4.5f;
            dolgu.range = 6.5f;
            dolgu.shadows = LightShadows.None;

            if (arabaPrefablar.Count == 0) return;
            var renkler = AracRenkleri.Polo6N2;
            for (int i = 0; i < 5; i++)
            {
                var a = new Araba();
                a.kok = new GameObject("Araba " + i).transform;   // dil:yok
                var go = Ornekle(arabaPrefablar[i % arabaPrefablar.Count], a.kok);
                var b = Sinir(go, out bool var_);
                if (var_ && !yeniModeller)   // yeni arabaların orijini zaten ortada, yerde; ölçüleri metre
                {
                    // burun +Z; tekerlekler yerde, gövde ortada
                    go.transform.localPosition = new Vector3(-b.center.x, -b.min.y, -b.center.z);
                    float boy = Mathf.Max(b.size.z, b.size.x);
                    if (boy > 0.01f && (boy < 3f || boy > 5f)) a.kok.localScale = Vector3.one * (3.72f / boy);
                }
                Color renk = Color.white;
                if (renkler != null && renkler.Length > 0) ColorUtility.TryParseHtmlString(renkler[Random.Range(0, renkler.Length)].hex, out renk);
                foreach (var r in go.GetComponentsInChildren<Renderer>(true))
                {
                    var sm = r.sharedMaterials;
                    bool degisti = false;
                    for (int k = 0; k < sm.Length; k++)
                    {
                        if (sm[k] == null || !(sm[k].name.StartsWith("Araba_") || sm[k].name.StartsWith("MK_ArabaBoya"))) continue;   // dil:yok
                        var kopya = new Material(sm[k]) { name = sm[k].name, hideFlags = HideFlags.DontSave };
                        kopya.color = renk;
                        uretilenMalzemeler.Add(kopya);
                        a.govde.Add(kopya);
                        sm[k] = kopya;
                        degisti = true;
                    }
                    if (degisti) r.sharedMaterials = sm;
                }
                foreach (var t in go.GetComponentsInChildren<Transform>(true))
                    if (t.name.StartsWith("Teker_")) a.tekerler.Add(t);   // dil:yok
                a.kok.SetParent(transform, false);
                a.kok.gameObject.SetActive(false);
                arabalar.Add(a);
            }
            // u202: rakip kurye (aynı scooter modeli, başka renkte): bizim yönde yavaş gider, kurye onu sollar
            if (yeniModeller && scooterPrefab != null)
            {
                var rakip = KosuScooter.ModeldenKur(scooterPrefab, transform, Katman, ModelMalzemesi);
                if (rakip != null)
                {
                    rakip.Renkler(new Color(0.80f, 0.16f, 0.20f), new Color(0.96f, 0.94f, 0.90f));
                    rakip.Poz(0f, 0f, 0f);
                    rakipler.Add(rakip);
                    var a = new Araba { kok = rakip.kok, yalnizYavas = true };
                    a.tekerler.Add(rakip.onTeker);
                    a.tekerler.Add(rakip.arkaTeker);
                    a.kok.gameObject.SetActive(false);
                    arabalar.Add(a);
                }
            }
        }

        // ------------------------------------------------------------------ her kare

        void Ilerle(float dt)
        {
            if (dt <= 0f) return;
            zaman += dt;

            // ---- şerit seçimi: öndeki engelden (yavaş ya da park etmiş araba) kaç, yoksa ara sıra şerit değiştir
            float hedefHiz = Hiz;
            Araba engel = null;
            foreach (var a in arabalar)
                if (a.aktif && a.tur != 0 && a.z > sz - 5f && (engel == null || a.z < engel.z)) engel = a;
            if (engel != null)
            {
                int engelSeridi = engel.x > (Seritler[0] + Seritler[1]) * 0.5f ? 1 : 0;
                float mesafe = engel.z - sz;
                if (engelSeridi == hedefSerit && mesafe < 40f)
                {
                    hedefSerit = 1 - engelSeridi;
                    seritZamani = zaman + Random.Range(5f, 9f);
                }
                // şerit değişimi bitmeden çok yaklaştıysa arkasında yavaşla
                if (Mathf.Abs(sx - engel.x) < 1.25f && mesafe > 0f && mesafe < 13f) hedefHiz = Mathf.Max(engel.v, 4f);
            }
            else if (zaman > seritZamani)
            {
                hedefSerit = 1 - hedefSerit;
                seritZamani = zaman + Random.Range(6f, 11f);
            }
            hiz = Mathf.MoveTowards(hiz, hedefHiz, (hedefHiz < hiz ? 16f : 5f) * dt);

            float oncekiVx = vx;
            sx = Mathf.SmoothDamp(sx, Seritler[hedefSerit], ref vx, 0.55f, 6f, dt);
            float ax = (vx - oncekiVx) / dt;
            sz += hiz * dt;

            // ---- scooter: sapma, yatış (dönüşün içine), gidon, tekerler, süspansiyon
            float yatisHedef = Mathf.Clamp(-(vx * 8.5f + ax * 1.3f), -24f, 24f);
            yatis = Mathf.SmoothDamp(yatis, yatisHedef, ref yatisHizi, 0.16f, 400f, dt);
            float sapma = Mathf.Atan2(vx, Mathf.Max(hiz, 1f)) * Mathf.Rad2Deg;
            scooter.kok.localPosition = new Vector3(sx, yolUst, sz);
            scooter.kok.localRotation = Quaternion.Euler(0f, sapma, 0f);
            float zipla = Mathf.Sin(zaman * 9.1f) * 0.006f + Mathf.Sin(zaman * 5.3f + 1.2f) * 0.005f;
            scooter.yatis.localPosition = new Vector3(0f, zipla, 0f);
            scooter.yatis.localRotation = Quaternion.Euler(0f, 0f, yatis);
            tekerAci = Mathf.Repeat(tekerAci + hiz * dt / scooter.tekerYaricap * Mathf.Rad2Deg, 360f);
            scooter.GidonVeTeker(Mathf.Clamp(vx * 3.5f, -9f, 9f), tekerAci);
            float bak = Mathf.Clamp(vx * 9f, -24f, 24f) + Mathf.Sin(zaman * 0.37f) * 5f;
            scooter.Poz(-yatis, bak, zaman);

            // ---- arabalar
            ArabalariIlerlet(dt);

            // ---- dilimler: arkada kalan öne
            for (int guvenlik = 0; guvenlik < 4; guvenlik++)
            {
                var d = dilimler[ilkDilim];
                if (d.z > sz - (ArkaDilim + 0.5f) * Dilim) break;
                d.z = enOnZ + Dilim;
                enOnZ = d.z;
                d.kok.localPosition = new Vector3(0f, 0f, d.z);
                DilimiYenile(d);
                ilkDilim = (ilkDilim + 1) % dilimler.Count;
            }

            // ---- kamera: kuryenin sol arkasında, hafif sallantılı; kurye ekranın sağında kalır
            float kamHedef = KameraX + (sx - Seritler[0]) * 0.22f;
            kamX = Mathf.SmoothDamp(kamX, kamHedef, ref kamXHizi, 0.9f, 10f, dt);
            float g1 = Mathf.PerlinNoise(zaman * 0.9f, 3.1f) - 0.5f, g2 = Mathf.PerlinNoise(7.7f, zaman * 1.1f) - 0.5f, g3 = Mathf.PerlinNoise(zaman * 0.5f, 11.3f) - 0.5f;
            var kt = kamera.transform;
            // u203: kamera biraz daha yukarıda ve aşağı bakıyor (2,35 m / 6° → 2,75 m / 9°): sürücünün kaskı ve omuzları sırt çantasının üstünden görünür
            kt.localPosition = new Vector3(kamX + g1 * 0.07f, 2.75f + g2 * 0.05f + zipla, sz - 5.6f - (hiz - Hiz) * 0.06f);
            kt.localRotation = Quaternion.Euler(9f + g2 * 0.5f, 5.5f + g1 * 0.7f + (sx - Seritler[0]) * 1.1f, g3 * 0.8f - yatis * 0.04f);

            // ---- kameraya göre duranlar: pus perdeleri, zemin, güneş halesi
            for (int i = 0; i < pusPerdeleri.Count; i++)
                pusPerdeleri[i].localPosition = new Vector3(0f, 52f, kt.localPosition.z + pusUzaklik[i]);
            zemin.localPosition = new Vector3(0f, -0.04f, sz + 100f);
            if (haleTransform != null)
            {
                haleTransform.localPosition = kt.localPosition + GuneseDogru.normalized * 300f;
                haleTransform.localRotation = Quaternion.identity;
            }

            // ---- sayılar büyümesin: 500 m'de bir her şey geri alınır (dilim boyunun katı: görüntü değişmez)
            if (sz > 500f) GeriAl(500f);
        }

        void GeriAl(float k)
        {
            sz -= k;
            enOnZ -= k;
            foreach (var d in dilimler)
            {
                d.z -= k;
                d.kok.localPosition = new Vector3(0f, 0f, d.z);
            }
            foreach (var a in arabalar) a.z -= k;
        }

        void ArabalariIlerlet(float dt)
        {
            if (arabalar.Count == 0) return;
            bool engelVar = false;
            foreach (var a in arabalar)
            {
                if (!a.aktif) continue;
                a.z += (a.tur == 0 ? -a.v : a.v) * dt;
                if (a.z < sz - 28f || a.z > sz + 270f)
                {
                    a.aktif = false;
                    a.kok.gameObject.SetActive(false);
                    continue;
                }
                if (a.tur != 0 && a.z > sz - 6f) engelVar = true;
                a.kok.localPosition = new Vector3(a.x, yolUst, a.z);
                if (a.v > 0.01f)
                {
                    float aci = a.v * dt / 0.29f * Mathf.Rad2Deg;
                    foreach (var t in a.tekerler) t.Rotate(aci, 0f, 0f, Space.Self);
                }
            }
            if (zaman < sonrakiAraba) return;
            sonrakiAraba = zaman + Random.Range(1.6f, 4.2f);
            Araba bos = null;
            int bosSayisi = 0;
            foreach (var a in arabalar)
            {
                if (a.aktif || (a.yalnizYavas && engelVar)) continue;
                if (Random.Range(0, ++bosSayisi) == 0) bos = a;    // boştakilerden rastgele biri
            }
            if (bos == null) return;
            // bizim tarafta aynı anda tek engel: kuryenin kaçacak şeridi hep boş kalır
            float zar = Random.value;
            bos.tur = bos.yalnizYavas ? 1 : engelVar || zar < 0.55f ? 0 : zar < 0.80f ? 1 : 2;
            if (bos.tur == 0) { bos.x = KarsiSerit; bos.v = Random.Range(9f, 13f); bos.z = sz + 235f; }
            else if (bos.tur == 1) { bos.x = Seritler[Random.Range(0, 2)]; bos.v = Random.Range(5.5f, 7.5f); bos.z = sz + 150f; }
            else { bos.x = ParkX; bos.v = 0f; bos.z = sz + 215f; }
            bos.aktif = true;
            bos.kok.localRotation = Quaternion.Euler(0f, bos.tur == 0 ? 180f : 0f, 0f);
            bos.kok.localPosition = new Vector3(bos.x, yolUst, bos.z);
            bos.kok.gameObject.SetActive(true);
        }
    }
}
