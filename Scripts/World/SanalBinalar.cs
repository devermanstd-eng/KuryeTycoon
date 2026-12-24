using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u150: sanal binalar. Dükkân olmayan atölye binalarının (şehrin ~%80'i) yüklemede nesnesi kurulmaz: konumu, ölçüsü, rengi
    /// şablondan, nesneyle aynı hesapla bulunur (AddPrefabIc) ve bina şehir kümesine (SehirKumeleri) şablonun en uzak modeliyle
    /// girer. Küme kameraya yaklaşınca binaları karede birkaç ms'lik dilimlerle gerçekten kurulur (Somutlastir: kopya, gölge,
    /// boya, mevsim, gece ışıkları, kar kabuğu, kapı sakinleri); o sırada küme uzak modeliyle görünmeye devam eder. Kurulan bina
    /// bir daha silinmez (oyuncu dolaştıkça şehir eski hâline yaklaşır). Kapatmak: <see cref="SanalBinalarAcik"/> = false.
    /// </summary>
    public partial class City3D
    {
        /// <summary>Sanal binalar açık mı (kapalıyken her bina eskisi gibi yüklemede kurulur).</summary>
        public static bool SanalBinalarAcik = true;
        /// <summary>u157: ağaç ve çalılar da sanal (kapalıyken eskisi gibi nesneyle).</summary>
        public static bool SanalAgaclarAcik = true;

        /// <summary>Şablonun ölçü ve uzak model bilgisi (tek parça sürümünden, şablon başına bir kez).</summary>
        class SablonBilgi
        {
            public bool uygun;
            // nesnenin GetComponentsInChildren<Renderer>() ile bulacağı parçalar: kök uzayındaki dönüşüm ve mesh sınırı
            public readonly List<(Matrix4x4 rel, Bounds mb)> sinirlar = new List<(Matrix4x4, Bounds)>();
            // en uzak model (LOD2, "_UzakBina"): kümeye girer
            public readonly List<(Mesh mesh, Matrix4x4 rel, Material[] orig)> uzak = new List<(Mesh, Matrix4x4, Material[])>();
            public float lgBoy, gecis1;
            public bool agac;   // u157: ağaç / çalı (uzak modeli "_Uzak"): kümede köşe animasyonu kapalı, malzemeleri salınan kopyalar
        }

        /// <summary>Nesnesi (henüz) kurulmamış bina: tutucuya göre yerel dönüşüm, renk tohumu, karesi.</summary>
        class SanalBina
        {
            public GameObject sablon;   // asıl şablon (ertelenmiş yakın modelleri bu anahtarla)
            public GameObject kaynak;   // tek parça sürümü (kopyalanan); u156: null ise ilk kurulumda TekSurum(sablon)
            public SablonBilgi bilgi;
            public Vector3 yerelPoz;
            public Quaternion yerelRot;
            public float olcek;
            public int seed;
            public Vector2Int tile;
            public float boyCarpani;
            public GameObject inst;   // kurulunca
        }

        static readonly Dictionary<GameObject, SablonBilgi> tekBilgileri = new Dictionary<GameObject, SablonBilgi>();   // u156: şablon → bilgi

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void SablonBilgileriSifirla() => tekBilgileri.Clear();

        /// <summary>
        /// Şablon sanal kurulmaya uygun mu (KumeAdayi ile aynı koşullar, yalnız bina uzak modeli) ve ölçüleri (tek parça sürümünün).
        /// u156: tek parça sürümünü (TekSurum) kurmadan, asıl şablondan aynı bilgi: parçalı LOD0 yerine LOD0Tek sayılır (TekSurum'un
        /// yaptığı değişiklik). Yükleme ekranında şablon başına bir kopya (~1 ms, 1000+ şablon) yapılmıyordu; kopya artık yalnız
        /// bina gerçekten kurulunca (yaklaşınca) yapılır. Şablonun tek parça modeli yoksa null (TekSurum de şablonun kendisini döner).
        /// </summary>
        static SablonBilgi SablonBilgisiTek(GameObject prefab)
        {
            if (prefab == null) return null;
            if (tekBilgileri.TryGetValue(prefab, out var b)) return b;
            var kok = prefab.transform;
            // u157: ağaç ve çalı (tek parça sürümü yok, şablonun kendisi kopyalanır): parçalı LOD0 olduğu gibi kalır
            bool agac = AgacSalinimi.AgacMi(prefab) && kok.Find("LOD0Tek") == null;
            // u161: park (Bolge_park_*, iki düzey: LOD0 + LOD1 "_Hafif"): kümede hafif modeliyle (u159), artık o da sanal.
            // Yüklemede park başına 120–320 alt mesh'lik nesne kopyalanıyordu.
            bool park = !agac && ParkMi(prefab.name) && kok.Find("LOD0Tek") == null;
            bool tekYok = agac || park;
            var tekT = tekYok ? null : kok.Find("LOD0Tek");
            var parcali = tekYok ? null : kok.Find("LOD0");
            var lg = prefab.GetComponent<LODGroup>();
            if (lg == null || (!tekYok && (tekT == null || parcali == null || tekT.GetComponent<Renderer>() == null))) { tekBilgileri[prefab] = null; return null; }
            b = new SablonBilgi();
            tekBilgileri[prefab] = b;
            // parkın kümedeki modeli hafif (LOD1) modeli: yakın modeller ertelenmişse (u151) boş mesh olurdu, burada yazılır
            // (şablon başına bir kez; kopya başına nesne kurulmaz). Binada ve ağaçta kümedeki uzak model zaten hemen kurulur.
            if (park) AtolyeUretici.MeshleriDoldur(prefab);
            var lods = lg.GetLODs();
            int uzakDuzey = park ? 1 : 2;
            if (lods.Length != (park ? 2 : 3) || lods[uzakDuzey].renderers == null || lods[uzakDuzey].renderers.Length == 0) return b;
            var lodlar = new List<Transform>(4);
            foreach (Transform c in kok)
                if (c.name == "LOD1" || c.name == "LOD2" || c.name == "Golge" || (tekT != null ? c == tekT : c.name == "LOD0")) lodlar.Add(c);
            // TekSurum: LOD0'ın renderer'ları = tek parça model + parçalı LOD0'ın dışındakiler (gölge modeli)
            for (int li = 0; li < lods.Length; li++)
                foreach (var r in lods[li].renderers)
                {
                    if (r == null) continue;
                    if (li == 0 && parcali != null && r.transform.IsChildOf(parcali)) continue;   // tek parça sürümde yok
                    bool icinde = false;
                    foreach (var g in lodlar) if (r.transform == g || r.transform.IsChildOf(g)) { icinde = true; break; }
                    if (!icinde) return b;
                }
            var kokTers = kok.worldToLocalMatrix;
            foreach (var r in lods[uzakDuzey].renderers)
            {
                if (r == null) continue;
                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null || !mf.sharedMesh.isReadable) return b;
                string mad = mf.sharedMesh.name;
                if (park) { if (!mad.EndsWith("_Hafif")) return b; b.agac = true; }   // KumeAdayi: park kümede ağaç gibi (animasyon kapalı)
                else if (agac && mad.EndsWith("_Uzak")) b.agac = true;               // KumeAdayi ile aynı ayrım
                else if (!mad.EndsWith("_UzakBina")) return b;
                // ağaçta malzemeler önce salınan kopyalara (AgacSalinimi.Uygula, renklendirmeden önce: Originals bunları görür)
                var ms = agac ? AgacSalinimi.KopyaDizisi(r.sharedMaterials) : r.sharedMaterials;
                b.uzak.Add((mf.sharedMesh, kokTers * r.transform.localToWorldMatrix, AtolyeAyari.PastelZeminCevir(ms)));
            }
            if (b.uzak.Count == 0) return b;
            foreach (var r in prefab.GetComponentsInChildren<Renderer>(true))
            {
                var t = r.transform;
                if (parcali != null && t.IsChildOf(parcali)) continue;   // tek parça sürümde silinir
                bool tekte = tekT != null && t.IsChildOf(tekT);
                if (tekte ? !EtkinZincirTek(t, kok, tekT) : !EtkinZincir(t, kok)) continue;   // LOD0Tek tek parça sürümde açılır
                if (!(r is MeshRenderer)) return b;
                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null) return b;
                b.sinirlar.Add((kokTers * t.localToWorldMatrix, mf.sharedMesh.bounds));
            }
            if (b.sinirlar.Count == 0) return b;
            b.lgBoy = lg.size;
            b.gecis1 = lods[park ? 0 : 1].screenRelativeTransitionHeight;   // kümeye geçiş: parkta LOD0 → LOD1 (KumeAdayi ile aynı)
            b.uygun = true;
            return b;
        }

        /// <summary>EtkinZincir, ama tek parça kökünün (LOD0Tek) kendi kapalılığı sayılmaz (TekSurum onu açar).</summary>
        static bool EtkinZincirTek(Transform t, Transform kok, Transform tekT)
        {
            for (; t != null && t != kok; t = t.parent) if (t != tekT && !t.gameObject.activeSelf) return false;
            return true;
        }

        static bool EtkinZincir(Transform t, Transform kok)
        {
            for (; t != null && t != kok; t = t.parent) if (!t.gameObject.activeSelf) return false;
            return true;
        }

        /// <summary>Sanal binanın dünya sınırı: nesnenin CombinedBounds'uyla aynı (her parçanın dönüşmüş mesh sınırı).</summary>
        static Bounds SanalSinir(SablonBilgi sb, Transform holder, Vector3 yerelPoz, Quaternion yerelRot, float olcek)
        {
            var W = holder.localToWorldMatrix * Matrix4x4.TRS(yerelPoz, yerelRot, Vector3.one * olcek);
            Bounds sonuc = default;
            for (int i = 0; i < sb.sinirlar.Count; i++)
            {
                var (rel, mb) = sb.sinirlar[i];
                var bb = SinirDonustur(W * rel, mb);
                if (i == 0) sonuc = bb; else sonuc.Encapsulate(bb);
            }
            return sonuc;
        }

        static Bounds SinirDonustur(Matrix4x4 m, Bounds b)
        {
            var c = m.MultiplyPoint3x4(b.center);
            var e = b.extents;
            var x = new Vector3(Mathf.Abs(m.m00) * e.x + Mathf.Abs(m.m01) * e.y + Mathf.Abs(m.m02) * e.z,
                                Mathf.Abs(m.m10) * e.x + Mathf.Abs(m.m11) * e.y + Mathf.Abs(m.m12) * e.z,
                                Mathf.Abs(m.m20) * e.x + Mathf.Abs(m.m21) * e.y + Mathf.Abs(m.m22) * e.z);
            return new Bounds(c, x * 2f);
        }

        /// <summary>Sanal binayı kümesine ekler (KumeAdayi'nin sanal karşılığı).</summary>
        void SanalKumeAdayi(Transform holder, SanalBina v)
        {
            var ls = holder.lossyScale;
            float boy = v.bilgi.lgBoy * v.olcek * Mathf.Max(Mathf.Abs(ls.x), Mathf.Abs(ls.y));
            float oran = boy / Mathf.Max(0.0005f, v.bilgi.gecis1);
            KumeyeEkle(holder, new KumeUye { holder = holder, sanal = v, oran = oran, agac = v.bilgi.agac, boyCarpani = v.boyCarpani }, boy);
        }

        // ---------------------------------------------------------------- kurulum (yaklaşınca)

        readonly List<Kume> somutKuyruk = new List<Kume>();
        const float SomutButcesiMs = 3f;
        int somutKurulan;

        /// <summary>Küme işi sürüyor mu (kurulum, bina kurma, geçiş): hız ölçümü durulmasını bekler.</summary>
        public bool KumeCalisiyor
        {
            get
            {
                if (somutKuyruk.Count > 0 || yakinaGecen.Count > 0 || uzagaGecen.Count > 0) return true;
                foreach (var k in kumeListe) if (k.kirli && k.uyeler.Count > 0) return true;
                return false;
            }
        }

        void SomutKuyrugaEkle(Kume k)
        {
            if (!k.somutBekliyor) { k.somutBekliyor = true; somutKuyruk.Add(k); }
        }

        /// <summary>Her karede: kameraya yaklaşan kümelerin sanal binalarını karede birkaç ms'lik dilimle kurar.</summary>
        void SomutAdim()
        {
            if (somutKuyruk.Count == 0) return;
            var sw = System.Diagnostics.Stopwatch.StartNew();
            double butce = AcilisHizli ? AcilisButcesiMs : SomutButcesiMs;
            if (somutKuyruk.Count > 1) somutKuyruk.Sort(BuyukOnce);   // en büyük görünen önce
            for (int i = 0; i < somutKuyruk.Count && sw.Elapsed.TotalMilliseconds < butce; i++)
            {
                var k = somutKuyruk[i];
                foreach (var u in k.uyeler)
                {
                    if (sw.Elapsed.TotalMilliseconds >= butce) break;
                    if (u.sanal == null || u.sanal.inst != null) continue;
                    if (u.holder == null) continue;
                    if (!u.holder.gameObject.activeInHierarchy) break;   // 2D haritada tutucular kapalı: sonra
                    Somutlastir(k, u);
                }
            }
            for (int i = somutKuyruk.Count - 1; i >= 0; i--)
            {
                var k = somutKuyruk[i];
                if (SanalKalan(k) == 0) { k.somutBekliyor = false; somutKuyruk.RemoveAt(i); }
            }
        }

        static int SanalKalan(Kume k)
        {
            int n = 0;
            foreach (var u in k.uyeler) if (u.sanal != null && u.sanal.inst == null && u.holder != null) n++;
            return n;
        }

        /// <summary>Sanal binanın asıl nesnesini kurar (AddPrefabIc'in sanal kurulumda atladığı işler).</summary>
        void Somutlastir(Kume k, KumeUye u)
        {
            var v = u.sanal;
            AtolyeUretici.MeshleriDoldur(v.sablon);   // u151: yakın modeller ertelenmişse önce yazılır
            if (v.kaynak == null) v.kaynak = TekSurum(v.sablon);   // u156: tek parça sürüm ilk kurulumda
            var inst = Instantiate(v.kaynak, u.holder, false);
            inst.transform.localPosition = v.yerelPoz;
            inst.transform.localRotation = v.yerelRot;
            inst.transform.localScale = Vector3.one * v.olcek;
            v.inst = inst;
            somutKurulan++;
            if (v.kaynak == v.sablon)   // u157: ağaç (şablonun kendisi kopyalandı): AddPrefabIc'teki temizlik
            {
                foreach (var col in inst.GetComponentsInChildren<Collider>()) Destroy(col);
                foreach (var rb in inst.GetComponentsInChildren<Rigidbody>()) Destroy(rb);
                foreach (var l in inst.GetComponentsInChildren<Light>()) Destroy(l);
            }
            var rs = inst.GetComponentsInChildren<Renderer>();
            GolgeAyarla(inst, rs);
            if (AgacSalinimi.AgacMi(v.sablon)) AgacSalinimi.Uygula(rs);   // u157: renklendirmeden önce (u161: bilgi.agac parkta da açık, ona değil)
            Tint(rs, CityMap.I != null && !CityMap.I.IsUnlocked(v.tile), v.seed);
            foreach (var r in rs) MevsimTak(r);
            YasayanSehir.EvEkle(inst, v.tile);
            if (GeceIsiklari.I != null) foreach (var r in rs) GeceIsiklari.I.KumeEkle(r);
            if (karKuruldu && karKuyruk == null)
            {
                int d0 = karDuz.Count, e0 = karEgik.Count;
                foreach (var r in rs) KarKabuguEkle(r);
                for (int i = d0; i < karDuz.Count; i++) if (karDuz[i] != null) karDuz[i].SetActive(karDuzGorunur);
                for (int i = e0; i < karEgik.Count; i++) if (karEgik[i] != null) karEgik[i].SetActive(karEgikGorunur);
            }
            var lodlar = new List<GameObject>(4);
            foreach (Transform c in inst.transform)
                if (c.name == "LOD0" || c.name == "LOD1" || c.name == "LOD2" || c.name == "Golge") lodlar.Add(c.gameObject);
            u.lodlar = lodlar.ToArray();
            KumeUyeDurum(u, k.uzakta);
        }
    }
}
