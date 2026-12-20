using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Haritanın üstündeki dünyaya bağlı yazılar UI Toolkit'te (25.11'e kadar OnGUI'deydi):
    ///  • Etiketler: kuryeler (araç simgesiyle), merkez ofis, dükkanlar, rakip kuryeler, robotlar, yer adları. Koyu mürekkep
    ///    rozetler; çakışmasınlar diye önem sırasıyla yerleşir (çakışan biraz kayar, yer yoksa gizlenir), önemli olan üstte.
    ///  • Uçan yazılar: teslimatta "+350 Ft", iptalde "İptal" (MapFx). Küçük rozet olarak belirir, yukarı süzülüp kaybolur.
    ///  • Şehir etkinliği işareti: etkinlik alanında nabız gibi atan halka, takvim noktası ve başlık.
    ///  • Lejant kutusu (harita araç çubuğundaki "Lejant") ve fotoğraf modu ipucu (F10).
    /// Katman: hud katmanının en altında ve harita alanına kırpılmış. Üst çubuk, menü, pencere, kurye telefonu, bina kartı,
    /// durum kartları ve bildirimler hep üstte kalır: IMGUI'de bu yazılar UI Toolkit'in üstüne çiziliyordu, altına girenler
    /// tek tek gizleniyordu. Seçili binanın işareti artık 3D seçim halkası (SecimHalkasi).
    /// Konumlar her karede, harita kamerası yerini aldıktan sonra yazılır (HaritaUstuSurucu: geç çalışan küçük bileşen).
    /// </summary>
    public partial class GameUI
    {
        VisualElement katEtiket, katEtkinlik, katEtiketYazi, katUcan, lejantKok, lejantMerkezRenk;
        Label fotoIpucu, etkinlikYazi;
        VisualElement etkinlikHalka, etkinlikNokta;
        Rect etiketAlani;

        class Etiket
        {
            public VisualElement kok, simge;
            public Label yazi;
            // u321: genişlik önbelleğinin anahtarı tür + metin (eskiden "Y|ad" gibi birleştirilmiş dizgi: her etiket için
            // karede iki kez yeni dizgi ayrılıyordu). tur: 0 düz, 1 simgeli, 2 yer adı; -1 henüz yazılmadı.
            public int tur = -1;
            public string metin;
            public Vector2 konum = new Vector2(float.NaN, float.NaN);
        }

        readonly List<Etiket> etiketler = new List<Etiket>();
        readonly List<Etiket> ucanlar = new List<Etiket>();
        /// <summary>Ekranda ölçülen genişlikler (bir kare sonra düzenden okunur). İlk karede tahmin kullanılır. u321: türe göre
        /// üç sözlük (düz, simgeli, yer adı), anahtar etiketin metni.</summary>
        readonly Dictionary<string, float>[] etiketGenislik =
        {
            new Dictionary<string, float>(), new Dictionary<string, float>(), new Dictionary<string, float>(),
        };
        /// <summary>u321: aynı karedeki kuryeleri saymak için (her karede yeni sözlük yerine).</summary>
        readonly Dictionary<Vector2Int, int> etiketYigin = new Dictionary<Vector2Int, int>();
        static readonly float[] EtiketKaymalari = { 0f, -19f, 19f, -38f, 38f };
        // u321: etiket alanının bu kadar dışına (arayüz birimi) kadar olan etiketler sıraya girer; daha uzaktakiler metinleri
        // kurulmadan ve çakışma testine girmeden elenir. Pay geniş tutuldu: ekranda (kısmen de olsa) görünen bir etiketin
        // yerini doğrudan etkileyebilecek her komşu sırada kalır (genişlik ≤ ~320, kayma ±38, yükseklik 18).
        const float EtiketPayX = 480f, EtiketPayY = 160f;

        // ------------------------------------------------------------------ kurulum

        /// <summary>UiKur'dan (kök ve katmanlar hazırken).</summary>
        void UiHaritaEtiketKur(VisualElement root)
        {
            katEtiket = U.Gecirgen(null, "harita-etiketler");
            katHud.Insert(0, katEtiket);                 // hud'ın en altında: bütün kutular üstünde kalır
            katEtkinlik = U.Gecirgen(katEtiket, "katman");
            katEtiketYazi = U.Gecirgen(katEtiket, "katman");
            katUcan = U.Gecirgen(katEtiket, "katman");   // uçan yazılar etiketlerin üstünde
            SokakKatmaniKur();                          // u188: sokak adları en altta

            etkinlikHalka = U.Gecirgen(katEtkinlik, "etkinlik-halka");
            etkinlikNokta = U.Gecirgen(katEtkinlik, "etkinlik-nokta");
            U.Simge(etkinlikNokta, Icons.Kind.Calendar, Color.white, 13f, "etkinlik-simge");
            etkinlikYazi = U.Kalin(katEtkinlik, "", "etkinlik-yazi");
            U.Goster(katEtkinlik, false);

            LejantKur();

            // Fotoğraf modunda arayüz (uiKok) gizli: ipucu kökte, her şeyin üstünde
            fotoIpucu = U.Yazi(root, Dil.L("Fotoğraf modu · F10 ya da Esc: arayüzü geri getir"), "foto-ipucu");
            U.Goster(fotoIpucu, false);

            var surucu = gameObject.GetComponent<HaritaUstuSurucu>();
            if (surucu == null) surucu = gameObject.AddComponent<HaritaUstuSurucu>();
            surucu.ui = this;
        }

        void LejantKur()
        {
            lejantKok = U.El(katHud, "lejant");
            lejantKok.style.bottom = 52f;            // araç çubuğunun üstünde (LegendRect ile aynı yer)
            U.Kalin(lejantKok, Dil.L("LEJANT"), "lejant-baslik");
            var ogeler = new List<(Color c, string t)>
            {
                (CityMap.RoadColor, Dil.L("Yol")),
                (CityMap.BridgeColor, Dil.L("Köprü (nehri sadece buradan geç)")),
                (CityMap.WaterColor, Dil.L("Nehir")),
                (CityMap.GrassColor, Dil.L("Park")),
                (CityMap.PlazaColor, Dil.L("Meydan")),
                (CityMap.LegendColor(Zone.OldTown), Dil.L("Eski şehir (3–5 kat)")),
                (CityMap.LegendColor(Zone.HighRise), Dil.L("Kule bloklar (7–12 kat, asansör)")),
                (CityMap.LegendColor(Zone.Houses), Dil.L("Bahçeli evler (1–2 kat)")),
                (CityMap.LegendColor(Zone.Mixed), Dil.L("Çarşı (3–6 kat)")),
                (CityMap.MallColor, Dil.L("AVM")),
                (CityMap.LegendColor(Zone.Campus), Dil.L("Kampüs (2–4 kat)")),
                (CityMap.LegendColor(Zone.Warehouse), Dil.L("Sanayi (1–2 kat)")),
                (CityMap.RailBedColor, Dil.L("Tren yolu")),
                (CompanyProfile.Primary, Dil.L("Merkez ofis")),
            };
            foreach (var (c, t) in ogeler)
            {
                var satir = U.El(lejantKok, "lejant-satir");
                var kare = U.El(satir, "lejant-renk");
                U.Zemin(kare, c);
                if (t == Dil.L("Merkez ofis")) lejantMerkezRenk = kare;
                U.Yazi(satir, t, "lejant-yazi");
            }
            U.Goster(lejantKok, false);
        }

        // ------------------------------------------------------------------ her kare

        /// <summary>HaritaUstuSurucu'dan, harita kamerası yerini aldıktan sonra.</summary>
        internal void HaritaUstuKareSonu()
        {
            SecimHalkasiGuncelle();
            if (!uiHazir || katEtiket == null) return;
            bool basladi = GameBootstrap.I != null && GameBootstrap.I.Started;

            U.Goster(fotoIpucu, basladi && fotoModu && Time.unscaledTime < fotoIpucuBitis);

            bool lejant = basladi && legendOpen && !AgacGorunur && !IceriBakis.Acik;
            U.Goster(lejantKok, lejant);
            if (lejant)
            {
                var r = LegendRect(UiEkranYuksekligi);
                if (Mathf.Abs(lejantKok.resolvedStyle.left - r.x) > 0.5f) lejantKok.style.left = r.x;
                lejantKok.style.bottom = HudV2 ? UiEkranYuksekligi - r.yMax : 52f;   // v2: ortadaki harita araçlarının üstünde (LegendRect)
                if (lejantMerkezRenk != null) U.Zemin(lejantMerkezRenk, CompanyProfile.Primary);
            }

            // Gelişim ağacı tam ekran açıkken harita yazıları çizilmez (arkada kalırdı)
            bool goster = basladi && !AgacGorunur && !IceriBakis.Acik && Camera.main != null && CityMap.I != null && CourierManager.I != null;
            U.Goster(katEtiket, goster);
            if (!goster) return;

            // Harita alanı: açık pencerenin sağı, üst çubuğun altı (yazılar pencerenin ve çubuğun altına taşmaz)
            float sw = UiEkranGenisligi, sh = UiEkranYuksekligi;
            float sol = Mathf.Max(MapLeftGui, panelOpen ? WindowRect(sh).xMax : 0f);
            var alan = new Rect(sol, TopBar, Mathf.Max(0f, sw - sol), Mathf.Max(0f, sh - TopBar));
            if (alan != etiketAlani)
            {
                etiketAlani = alan;
                katEtiket.style.left = alan.x;
                katEtiket.style.top = alan.y;
                katEtiket.style.width = alan.width;
                katEtiket.style.height = alan.height;
            }

            EtiketleriYerlestir();
            UcanYazilar();
            EtkinlikIsareti();
        }

        // ------------------------------------------------------------------ etiketler

        struct LabelReq { public Vector2 p; public string text; public Color color; public bool landmark; public Rect r; public bool skip; public bool hasIcon; public Icons.Kind icon; public bool onemli; public bool sirket; }
        readonly List<LabelReq> labelReqs = new List<LabelReq>();
        readonly List<Rect> labelPlaced = new List<Rect>();

        /// <summary>Etiketi sıraya koyar; icon verilirse yazının soluna simge çizilir (ör. kuryenin aracı).</summary>
        /// <param name="sirket">u317: oyuncunun kendi kuryesi: rozet şirket renginde (rakiplerin ve dükkanların arasında hemen seçilsin).</param>
        void QueueLabel(Camera cam, Vector3 world, string text, Color color, bool landmark = false, Icons.Kind? icon = null, bool onemli = false,
                        bool sirket = false)
        {
            if (EtiketYeri(cam, world, out var p)) EtiketEkle(p, text, color, landmark, icon, onemli, sirket);
        }

        /// <summary>
        /// u321: dünya noktasının arayüzdeki yeri. Kameranın arkasındaysa ya da etiket alanının (payla) dışındaysa false: çağıran
        /// etiketin metnini hiç kurmaz. Metni pahalı etiketlerde (dükkân, robot) önce bu sorulur.
        /// </summary>
        bool EtiketYeri(Camera cam, Vector3 world, out Vector2 p)
        {
            Vector3 sp = cam.WorldToScreenPoint(world);
            p = new Vector2(sp.x / uiScale, (Screen.height - sp.y) / uiScale);
            if (sp.z < 0f) return false;
            return p.x >= etiketAlani.xMin - EtiketPayX && p.x <= etiketAlani.xMax + EtiketPayX &&
                   p.y >= etiketAlani.yMin - EtiketPayY && p.y <= etiketAlani.yMax + EtiketPayY;
        }

        void EtiketEkle(Vector2 p, string text, Color color, bool landmark = false, Icons.Kind? icon = null, bool onemli = false, bool sirket = false)
        {
            labelReqs.Add(new LabelReq
            {
                p = p, text = text, color = color, landmark = landmark,
                hasIcon = icon.HasValue, icon = icon ?? Icons.Kind.Close, onemli = onemli, sirket = sirket
            });
        }

        /// <summary>
        /// Etiketler önem sırasına göre yerleştirilir: kuryeler, merkez ofis, dükkanlar, rakipler, yer adları. Çakışan etiket biraz
        /// yukarı/aşağı kaydırılır; yer yoksa gösterilmez (önemliler hep gösterilir). Önemli olan en üstte çizilir.
        /// </summary>
        void EtiketleriYerlestir()
        {
            var cam = Camera.main;
            labelReqs.Clear();
            float zoom = MapCamera.I != null ? MapCamera.I.Zoom : 1f;

            // 1) Kuryeler (aynı karedekiler üst üste dizilir). Kalabalık ekipte bütün şehre bakarken isim yazılmaz
            //    (sadece fare üstündeki / seçili kurye): etiketler birbirine girmesin
            var stack = etiketYigin;   // u321: yeniden kullanılan sözlük
            stack.Clear();
            bool kalabalik = CourierManager.I.Couriers.Count > 8 && zoom < 0.18f;
            foreach (var c in CourierManager.I.Couriers)
            {
                var key = Vector2Int.RoundToInt(c.Position);
                stack.TryGetValue(key, out int n);
                stack[key] = n + 1;
                bool hi = c == popupCourier || c == hoverCourier;
                if (kalabalik && !hi) continue;
                QueueLabel(cam, CityMap.ToWorld(c.Position) + CourierLabelOffset(n),
                    c.ShortName, hi ? new Color(1f, 0.85f, 0.2f) : Color.white, false, Icons.Of(c.vehicle), hi, !hi);
            }

            // 2) Merkez ofis
            float hqTop = BuildingTop(CityMap.I.HQTile);
            QueueLabel(cam, CityMap.ToWorld(CityMap.I.HQTile) + MapCamera.LabelOffset(0f, hqTop + 0.05f), CompanyProfile.Initial, CompanyProfile.Secondary, false, null, true);
            QueueLabel(cam, CityMap.ToWorld(CityMap.I.HQTile) + MapCamera.LabelOffset(-0.7f, hqTop + 0.35f), Dil.L("Merkez"), Color.white, false, null, true);

            // 3) Dükkanlar (uzaktayken sözleşmesizler gizlenir: harita kalabalık olmasın)
            foreach (var s in CityMap.I.Shops)
            {
                if (!CityMap.I.IsUnlocked(s.tile)) continue;
                if (!s.contracted && zoom < 0.3f && infoShop != s) continue;
                if (heatMode == HeatMode.DukkanKari && !s.contracted) continue;   // kârlılık katmanında yalnızca sözleşmeli dükkanlar
                // u321: önce yeri (iki dalda da aynı nokta); ekranın uzağındaki dükkânın yazısı kurulmaz
                if (!EtiketYeri(cam, CityMap.ToWorld(s.tile) + MapCamera.LabelOffset(0.7f, BuildingTop(s.tile) + 0.2f), out var dukkanYeri)) continue;
                if (ShopProfitLabel(s, out string karYazi, out Color karRenk))
                {
                    EtiketEkle(dukkanYeri, karYazi, karRenk);
                    continue;
                }
                bool batti = DukkanSagligi.Kapali(s);
                bool shopOpen = ShopHours.IsOpen(s.def) && !batti;
                // u317: anlaşmalı dükkânın adı şirket renginde (senin dükkânın; anlaşmasız yeşil "+ anlaş", kapalı gri)
                EtiketEkle(dukkanYeri,
                    batti ? s.Name + Dil.L(" · Kapandı") : (s.contracted ? s.Name : SozlesmesizEtiket(s)) + (shopOpen ? "" : Dil.L(" · Kapalı")),
                    !shopOpen ? new Color(0.55f, 0.55f, 0.6f) : s.contracted ? (Color)UITheme.Accent : AnlasRengi);
            }

            // 4) Rakip kuryeler: sadece çok yakındayken (u317: orta uzaklıkta onlarca "Turbo · …" yazısı kendi kuryelerini ve
            //    dükkanları bastırıyordu; renkli halkaları yazısız da görünür)
            if (RivalFleet.I != null && MapCamera.I != null && MapCamera.I.ShowModels && zoom >= 0.7f)
                foreach (var a in RivalFleet.I.Agents)
                    if (a != null && a.Visible)
                        QueueLabel(cam, CityMap.ToWorld(a.Position) + MapCamera.LabelOffset(0.5f, 0.55f), a.label,
                                   Color.Lerp(a.renk, Color.white, 0.4f));

            // 4b) Teslimat robotları: sadece yakındayken
            if (RobotFilo.I != null && MapCamera.I != null && MapCamera.I.ShowModels)
                foreach (var rb in RobotFilo.I.Robotlar)
                    if (rb.durum != RobotFilo.Durum.Bosta
                        && EtiketYeri(cam, CityMap.ToWorld(rb.pos) + MapCamera.LabelOffset(0.5f, 0.35f), out var robotYeri))   // u321
                        EtiketEkle(robotYeri, rb.order != null ? $"{rb.Ad} · #{rb.order.id}" : rb.Ad, RobotFilo.RobotHalka);

            // 5) Yer adları: kilitli bölgedekiler soluk
            if (ShowLandmarks)
                foreach (var lm in CityMap.Landmarks)
                {
                    if (!EtiketYeri(cam, CityMap.ToWorld(lm.pos) + MapCamera.LabelOffset(0f, 0.05f), out var adYeri)) continue;   // u321
                    bool open = CityMap.I.IsUnlocked(Vector2Int.RoundToInt(lm.pos));
                    var c = open ? lm.color : UITheme.WithAlpha(lm.color, 0.45f);
                    EtiketEkle(adYeri, lm.name, c, true);
                }

            // Yerleştir. Haritanın üstündeki kutular (olaylar, hedefler, araç çubuğu, telefon, bina kartı...) dolu sayılır:
            // etiket önce onların yanına kaymayı dener (kutunun altında kalan etiket zaten görünmez).
            labelPlaced.Clear();
            UiHaritaUstuDolu(labelPlaced);
            float[] shifts = EtiketKaymalari;   // u321: her karede yeni dizi yerine
            for (int i = 0; i < labelReqs.Count; i++)
            {
                var q = labelReqs[i];
                float tw = Genislik(q);
                var baseR = new Rect(q.p.x - tw / 2f, q.p.y - 9f, tw, 18f);
                q.r = baseR;
                q.skip = false;
                bool ok = false;
                int deneme = q.landmark ? 1 : shifts.Length;
                for (int k = 0; k < deneme; k++)
                {
                    var r = new Rect(baseR.x, baseR.y + shifts[k], baseR.width, baseR.height);
                    bool hit = false;
                    foreach (var o in labelPlaced) if (o.Overlaps(r)) { hit = true; break; }
                    if (!hit) { q.r = r; ok = true; break; }
                }
                if (!ok && !q.onemli) q.skip = true;   // yer yoksa çizilmez (üst üste binen etiket okunmuyor)
                if (!q.skip) labelPlaced.Add(q.r);
                labelReqs[i] = q;
            }

            SokakAdlariYerlestir(cam);   // u188: öteki etiketlerin yerini dolu sayar

            // Önemsizden önemliye: sonraki eleman üstte çizilir, kuryeler en üstte kalsın
            int kullanilan = 0;
            for (int i = labelReqs.Count - 1; i >= 0; i--)
            {
                var q = labelReqs[i];
                if (q.skip) continue;
                var e = kullanilan < etiketler.Count ? etiketler[kullanilan] : YeniEtiket(katEtiketYazi, etiketler);
                kullanilan++;
                EtiketYaz(e, q);
            }
            for (int i = kullanilan; i < etiketler.Count; i++) U.Goster(etiketler[i].kok, false);
        }

        /// <summary>u321: genişlik önbelleğindeki tür (eski anahtar önekleri: 2 "Y|" yer adı, 1 "S|" simgeli, 0 "E|" düz).</summary>
        static int EtiketTuru(in LabelReq q) => q.landmark ? 2 : q.hasIcon ? 1 : 0;

        /// <summary>Etiketin genişliği: daha önce ekranda ölçüldüyse o, yoksa harf sayısından tahmin.</summary>
        float Genislik(in LabelReq q)
        {
            if (etiketGenislik[EtiketTuru(q)].TryGetValue(q.text, out float w)) return w;
            return q.landmark ? q.text.Length * 7.4f + 6f : q.text.Length * 6.6f + 14f + (q.hasIcon ? 18f : 0f);
        }

        static Etiket YeniEtiket(VisualElement ust, List<Etiket> liste)
        {
            var e = new Etiket();
            e.kok = U.Gecirgen(ust, "harita-etiket");
            e.simge = U.Simge(e.kok, Icons.Kind.Close, Color.white, 13f, "harita-etiket-simge");
            e.yazi = U.Kalin(e.kok, "", "harita-etiket-yazi");
            liste.Add(e);
            return e;
        }

        // u128: sözleşmesiz dükkan haritada fark edilsin (eskiden soluk gri "(sözleşmesiz)"): yeşil "+ anlaş" ve bedeli; tıklayınca bina
        // kartı, anlaşma en üstte
        static readonly Color AnlasRengi = new Color(0.55f, 0.95f, 0.55f);
        static string SozlesmesizEtiket(Shop s) =>
            s.Name + (s.def.contractCost > 0 ? Dil.F(" · + anlaş ({0})", GameData.Ft(s.def.contractCost)) : Dil.L(" · + anlaş (ücretsiz)"));

        void EtiketYaz(Etiket e, in LabelReq q)
        {
            // Önceki yazının genişliğini sakla (düzen bir önceki karede hesaplandı)
            OlcuSakla(e);
            int tur = EtiketTuru(q);
            if (e.tur != tur || e.metin != q.text)   // u321: (tür, metin) eski birleşik anahtarla aynı ayrım
            {
                e.tur = tur;
                e.metin = q.text;
                U.Metin(e.yazi, q.text);
                U.Sinif(e.kok, "yer-adi", q.landmark);
                U.Goster(e.simge, q.hasIcon);
            }
            if (q.hasIcon) U.SimgeAyarla(e.simge, q.icon, q.color);
            // u317: kendi kuryen şirket rengi rozette (yazı okunur renkte); öbürleri temanın rozetinde
            if (q.sirket)
            {
                U.Zemin(e.kok, UITheme.Accent);
                U.Renk(e.yazi, UITheme.AccentText);
            }
            else
            {
                if (e.kok.style.backgroundColor.keyword != StyleKeyword.Null) e.kok.style.backgroundColor = StyleKeyword.Null;
                U.Renk(e.yazi, q.landmark ? q.color : U.Okunur(q.color));
            }
            U.Sinif(e.kok, "onemli", q.onemli && !q.landmark);
            Konum(e, new Vector2(q.r.x - etiketAlani.x, q.r.y - etiketAlani.y + (q.landmark ? -2f : 0f)));
            U.Goster(e.kok, true);
        }

        void OlcuSakla(Etiket e)
        {
            if (e.tur < 0 || e.metin == null || !U.Gorunur(e.kok)) return;
            float w = e.kok.resolvedStyle.width;
            if (w > 1f && !float.IsNaN(w)) etiketGenislik[e.tur][e.metin] = w;
            // uzun oyunda sınırsız büyümesin (dükkan kârı yazıları değişir)
            if (etiketGenislik[0].Count + etiketGenislik[1].Count + etiketGenislik[2].Count > 4000)
                foreach (var sozluk in etiketGenislik) sozluk.Clear();
        }

        static void Konum(Etiket e, Vector2 p)
        {
            if (Mathf.Abs(p.x - e.konum.x) < 0.25f && Mathf.Abs(p.y - e.konum.y) < 0.25f) return;
            e.konum = p;
            e.kok.style.translate = new Translate(p.x, p.y);
        }

        // ------------------------------------------------------------------ uçan yazılar

        /// <summary>Uçan yazılar: küçük rozet olarak belirir, yukarı süzülür ve kaybolur (gerçek zaman, oyun hızından bağımsız).</summary>
        void UcanYazilar()
        {
            var pops = MapFx.Pops;
            float now = Time.unscaledTime;
            // u321: RemoveAll(lambda) her karede kapanış + temsilci ayırıyordu; sondan başa silmek aynı sonucu verir (sıra korunur)
            for (int i = pops.Count - 1; i >= 0; i--)
                if (now - pops[i].born > MapFx.Life) pops.RemoveAt(i);
            int kullanilan = 0;
            var cam = Camera.main;
            ucanYerler.Clear();
            if (ShowPopsSetting && cam != null)
                foreach (var p in pops)
                {
                    float age = now - p.born;
                    var world = CityMap.ToWorld(p.tile) + MapCamera.LabelOffset(0.4f, BuildingTop(p.tile) + 0.3f);
                    Vector3 sp = cam.WorldToScreenPoint(world);
                    if (sp.z < 0f) continue;
                    float x = sp.x / uiScale - etiketAlani.x;
                    float y = (Screen.height - sp.y) / uiScale - age * 26f - etiketAlani.y;
                    // u182: ekranın dışında (ör. haritanın altında, görünmeyen bölgede) teslim edilen siparişlerin yazıları
                    // çizilmez. Eskiden çiziliyordu ve çakışma itmesi onları üst üste yığıp ekranın altından yukarı taşıyordu.
                    if (x < -80f || x > etiketAlani.width + 80f || y < -40f || y > etiketAlani.height + 10f) continue;
                    float a = 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(MapFx.Life * 0.45f, MapFx.Life, age));
                    var e = kullanilan < ucanlar.Count ? ucanlar[kullanilan] : YeniUcan();
                    kullanilan++;
                    U.Metin(e.yazi, p.text);
                    var renk = p.color;
                    renk.a = 1f;
                    // u178: v2'de oyunsu rozet: para simgesi + kalın yazı; türü (kâr / büyük kâr / zarar, iptal) zemin rengini seçer
                    bool para = p.text.IndexOf('€') >= 0;
                    bool kotu = p.color == MapFx.Bad, altin = p.color == MapFx.Altin;
                    U.Sinif(e.kok, "kar", !kotu && !altin);
                    U.Sinif(e.kok, "altin", altin);
                    U.Sinif(e.kok, "kotu", kotu);
                    U.Sinif(e.kok, "parasiz", !para);
                    if (HudV2) U.Renk(e.yazi, kotu ? UcanKotu : altin ? UcanAltin : UcanKar);
                    else U.Renk(e.yazi, U.Acik ? U.Okunur(renk) : renk);
                    float w = e.kok.resolvedStyle.width, h = e.kok.resolvedStyle.height;
                    if (!(w > 1f)) w = p.text.Length * 7.6f + 16f;
                    if (!(h > 1f)) h = 22f;
                    // u180: ekranda başka rozetin üstüne düşerse onun üstüne it (eskiler yerinde kalır, yeni olan yukarı kayar)
                    var r = new Rect(x - w / 2f, y - h / 2f, w, h);
                    for (int deneme = 0; deneme < 8; deneme++)
                    {
                        bool cakisti = false;
                        foreach (var o in ucanYerler)
                            if (r.xMin < o.xMax + 2f && r.xMax > o.xMin - 2f && r.yMin < o.yMax + 2f && r.yMax > o.yMin - 2f)
                            {
                                r.y = o.yMin - h - 3f;
                                cakisti = true;
                            }
                        if (!cakisti) break;
                    }
                    // u183: güvenlik: fazla yukarı itilen yazı gösterilmez, sütun gibi uzamasın (bölge sınırı MapFx.Secerek'te)
                    if (r.center.y < y - (h + 3f) * (MapFx.BolgedeEnFazla + 0.5f) || r.yMax < 0f) { U.Goster(e.kok, false); continue; }
                    ucanYerler.Add(r);
                    Konum(e, r.position);
                    float s = Mathf.Lerp(0.82f, 1f, Mathf.SmoothStep(0f, 1f, age / 0.16f));   // belirirken hafifçe büyür
                    e.kok.style.scale = new Scale(new Vector3(s, s, 1f));
                    e.kok.style.opacity = a;
                    U.Goster(e.kok, true);
                }
            for (int i = kullanilan; i < ucanlar.Count; i++) U.Goster(ucanlar[i].kok, false);
        }

        readonly List<Rect> ucanYerler = new List<Rect>();
        static readonly Color UcanKar = new Color32(120, 236, 112, 255);
        static readonly Color UcanAltin = new Color32(255, 214, 64, 255);
        static readonly Color UcanKotu = new Color32(255, 104, 88, 255);

        Etiket YeniUcan()
        {
            var e = new Etiket();
            e.kok = U.Gecirgen(katUcan, "ucan-yazi");
            // u178: rozetin solunda küçük altın para (yalnız v2; yazı tura parasının ön yüzü)
            e.simge = U.Gecirgen(e.kok, "ucan-para");
            var doku = Resources.Load<Texture2D>("UI/YaziTura/para_00");
            if (doku != null) e.simge.style.backgroundImage = new StyleBackground(doku);
            e.yazi = U.Kalin(e.kok, "", "ucan-yazi-metin");
            ucanlar.Add(e);
            return e;
        }

        // ------------------------------------------------------------------ şehir etkinliği

        void EtkinlikIsareti()
        {
            var ce = CityEvents.I;
            var e = ce != null ? ce.ActiveNow : null;
            var cam = Camera.main;
            bool gorunur = e != null && e.HasSpot && cam != null && !IceriBakis.Acik && CityMap.I.IsUnlocked(e.Spot);
            U.Goster(katEtkinlik, gorunur);
            if (!gorunur) return;

            float pulse = 0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 3f);
            var col = new Color(0.40f, 0.70f, 1f);
            var c = ToGui(cam, CityMap.ToWorld(e.Spot)) - etiketAlani.position;
            var kenar = ToGui(cam, CityMap.ToWorld(e.Spot) + new Vector3(e.spotRadius, 0f, 0f)) - etiketAlani.position;
            float rad = Mathf.Max(18f, Vector2.Distance(c, kenar));

            etkinlikHalka.style.width = rad * 2f;
            etkinlikHalka.style.height = rad * 2f;
            etkinlikHalka.style.borderTopLeftRadius = etkinlikHalka.style.borderTopRightRadius =
                etkinlikHalka.style.borderBottomLeftRadius = etkinlikHalka.style.borderBottomRightRadius = rad;
            var halkaRenk = U.A(col, 0.35f + pulse * 0.3f);
            etkinlikHalka.style.borderTopColor = etkinlikHalka.style.borderBottomColor =
                etkinlikHalka.style.borderLeftColor = etkinlikHalka.style.borderRightColor = halkaRenk;
            etkinlikHalka.style.translate = new Translate(c.x - rad, c.y - rad);

            float d = 16f + pulse * 4f;
            etkinlikNokta.style.width = d;
            etkinlikNokta.style.height = d;
            etkinlikNokta.style.borderTopLeftRadius = etkinlikNokta.style.borderTopRightRadius =
                etkinlikNokta.style.borderBottomLeftRadius = etkinlikNokta.style.borderBottomRightRadius = d / 2f;
            etkinlikNokta.style.translate = new Translate(c.x - d / 2f, c.y - d / 2f);

            U.Metin(etkinlikYazi, e.title);
            float w = etkinlikYazi.resolvedStyle.width;
            if (!(w > 1f)) w = e.title.Length * 6.6f + 18f;
            etkinlikYazi.style.translate = new Translate(c.x - w / 2f, c.y - d / 2f - 26f);
        }

        // ------------------------------------------------------------------ seçim halkası

        /// <summary>Haritada tıklanan kurye, dükkan ya da binanın altındaki 3D halka (eski IMGUI işaretinin yerine).</summary>
        void SecimHalkasiGuncelle()
        {
            bool basladi = GameBootstrap.I != null && GameBootstrap.I.Started;
            if (!basladi || fotoModu || AgacGorunur || IceriBakis.Acik || CityMap.I == null) { SecimHalkasi.Gizle(); return; }
            var mc = MapCamera.I;
            bool yakin = mc != null && mc.ShowModels;
            if (popupCourier != null)
            {
                SecimHalkasi.Goster(popupCourier.Position, yakin ? 0.17f : 0.34f);
                return;
            }
            if (InfoOpen)
            {
                var t = infoShop != null ? infoShop.tile : infoTile;
                SecimHalkasi.Goster(new Vector2(t.x, t.y), 0.62f);
                return;
            }
            SecimHalkasi.Gizle();
        }
    }

    /// <summary>
    /// Harita üstü yazıların konumu kamera hareket ettikten sonra yazılsın diye geç çalışan küçük bileşen (MapCamera da
    /// LateUpdate'te; ikisinin sırası belirsizdi, yazılar kaydırırken bir kare geriden geliyordu).
    /// </summary>
    [DefaultExecutionOrder(100)]
    public class HaritaUstuSurucu : MonoBehaviour
    {
        public GameUI ui;

        void LateUpdate()
        {
            if (ui == null) return;
            long t0 = SimOlcum.Basla();   // u133
            try { ui.HaritaUstuKareSonu(); }
            catch (System.Exception ex) { Debug.LogException(ex); }
            SimOlcum.Bitir(SimOlcum.Bolum.Etiket, t0);
        }
    }
}
