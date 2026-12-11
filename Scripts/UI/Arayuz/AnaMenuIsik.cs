using System;
using System.Globalization;
using System.Net.Http;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u227: ana menünün (garaj) gerçek zamanlı ışığı. Oyuncunun bilgisayar saatine göre gün dönemi (sabah, öğle, ikindi, akşam,
    /// gece) ve isteğe bağlı gerçek hava durumuna göre yağmur. Varyant kodu Blender betiğinin (Tools/Blender/ana_menu_garaj.py >
    /// VARYANT) yazdığı garaj_isik_&lt;kod&gt;.png yamalarıyla aynı: sabah, ogle, ikindi, aksam, gece, yagmur, yagmur_gece.
    ///  • Dönem sınırları günün uzunluğuna göre (yaklaşık gün doğumu / batımı: yılın günü ve enlem; konum bilinmiyorsa 47,5° K):
    ///    gece (doğumdan 0,5 sa önceye kadar ve batımdan 1 sa sonra), akşam (batımdan 15 dk önce – 1 sa sonra, mavi saat), ikindi
    ///    (batımdan 2,5 sa önce), öğle (gün ortasının 2 sa öncesinden), sabah (geri kalan).
    ///  • Yağmur (GercekHava açıkken; Ayarlar > Grafik): yaklaşık konum IP'den (ipapi.co, olmazsa ipwho.is; 7 gün saklanır), hava
    ///    Open-Meteo'dan (anahtar gerekmez; yağış ya da yağmur / sağanak / fırtına / kar kodu). Sonuç 30 dakika saklanır (PlayerPrefs),
    ///    istekler arka planda ve kısa zaman aşımıyla; internet yoksa ya da bir şey ters giderse yağmur yok sayılır.
    ///  • Deneme: Kurye Tycoon > Deneme: Ana menü ışığı (Editor/AnaMenuIsikDeneme.cs) dönemi ve yağmuru zorlar.
    /// </summary>
    public static class AnaMenuIsik
    {
        public enum Donem { Sabah, Ogle, Ikindi, Aksam, Gece }

        const string GercekHavaAnahtar = "KuryeTycoon.AnaMenuGercekHava";   // dil:yok
        const string HavaAnahtar = "KuryeTycoon.AnaMenuHava";               // dil:yok  "unix|0/1"
        const string KonumAnahtar = "KuryeTycoon.AnaMenuKonum";             // dil:yok  "unix|enlem|boylam"
        const double HavaOmruSn = 30 * 60, KonumOmruSn = 7 * 24 * 3600, YenidenDeneSn = 10 * 60;

        /// <summary>Deneme (Editor menüsü): −1 otomatik, yoksa (int)Donem.</summary>
        public static int ZorlaDonem = -1;
        /// <summary>Deneme: −1 otomatik, 0 kuru, 1 yağmur.</summary>
        public static int ZorlaYagmur = -1;

        static bool okundu, yagmur, konumVar;
        static float enlem = 47.5f, boylam = 19f;
        /// <summary>Bir sonraki çevrimiçi sorgunun zamanı (Time.realtimeSinceStartupAsDouble).</summary>
        static double sonraki;
        static Task<string> gorev;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { okundu = false; yagmur = false; konumVar = false; sonraki = 0; gorev = null; }

        /// <summary>Ayarlar > Grafik: ana menüde gerçek hava durumu (internet; varsayılan açık). Kapalıyken yağmur hiç görünmez.</summary>
        public static bool GercekHava
        {
            get => PlayerPrefs.GetInt(GercekHavaAnahtar, 1) == 1;
            set { PlayerPrefs.SetInt(GercekHavaAnahtar, value ? 1 : 0); PlayerPrefs.Save(); }
        }

        static double Simdi => (DateTime.UtcNow - new DateTime(1970, 1, 1, 0, 0, 0, DateTimeKind.Utc)).TotalSeconds;

        static void Oku()
        {
            if (okundu) return;
            okundu = true;
            var k = PlayerPrefs.GetString(KonumAnahtar, "").Split('|');
            if (k.Length == 3 && double.TryParse(k[0], NumberStyles.Float, CultureInfo.InvariantCulture, out var kz)
                && float.TryParse(k[1], NumberStyles.Float, CultureInfo.InvariantCulture, out var en)
                && float.TryParse(k[2], NumberStyles.Float, CultureInfo.InvariantCulture, out var bo))
            {
                enlem = en; boylam = bo; konumVar = Simdi - kz < KonumOmruSn;
            }
            var h = PlayerPrefs.GetString(HavaAnahtar, "").Split('|');
            if (h.Length == 2 && double.TryParse(h[0], NumberStyles.Float, CultureInfo.InvariantCulture, out var hz) && Simdi - hz < HavaOmruSn)
            {
                yagmur = h[1] == "1";
                sonraki = Time.realtimeSinceStartupAsDouble + (HavaOmruSn - (Simdi - hz));   // saklanan sonuç tazeyken yeniden sorma
            }
        }

        /// <summary>Şu anki gün dönemi (bilgisayar saati; zorlanmışsa o).</summary>
        public static Donem SimdikiDonem()
        {
            if (ZorlaDonem >= 0 && ZorlaDonem <= (int)Donem.Gece) return (Donem)ZorlaDonem;
            Oku();
            var t = DateTime.Now;
            float saat = t.Hour + t.Minute / 60f;
            // yaklaşık gün doğumu / batımı: deklinasyon ve saat açısı; gün ortası saat diliminin boylamına göre (yaz saati dahil)
            float dek = 23.44f * Mathf.Sin(2f * Mathf.PI * (284 + t.DayOfYear) / 365f) * Mathf.Deg2Rad;
            float en = Mathf.Clamp(enlem, -65f, 65f) * Mathf.Deg2Rad;
            float cosH = Mathf.Clamp(-Mathf.Tan(en) * Mathf.Tan(dek), -1f, 1f);
            float yariGun = Mathf.Acos(cosH) * Mathf.Rad2Deg / 15f;
            float utcFark = (float)TimeZoneInfo.Local.GetUtcOffset(t).TotalHours;
            float ogle = konumVar ? 12f + utcFark - boylam / 15f : 12f + (TimeZoneInfo.Local.IsDaylightSavingTime(t) ? 1f : 0f);
            float dogum = ogle - yariGun, batim = ogle + yariGun;
            if (saat < dogum - 0.5f || saat >= batim + 1f) return Donem.Gece;
            if (saat >= batim - 0.25f) return Donem.Aksam;
            if (saat >= batim - 2.5f) return Donem.Ikindi;
            if (saat >= ogle - 2f) return Donem.Ogle;
            return Donem.Sabah;
        }

        /// <summary>Yağmur var mı (zorlanmışsa o; GercekHava kapalıysa hayır). Gerekirse arka planda sorar (her kare çağrılabilir).</summary>
        public static bool Yagmur
        {
            get
            {
                if (ZorlaYagmur >= 0) return ZorlaYagmur == 1;
                if (!GercekHava) return false;
                Oku();
                Guncelle();
                return yagmur;
            }
        }

        /// <summary>Varyant kodu (garaj_isik_&lt;kod&gt;.png).</summary>
        public static string Kod(Donem d, bool yagmurVar)
        {
            if (yagmurVar) return d == Donem.Aksam || d == Donem.Gece ? "yagmur_gece" : "yagmur";   // dil:yok
            switch (d)
            {
                case Donem.Sabah: return "sabah";    // dil:yok
                case Donem.Ogle: return "ogle";      // dil:yok
                case Donem.Ikindi: return "ikindi";  // dil:yok
                case Donem.Aksam: return "aksam";    // dil:yok
                default: return "gece";              // dil:yok
            }
        }

        public static string SimdikiKod() => Kod(SimdikiDonem(), Yagmur);

        // ------------------------------------------------------------------ çevrimiçi hava (arka plan)

        static void Guncelle()
        {
            if (gorev != null)
            {
                if (!gorev.IsCompleted) return;
                string sonuc = gorev.Status == TaskStatus.RanToCompletion ? gorev.Result : null;
                gorev = null;
                if (string.IsNullOrEmpty(sonuc)) return;   // olmadı: eski değer kalır (yoksa yağmur yok), 10 dk sonra yeniden
                // sonuc: "yagmur(0/1)|enlem|boylam" (konum yeni sorulduysa) ya da "yagmur(0/1)"
                var p = sonuc.Split('|');
                yagmur = p[0] == "1";
                sonraki = Time.realtimeSinceStartupAsDouble + HavaOmruSn;
                PlayerPrefs.SetString(HavaAnahtar, Simdi.ToString("R", CultureInfo.InvariantCulture) + "|" + p[0]);
                if (p.Length == 3 && float.TryParse(p[1], NumberStyles.Float, CultureInfo.InvariantCulture, out var en)
                    && float.TryParse(p[2], NumberStyles.Float, CultureInfo.InvariantCulture, out var bo))
                {
                    enlem = en; boylam = bo; konumVar = true;
                    PlayerPrefs.SetString(KonumAnahtar, Simdi.ToString("R", CultureInfo.InvariantCulture) + "|" + p[1] + "|" + p[2]);
                }
                PlayerPrefs.Save();
                return;
            }
            double simdi = Time.realtimeSinceStartupAsDouble;
            if (simdi < sonraki) return;
            sonraki = simdi + YenidenDeneSn;   // olmazsa 10 dk sonra yeniden (olursa Guncelle 30 dk'ya çeker)
            if (Application.internetReachability == NetworkReachability.NotReachable) return;
            bool konumSor = !konumVar;
            float en0 = enlem, bo0 = boylam;
            gorev = Task.Run(() => HavaSor(konumSor, en0, bo0));
        }

        static readonly Regex enlemRx = new Regex("\"latitude\"\\s*:\\s*(-?[0-9]+(?:\\.[0-9]+)?)");
        static readonly Regex boylamRx = new Regex("\"longitude\"\\s*:\\s*(-?[0-9]+(?:\\.[0-9]+)?)");
        static readonly Regex yagisRx = new Regex("\"precipitation\"\\s*:\\s*([0-9]+(?:\\.[0-9]+)?)");
        static readonly Regex kodRx = new Regex("\"weather_code\"\\s*:\\s*([0-9]+)");

        /// <summary>Arka planda (Unity API'si yok): gerekirse konum, sonra hava. Olmazsa null.</summary>
        static async Task<string> HavaSor(bool konumSor, float en, float bo)
        {
            try
            {
                using (var http = new HttpClient { Timeout = TimeSpan.FromSeconds(6) })
                {
                    http.DefaultRequestHeaders.UserAgent.ParseAdd("OrderPlease-game");   // dil:yok
                    string konumEk = "";
                    if (konumSor)
                    {
                        bool bulundu = false;
                        foreach (var url in new[] { "https://ipapi.co/json/", "https://ipwho.is/" })   // dil:yok
                        {
                            try
                            {
                                string j = await http.GetStringAsync(url).ConfigureAwait(false);
                                var me = enlemRx.Match(j);
                                var mb = boylamRx.Match(j);
                                if (!me.Success || !mb.Success) continue;
                                en = float.Parse(me.Groups[1].Value, CultureInfo.InvariantCulture);
                                bo = float.Parse(mb.Groups[1].Value, CultureInfo.InvariantCulture);
                                bulundu = true;
                                break;
                            }
                            catch (Exception) { }
                        }
                        if (!bulundu) return null;
                        konumEk = "|" + en.ToString("0.###", CultureInfo.InvariantCulture) + "|" + bo.ToString("0.###", CultureInfo.InvariantCulture);
                    }
                    string hurl = "https://api.open-meteo.com/v1/forecast?latitude=" + en.ToString("0.###", CultureInfo.InvariantCulture)   // dil:yok
                                  + "&longitude=" + bo.ToString("0.###", CultureInfo.InvariantCulture) + "&current=precipitation,weather_code";   // dil:yok
                    string h = await http.GetStringAsync(hurl).ConfigureAwait(false);
                    var my = yagisRx.Match(h);
                    var mk = kodRx.Match(h);
                    if (!my.Success && !mk.Success) return null;
                    float yagis = my.Success ? float.Parse(my.Groups[1].Value, CultureInfo.InvariantCulture) : 0f;
                    int kod = mk.Success ? int.Parse(mk.Groups[1].Value, CultureInfo.InvariantCulture) : 0;
                    // WMO: 51–67 çisenti / yağmur, 71–77 kar, 80–86 sağanak, 95–99 fırtına
                    bool y = yagis > 0.05f || (kod >= 51 && kod <= 67) || (kod >= 71 && kod <= 86) || kod >= 95;
                    return (y ? "1" : "0") + konumEk;
                }
            }
            catch (Exception)
            {
                return null;
            }
        }
    }
}
