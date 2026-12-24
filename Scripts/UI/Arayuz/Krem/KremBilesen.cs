using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüzün ortak parçaları (sade pencereler). Görünüm: Resources/UI/Arayuz/KremOrtak.uss ("k-" sınıfları).
    ///
    /// PENCERE: her sekme KremSekme'den türer; kok pencerenin gövdesini doldurur, kendiliğinden KAYMAZ (yalnız K.Kaydir / K.Sanal kayar).
    ///   class OrnekKrem : KremSekme
    ///   {
    ///       protected override void Kur()
    ///       {
    ///           var (sol, sag) = K.IkiBolme(kok);              // sol: sütun, sağ: sabit ayrıntı kartı (taşarsa kendi içinde kayar)
    ///           K.KurallarDugmesi(Sag(), Kurallar);            // başlıkta, kapat düğmesinin solu
    ///           uyari = K.UyariSeridi(sol);                    // Yenile'de uyari.Ayarla(metin, "Çöz", tik) ya da .Ayarla(liste)
    ///           liste = new K.Sanal&lt;int, Order, Satirim&gt;(K.Kaydir(sol), 70f, o => o.id, SatirKur, s => s.kok, SatirYenile);
    ///           al = K.Al(sag, () => ..., true);               // Yenile'de al.Ayarla(fiyat, serbestKasa, kilitNedeni)
    ///       }
    ///       public override void Yenile() { ... }              // 8 Hz; değer değişmediyse hiçbir şey yazılmaz (U.Metin, U.Goster...)
    ///   }
    /// Yazılar hep kalın, üç boy: küçük (varsayılan), "k-orta", "k-buyuk". Tek satırdır, sığmazsa üç nokta: "k-tek"; saran: "k-sar".
    /// Renk sınıfı: "k-soluk", "k-iyi", "k-kotu", "k-vur" ya da K.Ton(yazi, "k-iyi"). Boşluk: "k-ara" (öğeler arası 8), K.Bosluk(ust) iter.
    /// Kurucu işlev K.X(...) bir XP nesnesi verir (K.Satir → K.SatirP); nesnenin "kok"u ağaçtaki elemandır.
    /// Liste: 50+ öğe olabilecek yerde K.Sanal (yalnız görünen satırlar kurulur, basılıyken sıra değişmez), kısa listede U.Liste.
    /// Açılır parçalar: K.Menu (••• eylemler), K.Balon (küçük döküm), K.KuralPenceresi (Kurallar). Esc ve dışına basmak kapatır.
    /// Rozetli alt sekme (Tab değeri olmayan): BasSekmeler(...). İpucu: ui.Ipucu(eleman, () => metin).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Krem pencerelerin tabanı: gövdeyi doldurur, dıştaki kaydırma alanı kullanılmaz.</summary>
        abstract class KremSekme : UiSekme
        {
            protected KremSekme() { sabit = true; }

            /// <summary>Başlıkta kapat düğmesinin solundaki alan (Kurallar düğmesi, seçenek kutusu).</summary>
            protected VisualElement Sag()
            {
                if (sag == null) sag = U.Gecirgen(null, "k-bas-sag");
                return sag;
            }

            /// <summary>Başlıkta, menünün sekmeleri gibi görünen alt sekmeler (Siparişler: Bekleyen · Yolda · Biten).</summary>
            protected K.SekmelerP BasSekmeler(string[] adlar, Func<int> oku, Action<int> yaz)
            {
                var s = new K.SekmelerP(null, adlar, oku, yaz);
                basSekme = s.kok;
                return s;
            }
        }

        static class K
        {
            internal static GameUI ui;

            internal static readonly Color Murekkep = new Color32(43, 29, 58, 255), Sari = new Color32(255, 195, 31, 255),
                Yesil = new Color32(79, 163, 108, 255), Kirmizi = new Color32(216, 69, 59, 255), Turuncu = new Color32(226, 138, 86, 255),
                Mavi = new Color32(78, 127, 181, 255), YesilAcik = new Color32(185, 223, 191, 255), KirmiziAcik = new Color32(240, 170, 160, 255),
                SariAcik = new Color32(255, 225, 154, 255), Bos = new Color32(227, 215, 187, 255);

            /// <summary>Oran rengi: iyi yeşil, orta sarı, düşük kırmızı (moral, enerji).</summary>
            internal static Color OranRengi(float v) => v >= 0.6f ? Yesil : v >= 0.35f ? Sari : Kirmizi;

            /// <summary>Arayüz (yeniden) kurulurken: eski kurulumdan açık kalan parça kalmasın.</summary>
            internal static void Baslat(GameUI g)
            {
                ui = g;
                acilir = null;
                kural = null;
                kuruluyor = false;
                kuralYenile.Clear();
                kuralDis = null;
                dokular.Clear();
            }

            // ------------------------------------------------------------------ yerleşim ve yazı

            internal static VisualElement Sira(VisualElement ust, params string[] s) { var e = U.Gecirgen(ust, s); e.AddToClassList("k-sira"); return e; }
            internal static VisualElement Kolon(VisualElement ust, params string[] s) { var e = U.Gecirgen(ust, s); e.AddToClassList("k-kolon"); return e; }
            internal static VisualElement Bosluk(VisualElement ust) => U.Gecirgen(ust, "k-bosluk");
            internal static VisualElement Cizgi(VisualElement ust) => U.Gecirgen(ust, "k-cizgi");
            /// <summary>Kart kutusu (açık kâğıt, mürekkep kenar).</summary>
            internal static VisualElement Kart(VisualElement ust, params string[] s) { var e = U.El(ust, s); e.AddToClassList("k-kart"); return e; }

            internal static Label Yazi(VisualElement ust, string metin, params string[] s)
            {
                var l = U.Kalin(ust, metin, s);
                l.RemoveFromClassList("yazi");
                l.AddToClassList("k-yazi");
                return l;
            }

            static readonly string[] tonlar = { "k-soluk", "k-iyi", "k-kotu", "k-vur" };

            /// <summary>Yazının rengi (sınıfla): "k-soluk", "k-iyi", "k-kotu", "k-vur"; null: mürekkep.</summary>
            internal static void Ton(VisualElement e, string ton)
            {
                foreach (var t in tonlar) e.EnableInClassList(t, t == ton);
            }

            // ------------------------------------------------------------------ simgeler

            static readonly Dictionary<string, Texture2D> dokular = new Dictionary<string, Texture2D>();

            static Texture2D Doku(string ad)
            {
                if (dokular.TryGetValue(ad, out var t)) return t;
                t = KremDoku("k_" + ad);
                if (t == null) t = U.Hud3DDoku(ad);
                dokular[ad] = t;
                return t;
            }

            /// <summary>
            /// Küçük simge: Resources/UI/Ikonlar/Krem/k_&lt;ad&gt;.png (Tools/krem_simgeler.py), yoksa büyük simge ic_&lt;ad&gt;.
            /// Çanta, kask, tişört, kart, megafon ve bayrak şirket renginde; "dukkan" için <see cref="SimgeRenk"/>.
            /// </summary>
            internal static VisualElement Simge(VisualElement ust, string ad, float boy, params string[] s)
            {
                var e = U.Gecirgen(ust, s);
                e.AddToClassList("k-simge");
                e.style.width = boy;
                e.style.height = boy;
                e.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
                SimgeAyarla(e, ad);
                return e;
            }

            internal static void SimgeAyarla(VisualElement e, string ad)
            {
                if (e.userData is string eski && eski == ad) return;
                e.userData = ad;
                var t = string.IsNullOrEmpty(ad) ? null : Doku(ad);
                if (t != null) e.style.backgroundImage = new StyleBackground(t);
                else e.style.backgroundImage = StyleKeyword.None;
                if (t != null && KremDoku("k_" + ad) == null) { SimgeRenkKatmani(e, null, Color.white); KremRenk(e, ad); return; }
                KremRenk(e, null);
                SimgeRenkKatmani(e, ad, CompanyProfile.Primary);
            }

            /// <summary>Simgenin boyanan alanının rengi (dükkân tentesi).</summary>
            internal static void SimgeRenk(VisualElement e, Color c) => SimgeRenkKatmani(e, e.userData as string, c);

            static void SimgeRenkKatmani(VisualElement e, string ad, Color c)
            {
                var doku = string.IsNullOrEmpty(ad) ? null : KremDoku("k_" + ad + "_renk");
                VisualElement k = null;
                for (int i = 0; i < e.childCount; i++) if (e[i].ClassListContains("k-simge-renk")) { k = e[i]; break; }
                if (doku == null) { if (k != null) U.Goster(k, false); return; }
                if (k == null)
                {
                    k = U.Gecirgen(e, "k-simge-renk");
                    k.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
                }
                U.Goster(k, true);
                if (k.style.backgroundImage.value.texture != doku) k.style.backgroundImage = new StyleBackground(doku);
                c.a = 1f;
                if (k.style.unityBackgroundImageTintColor.value != c) k.style.unityBackgroundImageTintColor = c;
            }

            /// <summary>Araç simgesinin adı (Simge / SimgeAyarla / Secenek için).</summary>
            internal static string AracSimgesi(VehicleKind v) =>
                v == VehicleKind.Bisiklet ? "ag_bisiklet" : v == VehicleKind.Araba ? "ag_araba" : v == VehicleKind.Motosiklet ? "motor" : "skuter";

            internal static string EkipmanSimgesi(EquipmentKind e)
            {
                switch (e)
                {
                    case EquipmentKind.Kask: return "kask";
                    case EquipmentKind.TermalCanta: return "canta";
                    case EquipmentKind.Yagmurluk: return "yagmurluk";
                    case EquipmentKind.KisMontu: return "mont";
                    case EquipmentKind.YazTisort: return "tisort";
                    default: return "pil";
                }
            }

            internal class SayiSimgeP { public VisualElement kok, simge; public Label yazi; public void Ayarla(string m) => U.Metin(yazi, m); }

            /// <summary>Simgeli sayı: "✓ 5 çevrimiçi".</summary>
            internal static SayiSimgeP SayiSimge(VisualElement ust, string simge, float boy = 22f, params string[] s)
            {
                var p = new SayiSimgeP { kok = Sira(ust, "k-sayi-simge") };
                p.simge = Simge(p.kok, simge, boy);
                p.yazi = Yazi(p.kok, "", s);
                return p;
            }

            // ------------------------------------------------------------------ yüz, yıldız, seviye

            internal class PortreP
            {
                public VisualElement kok;
                string ad; int ruh = -1; Color renk;
                public void Ayarla(Courier c) => Ayarla(c.courierName, Portraits.MoodOf(c.morale), CompanyProfile.Primary);
                public void Ayarla(string ad, int ruh, Color? gomlek = null)
                {
                    var r = gomlek ?? Color.clear;
                    if (ad == this.ad && ruh == this.ruh && r == renk && kok.style.backgroundImage.value.texture != null) return;
                    var t = Portraits.Doku(ad, ruh, gomlek, true);
                    if (t == null) return;   // bu karede sıra gelmedi: bir sonraki yenilemede
                    this.ad = ad; this.ruh = ruh; renk = r;
                    kok.style.backgroundImage = new StyleBackground(t);
                }
            }

            /// <summary>Küçük yüz (kurye, aday, destek). gomlek verilmezse kişinin kendi kıyafeti.</summary>
            internal static PortreP Portre(VisualElement ust, float boy)
            {
                var p = new PortreP { kok = U.Gecirgen(ust, "k-portre") };
                p.kok.style.width = boy;
                p.kok.style.height = boy;
                float y = boy * 0.2f;
                p.kok.style.borderTopLeftRadius = y; p.kok.style.borderTopRightRadius = y;
                p.kok.style.borderBottomLeftRadius = y; p.kok.style.borderBottomRightRadius = y;
                return p;
            }

            internal class YildizP
            {
                public VisualElement kok;
                int n = -1;
                public void Ayarla(int v)
                {
                    if (v == n) return;
                    n = v;
                    for (int i = 0; i < kok.childCount; i++) SimgeAyarla(kok[i], i < v ? "itibar" : "itibar_bos");
                }
            }

            internal static YildizP Yildiz(VisualElement ust, float boy = 20f)
            {
                var p = new YildizP { kok = Sira(ust) };
                for (int i = 0; i < 5; i++) Simge(p.kok, "itibar_bos", boy, "k-yildiz");
                p.Ayarla(0);
                return p;
            }

            internal class SeviyeP
            {
                public VisualElement kok;
                public void Ayarla(int n, int toplam)
                {
                    kok.AddToClassList("k-sevler");
                    while (kok.childCount < toplam) U.Gecirgen(kok, "k-sev");
                    while (kok.childCount > toplam) kok.RemoveAt(kok.childCount - 1);
                    for (int i = 0; i < toplam; i++) kok[i].EnableInClassList("dolu", i < n);
                }
            }

            /// <summary>Seviye kutucukları (dolu sarı).</summary>
            internal static SeviyeP Seviye(VisualElement ust) => new SeviyeP { kok = Sira(ust) };

            internal class RuhP
            {
                public VisualElement kok;
                public void Ayarla(float p) => SimgeAyarla(kok, p >= 0.6f ? "mutlu" : p >= 0.35f ? "notr" : "uzgun");
            }

            /// <summary>Memnuniyet yüzü (0–1).</summary>
            internal static RuhP Ruh(VisualElement ust, float boy = 26f) => new RuhP { kok = Simge(ust, "notr", boy) };

            // ------------------------------------------------------------------ düğmeler

            /// <summary>Düğme. sınıflar: "k-ana" (sarı), "k-byk" (büyük), "k-esnek" (satırı doldurur), "k-soluk-dg" (pasif görünüm).</summary>
            internal static Button Dugme(VisualElement ust, string metin, Action tik, params string[] s)
            {
                var b = U.Dugme(ust, metin, tik, s);
                b.RemoveFromClassList("dg");
                b.AddToClassList("k-dg");
                return b;
            }

            internal class SimgeliP { public Button kok; public VisualElement simge; public Label yazi; }

            /// <summary>Simgeli düğme. metin boşsa yalnız simge ("k-kare").</summary>
            internal static SimgeliP SimgeliDugme(VisualElement ust, string simge, string metin, Action tik, params string[] s)
            {
                var p = new SimgeliP { kok = Dugme(ust, "", tik, s) };
                p.kok.AddToClassList("k-simgeli");
                p.simge = Simge(p.kok, simge, 21f);
                if (string.IsNullOrEmpty(metin)) p.kok.AddToClassList("k-kare");
                else { p.yazi = Yazi(p.kok, metin); p.yazi.style.marginLeft = 6f; }
                return p;
            }

            /// <summary>Başlıktaki "Kurallar" düğmesi (K.KuralPenceresi'ni açar).</summary>
            internal static SimgeliP KurallarDugmesi(VisualElement ust, Action tik) => SimgeliDugme(ust, "cark", Dil.L("Kurallar"), tik);

            /// <summary>Kırmızı yuvarlak kapat düğmesi (kendi penceresini çizen kartlar için).</summary>
            internal static Button KapatDugmesi(VisualElement ust, Action tik)
            {
                var b = SimgeliDugme(ust, "kapat", null, tik).kok;
                b.AddToClassList("k-kapat");
                return b;
            }

            internal enum AlDurum { Alinir, Pahali, Kilitli, Tamam }

            internal class AlP
            {
                public VisualElement kok, hale, dolu, kilit;
                public Button dg;
                public Label yazi;
                public AlDurum Durum { get; private set; }
                /// <summary>Pencerenin seçili alımı: alınabilirken arkasında sarı hale yanıp söner.</summary>
                public bool parlak;
                bool parliyor, genis;

                internal void Tik(Action tik) { if (Durum == AlDurum.Alinir) tik?.Invoke(); }

                /// <summary>
                /// fiyat; kasadaki serbest para; kilit nedeni (null: açık); onEk "Yükselt" gibi ("Yükselt · 225 €"); tamam: en üst seviye.
                /// </summary>
                public void Ayarla(long fiyat, long serbest, string kilitNedeni = null, string onEk = null, bool tamam = false)
                {
                    string m = tamam ? Dil.L("en üst") : !string.IsNullOrEmpty(kilitNedeni) ? kilitNedeni : string.IsNullOrEmpty(onEk) ? U.Ft(fiyat) : onEk + " · " + U.Ft(fiyat);
                    Ayarla(m, tamam ? AlDurum.Tamam : !string.IsNullOrEmpty(kilitNedeni) ? AlDurum.Kilitli : serbest >= fiyat ? AlDurum.Alinir : AlDurum.Pahali,
                           fiyat > 0 ? Mathf.Clamp01(serbest / (float)fiyat) : 1f);
                }

                /// <summary>Fiyatsız eylem ("Hepsine hatırlat") ya da kendi metni olan alım.</summary>
                public void Ayarla(string metin, AlDurum durum, float oran = 0f)
                {
                    Durum = durum;
                    U.Metin(yazi, metin);
                    dg.EnableInClassList("k-ana", durum == AlDurum.Alinir);
                    dg.EnableInClassList("k-pasif", durum != AlDurum.Alinir);
                    U.Goster(kilit, durum == AlDurum.Kilitli || durum == AlDurum.Tamam);
                    SimgeAyarla(kilit, durum == AlDurum.Tamam ? "tik" : "kilit");
                    bool pahali = durum == AlDurum.Pahali;
                    U.Goster(dolu, pahali);
                    if (pahali)
                    {
                        var w = new Length(Mathf.Round(Mathf.Clamp01(oran) * 100f), LengthUnit.Percent);
                        if (dolu.style.width != w) dolu.style.width = w;
                    }
                    bool p = parlak && durum == AlDurum.Alinir;
                    if (p == parliyor) return;
                    parliyor = p;
                    U.Goster(hale, p);
                }

                internal void HaleKur()
                {
                    U.Goster(hale, false);
                    hale.schedule.Execute(() => { if (parliyor) { genis = !genis; hale.EnableInClassList("genis", genis); } }).Every(900);
                }
            }

            /// <summary>
            /// Satın alma düğmesi: yetiyorsa sarı, yetmiyorsa soluk ve içinde dolan çubuk, kilitliyse kilit ve nedeni.
            /// buyuk: ayrıntı panelinin altındaki geniş ana düğme (parlar).
            /// </summary>
            internal static AlP Al(VisualElement ust, Action tik, bool buyuk = false)
            {
                var p = new AlP { kok = U.Gecirgen(ust, "k-al") };
                p.hale = U.Gecirgen(p.kok, "k-hale");
                p.dg = Dugme(p.kok, "", () => p.Tik(tik), "k-simgeli");
                p.dolu = U.Gecirgen(p.dg, "k-al-dolu");
                p.kilit = Simge(p.dg, "kilit", 18f);
                p.kilit.style.marginRight = 5f;
                p.yazi = Yazi(p.dg, "");
                if (buyuk) { p.kok.AddToClassList("buyuk"); p.dg.AddToClassList("k-byk"); p.yazi.AddToClassList("k-orta"); p.parlak = true; }
                p.HaleKur();
                p.Ayarla("", AlDurum.Pahali);
                return p;
            }

            // ------------------------------------------------------------------ çubuk, sayı, hedef

            internal class CubukP
            {
                public VisualElement kok, dolu;
                public void Ayarla(float v, Color c)
                {
                    var w = new Length(Mathf.Round(Mathf.Clamp01(v) * 1000f) / 10f, LengthUnit.Percent);
                    if (dolu.style.width != w) dolu.style.width = w;
                    U.Zemin(dolu, c);
                }
            }

            /// <summary>İlerleme çubuğu. sınıf: "ince" (liste) ya da varsayılan (panel).</summary>
            internal static CubukP Cubuk(VisualElement ust, params string[] s)
            {
                var p = new CubukP { kok = U.Gecirgen(ust, s) };
                p.kok.AddToClassList("k-cubuk");
                p.dolu = U.Gecirgen(p.kok, "k-cubuk-dolu");
                return p;
            }

            internal class SayiP
            {
                public VisualElement kok;
                public Label deger, ad;
                public void Ayarla(string d, string ton = null) { U.Metin(deger, d); Ton(deger, ton); }
            }

            /// <summary>Büyük sayı ve altında adı (pencerede en çok üç tane).</summary>
            internal static SayiP BuyukSayi(VisualElement ust, string ad)
            {
                var p = new SayiP { kok = Kolon(ust, "k-sayi") };
                p.deger = Yazi(p.kok, "", "k-buyuk");
                p.ad = Yazi(p.kok, ad, "k-soluk", "k-tek", "k-sayi-ad");
                return p;
            }

            /// <summary>Büyük sayıların yan yana durduğu satır.</summary>
            internal static VisualElement Sayilar(VisualElement ust) => Sira(ust, "k-sayilar");

            internal class HedefP
            {
                public VisualElement kok, simge;
                public Label ad, deger;
                public CubukP cubuk;
                public void Ayarla(string a, float oran, string d, Color? renk = null)
                {
                    U.Metin(ad, a); U.Metin(deger, d);
                    cubuk.Ayarla(oran, renk ?? Sari);
                }
            }

            /// <summary>Tek satırlık hedef: simge, ad, çubuk, "840 / 1 500 €".</summary>
            internal static HedefP HedefCubugu(VisualElement ust, string simge = null)
            {
                var p = new HedefP { kok = Kart(ust, "k-serit") };
                if (simge != null) p.simge = Simge(p.kok, simge, 28f, "k-serit-simge");
                p.ad = Yazi(p.kok, "", "k-tek");
                p.cubuk = Cubuk(p.kok, "k-serit-cubuk");
                p.deger = Yazi(p.kok, "", "k-sabit");
                return p;
            }

            internal class SimdiSonraP
            {
                public VisualElement kok;
                public Label simdi, simdiAlt, sonra, sonraAlt;
                public void Ayarla(string a, string aAlt, string b, string bAlt)
                {
                    U.Metin(simdi, a); U.Metin(simdiAlt, aAlt); U.Metin(sonra, b); U.Metin(sonraAlt, bAlt);
                    U.Goster(simdiAlt, !string.IsNullOrEmpty(aAlt)); U.Goster(sonraAlt, !string.IsNullOrEmpty(bAlt));
                }
            }

            /// <summary>"şimdi › sonra" kutuları.</summary>
            internal static SimdiSonraP SimdiSonra(VisualElement ust)
            {
                var p = new SimdiSonraP { kok = Sira(ust, "k-ss") };
                var a = U.Gecirgen(p.kok, "k-ss-kutu");
                Yazi(a, Dil.L("şimdi"), "k-soluk");
                p.simdi = Yazi(a, "", "k-orta", "k-tek"); p.simdiAlt = Yazi(a, "", "k-soluk", "k-tek");
                Simge(p.kok, "ok", 22f, "k-ss-ok");
                var b = U.Gecirgen(p.kok, "k-ss-kutu", "yeni");
                Yazi(b, Dil.L("sonra"), "k-iyi");
                p.sonra = Yazi(b, "", "k-orta", "k-iyi", "k-tek"); p.sonraAlt = Yazi(b, "", "k-iyi", "k-tek");
                return p;
            }

            // ------------------------------------------------------------------ seçimler

            internal class SecenekP
            {
                public VisualElement kok;
                public readonly List<VisualElement> ogeler = new List<VisualElement>();
                public readonly List<Label> yazilar = new List<Label>();
                public Func<int> oku;
                int sec = -99;
                public void Yenile()
                {
                    int s = oku();
                    if (s == sec) return;
                    sec = s;
                    for (int i = 0; i < ogeler.Count; i++) ogeler[i].EnableInClassList("secili", i == s);
                }
                public void Metin(int i, string m) => U.Metin(yazilar[i], m);
                public void Goster(int i, bool v) => U.Goster(ogeler[i], v);
            }

            /// <summary>Seçenek kutusu (biri seçili). simgeler verilirse yazının solunda.</summary>
            internal static SecenekP Secenek(VisualElement ust, IList<string> adlar, Func<int> oku, Action<int> yaz, IList<string> simgeler = null)
            {
                var p = new SecenekP { kok = U.El(ust, "k-secenek"), oku = oku };
                for (int i = 0; i < adlar.Count; i++)
                {
                    int n = i;
                    var o = U.Tikla(U.El(p.kok, "k-secenek-oge"), () => { yaz(n); p.Yenile(); });
                    if (simgeler != null && !string.IsNullOrEmpty(simgeler[i])) Simge(o, simgeler[i], 24f).style.marginRight = 4f;
                    p.ogeler.Add(o);
                    p.yazilar.Add(Yazi(o, adlar[i], "k-tek"));
                }
                p.Yenile();
                if (kuruluyor) kuralYenile.Add(p.Yenile);
                return p;
            }

            internal class AnahtarP
            {
                public VisualElement kok;
                public Func<bool> oku;
                public void Yenile() => kok.EnableInClassList("acik", oku());
            }

            /// <summary>Aç-kapa anahtarı.</summary>
            internal static AnahtarP Anahtar(VisualElement ust, Func<bool> oku, Action<bool> yaz)
            {
                var p = new AnahtarP { oku = oku };
                p.kok = U.Tikla(U.El(ust, "k-anahtar"), () => { yaz(!oku()); p.Yenile(); });
                U.Gecirgen(p.kok, "k-anahtar-top");
                p.Yenile();
                if (kuruluyor) kuralYenile.Add(p.Yenile);
                return p;
            }

            internal class AdimP
            {
                public VisualElement kok;
                public Label deger, ad;
                public Button eksi, arti;
                public Func<string> oku;
                public void Yenile() => U.Metin(deger, oku());
            }

            /// <summary>− değer + (adim: −1 ya da +1 gelir).</summary>
            internal static AdimP Adim(VisualElement ust, string ad, Func<string> oku, Action<int> adim)
            {
                var p = new AdimP { kok = Sira(ust, "k-adim"), oku = oku };
                p.eksi = SimgeliDugme(p.kok, "eksi", null, () => { adim(-1); p.Yenile(); }).kok;
                var o = Kolon(p.kok, "k-adim-orta");
                p.deger = Yazi(o, "", "k-orta");
                p.ad = Yazi(o, ad ?? "", "k-soluk", "k-tek");
                U.Goster(p.ad, !string.IsNullOrEmpty(ad));
                p.arti = SimgeliDugme(p.kok, "arti", null, () => { adim(1); p.Yenile(); }).kok;
                p.Yenile();
                if (kuruluyor) kuralYenile.Add(p.Yenile);
                return p;
            }

            /// <summary>Çoklu alım (0: ×1, 1: ×10, 2: en çok); seçim pencereler arasında ortak.</summary>
            internal static int miktar;

            internal static SecenekP Miktar(VisualElement ust) =>
                Secenek(ust, new[] { "×1", "×10", Dil.L("En çok") }, () => miktar, v => miktar = v);

            // ------------------------------------------------------------------ sekmeler (alt sekme)

            internal class SekmelerP
            {
                public readonly VisualElement kok;
                readonly List<VisualElement> ogeler = new List<VisualElement>();
                readonly List<Label> yazilar = new List<Label>(), rozetler = new List<Label>();
                readonly string[] adlar;
                readonly Func<int> oku;

                public SekmelerP(VisualElement ust, string[] adlar, Func<int> oku, Action<int> yaz)
                {
                    this.adlar = adlar; this.oku = oku;
                    kok = U.Gecirgen(ust, "k-sekmeler");
                    for (int i = 0; i < adlar.Length; i++)
                    {
                        int n = i;
                        var o = U.Tikla(U.El(kok, "k-sekme"), () => { yaz(n); Yenile(); });
                        ogeler.Add(o);
                        yazilar.Add(Yazi(o, adlar[i], "k-orta"));
                        var r = Yazi(o, "", "k-rozet");
                        U.Goster(r, false);
                        rozetler.Add(r);
                    }
                    Yenile();
                }

                public void Yenile()
                {
                    int s = oku();
                    for (int i = 0; i < ogeler.Count; i++) ogeler[i].EnableInClassList("secili", i == s);
                }

                /// <summary>Sayı: rozet = kırmızı yuvarlak, değilse adın yanında ("Yolda 3").</summary>
                public void Sayi(int i, int n, bool rozet)
                {
                    U.Goster(rozetler[i], rozet && n > 0);
                    if (rozet) { U.Metin(yazilar[i], adlar[i]); U.Metin(rozetler[i], n > 99 ? "99+" : n.ToString()); }
                    else U.Metin(yazilar[i], n > 0 ? adlar[i] + " " + n : adlar[i]);
                }
            }

            // ------------------------------------------------------------------ satır, etiket, uyarı

            internal class SatirP
            {
                /// <summary>sol: simge / yüz; govde: ad ve alt satır; etiketler: alt satırdaki küçük etiketler; orta, sag: çağıran doldurur.</summary>
                public VisualElement kok, sol, govde, altSira, orta, sag;
                public Label ad, alt;
                public bool Secili { set => kok.EnableInClassList("secili", value); }
                public bool Soluk { set => kok.EnableInClassList("soluk", value); }
            }

            /// <summary>Liste satırı: [sol] ad / alt [orta] [sağ]. tik verilirse satıra basılır (seçme).</summary>
            internal static SatirP Satir(VisualElement ust, Action tik = null)
            {
                var p = new SatirP { kok = Kart(ust, "k-satir") };
                if (tik != null) { U.Tikla(p.kok, tik); p.kok.AddToClassList("tiklanir"); }
                p.sol = Sira(p.kok, "k-satir-sol");
                p.govde = Kolon(p.kok, "k-satir-govde");
                p.ad = Yazi(p.govde, "", "k-orta", "k-tek");
                p.altSira = Sira(p.govde, "k-satir-alt");
                p.alt = Yazi(p.altSira, "", "k-soluk", "k-tek");
                p.orta = Sira(p.kok, "k-satir-orta");
                p.sag = Sira(p.kok, "k-satir-sag");
                return p;
            }

            static readonly string[] etiketTonlari = { "mavi", "sari", "yesil", "kirmizi", "notr" };

            /// <summary>Küçük etiket ("Nakit", "Mevsimi"): ton "mavi", "sari", "yesil", "kirmizi", "notr".</summary>
            internal static Label Etiket(VisualElement ust, string metin, string ton = "notr")
            {
                var l = Yazi(ust, metin, "k-etiket", ton);
                return l;
            }

            /// <summary>metin boşsa gizlenir.</summary>
            internal static void EtiketAyarla(Label l, string metin, string ton)
            {
                U.Goster(l, !string.IsNullOrEmpty(metin));
                if (string.IsNullOrEmpty(metin)) return;
                U.Metin(l, metin);
                foreach (var t in etiketTonlari) l.EnableInClassList(t, t == ton);
            }

            /// <summary>ipucu: üstüne gelince görünen uzun açıklama (yoksa metnin kendisi).</summary>
            internal struct UyariOge { public string metin, dugme, simge, ipucu; public Action tik; }

            internal class UyariP
            {
                public VisualElement kok, simge;
                public Label metin, ek;
                public Button dg;
                Action tik;
                string ekIpucu = "", uzun;
                readonly List<UyariOge> tek = new List<UyariOge>(1);

                internal void Bas() => tik?.Invoke();
                internal string EkIpucu => ekIpucu;
                internal string Ipucu => string.IsNullOrEmpty(uzun) ? metin.text : uzun;

                /// <summary>İlk uyarı görünür, kalanı "+N" (ipucunda liste). Boşsa şerit gizlenir.</summary>
                public void Ayarla(List<UyariOge> liste)
                {
                    bool v = liste != null && liste.Count > 0;
                    U.Goster(kok, v);
                    if (!v) return;
                    var o = liste[0];
                    U.Metin(metin, o.metin);
                    uzun = o.ipucu;
                    SimgeAyarla(simge, string.IsNullOrEmpty(o.simge) ? "uyari" : o.simge);
                    tik = o.tik;
                    U.Goster(dg, o.tik != null);
                    if (o.tik != null) U.Metin(dg, o.dugme);
                    U.Goster(ek, liste.Count > 1);
                    if (liste.Count < 2) return;
                    U.Metin(ek, "+" + (liste.Count - 1));
                    var sb = new System.Text.StringBuilder();
                    for (int i = 1; i < liste.Count; i++) { if (i > 1) sb.Append('\n'); sb.Append(liste[i].metin); }
                    ekIpucu = sb.ToString();
                }

                /// <summary>Tek uyarı; metin boşsa gizlenir.</summary>
                public void Ayarla(string m, string dugme = null, Action t = null, string simgeAd = null)
                {
                    tek.Clear();
                    if (!string.IsNullOrEmpty(m)) tek.Add(new UyariOge { metin = m, dugme = dugme, tik = t, simge = simgeAd });
                    Ayarla(tek);
                }
            }

            /// <summary>Tek satırlık uyarı: simge, metin, "+N", çözüm düğmesi.</summary>
            internal static UyariP UyariSeridi(VisualElement ust)
            {
                var p = new UyariP { kok = U.El(ust, "k-uyari") };
                p.simge = Simge(p.kok, "uyari", 30f);
                p.metin = Yazi(p.kok, "", "k-orta", "k-tek", "k-uyari-metin");
                p.ek = Yazi(p.kok, "", "k-soluk", "k-uyari-ek");
                p.dg = Dugme(p.kok, "", () => p.Bas(), "k-ana");
                ui.Ipucu(p.ek, () => p.EkIpucu);
                ui.Ipucu(p.metin, () => p.Ipucu);
                U.Goster(p.kok, false);
                return p;
            }

            /// <summary>Ad solda, değer sağda (Balon dökümleri).</summary>
            internal static Label KV(VisualElement ust, string ad, string deger, string ton = null)
            {
                var s = Sira(ust, "k-kv");
                Yazi(s, ad, "k-soluk", "k-kv-ad", "k-sar");
                var d = Yazi(s, deger, "k-sabit");
                Ton(d, ton);
                return d;
            }

            /// <summary>Boş liste: simge ve kısa yazı.</summary>
            internal static SayiSimgeP BosDurum(VisualElement ust, string simge, string metin)
            {
                var p = new SayiSimgeP { kok = Kolon(ust, "k-bos") };
                p.simge = Simge(p.kok, simge, 58f);
                p.yazi = Yazi(p.kok, metin, "k-soluk", "k-sar");
                return p;
            }

            /// <summary>İpucu "?" işareti.</summary>
            internal static Label Soru(VisualElement ust, Func<string> ipucu)
            {
                var l = Yazi(ust, "?", "k-soru");
                ui.Ipucu(l, ipucu);
                return l;
            }

            // ------------------------------------------------------------------ bölmeler ve kaydırma

            /// <summary>
            /// İki bölme. sol: esneyen sütun (içine K.Kaydir koy); sag: sabit 388 birimlik ayrıntı kartı; ekran küçükse kendi içinde kayar.
            /// sag içinde K.Bosluk sonrasındaki öğeler alta yaslanır; düğmeler için K.Altlik(sag).
            /// </summary>
            internal static (VisualElement sol, VisualElement sag) IkiBolme(VisualElement kok, float sagEn = 388f)
            {
                var iki = U.Gecirgen(kok, "k-iki");
                var sol = Kolon(iki, "k-sol");
                var kart = Kart(iki, "k-sag");
                kart.style.width = sagEn;
                kart.style.maxWidth = Length.Percent(40f);   // büyük arayüz boyunda sol sütun ezilmesin
                return (sol, Kaydir(kart).contentContainer);
            }

            /// <summary>
            /// Sağ panelin altında kaymayan alan (IkiBolme'nin sag'ı verilir): ana düğmeler içerik uzasa da hep görünür. Dönüş: düğmelerin
            /// ekleneceği sütun.
            /// </summary>
            internal static VisualElement Altlik(VisualElement sag)
            {
                var kart = sag.GetFirstAncestorOfType<ScrollView>()?.parent;
                return kart != null ? Kolon(kart, "k-altlik") : Kolon(sag);
            }

            internal static ScrollView Kaydir(VisualElement ust)
            {
                var s = new ScrollView(ScrollViewMode.Vertical);
                s.AddToClassList("k-kaydir");
                s.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
                // Çubuk yalnız içerik gerçekten sığmıyorsa: Unity'nin kendi ölçüsü hale gibi taşan süsleri de içerik sayıyor
                s.verticalScrollerVisibility = ScrollerVisibility.Hidden;
                void CubukSec()
                {
                    float ic = s.contentContainer.layout.height, yer = s.contentViewport.layout.height;
                    if (!(yer > 1f) || float.IsNaN(ic)) return;
                    var v = ic > yer + 1.5f ? ScrollerVisibility.AlwaysVisible : ScrollerVisibility.Hidden;
                    if (s.verticalScrollerVisibility != v) s.verticalScrollerVisibility = v;
                }
                s.contentContainer.RegisterCallback<GeometryChangedEvent>(_ => CubukSec());
                s.contentViewport.RegisterCallback<GeometryChangedEvent>(_ => CubukSec());
                ust?.Add(s);
                return s;
            }

            /// <summary>
            /// Sanal liste / ızgara: yalnız görünen satırlar kurulur ve güncellenir; kaydırınca satırlar yeniden kullanılır. Aynı öğe aynı
            /// satırda kalır (üstüne gelme bozulmaz); fare basılıyken sıra değişmez (tık yanlış satıra gitmez).
            /// Satır, şimdiki öğesini guncelle içinde saklamalı: tıklama o öğeyi kullanır. satirBoy: satır + aralık (hepsi aynı).
            /// sutun: en çok sütun; enAz verilirse dar pencerede hücre bundan daralmaz, sütun azalır.
            /// </summary>
            internal class Sanal<TAnahtar, TOge, TSatir> where TSatir : class
            {
                public readonly ScrollView kaydir;
                readonly VisualElement ic;
                readonly float boy, enAz;
                readonly int enCok;
                int sutun;
                readonly Func<TOge, TAnahtar> anahtar;
                readonly Func<TSatir> kur;
                readonly Func<TSatir, VisualElement> eleman;
                readonly Action<TSatir, TOge> guncelle;
                readonly List<TOge> ogeler = new List<TOge>();
                readonly Dictionary<TAnahtar, TSatir> gorunen = new Dictionary<TAnahtar, TSatir>();
                readonly HashSet<TAnahtar> gorulen = new HashSet<TAnahtar>();
                readonly List<TAnahtar> birak = new List<TAnahtar>();
                readonly Stack<TSatir> bos = new Stack<TSatir>();
                float basildi = -9f;
                int ilkSon = -1;

                public Sanal(ScrollView kaydir, float satirBoy, Func<TOge, TAnahtar> anahtar, Func<TSatir> kur,
                             Func<TSatir, VisualElement> eleman, Action<TSatir, TOge> guncelle, int sutun = 1, float enAz = 0f)
                {
                    this.kaydir = kaydir; boy = satirBoy; enCok = this.sutun = Mathf.Max(1, sutun); this.enAz = enAz;
                    this.anahtar = anahtar; this.kur = kur; this.eleman = eleman; this.guncelle = guncelle;
                    ic = U.Gecirgen(kaydir.contentContainer, "k-sanal");
                    kaydir.verticalScroller.valueChanged += _ => Yerlestir(false);
                    kaydir.contentViewport.RegisterCallback<GeometryChangedEvent>(_ => { ilkSon = -1; SutunSec(); Yerlestir(false); });
                    kaydir.RegisterCallback<PointerDownEvent>(_ => basildi = Time.unscaledTime, TrickleDown.TrickleDown);
                    kaydir.RegisterCallback<PointerUpEvent>(_ => basildi = -9f, TrickleDown.TrickleDown);
                    kaydir.RegisterCallback<PointerLeaveEvent>(_ => basildi = -9f);
                }

                public int Sayi => ogeler.Count;

                void BoyYaz()
                {
                    float h = (ogeler.Count + sutun - 1) / sutun * boy;
                    if (ic.style.height != h) ic.style.height = h;
                }

                /// <summary>Hücreler enAz'dan daralıyorsa sütun azalır.</summary>
                void SutunSec()
                {
                    float w = kaydir.contentViewport.layout.width;
                    if (enAz <= 0f || !(w > 1f)) return;
                    int n = Mathf.Clamp(Mathf.FloorToInt(w / enAz), 1, enCok);
                    if (n == sutun) return;
                    sutun = n;
                    foreach (var c in ic.Children()) c.style.width = Length.Percent(100f / sutun);
                    BoyYaz();
                }

                public void Esitle(IEnumerable<TOge> yeni)
                {
                    if (Time.unscaledTime - basildi < 1.5f) return;
                    ogeler.Clear();
                    ogeler.AddRange(yeni);
                    BoyYaz();
                    Yerlestir(true);
                }

                /// <summary>Öğeyi görünür alana kaydırır.</summary>
                public void Goster(int sira)
                {
                    float y = sira / sutun * boy, h = kaydir.contentViewport.layout.height, o = kaydir.scrollOffset.y;
                    if (!(h > 1f)) return;
                    if (y < o) kaydir.scrollOffset = new Vector2(0f, y);
                    else if (y + boy > o + h) kaydir.scrollOffset = new Vector2(0f, y + boy - h);
                }

                void Yerlestir(bool yenile)
                {
                    float h = kaydir.contentViewport.layout.height;
                    if (!(h > 1f)) h = 500f;   // düzen henüz yok
                    int ilk = Mathf.Max(0, Mathf.FloorToInt(kaydir.scrollOffset.y / boy) - 1) * sutun;
                    int son = Mathf.Min(ogeler.Count, (Mathf.CeilToInt((kaydir.scrollOffset.y + h) / boy) + 1) * sutun);
                    int imza = ilk * 4096 + son;
                    if (!yenile && imza == ilkSon) return;
                    ilkSon = imza;
                    gorulen.Clear();
                    for (int i = ilk; i < son; i++) gorulen.Add(anahtar(ogeler[i]));
                    birak.Clear();
                    foreach (var kv in gorunen) if (!gorulen.Contains(kv.Key)) birak.Add(kv.Key);
                    foreach (var k in birak)
                    {
                        U.Goster(eleman(gorunen[k]), false);
                        bos.Push(gorunen[k]);
                        gorunen.Remove(k);
                    }
                    gorulen.Clear();
                    for (int i = ilk; i < son; i++)
                    {
                        var o = ogeler[i];
                        var k = anahtar(o);
                        if (!gorulen.Add(k)) continue;
                        bool yeniSatir = !gorunen.TryGetValue(k, out var s);
                        if (yeniSatir)
                        {
                            s = bos.Count > 0 ? bos.Pop() : kur();
                            gorunen[k] = s;
                        }
                        var e = eleman(s);
                        if (e.parent != ic)
                        {
                            e.style.position = Position.Absolute;
                            if (enCok > 1) e.style.width = Length.Percent(100f / sutun); else e.style.right = 0f;
                            ic.Add(e);
                        }
                        U.Goster(e, true);
                        float y = i / sutun * boy;
                        if (e.style.top != y) e.style.top = y;
                        var x = Length.Percent(100f / sutun * (i % sutun));
                        if (e.style.left != x) e.style.left = x;
                        if (yenile || yeniSatir) guncelle(s, o);
                    }
                }
            }

            // ------------------------------------------------------------------ 24 saatlik şerit

            internal class SaatP
            {
                public VisualElement kok, serit;
                readonly Color[] renkler = new Color[24];
                float simdi = -1f;

                internal SaatP(VisualElement ust, bool etiket)
                {
                    kok = Kolon(ust, "k-saat");
                    serit = U.Gecirgen(kok, "k-saat-serit");
                    serit.generateVisualContent += Ciz;
                    if (!etiket) return;
                    var e = Sira(kok, "k-saat-etiket");
                    for (int h = 0; h <= 24; h += 6) Yazi(e, h.ToString("00"), "k-soluk");
                }

                /// <summary>Saat başına renk; simdi: ondalık saat (eksiyse çizgi yok).</summary>
                public void Ayarla(Func<int, Color> renk, float simdi)
                {
                    bool d = Mathf.Abs(simdi - this.simdi) > 0.08f;
                    for (int h = 0; h < 24; h++)
                    {
                        var c = renk(h);
                        if (c != renkler[h]) { renkler[h] = c; d = true; }
                    }
                    if (!d) return;
                    this.simdi = simdi;
                    serit.MarkDirtyRepaint();
                }

                /// <summary>Dolu saatler yeşil, boşlar kırmızı (ya da verilen renk).</summary>
                public void Ayarla(Func<int, bool> dolu, float simdi, Color? bosRenk = null)
                {
                    var b = bosRenk ?? KirmiziAcik;
                    Ayarla(h => dolu(h) ? YesilAcik : b, simdi);
                }

                static void Dikdortgen(Painter2D p, float x0, float x1, float y1, Color c)
                {
                    p.fillColor = c;
                    p.BeginPath();
                    p.MoveTo(new Vector2(x0, 0f)); p.LineTo(new Vector2(x1, 0f)); p.LineTo(new Vector2(x1, y1)); p.LineTo(new Vector2(x0, y1));
                    p.ClosePath();
                    p.Fill();
                }

                void Ciz(MeshGenerationContext ctx)
                {
                    float w = serit.contentRect.width, h = serit.contentRect.height;
                    if (!(w > 4f) || !(h > 2f)) return;
                    var p = ctx.painter2D;
                    for (int a = 0; a < 24;)
                    {
                        int b = a + 1;
                        while (b < 24 && renkler[b] == renkler[a]) b++;
                        Dikdortgen(p, w * a / 24f, w * b / 24f, h, renkler[a]);
                        if (a > 0) Dikdortgen(p, w * a / 24f - 1.2f, w * a / 24f + 1.2f, h, Murekkep);
                        a = b;
                    }
                    if (simdi < 0f) return;
                    float x = w * Mathf.Repeat(simdi, 24f) / 24f;
                    Dikdortgen(p, x - 5f, x + 5f, h, Murekkep);
                    Dikdortgen(p, x - 2.2f, x + 2.2f, h, new Color32(255, 250, 240, 255));
                }
            }

            internal static SaatP SaatSeridi(VisualElement ust, bool etiket = true) => new SaatP(ust, etiket);

            // ------------------------------------------------------------------ açılır parçalar

            static VisualElement acilir;      // Menu / Balon'un perdesi
            static VisualElement kural;       // Kurallar penceresinin perdesi
            static bool kuruluyor;
            static readonly List<Action> kuralYenile = new List<Action>();
            static Action kuralDis;

            internal struct MenuOge
            {
                public string ad, ipucu;
                public Action tik;
                public bool tehlikeli, pasif;
                public MenuOge(string ad, Action tik, bool etkin = true, bool tehlikeli = false, string ipucu = null)
                { this.ad = ad; this.tik = tik; pasif = !etkin; this.tehlikeli = tehlikeli; this.ipucu = ipucu; }
            }

            /// <summary>Esc: önce açılır menü, sonra Kurallar penceresi kapanır. Bir şey kapandıysa true.</summary>
            internal static bool Kapat()
            {
                if (acilir != null) { AcilirKapat(); return true; }
                if (kural != null) { KuralKapat(); return true; }
                return false;
            }

            internal static void HepsiniKapat() { AcilirKapat(); KuralKapat(); }

            static void AcilirKapat()
            {
                if (acilir == null) return;
                acilir.RemoveFromHierarchy();
                acilir = null;
                if (ui != null && ui.uiIpucu != null) U.Goster(ui.uiIpucu, false);
            }

            /// <summary>
            /// Öğenin yanında açılan küçük kutu (kısa döküm: ücret, ürünler, kazanç). İçerik açılırken bir kez kurulur.
            /// </summary>
            internal static VisualElement Balon(VisualElement dugme, Action<VisualElement> kur, float en = 0f)
            {
                AcilirKapat();
                var kat = ui.katUst.Contains(dugme) ? ui.katUst : ui.katPencere;
                var perde = U.El(kat, "k-acilir-perde");
                acilir = perde;
                perde.RegisterCallback<PointerDownEvent>(e => { if (e.target == perde) { AcilirKapat(); e.StopPropagation(); } });
                var kutu = Kart(perde, "k-balon");
                if (en > 0f) kutu.style.width = en;
                kutu.style.visibility = Visibility.Hidden;   // yeri belli olana dek
                kur(kutu);
                kutu.RegisterCallback<GeometryChangedEvent>(_ =>
                {
                    var d = dugme.worldBound;
                    float w = kutu.layout.width, h = kutu.layout.height, sw = perde.layout.width, sh = perde.layout.height;
                    if (!(w > 1f) || !(sw > 1f)) return;
                    float x = Mathf.Clamp(d.xMax - w, 8f, Mathf.Max(8f, sw - w - 8f));
                    float y = d.yMax + 6f;
                    if (y + h > sh - 8f) y = Mathf.Max(8f, d.y - h - 6f);
                    if (kutu.style.left != x) kutu.style.left = x;
                    if (kutu.style.top != y) kutu.style.top = y;
                    kutu.style.visibility = Visibility.Visible;
                });
                return kutu;
            }

            /// <summary>••• menüsünü açar. Bedelli / geri alınamaz öğe kendi onayını (AskConfirm) sorar.</summary>
            internal static void Menu(VisualElement dugme, IList<MenuOge> ogeler)
            {
                Balon(dugme, k =>
                {
                    k.AddToClassList("k-menu");
                    foreach (var oge in ogeler)
                    {
                        var o = oge;
                        var s = Yazi(k, o.ad, "k-menu-oge");
                        s.EnableInClassList("tehlikeli", o.tehlikeli);
                        s.EnableInClassList("pasif", o.pasif);
                        U.Tikla(s, () => { if (o.pasif) return; AcilirKapat(); o.tik?.Invoke(); ui.UiSekmeyiYenile(); });
                        if (!string.IsNullOrEmpty(o.ipucu)) ui.Ipucu(s, o.ipucu);
                    }
                });
            }

            /// <summary>••• düğmesi: basınca ogeler() ile menü açılır.</summary>
            internal static Button MenuDugmesi(VisualElement ust, Func<IList<MenuOge>> ogeler)
            {
                Button b = null;
                b = SimgeliDugme(ust, "menu", null, () => Menu(b, ogeler())).kok;
                return b;
            }

            /// <summary>
            /// Kurallar penceresi. kur: içeriği (KuralSatiri, KuralAnahtari ya da K.*) verilen sütuna ekler; içinde kurulan Secenek, Anahtar
            /// ve Adim kendiliğinden yenilenir. yenile: ek yazılar için (8 Hz). Sekme ya da pencere kapanınca kapanır.
            /// </summary>
            internal static void KuralPenceresi(string baslik, Action<VisualElement> kur, Action yenile = null)
            {
                HepsiniKapat();
                var perde = U.El(ui.katPencere, "k-kural-perde");
                kural = perde;
                perde.RegisterCallback<PointerDownEvent>(e => { if (e.target == perde) { KuralKapat(); e.StopPropagation(); } });
                var p = U.El(perde, "k-kural");
                var b = Sira(p, "k-kural-bas");
                Simge(b, "cark", 38f);
                Yazi(b, baslik, "k-buyuk", "k-tek", "k-kural-ad");
                Dugme(b, Dil.L("Tamam"), KuralKapat, "k-ana", "k-byk");
                Cizgi(p);
                var sv = Kaydir(p);
                kuralYenile.Clear();
                kuralDis = yenile;
                kuruluyor = true;
                try { kur(sv.contentContainer); }
                finally { kuruluyor = false; }
                yenile?.Invoke();
            }

            static void KuralKapat()
            {
                if (kural == null) return;
                kural.RemoveFromHierarchy();
                kural = null;
                kuralYenile.Clear();
                kuralDis = null;
                if (ui != null && ui.uiIpucu != null) U.Goster(ui.uiIpucu, false);
                ui?.UiSekmeyiYenile();
            }

            internal static void KuralTik()
            {
                if (kural == null) return;
                foreach (var a in kuralYenile) a();
                kuralDis?.Invoke();
            }

            internal class KuralP { public VisualElement kok, simge, sag; public Label ad, alt; }

            /// <summary>Kural satırı: simge, ad / kısa açıklama, sağda boş alan.</summary>
            internal static KuralP KuralYeri(VisualElement ust, string simge, string ad, string alt = null, string ipucu = null)
            {
                var p = new KuralP { kok = Sira(ust, "k-kural-satir") };
                p.simge = Simge(p.kok, simge, 30f);
                var g = Kolon(p.kok, "k-kural-yazi");
                p.ad = Yazi(g, ad, "k-sar");
                p.alt = Yazi(g, alt ?? "", "k-soluk", "k-sar");
                U.Goster(p.alt, !string.IsNullOrEmpty(alt));
                p.sag = Sira(p.kok, "k-kural-sag");
                if (!string.IsNullOrEmpty(ipucu)) ui.Ipucu(g, ipucu);
                return p;
            }

            internal static KuralP KuralSatiri(VisualElement ust, string simge, string ad, string alt, string ipucu, IList<string> adlar, Func<int> oku, Action<int> yaz)
            {
                var p = KuralYeri(ust, simge, ad, alt, ipucu);
                Secenek(p.sag, adlar, oku, yaz).kok.AddToClassList("k-esnek");
                return p;
            }

            internal static KuralP KuralAnahtari(VisualElement ust, string simge, string ad, string alt, string ipucu, Func<bool> oku, Action<bool> yaz)
            {
                var p = KuralYeri(ust, simge, ad, alt, ipucu);
                p.kok.AddToClassList("anahtarli");
                Anahtar(p.sag, oku, yaz);
                return p;
            }
        }
    }
}
