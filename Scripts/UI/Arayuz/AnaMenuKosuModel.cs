using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u199: ana menünün 3D sahnesindeki (AnaMenuKosu.cs) kurye ve scooter'ı.
    ///  • Scooter depoda model olarak yok: burada koddan kurulur (yuvarlatılmış kutu, silindir ve simit; URP/Lit malzemeler).
    ///    Yerel eksenler: ileri +Z, yukarı +Y, orijin iki tekerin ortasında yerde. Gövde ve kasa şirket renginde (Renkler).
    ///  • Sürücü oyunun kendi stilize kuryesi (Resources/Stilize/Kurye: sırtında termal çanta, kask; "SirketRengi" malzemeleri).
    ///    Animatörü kaldırılır, kemikleri elle oturma pozuna getirilir (uyluklar öne, dizler bükük, kollar gidonda) ve her kare
    ///    hafifçe oynatılır (yatış, kafa, nefes). Kemik açıları Tools/Blender/varlik_uretici.py'deki "pedal" pozundan uyarlandı:
    ///    Blender'da X ekseni etrafındaki dönüş, Unity'de modelin sağ ekseni etrafında aynı açıdır.
    ///    Prefabdaki kayıtlı poz yürüme animasyonunun ilk karesi (sol diz 46°, kollar −16° …): açılar ona göre farkla verilir.
    ///    Kurye prefabı yoksa sürücüsüz scooter (arkasında teslimat kutusuyla) çizilir.
    /// </summary>
    public class KosuScooter
    {
        public Transform kok;          // yerde, yol üstünde (konum ve sapma)
        public Transform yatis;        // yatış (Z ekseni) ve süspansiyon
        public Transform onTakim;      // gidon ekseni (ön teker, çatal, gidon)
        public Transform onTeker, arkaTeker;
        public Transform surucu;       // kurye modelinin kökü (yoksa null)
        public Renderer farIsik;
        /// <summary>Far ışıltısının ön takıma göre yeri ve tekerin yarıçapı (koddan scooter ile model farklı).</summary>
        public Vector3 farYerel = new Vector3(0f, 0.28f, 0.10f);
        public float tekerYaricap = TekerYaricap;
        // u202: Blender modelinden kurulduysa (ModeldenKur): parçaların kendi duruşları ve sürücünün iki parçası
        bool modelden;
        Quaternion onTakimDurus = Quaternion.identity, onTekerDurus = Quaternion.identity, arkaTekerDurus = Quaternion.identity;

        // sürücü kemikleri
        readonly Dictionary<string, Transform> kemik = new Dictionary<string, Transform>();
        readonly Dictionary<string, Quaternion> kayitli = new Dictionary<string, Quaternion>();
        readonly List<Material> malzemeler = new List<Material>();
        readonly List<Material> anaRenkli = new List<Material>(), ikinciRenkli = new List<Material>();
        Color ana = new Color(0.94f, 0.48f, 0.10f), ikinci = new Color(1f, 0.95f, 0.85f);

        public const float TekerYaricap = 0.24f;
        const float SeleUst = 0.78f;
        const float KalcaZ = -0.27f;       // sürücünün kalçası (scooter'ın yerel Z'si)

        // Kemik sırası: ebeveyn önce. Değerler: hedef açı (derece, modelin sağ ekseni etrafında) − prefabda kayıtlı açı.
        static readonly string[] KemikSirasi = { "Hips", "Spine", "Head", "LeftArm", "LeftForeArm", "RightArm", "RightForeArm", "LeftUpLeg", "LeftLeg", "RightUpLeg", "RightLeg" };   // dil:yok
        static float Kayitli(string k)
        {
            switch (k)
            {
                case "Spine": return 4f;   // dil:yok
                case "Head": return -3f;   // dil:yok
                case "LeftForeArm":   // dil:yok
                case "RightForeArm": return -16f;   // dil:yok
                case "LeftLeg": return 46f;   // dil:yok
                case "RightLeg": return 4f;   // dil:yok
                default: return 0f;
            }
        }

        /// <summary>
        /// u202: Blender modelinden (Resources/MenuKosu/KuryeScooter: Tools/Blender/menu_kosu_modeller.py). Model sürüş pozunda;
        /// parçalar ada göre bulunur: OnTakim (gidon ekseni), Teker_On, Teker_Arka (sürücü gövde meshinde). Malzemeler adlarından kurulur
        /// (malzeme: AnaMenuKosu.ModelMalzemesi); SirketRengi* malzemeleri bu scooter'a özel kopyalanır (Renkler boyar).
        /// Parçalar bulunamazsa null (çağıran koddan kurulan scooter'a düşer).
        /// </summary>
        public static KosuScooter ModeldenKur(GameObject prefab, Transform ust, int katman, System.Func<Material, Material> malzeme)
        {
            var s = new KosuScooter();
            s.kok = Bos("Kurye scooter", ust);   // dil:yok
            s.yatis = Bos("Yatış", s.kok);   // dil:yok
            var go = Object.Instantiate(prefab, s.yatis, false);
            go.name = prefab.name;
            go.transform.localPosition = Vector3.zero;
            go.transform.localRotation = Quaternion.identity;
            foreach (var a in go.GetComponentsInChildren<Animator>(true)) Object.Destroy(a);
            foreach (var c in go.GetComponentsInChildren<Collider>(true)) Object.Destroy(c);
            foreach (var tr in go.GetComponentsInChildren<Transform>(true))
            {
                switch (tr.name)
                {
                    case "OnTakim": s.onTakim = tr; break;   // dil:yok
                    case "Teker_On": s.onTeker = tr; break;   // dil:yok
                    case "Teker_Arka": s.arkaTeker = tr; break;   // dil:yok
                }
            }
            if (s.onTakim == null || s.onTeker == null || s.arkaTeker == null)
            {
                Debug.LogWarning("Kurye Tycoon · KuryeScooter modelinde parçalar bulunamadı (OnTakim, Teker_On, Teker_Arka); koddan kurulan scooter kullanılıyor.");   // dil:yok
                Object.Destroy(s.kok.gameObject);
                return null;
            }
            s.modelden = true;
            // FBX'te üç hareketli parça da kökün doğrudan çocuğu, yerleri modelden gelir (elle konumlama yok);
            // ön teker gidonla dönsün diye burada, dünya konumu korunarak gidona bağlanır
            if (s.onTeker.parent != s.onTakim) s.onTeker.SetParent(s.onTakim, true);
            s.onTakimDurus = s.onTakim.localRotation;
            s.onTekerDurus = s.onTeker.localRotation;
            s.arkaTekerDurus = s.arkaTeker.localRotation;
            s.tekerYaricap = 0.26f;
            s.farYerel = s.onTakim.InverseTransformPoint(s.kok.TransformPoint(new Vector3(0f, 1.20f, 0.56f)));   // farın önü (modelde)
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                var sm = r.sharedMaterials;
                for (int i = 0; i < sm.Length; i++)
                {
                    var m = sm[i];
                    if (m == null) continue;
                    bool ikinciMi = m.name.StartsWith("SirketRengi2");   // dil:yok
                    if (ikinciMi || m.name.StartsWith("SirketRengi"))   // dil:yok
                    {
                        // aynı addaki malzeme bu scooter'da tek kopya
                        Material kopya = null;
                        foreach (var k in ikinciMi ? s.ikinciRenkli : s.anaRenkli) if (k != null) { kopya = k; break; }
                        if (kopya == null)
                        {
                            kopya = KosuMesh.LitMalzeme(m.name, ikinciMi ? s.ikinci : s.ana, ikinciMi ? 0.5f : 0.62f, ikinciMi ? 0f : 0.1f);
                            s.malzemeler.Add(kopya);
                            (ikinciMi ? s.ikinciRenkli : s.anaRenkli).Add(kopya);
                        }
                        sm[i] = kopya;
                    }
                    else if (MarkaDokusu.MarkaMi(m))
                    {
                        // marka levhası (modelde varsa): bu scooter'a özel kopya, markanın dokusuyla
                        var kopya = new Material(m) { name = m.name, hideFlags = HideFlags.DontSave };
                        MarkaDokusu.Bagla(kopya);
                        s.malzemeler.Add(kopya);
                        sm[i] = kopya;
                    }
                    else if (malzeme != null) sm[i] = malzeme(m);
                }
                r.sharedMaterials = sm;
            }
            KosuMesh.Katman(s.kok.gameObject, katman);
            return s;
        }

        /// <summary>Gidon açısı (derece) ve tekerlerin dönüşü (derece); modelde parçaların kendi duruşunun üstüne.</summary>
        public void GidonVeTeker(float gidon, float tekerAci)
        {
            onTakim.localRotation = onTakimDurus * Quaternion.Euler(0f, gidon, 0f);
            var don = Quaternion.Euler(tekerAci, 0f, 0f);
            onTeker.localRotation = onTekerDurus * don;
            arkaTeker.localRotation = arkaTekerDurus * don;
        }

        /// <summary>Scooter'ı ve (varsa) sürücüyü kurar. katman: sahnenin katmanı.</summary>
        public static KosuScooter Kur(Transform ust, int katman)
        {
            var s = new KosuScooter();
            s.kok = Bos("Kurye scooter", ust);   // dil:yok
            s.yatis = Bos("Yatış", s.kok);   // dil:yok
            var govde = Bos("Gövde", s.yatis);   // dil:yok

            var boya = s.Mat("Scooter boya", s.ana, 0.72f, 0.15f, true);   // dil:yok
            var krem = s.Mat("Scooter krem", s.ikinci, 0.6f, 0f, false, true);   // dil:yok
            var lastik = s.Mat("Lastik", new Color(0.06f, 0.06f, 0.07f), 0.25f, 0f);   // dil:yok
            var krom = s.Mat("Krom", new Color(0.78f, 0.80f, 0.84f), 0.85f, 0.9f);   // dil:yok
            var koyu = s.Mat("Koyu", new Color(0.10f, 0.09f, 0.11f), 0.45f, 0.1f);   // dil:yok
            var deri = s.Mat("Sele", new Color(0.20f, 0.13f, 0.10f), 0.35f, 0f);   // dil:yok
            var farMat = s.Mat("Far", new Color(1f, 0.93f, 0.78f), 0.6f, 0f);   // dil:yok
            Isit(farMat, new Color(1f, 0.86f, 0.62f) * 3.2f);
            var stopMat = s.Mat("Stop", new Color(0.9f, 0.12f, 0.08f), 0.5f, 0f);   // dil:yok
            Isit(stopMat, new Color(1f, 0.10f, 0.06f) * 2.4f);

            // arka teker ve gövde
            s.arkaTeker = Teker(govde, new Vector3(0f, TekerYaricap, -0.62f), lastik, krom, koyu);
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.38f, 0.10f, 0.62f), 0.045f), boya, new Vector3(0f, 0.31f, 0.04f));           // ayaklık
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.30f, 0.014f, 0.48f), 0.006f), koyu, new Vector3(0f, 0.366f, 0.04f));          // paspas
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.44f, 0.44f, 0.84f), 0.17f), boya, new Vector3(0f, 0.53f, -0.44f));            // arka gövde
            foreach (float x in new[] { -0.222f, 0.222f })
                Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.012f, 0.07f, 0.54f), 0.005f), krem, new Vector3(x, 0.52f, -0.44f));        // yan şerit
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.26f, 0.18f, 0.22f), 0.05f), koyu, new Vector3(0f, 0.33f, -0.46f));             // motor kapağı
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.33f, 0.10f, 0.50f), 0.045f), deri, new Vector3(0f, SeleUst - 0.05f, -0.26f)); // sele
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.31f, 0.12f, 0.28f), 0.05f), deri, new Vector3(0f, SeleUst - 0.03f, -0.60f));
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.12f, 0.05f, 0.03f), 0.012f), stopMat, new Vector3(0f, 0.64f, -0.865f));        // stop
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.19f, 0.12f, 0.012f), 0.004f), s.Mat("Plaka", new Color(0.93f, 0.92f, 0.88f), 0.3f, 0f),   // dil:yok
                  new Vector3(0f, 0.50f, -0.872f), Quaternion.Euler(-8f, 0f, 0f));
            // ön siperlik (sürücüye doğru yatık) ve orta krem şerit
            var siperDonus = Quaternion.Euler(-15f, 0f, 0f);
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.48f, 0.74f, 0.10f), 0.045f), boya, new Vector3(0f, 0.70f, 0.42f), siperDonus);
            Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.10f, 0.58f, 0.03f), 0.012f), krem, new Vector3(0f, 0.72f, 0.478f), siperDonus);
            // yan sehpa (kapalı)
            Parca(govde, KosuMesh.Silindir(0.014f, 0.26f, 10), krom, new Vector3(0.17f, 0.21f, -0.12f), Quaternion.Euler(78f, 0f, 0f));

            // ön takım: gidon ekseninde döner
            s.onTakim = Bos("Ön takım", govde);   // dil:yok
            s.onTakim.localPosition = new Vector3(0f, 0.80f, 0.50f);
            var ot = s.onTakim;
            Vector3 O(float x, float y, float z) => new Vector3(x, y - 0.80f, z - 0.50f);
            s.onTeker = Teker(ot, O(0f, TekerYaricap, 0.64f), lastik, krom, koyu);
            Parca(ot, KosuMesh.YuvarlakKutu(new Vector3(0.17f, 0.12f, 0.46f), 0.055f), boya, O(0f, 0.505f, 0.64f));                         // çamurluk
            foreach (float x in new[] { -0.085f, 0.085f })
                Cubuk(ot, O(x, TekerYaricap, 0.64f), O(x * 0.8f, 0.82f, 0.50f), 0.02f, krom);                                               // çatal
            Cubuk(ot, O(0f, 0.80f, 0.50f), O(0f, 1.06f, 0.43f), 0.034f, krom);                                                              // gidon mili
            Parca(ot, KosuMesh.YuvarlakKutu(new Vector3(0.36f, 0.19f, 0.20f), 0.075f), boya, O(0f, 1.08f, 0.45f));                          // gidon gövdesi
            Parca(ot, KosuMesh.Silindir(0.024f, 0.70f, 12), koyu, O(0f, 1.15f, 0.41f), Quaternion.Euler(0f, 0f, 90f));                      // gidon
            foreach (float x in new[] { -0.32f, 0.32f })
            {
                Parca(ot, KosuMesh.Silindir(0.031f, 0.13f, 12), lastik, O(x, 1.15f, 0.41f), Quaternion.Euler(0f, 0f, 90f));                 // elcik
                Cubuk(ot, O(x * 0.72f, 1.16f, 0.41f), O(x * 0.95f, 1.36f, 0.37f), 0.009f, krom);                                            // ayna sapı
                Parca(ot, KosuMesh.YuvarlakKutu(new Vector3(0.13f, 0.09f, 0.02f), 0.009f), krom, O(x * 0.95f, 1.39f, 0.365f));              // ayna
            }
            Parca(ot, KosuMesh.Silindir(0.092f, 0.03f, 20), krom, O(0f, 1.08f, 0.545f), Quaternion.Euler(90f, 0f, 0f));                     // far çerçevesi
            s.farIsik = Parca(ot, KosuMesh.Silindir(0.078f, 0.04f, 20), farMat, O(0f, 1.08f, 0.552f), Quaternion.Euler(90f, 0f, 0f));

            // sürücü (oyunun stilize kuryesi); yoksa arkada teslimat kutusu
            if (!s.SurucuKur(govde))
            {
                Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.46f, 0.44f, 0.44f), 0.05f), boya, new Vector3(0f, 1.03f, -0.62f));
                Parca(govde, KosuMesh.YuvarlakKutu(new Vector3(0.47f, 0.05f, 0.45f), 0.012f), krem, new Vector3(0f, 0.93f, -0.62f));
            }
            KosuMesh.Katman(s.kok.gameObject, katman);
            return s;
        }

        bool SurucuKur(Transform govde)
        {
            var prefab = Resources.Load<GameObject>(CharacterVisuals.StilizeFolder + "/Kurye");   // dil:yok
            if (prefab == null) return false;
            var go = Object.Instantiate(prefab);
            go.name = "Sürücü";   // dil:yok
            foreach (var a in go.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);   // poz elle (animatör ezmesin)
            foreach (var c in go.GetComponentsInChildren<Collider>(true)) Object.DestroyImmediate(c);
            go.transform.position = Vector3.zero;
            go.transform.rotation = Quaternion.identity;
            go.transform.localScale = Vector3.one;
            var rs = go.GetComponentsInChildren<Renderer>(true);
            if (rs.Length == 0) { Object.Destroy(go); return false; }
            // boy: modelde ~1,75 m (ölçek farklıysa düzelt)
            var b = rs[0].bounds;
            for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
            float olcek = b.size.y > 0.01f && (b.size.y < 1.2f || b.size.y > 2.4f) ? 1.75f / b.size.y : 1f;
            foreach (var t in go.GetComponentsInChildren<Transform>(true))
                if (System.Array.IndexOf(KemikSirasi, t.name) >= 0 && !kemik.ContainsKey(t.name)) { kemik[t.name] = t; kayitli[t.name] = t.localRotation; }
            if (!kemik.ContainsKey("Hips") || !kemik.ContainsKey("LeftUpLeg") || !kemik.ContainsKey("Spine")) { Object.Destroy(go); kemik.Clear(); return false; }   // dil:yok
            surucu = go.transform;
            surucu.SetParent(govde, false);
            surucu.localScale = Vector3.one * olcek;
            surucu.localRotation = Quaternion.identity;
            // kalçanın altı modelde 0,82 m'de: selenin üstüne otursun
            surucu.localPosition = new Vector3(0f, SeleUst - 0.80f * olcek, KalcaZ);
            foreach (var r in rs)
            {
                if (r is SkinnedMeshRenderer smr) smr.updateWhenOffscreen = true;   // elle poz: sınır kutusu eski pozda kalmasın
                var mats = r.materials;   // kopya: şirket rengi bu sahneye özel
                foreach (var m in mats)
                {
                    if (m == null) continue;
                    malzemeler.Add(m);
                    if (MarkaDokusu.Bagla(m)) continue;   // çantadaki ve monttaki marka levhaları: doku + beyaz
                    if (m.name.StartsWith("SirketRengi2")) ikinciRenkli.Add(m);   // dil:yok
                    else if (m.name.StartsWith("SirketRengi")) anaRenkli.Add(m);   // dil:yok
                }
                r.materials = mats;
            }
            Renkler(ana, ikinci);
            Poz(0f, 0f, 0f);
            return true;
        }

        /// <summary>Şirket renkleri: scooter gövdesi ve sürücünün montu / çantası / kaskı ana renk; şeritler ikincil.</summary>
        public void Renkler(Color anaRenk, Color ikinciRenk)
        {
            ana = anaRenk; ikinci = ikinciRenk;
            foreach (var m in anaRenkli) if (m != null) m.color = anaRenk;
            foreach (var m in ikinciRenkli) if (m != null) m.color = ikinciRenk;
        }

        /// <summary>
        /// Sürücünün pozu. yat: gövdenin yana eğilmesi (derece, + sağa), bak: kafanın sağa-sola dönüşü (derece), t: zaman (nefes).
        /// Kemikler kayıtlı poza döndürülür, sonra ebeveynden çocuğa modelin sağ ekseni etrafında çevrilir.
        /// </summary>
        public void Poz(float yat, float bak, float t)
        {
            // u204: Blender modelinde sürücü sürüş pozunda ve gövde meshinin içinde: oynatılmaz
            // (yalnız tekerler ve gidon döner: GidonVeTeker)
            if (modelden) return;
            if (surucu == null) return;
            foreach (var k in KemikSirasi)
                if (kemik.TryGetValue(k, out var tr)) tr.localRotation = kayitli[k];
            Vector3 sag = surucu.right, ileri = surucu.forward, yukari = surucu.up;
            float nefes = Mathf.Sin(t * 2.1f);
            Egil("Spine", 11f + nefes * 0.8f, sag);   // dil:yok
            Cevir("Spine", -yat * 0.55f, ileri);   // dil:yok
            Egil("Head", -9f - nefes * 0.5f, sag);   // dil:yok
            Cevir("Head", bak, yukari);   // dil:yok
            Cevir("Head", yat * 0.35f, ileri);   // dil:yok
            Egil("LeftArm", -50f, sag); Egil("LeftForeArm", -30f, sag);   // dil:yok
            Egil("RightArm", -50f, sag); Egil("RightForeArm", -30f, sag);   // dil:yok
            Egil("LeftUpLeg", -77f, sag); Egil("LeftLeg", 82f, sag);   // dil:yok
            Egil("RightUpLeg", -77f, sag); Egil("RightLeg", 82f, sag);   // dil:yok
        }

        /// <summary>Kemiği modelin sağ ekseni etrafında hedef açıya getirir (prefabda kayıtlı açı düşülür).</summary>
        void Egil(string ad, float hedef, Vector3 sag) => Cevir(ad, hedef - Kayitli(ad), sag);

        void Cevir(string ad, float aci, Vector3 eksen)
        {
            if (!kemik.TryGetValue(ad, out var tr)) return;
            tr.rotation = Quaternion.AngleAxis(aci, eksen) * tr.rotation;
        }

        public void Yoket()
        {
            foreach (var m in malzemeler) if (m != null) Object.Destroy(m);
            malzemeler.Clear();
        }

        // ------------------------------------------------------------------ parçalar

        Material Mat(string ad, Color renk, float puruzsuzluk, float metal, bool anaRenk = false, bool ikinciRenk = false)
        {
            var m = KosuMesh.LitMalzeme(ad, renk, puruzsuzluk, metal);
            malzemeler.Add(m);
            if (anaRenk) anaRenkli.Add(m);
            if (ikinciRenk) ikinciRenkli.Add(m);
            return m;
        }

        static void Isit(Material m, Color isima)
        {
            m.EnableKeyword("_EMISSION");   // dil:yok
            m.SetColor("_EmissionColor", isima);   // dil:yok
        }

        static Transform Bos(string ad, Transform ust)
        {
            var t = new GameObject(ad).transform;
            t.SetParent(ust, false);
            return t;
        }

        static Renderer Parca(Transform ust, Mesh mesh, Material mat, Vector3 yer) => Parca(ust, mesh, mat, yer, Quaternion.identity);

        static Renderer Parca(Transform ust, Mesh mesh, Material mat, Vector3 yer, Quaternion donus)
        {
            var go = new GameObject(mesh.name);
            go.transform.SetParent(ust, false);
            go.transform.localPosition = yer;
            go.transform.localRotation = donus;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            return r;
        }

        /// <summary>İki nokta arasında ince boru.</summary>
        static void Cubuk(Transform ust, Vector3 a, Vector3 b, float r, Material mat)
        {
            Vector3 d = b - a;
            if (d.sqrMagnitude < 1e-8f) return;
            Parca(ust, KosuMesh.Silindir(r, d.magnitude, 10), mat, (a + b) * 0.5f, Quaternion.FromToRotation(Vector3.up, d.normalized));
        }

        /// <summary>Teker: lastik (simit), jant ve göbek. Dönen parça döner; ekseni yerel X.</summary>
        static Transform Teker(Transform ust, Vector3 yer, Material lastik, Material jant, Material gobek)
        {
            var t = Bos("Teker", ust);   // dil:yok
            t.localPosition = yer;
            var yan = Quaternion.Euler(0f, 0f, 90f);   // silindir / simit ekseni Y → X
            Parca(t, KosuMesh.Simit(TekerYaricap - 0.075f, 0.075f, 28, 12), lastik, Vector3.zero, yan);
            Parca(t, KosuMesh.Silindir(0.125f, 0.095f, 20), jant, Vector3.zero, yan);
            Parca(t, KosuMesh.Silindir(0.05f, 0.14f, 12), gobek, Vector3.zero, yan);
            // jant kolları: dönüş görünsün
            for (int i = 0; i < 5; i++)
                Parca(t, KosuMesh.YuvarlakKutu(new Vector3(0.10f, 0.20f, 0.03f), 0.01f), gobek, Vector3.zero, Quaternion.Euler(i * 72f, 0f, 0f));
            return t;
        }
    }

    /// <summary>u199: ana menü sahnesinin koddan üretilen mesh ve malzeme yardımcıları (aynı ölçü bir kez üretilir).</summary>
    public static class KosuMesh
    {
        static readonly Dictionary<string, Mesh> onbellek = new Dictionary<string, Mesh>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { onbellek.Clear(); }

        /// <summary>Sahne kapanınca: üretilen mesh'ler bırakılır.</summary>
        public static void Bosalt()
        {
            foreach (var m in onbellek.Values) if (m != null) Object.Destroy(m);
            onbellek.Clear();
        }

        public static void Katman(GameObject go, int katman)
        {
            foreach (var t in go.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = katman;
        }

        public static Material LitMalzeme(string ad, Color renk, float puruzsuzluk, float metal)
        {
            var sh = Shader.Find("Universal Render Pipeline/Lit");   // dil:yok
            if (sh == null) sh = Shader.Find("Standard");   // dil:yok
            var m = new Material(sh) { name = ad, hideFlags = HideFlags.DontSave };
            m.color = renk;
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", renk);   // dil:yok
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", puruzsuzluk);   // dil:yok
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metal);   // dil:yok
            return m;
        }

        static Mesh Bitir(string anahtar, List<Vector3> v, List<Vector3> n, List<int> t, List<Vector2> uv = null, List<Color> renk = null)
        {
            var m = new Mesh { name = anahtar, hideFlags = HideFlags.DontSave };
            m.SetVertices(v);
            if (n != null) m.SetNormals(n);
            if (uv != null) m.SetUVs(0, uv);
            if (renk != null) m.SetColors(renk);
            m.SetTriangles(t, 0);
            if (n == null) m.RecalculateNormals();
            m.RecalculateBounds();
            onbellek[anahtar] = m;
            return m;
        }

        /// <summary>Köşeleri yuvarlatılmış kutu (merkezde). boyut: tam ölçüler, r: köşe yarıçapı (en küçük yarı ölçüyle sınırlı).</summary>
        public static Mesh YuvarlakKutu(Vector3 boyut, float r, int bolum = 6)
        {
            string anahtar = "YKutu " + boyut.x.ToString("0.###") + "x" + boyut.y.ToString("0.###") + "x" + boyut.z.ToString("0.###") + " r" + r.ToString("0.###");   // dil:yok
            if (onbellek.TryGetValue(anahtar, out var var_) && var_ != null) return var_;
            Vector3 h = boyut * 0.5f;
            r = Mathf.Min(r, Mathf.Min(h.x, Mathf.Min(h.y, h.z)));
            Vector3 ic = new Vector3(h.x - r, h.y - r, h.z - r);
            var v = new List<Vector3>(); var n = new List<Vector3>(); var t = new List<int>();
            // altı yüz: her biri (bolum+1)² noktalı ızgara; nokta iç kutuya kıstırılır, normal boyunca r kadar dışarı itilir
            for (int yuz = 0; yuz < 6; yuz++)
            {
                Vector3 nrm, u, w;
                switch (yuz)
                {
                    case 0: nrm = Vector3.right; u = Vector3.forward; w = Vector3.up; break;
                    case 1: nrm = Vector3.left; u = Vector3.back; w = Vector3.up; break;
                    case 2: nrm = Vector3.up; u = Vector3.right; w = Vector3.forward; break;
                    case 3: nrm = Vector3.down; u = Vector3.right; w = Vector3.back; break;
                    case 4: nrm = Vector3.forward; u = Vector3.left; w = Vector3.up; break;
                    default: nrm = Vector3.back; u = Vector3.right; w = Vector3.up; break;
                }
                int bas = v.Count;
                for (int j = 0; j <= bolum; j++)
                    for (int i = 0; i <= bolum; i++)
                    {
                        // köşelere doğru sık, ortada seyrek: kenar yuvarlaklığı düzgün çıksın
                        float a = Kenar(i / (float)bolum), b = Kenar(j / (float)bolum);
                        Vector3 p = Vector3.Scale(nrm, h) + Vector3.Scale(u, h) * a + Vector3.Scale(w, h) * b;
                        // u ve w eksen yönlü: Scale(u, h) yalnız o eksenin yarı ölçüsünü verir
                        Vector3 kisik = new Vector3(Mathf.Clamp(p.x, -ic.x, ic.x), Mathf.Clamp(p.y, -ic.y, ic.y), Mathf.Clamp(p.z, -ic.z, ic.z));
                        Vector3 yon = p - kisik;
                        yon = yon.sqrMagnitude > 1e-12f ? yon.normalized : nrm;
                        v.Add(kisik + yon * r);
                        n.Add(yon);
                    }
                for (int j = 0; j < bolum; j++)
                    for (int i = 0; i < bolum; i++)
                    {
                        int k = bas + j * (bolum + 1) + i;
                        t.Add(k); t.Add(k + bolum + 1); t.Add(k + 1);
                        t.Add(k + 1); t.Add(k + bolum + 1); t.Add(k + bolum + 2);
                    }
            }
            return Bitir(anahtar, v, n, t);
        }

        // −1..1 aralığında, uçlara doğru sıklaşan dağılım
        static float Kenar(float s)
        {
            float x = s * 2f - 1f;
            return Mathf.Sin(x * Mathf.PI * 0.5f);
        }

        /// <summary>Y ekseninde, merkezde silindir (kapaklı).</summary>
        public static Mesh Silindir(float r, float boy, int dilim)
        {
            string anahtar = "Silindir " + r.ToString("0.###") + "x" + boy.ToString("0.###") + " " + dilim;   // dil:yok
            if (onbellek.TryGetValue(anahtar, out var var_) && var_ != null) return var_;
            var v = new List<Vector3>(); var n = new List<Vector3>(); var t = new List<int>();
            float h = boy * 0.5f;
            for (int i = 0; i <= dilim; i++)
            {
                float a = i * Mathf.PI * 2f / dilim;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                v.Add(d * r + Vector3.up * h); n.Add(d);
                v.Add(d * r - Vector3.up * h); n.Add(d);
            }
            for (int i = 0; i < dilim; i++)
            {
                int k = i * 2;
                t.Add(k); t.Add(k + 2); t.Add(k + 1);
                t.Add(k + 1); t.Add(k + 2); t.Add(k + 3);
            }
            for (int ust = 0; ust < 2; ust++)
            {
                int merkez = v.Count;
                float y = ust == 0 ? h : -h;
                Vector3 nn = ust == 0 ? Vector3.up : Vector3.down;
                v.Add(new Vector3(0f, y, 0f)); n.Add(nn);
                for (int i = 0; i <= dilim; i++)
                {
                    float a = i * Mathf.PI * 2f / dilim;
                    v.Add(new Vector3(Mathf.Cos(a) * r, y, Mathf.Sin(a) * r)); n.Add(nn);
                }
                for (int i = 0; i < dilim; i++)
                {
                    if (ust == 0) { t.Add(merkez); t.Add(merkez + 2 + i); t.Add(merkez + 1 + i); }
                    else { t.Add(merkez); t.Add(merkez + 1 + i); t.Add(merkez + 2 + i); }
                }
            }
            return Bitir(anahtar, v, n, t);
        }

        /// <summary>Y ekseni etrafında simit (lastik). R: halkanın yarıçapı, r: borunun yarıçapı.</summary>
        public static Mesh Simit(float R, float r, int halka, int boru)
        {
            string anahtar = "Simit " + R.ToString("0.###") + " " + r.ToString("0.###") + " " + halka + "x" + boru;   // dil:yok
            if (onbellek.TryGetValue(anahtar, out var var_) && var_ != null) return var_;
            var v = new List<Vector3>(); var n = new List<Vector3>(); var t = new List<int>();
            for (int i = 0; i <= halka; i++)
            {
                float a = i * Mathf.PI * 2f / halka;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                for (int j = 0; j <= boru; j++)
                {
                    float b = j * Mathf.PI * 2f / boru;
                    Vector3 nn = d * Mathf.Cos(b) + Vector3.up * Mathf.Sin(b);
                    v.Add(d * R + nn * r); n.Add(nn);
                }
            }
            int s = boru + 1;
            for (int i = 0; i < halka; i++)
                for (int j = 0; j < boru; j++)
                {
                    int k = i * s + j;
                    t.Add(k); t.Add(k + 1); t.Add(k + s);
                    t.Add(k + 1); t.Add(k + s + 1); t.Add(k + s);
                }
            return Bitir(anahtar, v, n, t);
        }

        /// <summary>XY düzleminde, merkezde dörtgen (−Z'ye bakar; iki yüzlü çizilir). uv 0..1; köşe renkleri alttan üste geçiş.</summary>
        public static Mesh Dortgen(string ad, float en, float boy, Color alt, Color ust)
        {
            string anahtar = "Dortgen " + ad;   // dil:yok
            if (onbellek.TryGetValue(anahtar, out var var_) && var_ != null) return var_;
            float x = en * 0.5f, y = boy * 0.5f;
            var v = new List<Vector3> { new Vector3(-x, -y, 0f), new Vector3(x, -y, 0f), new Vector3(x, y, 0f), new Vector3(-x, y, 0f) };
            var uv = new List<Vector2> { new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(1f, 1f), new Vector2(0f, 1f) };
            var c = new List<Color> { alt, alt, ust, ust };
            var nrm = new List<Vector3> { Vector3.back, Vector3.back, Vector3.back, Vector3.back };
            return Bitir(anahtar, v, nrm, new List<int> { 0, 2, 1, 0, 3, 2 }, uv, c);
        }

        /// <summary>Gökyüzü: dikey renk geçişli dörtgen (satır satır). renkler alttan üste; konumlar 0..1.</summary>
        public static Mesh Gok(float en, float boy, Color[] renkler, float[] konumlar)
        {
            const string anahtar = "Gok";   // dil:yok
            if (onbellek.TryGetValue(anahtar, out var var_) && var_ != null) return var_;
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>();
            for (int i = 0; i < renkler.Length; i++)
            {
                float y = (konumlar[i] - 0.5f) * boy;
                v.Add(new Vector3(-en * 0.5f, y, 0f)); v.Add(new Vector3(en * 0.5f, y, 0f));
                uv.Add(new Vector2(0f, konumlar[i])); uv.Add(new Vector2(1f, konumlar[i]));
                c.Add(renkler[i]); c.Add(renkler[i]);
                if (i == 0) continue;
                int k = (i - 1) * 2;
                t.Add(k); t.Add(k + 2); t.Add(k + 1);
                t.Add(k + 1); t.Add(k + 2); t.Add(k + 3);
            }
            return Bitir(anahtar, v, null, t, uv, c);
        }
    }
}
