using System.Collections.Generic;
using System.Globalization;
using System.Text;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u165: oyun dili (Türkçe / English). Koddaki oyuncuya görünen her Türkçe metin Dil.L("…") ya da Dil.F("… {0} …", x) ile sarılıdır
    /// (Tools/Dil/dil_sar.py sarar). Türkçe seçiliyken metin olduğu gibi döner; English seçiliyken Resources/Dil/en.txt tablosundan
    /// karşılığı bulunur. Tabloda yoksa Türkçesi görünür (eksik çeviri oyunu bozmaz; Tools/Dil/dil_eksik.py eksikleri listeler).
    ///
    /// Tablo biçimi (UTF-8): her satır "Türkçe&lt;TAB&gt;English". Metindeki satır sonu \n, sekme \t, ters bölü \\ olarak yazılır.
    /// F kalıplarında {0}, {1:0.0}, {2,3} gibi yer tutucular iki tarafta da aynı olmalı (sıra değişebilir). Sekmesiz satır açıklamadır.
    ///
    /// Dil ayarı PlayerPrefs'te (KuryeTycoon.Dil); ilk açılışta sistem dili Türkçe ise Türkçe, değilse English. Değişiklik oyun yeniden
    /// açılınca tamamen geçerli olur: bazı listeler (sekme adları, geliştirme adları…) oyun açılırken bir kez kurulur.
    /// Geliştirici araçları (editör menüleri), test raporları ve hata raporu Türkçe kalır.
    /// </summary>
    public static class Dil
    {
        public enum Tur { Turkce, English }
        public static readonly string[] Adlar = { "Türkçe", "English" };

        const string Anahtar = "KuryeTycoon.Dil";
        static Tur aktif;
        static bool hazir;
        static Dictionary<string, string> tablo;
        static readonly CultureInfo En = CultureInfo.GetCultureInfo("en-US");

        /// <summary>Oyun bu dille açıldı (değişiklik yeniden açılınca geçerli).</summary>
        public static Tur Aktif { get { Hazirla(); return aktif; } }
        public static bool Ingilizce => Aktif == Tur.English;

        /// <summary>Kayıtlı tercih (Ayarlar'da gösterilen; Aktif'ten farklıysa yeniden açılış gerekir).</summary>
        public static Tur Secili
        {
            get => (Tur)PlayerPrefs.GetInt(Anahtar, Application.systemLanguage == SystemLanguage.Turkish ? 0 : 1);
            set { PlayerPrefs.SetInt(Anahtar, (int)value); PlayerPrefs.Save(); }
        }

        public static bool YenidenAcilisGerekli => Secili != Aktif;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { hazir = false; tablo = null; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Yukle() => Hazirla();

        /// <summary>Ana iş parçacığında bir kez: tercih okunur, English ise tablo yüklenir. (Arka plandaki iş parçacıkları yalnız okur.)</summary>
        static void Hazirla()
        {
            if (hazir) return;
            hazir = true;
            aktif = Secili;
            if (aktif != Tur.English) return;
            tablo = new Dictionary<string, string>(8192);
            var ta = Resources.Load<TextAsset>("Dil/en");
            if (ta == null) { Debug.LogWarning("Kurye Tycoon · dil tablosu bulunamadı: Resources/Dil/en.txt (metinler Türkçe kalır)"); return; }
            foreach (var satir in ta.text.Split('\n'))
            {
                int t = satir.IndexOf('\t');
                if (t <= 0) continue;   // boş ya da açıklama satırı (sekmesiz); "#{0} …" kalıpları sekmeli olduğu için okunur
                string tr = Coz(satir.Substring(0, t)), en = Coz(satir.Substring(t + 1).TrimEnd('\r'));
                if (en.Length > 0) tablo[tr] = en;
            }
        }

        static string Coz(string s)
        {
            if (s.IndexOf('\\') < 0) return s;
            var sb = new StringBuilder(s.Length);
            for (int i = 0; i < s.Length; i++)
            {
                char c = s[i];
                if (c == '\\' && i + 1 < s.Length)
                {
                    char n = s[++i];
                    sb.Append(n == 'n' ? '\n' : n == 't' ? '\t' : n == 'r' ? '\r' : n);
                }
                else sb.Append(c);
            }
            return sb.ToString();
        }

        /// <summary>Sabit metin.</summary>
        public static string L(string tr)
        {
            if (!hazir) Hazirla();
            if (tablo == null || tr == null) return tr;
            return tablo.TryGetValue(tr, out var en) ? en : tr;
        }

        /// <summary>Kalıplı metin: string.Format(L(kalıp), değerler). Sayılar English'te en-US biçimiyle.</summary>
        public static string F(string kalip, params object[] a)
        {
            if (!hazir) Hazirla();
            if (tablo != null && tablo.TryGetValue(kalip, out var en))
            {
                try { return string.Format(En, en, a); }
                catch (System.FormatException) { /* bozuk çeviri: Türkçe kalıba düş */ }
            }
            return string.Format(kalip, a);
        }
    }
}
