using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// HUD v2 "Neşeli tycoon" (u102, ilk görsel geçiş): açık krem paneller, şirket renginde kenar, ince koyu dış çizgi,
    /// yumuşak gölge (u192: hepsi inceldi, ölçüler HudV2.uss başındaki --v2-* değişkenlerinde), büyük yuvarlak beyaz düğmeler ve Blender'da çizilmiş 3B simgeler (Resources/UI/Ikonlar/Hud3D).
    ///  • Sağ altta durum paneli: kasa, günlük kâr, itibar yıldızları, çevrimiçi kurye, pazar payı; altında saat / hava / hız.
    ///    Değerler ve açıklamalar üst çubuğun göstergelerinden okunur (UiUstCubuk.cs hesaplamaya devam eder); hız düğmeleri
    ///    aynı elemanlardır, panelin alt şeridine taşınır.
    ///  • Sol altta menü tepsisi: sol çubuğun (dock) aynı düğmeleri, yan yana ve yuvarlak; üstünde harita araçları.
    ///  • Sol üstte şirket plaketi ve haftalık hedefler, sağ üstte olay kartları, üst ortada rehber kartı: aynı elemanlar,
    ///    açık temayla.
    /// Geri dönüş: Ayarlar > Oyun > "Arayüz görünümü" (bu bilgisayarda kalıcı). Kök elemana .hud-v2 sınıfı eklenir; kurallar
    /// Resources/UI/Arayuz/HudV2.uss'te. Koddan satır içi verilen renkler <see cref="HudV2"/>'ye bakar.
    /// UI Toolkit'te gölge olmadığı için panelin zemini dört katmanla çizilir (<see cref="V2Zemin"/>).
    /// Bu geçişte pencereler, kurye telefonu, bina kartı ve ortadaki kutular koyu temada kaldı.
    /// </summary>
    public partial class GameUI
    {
        // ------------------------------------------------------------------ ayar

        const string HudV2Key = "KuryeTycoon.HudV2";
        static string[] _HudV2Adlar_d; static int _HudV2Adlar_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] HudV2Adlar => Dil.Kur(ref _HudV2Adlar_d, ref _HudV2Adlar_s, () => new string[] { Dil.L("v2 Neşeli"), Dil.L("Klasik") });
        static string[] _IkonStiliAdlar_d; static int _IkonStiliAdlar_s;   // u312
        static string[] IkonStiliAdlar => Dil.Kur(ref _IkonStiliAdlar_d, ref _IkonStiliAdlar_s, () => new string[] { Dil.L("Çizim"), Dil.L("3B") });
        static int hudV2Cache = -1;

        /// <summary>Arayüz görünümü: v2 "Neşeli tycoon" (varsayılan) ya da klasik koyu görünüm. Bu bilgisayarda kalıcı.</summary>
        static bool HudV2
        {
            get
            {
                if (hudV2Cache < 0) hudV2Cache = PlayerPrefs.GetInt(HudV2Key, 1) != 0 ? 1 : 0;
                return hudV2Cache == 1;
            }
            set
            {
                hudV2Cache = value ? 1 : 0;
                PlayerPrefs.SetInt(HudV2Key, hudV2Cache);
                PlayerPrefs.Save();
            }
        }

        /// <summary>u142: U.SimgeAyarla bunu okur (v2'de pencerelerde de 3D simgeler).</summary>
        internal static bool HudV2Acik => HudV2;

        // ------------------------------------------------------------------ u270: karanlık mod (deneme dalı)

        const string KaranlikKey = "KuryeTycoon.KaranlikMod";
        static int karanlikCache = -1;

        /// <summary>
        /// u270: HUD v2'nin karanlık modu: paneller lacivert-kömür, yazı açık (Resources/UI/Arayuz/Karanlik.uss, üretici
        /// Tools/Arayuz/karanlik_uret.py). Ayarlar > Oyun > "Karanlık mod". Bu bilgisayarda kalıcı; deneme dalında varsayılan açık.
        /// Klasik görünüm zaten koyu; bu ayar yalnız v2'yi değiştirir.
        /// </summary>
        internal static bool KaranlikMod
        {
            get
            {
                if (karanlikCache < 0) karanlikCache = PlayerPrefs.GetInt(KaranlikKey, 1) != 0 ? 1 : 0;
                return karanlikCache == 1;
            }
            set
            {
                karanlikCache = value ? 1 : 0;
                PlayerPrefs.SetInt(KaranlikKey, karanlikCache);
                PlayerPrefs.Save();
            }
        }

        /// <summary>v2 açık ve karanlık: satır içi renkler koyu panele göre (U.Acik kapalı: klasik koyu palet).</summary>
        internal static bool V2Karanlik => HudV2 && KaranlikMod && !U.Toon;   // toon (main) açıkken toon'un kendi koyu paleti geçerli

        // ------------------------------------------------------------------ u273: ince üst çubuk düzeni (deneme dalı)

        const string UstCubukKey = "KuryeTycoon.UstCubukDuzen";
        static int ustCubukCache = -1;

        /// <summary>
        /// u273: HUD v2'nin "ince üst çubuk" düzeni: göstergeler ekranın üstünde tek satırda, menü tepsisi altta ortada, Dikkat
        /// kartı sağ altta, hedefler kartı küçük (Resources/UI/Arayuz/UstCubuk.uss). Ayarlar > Oyun; bu bilgisayarda kalıcı,
        /// deneme dalında varsayılan açık.
        /// </summary>
        internal static bool UstCubukDuzen
        {
            get
            {
                if (ustCubukCache < 0) ustCubukCache = PlayerPrefs.GetInt(UstCubukKey, 1) != 0 ? 1 : 0;
                return ustCubukCache == 1;
            }
            set
            {
                ustCubukCache = value ? 1 : 0;
                PlayerPrefs.SetInt(UstCubukKey, ustCubukCache);
                PlayerPrefs.Save();
            }
        }

        /// <summary>v2 ve üst çubuk düzeni açık.</summary>
        internal static bool Ucd => HudV2 && UstCubukDuzen;

        /// <summary>Üst çubuğun alt kenarı (ekran y): altındaki kutular buradan sonra başlar (UstCubuk.uss: 8 + 58 = 66; kutular 76'da).</summary>
        const float UcdAlt = 66f;

        bool hudV2Uygulanan, karanlikUygulanan, ucdUygulanan;
        float v2PencereAlt = 206f;
        /// <summary>v2: harita araçları satırının üst kenarı (ekran y); lejant bunun üstünde açılır.</summary>
        float v2AracUst = 600f;
        /// <summary>v2 (u116): sağdaki kartların (bina kartı, kurye telefonu) inebileceği en alt y: durum panelinin 10 px üstü.
        /// Kartlar buna göre kısalır, panel yerinde kalır.</summary>
        float v2SagKartAlt = 9999f;
        /// <summary>v2: telefon panelin üstüne sığmıyor (çok alçak ekran); yalnız o zaman panel sola kayar.</summary>
        bool v2TelSigmaz;
        float v2DurumSag = 14f;
        const float V2TelEnAz = 400f;

        /// <summary>Pencerenin altında bırakılan boşluk: klasikte harita araçları (56), v2'de menü tepsisi ve harita araçları.</summary>
        float PencereAlt => HudV2 ? v2PencereAlt : 56f;

        // ------------------------------------------------------------------ renkler (HudV2.uss ile aynı)

        // Yazı renkleri: toon açıkken lacivert panel üstünde okunur açık tonlar (U paleti; UiOyunToon.cs, main); toon kapalı ve
        // karanlık modda (u270, deneme dalı) açık karşılıklar (Karanlik.uss ile aynı); ikisi de kapalıyken "Asil" sabitleri.
        static readonly Color V2MurekkepAsil = new Color32(42, 36, 69, 255);
        static readonly Color V2SolukAsil = new Color32(92, 86, 119, 255);
        static readonly Color V2YesilAsil = new Color32(19, 107, 49, 255);
        static readonly Color V2KirmiziYaziAsil = new Color32(181, 36, 28, 255);
        static readonly Color V2MurekkepAcik = new Color32(236, 238, 246, 255);
        static Color V2Murekkep => U.Toon ? U.YaziRengi : V2Karanlik ? V2MurekkepAcik : V2MurekkepAsil;
        static Color V2Soluk => U.Toon ? U.Soluk : V2Karanlik ? (Color)new Color32(162, 168, 194, 255) : V2SolukAsil;
        static Color V2Yesil => U.Toon ? U.Iyi : V2Karanlik ? (Color)new Color32(104, 220, 136, 255) : V2YesilAsil;
        static readonly Color V2Kirmizi = new Color32(242, 73, 63, 255);
        static Color V2KirmiziYazi => U.Toon ? U.Kotu : V2Karanlik ? (Color)new Color32(255, 128, 114, 255) : V2KirmiziYaziAsil;
        static readonly Color V2CubukYesil = new Color32(60, 203, 90, 255);

        /// <summary>HUD kutularındaki yazı rengi: v2'de koyu mürekkep (açık panel), klasikte açık krem.</summary>
        static Color HudYazi => HudV2 ? V2Murekkep : U.YaziRengi;
        static Color HudSoluk => HudV2 ? V2Soluk : U.Soluk;

        /// <summary>Kartın kenar rengi: olayın rengi, saydamlıksız.</summary>
        static Color V2Kenar(Color c) => new Color(c.r, c.g, c.b, 1f);

        /// <summary>Açık panel üstünde okunur koyu ton (bildirim başlığı).</summary>
        static Color V2Koyu(Color c)
        {
            if (U.Toon) { var t = U.Okunur(Color.Lerp(c, Color.white, 0.25f)); t.a = 1f; return t; }   // toon: lacivert panelde açık ton
            var r = Color.Lerp(c, V2MurekkepAsil, 0.55f);
            r.a = 1f;
            return r;
        }

        // ------------------------------------------------------------------ 3B simgeler

        /// <summary>Arayüz ikonu (256 px, saydam zemin): u312'den beri seçili ikon stilinden (U.ArayuzIkonu: Kontur ya da Hud3D). Yoksa null.</summary>
        static Texture2D V2Doku(string ad) => U.ArayuzIkonu(ad);

        /// <summary>u312: Ayarlar > Oyun > İkon stili değişince açık arayüzdeki ikonları yenisiyle değiştirir.</summary>
        void IkonlariYenile() => U.IkonlariDegistir(uiDoc != null ? uiDoc.rootVisualElement : null,
                                                     kurulumDoc != null ? kurulumDoc.rootVisualElement : null);

        static void V2Resim(VisualElement e, string ad)
        {
            // u313: ekrandaki boyuna uygun sürüm (U.IkonSec); yerleşim değişince yeniden seçilir (U.IkonBoyunuIzle)
            var t = string.IsNullOrEmpty(ad) ? null : U.IkonSec(e, ad);
            if (e.userData is string eski && eski == ad && e.style.backgroundImage.value.texture == t) return;
            e.userData = ad;
            e.style.backgroundImage = t != null ? new StyleBackground(t) : new StyleBackground(StyleKeyword.None);
#if UNITY_2022_2_OR_NEWER
            e.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
#endif
            if (t != null) U.IkonBoyunuIzle(e);
        }

        static VisualElement V2Simge(VisualElement ust, string ad, params string[] siniflar)
        {
            var e = U.Gecirgen(ust, siniflar);
            e.AddToClassList("v2-3d");
            V2Resim(e, ad);
            return e;
        }

        static string V2MenuSimgesi(Tab ilkSekme)
        {
            switch (ilkSekme)
            {
                case Tab.Siparisler: return "siparisler";
                case Tab.Hedefler: return "hedefler";
                case Tab.Kuryeler: return "ekip";
                case Tab.Dukkanlar: return "isletme";
                case Tab.Finans: return "sirket";
                default: return "ayarlar";
            }
        }

        static string V2DurumSimgesi(DurumOge o)
        {
            if (o.anahtar == "kredi") return "kasa";
            if (o.anahtar == "boost") return o.baslik != null && o.baslik.StartsWith("Hava") ? "hava" : "boost";
            // u322: olay kartlarının çoğu aynı zili gösteriyordu (fiyat savaşı, rakip tehdidi, bekleyen sipariş, yeni bölge...):
            // kartın neyle ilgili olduğu ikondan okunsun
            string a = o.anahtar ?? "";
            switch (o.simge)
            {
                case Icons.Kind.Wallet: return "fatura";
                case Icons.Kind.Bolt: return "boost";
                case Icons.Kind.Calendar: return "takvim";
                case Icons.Kind.Moon: return "ay";
                case Icons.Kind.Couriers: return "kurye";
                case Icons.Kind.Shops: return "isletme";
                case Icons.Kind.Coins: return "kar";
                case Icons.Kind.Orders: return "siparisler";
                case Icons.Kind.Flag: return a == "bolge" || a == "satilik" ? "ag_bayrak" : "pazar";   // bölge işi: bayrak; rakip hamlesi: pazar payı
                case Icons.Kind.Warning:
                    if (a == "vergi") return "fatura";
                    if (a == "yogun") return "kurye";
                    if (a == "cokme" || a.StartsWith("kriz", System.StringComparison.Ordinal)) return "bil_uyari";
                    return "dikkat";
                default: return "dikkat";
            }
        }

        // ------------------------------------------------------------------ zemin katmanları

        // u192 (ince kenar): katman kalınlıkları. HudV2.uss başındaki --v2-cizgi / --v2-kenar / --v2-golge ile AYNI olmalı
        // (USS katmanların yerini, kod köşe yarıçaplarını ve harita araçlarının ortalamasını bunlardan hesaplar).
        /// <summary>Dış çizgi (eski 3 px).</summary>
        const float V2CizgiPx = 1f;
        /// <summary>Renkli kenar (eski 4 px).</summary>
        const float V2KenarPx = 2f;
        /// <summary>Gölgenin panelin altından taşması (eski 6 px; görünen gölge eski 9 px).</summary>
        const float V2GolgePx = 3f;
        /// <summary>Köşe yarıçapları (dış çizginin köşesi; içteki katmanlar kalınlık kadar küçük). Büyük paneller: pencere,
        /// menü tepsisi, durum paneli, rehber kartı (eski 24–38).</summary>
        internal const float V2YayPanel = 16f;
        /// <summary>Kartlar: haftalık hedefler, Dikkat kartı, olay kartları, bildirimler (eski 20–24).</summary>
        internal const float V2YayKart = 12f;
        /// <summary>Şirket plaketi: hap biçiminde kalır (yükseklik 50 → yarısı; eski 30).</summary>
        const float V2YayPlaket = 24f;

        struct V2Katman
        {
            public VisualElement golge, beyaz, kenar, yuz;
        }

        /// <summary>
        /// Var olan bir kutuya v2 zeminini ekler: en alta dört katman (yumuşak gölge, ince dış çizgi, renkli kenar, krem yüz).
        /// Katmanlar klasik görünümde gizlidir; v2'de kutunun kendi zemini ve çerçevesi HudV2.uss'te sıfırlanır.
        /// Kenarın rengi: <see cref="V2SirketKenari"/> ile şirket rengi, ya da çağıran satır içi verir (olay kartları).
        /// </summary>
        static V2Katman V2Zemin(VisualElement e, float r)
        {
            var k = new V2Katman();
            k.golge = V2Kat(e, 0, "v2z-golge", r);
            k.beyaz = V2Kat(e, 1, "v2z-beyaz", r);
            k.kenar = V2Kat(e, 2, "v2z-kenar", r - V2CizgiPx);
            k.yuz = V2Kat(e, 3, "v2z-yuz", r - V2CizgiPx - V2KenarPx);
            return k;
        }

        static VisualElement V2Kat(VisualElement ust, int sira, string sinif, float r)
        {
            var e = new VisualElement { pickingMode = PickingMode.Ignore };
            e.AddToClassList("v2z");
            e.AddToClassList(sinif);
            r = Mathf.Max(0f, r);
            e.style.borderTopLeftRadius = r; e.style.borderTopRightRadius = r;
            e.style.borderBottomLeftRadius = r; e.style.borderBottomRightRadius = r;
            ust.Insert(Mathf.Min(sira, ust.childCount), e);
            return e;
        }

        readonly List<VisualElement> v2SirketKenarlari = new List<VisualElement>();

        /// <summary>Bu katmanın zemini şirket rengini izler (8 Hz'de yenilenir).</summary>
        void V2SirketKenari(VisualElement kenar) => v2SirketKenarlari.Add(kenar);

        /// <summary>Seçili menü düğmesinin kenarı (sarı).</summary>
        static readonly Color V2AktifKenar = new Color32(255, 195, 31, 255);

        static void V2Cerceve(VisualElement e, Color c)
        {
            if (e.style.borderTopColor == c) return;
            e.style.borderTopColor = e.style.borderBottomColor = e.style.borderLeftColor = e.style.borderRightColor = c;
        }

        /// <summary>Menü düğmesinin v2 hali: gölgeli beyaz disk ve tam ortasında 3B simge (klasikte gizli).
        /// Diskin içinde ayrıca "zemin" yok; simge düz beyaz diskin ortasında durur.</summary>
        void V2DockDiski(DockOge o)
        {
            var sar = U.Gecirgen(o.kok, "dock-disk-sar", "v2-yalniz");
            U.Gecirgen(sar, "dock-disk-golge");
            o.disk = U.Gecirgen(sar, "dock-disk");
            o.disk3d = V2Simge(sar, V2MenuSimgesi(MenuGroups[o.g].tabs[0]), "dock-3d");
        }

        // ------------------------------------------------------------------ kurulum

        VisualElement v2Durum, v2PazarCip, v2Mesaj, v2MesajDisk, v2HizYeri, v2KarSimge, v2TakvimSimge, v2HavaSimge;
        Label v2TakvimGun, v2ItibarOk;
        PazarPastasi v2Pasta;
        readonly List<PazarPastasi.Dilim> v2PastaDilim = new List<PazarPastasi.Dilim>();

        /// <summary>Yalnız deneme (editör menüsü Kurye Tycoon > Deneme: HUD): kâr simgesinin işaretini (+1 / −1) ve pastanın
        /// payını (0..1) zorlar; 0 ve −1 = gerçek değer. Kayda girmez, oyunun hesabını değiştirmez.</summary>
        public static int DenemeKarIsareti;
        public static float DenemePazarPayi = -1f;
        /// <summary>Yalnız deneme: itibar okunu zorlar (+1 ▲, −1 ▼; 0 = gerçek).</summary>
        public static int DenemeItibarOk;
        Label v2Kasa, v2KasaAlt, v2Kar, v2KarAlt, v2Itibar, v2Kurye, v2KuryeAlt, v2Pazar, v2PazarAlt, v2Saat, v2Tarih, v2Hava, v2Seri, v2MesajRozet;
        readonly VisualElement[] v2Yildizlar = new VisualElement[5];
        static float V2Yildiz => Ucd ? 13f : 18f;   // u273: üst çubukta yıldızlar küçük (UstCubuk.uss)

        void UiHudV2Kur()
        {
            // Şirket plaketi: üst çubuğun logo + ad kapsülü, şirket rengi zeminle
            V2SirketKenari(V2Zemin(ustMarka, V2YayPlaket).kenar);
            // u113: plaketteki pati kalktı; beyaz diskte şirketin baş harfi (şirket renginde, UiUstCubuk)

            // Dikkat kartının başlığında 3B zil
            var olayBas = olayBaslikSimge.parent;
            var zil = V2Simge(null, "dikkat", "olay-3d", "v2-yalniz");
            olayBas.Insert(0, zil);
            olayBaslikSimge.AddToClassList("v2-gizli");

            // Pencere kabuğu: krem zemin, şirket rengi kenar (başlık şeridi ve 3B simge UiPencere.cs'te)
            V2SirketKenari(V2Zemin(pencereKok, V2YayPanel).kenar);

            // Menü tepsisi
            V2SirketKenari(V2Zemin(dockKok, V2YayPanel).kenar);

            // ---- durum paneli
            v2Durum = U.El(katHud, "v2-durum");
            V2SirketKenari(V2Zemin(v2Durum, V2YayPanel).kenar);

            var ust = U.Gecirgen(v2Durum, "v2d-ust");
            var kasa = U.El(ust, "v2d-kasa");
            Ipucu(kasa, gKasa.ipucu);
            U.Kalin(kasa, Dil.L("KASA"), "v2d-etiket");
            v2Kasa = U.Kalin(kasa, "", "v2d-kasa-deger");
            v2KasaAlt = U.Kalin(kasa, "", "v2d-altyazi");
            U.Gecirgen(ust, "bosluk");
            U.Gecirgen(ust, "v2d-ayrac");
            var kar = U.Tikla(U.El(ust, "v2d-kar"), () => SekmeyeGit(Tab.Gelistirmeler));
            Ipucu(kar, gKar.ipucu);
            v2KarSimge = V2Simge(kar, "kar", "v2d-kar-3d");       // kâr eksiyse "kar_eksi" (kırmızı aşağı ok)
            var karYazi = U.Gecirgen(kar, "kolon");
            v2Kar = U.Kalin(karYazi, "", "v2d-kar-deger");
            v2KarAlt = U.Kalin(karYazi, "", "v2d-altyazi");

            var orta = U.Gecirgen(v2Durum, "v2d-orta");
            // İtibar (u111): üstte yıldızlar, altında aynı sol kenarda "3,5 ▼ itibar" (değer sabit genişlikte, ok küçük
            // ve ayrı eleman); değer değişince hiçbir şey kaymaz
            var itibar = U.El(orta, "v2d-cip", "v2d-itibar-cip");
            Ipucu(itibar, gItibar.ipucu);
            var itibarSol = U.Gecirgen(itibar, "kolon");
            var yildizlar = U.Gecirgen(itibarSol, "v2d-yildizlar");
            for (int i = 0; i < v2Yildizlar.Length; i++)
            {
                var bos = V2Simge(yildizlar, "itibar_bos", "v2d-yildiz");
                v2Yildizlar[i] = U.Gecirgen(bos, "v2d-yildiz-kirp");
                V2Simge(v2Yildizlar[i], "itibar", "v2d-yildiz-dolu");
            }
            var itibarAlt = U.Gecirgen(itibarSol, "v2d-itibar-satir");
            v2Itibar = U.Kalin(itibarAlt, "", "v2d-itibar-deger");
            v2ItibarOk = U.Kalin(itibarAlt, "", "v2d-itibar-ok");
            U.Kalin(itibarAlt, Dil.L("itibar"), "v2d-altyazi", "v2d-itibar-etiket");

            var kurye = U.El(orta, "v2d-cip");
            Ipucu(kurye, gKurye.ipucu);
            V2Simge(kurye, "kurye", "v2d-cip-3d");
            var kuryeYazi = U.Gecirgen(kurye, "kolon");
            v2Kurye = U.Kalin(kuryeYazi, "", "v2d-cip-deger");
            v2KuryeAlt = U.Kalin(kuryeYazi, "", "v2d-altyazi");

            v2PazarCip = U.Tikla(U.El(orta, "v2d-cip", "son", "tiklanir"), () => SekmeyeGit(Tab.Dukkanlar));
            Ipucu(v2PazarCip, gPazar.ipucu);
            // Pazar payı: sabit simge yerine payla gerçekten büyüyüp küçülen pasta (PazarPastasi, Painter2D)
            v2Pasta = new PazarPastasi();
            v2Pasta.AddToClassList("v2d-cip-3d");
            v2Pasta.AddToClassList("v2d-pasta");
            v2PazarCip.Add(v2Pasta);
            var pazarYazi = U.Gecirgen(v2PazarCip, "kolon");
            v2Pazar = U.Kalin(pazarYazi, "", "v2d-cip-deger");
            v2PazarAlt = U.Kalin(pazarYazi, "", "v2d-altyazi");

            var alt = U.Gecirgen(v2Durum, "v2d-alt");
            var zaman = U.El(alt, "v2d-zaman");
            Ipucu(zaman, gZaman.ipucu);
            // Takvim: numarasız sayfa; ayın günü üstüne yazıyla konur (her gün değişir)
            v2TakvimSimge = V2Simge(zaman, "takvim_sayfa", "v2d-zaman-3d");
            v2TakvimGun = U.Kalin(v2TakvimSimge, "", "v2d-takvim-gun");
            var zamanYazi = U.Gecirgen(zaman, "kolon", "v2d-zaman-yazi");   // u140: sabit en (saat değişince ayraç kaymasın)
            v2Saat = U.Kalin(zamanYazi, "", "v2d-saat");
            v2Tarih = U.Kalin(zamanYazi, "", "v2d-altyazi");
            U.Gecirgen(zaman, "v2d-ayrac-ince");
            v2HavaSimge = V2Simge(zaman, "hava_gunesli", "v2d-hava-3d");   // hava değişince türüne göre (V2HavaSimgesi)
            v2Hava = U.Kalin(zaman, "", "v2d-hava");
            U.Gecirgen(alt, "bosluk");
            v2HizYeri = U.Gecirgen(alt, "v2d-hiz-yeri");

            V2Simge(v2Durum, "kasa", "v2d-kasa-3d");
            v2Seri = U.Kalin(v2Durum, "", "v2d-seri");
            Ipucu(v2Seri, gSeri.ipucu);

            // ---- mesaj düğmesi (durum panelinin üstünde, Dikkat kartının solunda)
            v2Mesaj = U.Tikla(U.El(katHud, "v2-mesaj"), () => OpenTab(Tab.Mesajlar));
            U.Gecirgen(v2Mesaj, "v2-mesaj-golge");
            v2MesajDisk = U.Gecirgen(v2Mesaj, "v2-mesaj-disk");
            V2Simge(v2Mesaj, "mesaj", "v2-mesaj-3d");
            v2MesajRozet = U.Kalin(v2Mesaj, "", "v2-rozet");
            Ipucu(v2Mesaj, Dil.L("Müşteri yorumları ve kurye mesajları"));
            U.Goster(v2Durum, false);
            U.Goster(v2Mesaj, false);
        }

        /// <summary>Görünüm değişince (ve kurulumda): kök sınıfı, taşınan elemanlar ve koddan verilen yerler.</summary>
        /// <param name="zorla">Görünüm değişmese de satır içi renkli parçaları baştan kur (toon stili açıldı / kapandı: UiOyunToon.cs).</param>
        void HudV2Uygula(bool zorla = false)
        {
            bool v2 = HudV2;
            bool kr = V2Karanlik;            // u270 (toon açıkken uygulanmaz: V2Karanlik)
            bool ucd = v2 && UstCubukDuzen;   // u273
            bool degisti = uiHazir && (zorla || hudV2Uygulanan != v2 || karanlikUygulanan != kr || ucdUygulanan != ucd);
            hudV2Uygulanan = v2;
            karanlikUygulanan = kr;
            ucdUygulanan = ucd;
            U.Acik = v2 && !U.Toon && !kr;   // toon: lacivert zemin, palet U.Toon'dan; karanlıkta satır içi renkler klasik koyu paletten
            // .hud-v2 sınıfı kök yerine katmanlara verilir: telefon katmanı (katTel) dışarıda kalır, telefon hep klasik koyu
            uiKok.EnableInClassList("hud-v2", false);
            katHud.EnableInClassList("hud-v2", v2);
            katPencere.EnableInClassList("hud-v2", v2);
            katUst.EnableInClassList("hud-v2", v2);
            katIpucu.EnableInClassList("hud-v2", v2);
            foreach (var k in new[] { katHud, katPencere, katUst, katIpucu })
            {
                k.EnableInClassList("karanlik", kr);   // u270
                k.EnableInClassList("ucd", ucd);       // u273
            }
            if (!ucd)
            {
                // üst çubuk düzeninden dönülünce koddan verilen yerler bırakılır (USS'teki eski yerler geri gelir)
                v2Durum.style.left = StyleKeyword.Null;
                dockKok.style.left = StyleKeyword.Null;
            }
            // Kapat düğmeleri: v2'de kırmızı yuvarlak düğmede beyaz çarpı
            U.SimgeAyarla(pencereKapatSimge, Icons.Kind.Close, v2 ? Color.white : U.Soluk);
            U.SimgeAyarla(binaKapatSimge, Icons.Kind.Close, v2 ? Color.white : U.Soluk);
            if (degisti)
            {
                // Görünüm oyun içinde değişti: satır içi renkleri kurulurken verilen parçalar yeni paletle baştan kurulur / yenilenir
                UiSekmeleriKur();
                AgacSifirla();
                telKirli = true; binaKirli = true; bkKirli = true;
                sekmeSeritGrubu = -1;
                v2KenarZamani = 0f;
                V2KenarlariBirak();
            }
            // v2'de üst çubuk yok (yalnız plaket): harita en üste kadar tıklanır
            ustKok.pickingMode = v2 ? PickingMode.Ignore : PickingMode.Position;
            uiHaritaBosluk.style.left = DockW;
            uiHaritaBosluk.style.backgroundColor = U.SeritRengi;   // kurulurken okunan palet renkleri: görünüm değişince yeniden
            uiHaritaBosluk.style.borderRightColor = U.Cerceve;
            // Klasikte sol çubuk en altta (şerit ve logo üstünde); v2'de tepsi pencerenin arkasındaki şeridin üstünde durmalı
            if (v2) dockKok.PlaceInFront(uiHaritaBosluk); else dockKok.SendToBack();
            aracKok.style.left = v2 ? 20f : DockW + 10f;
            if (!v2) aracKok.style.maxWidth = StyleKeyword.Null;
            hedefKok.style.left = v2 ? 14f : DockW + 10f;   // v2: plaket, tepsi ve harita araçlarıyla aynı 14 px sol kenar
            (v2 ? v2HizYeri : ustKok).Add(ustHiz);   // hız düğmeleri: üst çubuk <-> durum panelinin alt şeridi
            U.Goster(v2Durum, v2);
            if (!v2)
            {
                U.Goster(v2Mesaj, false);
                aracKok.style.bottom = StyleKeyword.Null;
                olayKok.style.right = StyleKeyword.Null;
                olayKok.style.visibility = StyleKeyword.Null;
                olayKok.style.bottom = StyleKeyword.Null;
                pencereKok.style.bottom = StyleKeyword.Null;
                rehberKart.style.top = StyleKeyword.Null;
            }
            rehberGosterilen = -1;   // rehber düğmesinin satır içi renkleri görünüme göre yeniden verilsin
            mapLeft01 = -1f;         // harita görüş alanı yeni sol kenara hemen otursun
        }

        // ------------------------------------------------------------------ yenileme

        static float V2Olcu(float v, float yedek) => float.IsNaN(v) || v < 1f ? yedek : v;

        /// <summary>Sağ alttaki yığının (Dikkat kartı, yoksa durum paneli) üst kenarı: olay kartları sütunu buraya kadar iner.</summary>
        float V2SagAltUst(float sh)
        {
            if (olayKok != null && U.Gorunur(olayKok) && olayKok.worldBound.height > 1f) return olayKok.worldBound.y;
            if (Ucd) return sh - 12f;   // u273: durum paneli üstte (çubuk); sağ alt boş
            if (v2Durum != null && v2Durum.worldBound.height > 1f) return v2Durum.worldBound.y;
            return sh - 220f;
        }

        void UiHudV2Yenile(bool agir)
        {
            if (!HudV2 || v2Durum == null) return;
            float sw = UiEkranGenisligi, sh = UiEkranYuksekligi;

            // ---- yerler (her karede: kurye telefonu kayarak açılır)
            float dockH = V2Olcu(dockKok.layout.height, 126f), dockW = V2Olcu(dockKok.layout.width, 560f);
            // Pencereler menü tepsisinin üstünde biter (harita araçları u115'ten beri altta, ortada)
            v2PencereAlt = 12f + dockH + 8f;
            pencereKok.style.bottom = v2PencereAlt;

            if (Ucd) UcdYerlesim(sw, sh, dockH, dockW);   // u273: ince üst çubuk düzeni
            else
            {
            // Sağda kurye telefonu / bina kartı açıksa panel soluna kayar (sığıyorsa)
            float panelW = V2Olcu(v2Durum.layout.width, 596f), panelH = V2Olcu(v2Durum.layout.height, 190f);
            float sagKart = SagKartGenisligi;
            // u116: bina kartı ve telefon panelin üstünde biter (yükseklikleri v2SagKartAlt ile sınırlı); panel yerinde kalır.
            // Yalnız telefon panelin üstüne sığmıyorsa (çok alçak ekran) panel yumuşakça sola kayar.
            v2SagKartAlt = sh - 12f - panelH - 10f;
            v2TelSigmaz = popupCourier != null && v2SagKartAlt - (TopBar + 14f) < V2TelEnAz;
            float hedefSag = v2TelSigmaz && sw - sagKart - panelW > 14f + dockW + 8f ? sagKart : 14f;
            v2DurumSag = Mathf.MoveTowards(v2DurumSag, hedefSag, Time.unscaledDeltaTime * 2400f);
            float sag = v2DurumSag;
            v2Durum.style.right = sag;

            // Harita araçları (u115): ekranın altında, menü tepsisi ile durum paneli arasındaki boşluğun tam ortasında,
            // tepsiyle dikeyde ortalı. Boşluk darsa iki satıra sarar (asla tepsiye ya da panele binmez).
            // Ortalama tepsinin görünen gövdesine göre: altından taşan gölge (V2GolgePx) sayılmaz.
            {
                float bosSol = 14f + dockW + 12f, bosSag = sw - sag - panelW - 12f;
                // u140: tam piksele yuvarlanır ve yarım pikselden küçük değişim uygulanmaz: yazıların ölçüsü konuma göre kesirli
                // değişiyordu, konum her karede biraz kayıp düğmeler titriyordu
                float bosW = Mathf.Round(Mathf.Max(120f, bosSag - bosSol));
                if (!(Mathf.Abs(aracKok.resolvedStyle.maxWidth.value - bosW) <= 0.5f)) aracKok.style.maxWidth = bosW;
                float aw = Mathf.Ceil(Mathf.Min(V2Olcu(aracKok.layout.width, 520f), bosW));
                float ah = Mathf.Ceil(V2Olcu(aracKok.layout.height, 46f));
                float aracSol = Mathf.Round(bosSol + Mathf.Max(0f, (bosW - aw) / 2f));
                float aracAlt = Mathf.Round(12f + V2GolgePx + Mathf.Max(0f, (dockH - V2GolgePx - ah) / 2f));
                // NaN (henüz yerleşmemiş) de yazılır
                if (!(Mathf.Abs(aracKok.resolvedStyle.left - aracSol) <= 1.5f)) aracKok.style.left = aracSol;
                if (!(Mathf.Abs(aracKok.resolvedStyle.bottom - aracAlt) <= 1.5f)) aracKok.style.bottom = aracAlt;
                v2AracUst = sh - (12f + V2GolgePx + Mathf.Max(0f, (dockH - V2GolgePx - ah) / 2f) + ah);
            }
            // Harita katmanı menüsü satırın tamamının üstünde açılır (satır sarınca ilk satırın üstüne binmesin) ve
            // durum paneline taşmaz
            if (heatMenuOpen && katmanMenu != null && katmanMenu.parent != null && aracKok.worldBound.height > 1f)
            {
                var g3 = katmanMenu.parent.worldBound;
                float alt = g3.yMax - aracKok.worldBound.y + 8f;
                if (Mathf.Abs(katmanMenu.resolvedStyle.bottom - alt) > 0.5f) katmanMenu.style.bottom = alt;
                float mw = V2Olcu(katmanMenu.layout.width, 236f);
                float sol = Mathf.Min(0f, (sw - sag - panelW - 12f) - (g3.x + mw));
                if (Mathf.Abs(katmanMenu.resolvedStyle.left - sol) > 0.5f) katmanMenu.style.left = sol;
            }
            float ustAlt = 12f + panelH + 10f;
            olayKok.style.right = sag;
            olayKok.style.bottom = ustAlt;
            // Sağda kart açıkken (panel kaymıyorsa) Dikkat kartı onunla aynı sütunda çakışır: kart kapanana dek gizli
            bool olayGizli = sagKart > 0f && sag < 15f;
            var gv = olayGizli ? Visibility.Hidden : Visibility.Visible;
            if (olayKok.style.visibility != gv) olayKok.style.visibility = gv;
            bool olayGor = U.Gorunur(olayKok) && !olayGizli;
            bool mesajGor = TabOpen(Tab.Mesajlar);
            U.Goster(v2Mesaj, mesajGor);
            if (mesajGor)
            {
                // u121: sağ kenarı durum panelinin sağ kenarıyla hizalı (Dikkat kartı varsa onun solunda); ekran içinde
                v2Mesaj.style.right = Mathf.Max(14f, sag + (olayGor ? V2Olcu(olayKok.layout.width, 400f) + 10f : 0f));
                v2Mesaj.style.bottom = ustAlt;
            }
            }

            bool mesajAcik = TabOpen(Tab.Mesajlar);
            if (!agir) return;
            var prim = CompanyProfile.Primary;
            foreach (var k in v2SirketKenarlari) U.Zemin(k, prim);
            V2KenarliKutular(prim);
            V2Cerceve(v2MesajDisk, prim);
            int okunmamis = mesajAcik ? BadgeOf(Tab.Mesajlar) : 0;
            U.Goster(v2MesajRozet, okunmamis > 0);
            if (okunmamis > 0) U.Metin(v2MesajRozet, okunmamis > 99 ? "99+" : okunmamis.ToString());

            // ---- değerler: üst çubuğun göstergelerinden (UiUstYenile az önce yazdı)
            var eco = EconomyManager.I;
            if (eco == null) return;
            // u175: kasa tutarı, boyu ve rengi her karede UiEfektler.ParaGuncelle'de (sayaç gibi akar, harcamada kırmızı yanar)
            U.Metin(v2KasaAlt, gKasa.alt.text);
            U.Renk(v2KasaAlt, eco.FreeCash < 0 ? V2KirmiziYazi : V2Soluk);
            U.Metin(v2Kar, gKar.deger.text);
            V2YaziBoyu(v2Kar, gKar.deger.text, 26f, 9);
            U.Metin(v2KarAlt, gKar.alt.text);
            long karOrt = Buyume.OrtalamaNet(7);
            bool karEksi = DenemeKarIsareti != 0 ? DenemeKarIsareti < 0 : karOrt < 0;
            U.Renk(v2Kar, karEksi ? V2KirmiziYazi : V2Yesil);
            V2Resim(v2KarSimge, karEksi ? "kar_eksi" : "kar");

            float itibar = CompanyProfile.Reputation;
            float itibarFark = DenemeItibarOk != 0 ? DenemeItibarOk * 0.1f : ItibarFarki();
            U.Metin(v2Itibar, itibar.ToString("0.0"));
            U.Metin(v2ItibarOk, itibarFark > 0.01f ? "▲" : itibarFark < -0.01f ? "▼" : "");
            U.Goster(v2ItibarOk, itibarFark > 0.01f || itibarFark < -0.01f);
            U.Renk(v2Itibar, itibarFark < -0.01f ? V2KirmiziYazi : V2Murekkep);
            U.Renk(v2ItibarOk, itibarFark < -0.01f ? V2KirmiziYazi : V2Yesil);
            for (int i = 0; i < v2Yildizlar.Length; i++)
            {
                // Yarım yıldıza yuvarlanır (3,5 → üç dolu, bir yarım)
                float dolu = Mathf.Clamp01(Mathf.Round((itibar - i) * 2f) / 2f) * V2Yildiz;
                if (v2Yildizlar[i].style.width != dolu) v2Yildizlar[i].style.width = dolu;
            }

            U.Metin(v2Kurye, gKurye.deger.text);
            string kuryeAlt = gKurye.alt.text;
            // "çevrimiçi · hesaplar dolu" kutuya sığmıyordu: kısaltılır (ayrıntı ipucunda)
            U.Metin(v2KuryeAlt, kuryeAlt == Dil.L("çevrimiçi") ? Dil.L("çevrimiçi kurye") : kuryeAlt.Contains(Dil.L("hesaplar dolu")) ? Dil.L("hesaplar dolu") : kuryeAlt);
            var up = UpgradeManager.I;
            U.Renk(v2KuryeAlt, up != null && up.CourierCapFull ? V2KirmiziYazi : V2Soluk);

            bool pazarVar = RivalCompany.I != null;
            U.Goster(v2PazarCip, pazarVar);
            if (pazarVar)
            {
                U.Metin(v2Pazar, gPazar.deger.text);
                U.Metin(v2PazarAlt, gPazar.alt.text);
                V2PastaYenile(prim);
            }

            U.Metin(v2Saat, gZaman.deger.text);
            string zamanAlt = gZaman.alt.text ?? "";
            int ayr = zamanAlt.IndexOf(" · ");
            U.Metin(v2Tarih, ayr >= 0 ? zamanAlt.Substring(0, ayr) : zamanAlt);
            U.Metin(v2Hava, ayr >= 0 ? zamanAlt.Substring(ayr + 3) : "");
            var saat = GameClock.I;
            if (saat != null) U.Metin(v2TakvimGun, saat.DayOfMonth.ToString());
            var hava = WeatherSystem.I;
            if (hava != null) V2Resim(v2HavaSimge, V2HavaSimgesi(hava.Current));

            bool seriVar = U.Gorunur(gSeri.kok);
            U.Goster(v2Seri, seriVar);
            if (seriVar) U.Metin(v2Seri, Dil.L("Seri ") + gSeri.deger.text);
        }

        /// <summary>Yazı belli uzunluğu geçince küçülür (satır içi; kısa yazıda USS boyuna döner). Yer sabit kalır.</summary>
        static void V2YaziBoyu(Label l, string metin, float tam, int sigan)
        {
            int n = metin != null ? metin.Length : 0;
            float boy = n <= sigan ? tam : Mathf.Max(tam * 0.62f, tam * sigan / n);
            if (n <= sigan) { if (l.style.fontSize.keyword != StyleKeyword.Null) l.style.fontSize = StyleKeyword.Null; }
            else if (l.style.fontSize != boy) l.style.fontSize = boy;
        }

        /// <summary>Hava türünün 3B simgesi (Resources/UI/Ikonlar/Hud3D/ic_hava_*.png).</summary>
        static string V2HavaSimgesi(WeatherKind k)
        {
            switch (k)
            {
                case WeatherKind.Sicak: return "hava_sicak";
                case WeatherKind.Bulutlu: return "hava_bulutlu";
                case WeatherKind.Yagmurlu: return "hava_yagmurlu";
                case WeatherKind.Soguk: return "hava_soguk";
                case WeatherKind.Karli: return "hava_karli";
                case WeatherKind.Firtina: return "hava_firtina";
                default: return "hava_gunesli";
            }
        }

        /// <summary>Pazar payı pastası: oyuncunun dilimi şirket renginde, rakipler kendi renklerinde, kalan gri.
        /// Geçen haftanın teslimat verisi yoksa ("—") boş disk.</summary>
        void V2PastaYenile(Color oyuncu)
        {
            var rv = RivalCompany.I;
            if (v2Pasta == null || rv == null) return;
            v2PastaDilim.Clear();
            if (DenemePazarPayi >= 0f)
            {
                v2Pasta.Ayarla(Mathf.Clamp01(DenemePazarPayi), oyuncu, null);
                return;
            }
            if (rv.myDeliveriesLastWeek + rv.deliveriesLastWeek == 0)
            {
                v2Pasta.Ayarla(-1f, oyuncu, null);
                return;
            }
            foreach (var r in rv.Rakipler)
                if (!r.satinAlindi) v2PastaDilim.Add(new PazarPastasi.Dilim { renk = r.renk, oran = rv.PayiOf(r) });
            v2Pasta.Ayarla(rv.MarketShare, oyuncu, v2PastaDilim);
        }

        // ------------------------------------------------------------------ yüzen kutuların kenarı (bina kartı, lejant, ortadaki kutular)

        static readonly string[] V2KenarliSiniflar = { "modal-kart", "bina-kart", "lejant" };
        readonly List<VisualElement> v2Kenarlilar = new List<VisualElement>();
        float v2KenarZamani;

        /// <summary>
        /// Katmanlı zemini olmayan yüzen kutular: kenarları şirket renginde, alt kenar koyusu (gölge yerine; kalınlıklar
        /// HudV2.uss'te --v2-kenar / --v2-cerceve-alt). Kutular
        /// sonradan da kurulabildiği için saniyede bir aranır (sınıf adından); renk satır içi verilir.
        /// </summary>
        void V2KenarliKutular(Color prim)
        {
            if (Time.unscaledTime >= v2KenarZamani)
            {
                v2KenarZamani = Time.unscaledTime + 1f;
                v2Kenarlilar.Clear();
                foreach (var s in V2KenarliSiniflar) uiKok.Query<VisualElement>(className: s).ToList(v2Kenarlilar);
            }
            var alt = Color.Lerp(prim, V2MurekkepAsil, 0.5f);   // alt kenar: şirket renginin koyusu (toon'da ve karanlık modda da koyu)
            foreach (var e in v2Kenarlilar)
            {
                if (e.style.borderTopColor == prim && e.style.borderBottomColor == alt) continue;
                e.style.borderTopColor = e.style.borderLeftColor = e.style.borderRightColor = prim;
                e.style.borderBottomColor = alt;
            }
        }

        /// <summary>Klasik görünüme dönerken satır içi kenar renkleri kaldırılır (Kurye.uss'teki çerçeve geri gelir).</summary>
        void V2KenarlariBirak()
        {
            if (HudV2) return;
            foreach (var e in v2Kenarlilar)
                e.style.borderTopColor = e.style.borderLeftColor = e.style.borderRightColor = e.style.borderBottomColor = StyleKeyword.Null;
            v2Kenarlilar.Clear();
        }

        const float V2RehberW = 580f;

        /// <summary>v2: rehber kartı üst ortada (haftalık hedeflerle olay kartlarının arasında); sığmazsa sola yaslanır.</summary>
        /// <summary>
        /// u273: ince üst çubuk düzeninde yerler. Çubuk plaketin sağından ekranın sağına; menü tepsisi altta ortada, harita
        /// araçları tepsinin sağında (sığmazsa üstünde); Dikkat kartı sağ altta, mesaj diski onun üstünde. Sağdaki kartlar
        /// (kurye telefonu, bina kartı) çubuğun altından ekranın altına dek uzanabilir.
        /// </summary>
        void UcdYerlesim(float sw, float sh, float dockH, float dockW)
        {
            float plaketSag = ustMarka != null && ustMarka.worldBound.width > 1f ? ustMarka.worldBound.xMax : 250f;
            float barSol = Mathf.Round(plaketSag + 10f);
            if (!(Mathf.Abs(v2Durum.resolvedStyle.left - barSol) <= 0.5f)) v2Durum.style.left = barSol;
            if (v2Durum.style.right != 14f) v2Durum.style.right = 14f;
            v2DurumSag = 14f;
            v2SagKartAlt = sh - 12f;
            v2TelSigmaz = false;

            // menü tepsisi altta ortada
            float dockSol = Mathf.Round(Mathf.Max(14f, (sw - dockW) / 2f));
            if (!(Mathf.Abs(dockKok.resolvedStyle.left - dockSol) <= 0.5f)) dockKok.style.left = dockSol;

            // Dikkat kartı sağ altta; sağda kart (telefon, bina kartı) açıkken onunla çakışır: kart kapanana dek gizli
            float sagKart = SagKartGenisligi;
            bool olayGizli = sagKart > 0f;
            var gv = olayGizli ? Visibility.Hidden : Visibility.Visible;
            if (olayKok.style.visibility != gv) olayKok.style.visibility = gv;
            if (olayKok.style.right != 14f) olayKok.style.right = 14f;
            if (olayKok.style.bottom != 12f) olayKok.style.bottom = 12f;
            bool olayGor = U.Gorunur(olayKok) && !olayGizli;
            float olayW = olayGor ? V2Olcu(olayKok.layout.width, 400f) : 0f;
            float olayH = olayGor ? V2Olcu(olayKok.layout.height, 50f) : 0f;

            // harita araçları: tepsinin sağında, tepsiyle dikeyde ortalı; Dikkat kartına (ya da sağdaki karta) değecekse tepsinin üstünde
            float sagSinir = sw - 14f - Mathf.Max(olayW > 0f ? olayW + 12f : 0f, sagKart > 0f ? sagKart + 12f : 0f);
            if (!(aracKok.resolvedStyle.maxWidth.value >= 9000f)) aracKok.style.maxWidth = 10000f;   // eski düzenin daraltması kalkar
            float aw = Mathf.Ceil(V2Olcu(aracKok.layout.width, 520f));
            float ah = Mathf.Ceil(V2Olcu(aracKok.layout.height, 46f));
            float aracSol = dockSol + dockW + 12f, aracAlt;
            if (aracSol + aw <= sagSinir) aracAlt = Mathf.Round(12f + V2GolgePx + Mathf.Max(0f, (dockH - V2GolgePx - ah) / 2f));
            else
            {
                aracSol = Mathf.Round(Mathf.Max(14f, (sw - aw) / 2f));
                aracAlt = Mathf.Round(12f + dockH + 8f);
            }
            aracSol = Mathf.Round(aracSol);
            if (!(Mathf.Abs(aracKok.resolvedStyle.left - aracSol) <= 1.5f)) aracKok.style.left = aracSol;
            if (!(Mathf.Abs(aracKok.resolvedStyle.bottom - aracAlt) <= 1.5f)) aracKok.style.bottom = aracAlt;
            v2AracUst = sh - (aracAlt + ah);
            if (heatMenuOpen && katmanMenu != null && katmanMenu.parent != null && aracKok.worldBound.height > 1f)
            {
                var g3 = katmanMenu.parent.worldBound;
                float alt = g3.yMax - aracKok.worldBound.y + 8f;
                if (Mathf.Abs(katmanMenu.resolvedStyle.bottom - alt) > 0.5f) katmanMenu.style.bottom = alt;
                float mw = V2Olcu(katmanMenu.layout.width, 236f);
                float sol = Mathf.Min(0f, sagSinir - (g3.x + mw));
                if (Mathf.Abs(katmanMenu.resolvedStyle.left - sol) > 0.5f) katmanMenu.style.left = sol;
            }

            // mesaj diski: Dikkat kartının üstünde
            bool mesajGor = TabOpen(Tab.Mesajlar);
            U.Goster(v2Mesaj, mesajGor);
            if (mesajGor)
            {
                v2Mesaj.style.right = 14f;
                v2Mesaj.style.bottom = 12f + (olayGor ? olayH + 10f : 0f);
            }
        }

        void V2RehberKonumu(float sw, float sh)
        {
            float sol = Mathf.Max(MapLeftGui, panelOpen ? WindowRect(sh).xMax : 0f) + 12f;
            if (hedefKok != null && U.Gorunur(hedefKok) && hedefKok.worldBound.width > 1f) sol = Mathf.Max(sol, hedefKok.worldBound.xMax + 12f);
            sol += 30f;   // maskot kartın solundan taşar
            bool durumVar = durumKok != null && U.Gorunur(durumKok) && durumKok.childCount > 0 && durumKok.worldBound.width > 1f;
            float sag = (durumVar ? durumKok.worldBound.x : sw - SagKartGenisligi) - 12f;
            float x = sag - sol >= V2RehberW ? sol + (sag - sol - V2RehberW) / 2f : Mathf.Max(sol, sag - V2RehberW);
            rehberKart.style.left = x;
            rehberKart.style.top = Ucd ? UcdAlt + 12f : 18f;   // u273: üst çubuğun altında
            rehberKart.style.bottom = StyleKeyword.Auto;
        }
    }
}
