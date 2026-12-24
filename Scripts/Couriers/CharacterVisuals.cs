using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kuryeler için isteğe bağlı 3D karakter modelleri (ör. Asset Store'daki "City People FREE Samples").
    ///
    /// Modeller repoya KONMAZ (Asset Store lisansı herkese açık repoda paylaşmaya izin vermez).
    /// Her bilgisayarda bir kez: paketi içe aktar → menüden "Kurye Tycoon > Karakterleri Kur".
    /// Bu, karakter prefablarını Assets/Resources/KuryeKarakterleri klasörüne kopyalar; oyun oradan yükler.
    /// Klasör boşsa ya da yoksa kuryeler eskisi gibi daire olarak çizilir.
    /// </summary>
    public static class CharacterVisuals
    {
        public const string ResourceFolder = "KuryeKarakterleri";
        const string PrefKey = "KuryeTycoon.KarakterModu";

        /// <summary>0 = 3D karakter (ışıklı), 1 = 3D karakter (düz renk), 2 = kapalı (daireler).</summary>
        public static int Mode
        {
            get { return PlayerPrefs.GetInt(PrefKey, 0); }
            set { PlayerPrefs.SetInt(PrefKey, value); PlayerPrefs.Save(); }
        }

        public static float TargetHeight = 0.36f;

        // ---------------------------------------------------------------- stilize kurye (kendi modelimiz)
        /// <summary>Resources/Stilize: Tools/Blender/varlik_uretici.py + "Kurye Tycoon > Stilize Prefabları Kur" çıktısı.</summary>
        public const string StilizeFolder = "Stilize";
        /// <summary>Stilize kuryenin modeldeki adı: UpdateModel kendi animatörünü (StilizeKuryeAnimator) değiştirmesin diye.</summary>
        public const string StilizeName = "KarakterStilize";
        const string StilizeKey = "KuryeTycoon.StilizeKurye";
        static GameObject stilizeKurye, stilizeBisiklet;
        static bool stilizeArandi;

        /// <summary>Oyuncunun kuryeleri City People yerine stilize kurye karakteriyle görünsün (varsayılan açık; Ayarlar).</summary>
        public static bool Stilize
        {
            get { return PlayerPrefs.GetInt(StilizeKey, 1) == 1; }
            set { PlayerPrefs.SetInt(StilizeKey, value ? 1 : 0); PlayerPrefs.Save(); }
        }

        /// <summary>Stilize kurye prefabı projede var mı (Resources/Stilize/Kurye).</summary>
        public static bool StilizeVar
        {
            get
            {
                if (!stilizeArandi)
                {
                    stilizeArandi = true;
                    stilizeKurye = Resources.Load<GameObject>(StilizeFolder + "/Kurye");
                    stilizeBisiklet = Resources.Load<GameObject>(StilizeFolder + "/Bisiklet");
                }
                return stilizeKurye != null;
            }
        }
        /// <summary>Arabalı kuryenin aracı (Blender: VW Polo 6N2) haritada bu boyda (1 = bir kare ≈ 10 m; insanlar gibi ~2 kat büyük).</summary>
        public static float CarLength = 0.62f;
        public const string CarFolder = "KuryeAraclari";
        public const string CarName = "Arac";
        /// <summary>Aracın burnu modelde ters yöne bakıyorsa düzeltme (derece). Polo'nun burnu Unity'de +Z'de
        /// (karakterlerle aynı), bu yüzden 0: 180 iken araçlar geri geri gidiyordu.</summary>
        public static float CarYawOffset = 0f;
        static GameObject[] cars;  // karakterin boyu (1 = bir kare ≈ bina katı); binaların yanında insan ölçeğinde
        static RuntimeAnimatorController walkController;

        /// <summary>Unity'de "domain reload" kapalıysa statik önbellekler Play'ler arasında kalır; her Play'de sıfırla.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            stilizeArandi = false;
            stilizeKurye = stilizeBisiklet = null;
            prefabs = null;
            walkController = null;
            sun = null;
            cars = null;
        }

        /// <summary>Kurye aracı modeli var mı (Kurye Tycoon > Blender Binalarını Prefab Yap ile Resources/KuryeAraclari).</summary>
        public static bool CarAvailable
        {
            get
            {
                if (Mode == 2) return false;
                if (cars == null) cars = Resources.LoadAll<GameObject>(CarFolder);
                return cars.Length > 0;
            }
        }

        /// <summary>Arabalı kurye için araç modeli (kurye sürümü: tavanda şirket renginde kutu, kapılarda tabela).</summary>
        public static GameObject SpawnCar(Transform parent, Courier kurye = null)
        {
            if (!CarAvailable) return null;
            GameObject secilen = cars[0];
            foreach (var c in cars) if (c.name.EndsWith("_kurye")) { secilen = c; break; }
            var go = Object.Instantiate(secilen, parent, false);
            go.name = CarName;
            go.transform.localScale = Vector3.one;
            go.transform.localPosition = Vector3.zero;
            go.transform.localRotation = Facing(180f + CarYawOffset);
            foreach (var col in go.GetComponentsInChildren<Collider>()) Object.Destroy(col);
            foreach (var lg in go.GetComponentsInChildren<LODGroup>()) Object.Destroy(lg);
            var renderers = go.GetComponentsInChildren<Renderer>();
            Color govdeRengi = AracRenkleri.Icin(kurye != null ? kurye.courierName : "");
            foreach (var r in renderers)
            {
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.receiveShadows = false;
                r.sortingOrder = 20;
                TintCompanyColors(r);
                // gövde rengi: Polo 6N2'nin fabrika renklerinden (Ayarlar > Gelişmiş > Kurye arabaları)
                var mats = r.materials;
                foreach (var m in mats)
                    if (m != null && m.name.StartsWith("Araba_")) m.color = govdeRengi;
                r.materials = mats;
                if (Mode == 1) MakeUnlit(r);
            }
            var b = CombinedBounds(renderers);
            float boy = Mathf.Max(b.size.x, b.size.y);
            if (boy > 0.0001f)
            {
                go.transform.localScale = Vector3.one * (CarLength / boy);
                b = CombinedBounds(renderers);
                // tekerlekler yolun hemen üstünde ("yukarı" −Z: modelin en alt noktası bounds.max.z)
                go.transform.position += new Vector3(parent.position.x - b.center.x, parent.position.y - b.center.y, -0.02f - b.max.z);
            }
            if (Mode == 0) EnsureLight();
            var aracAnim = go.AddComponent<AracAnimasyon>();
            aracAnim.kurye = kurye;
            return go;
        }

        /// <summary>Yürüme animasyonu kurulu mu (Kurye Tycoon > Karakter Animasyonlarını Kur)?</summary>
        public static bool HasWalkAnimation => LoadController() != null;

        /// <summary>Karakter Animasyonlarını Kur'un oluşturduğu yürüme/bekleme controller'ı (yoksa null). Yayalar da kullanır.</summary>
        public static RuntimeAnimatorController WalkController => LoadController();

        /// <summary>
        /// Blender scriptiyle üretilen kuryelerde "SirketRengi" ve "SirketRengi2" adlı malzemeler (mont, çanta, kask)
        /// oyuncunun seçtiği şirket renklerine boyanır. Başka paketlerin modellerinde bu adlar yok, onlara dokunulmaz.
        /// "SirketLogo" ve "SirketAd" malzemeleri (çantadaki, monttaki, kasadaki levhalar) markanın dokusunu alır (MarkaDokusu):
        /// doku hep aynı nesne olduğu için şirket sonradan değişirse var olan kuryelerde kendiliğinden yenilenir.
        /// </summary>
        public static void TintCompanyColors(Renderer r)
        {
            var shared = r.sharedMaterials;
            bool any = false;
            foreach (var m in shared)
                if (m != null && (m.name.StartsWith("SirketRengi") || MarkaDokusu.MarkaMi(m))) { any = true; break; }
            if (!any) return;
            var mats = r.materials;   // kopya: her kurye kendi malzemesini alır
            for (int i = 0; i < mats.Length; i++)
            {
                var m = mats[i];
                if (m == null || MarkaDokusu.Bagla(m)) continue;   // marka levhası: doku + beyaz
                if (!m.name.StartsWith("SirketRengi")) continue;
                m.color = m.name.StartsWith("SirketRengi2") ? CompanyProfile.Secondary : CompanyProfile.Primary;
            }
            r.materials = mats;
        }

        static RuntimeAnimatorController LoadController()
        {
            if (walkController == null) walkController = Resources.Load<RuntimeAnimatorController>(ResourceFolder + "/KuryeAnimator");
            return walkController;
        }

        /// <summary>Ayakta duran ve verilen açıya bakan duruş (0 = kuzey, 90 = batı, 180 = güney, 270 = doğu).</summary>
        static Quaternion Facing(float angle) => Quaternion.Euler(0f, 0f, angle) * Quaternion.Euler(-90f, 0f, 0f);
        static GameObject[] prefabs;
        static Light sun;

        public static int Count
        {
            get
            {
                if (prefabs == null) prefabs = Resources.LoadAll<GameObject>(ResourceFolder);
                return prefabs.Length;
            }
        }

        public static bool Available => Mode != 2 && (Count > 0 || StilizeVar);

        /// <summary>
        /// Kuryeye model takar; model yoksa null döner (daire gösterilmeye devam eder).
        /// stilizeOlabilir: oyuncunun kuryesi (Courier) — Ayarlar'da açıksa stilize kurye karakteri takılır; bisikletli kurye
        /// stilize bisikletin üstünde pedal çevirir. Rakip kuryeler ve dükkan çalışanları City People'dan, karışık kalır.
        /// </summary>
        public static GameObject Spawn(Transform parent, string seedName, bool sirketKiyafeti = true, bool stilizeOlabilir = false, bool bisikletli = false)
        {
            if (Mode == 2) return null;
            bool stilize = stilizeOlabilir && sirketKiyafeti && Stilize && StilizeVar;
            if (!stilize && Count == 0) return null;
            GameObject go;
            if (stilize)
            {
                go = Object.Instantiate(stilizeKurye, parent, false);
                go.name = StilizeName;
                if (bisikletli && stilizeBisiklet != null)
                {
                    // Bisiklet aynı ölçüde ve aynı tabanda (z = 0, önü aynı yöne) modellendi: karakterin kökünde, onunla döner ve ölçeklenir
                    var bis = Object.Instantiate(stilizeBisiklet, go.transform, false);
                    bis.name = "Bisiklet";
                }
            }
            else
            {
                int idx = Mathf.Abs(seedName.GetHashCode()) % prefabs.Length;
                go = Object.Instantiate(prefabs[idx], parent, false);
                go.name = "Karakter";
            }
            // Harita XY düzleminde, "yukarı" −Z (kameraya doğru). Model ayakta durur, yüzü güneye (kameraya) bakar.
            go.transform.localScale = Vector3.one;
            go.transform.localPosition = Vector3.zero;
            go.transform.localRotation = Facing(180f);

            // Paketin kendi scriptleri (ör. CityPeople: Start'ta kendi animasyon durumlarını oynatır) bizim
            // yürüme animatörümüzle çakışır, hata verir ve karakteri idle'da tutar: Start çalışmadan kapat ve sil.
            foreach (var mb in go.GetComponentsInChildren<MonoBehaviour>(true))
            {
                if (mb == null) continue; // prefabda eksik (missing) script
                mb.enabled = false;
                Object.Destroy(mb);
            }
            foreach (var col in go.GetComponentsInChildren<Collider>()) Object.Destroy(col);
            foreach (var rb in go.GetComponentsInChildren<Rigidbody>()) Object.Destroy(rb);
            var renderers = go.GetComponentsInChildren<Renderer>();
            foreach (var r in renderers)
            {
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.receiveShadows = false;
                // 2D Renderer çizim sırasını sortingOrder'a göre yapar: haritanın ve dairelerin üstünde çizilsin
                r.sortingOrder = 20;
                if (r is SkinnedMeshRenderer smr) smr.updateWhenOffscreen = true;
                if (sirketKiyafeti) TintCompanyColors(r);   // MakeUnlit rengi kopyaladığı için önce boya (dükkan çalışanı boyanmaz)
                if (Mode == 1) MakeUnlit(r);
            }

            // Paketteki modelin boyu ne olursa olsun (cm/m) haritada aynı boyda görünsün
            var b = CombinedBounds(renderers);
            if (b.size.z > 0.0001f)
            {
                float s = TargetHeight / b.size.z;
                go.transform.localScale = Vector3.one * s;
                b = CombinedBounds(renderers);
                go.transform.position += new Vector3(parent.position.x - b.center.x, parent.position.y - b.center.y, -0.06f - b.max.z);
            }
            // Yürüme animasyonu: Kurye Tycoon > Karakter Animasyonlarını Kur'un oluşturduğu controller
            var ctrl = LoadController();
            var anim = go.GetComponentInChildren<Animator>();
            if (anim != null)
            {
                if (ctrl != null && !stilize) anim.runtimeAnimatorController = ctrl;   // stilize kurye kendi animatörüyle gelir
                anim.applyRootMotion = false;             // animasyon kuryeyi yoldan kaydırmasın
            }
            GorunmezkenHesaplama(go, renderers, CombinedBounds(renderers));     // yerine oturduktan sonraki sınır
            if (Mode == 0) EnsureLight();
            return go;
        }

        /// <summary>
        /// Ekran dışındaki karakterin iskeleti hesaplanmasın: animatör yalnız durumunu ilerletir (yeniden görününce doğru yerden sürer),
        /// köşeler de yalnız çizilirken bükülür. Sınır kutusu artık her karede köşelerden hesaplanmadığı için burada bir kez, bütün modeli
        /// ve yarım boy payı (yürürken açılan kol, bacak) alacak kadar geniş yazılır: ekran kenarında karakter erken kaybolmaz.
        /// Ölçekleme bittikten sonra çağrılır; dunya: modelin o anki dünya sınırı.
        /// </summary>
        public static void GorunmezkenHesaplama(GameObject go, Renderer[] rs, Bounds dunya)
        {
            foreach (var anim in go.GetComponentsInChildren<Animator>(true)) anim.cullingMode = AnimatorCullingMode.CullUpdateTransforms;
            dunya.Expand(Mathf.Max(dunya.size.x, Mathf.Max(dunya.size.y, dunya.size.z)));
            foreach (var r in rs)
            {
                if (!(r is SkinnedMeshRenderer smr)) continue;
                // localBounds kök kemiğin uzayında: geniş kutunun sekiz köşesi oraya çevrilir
                var m = (smr.rootBone != null ? smr.rootBone : smr.transform).worldToLocalMatrix;
                var y = new Bounds(m.MultiplyPoint3x4(dunya.center), Vector3.zero);
                for (int i = 0; i < 8; i++)
                    y.Encapsulate(m.MultiplyPoint3x4(dunya.center + Vector3.Scale(dunya.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1))));
                smr.updateWhenOffscreen = false;
                smr.localBounds = y;
            }
        }

        static Bounds CombinedBounds(Renderer[] rs)
        {
            bool any = false;
            var b = new Bounds();
            foreach (var r in rs)
            {
                if (!any) { b = r.bounds; any = true; }
                else b.Encapsulate(r.bounds);
            }
            return b;
        }

        /// <summary>2D renderer'da ışıklı modeller karanlık görünürse: dokuyu ve rengi koruyan düz (unlit) malzeme.</summary>
        static void MakeUnlit(Renderer r)
        {
            var shader = Shader.Find("Universal Render Pipeline/Unlit");
            if (shader == null) shader = Shader.Find("Unlit/Texture");
            if (shader == null) return;
            var mats = r.materials;
            for (int i = 0; i < mats.Length; i++)
            {
                var src = mats[i];
                var m = new Material(shader);
                if (src.mainTexture != null) m.mainTexture = src.mainTexture;
                if (src.HasProperty("_BaseColor") || src.HasProperty("_Color")) m.color = src.color;
                mats[i] = m;
            }
            r.materials = mats;
        }

        static void EnsureLight()
        {
            if (sun != null) return;
            // Sahnede ana güneş ayarlıysa onu kullan (Find çağrısı yok: Unity sürümleri arasında API değişti)
            if (RenderSettings.sun != null && RenderSettings.sun.type == LightType.Directional) { sun = RenderSettings.sun; return; }
            var go = new GameObject("Güneş (karakterler için)");
            sun = go.AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.intensity = 1.1f;
            sun.shadows = LightShadows.None;
            go.transform.rotation = Quaternion.Euler(25f, -25f, 0f); // kameranın arkasından, hafif yandan
        }

        /// <summary>Hareket yönüne döndürür ve varsa animasyon parametrelerini ayarlar.</summary>
        public static void UpdateModel(GameObject model, Vector2 delta, bool walking, bool visible, ref float facingY)
        {
            if (model == null) return;
            if (model.activeSelf != visible) model.SetActive(visible);
            if (!visible) return;

            // Yürüme: kurye yoldaysa (dükkana / müşteriye gidiyor) ve oyun duraklatılmamışsa
            bool moving = walking;
            if (delta.sqrMagnitude > 0.000001f)
            {
                if (Mathf.Abs(delta.x) > Mathf.Abs(delta.y)) facingY = delta.x > 0 ? 270f : 90f; // doğu / batı
                else facingY = delta.y > 0 ? 0f : 180f;                                       // kuzey (sırtı) / güney (yüzü)
            }
            if (!model.TryGetComponent(out KarakterBilgi k)) { k = model.AddComponent<KarakterBilgi>(); k.Kur(); }
            var target = Facing(k.araba ? facingY + CarYawOffset : facingY);
            model.transform.localRotation = Quaternion.Slerp(model.transform.localRotation, target, 0.25f);

            var anim = k.anim;
            if (anim == null) return;
            if (k.stilize) { StilizeGuncelle(k, moving); return; }
            // Animasyon menüsü oyun açıkken çalıştırıldıysa da controller'ı tak
            var ctrl = LoadController();
            if (ctrl != null && anim.runtimeAnimatorController != ctrl)
            {
                anim.runtimeAnimatorController = ctrl;
                anim.applyRootMotion = false;
            }
            if (anim.runtimeAnimatorController == null) return;
            // Oyun hızlandıkça adımlar da biraz hızlanır (aşırı değil)
            float gs = GameClock.I != null ? GameClock.I.SpeedMultiplier : 1f;
            anim.speed = moving ? Mathf.Clamp(Mathf.Sqrt(gs), 1f, 3f) : 1f;
            foreach (var (hash, sayi) in k.Parametreler(anim))
                if (sayi) anim.SetFloat(hash, moving ? 1f : 0f); else anim.SetBool(hash, moving);
        }

        /// <summary>
        /// Stilize kurye: yürürken "walking"; bisikletliyse hep "pedal" (dururken poz donar, sele üstünde kalır) ve tekerlerle
        /// pedal yürürken döner. Parametreler StilizeKuryeAnimator'deki adlarla aynı (Editor/StilizeVarlikKurucu.cs).
        /// </summary>
        static void StilizeGuncelle(KarakterBilgi k, bool moving)
        {
            var anim = k.anim;
            float gs = GameClock.I != null ? GameClock.I.SpeedMultiplier : 1f;
            float hiz = Mathf.Clamp(Mathf.Sqrt(gs), 1f, 3f);
            if (k.bisiklet != null)
            {
                anim.SetBool(PedalHash, true);
                anim.SetBool(WalkingHash, false);
                anim.speed = moving ? hiz : 0f;
                if (moving)
                {
                    float derece = 540f * hiz * Time.deltaTime;   // ~1,5 tur/sn
                    Dondur(k.tekerOn, derece);
                    Dondur(k.tekerArka, derece);
                    Dondur(k.pedal, derece * 0.6f);
                }
                return;
            }
            anim.SetBool(PedalHash, false);
            anim.SetBool(WalkingHash, moving);
            anim.speed = moving ? hiz : 1f;
        }

        static readonly int PedalHash = Animator.StringToHash("pedal");
        static readonly int WalkingHash = Animator.StringToHash("walking");

        static void Dondur(Transform t, float derece)
        {
            if (t != null) t.Rotate(Vector3.right, derece, Space.Self);   // aks Blender'da X (sol-sağ)
        }

        /// <summary>Ayar değişince kuryelerin modellerini yeniler.</summary>
        public static void Refresh()
        {
            stilizeArandi = false;
            prefabs = null;
            walkController = null;
            cars = null;
            if (CourierManager.I == null) return;
            foreach (var c in CourierManager.I.Couriers) c.RebuildModel();
        }
    }

    /// <summary>
    /// Karakter / araç modelinin her karede sorulan parçaları (CharacterVisuals.UpdateModel): nesne adı, animatör ve parametre listesi her
    /// okunduğunda bellek ayırıyordu; burada bir kez bulunur.
    /// </summary>
    public class KarakterBilgi : MonoBehaviour
    {
        [System.NonSerialized] public bool araba, stilize;
        [System.NonSerialized] public Animator anim;
        [System.NonSerialized] public Transform bisiklet, tekerOn, tekerArka, pedal;
        RuntimeAnimatorController denetleyici;
        (int hash, bool sayi)[] parametreler;
        static readonly (int, bool)[] Bos = new (int, bool)[0];

        public void Kur()
        {
            string ad = name;
            araba = ad == CharacterVisuals.CarName;
            stilize = ad == CharacterVisuals.StilizeName;
            anim = GetComponentInChildren<Animator>();
            bisiklet = transform.Find("Bisiklet");
            if (bisiklet == null) return;
            tekerOn = bisiklet.Find("Teker_On"); tekerArka = bisiklet.Find("Teker_Arka"); pedal = bisiklet.Find("Pedal");
        }

        /// <summary>Yürümeyi anlatan parametreler (sayi: float, değilse bool). Animatör hazır olmadan liste boştur: o zaman saklanmaz.</summary>
        public (int hash, bool sayi)[] Parametreler(Animator a)
        {
            var c = a.runtimeAnimatorController;
            if (parametreler != null && denetleyici == c) return parametreler;
            var hepsi = a.parameters;
            if (hepsi.Length == 0) return Bos;
            var l = new System.Collections.Generic.List<(int, bool)>();
            foreach (var p in hepsi)
            {
                string n = p.name.ToLowerInvariant();
                if (p.type == AnimatorControllerParameterType.Float && (n == "speed" || n == "movespeed" || n == "forward")) l.Add((p.nameHash, true));
                else if (p.type == AnimatorControllerParameterType.Bool && (n == "walk" || n == "walking" || n == "iswalking" || n == "move" || n == "moving")) l.Add((p.nameHash, false));
            }
            denetleyici = c;
            return parametreler = l.ToArray();
        }
    }
}
