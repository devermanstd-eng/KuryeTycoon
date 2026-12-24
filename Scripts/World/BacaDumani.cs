using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Çalışan bacalar: evlerin ince gri dumanı, fabrikaların beyaz buharı, ince egzozlar. Yalnız görüntü.
    ///  • Yerler Resources/YeniSehir/hedef_baca.bytes'tan (biçim: <see cref="Oku"/>). Dosya yoksa ya da bozuksa sessizce kapalı kalır.
    ///  • Parçacık sistemi yok: her bacada sabit sayıda topak, hepsinin hareketi BacaDumani.shader'da zamandan hesaplanır. 16 karelik
    ///    parça başına bir ya da birkaç RenderMeshInstanced çağrısı; görüş dışındaki parça çizilmez.
    ///  • Uzaklaştıkça topak sayısı 8 → 4 → 2 → 0 iner, kalanlar biraz büyür (Düşük kalitede bir kademe önce).
    ///  • Rüzgâr hava durumundan (Diorama ile aynı yön); oyun durunca duman da durur, hız trafikteki gibi artar. Ev bacalarının kaçının
    ///    yandığı mevsime ve soğuğa bağlı.
    /// Unity'de derlenmeden yazıldı.
    /// </summary>
    public class BacaDumani : MonoBehaviour
    {
        const string Kaynak = "YeniSehir/hedef_baca", GolgelendiriciAdi = "KuryeTycoon/BacaDumani";
        const float M = 14f;                 // metre / kare
        const float ParcaBoyu = 16f;         // kare
        const int KayitBoyu = 20;
        const int Topak = 8;                 // bacada topak
        const int BacaEnCok = 25;            // tek çizimde baca (200 kopya)
        /// <summary>Zamanın başa döndüğü yer (sn): 9, 6 ve 3 saniyelik ömürlerin 16 çıkışının ortak katı; dönüş görünmez.</summary>
        const float ZamanTuru = 2880f;
        // İlk 4 ya da 2 topak çizilince de çıkışlar eşit aralıklı kalsın
        static readonly float[] Sira = { 0f, 0.5f, 0.25f, 0.75f, 0.125f, 0.625f, 0.375f, 0.875f };
        static readonly int[] KademeTopak = { 8, 4, 2 };
        static readonly float[] KademeBuyut = { 1f, 1.2f, 1.5f };

        static readonly int BacaId = Shader.PropertyToID("_Baca"), BuyutId = Shader.PropertyToID("_Buyut"), ZamanId = Shader.PropertyToID("_DumanZaman"),
                            RuzgarId = Shader.PropertyToID("_DumanRuzgar"), EtkinId = Shader.PropertyToID("_DumanEtkin");

        struct Baca { public float x, z, y, cap; public int tur; }

        class Dizi { public int baca; public Matrix4x4[] matris; public MaterialPropertyBlock deger; }

        class Parca
        {
            public Bounds sinir;
            public readonly List<Baca> bacalar = new List<Baca>();
            public readonly List<Dizi> diziler = new List<Dizi>();
        }

        static Baca[] veri;
        static bool okundu;

        readonly List<Parca> parcalar = new List<Parca>();
        readonly Plane[] duzlemler = new Plane[6];
        readonly Material[] malzemeler = new Material[3];
        Mesh yuz;
        float zaman, ruzgar = 1.2f, etkin = -1f;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { veri = null; okundu = false; }

        public static void Kur(Transform ust)
        {
            if (!HedefSehir.Acik || SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null) return;
            if (!okundu)
            {
                okundu = true;
                var ta = Resources.Load<TextAsset>(Kaynak);
                if (ta != null)
                {
                    try { veri = Oku(ta.bytes); }
                    catch (Exception) { veri = null; }
                    Resources.UnloadAsset(ta);
                }
            }
            if (veri == null || veri.Length == 0) return;
            var sh = Shader.Find(GolgelendiriciAdi);
            if (sh == null || !sh.isSupported) return;
            var go = new GameObject("Baca dumanı");
            go.transform.SetParent(ust, false);
            go.AddComponent<BacaDumani>().Hazirla(sh);
        }

        /// <summary>
        /// Biçim (küçük uçlu): int32 imza 'BCA1', int32 n, n × { float x, z, y (metre; bacanın ağzı, y zeminden), float cap (metre),
        /// int32 tür (0 gri duman, 1 beyaz buhar, 2 ince egzoz) }. Bozuksa null. Örnek üretici: Tools/reklam_baca_ornek.py.
        /// </summary>
        static Baca[] Oku(byte[] b)
        {
            if (!ReklamPanolari.ImzaTamam(b, 'B', 'C', 'A', '1')) return null;
            int n = BitConverter.ToInt32(b, 4), p = 8;
            if (n < 0 || (long)n * KayitBoyu + 8 != b.Length) return null;
            float F() { float v = BitConverter.ToSingle(b, p); p += 4; return v; }
            int I() { int v = BitConverter.ToInt32(b, p); p += 4; return v; }
            var r = new Baca[n];
            for (int i = 0; i < n; i++)
            {
                Baca h;
                h.x = F(); h.z = F(); h.y = F(); h.cap = F();
                h.tur = I();
                float top = h.x + h.z + h.y + h.cap;
                if (float.IsNaN(top) || float.IsInfinity(top) || h.cap <= 0f || h.tur < 0 || h.tur > 2) return null;
                r[i] = h;
            }
            return r;
        }

        void Hazirla(Shader sh)
        {
            for (int i = 0; i < malzemeler.Length; i++)
            {
                malzemeler[i] = new Material(sh) { name = "Baca dumanı", enableInstancing = true };   // dil:yok
                malzemeler[i].SetFloat(BuyutId, KademeBuyut[i]);
            }
            yuz = new Mesh { name = "Duman topağı" };   // dil:yok
            yuz.vertices = new[] { new Vector3(-0.5f, -0.5f, 0f), new Vector3(-0.5f, 0.5f, 0f), new Vector3(0.5f, 0.5f, 0f), new Vector3(0.5f, -0.5f, 0f) };
            yuz.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            yuz.bounds = new Bounds(Vector3.zero, Vector3.one);

            var dizin = new Dictionary<Vector2Int, Parca>();
            foreach (var c in veri)
            {
                var yer = Yer(c);
                var k = new Vector2Int(Mathf.FloorToInt(yer.x / ParcaBoyu), Mathf.FloorToInt(yer.y / ParcaBoyu));
                if (!dizin.TryGetValue(k, out var p))
                {
                    dizin[k] = p = new Parca { sinir = new Bounds(yer, Vector3.zero) };
                    parcalar.Add(p);
                }
                p.sinir.Encapsulate(yer);
                p.bacalar.Add(c);
            }
            var rng = new System.Random(311);
            foreach (var p in parcalar)
            {
                p.sinir.Expand(8f);          // en çok sürüklenme (~45 m), yükselme (~22 m) ve topak boyu
                for (int bas = 0; bas < p.bacalar.Count; bas += BacaEnCok)
                {
                    int n = Mathf.Min(BacaEnCok, p.bacalar.Count - bas);
                    var d = new Dizi { baca = n, matris = new Matrix4x4[n * Topak], deger = new MaterialPropertyBlock() };
                    var v = new Vector4[n * Topak];
                    for (int i = 0; i < n; i++)
                    {
                        var c = p.bacalar[bas + i];
                        var m = Matrix4x4.Translate(Yer(c));
                        float faz = (float)rng.NextDouble(), tohum = (float)rng.NextDouble();
                        for (int t = 0; t < Topak; t++)      // önce bütün bacaların ilk topağı, sonra ikincisi…: baştan kesince her baca seyrelir
                        {
                            d.matris[t * n + i] = m;
                            v[t * n + i] = new Vector4(faz + Sira[t], tohum, c.tur, c.cap);
                        }
                    }
                    d.deger.SetVectorArray(BacaId, v);
                    p.diziler.Add(d);
                }
                p.bacalar.Clear();
                p.bacalar.TrimExcess();
            }
        }

        static Vector3 Yer(Baca c)
        {
            float x = c.x / M, y = c.z / M;
            return new Vector3(x, y, Mathf.Min(0f, Arazi.Z(x, y)) - c.y / M);
        }

        void OnDestroy()
        {
            foreach (var m in malzemeler) if (m != null) Destroy(m);
            if (yuz != null) Destroy(yuz);
        }

        /// <summary>Yanan ev bacalarının hedef oranı: kışın hepsi, yazın dörtte biri (ocak, mutfak); soğuk günde daha çok.</summary>
        static float EtkinHedef()
        {
            if (GameClock.I == null) return 0.7f;
            float o;
            switch (GameClock.I.Season)
            {
                case Season.Kis: o = 1f; break;
                case Season.Yaz: o = 0.25f; break;
                default: o = 0.65f; break;
            }
            if (WeatherSystem.I != null && WeatherSystem.I.IsCold) o += 0.25f;
            return Mathf.Min(1.1f, o + 0.1f);        // gölgelendirici eşiğe 0,1 kala söndürür
        }

        void LateUpdate()
        {
            var saat = GameClock.I;
            if (saat != null && !saat.Paused && !saat.EventPause)
            {
                float dt = Mathf.Min(Time.deltaTime, 0.1f) * Mathf.Clamp(Mathf.Sqrt(saat.SpeedMultiplier), 1f, 3f);      // HedefTrafik ile aynı
                zaman = Mathf.Repeat(zaman + dt, ZamanTuru);
                var fx = WeatherFx.I;
                float guc = fx != null && WeatherFx.Enabled ? Mathf.Clamp01(fx.WindAmt + fx.StormAmt * 0.6f) : 0.15f;     // Diorama ile aynı
                // çok yavaş değişir: topağın yeri rüzgârla çarpılır, ani değişim bütün dumanı yana sıçratırdı
                ruzgar = Mathf.MoveTowards(ruzgar, 0.6f + guc * 4.4f, dt * 0.12f);
                etkin = etkin < 0f ? EtkinHedef() : Mathf.MoveTowards(etkin, EtkinHedef(), dt * 0.03f);
            }
            var cam = Camera.main;
            if (cam == null || parcalar.Count == 0) return;
            foreach (var m in malzemeler)
            {
                m.SetFloat(ZamanId, zaman);
                m.SetVector(RuzgarId, new Vector4(0.94f, 0.34f, 0f, 0f) * ruzgar);
                m.SetFloat(EtkinId, etkin < 0f ? 0.7f : etkin);
            }
            GeometryUtility.CalculateFrustumPlanes(cam, duzlemler);
            var kam = cam.transform.position;
            float tan = 2f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            int dusuk = GrafikKalitesi.Seviye == GrafikKalitesi.Dusuk ? 1 : 0;
            foreach (var p in parcalar)
            {
                if (!GeometryUtility.TestPlanesAABB(duzlemler, p.sinir)) continue;
                // 4 metrelik topağın ekran boyuna oranı
                float oran = 4f / M / (cam.orthographic ? cam.orthographicSize * 2f : Mathf.Max(0.05f, Mathf.Sqrt(p.sinir.SqrDistance(kam)) * tan));
                int kademe = (oran > 0.022f ? 0 : oran > 0.011f ? 1 : oran > 0.0045f ? 2 : 3) + dusuk;
                if (kademe > 2) continue;
                var rp = new RenderParams(malzemeler[kademe])
                {
                    worldBounds = p.sinir,
                    shadowCastingMode = ShadowCastingMode.Off,
                    receiveShadows = false,
                    layer = gameObject.layer
                };
                foreach (var d in p.diziler)
                {
                    rp.matProps = d.deger;
                    Graphics.RenderMeshInstanced(rp, yuz, 0, d.matris, d.baca * KademeTopak[kademe]);
                }
            }
        }
    }
}
