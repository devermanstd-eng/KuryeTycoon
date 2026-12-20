using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Haritanın üstünde beliren kartlar (UI Toolkit):
    ///  • Bildirimler (Toasts.cs'teki liste): haritanın görünen kısmının üst ortasında, birkaç saniye; tıklayınca kapanır.
    ///  • İlk gün rehberi (Tutorial.cs'teki adımlar): alt ortada kart; hedef menü sol çubukta (ya da penceredeki sekme) yanıp söner.
    /// (Eski IMGUI çizimleri 25.11'de silindi.)
    /// </summary>
    public partial class GameUI
    {
        // ------------------------------------------------------------------ bildirimler

        VisualElement bildirimKok;
        U.Liste<Toast, Toast, BildirimKart> bildirimler;

        class BildirimKart
        {
            public VisualElement kok, serit, simgeKutu, simge, kenar, yuz, simge3d;
            public Label bas, metin, saat;
            public ToastType tur = (ToastType)(-1);
            public bool v2;
            public string sonMetin;   // HUD v2: simge ve başlık metne göre seçilir; metin değişince yeniden
        }

        void UiBildirimKur()
        {
            bildirimKok = U.Gecirgen(katUst, "bildirimler");
            bildirimler = new U.Liste<Toast, Toast, BildirimKart>(bildirimKok, t => t, BildirimKartKur, k => k.kok, BildirimKartYenile);
        }

        BildirimKart BildirimKartKur(Toast t)
        {
            var k = new BildirimKart();
            k.kok = U.El(null, "bildirim");
            var tost = t;
            U.Tikla(k.kok, () =>
            {
                bool mesaj = tost.type == ToastType.Message;
                bool album = tost.album || UstalikAlbumu.BildirimMi(tost.text);   // u189: albüm ödülü bildirimi ödül duvarını açar
                toasts.Remove(tost);
                if (album) OdulDuvariAc();
                else if (mesaj && !(panelOpen && tab == Tab.Mesajlar)) OpenTab(Tab.Mesajlar);
            });
            // u191: fare üstündeyken bildirim kaybolmaz (okurken / tıklamaya giderken)
            k.kok.RegisterCallback<PointerEnterEvent>(_ => tost.uzerinde = true);
            k.kok.RegisterCallback<PointerLeaveEvent>(_ => { tost.uzerinde = false; tost.born = Mathf.Max(tost.born, Time.unscaledTime - tost.Life + 1.5f); });
            k.serit = U.Gecirgen(k.kok, "bildirim-serit");
            k.simgeKutu = U.Gecirgen(k.kok, "bildirim-simge-kutu");
            k.simge = U.Simge(k.simgeKutu, Icons.Kind.Star, Color.white, 20f);   // elle çizilmiş renkli simge
            var zemin = V2Zemin(k.kok, V2YayKart);   // HUD v2: krem zemin, kenar bildirimin renginde
            k.kenar = zemin.kenar;
            k.yuz = zemin.yuz;
            // HUD v2 (u112): düz simge yerine 3B simge, kartın sol kenarından biraz taşar
            k.simge3d = V2Simge(k.kok, "bil_uyari", "bildirim-3d", "v2-yalniz");
            k.v2 = !HudV2;
            var yazi = U.Gecirgen(k.kok, "bildirim-yazi");
            var basSatir = U.Gecirgen(yazi, "bildirim-bas-satir");
            k.bas = U.Kalin(basSatir, "", "minik", "bildirim-bas");
            U.Gecirgen(basSatir, "bosluk");
            var saatHap = U.Gecirgen(basSatir, "bildirim-saat-hap", "v2-yalniz");
            U.Simge(saatHap, Icons.Kind.Clock, new Color32(120, 112, 142, 255), 11f, "bildirim-saat-simge");
            k.saat = U.Kalin(saatHap, "", "bildirim-saat");
            k.metin = U.Yazi(yazi, "", "bildirim-metin");
            k.metin.enableRichText = true;
            return k;
        }

        static void ToastGorunumu(Toast t, out Color renk, out Icons.Kind simge, out string bas)
        {
            switch (t.type)
            {
                case ToastType.Good: renk = U.Iyi; simge = Icons.Kind.Star; bas = Dil.L("Harika"); break;
                case ToastType.Boost: renk = new Color(1f, 0.62f, 0.20f); simge = Icons.Kind.Bolt; bas = Dil.L("Boost"); break;
                case ToastType.Info:
                    renk = new Color(0.40f, 0.70f, 1f);
                    bool sehir = t.text.StartsWith(Dil.L("Şehir"));
                    simge = sehir ? Icons.Kind.Calendar : Icons.Kind.Clock;
                    bas = sehir ? Dil.L("Şehir") : Dil.L("İpucu");
                    break;
                case ToastType.Message: renk = new Color(0.55f, 0.85f, 0.65f); simge = Icons.Kind.Phone; bas = Dil.L("Kurye mesajı · tıkla"); break;
                default: renk = U.Kotu; simge = Icons.Kind.Warning; bas = Dil.L("Dikkat"); break;
            }
        }

        /// <summary>
        /// HUD v2 bildirim türü (u112): simge, başlık ve renk metne göre seçilir (Classify ile aynı anahtar sözcükler).
        /// Simgeler Resources/UI/Ikonlar/Hud3D/ic_*.png.
        /// </summary>
        static void V2BildirimGorunumu(Toast t, out string simge, out string bas, out Color renk)
        {
            string m = (t.text ?? "").ToLowerInvariant();
            bool V(string anahtar) { foreach (var x in Dil.Sozcukler(anahtar)) if (m.Contains(x)) return true; return false; }   // u165: sözcükler dil tablosundan
            switch (t.type)
            {
                case ToastType.Message:
                    simge = "mesaj"; bas = Dil.L("Kurye mesajı · tıkla"); renk = new Color32(31, 168, 140, 255); return;
                case ToastType.Info:
                    renk = new Color32(47, 134, 235, 255);
                    if (V("§bildirim-şehir: şehir etkinliği|şehir:")) { simge = "takvim"; bas = Dil.L("Şehir"); }
                    else { simge = "bil_ipucu"; bas = Dil.L("İpucu"); }
                    return;
                case ToastType.Boost:
                    renk = new Color32(240, 122, 26, 255);
                    if (V("§bildirim-hava: hava değişti") && WeatherSystem.I != null) { simge = V2HavaSimgesi(WeatherSystem.I.Current); bas = Dil.L("Hava değişti"); }
                    else { simge = "boost"; bas = Dil.L("Boost"); }
                    return;
                case ToastType.Good:
                    renk = new Color32(31, 158, 69, 255);
                    if (V("§bildirim-tebrik: kilometre taşı|ödül|hedef tamamlandı|rekor")) { simge = "bil_kupa"; bas = Dil.L("Tebrikler"); }
                    else if (V("§bildirim-yeni-kurye: ekibe katıldı")) { simge = "kurye"; bas = Dil.L("Yeni kurye"); }
                    else if (V("§bildirim-işletme: sözleşme|açıldı")) { simge = "isletme"; bas = Dil.L("Harika"); }
                    else { simge = "bil_onay"; bas = Dil.L("Harika"); }
                    return;
                default:
                    // u322: "İpucu: …" diye başlayan uyarı (öğle yoğunluğu yaklaşıyor) ipucu görünümünde: metninde "iptal" geçiyor
                    // diye kırmızı "İptal" bildirimi gibi çıkıyordu
                    if ((t.text ?? "").StartsWith(Dil.L("İpucu"), System.StringComparison.Ordinal))
                    {
                        renk = new Color32(232, 120, 20, 255); simge = "bil_ipucu"; bas = Dil.L("İpucu");
                        return;
                    }
                    renk = new Color32(229, 53, 43, 255);
                    if (V("§bildirim-iptal: iptal")) { simge = "bil_iptal"; bas = Dil.L("İptal"); }
                    else if (V("§bildirim-para: ceza|vergi|çalındı|iflas")) { simge = "fatura"; bas = Dil.L("Para"); }
                    else if (V("§bildirim-kurye: istifa|ayrıldı|hastalan")) { simge = "kurye"; bas = Dil.L("Kurye"); }
                    else if (V("§bildirim-rakip: rakip")) { simge = "pazar"; bas = Dil.L("Rakip"); }
                    else if (V("§bildirim-şikayet: yorum|şikayet")) { simge = "itibar_bos"; bas = Dil.L("Şikayet"); }
                    else { simge = "bil_uyari"; bas = Dil.L("Dikkat"); renk = new Color32(232, 120, 20, 255); }
                    return;
            }
        }

        static readonly System.Text.RegularExpressions.Regex V2SiparisRx =
            new System.Text.RegularExpressions.Regex(@"^#\d+(\s\([^)]*\))?");
        static readonly System.Text.RegularExpressions.Regex V2TutarRx =
            new System.Text.RegularExpressions.Regex(@"[+−-]?\d[\d.,]*\s?€");

        /// <summary>HUD v2: sipariş numarası ve dükkân adı ile tutarlar kalın.</summary>
        static string V2VurguluMetin(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            s = s.Replace("<", "‹");
            s = V2SiparisRx.Replace(s, x => "<b>" + x.Value + "</b>", 1);
            return V2TutarRx.Replace(s, x => "<b>" + x.Value + "</b>");
        }

        void BildirimKartYenile(BildirimKart k, Toast t)
        {
            if (HudV2 && (k.tur != t.type || k.v2 != HudV2 || !ReferenceEquals(k.sonMetin, t.text)))
            {
                k.tur = t.type;
                k.v2 = true;
                k.sonMetin = t.text;
                V2BildirimGorunumu(t, out var simge3d, out var bas3d, out var renk3d);
                V2Resim(k.simge3d, simge3d);
                U.Metin(k.bas, bas3d);
                U.Renk(k.bas, V2Koyu(renk3d));
                U.Zemin(k.kenar, V2Kenar(renk3d));
                // toon (main): düz lacivert yüz, türün renginden hafif ton; karanlık mod (u270): koyu yüz; yoksa krem
                var yuz = U.Toon ? Color.Lerp(U.PanelRengi, renk3d, 0.10f)
                        : V2Karanlik ? Color.Lerp(new Color32(32, 35, 48, 255), renk3d, 0.1f)
                        : Color.Lerp(new Color32(255, 250, 240, 255), renk3d, 0.07f);
                yuz.a = 1f;
                U.Zemin(k.yuz, yuz);
            }
            else if (!HudV2 && (k.tur != t.type || k.v2 != HudV2))
            {
                k.tur = t.type;
                k.v2 = HudV2;
                ToastGorunumu(t, out var renk, out var simge, out var bas);
                U.Zemin(k.serit, renk);
                U.Zemin(k.simgeKutu, U.A(renk, 0.2f));
                U.SimgeAyarla(k.simge, simge, renk);
                U.Metin(k.bas, bas);
                U.Renk(k.bas, k.v2 ? V2Koyu(renk) : U.Okunur(renk));
                U.Zemin(k.kenar, V2Kenar(renk));
            }
            string ek = t.count > 1 ? $"  (+{t.count - 1})" : "";
            U.Metin(k.metin, HudV2 ? V2VurguluMetin(t.text) + ek : t.text + ek);
            if (HudV2) U.Metin(k.saat, t.saat ?? "");
            // Belirme ve kaybolma: 0,25 sn'de gelir, son yarım saniyede söner
            if (t.uzerinde) t.born = Mathf.Max(t.born, Time.unscaledTime - 0.3f);   // u191: fare üstünde: tam görünür kalır
            float yas = Time.unscaledTime - t.born;
            float a = Mathf.Min(Mathf.Clamp01(yas / 0.25f), Mathf.Clamp01((t.Life - yas) / 0.5f));
            float kay = (1f - Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(yas / 0.25f))) * -16f;
            k.kok.style.opacity = a;
            k.kok.style.translate = new Translate(0, kay);
        }

        void UiBildirimYenile()
        {
            float now = Time.unscaledTime;
            toasts.RemoveAll(t => !t.uzerinde && now - t.born > t.Life);
            // Gelişim ağacı açıkken anlık bildirimler gösterilmez (ağacın üstüne biniyordu); bildirim geçmişinde kalırlar
            bool goster = toasts.Count > 0 && !AgacGorunur;
            U.Goster(bildirimKok, goster);
            if (!goster) { bildirimler.Esitle(toasts); return; }

            BildirimYeri(out float x, out float y, out float w);
            bildirimKok.style.left = x;
            bildirimKok.style.top = y;
            bildirimKok.style.width = w;
            bildirimler.Esitle(toasts);
        }

        const float BildirimEnAz = 300f, BildirimEnFazla = 460f, BildirimAra = 12f;

        /// <summary>
        /// Bildirimlerin yeri: haritanın görünen kısmında, hiçbir kutunun üstüne binmeyen ilk boş alan (16.11 akşam: telefon ya
        /// da bina kartı açılınca durum sütunu sola kayıyor, ortalanan bildirimler Haftalık hedefler'in üstüne biniyordu).
        ///  1. Üstte, Haftalık hedefler ile durum sütunu (yoksa sağdaki kart) arasında.
        ///  2. Sığmazsa Haftalık hedefler'in altında.
        ///  3. O da olmazsa durum sütununun altında.
        /// Sol sınır açık pencere (MapLeftGui), sağ sınır kurye telefonu / bina kartı (SagKartGenisligi).
        /// </summary>
        void BildirimYeri(out float x, out float y, out float w)
        {
            float sw = UiEkranGenisligi;
            float sol = MapLeftGui + BildirimAra;
            float sag = sw - SagKartGenisligi - BildirimAra;
            float ust = TopBar + BildirimAra;
            if (HudV2)
            {
                // v2: üstte çubuk yok. Rehber kartı üst ortada duruyorsa bildirimler onun altına iner.
                ust = Ucd ? UcdAlt + 10f : 14f;   // u273: üst çubuk düzeninde çubuğun altında
                if (panelOpen) sol = Mathf.Max(sol, WindowRect(UiEkranYuksekligi).xMax + BildirimAra);   // v2'de harita itilmez
                if (rehberKart != null && U.Gorunur(rehberKart) && rehberKart.worldBound.height > 1f) ust = rehberKart.worldBound.yMax + BildirimAra;
            }

            Rect durum = Rect.zero, hedef = Rect.zero;
            bool durumVar = durumKok != null && U.Gorunur(durumKok) && durumKok.childCount > 0 && durumKok.worldBound.width > 1f;
            if (durumVar) durum = durumKok.worldBound;
            // Hedef kutusu açık pencerenin altında kalmışsa (pencere üstünde) yok sayılır
            bool hedefVar = hedefKok != null && U.Gorunur(hedefKok) && hedefKok.worldBound.width > 1f && hedefKok.worldBound.xMax + BildirimAra > sol;
            if (hedefVar) hedef = hedefKok.worldBound;
            float durumSol = durumVar ? Mathf.Min(sag, durum.x - BildirimAra) : sag;

            // 1. Üstte, hedeflerin sağında
            float sol1 = hedefVar ? Mathf.Max(sol, hedef.xMax + BildirimAra) : sol;
            // u182: durum sütunu (sağdaki kartlar) açılıp kapandıkça ya da bina kartı açılınca bildirimler sağa sola kayıyordu.
            // Artık ekranın ortasına sabit: genişlik iki yandaki kutulara değmeyecek kadar daralır, orta nokta yerinde kalır.
            if (HudV2)
            {
                float orta = sw / 2f;
                float yari = Mathf.Min(BildirimEnFazla / 2f, orta - sol1, durumSol - orta);
                if (yari * 2f >= BildirimEnAz) { x = orta - yari; y = ust; w = yari * 2f; return; }
            }
            if (durumSol - sol1 >= BildirimEnAz) { Ortala(sol1, durumSol, ust, out x, out y, out w); return; }
            // 2. Hedeflerin altında (durum sütununun solunda)
            if (hedefVar && durumSol - sol >= BildirimEnAz) { Ortala(sol, durumSol, hedef.yMax + BildirimAra, out x, out y, out w); return; }
            // 3. Durum sütununun (ve hedeflerin) altında, sağdaki karta kadar
            float alt = ust;
            if (durumVar) alt = Mathf.Max(alt, durum.yMax + BildirimAra);
            if (hedefVar) alt = Mathf.Max(alt, hedef.yMax + BildirimAra);
            Ortala(sol, Mathf.Max(sol + 260f, sag), alt, out x, out y, out w);
        }

        static void Ortala(float sol, float sag, float ust, out float x, out float y, out float w)
        {
            w = Mathf.Clamp(sag - sol, 260f, BildirimEnFazla);
            x = sol + Mathf.Max(0f, (sag - sol - w) / 2f);
            y = ust;
        }

        // ------------------------------------------------------------------ ilk gün rehberi

        VisualElement rehberKart, rehberVurgu, rehberTikla, rehberResim;
        Label rehberBaslik, rehberAdim, rehberMetin, rehberTiklaYazi;
        Button rehberIleri, rehberKapat;
        int rehberGosterilen = -1;

        void UiRehberKur()
        {
            rehberVurgu = U.Gecirgen(katUst, "rehber-vurgu");
            rehberTikla = U.Gecirgen(katUst, "rehber-tikla");
            rehberTiklaYazi = U.Kalin(rehberTikla, Dil.L("← Tıkla"), "rehber-tikla-yazi");

            rehberKart = U.El(katUst, "rehber-kart");
            V2Zemin(rehberKart, V2YayPanel);   // HUD v2: krem zemin, turuncu kenar (HudV2.uss)
            rehberResim = U.Gecirgen(rehberKart, "rehber-resim");     // u101: maskot tilki (adımın görseli yoksa gizli)
            var ust = U.Gecirgen(rehberKart, "satir");
            ust.style.alignItems = Align.FlexStart;
            rehberBaslik = U.Kalin(ust, "", "rehber-baslik");
            rehberAdim = U.Yazi(ust, "", "minik", "soluk", "rehber-adim");
            rehberAdim.style.marginLeft = 8;
            rehberAdim.style.marginTop = 4;
            rehberMetin = U.Yazi(rehberKart, "", "rehber-metin");
            var alt = U.Gecirgen(rehberKart, "satir");
            alt.style.marginTop = 12;
            rehberIleri = U.Dugme(alt, "", () => deferred = () => Guide.I?.NextStep(TutorialSteps.Length), "ilk");
            rehberIleri.style.minWidth = 110;
            U.Gecirgen(alt, "bosluk");
            rehberKapat = U.Dugme(alt, Dil.L("Rehberi kapat"), () => deferred = () => Guide.I?.FinishTutorial(), "kucuk-dg");
            U.Goster(rehberVurgu, false);
            U.Goster(rehberTikla, false);
            U.Goster(rehberKart, false);
        }

        void UiRehberYenile()
        {
            bool gor = TutorialVisible;   // büyük kurye kartı açıksa perdesi rehberin üstünde
            U.Goster(rehberKart, gor);
            if (!gor)
            {
                U.Goster(rehberVurgu, false);
                U.Goster(rehberTikla, false);
                rehberGosterilen = -1;
                return;
            }

            int index = Mathf.Clamp(Guide.I.TutorialStep, 0, TutorialSteps.Length - 1);
            var st = TutorialSteps[index];
            if (index != rehberGosterilen)
            {
                rehberGosterilen = index;
                bool son = index == TutorialSteps.Length - 1;
                bool bekler = st.target != null || st.done != null;   // kendiliğinden geçen adım
                U.Metin(rehberBaslik, st.title);
                U.Metin(rehberAdim, Dil.F("Rehber {0}/{1}", index + 1, TutorialSteps.Length));
                U.Metin(rehberMetin, st.text);
                var doku = PlatformDuyurulari.Gorsel(st.gorsel);
                rehberResim.style.backgroundImage = doku != null ? new StyleBackground(doku) : new StyleBackground(StyleKeyword.None);
                U.Goster(rehberResim, doku != null);
                U.Sinif(rehberKart, "resimli", doku != null);
                rehberIleri.text = son ? Dil.L("Bitir") : (bekler ? Dil.L("Atla") : Dil.L("Devam"));
                U.Sinif(rehberIleri, "kucuk-dg", bekler);
                if (bekler || HudV2) { ZeminSil(rehberIleri); RenkSil(rehberIleri); }   // v2: sarı düğme HudV2.uss'ten
                else { U.Zemin(rehberIleri, UITheme.Accent); U.Renk(rehberIleri, UITheme.AccentText); }
                U.Goster(rehberKapat, !son);
            }
            RehberKartKonumu();

            // Hedef yanıp söner: doğru menü açıksa penceredeki sekme, değilse sol çubuktaki menü
            VisualElement hedef = null;
            bool dock = false;
            if (st.target != null && !(panelOpen && tab == st.target.Value))
            {
                var t = st.target.Value;
                int g = GroupIndexOf(t);
                if (panelOpen && GroupIndexOf(tab) == g)
                    foreach (var so in sekmeOgeleri)
                        if (so.t == t && U.Gorunur(so.l)) { hedef = so.l; break; }
                if (hedef == null)
                    foreach (var o in dockOgeleri)
                        if (o.g == g && U.Gorunur(o.kok)) { hedef = o.kok; dock = true; break; }
            }
            bool vr = hedef != null && hedef.worldBound.width > 1f;
            U.Goster(rehberVurgu, vr);
            U.Goster(rehberTikla, vr && dock && !panelOpen);
            if (!vr) return;

            var r = hedef.worldBound;
            float nabiz = 0.55f + 0.45f * Mathf.Sin(Time.unscaledTime * 5f);
            var renk = U.A(TutorialColor, nabiz);
            rehberVurgu.style.left = r.x - 3f;
            rehberVurgu.style.top = r.y - 3f;
            rehberVurgu.style.width = r.width + 6f;
            rehberVurgu.style.height = r.height + 6f;
            rehberVurgu.style.borderTopColor = rehberVurgu.style.borderBottomColor =
                rehberVurgu.style.borderLeftColor = rehberVurgu.style.borderRightColor = renk;
            if (U.Gorunur(rehberTikla))
            {
                // v2: menü alttaki tepside yan yana; "Tıkla" düğmenin üstünde durur (yanında komşu düğme var)
                U.Metin(rehberTiklaYazi, HudV2 ? Dil.L("▼ Tıkla") : Dil.L("← Tıkla"));
                rehberTikla.style.left = HudV2 ? r.center.x - 32f : r.xMax + 10f;
                rehberTikla.style.top = HudV2 ? r.y - 34f : r.center.y - 13f;
                U.Zemin(rehberTikla, U.A(TutorialColor, 0.85f + 0.15f * nabiz));
            }
        }

        /// <summary>Haritanın alt ortası (pencere ve lejantın sağı, olaylar kartının solu); sığmazsa olaylar kartının üstü.</summary>
        void RehberKartKonumu()
        {
            float sw = UiEkranGenisligi, sh = UiEkranYuksekligi;
            if (HudV2) { V2RehberKonumu(sw, sh); return; }
            if (rehberKart.style.top.keyword != StyleKeyword.Null) rehberKart.style.top = StyleKeyword.Null;
            float sol = Mathf.Max(MapLeftGui, panelOpen ? WindowRect(sh).xMax : DockW) + 12f;
            if (legendOpen) sol = Mathf.Max(sol, LegendRect(sh).xMax + 12f);
            bool olay = olayKok != null && U.Gorunur(olayKok) && olayKok.layout.width > 1f;
            float sag = olay ? olayKok.worldBound.x - 12f : sw - 12f;
            float x, alt;
            if (sag - sol >= TutorialW) { x = sol + (sag - sol - TutorialW) / 2f; alt = 54f; }
            else { x = sw - TutorialW - 12f; alt = olay ? sh - olayKok.worldBound.y + 12f : 54f; }
            rehberKart.style.left = x;
            rehberKart.style.bottom = alt;
        }
    }
}
