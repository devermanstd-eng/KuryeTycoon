using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar > Klavye bölümü (ana menüdeki Ayarlar'ın altıncı bölümü; UiAnaMenu.cs > AyarBolumu 5; atölye sahnesinde klavye
    /// nesnesi ve KLAVYE çekmecesi): oyunun klavye kısayolları ve tuş atama. Tuş tablosu Core/Tuslar.cs'te (oyun kısayolları
    /// oradan okur: GameUI.HandleKeys).
    ///  • İki sütunlu liste: solda zaman (duraklat, oyun hızları), sağda kamera ve harita. Her satır: eylemin adı, (varsa) sabit
    ///    yedek tuşu soluk, tuşun çipi. Çipe tıklayınca o eylem "dinlenir" (çip seçili, "…"): basılan ilk tuş atanır
    ///    (GameUI.OnGUI → TusYakala). Esc vazgeçer; atanamayan tuşta (Enter, Tab, F9, F10, Shift…) uyarı yazılır, dinleme
    ///    sürer. Tuş başka bir eylemdeyse ikisi yer değiştirir (not yazılır).
    ///  • "Varsayılan tuşlara dön" düğmesi; altta değiştirilemeyen tuşlar ve fare.
    /// Liste Yazici.Ozel ile bir kez kurulur (satırlar öğenin userData'sında), her karede yalnız yazılar güncellenir. Çipler var
    /// olan ".yz-cipler > .yz-cip" stilini kullanır (düz görünüm, cam panel ve defter kâğıdı: üçünde de hazır); sütun düzeni
    /// satır içi (hangi stil dosyası yüklü olursa olsun aynı). Atölye sahnesinde çip ayrıca "ays-tus" sınıfını alır: defter
    /// sayfasında gerçek klavye tuşu (keycap) görünümü (AyarlarSahne.uss / AyarlarToon.uss; görsel AyarlarKontrol/tus); başka
    /// yerde bu sınıfın kuralı yok.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Ayarlar ekranında Klavye bölümünün sırası (AyarBolumu; AyarlarSahneGorselleri.Kodlar'daki "klavye").</summary>
        const int AmKlavyeBolumu = 5;

        /// <summary>Yeni tuşu beklenen eylem (Yok: dinlenmiyor). Statik: dil değişince ekran yeniden kurulur.</summary>
        static Tuslar.Eylem tusDinle = Tuslar.Eylem.Yok;
        /// <summary>Son atamanın notu ya da uyarısı (kalıp + değerler: dil değişirse doğru dilde yazılır).</summary>
        static Tuslar.Eylem tusNotEylem = Tuslar.Eylem.Yok, tusNotDiger = Tuslar.Eylem.Yok;
        static KeyCode tusNotTus = KeyCode.None;
        static int tusNotTur;   // 0 yok, 1 atandı, 2 yer değiştirdi, 3 atanamaz, 4 varsayılana dönüldü

        class TusSatiri { public Tuslar.Eylem eylem; public Label ad, yedek, tus; }

        /// <summary>
        /// GameUI.OnGUI'den (oyun başlamadan, Esc ve menü tuşlarından ÖNCE): bir eylem dinleniyorsa basılan tuşu ona atar. Olayı
        /// kullandıysa true (çağıran başka işe bakmaz). Ayarlar > Klavye açık değilse dinleme düşer.
        /// </summary>
        bool TusYakala(Event e)
        {
            if (tusDinle == Tuslar.Eylem.Yok) return false;
            if (anaEkran != AnaEkran.Ayarlar || (amCam && amAyarBolum != AmKlavyeBolumu)) { tusDinle = Tuslar.Eylem.Yok; return false; }
            if (e == null || e.type != EventType.KeyDown) return false;
            // IMGUI harf tuşlarında iki olay yollar: biri tuş kodlu, biri yalnız karakterli (kod None): ikincisi yutulur
            if (e.keyCode == KeyCode.None) { e.Use(); return true; }
            if (e.keyCode == KeyCode.Escape) { tusDinle = Tuslar.Eylem.Yok; tusNotTur = 0; e.Use(); return true; }
            if (Tuslar.Ata(tusDinle, e.keyCode, out var degisen))
            {
                tusNotEylem = tusDinle;
                tusNotDiger = degisen;
                tusNotTus = e.keyCode;
                tusNotTur = degisen != Tuslar.Eylem.Yok ? 2 : 1;
                tusDinle = Tuslar.Eylem.Yok;
            }
            else
            {
                tusNotTus = e.keyCode;
                tusNotTur = 3;   // atanamaz: dinleme sürer
            }
            e.Use();
            return true;
        }

        /// <summary>Ayarlar ekranının Klavye bölümü (AyarBolumu 5).</summary>
        void KlavyeAyari(Yazici y)
        {
            y.Bolum(Dil.L("Klavye"), Dil.L("Bir eylemin tuşuna tıkla, sonra yeni tuşa bas. Tuş başka bir eylemde kullanılıyorsa ikisi yer değiştirir. ") +
                                     Dil.L("Esc, Enter, Tab, F9 ve F10 atanamaz. Tuşlar bu bilgisayarda kalıcıdır ve bütün kayıtlarda geçerlidir."));
            // durum satırı: dinleme, son atamanın notu ya da kısa kullanım bilgisi
            if (tusDinle != Tuslar.Eylem.Yok)
            {
                string bekle = Dil.F("\"{0}\" için yeni tuşa bas… (Esc: vazgeç)", Tuslar.Ad(tusDinle));
                if (tusNotTur == 3) y.Uyari(Dil.F("{0} tuşu atanamaz.", Tuslar.TusAdi(tusNotTus)) + " " + bekle);
                else y.Not(bekle);
            }
            else if (tusNotTur == 1) y.Not($"{Tuslar.Ad(tusNotEylem)} → {Tuslar.TusAdi(tusNotTus)}");
            else if (tusNotTur == 2)
                y.Not(Dil.F("{0} → {1}. Bu tuş \"{2}\" eylemindeydi: o da {3} oldu.", Tuslar.Ad(tusNotEylem), Tuslar.TusAdi(tusNotTus),
                            Tuslar.Ad(tusNotDiger), Tuslar.TusAdi(Tuslar.Tus(tusNotDiger))));
            else if (tusNotTur == 4) y.Not(Dil.L("Bütün tuşlar varsayılana döndü."));
            else y.Kucuk(Dil.L("Değiştirmek için tuşa tıkla."));

            var liste = y.Ozel<VisualElement>("klavye-tuslar", KlavyeListeKur);
            KlavyeListeYaz(liste, y.SinifliSecim);

            y.Dugme(Dil.L("Varsayılan tuşlara dön"), () =>
            {
                Tuslar.VarsayilanaDon();
                tusDinle = Tuslar.Eylem.Yok;
                tusNotTur = 4;
            }, Tuslar.Degismis, "kucuk-dg");

            y.Bolum(Dil.L("Sabit tuşlar ve fare"));
            y.Kucuk(Dil.L("Esc: menü / geri · F10: fotoğraf modu (arayüzü gizler) · F9: hata ayıklama raporu · Tab: binanın içinde bakışı değiştir"));
            y.Kucuk(Dil.L("Fare: sol tuşla sürükle = haritayı kaydır · sağ tuşla sürükle = döndür · tekerlek = yakınlaş / uzaklaş · tıkla = seç"));
        }

        /// <summary>Listeyi bir kez kurar: iki sütun; solda zaman grubu, sağda kamera ve harita. Satırlar userData'da.</summary>
        VisualElement KlavyeListeKur()
        {
            var kap = U.Gecirgen(null);
            kap.style.flexDirection = FlexDirection.Row;
            kap.style.alignItems = Align.FlexStart;
            kap.style.marginTop = 4;
            kap.style.marginBottom = 8;
            var satirlar = new List<TusSatiri>();
            var sutunlar = new VisualElement[2];
            for (int s = 0; s < 2; s++)
            {
                var sutun = U.Gecirgen(kap);
                sutun.style.flexGrow = 1;
                sutun.style.flexShrink = 1;
                sutun.style.flexBasis = 0;
                sutun.style.flexDirection = FlexDirection.Column;
                sutun.style.justifyContent = Justify.FlexStart;   // sol sütun aşağı yaslanıyordu (başlığın altında boşluk)
                sutun.style.alignSelf = Align.FlexStart;
                if (s == 0) sutun.style.marginRight = 22;
                sutunlar[s] = sutun;
            }
            for (int g = 0; g < Tuslar.GrupSayisi; g++)
            {
                var sutun = sutunlar[g == 0 ? 0 : 1];
                var baslik = U.Kalin(sutun, "", "yz-metin", "kucuk");
                baslik.style.marginTop = g == 2 ? 10 : 2;
                baslik.style.marginBottom = 3;
                baslik.style.flexGrow = 0;     // yz-metin büyüyordu: sol sütunda başlık 148 px uzayıp satırları aşağı itiyordu
                baslik.style.flexShrink = 0;
                // başlık da satır gibi yazılır (dil değişirse): eylem = Yok, grup sırası tus alanında değil, ad etiketinin userData'sında
                baslik.userData = g;
                satirlar.Add(new TusSatiri { eylem = Tuslar.Eylem.Yok, ad = baslik });
                for (int i = 0; i < (int)Tuslar.Eylem.Adet; i++)
                {
                    var eylem = (Tuslar.Eylem)i;
                    if (Tuslar.Grup(eylem) != g) continue;
                    var satir = U.Gecirgen(sutun);
                    satir.style.flexDirection = FlexDirection.Row;
                    satir.style.alignItems = Align.Center;
                    satir.style.minHeight = 30;
                    satir.style.marginBottom = 2;
                    satir.style.flexShrink = 0;
                    var k = new TusSatiri { eylem = eylem };
                    k.ad = U.Yazi(satir, "", "yz-metin");
                    k.ad.style.flexGrow = 1;
                    k.ad.style.flexShrink = 1;
                    k.ad.style.flexBasis = 0;
                    k.ad.style.whiteSpace = WhiteSpace.Normal;
                    k.yedek = U.Yazi(satir, "", "yz-metin", "kucuk", "soluk");
                    k.yedek.style.flexShrink = 0;
                    k.yedek.style.marginLeft = 6;
                    k.yedek.style.marginRight = 8;
                    var cipKap = U.Gecirgen(satir, "yz-cipler", "ays-tus-kap");
                    cipKap.style.flexShrink = 0;
                    cipKap.style.flexWrap = Wrap.NoWrap;
                    k.tus = U.Kalin(cipKap, "", "yz-cip", "ays-tus");   // ays-tus: atölye defterinde gerçek klavye tuşu (AyarlarSahne.uss)
                    k.tus.style.marginTop = k.tus.style.marginBottom = k.tus.style.marginLeft = k.tus.style.marginRight = 0;
                    k.tus.style.minWidth = 64;
                    k.tus.style.unityTextAlign = TextAnchor.MiddleCenter;
                    U.Tikla(k.tus, () =>
                    {
                        // aynı çipe ikinci tıklama dinlemeyi bırakır
                        tusDinle = tusDinle == eylem ? Tuslar.Eylem.Yok : eylem;
                        tusNotTur = 0;
                    });
                    satirlar.Add(k);
                }
            }
            kap.userData = satirlar;
            return kap;
        }

        /// <summary>Her karede: adlar (etkin dilde), tuşlar, yedekler; dinlenen eylemin çipi seçili.</summary>
        static void KlavyeListeYaz(VisualElement liste, bool sinifli)
        {
            if (!(liste?.userData is List<TusSatiri> satirlar)) return;
            foreach (var k in satirlar)
            {
                if (k.eylem == Tuslar.Eylem.Yok)
                {
                    if (k.ad.userData is int grup) U.Metin(k.ad, BuyukHarf(Tuslar.GrupAdi(grup)));
                    continue;
                }
                bool dinle = k.eylem == tusDinle;
                U.Metin(k.ad, Tuslar.Ad(k.eylem));
                string yedek = Tuslar.YedekYazi(k.eylem);
                U.Metin(k.yedek, yedek);
                U.Goster(k.yedek, yedek.Length > 0);
                U.Metin(k.tus, dinle ? "…" : Tuslar.TusAdi(Tuslar.Tus(k.eylem)));
                if (sinifli) k.tus.EnableInClassList("secili", dinle);   // renkler USS'ten (cam panel, defter kâğıdı)
                else if (dinle) { U.Zemin(k.tus, UITheme.Accent); U.Renk(k.tus, UITheme.AccentText); }
                else { U.Zemin(k.tus, U.Ton(0.08f)); U.Renk(k.tus, U.YaziRengi); }
            }
        }
    }
}
