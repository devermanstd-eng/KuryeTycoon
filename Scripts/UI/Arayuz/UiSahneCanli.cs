using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Sahnedeki bir nokta (yerlesim.json > canli; Blender betiği yazar): resimde 0–1 (x sağa, y aşağı). m: o derinlikte
    /// 1 metrenin resim genişliğine oranı (metre × m × tuvalin eni = piksel). m 0 ise nokta dosyada yok.
    /// </summary>
    [Serializable]
    public class ScNokta
    {
        public float x, y, m;
        public bool Gecerli => m > 0f;
    }

    /// <summary>
    /// Sahne resminden kesilip kendi ekseninde oynatılan dikdörtgen (yerlesim.json > canli): x0..y1 resimde 0–1, px / py
    /// dönme (ya da ölçek) noktası. Kenarları düz zemine (duvar, boş kâğıt) denk gelecek biçimde betikte seçilir: dikiş görünmez.
    /// </summary>
    [Serializable]
    public class ScKesit
    {
        public float x0, y0, x1, y1, px, py;
        public bool Gecerli => x1 - x0 > 0.001f && y1 - y0 > 0.001f;
    }

    /// <summary>
    /// Önceden render edilmiş sahnelerin (Kayıtlı oyunlar: UiKayitlarCanli.cs, Ayarlar: UiAyarlarCanli.cs) canlılığında ortak
    /// küçük parçalar. Dil ve yöntem ana menü garajındaki gibi (UiAnaMenuCanli.cs): yeni render yok, hepsi arayüz öğesi; öğeler
    /// bir kez kurulur, ekran boyu değişince yerleşir, her adımda yalnız kaydırma / ölçek / dönme / saydamlık yazılır (yerleşim
    /// değişmez, bellek ayrılmaz). AmgKarma (sözde rastgele), AmgDip (floresan kırpışması), AmcGizle, UiToz (toz taneleri),
    /// AnaMenuGaraj.Pus ve AnaMenuGorselleri.Parilti (yumuşak lekeler), AnaMenuIsik (gerçek saat / hava) oradan aynen kullanılır.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Canlılık adımı (ms): ana menüyle aynı. Grafik kalitesi Düşük'ken adımların yarısı atlanır (ScAtla).</summary>
        const int ScAdimMs = 33;

        /// <summary>Grafik kalitesi Düşük: daha az tane, daha seyrek adım, süs efektleri (yağmur ışığı, oda flaşı) yok.</summary>
        static bool ScDusuk => GrafikKalitesi.Seviye == GrafikKalitesi.Dusuk;

        /// <summary>
        /// Yumuşak leke (doku: beyaz Pus ya da sıcak Parilti), verilen renge boyalı; saydamlığı koddan. Yeri sabitse ScKoy
        /// yerleştirir; gezen lekede (buhar, dolaşan ışık) boy verilir (kare, piksel; sol üst köşede durur), her adımda kaydırma
        /// ve ölçek yazılır.
        /// </summary>
        static VisualElement ScLeke(VisualElement kap, string sinif, Texture2D doku, Color renk, float boy = 0f)
        {
            var e = U.Gecirgen(kap, sinif);
            e.style.backgroundImage = new StyleBackground(doku);
            e.style.unityBackgroundImageTintColor = renk;
            if (boy > 0f) { e.style.width = boy; e.style.height = boy; }
            return e;
        }

        /// <summary>Öğeyi merkezi (cx, cy) olacak biçimde yerleştirir (tuval pikseli). Yalnız ekran boyu değişince çağrılır.</summary>
        static void ScKoy(VisualElement e, float cx, float cy, float en, float boy)
        {
            if (e == null) return;
            e.style.left = cx - en * 0.5f;
            e.style.top = cy - boy * 0.5f;
            e.style.width = en;
            e.style.height = boy;
        }

        /// <summary>Saydamlığı yalnız değiştiyse yazar (öğe boş olabilir).</summary>
        static void ScOpak(VisualElement e, float a)
        {
            if (e == null) return;
            a = Mathf.Clamp01(a);
            if (Mathf.Abs(e.style.opacity.value - a) > 0.002f || (a == 0f && e.style.opacity.value != 0f)) e.style.opacity = a;
        }

        /// <summary>
        /// Sahne resminden kesit: resmin (x0..y1) parçasını gösteren öğe (arka planı sahnenin kendisi; boyu ve kayması
        /// ScKesitYerles'ten). Döndürülür ya da ölçeklenirse resmin o parçası oynamış gibi görünür; altındaki asıl parça örtülür.
        /// </summary>
        static VisualElement ScKesitKur(VisualElement kap, string sinif, Texture2D sahne)
        {
            var e = U.Gecirgen(kap, sinif);
            e.style.backgroundImage = new StyleBackground(sahne);
            e.style.backgroundRepeat = new BackgroundRepeat(Repeat.NoRepeat, Repeat.NoRepeat);
            return e;
        }

        /// <summary>
        /// Kesiti tuvaldeki yerine oturtur (dg, dy: tuvalin boyu, piksel): öğe resmin (x0..y1) dikdörtgeninde durur, arka planı
        /// tuvalle aynı ölçekte ve tam ters yönde kaydırılır (sahneyle piksel piksel üst üste). Dönme / ölçek noktası (px, py).
        /// </summary>
        static void ScKesitYerles(VisualElement e, float x0, float y0, float x1, float y1, float px, float py, float dg, float dy)
        {
            if (e == null) return;
            float sol = x0 * dg, ust = y0 * dy;
            e.style.left = sol;
            e.style.top = ust;
            e.style.width = (x1 - x0) * dg;
            e.style.height = (y1 - y0) * dy;
            e.style.backgroundSize = new BackgroundSize(dg, dy);
            e.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Left, -sol);
            e.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Top, -ust);
            e.style.transformOrigin = new TransformOrigin(px * dg - sol, py * dy - ust, 0f);
        }

        /// <summary>
        /// Günün dönemine göre sahnenin üstüne serilen ince renk (ana menü garajındaki dönemlerle aynı: AnaMenuIsik.SimdikiDonem).
        /// Bu köşeler kapalı (pencere yok), o yüzden ton çok hafif: sabah serin, ikindi sıcak, akşam mor-mavi, gece koyu mavi.
        /// Renk alfasıyla döner (öğle: saydam).
        /// </summary>
        static Color ScDonemTonu(AnaMenuIsik.Donem d)
        {
            switch (d)
            {
                case AnaMenuIsik.Donem.Sabah: return new Color(0.66f, 0.80f, 1f, 0.045f);
                case AnaMenuIsik.Donem.Ikindi: return new Color(1f, 0.74f, 0.42f, 0.04f);
                case AnaMenuIsik.Donem.Aksam: return new Color(0.34f, 0.32f, 0.70f, 0.075f);
                case AnaMenuIsik.Donem.Gece: return new Color(0.05f, 0.08f, 0.24f, 0.13f);
                default: return new Color(1f, 1f, 1f, 0f);
            }
        }

        /// <summary>
        /// 22.12 (kullanıcı: "sadece ana sahne değil, tüm sahnelerin ışıklarını olması gerektiği hale getir"): akşam / gece iç
        /// ışık katmanları. ScDonemTonu akşam ve gece bütün resmin üstüne TEK düz renk seriyordu: lambanın aydınlattığı yer de
        /// uzak köşe de aynı oranda soluyordu. Ana menü garajındaki yöntem (UiAnaMenuGaraj.cs > AmgIcIsikKur): önceden üretilmiş
        /// iki harita (&lt;sahne klasörü&gt;/ic_isik.png, ic_koyu.png; beyaz + alfa; Tools/sahne_isik_haritalari.py) düz renkle
        /// alfa karışımı olarak sahnenin üstüne konur (UI Toolkit'te çarpım / ekleme karışımı yok):
        ///  • koyu: ışık havuzunun DIŞINDA kalan her yer koyu maviye çekilir (akşam belirgin, gece çok daha koyu). Arayüzün
        ///    üstüne yazı yazdığı kâğıtlar (kayıt kartları, takvim, ayarlar defteri) haritada korunur: yazı okunur kalır;
        ///  • isik: lambanın ışık havuzu ve halesi; ÇOK hafif (kullanıcı: "ışık fazla sarı; ilk hâlindeki ışığın rengi gerçeğe
        ///    daha yakın"): havuz render'daki rengi ve parlaklığıyla kalır, renklendirilmez. İyileştirmenin özü koyu harita.
        /// sev*: yumuşatılmış güçler (dönem değişince 1,6 sn'de geçer; ilk karede hemen).
        /// </summary>
        class ScIcIsik
        {
            public VisualElement isik, koyu;
            public float isikSev, koyuSev;
            public bool ilk = true;
        }

        /// <summary>Koyu haritanın rengi (ana menü garajıyla aynı: AmgIcKoyuRenk) ve akşam / gece gücü.</summary>
        static readonly Color ScIcKoyuRenk = new Color(0.03f, 0.04f, 0.11f);
        const float ScIcKoyuAksam = 0.54f, ScIcKoyuGece = 0.86f;

        /// <summary>
        /// Haritaları yükler (onek: sahnenin Resources klasörü, sonu "/") ve iki katmanı günün tonunun (ton) hemen ÜSTÜNE,
        /// aynı kaba ekler (öteki ışık lekelerinin, tozun altında). sinif: tuvali kaplayan, resmi geren USS sınıfı.
        /// Koyu harita yoksa (orijinal render'ın klasörü, eski üretim) null: çağıran eski düz tonu kullanır.
        /// </summary>
        /// <summary>
        /// 23.12: ışık haritası katmanı (ic_isik) KAPALI. Harita render'ın aydınlık piksellerinden çıkıyor; katman her şeyin
        /// üstünde olduğu için şirket rengine boyanan / oynayan eşyaların (ana menüde mont, kapatılan dizüstü; burada renkli
        /// klips panolar, asılı aletler) üstünde render'daki eski hâlin izini bırakabiliyor (ana menüde görüldü: UiAnaMenuGaraj.cs
        /// > AmgIcSicakAcik). Havuz zaten renklendirilmiyor; iyileştirmenin özü koyu harita. Kod ve dosyalar duruyor.
        /// </summary>
        static readonly bool ScIcIsikHaritaAcik = false;

        static ScIcIsik ScIcIsikKur(VisualElement ton, string onek, string sinif, Color isikRenk)
        {
            if (ton == null || ton.parent == null) return null;
            var isik = ScIcIsikHaritaAcik ? Resources.Load<Texture2D>(onek + "ic_isik") : null;   // dil:yok
            var koyu = Resources.Load<Texture2D>(onek + "ic_koyu");   // dil:yok
            if (koyu == null) return null;
            var h = new ScIcIsik();
            h.koyu = U.Gecirgen(null, sinif);
            h.koyu.style.backgroundImage = new StyleBackground(koyu);
            h.koyu.style.unityBackgroundImageTintColor = ScIcKoyuRenk;
            h.koyu.style.opacity = 0f;
            int yer = ton.parent.IndexOf(ton) + 1;
            ton.parent.Insert(yer, h.koyu);
            if (isik != null)
            {
                h.isik = U.Gecirgen(null, sinif);
                h.isik.style.backgroundImage = new StyleBackground(isik);
                h.isik.style.unityBackgroundImageTintColor = isikRenk;
                h.isik.style.opacity = 0f;
                ton.parent.Insert(yer + 1, h.isik);
            }
            return h;
        }

        /// <summary>Dönem akşam ya da gece mi (iç ışık haritaları yalnız bu ikisinde; öteki dönemlerde düz ton sürer).</summary>
        static bool ScIcIsikDonemi(AnaMenuIsik.Donem d) => d == AnaMenuIsik.Donem.Aksam || d == AnaMenuIsik.Donem.Gece;

        /// <summary>
        /// Her adımda: katmanların gücü döneme göre (akşam / gece; ötekilerde 0). isikAksam / isikGece: ışık haritasının gücü
        /// (sahneye göre: lambanın rengi ne kadar doygunsa o kadar az). lamba (0–1): lambanın o anki parlaklığı (kırpışma, oda
        /// ışığının anahtarı): ışık haritası onunla söner; koyu harita oda (0–1) ile (oda ışığı kapalıyken sahnenin kendi karanlık
        /// örtüsü var: üstüne binmesin). h null olabilir.
        /// </summary>
        static void ScIcIsikYaz(ScIcIsik h, AnaMenuIsik.Donem d, float dt, float isikAksam, float isikGece, float lamba = 1f, float oda = 1f)
        {
            if (h == null) return;
            float hi = d == AnaMenuIsik.Donem.Gece ? isikGece : d == AnaMenuIsik.Donem.Aksam ? isikAksam : 0f;
            float hk = d == AnaMenuIsik.Donem.Gece ? ScIcKoyuGece : d == AnaMenuIsik.Donem.Aksam ? ScIcKoyuAksam : 0f;
            h.isikSev = h.ilk ? hi : Mathf.MoveTowards(h.isikSev, hi, dt / 1.6f);
            h.koyuSev = h.ilk ? hk : Mathf.MoveTowards(h.koyuSev, hk, dt / 1.6f);
            h.ilk = false;
            ScOpak(h.isik, h.isikSev * Mathf.Clamp01(lamba));
            ScOpak(h.koyu, h.koyuSev * Mathf.Clamp01(oda));
        }

        /// <summary>Sönerek salınan hareket (asılı nesne, kâğıt köşesi): t olayın başından beri (sn); süre dolunca 0.</summary>
        static float ScSalinim(float t, float genlik, float frekans, float sonum, float sure)
        {
            if (t <= 0f || t >= sure) return 0f;
            float kuyruk = 1f - Mathf.SmoothStep(sure * 0.75f, sure, t);   // sonunda sıçramadan durur
            return genlik * Mathf.Exp(-t / sonum) * Mathf.Sin(2f * Mathf.PI * frekans * t) * kuyruk;
        }
    }
}
