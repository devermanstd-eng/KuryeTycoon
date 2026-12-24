using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// "Krem" oyun içi arayüzü (Erman'ın 24.12'de onayladığı taslak): toon garajla birlikte açılır, lacivert toon arayüzün
    /// (UiOyunToon.cs) yerine geçer. Açık temayı (HudV2.uss) ve U.Acik paletini kullanır; üstüne OyunKrem.uss, Comic Relief yazı
    /// tipi ve çokgen modellerden çizilmiş simgeler (Resources/UI/Ikonlar/Krem) gelir.
    ///  • Sol altta menü: simgeler krem tepsinin üstünde durur. Sol üstte en yakın hedef ve sıradaki alım (Krem/HudKrem.cs). Sağ üstte
    ///    kasa, günlük kâr, itibar; altında araçlar, çevrimiçi kurye, pazar payı; yuvarlak saat ve üç hız düğmesi. Sağda Haberler (kart sütunu ve son olaylar buradan açılır; acil kartlar kapalıyken de görünür), sağ altta
    ///    Harita (harita araçları buradan açılır).
    ///  • Pencereler ekranın ortasında; sekmeler başlık satırında.
    ///  • Kasa domuzu: çevresindeki para kasaya göre 7 kademe (<see cref="KasaKademesi"/>); boş ya da borçtayken yalnız fatura.
    ///    Para girince yarığa altın düşer; en üst kademede taşar.
    ///  • Şirket rengi: ekip, çanta, araba ve garaj simgelerinin "_renk" katmanı şirket rengiyle boyanır (<see cref="KremRenk"/>).
    /// Kapatmak için <see cref="KremIstenen"/> false: eski toon arayüzü aynen döner.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Krem görünüm istensin mi (false: lacivert toon arayüzü).</summary>
        static readonly bool KremIstenen = true;

        static StyleSheet oyunKremStil;
        static bool oyunKremArandi;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunKremSifirla() { oyunKremArandi = false; oyunKremStil = null; kremDokular.Clear(); }

        /// <summary>Oyun içi arayüz krem görünümde mi (toon garaj seçili, HUD v2 açık, stil dosyası yerinde).</summary>
        internal static bool OyunKrem
        {
            get
            {
                if (!KremIstenen || !HudV2 || !OyunToon) return false;
                if (!oyunKremArandi)
                {
                    oyunKremArandi = true;
                    oyunKremStil = Resources.Load<StyleSheet>("UI/Arayuz/OyunKrem");
                    if (oyunKremStil == null) Debug.LogWarning("Krem arayüz stili bulunamadı: Resources/UI/Arayuz/OyunKrem.uss");
                }
                return oyunKremStil != null;
            }
        }

        // ------------------------------------------------------------------ simgeler

        static readonly Dictionary<string, Texture2D> kremDokular = new Dictionary<string, Texture2D>();

        /// <summary>Resources/UI/Ikonlar/Krem/&lt;ad&gt;.png; yoksa null (uyarı yok: çağıran eski simgeye döner).</summary>
        internal static Texture2D KremDoku(string ad)
        {
            if (string.IsNullOrEmpty(ad)) return null;
            if (kremDokular.TryGetValue(ad, out var t)) return t;
            t = Resources.Load<Texture2D>("UI/Ikonlar/Krem/" + ad);
            kremDokular[ad] = t;
            return t;
        }

        /// <summary>Eski simge adının krem karşılığı (aynı nesnenin başka adı).</summary>
        static string KremAdi(string ad)
        {
            switch (ad)
            {
                case "kurye": return "ekip";
                case "ag_scooter": return "motor";
                default: return ad;
            }
        }

        /// <summary>Simgenin krem dokusu ("ic_" adıyla). Krem kapalıysa ya da çizilmemişse null.</summary>
        internal static Texture2D KremSimge(string ad) => U.Krem ? KremDoku("ic_" + KremAdi(ad)) : null;

        /// <summary>
        /// Şirket rengi alan simgelerin boyalı üst katmanları: "_renk" ana renk (kask, kart bandı, çantanın kumaşı, logolar),
        /// "_renk2" ikincil renk (çantanın ön yaması). Çantanın yamasında kurulumda seçilen arma simgesi durur. Karşılığı
        /// olmayan simgede katmanlar gizlenir.
        /// </summary>
        internal static void KremRenk(VisualElement e, string ad)
        {
            KremRenkKatmani(e, ad, "_renk", "krem-renk", CompanyProfile.Primary, 0);
            KremRenkKatmani(e, ad, "_renk2", "krem-renk2", CompanyProfile.Secondary, 1);
            bool canta = U.Krem && ad != null && KremAdi(ad) == "siparisler";
            VisualElement arma = null;
            for (int i = 0; i < e.childCount; i++) if (e[i].ClassListContains("krem-canta-arma")) { arma = e[i]; break; }
            if (!canta) { if (arma != null) U.Goster(arma, false); return; }
            if (arma == null) arma = UiArma.KurSimge(e, "krem-canta-arma");
            U.Goster(arma, true);
            UiArma.BoyaSimge(arma, ArmaVeri.Simdiki, CompanyProfile.Primary);
        }

        static void KremRenkKatmani(VisualElement e, string ad, string ek, string sinif, Color c, int sira)
        {
            var doku = U.Krem && ad != null ? KremDoku("ic_" + KremAdi(ad) + ek) : null;
            VisualElement k = null;
            for (int i = 0; i < e.childCount; i++) if (e[i].ClassListContains(sinif)) { k = e[i]; break; }
            if (doku == null) { if (k != null) U.Goster(k, false); return; }
            if (k == null)
            {
                k = new VisualElement { pickingMode = PickingMode.Ignore };
                k.AddToClassList(sinif);
                k.style.position = Position.Absolute;
                k.style.left = 0; k.style.top = 0; k.style.right = 0; k.style.bottom = 0;
                k.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
                e.Insert(Mathf.Min(sira, e.childCount), k);
            }
            U.Goster(k, true);
            if (k.style.backgroundImage.value.texture != doku) k.style.backgroundImage = new StyleBackground(doku);
            c.a = 1f;
            if (k.style.unityBackgroundImageTintColor.value != c) k.style.unityBackgroundImageTintColor = c;
        }

        // ------------------------------------------------------------------ kurulum

        VisualElement kremPara, kremArac, kremHiz, kremHaber, kremHarita, kremKarart, kremKasa, kremKasaAnim, kremHizli, kremOynat, kremDur, kremPayKutu;
        PazarPastasi kremPasta;
        Label kremPay, kremCevrim, kremGunKar, kremKar, kremItibar, kremSaatYazi, kremTarih, kremFatura, kremHaberRozet, kremHizYazi, kremGun;
        VisualElement kremKarOk, kremFaturaKutu;
        readonly Label[] kremAracSayi = new Label[3];
        readonly VisualElement[] kremAracSimge = new VisualElement[3];
        string kremFaturaIpucu;
        KremSaat kremSaat;
        bool kremHaberAcik, kremHaritaAcik;
        int kremKademe = -1;
        float kremDusBas = -9f;

        // Görünüm kapanırsa geri konacak elemanlar
        readonly List<(VisualElement e, VisualElement ust, int sira)> kremTasinan = new List<(VisualElement, VisualElement, int)>();

        void KremTasi(VisualElement e, VisualElement yeni, int sira = -1)
        {
            if (e == null) return;
            kremTasinan.Add((e, e.parent, e.parent != null ? e.parent.IndexOf(e) : 0));
            if (sira < 0 || sira >= yeni.childCount) yeni.Add(e); else yeni.Insert(sira, e);
        }

        static VisualElement KremDuz(VisualElement ust, string ad, params string[] siniflar)
        {
            var e = U.Gecirgen(ust, siniflar);
            var t = KremDoku("ic_" + ad);
            if (t != null) e.style.backgroundImage = new StyleBackground(t);
            e.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
            return e;
        }

        /// <summary>Krem HUD parçaları. UiKur'da UiHudV2Kur'dan sonra; krem kapalıysa hiçbir şey eklenmez.</summary>
        void UiKremKur()
        {
            if (kremPara != null) return;
            // Pencere açıkken harita kararır (tıklamayı tutmaz; HUD kararmanın üstünde)
            kremKarart = U.Gecirgen(katHud, "krem-karart");
            kremKarart.PlaceBehind(dockKok);   // harita yazılarının üstünde, menü ve kutuların altında

            // ---- kasa ve itibar
            kremPara = U.El(katHud, "krem-kutu", "krem-para");
            var kasa = U.El(kremPara, "krem-kasa");
            Ipucu(kasa, () => gKasa.ipucu());
            U.Tikla(kasa, () => { financePage = 0; SekmeyeGit(Tab.Finans); });
            kremKasa = U.Gecirgen(kasa, "krem-kasa-simge");
            kremKasaAnim = U.Gecirgen(kremKasa, "krem-kasa-anim");
            U.Goster(kremKasaAnim, false);
            kasaSimge = kremKasa;
            var ky = U.Gecirgen(kasa, "krem-kasa-yazi");
            KremTasi(v2Kasa, ky);
            v2Kasa.AddToClassList("krem-kasa-deger");
            // günlük kâr (7 günün ortalaması); altında, kasadan farklıysa harcanabilir para
            var gk = U.Tikla(U.El(ky, "krem-gun-kar"), () => SekmeyeGit(Tab.Istatistik));
            Ipucu(gk, () => gKar.ipucu());
            kremKarOk = K.Simge(gk, "yukari", 17f);
            kremGunKar = K.Yazi(gk, "", "k-orta");
            kremKar = K.Yazi(ky, "", "krem-kar");
            U.Gecirgen(kremPara, "krem-ayrac");
            var it = U.El(kremPara, "krem-itibar");
            Ipucu(it, gItibar.ipucu);
            V2Simge(it, "itibar", "krem-yildiz");
            kremItibar = U.Kalin(it, "", "krem-itibar-deger");

            // ---- araçlar, çevrimiçi kurye, pazar payı: tek kutu
            kremArac = U.El(katHud, "krem-kutu", "krem-arac");
            var gr = U.Tikla(U.El(kremArac, "krem-arac-grup"), () => SekmeyeGit(Tab.Kuryeler));
            Ipucu(gr, () => gKurye.ipucu());
            string[] adlar = { "ag_bisiklet", "motor", "ag_araba" };
            for (int i = 0; i < 3; i++)
            {
                var g = U.Gecirgen(gr, "krem-arac-oge");
                kremAracSimge[i] = V2Simge(g, adlar[i], "krem-arac-simge");
                kremAracSayi[i] = K.Yazi(g, "0", "k-orta", "krem-arac-sayi");
            }
            U.Gecirgen(kremArac, "krem-ayrac");
            var cv = U.Tikla(U.El(kremArac, "krem-arac-grup"), () => SekmeyeGit(Tab.Kuryeler));
            Ipucu(cv, () => gKurye.ipucu());
            K.Simge(cv, "tik", 23f);
            kremCevrim = K.Yazi(cv, "", "k-orta", "krem-arac-sayi");
            kremPayKutu = U.Tikla(U.El(kremArac, "krem-arac-grup", "krem-pay"), () => SekmeyeGit(Tab.Rakipler));
            Ipucu(kremPayKutu, PazarIpucu);
            U.Gecirgen(kremPayKutu, "krem-ayrac");
            kremPasta = new PazarPastasi(); kremPasta.AddToClassList("krem-pasta"); kremPayKutu.Add(kremPasta);
            kremPay = K.Yazi(kremPayKutu, "", "k-orta", "krem-arac-sayi");

            KremHedefKur();   // sol üst: en yakın hedef ve sıradaki alım (Krem/HudKrem.cs)

            // ---- saat
            kremSaat = new KremSaat();
            kremSaat.AddToClassList("krem-saat");
            katHud.Add(kremSaat);
            Ipucu(kremSaat, () => gZaman.ipucu() + (WeatherSystem.I != null ? "\n" + WeatherSystem.I.Name : ""));
            kremSaatYazi = U.Kalin(kremSaat, "", "krem-saat-yazi");
            kremTarih = K.Yazi(kremSaat, "", "k-soluk", "krem-tarih");
            kremFaturaKutu = U.Tikla(U.El(kremSaat, "krem-fatura"), () => FaturaKagidiniAc());
            Ipucu(kremFaturaKutu, () => kremFaturaIpucu);
            K.Simge(kremFaturaKutu, "fis", 20f);
            kremFatura = K.Yazi(kremFaturaKutu, "");

            // ---- hız: ayarlar, duraklat, normal, hızlı (her basışta bir kademe; 1–8 tuşları aynen çalışır)
            kremHiz = U.Gecirgen(katHud, "krem-hiz");
            foreach (var o in dockOgeleri)
                if (IsSettingsGroup(o.g))
                {
                    KremTasi(o.kok, kremHiz);
                    o.kok.AddToClassList("krem-daire");
                    KremDuz(o.kok, "ayar", "krem-daire-simge");
                }
            kremDur = KremDaire("duraklat_d", () => { if (GameClock.I != null) GameClock.I.Paused = !GameClock.I.Paused; }, Dil.L("Duraklat / devam (Boşluk)"));
            kremOynat = KremDaire("oynat_d", () => SetSpeed(1f), "1×");
            kremHizli = KremDaire("hizli_d", () =>
            {
                float s = GameClock.I != null ? GameClock.I.SpeedMultiplier : 1f;
                SetSpeed(s >= 31.5f || s < 1.5f ? 2f : s >= 15.5f ? 32f : s >= 7.5f ? 16f : s >= 3.5f ? 8f : 4f);
            }, "2× · 4× · 8× · 16× · 32×");
            kremHizYazi = U.Kalin(kremHizli, "", "krem-hiz-yazi");

            // ---- haberler ve harita
            kremHaber = KremRaf("haber", Dil.L("Haberler"), "krem-haber", () => kremHaberAcik = !kremHaberAcik);
            kremHaberRozet = U.Kalin(kremHaber, "", "krem-rozet");
            kremHarita = KremRaf("harita", Dil.L("Harita"), "krem-harita", () => { kremHaritaAcik = !kremHaritaAcik; if (!kremHaritaAcik) heatMenuOpen = false; });

            // ---- plaket: şirketin kurulumda seçilen arması (ustLogo, UiArma) ve şirketin günü
            kremGun = U.Kalin(ustMarka, "", "krem-plaket-alt");

            // ---- pencere: sekmeler başlık satırında, kapat düğmesinin solunda
            KremTasi(sekmeSerit, pencereBaslikSatir, pencereBaslikSatir.IndexOf(pencereSag));
        }

        VisualElement KremDaire(string simge, System.Action tik, string ipucu)
        {
            var e = U.Tikla(U.El(kremHiz, "krem-daire"), tik);
            KremDuz(e, simge, "krem-daire-simge");
            Ipucu(e, ipucu);
            return e;
        }

        VisualElement KremRaf(string simge, string ad, string sinif, System.Action tik)
        {
            var e = U.Tikla(U.El(katHud, "krem-raf", sinif), tik);
            var k = U.Gecirgen(e, "krem-kutu", "krem-raf-kutu");
            U.Kalin(k, ad, "krem-raf-yazi");
            V2Simge(e, simge, "krem-raf-simge");
            return e;
        }

        /// <summary>Kapat düğmesindeki ince çarpının yerine kalın krem çarpı.</summary>
        static void KremKapatSimgesi(VisualElement eski, bool krem)
        {
            var dg = eski?.parent;
            if (dg == null) return;
            VisualElement yeni = null;
            foreach (var c in dg.Children()) if (c.ClassListContains("krem-kapat")) yeni = c;
            if (yeni == null && krem) yeni = K.Simge(dg, "kapat", 29f, "krem-kapat");
            if (yeni != null) U.Goster(yeni, krem);
            U.Goster(eski, !krem);
        }

        /// <summary>Görünüm açılıp kapanınca: krem parçalar gösterilir / gizlenir, taşınan elemanlar yerine döner.</summary>
        void KremUygula(bool krem)
        {
            if (krem) UiKremKur();
            if (kremPara == null) return;
            KremKapatSimgesi(pencereKapatSimge, krem);
            KremKapatSimgesi(binaKapatSimge, krem);
            foreach (var e in new VisualElement[] { kremPara, kremArac, kremSaat, kremHiz, kremHaber, kremHarita, kremKarart, kremHedef, kremAlim }) U.Goster(e, krem);
            if (krem) { U.Goster(v2Durum, false); return; }
            for (int i = kremTasinan.Count - 1; i >= 0; i--)
            {
                var (e, ust, sira) = kremTasinan[i];
                if (ust != null) ust.Insert(Mathf.Min(sira, ust.childCount), e);
            }
            kremTasinan.Clear();
            foreach (var e in new VisualElement[] { kremPara, kremArac, kremSaat, kremHiz, kremHaber, kremHarita, kremKarart, kremGun, kremHedef, kremAlim }) e.RemoveFromHierarchy();
            foreach (var k in durumKok.Children()) k.style.visibility = StyleKeyword.Null;
            kremPara = null; kasaSimge = null; kremKademe = -1;
            pencereKok.style.left = StyleKeyword.Null; pencereKok.style.top = StyleKeyword.Null;
            U.Goster(v2Durum, HudV2);
        }

        // ------------------------------------------------------------------ yerleşim (her karede)

        /// <summary>Krem: sağdaki kartların (bina kartı, telefon) üst kenarı; öbür görünümlerde üst çubuğun altı.</summary>
        float SagKartUst => kremPara != null && OyunKrem ? 300f : TopBar + 14f;

        /// <summary>Krem: bildirim ve rehberin sağda geçemeyeceği yer (kasa kutusunun solu).</summary>
        float KremSag(float sag) => kremPara != null && OyunKrem && kremPara.worldBound.width > 1f ? Mathf.Min(sag, kremPara.worldBound.x - 12f) : sag;

        void KremYerlestir()
        {
            float sw = UiEkranGenisligi, sh = UiEkranYuksekligi;
            float dockH = V2Olcu(dockKok.layout.height, 106f), dockW = V2Olcu(dockKok.layout.width, 730f);
            v2PencereAlt = 18f + dockH + 38f;   // menü simgeleri tepsinin üstünden taşar
                        v2TelSigmaz = false;
            v2SagKartAlt = sh - 142f;
            bool sagKart = SagKartGenisligi > 0f;

            // pencere: ortada, kasa kutusunun altında
            U.Goster(kremKarart, panelOpen);
            if (panelOpen)
            {
                float w = KremPencereEn;
                float sol = Mathf.Round(Mathf.Max(12f, Mathf.Min((sw - w) / 2f, sw - 240f - w)));   // ortada, sağdaki saatin solunda
                if (Mathf.Abs(pencereKok.resolvedStyle.left - sol) > 0.5f || float.IsNaN(pencereKok.resolvedStyle.left)) pencereKok.style.left = sol;
                const float ust = 124f;
                pencereKok.style.top = ust;
                pencereKok.style.bottom = Mathf.Max(v2PencereAlt, sh - ust - 616f);   // çok yüksek ekranda uzamaz
            }
            // araç sayıları pencerenin altında kalmasın; sağdaki kart açılınca haberler kapanır
            U.Goster(kremArac, !panelOpen);
            U.Goster(kremHaber, !sagKart);

            // harita araçları: Harita düğmesinin solunda, yalnız açıkken
            bool arac = kremHaritaAcik && !panelOpen;
            U.Goster(aracKok, arac);
            U.Sinif(kremHarita, "acik", kremHaritaAcik);
            U.Sinif(kremHaber, "acik", kremHaberAcik);
            if (arac)
            {
                float bosSol = 18f + dockW + 12f, bosSag = sw - 18f - 190f;
                float bosW = Mathf.Round(Mathf.Max(120f, bosSag - bosSol));
                if (!(Mathf.Abs(aracKok.resolvedStyle.maxWidth.value - bosW) <= 0.5f)) aracKok.style.maxWidth = bosW;
                float aw = Mathf.Ceil(Mathf.Min(V2Olcu(aracKok.layout.width, 520f), bosW)), ah = Mathf.Ceil(V2Olcu(aracKok.layout.height, 46f));
                float x = Mathf.Round(bosSag - aw);
                if (!(Mathf.Abs(aracKok.resolvedStyle.left - x) <= 1.5f)) aracKok.style.left = x;
                aracKok.style.bottom = 22f;
                v2AracUst = sh - 22f - ah;
                if (heatMenuOpen && katmanMenu != null && katmanMenu.parent != null)
                {
                    var g3 = katmanMenu.parent.worldBound;
                    float alt = g3.yMax - aracKok.worldBound.y + 8f;
                    if (Mathf.Abs(katmanMenu.resolvedStyle.bottom - alt) > 0.5f) katmanMenu.style.bottom = alt;
                    float mw = V2Olcu(katmanMenu.layout.width, 236f), s = Mathf.Min(0f, sw - 18f - (g3.x + mw));
                    if (Mathf.Abs(katmanMenu.resolvedStyle.left - s) > 0.5f) katmanMenu.style.left = s;
                }
            }

            // haber sütunu: kartlar Haberler'in altında, son olaylar Harita'nın üstünde
            olayKok.style.right = 18f;
            olayKok.style.bottom = 142f;
            olayKok.style.visibility = Visibility.Visible;

            // mesajlar: menünün sağında
            bool mesaj = TabOpen(Tab.Mesajlar);
            U.Goster(v2Mesaj, mesaj);
            if (mesaj)
            {
                v2Mesaj.style.right = StyleKeyword.Auto;
                v2Mesaj.style.left = 18f + dockW + 14f;
                v2Mesaj.style.bottom = 24f;
            }
            U.Goster(v2Mesaj, mesaj && !arac);

            KremKasaAnim();
        }

        /// <summary>Durum kartlarının yeri (UiUstCubuk.DurumYenile çağırır). Kapalıyken yalnız acil (kırmızı) kartlar kalır.</summary>
        void KremDurumKartlari()
        {
            bool sagKart = SagKartGenisligi > 0f;
            kremHaberSayi = durumGoster.Count + uyarilar.Count;
            if (!kremHaberAcik) KremKartlariKisalt();   // en önemli iki kart (Krem/HudKrem.cs)
            bool gor = durumGoster.Count > 0 && !panelOpen && !sagKart;
            U.Goster(durumKok, gor);
            if (gor)
            {
                float sh = UiEkranYuksekligi;
                durumKok.style.top = 424f;
                durumKok.style.right = 18f;
                float taban = U.Gorunur(olayKok) && olayKok.layout.height > 1f ? sh - 142f - olayKok.layout.height : sh - 142f;
                durumKok.style.maxHeight = Mathf.Max(80f, taban - 424f - 10f);
            }
            durumlar.Esitle(durumGoster);
            if (!gor) return;
            // Sütuna sığmayan kart yarım kesilmesin: bütünüyle gizlenir (Haberler sayacında görünür)
            float sinir = durumKok.style.maxHeight.value.value;
            foreach (var k in durumKok.Children())
            {
                var v = k.layout.yMax > sinir + 1f ? Visibility.Hidden : Visibility.Visible;
                if (k.style.visibility != v) k.style.visibility = v;
            }
        }

        int kremHaberSayi;

        // ------------------------------------------------------------------ değerler (8 Hz)

        /// <summary>
        /// Domuzun çevresindeki para (0–6). 0: kasa boş ya da harcanabilir para ekside (yalnız fatura). Sınırlar € cinsinden:
        /// 250 · 1.000 · 5.000 · 25.000 · 100.000. Yalnız görüntü; oyunun hesabına girmez.
        /// </summary>
        static int KasaKademesi(long para, long harcanabilir)
        {
            if (para <= 0 || harcanabilir < 0) return 0;
            double e = para / (double)GameData.FtPerEuro;
            return e < 250 ? 1 : e < 1000 ? 2 : e < 5000 ? 3 : e < 25000 ? 4 : e < 100000 ? 5 : 6;
        }

        void KremDegerler()
        {
            var eco = EconomyManager.I;
            var clock = GameClock.I;
            var cm = CourierManager.I;
            if (eco == null || clock == null || cm == null) return;

            int kd = KasaKademesi(eco.money, eco.FreeCash);
            if (kd != kremKademe)
            {
                kremKademe = kd;
                var t = KremDoku("ic_kasa_" + kd);
                if (t != null) kremKasa.style.backgroundImage = new StyleBackground(t);
                kremKasa.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
            }
            long kar = Buyume.OrtalamaNet(7);
            // kasadan %1'den az farklıysa gösterilmez (ekside hep görünür)
            bool ayri = eco.FreeCash != eco.money && (eco.FreeCash < 0 || System.Math.Abs(eco.money - eco.FreeCash) * 100 >= System.Math.Abs(eco.money));
            U.Goster(kremKar, ayri);
            U.Sinif(kremPara, "uc", ayri);
            if (ayri)
            {
                U.Metin(kremKar, gKasa.alt.text);   // "harcanabilir ..."
                K.Ton(kremKar, eco.FreeCash < 0 ? "k-kotu" : "k-soluk");
            }
            K.SimgeAyarla(kremKarOk, kar < 0 ? "dusus" : "yukari");
            U.Metin(kremGunKar, Dil.F("{0}/gün", (kar >= 0 ? "+" : "−") + Ft(System.Math.Abs(kar))));
            K.Ton(kremGunKar, kar < 0 ? "k-kotu" : "k-iyi");
            U.Metin(kremCevrim, cm.OnlineCount + "/" + cm.Couriers.Count);
            K.Ton(kremCevrim, UpgradeManager.I != null && UpgradeManager.I.CourierCapFull ? "k-vur" : null);
            var rv = RivalCompany.I;
            U.Goster(kremPayKutu, rv != null);
            if (rv != null)
            {
                bool veri = rv.myDeliveriesLastWeek + rv.deliveriesLastWeek > 0;   // ilk hafta: Rakipler penceresi de "–" gösterir
                U.Metin(kremPay, veri ? $"%{rv.MarketShare * 100f:0}" : "–");
                v2PastaDilim.Clear();
                if (veri) foreach (var r in rv.Rakipler) if (!r.satinAlindi) v2PastaDilim.Add(new PazarPastasi.Dilim { renk = r.renk, oran = rv.PayiOf(r) });
                kremPasta.Ayarla(veri ? rv.MarketShare : -1f, CompanyProfile.Primary, veri ? v2PastaDilim : null);
            }

            float fark = ItibarFarki();
            U.Metin(kremItibar, CompanyProfile.Reputation.ToString("0.0"));
            U.Renk(kremItibar, fark < -0.01f ? V2KirmiziYazi : V2Murekkep);

            int b = 0, m = 0, a = 0;
            foreach (var c in cm.Couriers)
                if (c.vehicle == VehicleKind.Bisiklet) b++;
                else if (c.vehicle == VehicleKind.Araba) a++;
                else m++;
            U.Metin(kremAracSayi[0], b.ToString()); U.Metin(kremAracSayi[1], m.ToString()); U.Metin(kremAracSayi[2], a.ToString());
            foreach (var g in kremAracSimge) if (g != null && g.userData is string ad) KremRenk(g, ad);
            foreach (var o in dockOgeleri) if (o.disk3d != null && o.disk3d.userData is string ad) KremRenk(o.disk3d, ad);
            if (pencere3d.userData is string pad) KremRenk(pencere3d, pad);

            U.Metin(kremSaatYazi, $"{clock.Hour:00}:{clock.Minute:00}");
            U.Metin(kremTarih, clock.DayOfMonth + " " + KisaAy(clock.MonthName) + " · " + KisaGun(clock.DayName));   // havanın adı ipucunda
            kremSaat.Ayarla(DayNight.HourF, WeatherSystem.I != null ? WeatherSystem.I.Current : WeatherKind.Gunesli);
            var fat = Faturalar.I;
            var fs = fat != null && Faturalar.Etkin ? fat.Siradaki : null;
            U.Goster(kremFaturaKutu, fs != null);
            if (fs != null)
            {
                int gun = fat.KalanGun(fs);
                U.Metin(kremFatura, gun < 0 ? Dil.F("{0} gün gecikti", -gun) : Dil.F("{0} gün", gun));
                kremFaturaIpucu = fs.ad + " · " + Ft(fs.Kalan);
                K.Ton(kremFatura, gun <= 1 ? "k-kotu" : null);
            }
            U.Metin(kremGun, Dil.F("{0}. gün", clock.CompanyDay) + (U.Gorunur(gSeri.kok) ? " · " + Dil.L("Seri ") + gSeri.deger.text : ""));
            KremHedefYenile();

            bool dur = clock.Paused;
            float hiz = clock.SpeedMultiplier;
            bool hizli = !dur && hiz > 1.5f;
            U.Sinif(kremDur, "secili", dur);
            U.Sinif(kremOynat, "secili", !dur && !hizli);
            U.Sinif(kremHizli, "secili", hizli);
            U.Goster(kremHizYazi, hizli);
            if (hizli) U.Metin(kremHizYazi, hiz.ToString("0") + "×");

            U.Goster(kremHaberRozet, kremHaberSayi > 0);
            U.Metin(kremHaberRozet, kremHaberSayi.ToString());
        }

        /// <summary>Yarığa düşen altın (para kasaya varınca: ParaGuncelle kasaZiplama = 1) ve en üst kademede taşma döngüsü.</summary>
        void KremKasaAnim()
        {
            float now = Time.unscaledTime;
            if (kremKademe >= 6)
            {
                KremKare("tas_" + (int)(now * 14f) % 12, 6.54f, 15.45f, 72.15f);
                return;
            }
            if (kasaZiplama > 0.95f && now - kremDusBas > 0.7f) kremDusBas = now;
            int k = (int)((now - kremDusBas) * 18f);
            if (k < 0 || k > 10) { U.Goster(kremKasaAnim, false); return; }
            KremKare("dus_" + k, 34.95f, 8.68f, 28.86f);
        }

        void KremKare(string ad, float sol, float ust, float en)
        {
            var t = KremDoku(ad);
            U.Goster(kremKasaAnim, t != null);
            if (t == null || kremKasaAnim.style.backgroundImage.value.texture == t) return;
            kremKasaAnim.style.left = Length.Percent(sol);
            kremKasaAnim.style.top = Length.Percent(ust);
            kremKasaAnim.style.width = Length.Percent(en);
            kremKasaAnim.style.height = Length.Percent(en);
            kremKasaAnim.style.backgroundImage = new StyleBackground(t);
            kremKasaAnim.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
        }

        // ------------------------------------------------------------------ yuvarlak saat

        /// <summary>
        /// Saatin yüzü (Painter2D): üstte saate göre gökyüzü, güneş ya da ay ve bulut; altta günün geçen kısmını gösteren halka.
        /// Yazılar içindeki Label'larda.
        /// </summary>
        class KremSaat : VisualElement
        {
            float saat = 12f;
            WeatherKind hava;
            static readonly Color Krem = new Color32(247, 238, 219, 255), Murekkep = new Color32(43, 29, 58, 255),
                                  Sari = new Color32(255, 195, 31, 255), Bos = new Color32(221, 208, 179, 255);

            public KremSaat() { generateVisualContent += Ciz; }

            public void Ayarla(float s, WeatherKind h)
            {
                if (Mathf.Abs(s - saat) < 0.04f && h == hava) return;
                saat = s; hava = h;
                MarkDirtyRepaint();
            }

            static Color Gok(float s, WeatherKind h)
            {
                Color gunduz = new Color32(143, 203, 232, 255), gece = new Color32(47, 45, 92, 255), ufuk = new Color32(244, 160, 104, 255);
                Color c = s < 5f || s >= 21f ? gece
                        : s < 7f ? Color.Lerp(s < 6f ? gece : ufuk, s < 6f ? ufuk : gunduz, s < 6f ? s - 5f : s - 6f)
                        : s < 18f ? gunduz
                        : s < 19.5f ? Color.Lerp(gunduz, ufuk, (s - 18f) / 1.5f) : Color.Lerp(ufuk, gece, (s - 19.5f) / 1.5f);
                bool kapali = h == WeatherKind.Bulutlu || h == WeatherKind.Yagmurlu || h == WeatherKind.Karli || h == WeatherKind.Firtina;
                return kapali ? Color.Lerp(c, new Color32(150, 158, 178, 255), 0.5f) : c;
            }

            void Ciz(MeshGenerationContext ctx)
            {
                float w = contentRect.width, h = contentRect.height;
                if (w < 10f || h < 10f) return;
                var p = ctx.painter2D;
                float r = Mathf.Min(w, h - 6f) / 2f - 2f;
                var o = new Vector2(w / 2f, r + 2f);
                void Daire(Vector2 m, float y, Color c) { p.fillColor = c; p.BeginPath(); p.Arc(m, y, 0f, 360f); p.Fill(); }
                Daire(o + Vector2.up * 6f, r, new Color(0.169f, 0.114f, 0.227f, 0.55f));
                Daire(o, r, Murekkep);
                Daire(o, r - 3f, Krem);
                // gökyüzü: üst yay ve kirişi
                float g = r - 10f;
                p.fillColor = Gok(saat, hava);
                p.BeginPath(); p.Arc(o, g, 194f, 346f); p.ClosePath(); p.Fill();
                KremGokyuzu.Ciz(p, o, r, g, saat, hava, Gok(saat, hava));
                // gün halkası: 14 dilim, soldan sağa (alt yay); 24 saatin geçen kısmı dolu
                p.lineWidth = r * 0.10f;
                p.lineCap = LineCap.Butt;
                const int n = 14;
                int dolu = Mathf.RoundToInt(saat / 24f * n);
                for (int i = 0; i < n; i++)
                {
                    float a0 = 188f - i * 196f / n, a1 = a0 - 196f / n + 3f;
                    p.strokeColor = i < dolu ? Sari : Bos;
                    p.BeginPath(); p.Arc(o, r - 3f - r * 0.10f, a1, a0); p.Stroke();
                }
            }
        }
    }
}
