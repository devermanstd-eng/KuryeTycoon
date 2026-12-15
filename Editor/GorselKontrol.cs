using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u245: "Kurye Tycoon > Görsel Kontrol (oyun açıkken)": görsel işleri ekran görüntüsüyle karşılaştırmak için. Oyun açıkken
    /// (Play) sırayla gündüz / akşam / gece, uzak / orta / yakın açılara geçer; her açıda yeni görünüm açık ve kapalı birer
    /// ekran görüntüsü alır. Çıktı: &lt;proje&gt;/GorselKontrol/&lt;tarih&gt;/ (repo dışı). ~1 dakika; Game penceresi açık ve
    /// büyük olsun (görüntü onun boyutunda). Bitince saat, kamera ve ayar eski hâline döner. Sahneye ve dosyalara yazmaz.
    /// </summary>
    public static class GorselKontrol
    {
        const string MenuYolu = "Kurye Tycoon/Görsel Kontrol (oyun açıkken)";

        struct Aci
        {
            public string ad;
            public float saat, zoom;
            public Aci(string a, float s, float z) { ad = a; saat = s; zoom = z; }
        }

        static readonly Aci[] Acilar =
        {
            new Aci("gunduz_uzak", 12.5f, 0.12f),
            new Aci("gunduz_orta", 12.5f, 0.55f),
            new Aci("gunduz_yakin", 10.5f, 0.9f),
            new Aci("aksam_orta", 18.4f, 0.6f),
            new Aci("gece_orta", 22.5f, 0.55f),
            new Aci("gece_yakin", 21.5f, 0.9f),
        };

        static bool calisiyor;
        static int adim, kareBekle, ekBekle;
        static string klasor;
        static float eskiDakika;
        static int eskiBaslangic;
        static bool eskiYeni;
        static bool eskiDuraklama;
        static bool eskiHava;
        static readonly List<System.Action> isler = new List<System.Action>();

        [MenuItem(MenuYolu, true)]
        static bool Gecerli() => EditorApplication.isPlaying && !calisiyor;

        [MenuItem(MenuYolu)]
        static void Baslat()
        {
            var clk = GameClock.I;
            if (clk == null || MapCamera.I == null || CityMap.I == null)
            {
                EditorUtility.DisplayDialog("Görsel Kontrol", "Önce oyunu başlat (şehir görünsün), sonra tekrar dene.", "Tamam");
                return;
            }
            klasor = Path.Combine(Directory.GetCurrentDirectory(), "GorselKontrol", System.DateTime.Now.ToString("yyyyMMdd_HHmmss"));
            Directory.CreateDirectory(klasor);
            eskiDakika = clk.TotalMinutes;
            eskiBaslangic = clk.StartDay;
            eskiYeni = YeniGorunum.Acik;
            eskiDuraklama = clk.Paused;
            eskiHava = WeatherFx.Enabled;
            WeatherFx.Enabled = false;         // u255: bulut ışığı her seferinde farklı olmasın, görüntüler karşılaştırılabilsin

            isler.Clear();
            int no = 1;
            foreach (var a in Acilar)
            {
                var aci = a;
                int n = no++;
                // u273: açı / saat değişince binalar, lambalar ve bildirimler bir iki saniye takılıyor; ilk çekim (yeni) bunu yiyip
                // FPS'i yarıya düşük gösteriyordu. Ayarladıktan sonra ~3 sn beklenir: eski ve yeni aynı koşulda ölçülür.
                isler.Add(() => { Ayarla(aci); YeniGorunum.Acik = true; ekBekle = 150; });
                isler.Add(() => Cek($"{n:00}_{aci.ad}_yeni.png"));
                isler.Add(() => YeniGorunum.Acik = false);
                isler.Add(() => Cek($"{n:00}_{aci.ad}_eski.png"));
            }
            calisiyor = true;
            adim = 0;
            kareBekle = 30;
            clk.Paused = true;                 // saat durur: her açı istenen ışıkta
            EditorApplication.update += Adim;
            Debug.Log("Kurye Tycoon · görsel kontrol başladı → " + klasor);
        }

        static void Ayarla(Aci a)
        {
            var clk = GameClock.I;
            float gun = Mathf.Floor(clk.TotalMinutes / 1440f) * 1440f;
            clk.RestoreTime(gun + a.saat * 60f, clk.StartDay);
            var mc = MapCamera.I;
            var cm = CityMap.I;
            Vector2 odak = cm != null ? (Vector2)cm.HQTile : Vector2.zero;
            var tip = typeof(MapCamera);
            var f1 = tip.GetField("targetZoom", BindingFlags.Instance | BindingFlags.NonPublic);
            var f2 = tip.GetField("targetFocus", BindingFlags.Instance | BindingFlags.NonPublic);
            var f3 = tip.GetField("focus", BindingFlags.Instance | BindingFlags.NonPublic);
            var p1 = tip.GetProperty("Zoom", BindingFlags.Instance | BindingFlags.Public);
            f1?.SetValue(mc, a.zoom);
            f2?.SetValue(mc, odak);
            f3?.SetValue(mc, odak);
            p1?.SetValue(mc, a.zoom);
        }

        static void Cek(string ad)
        {
            ScreenCapture.CaptureScreenshot(Path.Combine(klasor, ad));
        }

        static void Adim()
        {
            if (!calisiyor) return;
            if (!EditorApplication.isPlaying) { Bitir(); return; }
            if (kareBekle-- > 0) return;
            if (adim >= isler.Count) { Bitir(); return; }
            try { isler[adim](); }
            catch (System.Exception ex) { Debug.LogWarning("Kurye Tycoon · görsel kontrol: " + ex.Message); }
            adim++;
            kareBekle = 45 + ekBekle;          // ışık, kamera ve ekran efektleri otursun; ekran görüntüsü yazılsın
            ekBekle = 0;
        }

        static void Bitir()
        {
            calisiyor = false;
            EditorApplication.update -= Adim;
            WeatherFx.Enabled = eskiHava;
            if (EditorApplication.isPlaying)
            {
                YeniGorunum.Acik = eskiYeni;
                GrafikKalitesi.Uygula();
                if (GameClock.I != null) { GameClock.I.RestoreTime(eskiDakika, eskiBaslangic); GameClock.I.Paused = eskiDuraklama; }
            }
            Debug.Log("Kurye Tycoon · görsel kontrol bitti → " + klasor);
            EditorUtility.RevealInFinder(klasor);
        }
    }
}
