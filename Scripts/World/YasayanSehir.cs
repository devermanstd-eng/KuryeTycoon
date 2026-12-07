using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Yaşayan şehir (u101): açılan kapılar, açılan pencereler ve konutların sakinleri. Yalnızca görseldir: siparişe, zamanlamaya,
    /// dengeye ve kayda dokunmaz; yalnız okur (saat, hava, kuryelerin durumu, siparişin müşteri karesi).
    ///  • Kapılar: kanatlar ayrı nesne değildir, köşe gölgelendiricisi açar (Resources/Gorsel/CevreAnimasyon.hlsl: mod 9 "Kanat").
    ///    <see cref="KapiAc"/> bir kapının dünya konumunu "açık kalsın" diye bildirir (figür eşiğe yakınken her karede); istek
    ///    kesilince kanat kendiliğinden kapanır. Aynı anda en çok 8 kapı (gölgelendirici dizisi <c>_KuryeKapi</c>).
    ///  • Pencereler: <c>_KuryePencere</c> açık pencere oranıdır (saat, hava, mevsim: sıcak ve güneşli gündüz çok; yağmur, soğuk,
    ///    kar, kış ve gece hiç). Hangi pencerenin açılacağını gölgelendirici pencerenin kendi rastgele sayısından bulur:
    ///    bina başına CPU maliyeti yoktur, uzak binalarda (LOD1 ve ötesi) kanat yoktur.
    ///  • Sakinler: konut türündeki atölye binaları <see cref="EvEkle"/> ile kaydolur (bileşen eklenmez, kare → kayıt sözlüğü).
    ///    0,3 sn'de bir yalnız ekranın ortasındaki kareler taranır (kamera yakınken: DukkanCanli ile aynı eşik); oradaki evler
    ///    "etkin" olur. Etkin evde: sabah sakinler kapıdan çıkıp kaldırımda yürür ve kaybolur, akşam sokaktan gelip girer, gün
    ///    içinde arada biri çıkar ya da gelir; gerçek bir kurye o eve teslimata yaklaşınca sakin kapıya çıkar, kurye figürü
    ///    paketi verir, sakin içeri girer, kapı kapanır. Uzaktaki evlerin hiçbir maliyeti yoktur.
    ///  • Ayar: Resources/Gorsel/AtolyeAyari.asset &gt; canliKapiPencere (kapalıyken hepsi durur).
    /// </summary>
    public class YasayanSehir : MonoBehaviour
    {
        const int KapiSayisi = 8;                  // CevreAnimasyon.hlsl: KURYE_KAPI_SAYISI
        const float KapiTutma = 0.6f;              // son istekten sonra kapının açık kaldığı süre (sn)
        const float TaramaAraligi = 0.3f;
        const float YakinBoy = 0.09f;              // bir karenin ekran yüksekliğine oranı bunu geçince evler canlanır (DukkanCanli ile aynı)
        const float YuruHizi = 1.4f;               // m / sn
        const float KapiMenzili = 1.7f;            // figür eşiğe bu kadar yaklaşınca kapı açılır (metre)

        static YasayanSehir ornek;
        static readonly int KapiId = Shader.PropertyToID("_KuryeKapi"), PencereId = Shader.PropertyToID("_KuryePencere");

        // ---------------------------------------------------------------- kurulum

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi()
        {
            ornek = null;
            kapilar.Clear();
            evler.Clear();
            etkinler.Clear();
            kapiDolu = false;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Kur() { Ornek(); }

        static YasayanSehir Ornek()
        {
            if (ornek != null) return ornek;
            if (!Application.isPlaying) return null;
            var go = new GameObject("Yaşayan şehir");
            DontDestroyOnLoad(go);
            ornek = go.AddComponent<YasayanSehir>();
            return ornek;
        }

        // ---------------------------------------------------------------- kapılar

        struct Kapi { public Vector3 yer; public float acik, sonIstek; }
        static readonly List<Kapi> kapilar = new List<Kapi>(KapiSayisi);
        static readonly Vector4[] kapiDizi = new Vector4[KapiSayisi];
        static bool kapiDolu;

        /// <summary>
        /// Kapının (eşiğinin) dünya konumu: çağrıldığı sürece kanat açık durur, çağrı kesilince kapanır. Kapı parçasının açılan
        /// kanadı yoksa hiçbir şey olmaz. Aynı anda 8'den fazla kapı istenirse fazlası açılmaz.
        /// </summary>
        public static void KapiAc(Vector3 dunya)
        {
            if (!AtolyeAyari.CanliKapiPencere || Ornek() == null) return;
            float simdi = Time.unscaledTime;
            for (int i = 0; i < kapilar.Count; i++)
            {
                var k = kapilar[i];
                if ((k.yer - dunya).sqrMagnitude > 0.0009f) continue;     // 0,03 kare = 30 cm: aynı kapı
                k.sonIstek = simdi;
                kapilar[i] = k;
                return;
            }
            if (kapilar.Count >= KapiSayisi) return;
            kapilar.Add(new Kapi { yer = dunya, acik = 0f, sonIstek = simdi });
        }

        void KapilariGuncelle(float simdi, float dt)
        {
            if (kapilar.Count == 0 && !kapiDolu) return;
            for (int i = kapilar.Count - 1; i >= 0; i--)
            {
                var k = kapilar[i];
                float hedef = simdi - k.sonIstek < KapiTutma ? 1f : 0f;
                k.acik = Mathf.MoveTowards(k.acik, hedef, dt * (hedef > k.acik ? 2.6f : 1.6f));
                if (k.acik <= 0f && hedef <= 0f) kapilar.RemoveAt(i);
                else kapilar[i] = k;
            }
            for (int i = 0; i < KapiSayisi; i++)
                kapiDizi[i] = i < kapilar.Count ? new Vector4(kapilar[i].yer.x, kapilar[i].yer.y, kapilar[i].yer.z, kapilar[i].acik) : Vector4.zero;
            Shader.SetGlobalVectorArray(KapiId, kapiDizi);
            kapiDolu = kapilar.Count > 0;
        }

        // ---------------------------------------------------------------- pencereler

        float pencere, pencereHedef, sonrakiPencere;

        /// <summary>Açık pencere oranı (0–0,5): saat, hava ve mevsime göre. Yağmur, fırtına, soğuk, kar, kış ve gece: 0.</summary>
        static float PencereHedefi()
        {
            if (!AtolyeAyari.CanliKapiPencere) return 0f;
            var clk = GameClock.I;
            if (clk == null) return 0f;
            float saat = DayNight.HourF;
            if (saat < 7.5f || saat >= 20.5f || DayNight.Night01 > 0.2f) return 0f;
            var mevsim = clk.Season;
            if (mevsim == Season.Kis) return 0f;
            float f = saat < 10f ? 0.12f : saat < 18f ? 0.26f : 0.16f;
            if (mevsim != Season.Yaz) f *= 0.7f;
            var w = WeatherSystem.I;
            if (w != null)
            {
                if (w.IsRainy || w.IsCold) return 0f;
                if (w.IsHot) f *= 1.7f;
                else if (w.Current == WeatherKind.Bulutlu) f *= 0.5f;
            }
            return Mathf.Min(f, 0.5f);
        }

        void PencereleriGuncelle(float simdi, float dt)
        {
            if (simdi >= sonrakiPencere)
            {
                sonrakiPencere = simdi + 1f;
                pencereHedef = PencereHedefi();
            }
            if (Mathf.Approximately(pencere, pencereHedef)) return;
            // yavaş: pencereler birer birer, birkaç saniyede açılır / kapanır
            pencere = Mathf.MoveTowards(pencere, pencereHedef, dt * 0.05f);
            Shader.SetGlobalFloat(PencereId, pencere);
        }

        // ---------------------------------------------------------------- evler

        class Figur
        {
            public Transform kok, kolSol, kolSag, bacakSol, bacakSag;
            public GameObject esya;
            public Vector3 yer;                     // model uzayı (metre, Z yukarı)
            public Vector2 bakis = new Vector2(0f, -1f);
            public readonly List<Vector3> yol = new List<Vector3>();
            public int asama;                       // 0 yürüyor, bitince silinir · 1 kapıda bekliyor (sakin) · 2 paketi veriyor (kurye)
            public float bekle, faz;
            public bool yuruyor, uzaniyor, kurye;
        }

        class Ev
        {
            public Transform kok;                   // binanın kökü (model metresi → dünya: AtolyePlani.Yerel)
            public AtolyePlani plan;
            public Vector2Int kare;
            public uint tohum;
            public int sakin;                       // 1–3
            public bool etkin;
            public int damga;
            public Transform canli;
            public readonly List<Figur> figurler = new List<Figur>();
            public int sonGun = -1, cikan, donen;   // bugün sabah çıkmış / akşam dönmüş sakinler (bit)
            public float sonDakika;
            public int teslimSiparis = -1;          // kapıda karşılanan son sipariş (aynı sipariş bir kez)
            public Figur karsilayan, kuryeFigur;
        }

        static readonly Dictionary<Vector2Int, Ev> evler = new Dictionary<Vector2Int, Ev>();
        static readonly List<Ev> etkinler = new List<Ev>();
        float sonrakiTarama;
        int taramaNo;

        /// <summary>
        /// City3D bir atölye binasını (dükkânsız) yerleştirince çağırır: konut türündeyse ve kapısı varsa sakinli ev olarak
        /// kaydolur. Binaya bileşen eklemez; ev kameraya yaklaşana kadar hiçbir maliyeti yoktur.
        /// </summary>
        public static void EvEkle(GameObject inst, Vector2Int kare)
        {
            if (inst == null || !Application.isPlaying) return;
            var p = inst.GetComponent<AtolyePlani>();
            if (p == null || p.turGrup != "Konut" || p.hucreOrta == null || p.kapiHucre < 0 || p.kapiHucre >= p.hucreOrta.Length) return;
            if (evler.TryGetValue(kare, out var eski) && eski.kok != null) return;      // karede bir ev yeter
            Ornek();
            uint t = unchecked((uint)(kare.x * 73856093) ^ (uint)(kare.y * 19349663));
            evler[kare] = new Ev { kok = inst.transform, plan = p, kare = kare, tohum = t, sakin = 1 + (int)((t >> 5) % 3u) };
        }

        static float Rast(uint tohum, int k)
        {
            unchecked
            {
                uint h = tohum * 2654435761u + (uint)k * 40503u;
                h ^= h >> 15; h *= 2246822519u; h ^= h >> 13;
                return (h & 0xffff) / 65536f;
            }
        }

        void Update()
        {
            float simdi = Time.unscaledTime;
            float gercek = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            KapilariGuncelle(simdi, gercek);
            PencereleriGuncelle(simdi, gercek);
            if (simdi >= sonrakiTarama)
            {
                sonrakiTarama = simdi + TaramaAraligi;
                Tara();
            }
            if (etkinler.Count == 0) return;
            var clk = GameClock.I;
            bool durdu = clk == null || clk.Paused || clk.EventPause;
            float dt = durdu ? 0f : gercek * Mathf.Clamp(clk.EffectiveSpeed, 1f, 2.5f);
            for (int i = 0; i < etkinler.Count; i++) FigurleriGuncelle(etkinler[i], dt);
        }

        /// <summary>0,3 sn'de bir: ekranın ortasındaki karelerdeki evler etkin olur, ötekiler uyur; günlük hayat ve teslimatlar.</summary>
        void Tara()
        {
            var cam = Camera.main;
            var mc = MapCamera.I;
            bool yakin = false;
            Vector3 odak = Vector3.zero;
            float boy = 0f;
            if (AtolyeAyari.CanliKapiPencere && evler.Count > 0 && cam != null && mc != null && mc.Tilt01 >= 0.9f && DukkanCanli.Iceride == null)
            {
                // ekran ortasının zemindeki noktası (zemin: z = 0) ve bir karenin ekrandaki boyu (CatiKaldir ile aynı ölçü)
                Ray r = cam.ViewportPointToRay(new Vector3(0.5f, 0.5f, 0f));
                if (Mathf.Abs(r.direction.z) > 1e-4f)
                {
                    float t = -r.origin.z / r.direction.z;
                    if (t > 0f)
                    {
                        odak = r.origin + r.direction * t;
                        Vector3 v = cam.WorldToViewportPoint(odak), v2 = cam.WorldToViewportPoint(odak + cam.transform.right);
                        boy = Mathf.Abs(v2.x - v.x) * cam.aspect;
                        yakin = boy >= YakinBoy;
                    }
                }
            }
            taramaNo++;
            if (yakin)
            {
                int yari = Mathf.Clamp(Mathf.CeilToInt(0.55f / boy), 2, 6);
                int ox = Mathf.RoundToInt(odak.x), oy = Mathf.RoundToInt(odak.y);
                for (int dy = -yari; dy <= yari; dy++)
                    for (int dx = -yari; dx <= yari; dx++)
                    {
                        if (!evler.TryGetValue(new Vector2Int(ox + dx, oy + dy), out var ev)) continue;
                        if (ev.kok == null || ev.plan == null || !ev.kok.gameObject.activeInHierarchy) continue;
                        ev.damga = taramaNo;
                        if (!ev.etkin) Uyandir(ev);
                    }
            }
            for (int i = etkinler.Count - 1; i >= 0; i--)
                if (etkinler[i].damga != taramaNo || etkinler[i].kok == null) Uyut(etkinler[i]);
            if (etkinler.Count == 0) return;

            var clk = GameClock.I;
            if (clk == null || clk.Paused || clk.EventPause) return;
            for (int i = 0; i < etkinler.Count; i++) Rutin(etkinler[i], clk);
            TeslimatlariTara();
        }

        void Uyandir(Ev ev)
        {
            var go = new GameObject(CatiKaldir.CanliAd);      // bu adın altına kar katmanı kurulmaz (CatiKaldir.KarYok)
            go.transform.SetParent(ev.kok, false);
            ev.canli = go.transform;
            ev.etkin = true;
            ev.sonGun = -1;
            etkinler.Add(ev);
        }

        void Uyut(Ev ev)
        {
            ev.etkin = false;
            etkinler.Remove(ev);
            ev.figurler.Clear();
            ev.karsilayan = ev.kuryeFigur = null;
            if (ev.canli != null) Destroy(ev.canli.gameObject);
            ev.canli = null;
        }

        // ---------------------------------------------------------------- yerler (model metresi)

        /// <summary>Evin n'inci kapısının eşiği (0: ana kapı; sonrakiler sıra evin ek kapıları).</summary>
        static Vector3 Esik(Ev ev, int n)
        {
            var p = ev.plan;
            int ek = p.ekKapi != null ? p.ekKapi.Length : 0;
            n = ek > 0 ? ((n % (ek + 1)) + ek + 1) % (ek + 1) : 0;
            if (n == 0) { Vector3 e = p.Esik; e.z = p.esikZ; return e; }
            return new Vector3(p.ekKapi[n - 1].x, p.ekKapi[n - 1].y, p.esikZ);
        }

        static Vector3 Iceri(Vector3 esik) => esik + new Vector3(0f, 0.95f, 0f);
        /// <summary>Kapının önü (bahçe duvarının dışı, kaldırım): zemin kotunda.</summary>
        static Vector3 Disari(Vector3 esik) => new Vector3(esik.x, esik.y - 2.3f, 0f);
        static Vector3 KaldirimUcu(Vector3 esik, float yon, float uzak) => new Vector3(esik.x + yon * uzak, esik.y - 2.6f, 0f);

        // ---------------------------------------------------------------- günlük hayat

        void Rutin(Ev ev, GameClock clk)
        {
            float dk = clk.TotalMinutes % 1440f;
            int gun = clk.Day;
            if (gun != ev.sonGun)
            {
                // yeni gün ya da ev yeni uyandı: geçmiş saatler olmuş sayılır (ekrana gelince herkes birden çıkmaz)
                ev.sonGun = gun; ev.cikan = 0; ev.donen = 0; ev.sonDakika = dk;
                return;
            }
            float once = ev.sonDakika;
            ev.sonDakika = dk;
            if (dk <= once || ev.figurler.Count >= 3) return;
            bool haftaSonu = clk.IsWeekend;
            for (int i = 0; i < ev.sakin; i++)
            {
                int bit = 1 << i;
                float cikis = (haftaSonu ? 600f : 410f) + Rast(ev.tohum, i * 4 + 1 + gun * 7) * (haftaSonu ? 170f : 140f);
                float donus = 1010f + Rast(ev.tohum, i * 4 + 2 + gun * 7) * 190f;
                if ((ev.cikan & bit) == 0 && once < cikis && dk >= cikis) { ev.cikan |= bit; Cikar(ev, i); return; }
                if ((ev.donen & bit) == 0 && once < donus && dk >= donus) { ev.donen |= bit; Getir(ev, i); return; }
            }
            // gün içinde arada biri çıkar ya da gelir (sakin başına ortalama ~4 oyun saatinde bir)
            if (dk > 480f && dk < 1260f && Random.value < (dk - once) * ev.sakin / 240f)
            {
                int kim = Random.Range(0, ev.sakin);
                if (Random.value < 0.5f) Cikar(ev, kim); else Getir(ev, kim);
            }
        }

        /// <summary>Sakin kapıdan çıkar, kaldırımda yürür, kaybolur.</summary>
        void Cikar(Ev ev, int kim)
        {
            Vector3 esik = Esik(ev, kim);
            var f = FigurKur(ev, false, ev.tohum + (uint)kim * 97u);
            f.yer = Iceri(esik);
            f.yol.Add(esik);
            f.yol.Add(Disari(esik));
            f.yol.Add(KaldirimUcu(esik, Random.value < 0.5f ? -1f : 1f, Random.Range(4f, 6.5f)));
            f.asama = 0;
        }

        /// <summary>Sakin sokaktan gelir, kapıdan girer.</summary>
        void Getir(Ev ev, int kim)
        {
            Vector3 esik = Esik(ev, kim);
            var f = FigurKur(ev, false, ev.tohum + (uint)kim * 97u);
            f.yer = KaldirimUcu(esik, Random.value < 0.5f ? -1f : 1f, Random.Range(4f, 6.5f));
            f.yol.Add(Disari(esik));
            f.yol.Add(esik);
            f.yol.Add(Iceri(esik));
            f.asama = 0;
            if (Random.value < 0.4f) PosetVer(f);          // alışverişten dönen
        }

        // ---------------------------------------------------------------- teslimat (gerçek kurye yaklaşınca)

        /// <summary>
        /// Müşteriye giden gerçek kuryelere bakar (yalnız okur): siparişin müşteri karesi etkin bir evse ve kurye kapı karesine
        /// yaklaştıysa o evde karşılama başlar. Siparişe ve kuryeye hiçbir şey yazılmaz.
        /// </summary>
        void TeslimatlariTara()
        {
            var cm = CourierManager.I;
            if (cm == null) return;
            for (int i = 0; i < cm.Couriers.Count; i++)
            {
                var c = cm.Couriers[i];
                if (c == null) continue;
                var st = c.State;
                if (st != CourierState.MusteriyeGidiyor && st != CourierState.KataCikiyor) continue;
                var o = c.CurrentOrder;
                if (o == null) continue;
                if (!evler.TryGetValue(o.customerTile, out var ev) || !ev.etkin) continue;
                if (ev.teslimSiparis == o.id || ev.karsilayan != null || ev.kuryeFigur != null) continue;
                Vector2 kapiKaresi = o.customerDoor;
                if ((c.Position - kapiKaresi).sqrMagnitude > 2.25f) continue;
                ev.teslimSiparis = o.id;
                Karsila(ev, o.id);
            }
        }

        /// <summary>Sakin kapıya çıkar ve bekler; kurye figürü kaldırımdan gelir, paketi verir; sakin içeri girer.</summary>
        void Karsila(Ev ev, int siparis)
        {
            Vector3 esik = Esik(ev, siparis);                   // sıra evde siparişe göre bir kapı
            var s = FigurKur(ev, false, ev.tohum + (uint)siparis * 31u);
            s.yer = Iceri(esik);
            s.yol.Add(esik + new Vector3(0f, 0.15f, 0f));
            s.asama = 1;
            s.bekle = 14f;                                      // kurye figürü gelmezse içeri döner
            ev.karsilayan = s;

            var k = FigurKur(ev, true, 0u);
            Vector3 dis = Disari(esik);
            k.yer = dis + new Vector3(Random.value < 0.5f ? -1.6f : 1.6f, -0.9f, 0f);
            k.yol.Add(dis);
            k.yol.Add(new Vector3(esik.x + 0.12f, esik.y - 0.85f, esik.z * 0.6f));
            k.asama = 2;
            k.bekle = 1.3f;
            PosetVer(k);
            ev.kuryeFigur = k;
        }

        // ---------------------------------------------------------------- figürler

        Figur FigurKur(Ev ev, bool kurye, uint tohum)
        {
            DukkanCanli.MeshleriHazirla();
            var kup = DukkanCanli.kupMesh;
            var kure = DukkanCanli.kureMesh;
            var f = new Figur { kurye = kurye };
            var kk = new GameObject(kurye ? "Kurye" : "Sakin").transform;
            kk.SetParent(ev.canli, false);
            f.kok = kk;
            Color ust = DukkanCanli.UstRenk[(int)(Rast(tohum, 1) * DukkanCanli.UstRenk.Length) % DukkanCanli.UstRenk.Length];
            Color alt = DukkanCanli.AltRenk[(int)(Rast(tohum, 2) * DukkanCanli.AltRenk.Length) % DukkanCanli.AltRenk.Length];
            Color sac = DukkanCanli.SacRenk[(int)(Rast(tohum, 3) * DukkanCanli.SacRenk.Length) % DukkanCanli.SacRenk.Length];
            Color ten = DukkanCanli.TenRenk[(int)(Rast(tohum, 4) * DukkanCanli.TenRenk.Length) % DukkanCanli.TenRenk.Length];
            Color ayakkabi = new Color32(0x3a, 0x2a, 0x22, 255);
            if (kurye) { ust = CompanyProfile.Primary; alt = DukkanCanli.AltRenk[3]; }
            f.bacakSol = DukkanCanli.Uzuv(kk, Dil.L("bacak sol"), new Vector3(-0.09f, 0.82f, 0f), new Vector3(0.14f, 0.76f, 0.17f), alt, ayakkabi);
            f.bacakSag = DukkanCanli.Uzuv(kk, Dil.L("bacak sağ"), new Vector3(0.09f, 0.82f, 0f), new Vector3(0.14f, 0.76f, 0.17f), alt, ayakkabi);
            DukkanCanli.Parcacik(kk, Dil.L("gövde"), kup, new Vector3(0f, 1.11f, 0f), new Vector3(0.42f, 0.62f, 0.24f), ust);
            f.kolSol = DukkanCanli.Uzuv(kk, Dil.L("kol sol"), new Vector3(-0.27f, 1.38f, 0f), new Vector3(0.1f, 0.5f, 0.1f), ust, ten);
            f.kolSag = DukkanCanli.Uzuv(kk, Dil.L("kol sağ"), new Vector3(0.27f, 1.38f, 0f), new Vector3(0.1f, 0.5f, 0.1f), ust, ten);
            DukkanCanli.Parcacik(kk, "boyun", kup, new Vector3(0f, 1.45f, 0f), new Vector3(0.12f, 0.08f, 0.12f), ten);
            DukkanCanli.Parcacik(kk, Dil.L("baş"), kure, new Vector3(0f, 1.62f, 0f), new Vector3(0.28f, 0.3f, 0.28f), ten);
            DukkanCanli.Parcacik(kk, Dil.L("saç"), kure, new Vector3(0f, 1.69f, -0.03f), new Vector3(0.3f, 0.22f, 0.3f), sac);
            if (kurye) DukkanCanli.Parcacik(kk, Dil.L("çanta"), kup, new Vector3(0f, 1.15f, -0.27f), new Vector3(0.4f, 0.48f, 0.28f), CompanyProfile.Primary);
            ev.figurler.Add(f);
            return f;
        }

        static void PosetVer(Figur f)
        {
            if (f.esya != null) return;
            f.esya = DukkanCanli.Parcacik(f.kolSag, Dil.L("poşet"), DukkanCanli.kupMesh, new Vector3(0f, -0.72f, 0.04f), new Vector3(0.17f, 0.32f, 0.26f), new Color32(0xc4, 0x9a, 0x6c, 255));
        }

        static void PosetAl(Figur f)
        {
            if (f.esya != null) Destroy(f.esya);
            f.esya = null;
        }

        static void FigurSil(Ev ev, Figur f)
        {
            ev.figurler.Remove(f);
            if (f.kok != null) Destroy(f.kok.gameObject);
            f.kok = null;
            if (ev.karsilayan == f) ev.karsilayan = null;
            if (ev.kuryeFigur == f) ev.kuryeFigur = null;
        }

        /// <summary>Yol boyunca yürütür. Yol bittiyse true.</summary>
        static bool Yuru(Figur f, float dt)
        {
            f.yuruyor = false;
            float kalan = YuruHizi * dt;
            while (f.yol.Count > 0 && kalan > 0f)
            {
                Vector3 fark = f.yol[0] - f.yer;
                float d = fark.magnitude;
                if (d > 1e-4f)
                {
                    var yatay = new Vector2(fark.x, fark.y);
                    if (yatay.sqrMagnitude > 1e-6f) f.bakis = yatay.normalized;
                    f.yuruyor = true;
                }
                if (d <= kalan) { f.yer = f.yol[0]; kalan -= d; f.yol.RemoveAt(0); }
                else { f.yer += fark / d * kalan; kalan = 0f; }
            }
            return f.yol.Count == 0;
        }

        static void Ciz(Figur f, float dt)
        {
            if (f.kok == null) return;
            f.kok.localPosition = AtolyePlani.Yerel(f.yer);
            Vector3 ileri = AtolyePlani.Yerel(new Vector3(f.bakis.x, f.bakis.y, 0f));
            if (ileri.sqrMagnitude > 1e-12f) f.kok.localRotation = Quaternion.LookRotation(ileri.normalized, Vector3.up);
            float sal = 0f;
            if (f.yuruyor) { f.faz += dt * 7.5f; sal = Mathf.Sin(f.faz) * 28f; }
            else if (!f.uzaniyor) f.faz = 0f;
            f.bacakSol.localRotation = Quaternion.Euler(sal, 0f, 0f);
            f.bacakSag.localRotation = Quaternion.Euler(-sal, 0f, 0f);
            float solKol = -sal * 0.8f, sagKol = sal * 0.8f;
            if (f.uzaniyor && !f.yuruyor) sagKol = -65f;
            else if (f.esya != null) sagKol = f.yuruyor ? sal * 0.25f : 0f;
            f.kolSol.localRotation = Quaternion.Euler(solKol, 0f, 0f);
            f.kolSag.localRotation = Quaternion.Euler(sagKol, 0f, 0f);
        }

        void FigurleriGuncelle(Ev ev, float dt)
        {
            if (ev.kok == null || ev.canli == null || ev.figurler.Count == 0) return;
            for (int i = ev.figurler.Count - 1; i >= 0; i--)
            {
                var f = ev.figurler[i];
                bool vardi = Yuru(f, dt);
                if (f.asama == 0)
                {
                    if (vardi) { FigurSil(ev, f); continue; }
                }
                else if (f.asama == 1)
                {
                    // sakin kapıda: kurye figürü paketi verene kadar bekler (uzun sürerse içeri döner)
                    if (vardi)
                    {
                        f.bakis = new Vector2(0f, -1f);
                        f.bekle -= dt;
                        if (f.bekle <= 0f) IceriGonder(ev, f);
                    }
                }
                else
                {
                    // kurye figürü: kapıya varınca paketi uzatır, verir, döner
                    if (vardi)
                    {
                        f.bakis = new Vector2(0f, 1f);
                        f.uzaniyor = true;
                        f.bekle -= dt;
                        if (f.bekle <= 0f)
                        {
                            f.uzaniyor = false;
                            PosetAl(f);
                            var s = ev.karsilayan;
                            if (s != null) { PosetVer(s); IceriGonder(ev, s); }
                            f.asama = 0;
                            f.yol.Add(f.yer + new Vector3(f.yer.x < 0f ? 1.8f : -1.8f, -1.6f, -f.yer.z));
                            ev.kuryeFigur = null;
                        }
                    }
                }
                Ciz(f, dt);
            }
            // figür eşiğe yakınken (yürürken ya da kapıda beklerken) o kapı açık durur
            for (int i = 0; i < ev.figurler.Count; i++)
            {
                var f = ev.figurler[i];
                if (f.kurye || (f.yol.Count == 0 && f.asama != 1)) continue;
                Vector3 esik = EnYakinEsik(ev, f.yer);
                float dx = f.yer.x - esik.x, dy = f.yer.y - esik.y;
                if (dx * dx + dy * dy > KapiMenzili * KapiMenzili) continue;
                esik.z = 0f;
                KapiAc(ev.kok.TransformPoint(AtolyePlani.Yerel(esik)));
            }
        }

        static void IceriGonder(Ev ev, Figur f)
        {
            f.asama = 0;
            f.yol.Clear();
            f.yol.Add(Iceri(EnYakinEsik(ev, f.yer)));
            if (ev.karsilayan == f) ev.karsilayan = null;
        }

        static Vector3 EnYakinEsik(Ev ev, Vector3 yer)
        {
            int n = 1 + (ev.plan.ekKapi != null ? ev.plan.ekKapi.Length : 0);
            Vector3 en = Esik(ev, 0);
            float enD = float.MaxValue;
            for (int i = 0; i < n; i++)
            {
                Vector3 e = Esik(ev, i);
                float d = (e.x - yer.x) * (e.x - yer.x) + (e.y - yer.y) * (e.y - yer.y);
                if (d < enD) { enD = d; en = e; }
            }
            return en;
        }
    }
}
