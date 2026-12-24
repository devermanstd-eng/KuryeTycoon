using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurye gözü (u395, prototip): Ekip penceresinde bir kuryenin "Gözünden gör" düğmesi kamerayı o kuryenin başına koyar;
    /// kurye yolda giderken sokak seviyesinde onun gördüğünü izlersin. Esc haritaya döndürür.
    ///  • Kamera: kuryenin dünya konumunda (göz, kurye modelinin göz hizasında; model 0,36 kare), gittiği yöne bakar, dönüşlerde yumuşak
    ///    döner, yürürken/sürerken çok hafif sallanır. Geniş görüş açısı (70°), yakın kesme düzlemi küçük.
    ///  • Dünya yukarı = −Z (harita XY düzleminde, binalar −Z yönünde yükselir): LookRotation'ın yukarısı Vector3.back.
    ///  • Giriş iki adım (u396): önce harita kamerası kuryeye yakınlaşır (~0,5 sn), sonra MapCamera kapatılır (dükkân içi kamerası
    ///    gibi) ve kamera göze geçer. Bu bileşen öteki LateUpdate'lerden önce çalışır: şehir kümeleri aynı karede doğru kamerayı görür.
    ///    Model, çim, yaya ve maket bulanıklığı MapCamera.Zoom'a bağlı olduğundan göze geçmeden en yakına inilir (FocusOn):
    ///    harita kamerası en yakın seviyede kalır (modeller görünür, bulanıklık kapanır); çıkınca harita kuryenin üstünde kalır.
    ///  • Kurye duruyorsa (sipariş bekliyor) kamera yukarıdan izler; yola çıktığı an gözüne geçer (u397).
    ///  • Kuryenin aracı içeriden görünür: gidon, gösterge, direksiyon (u398, KuryeGozuArac.cs).
    ///  • Kuryenin kendi modeli (ve halkası, çantası) gizlenir; çıkışta eski görünürlük geri verilir.
    ///  • Oyun hızı en çok 4× olur (daha hızlısı baş döndürür); çıkışta eski hıza dönülür (oyuncu o sırada değiştirmediyse).
    ///  • Kurye çevrimdışı olur, hesabı kapanır ya da oyun menüye dönerse mod kendiliğinden biter.
    ///  • Dükkân içi kamerası (IceriBakis) ile birlikte açık olmaz: biri açılınca öteki kapanır. Açıkken harita fare girdisi
    ///    (kaydırma, yakınlaştırma, tıklama) kapalıdır (GameUI.HandleMapMouse).
    /// Giriş: <see cref="Gir"/> (UiKuryeler.cs, "Gözünden gör"). Çıkış: <see cref="Cik"/> (GameUI.cs, Esc).
    /// </summary>
    [DefaultExecutionOrder(-100)]
    public class KuryeGozuKamera : MonoBehaviour
    {
        public static KuryeGozuKamera I { get; private set; }

        /// <summary>Kurye gözü şu an açık mı?</summary>
        public static bool Aktif => I != null && I.etkin;

        const float GozYuksekligi = 0.33f;   // kurye modeli 0,36 kare (CharacterVisuals.TargetHeight): göz hizası
        const float ArabaGozu = 0.24f;       // arabanın içinde oturan
        const float Fov = 70f;
        const float YakinKesme = 0.01f;      // 10 cm
        const float UzakKesme = 300f;
        const float AsagiEgim = 0.22f;       // gidon da görünsün diye hafif aşağı bakış
        const float ArabaEgim = 0.06f;
        const float DonusHizi = 5f;          // dönüşlerde yön yumuşatma (1/sn)
        const float MaxHiz = 4f;             // oyun hızı sınırı

        /// <summary>Kamera kuryenin gözüne yerleşti mi (yakınlaşma bitti)?</summary>
        public static bool Gozde => I != null && I.etkin && I.gozde;

        bool etkin, gozde;
        float girisSuresi;
        Courier hedef;
        Vector3 sonDunya;
        float aci;                           // gidiş yönü (derece, harita XY düzleminde)
        bool yonVar;
        float hareketli, sallanma;           // 0..1 hareket ölçüsü, sallanma fazı

        float oncekiHiz;
        bool hizDegisti;

        readonly Dictionary<Renderer, bool> gorunumler = new Dictionary<Renderer, bool>();
        GameObject sonModel;
        float yenilemeSayaci;

        KuryeGozuArac arac;                  // gözden görünen gidon / direksiyon (u398)
        float donus;                         // yumuşatılmış dönüş açısı (derece, + sağ)

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() { I = null; }

        void Awake() { I = this; }

        void OnDestroy()
        {
            Geri();
            if (I == this) I = null;
        }

        /// <summary>Kamerayı kuryenin gözüne alır. Kurye çevrimdışıysa açılmaz ve oyuncuya söylenir.</summary>
        public static bool Gir(Courier c)
        {
            if (c == null) return false;
            if (!c.IsOnline)
            {
                if (EventManager.I != null)
                    EventManager.I.Notify(Dil.F("{0} şu an çevrimdışı: gözünden görmek için önce çevrimiçi olmalı.", c.courierName));
                return false;
            }
            if (MapCamera.I == null || Camera.main == null) return false;
            IceriBakis.Cik();   // bir dükkânın içindeyse önce haritaya dön (iki kamera modu birlikte olmaz)
            if (I == null)
            {
                var go = new GameObject("Kurye gözü");
                go.AddComponent<KuryeGozuKamera>();   // Awake I'yi atar
            }
            I.Basla(c);
            return true;
        }

        /// <summary>Haritaya döner (Esc).</summary>
        public static void Cik()
        {
            if (I != null && I.etkin) I.Bitir(true);
        }

        void Basla(Courier c)
        {
            if (etkin) Bitir(false);
            hedef = c;
            etkin = true;
            gozde = false;
            girisSuresi = 0f;
            yonVar = false;
            aci = 0f;
            hareketli = 0f;
            sallanma = 0f;
            sonDunya = c.transform.position;
            sonModel = null;
            yenilemeSayaci = 0f;
            hizDegisti = false;
            if (EventManager.I != null)
                EventManager.I.Notify(c.State == CourierState.Bosta && c.OrderCount == 0
                    ? Dil.F("{0} şu an sipariş bekliyor. Siparişler'den ona iş ver: yola çıkınca gözünden görürsün. Esc: harita.", c.courierName)
                    : Dil.F("Kurye gözü: {0}. Oyun hızı en çok 4× olur; Esc ile haritaya dönersin.", c.courierName));
        }

        void Bitir(bool haritayaDon)
        {
            var c = hedef;
            Geri();
            // Dükkân içi kamerası açıldıysa harita kamerasını o yönetir
            if (gozde && MapCamera.I != null && !IceriBakis.Acik) MapCamera.I.enabled = true;
            etkin = false;
            gozde = false;
            hedef = null;
            if (haritayaDon && c != null && MapCamera.I != null) MapCamera.I.FocusOn(c.Position, 1f);
        }

        /// <summary>Gizlenen görünümleri ve oyun hızını eski haline getirir.</summary>
        void Geri()
        {
            if (arac != null) { arac.YokEt(); arac = null; }
            donus = 0f;
            foreach (var kv in gorunumler)
                if (kv.Key != null) kv.Key.enabled = kv.Value;
            gorunumler.Clear();
            var gc = GameClock.I;
            if (hizDegisti && gc != null && Mathf.Approximately(gc.SpeedMultiplier, MaxHiz)) gc.SpeedMultiplier = oncekiHiz;
            hizDegisti = false;
        }

        void LateUpdate()
        {
            if (!etkin) return;
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) { Bitir(false); return; }
            if (IceriBakis.Acik) { Bitir(false); return; }   // oyuncu bir dükkâna girdi: onun kamerası kazanır
            if (hedef == null)
            {
                Bitir(false);
                if (EventManager.I != null) EventManager.I.Notify(Dil.L("Kurye gözü kapandı: kurye artık ekipte değil."));
                return;
            }
            if (!hedef.IsOnline)
            {
                string ad = hedef.courierName;
                Bitir(true);
                if (EventManager.I != null) EventManager.I.Notify(Dil.F("Kurye gözü kapandı: {0} çevrimdışı oldu.", ad));
                return;
            }
            var cam = Camera.main;
            var mc = MapCamera.I;
            if (cam == null || mc == null) return;

            HiziSinirla();

            // Yön: gerçek hareketten (konum farkı); dururken son yön kalır
            Vector3 p = hedef.transform.position;
            Vector3 d = p - sonDunya;
            d.z = 0f;
            bool hareket = d.sqrMagnitude > 1e-7f;
            float donusHedef = 0f;
            if (hareket)
            {
                float hedefAci = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg;
                if (yonVar) donusHedef = Mathf.Clamp(-Mathf.DeltaAngle(aci, hedefAci), -30f, 30f);
                if (!yonVar) { aci = hedefAci; yonVar = true; }
                else aci = Mathf.LerpAngle(aci, hedefAci, 1f - Mathf.Exp(-DonusHizi * Time.unscaledDeltaTime));
            }
            sonDunya = p;

            // Önce harita kamerası en yakına iner (model, çim, yaya görünürlüğü ve bulanıklık MapCamera.Zoom'a bağlı), sonra göze geçilir
            if (!gozde)
            {
                mc.FocusOn(hedef.Position, 1f);
                girisSuresi += Time.unscaledDeltaTime;
                if (mc.Zoom < 0.97f && girisSuresi < 1.5f) return;
                if (!yonVar) return;   // u397: kurye duruyor: yukarıdan izle, yola çıkınca göze geç (yoksa duvara bakılıyordu)
                gozde = true;
                mc.enabled = false;
            }

            hareketli = Mathf.MoveTowards(hareketli, hareket ? 1f : 0f, Time.unscaledDeltaTime * 3f);
            sallanma += Time.unscaledDeltaTime * 9f * hareketli;

            float rad = aci * Mathf.Deg2Rad;
            var ileri = new Vector3(Mathf.Cos(rad), Mathf.Sin(rad), 0f);
            bool araba = hedef.vehicle == VehicleKind.Araba;
            float yuk = araba ? ArabaGozu : GozYuksekligi;
            // Yukarı −Z: göz zeminin −Z yönünde; +Z aşağı bakış demek
            var goz = p + new Vector3(0f, 0f, -yuk + Mathf.Sin(sallanma) * 0.003f * hareketli);
            var bak = ileri + new Vector3(0f, 0f, araba ? ArabaEgim : AsagiEgim);

            KuryeyiGizle();

            cam.orthographic = false;
            cam.fieldOfView = Fov;
            cam.nearClipPlane = YakinKesme;
            cam.farClipPlane = UzakKesme;
            cam.transform.SetPositionAndRotation(goz, Quaternion.LookRotation(bak, Vector3.back));

            // Kuryenin o an kullandığı araç (değişirse yeniden kurulur); binanın içinde kata çıkarken görünmez
            if (arac != null && arac.tur != hedef.vehicle) { arac.YokEt(); arac = null; }
            if (arac == null) arac = new KuryeGozuArac(hedef, transform);
            donus = Mathf.Lerp(donus, donusHedef, 1f - Mathf.Exp(-8f * Time.unscaledDeltaTime));
            arac.Guncelle(p + new Vector3(0f, 0f, -yuk), ileri, donus, hareketli, d.magnitude, hedef.State != CourierState.KataCikiyor);
        }

        void HiziSinirla()
        {
            var gc = GameClock.I;
            if (gc == null || gc.SpeedMultiplier <= MaxHiz) return;
            if (!hizDegisti) { oncekiHiz = gc.SpeedMultiplier; hizDegisti = true; }
            gc.SpeedMultiplier = MaxHiz;
        }

        /// <summary>Kuryenin kendi modeli, halkası ve çantası göz hizasında görüntüyü kapatır: her karede kapatılır
        /// (Courier.Update sprite'ları her karede yeniden açıp kapatıyor); model yenilenirse liste tazelenir.</summary>
        void KuryeyiGizle()
        {
            var m = hedef.Model;
            yenilemeSayaci -= Time.unscaledDeltaTime;
            if (m != sonModel || yenilemeSayaci <= 0f)
            {
                sonModel = m;
                yenilemeSayaci = 0.5f;
                foreach (var r in hedef.GetComponentsInChildren<Renderer>(true))
                    if (r != null && !gorunumler.ContainsKey(r)) gorunumler[r] = r.enabled;
            }
            foreach (var kv in gorunumler)
                if (kv.Key != null) kv.Key.enabled = false;
        }
    }
}
