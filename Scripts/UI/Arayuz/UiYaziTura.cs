using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u172: "Çift ya da hiç" yazı turası, ekranda gerçekten atılır (Bills Must Be Paid'deki gibi).
    /// Ekran kararır, para alttan havaya fırlar, dönerek yükselir, yavaşlayarak iner, yere vurup sekip durur ve yazı ya da tura
    /// yüzü görünür. Sonra "YAZI! +X" ya da "TURA… −X" yazar; para (Faturalar.KumarSonucu) o anda işlenir, ardından sonuç kartı gelir.
    /// Kareler: Resources/UI/YaziTura/para_00..23.png (Blender: Kurye Tycoon > Blender > Yazı tura parasını üret; kare 0 yazı,
    /// kare 12 tura). Kareler yoksa altın daire ve "1 €" / yıldız ile çizilen yedek para döner (dikey ölçek = |cos açı|).
    /// Para yere düştükten sonra tıklamak beklemeyi kısaltır. Süreler gerçek zamanlı (oyun hızından bağımsız).
    /// </summary>
    public partial class GameUI
    {
        const int YtKare = 24;
        const float YtAtis = 2.1f, YtSekme = 0.35f, YtBekle = 1.6f;   // havada, sekme, sonucu gösterme (sn)
        const int YtTurSayisi = 7;                                     // havada tam dönüş sayısı

        VisualElement ytPerde, ytKarart, ytPara, ytYedek, ytGolge;
        Label ytYedekYazi, ytSonuc, ytAlt;
        Texture2D[] ytKareler;
        bool ytKareYuklendi;
        bool ytAktif, ytSonucVar, ytIslendi;
        bool ytKazandi;
        long ytBahis;
        float ytBaslangic, ytSonTik;
        Action ytBitince;

        void UiYaziTuraKur(VisualElement root)
        {
            ytPerde = new VisualElement { name = "yazitura" };
            ytPerde.style.position = Position.Absolute;
            ytPerde.style.left = 0; ytPerde.style.top = 0; ytPerde.style.right = 0; ytPerde.style.bottom = 0;
            ytPerde.style.alignItems = Align.Center;
            ytPerde.style.justifyContent = Justify.Center;
            ytPerde.pickingMode = PickingMode.Position;   // açıkken arkadaki arayüz tıklanmaz
            ytPerde.RegisterCallback<PointerDownEvent>(_ => YaziTuraTikla());
            root.Add(ytPerde);

            // Karartma: ayrı katman, rengi USS ".perde"den; sadece opaklığı değişir
            ytKarart = new VisualElement();
            ytKarart.AddToClassList("perde");
            ytKarart.style.backgroundColor = new Color(0.03f, 0.04f, 0.08f, 0.7f);
            ytKarart.style.opacity = 0f;
            ytKarart.pickingMode = PickingMode.Ignore;
            ytPerde.Add(ytKarart);

            // Sahne: paranın uçtuğu dikey alan (ortada)
            var sahne = new VisualElement();
            sahne.style.width = 420; sahne.style.height = 520;
            sahne.pickingMode = PickingMode.Ignore;
            ytPerde.Add(sahne);

            ytGolge = new VisualElement();
            ytGolge.style.position = Position.Absolute;
            ytGolge.style.width = 150; ytGolge.style.height = 26;
            ytGolge.style.left = 135; ytGolge.style.top = 392;
            YtYuvarla(ytGolge, 75);
            ytGolge.style.backgroundColor = new Color(0f, 0f, 0f, 0.35f);
            ytGolge.pickingMode = PickingMode.Ignore;
            sahne.Add(ytGolge);

            ytPara = new VisualElement();
            ytPara.style.position = Position.Absolute;
            ytPara.style.width = 180; ytPara.style.height = 180;
            ytPara.style.left = 120; ytPara.style.top = 230;
            ytPara.pickingMode = PickingMode.Ignore;
            sahne.Add(ytPara);

            // Yedek para (Blender kareleri yoksa): altın daire, kalın kenar, ortada yazı
            ytYedek = new VisualElement();
            ytYedek.style.position = Position.Absolute;
            ytYedek.style.left = 0; ytYedek.style.top = 0; ytYedek.style.right = 0; ytYedek.style.bottom = 0;
            YtYuvarla(ytYedek, 90);
            ytYedek.style.backgroundColor = new Color(0.98f, 0.74f, 0.12f);
            var kenar = new Color(0.85f, 0.55f, 0.03f);
            ytYedek.style.borderTopWidth = 9; ytYedek.style.borderBottomWidth = 9; ytYedek.style.borderLeftWidth = 9; ytYedek.style.borderRightWidth = 9;
            ytYedek.style.borderTopColor = kenar; ytYedek.style.borderBottomColor = kenar; ytYedek.style.borderLeftColor = kenar; ytYedek.style.borderRightColor = kenar;
            ytYedek.style.alignItems = Align.Center;
            ytYedek.style.justifyContent = Justify.Center;
            ytYedek.pickingMode = PickingMode.Ignore;
            ytYedekYazi = new Label("1 €");   // dil:yok (para yüzü)
            ytYedekYazi.style.fontSize = 64;
            ytYedekYazi.style.unityFontStyleAndWeight = FontStyle.Bold;
            ytYedekYazi.style.color = new Color(1f, 0.93f, 0.55f);
            ytYedekYazi.pickingMode = PickingMode.Ignore;
            ytYedek.Add(ytYedekYazi);
            ytPara.Add(ytYedek);

            ytSonuc = new Label("");
            ytSonuc.style.position = Position.Absolute;
            ytSonuc.style.left = 0; ytSonuc.style.right = 0; ytSonuc.style.top = 20;
            ytSonuc.style.unityTextAlign = TextAnchor.MiddleCenter;
            ytSonuc.style.fontSize = 54;
            ytSonuc.style.unityFontStyleAndWeight = FontStyle.Bold;
            ytSonuc.pickingMode = PickingMode.Ignore;
            sahne.Add(ytSonuc);

            ytAlt = new Label("");
            ytAlt.style.position = Position.Absolute;
            ytAlt.style.left = 0; ytAlt.style.right = 0; ytAlt.style.top = 440;
            ytAlt.style.unityTextAlign = TextAnchor.MiddleCenter;
            ytAlt.style.fontSize = 18;
            ytAlt.style.color = new Color(1f, 1f, 1f, 0.75f);
            ytAlt.pickingMode = PickingMode.Ignore;
            sahne.Add(ytAlt);

            ytPerde.style.display = DisplayStyle.None;
            Faturalar.YaziTuraGoster = YaziTuraBaslat;
        }

        static void YtYuvarla(VisualElement e, float r)
        {
            e.style.borderTopLeftRadius = r; e.style.borderTopRightRadius = r;
            e.style.borderBottomLeftRadius = r; e.style.borderBottomRightRadius = r;
        }

        void YtKareleriYukle()
        {
            if (ytKareYuklendi) return;
            ytKareYuklendi = true;
            var k = new Texture2D[YtKare];
            for (int i = 0; i < YtKare; i++)
            {
                k[i] = Resources.Load<Texture2D>($"UI/YaziTura/para_{i:00}");
                if (k[i] == null) { ytKareler = null; return; }   // eksik dizi: yedek para
            }
            ytKareler = k;
        }

        /// <summary>Faturalar.CiftYaDaHic çağırır: animasyon biter bitmez bitince() parayı işler ve sonuç kartını açar.</summary>
        void YaziTuraBaslat(bool kazandi, long bahis, Action bitince)
        {
            if (ytPerde == null) { bitince?.Invoke(); return; }
            if (ytAktif) YaziTuraBitir();   // üst üste gelmez ama gelirse öncekini işle
            YtKareleriYukle();
            ytKazandi = kazandi; ytBahis = bahis; ytBitince = bitince;
            ytAktif = true; ytSonucVar = false; ytIslendi = false;
            ytBaslangic = Time.unscaledTime; ytSonTik = 0f;
            ytSonuc.text = ""; ytAlt.text = Dil.F("{0} ortada", Ft(bahis));
            ytPerde.style.display = DisplayStyle.Flex;
            ytPerde.BringToFront();
            GameSounds.Play(Sfx.Ac);
            YaziTuraKare(0f);
        }

        void YaziTuraTikla()
        {
            if (!ytAktif) return;
            float t = Time.unscaledTime - ytBaslangic;
            if (t < YtAtis + YtSekme) return;   // para havadayken bekle
            YaziTuraBitir();
        }

        void YaziTuraBitir()
        {
            if (!ytAktif) return;
            ytAktif = false;
            ytPerde.style.display = DisplayStyle.None;
            if (!ytIslendi) { ytIslendi = true; var b = ytBitince; ytBitince = null; b?.Invoke(); }
        }

        /// <summary>UiGuncelle'den her kare.</summary>
        void UiYaziTuraGuncelle()
        {
            if (!ytAktif || ytPerde == null) return;
            float t = Time.unscaledTime - ytBaslangic;
            YaziTuraKare(t);
            if (t >= YtAtis + YtSekme + YtBekle) YaziTuraBitir();
        }

        void YaziTuraKare(float t)
        {
            // Perde: ilk 0,25 sn'de kararır
            ytKarart.style.opacity = Mathf.Clamp01(t / 0.25f);

            // Hedef açı: 7 tam tur + sonuç (yazı 0°, tura 180°); dönüş havada yavaşlar (ease-out)
            float hedef = YtTurSayisi * 360f + (ytKazandi ? 0f : 180f);
            float u = Mathf.Clamp01(t / YtAtis);
            float donus = 1f - Mathf.Pow(1f - u, 2.2f);
            float aci = hedef * donus;

            // Yükseklik: parabol (en tepede 300 px); yere vurunca küçük sekme
            float y = 4f * 300f * u * (1f - u);
            float ezil = 1f;
            if (t > YtAtis)
            {
                float s = Mathf.Clamp01((t - YtAtis) / YtSekme);
                y = Mathf.Sin(s * Mathf.PI) * 28f * (1f - s);
                ezil = 1f - 0.12f * Mathf.Sin(Mathf.Clamp01(s * 3f) * Mathf.PI);   // ilk vuruşta hafif basılır
                aci = hedef;
            }
            // Yukarıdayken biraz büyür (kameraya yaklaşır gibi)
            float olcek = 1f + 0.22f * Mathf.Sin(u * Mathf.PI) * (t > YtAtis ? 0f : 1f);
            ytPara.style.translate = new Translate(0, -y);
            ytPara.style.scale = new Scale(new Vector3(olcek, olcek * ezil, 1f));
            float g = Mathf.Lerp(1f, 0.45f, y / 300f);
            ytGolge.style.scale = new Scale(new Vector3(g, g, 1f));
            ytGolge.style.opacity = Mathf.Lerp(0.9f, 0.3f, y / 300f);

            // Dönen tık sesi (havadayken her yarım turda bir)
            if (t < YtAtis)
            {
                float yarimTur = Mathf.Floor(aci / 180f);
                if (yarimTur > ytSonTik) { ytSonTik = yarimTur; if (u < 0.85f) GameSounds.Play(Sfx.Ustunde); }
            }

            float a = Mathf.Repeat(aci, 360f);
            if (ytKareler != null)
            {
                int k = Mathf.RoundToInt(a / (360f / YtKare)) % YtKare;
                ytYedek.style.display = DisplayStyle.None;
                ytPara.style.backgroundImage = new StyleBackground(ytKareler[k]);
            }
            else
            {
                // Yedek: dikey ölçek |cos|, ön yüz (cos > 0) "1 €", arka yüz yıldız
                float c = Mathf.Cos(a * Mathf.Deg2Rad);
                ytYedek.style.display = DisplayStyle.Flex;
                ytYedek.style.scale = new Scale(new Vector3(1f, Mathf.Max(0.06f, Mathf.Abs(c)), 1f));
                ytYedekYazi.text = c >= 0f ? "1 €" : "KT";   // dil:yok (para yüzü)
                ytYedek.style.backgroundColor = c >= 0f ? new Color(0.98f, 0.74f, 0.12f) : new Color(0.93f, 0.66f, 0.08f);
            }

            // Para durunca sonuç
            if (!ytSonucVar && t >= YtAtis + YtSekme * 0.5f)
            {
                ytSonucVar = true;
                if (ytKazandi)
                {
                    ytSonuc.text = Dil.L("YAZI!");
                    ytSonuc.style.color = new Color(0.45f, 0.9f, 0.45f);
                    ytAlt.text = Dil.F("+{0} · tıkla: devam", Ft(ytBahis));
                    GameSounds.Play(Sfx.SatinAl);
                }
                else
                {
                    ytSonuc.text = Dil.L("TURA…");
                    ytSonuc.style.color = new Color(1f, 0.42f, 0.38f);
                    ytAlt.text = Dil.F("−{0} · tıkla: devam", Ft(ytBahis));
                    GameSounds.Play(Sfx.Kotu);
                }
            }
        }
    }
}
