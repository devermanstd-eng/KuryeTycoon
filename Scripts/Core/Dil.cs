using System.Collections.Generic;
using System.Globalization;
using System.Text;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u165: oyun dili. Koddaki oyuncuya görünen her Türkçe metin Dil.L("…") ya da Dil.F("… {0} …", x) ile sarılıdır
    /// (Tools/Dil/dil_sar.py sarar). Türkçe seçiliyken metin olduğu gibi döner; başka bir dil seçiliyken Resources/Dil/&lt;kod&gt;.txt
    /// tablosundan karşılığı bulunur. Tabloda yoksa Türkçesi görünür (eksik çeviri oyunu bozmaz; Tools/Dil/dil_eksik.py eksikleri listeler).
    ///
    /// Tablo biçimi (UTF-8): her satır "Türkçe&lt;TAB&gt;çeviri". Metindeki satır sonu \n, sekme \t, ters bölü \\ olarak yazılır.
    /// F kalıplarında {0}, {1:0.0}, {2,3} gibi yer tutucular iki tarafta da aynı olmalı (sıra değişebilir). Sekmesiz satır açıklamadır.
    /// "§ad: a|b|c" biçimli satırlar anahtar sözcük listesidir (Dil.Sozcukler): bildirim türü ve olay simgesi bunlarla seçilir.
    ///
    /// Dil ayarı PlayerPrefs'te (KuryeTycoon.Dil, dilin kodu: "tr", "en", "de"…); ilk açılışta sistem diline en yakın dil, yoksa English.
    /// Değişiklik anında geçerli (u167, Dil.Degistir): arayüz yeni dille yeniden kurulur.
    /// Japonca, Çince, Korece ve Arapça için arayüz yazı tipi sistemin yazı tipidir (UITheme.UIFont; Inter bu harfleri içermez).
    /// Arapça sağdan sola yazılır: Unity 6.5+ UI Toolkit metni varsayılan olarak Advanced Text Generator (HarfBuzz + ICU) ile dizer;
    /// harf birleştirme ve yön kendiliğinden doğru olur. Arayüz düzeni (sol / sağ) aynalanmaz.
    /// Geliştirici araçları (editör menüleri), test raporları ve hata raporu Türkçe kalır.
    /// </summary>
    public static class Dil
    {
        public enum Tur { Turkce, English, Deutsch, Francais, Espanol, Italiano, Portugues, Russkiy, Polski, Magyar, Nihongo, Zhongwen, Hangugeo, Arabi }

        /// <summary>Bir dilin bilgileri. kod: tablo dosyası (Resources/Dil/kod.txt) ve kayıt değeri; bayrak: Resources/UI/Bayraklar/kod.png.</summary>
        public sealed class Bilgi
        {
            public Tur tur;
            public string kod, ad, kultur;
            public bool paraOnde;          // € sayının önünde mi ("€1,575") yoksa arkasında mı ("1.575 €")
            public bool sagdanSola;
            public SystemLanguage[] sistem;
            /// <summary>Bu harfler için Inter yetmez: sistemin yazı tipi aranır (ilk bulunan).</summary>
            public string[] yaziTipleri;
        }

        public static readonly Bilgi[] Diller =
        {
            new Bilgi { tur = Tur.Turkce,    kod = "tr", ad = "Türkçe",              kultur = "tr-TR", sistem = new[] { SystemLanguage.Turkish } },
            new Bilgi { tur = Tur.English,   kod = "en", ad = "English",             kultur = "en-US", paraOnde = true, sistem = new[] { SystemLanguage.English } },
            new Bilgi { tur = Tur.Deutsch,   kod = "de", ad = "Deutsch",             kultur = "de-DE", sistem = new[] { SystemLanguage.German } },
            new Bilgi { tur = Tur.Francais,  kod = "fr", ad = "Français",            kultur = "fr-FR", sistem = new[] { SystemLanguage.French } },
            new Bilgi { tur = Tur.Espanol,   kod = "es", ad = "Español",             kultur = "es-ES", sistem = new[] { SystemLanguage.Spanish } },
            new Bilgi { tur = Tur.Italiano,  kod = "it", ad = "Italiano",            kultur = "it-IT", sistem = new[] { SystemLanguage.Italian } },
            new Bilgi { tur = Tur.Portugues, kod = "pt", ad = "Português (Brasil)",  kultur = "pt-BR", sistem = new[] { SystemLanguage.Portuguese } },
            new Bilgi { tur = Tur.Russkiy,   kod = "ru", ad = "Русский",             kultur = "ru-RU", sistem = new[] { SystemLanguage.Russian, SystemLanguage.Ukrainian, SystemLanguage.Belarusian } },
            new Bilgi { tur = Tur.Polski,    kod = "pl", ad = "Polski",              kultur = "pl-PL", sistem = new[] { SystemLanguage.Polish } },
            new Bilgi { tur = Tur.Magyar,    kod = "hu", ad = "Magyar",              kultur = "hu-HU", sistem = new[] { SystemLanguage.Hungarian } },
            new Bilgi { tur = Tur.Nihongo,   kod = "ja", ad = "日本語",               kultur = "ja-JP", paraOnde = true, sistem = new[] { SystemLanguage.Japanese },
                        yaziTipleri = new[] { "Yu Gothic UI", "Meiryo UI", "Meiryo", "Yu Gothic", "MS UI Gothic", "MS Gothic", "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans CJK JP", "Noto Sans JP" } },
            new Bilgi { tur = Tur.Zhongwen,  kod = "zh", ad = "简体中文",             kultur = "zh-CN", paraOnde = true, sistem = new[] { SystemLanguage.Chinese, SystemLanguage.ChineseSimplified, SystemLanguage.ChineseTraditional },
                        yaziTipleri = new[] { "Microsoft YaHei UI", "Microsoft YaHei", "DengXian", "SimHei", "SimSun", "PingFang SC", "Heiti SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC" } },
            new Bilgi { tur = Tur.Hangugeo,  kod = "ko", ad = "한국어",               kultur = "ko-KR", paraOnde = true, sistem = new[] { SystemLanguage.Korean },
                        yaziTipleri = new[] { "Malgun Gothic", "Apple SD Gothic Neo", "AppleGothic", "Gulim", "Dotum", "Noto Sans CJK KR", "Noto Sans KR" } },
            new Bilgi { tur = Tur.Arabi,     kod = "ar", ad = "العربية",              kultur = "en-US", paraOnde = true, sagdanSola = true, sistem = new[] { SystemLanguage.Arabic },
                        yaziTipleri = new[] { "Segoe UI", "Tahoma", "Arial", "Geeza Pro", "SF Arabic", "Noto Sans Arabic", "Noto Naskh Arabic" } },
        };

        const string Anahtar = "KuryeTycoon.Dil";
        static Tur aktif;
        static bool hazir;
        static Dictionary<string, string> tablo;
        static CultureInfo kultur = CultureInfo.InvariantCulture;
        static readonly Dictionary<string, string[]> sozcukOnbellek = new Dictionary<string, string[]>();

        /// <summary>Etkin dil.</summary>
        public static Tur Aktif { get { Hazirla(); return aktif; } }
        public static Bilgi AktifBilgi => Bul(Aktif);
        public static bool Turkce => Aktif == Tur.Turkce;
        public static bool Ingilizce => Aktif == Tur.English;
        public static bool SagdanSola => AktifBilgi.sagdanSola;

        /// <summary>Sayı ve büyük harf biçimi için etkin dilin kültürü (Türkçe'de tr-TR).</summary>
        public static CultureInfo Kultur { get { Hazirla(); return kultur; } }

        public static Bilgi Bul(Tur t)
        {
            foreach (var d in Diller) if (d.tur == t) return d;
            return Diller[1];
        }

        /// <summary>Kayıtlı tercih. Değiştirmek için Degistir (yalnız kaydı yazmak için bu).</summary>
        public static Tur Secili
        {
            get
            {
                if (PlayerPrefs.HasKey(Anahtar))
                {
                    // u165 ilk sürümü sayı (0 = Türkçe, 1 = English) yazıyordu; sonraki sürümler dil kodu yazar
                    string k = PlayerPrefs.GetString(Anahtar, "");
                    if (k.Length > 0) { foreach (var d in Diller) if (d.kod == k) return d.tur; }
                    else return PlayerPrefs.GetInt(Anahtar, 1) == 0 ? Tur.Turkce : Tur.English;
                }
                return SistemDili();
            }
            set { PlayerPrefs.SetString(Anahtar, Bul(value).kod); PlayerPrefs.Save(); }
        }

        static Tur SistemDili()
        {
            var s = Application.systemLanguage;
            foreach (var d in Diller) foreach (var x in d.sistem) if (x == s) return d.tur;
            return Tur.English;
        }

        /// <summary>
        /// u167: dili oyun kapanmadan değiştirir. Tablo ve kültür yeniden okunur, dil metni içeren statik listeler (Dil.Kur) bir
        /// sonraki erişimde yeni dille kurulur, arayüz yeniden kurulur (GameBootstrap.ArayuzuYenidenKur: açık pencere ve sekme korunur).
        /// Daha önce üretilip saklanan metinler (kurye mesajları, gelen kutusu, olay akışı) DilCeviri ile yeni dile çevrilir (u168).
        /// </summary>
        public static void Degistir(Tur t)
        {
            Secili = t;
            if (hazir && aktif == t) return;
            var eskiTablo = tablo;
            bool eskiTurkce = !hazir || aktif == Tur.Turkce;
            DilCeviri.EskiAdlariAl();
            hazir = false;
            tablo = null;
            surum++;
            lock (sozcukOnbellek) sozcukOnbellek.Clear();
            Hazirla();
            // daha önce üretilip saklanan metinler (kurye mesajları, gelen kutusu, olay akışı) de yeni dile
            if (!(eskiTurkce && aktif == Tur.Turkce))
            {
                DilCeviri.Hazirla(eskiTablo, eskiTurkce, tablo);
                DilCeviri.Uygula();
            }
            SezonEtkinlikleri.DilDegisti();
            UITheme.DilDegisti();
            if (GameBootstrap.I != null) GameBootstrap.I.ArayuzuYenidenKur();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { hazir = false; tablo = null; surum++; lock (sozcukOnbellek) sozcukOnbellek.Clear(); }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Yukle() => Hazirla();

        /// <summary>Ana iş parçacığında bir kez: tercih okunur, Türkçe değilse tablo yüklenir. (Arka plandaki iş parçacıkları yalnız okur.)</summary>
        static void Hazirla()
        {
            if (hazir) return;
            hazir = true;
            aktif = Secili;
            var b = Bul(aktif);
            try { kultur = CultureInfo.GetCultureInfo(b.kultur); } catch { kultur = CultureInfo.InvariantCulture; }
            if (aktif == Tur.Turkce) return;
            tablo = new Dictionary<string, string>(8192);
            var ta = Resources.Load<TextAsset>("Dil/" + b.kod);
            if (ta == null) { Debug.LogWarning($"Kurye Tycoon · dil tablosu bulunamadı: Resources/Dil/{b.kod}.txt (metinler Türkçe kalır)"); return; }
            foreach (var satir in ta.text.Split('\n'))
            {
                int t = satir.IndexOf('\t');
                if (t <= 0) continue;   // boş ya da açıklama satırı (sekmesiz); "#{0} …" kalıpları sekmeli olduğu için okunur
                string tr = Coz(satir.Substring(0, t)), ceviri = Coz(satir.Substring(t + 1).TrimEnd('\r'));
                if (ceviri.Length > 0) tablo[tr] = ceviri;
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

        static int surum = 1;

        /// <summary>
        /// Dil metni içeren statik liste / tablo için tembel kurulum (u165). Statik alan başlatıcıları editörde oyun başlamadan
        /// (dil okunmadan) çalışabiliyor ve alan yeniden yüklenmeden Play'e geçince Türkçe kalıyordu; bu yüzden böyle alanlar
        /// "static T Ad => Dil.Kur(ref _Ad, ref _AdS, () => …)" biçiminde: her oyun başında (dil okununca) bir kez yeniden kurulur.
        /// </summary>
        public static T Kur<T>(ref T alan, ref int alanSurum, System.Func<T> kur)
        {
            if (!hazir) Hazirla();
            if (alanSurum != surum) { alan = kur(); alanSurum = surum; }
            return alan;
        }

        /// <summary>Sabit metin.</summary>
        public static string L(string tr)
        {
            if (!hazir) Hazirla();
            if (tablo == null || tr == null) return tr;
            return tablo.TryGetValue(tr, out var c) ? c : tr;
        }

        /// <summary>Kalıplı metin: string.Format(L(kalıp), değerler). Sayılar etkin dilin biçimiyle.</summary>
        public static string F(string kalip, params object[] a)
        {
            if (!hazir) Hazirla();
            if (tablo != null && tablo.TryGetValue(kalip, out var c))
            {
                try { return string.Format(kultur, c, a); }
                catch (System.FormatException) { /* bozuk çeviri: Türkçe kalıba düş */ }
            }
            return string.Format(kalip, a);
        }

        /// <summary>
        /// Anahtar sözcük listesi: "§ad: a|b|c" satırının etkin dildeki karşılığından küçük harfli sözcükler (bildirim türü, olay simgesi).
        /// </summary>
        public static string[] Sozcukler(string anahtar)
        {
            lock (sozcukOnbellek)
            {
                if (sozcukOnbellek.TryGetValue(anahtar, out var v)) return v;
                string s = L(anahtar) ?? "";
                if (s.Length > 0 && s[0] == '§')
                {
                    int i = s.IndexOf(": ", System.StringComparison.Ordinal);
                    s = i >= 0 ? s.Substring(i + 2) : "";
                }
                var liste = new List<string>();
                foreach (var p in s.Split('|')) if (p.Length > 0) liste.Add(Turkce ? p : p.ToLowerInvariant());
                v = liste.ToArray();
                sozcukOnbellek[anahtar] = v;
                return v;
            }
        }

        static readonly System.Text.RegularExpressions.Regex yuzdeOnde =
            new System.Text.RegularExpressions.Regex(@"(?<![\p{L}\d%])%(\d+(?:[.,]\d+)?)", System.Text.RegularExpressions.RegexOptions.CultureInvariant);

        /// <summary>
        /// u174: Türkçede yüzde işareti sayının önünde (%41); öbür dillerde arkasında ("41%", Fransızca ve Almancada "41 %").
        /// Arayüz yazılarına (U.Metin) son adımda uygulanır, kodda tek tek değiştirmek gerekmez.
        /// </summary>
        public static string Yuzde(string s)
        {
            if (string.IsNullOrEmpty(s) || s.IndexOf('%') < 0 || Turkce) return s;
            var t = Aktif;
            string bicim = t == Tur.Francais || t == Tur.Deutsch ? "$1\u00A0%" : "$1%";
            return yuzdeOnde.Replace(s, bicim);
        }

        /// <summary>Euro tutarı etkin dilin biçimiyle: "€1,575", "1.575 €", "1 575 €" (GameData.Ft; Türkçe orada).</summary>
        public static string Para(double eur, bool tam)
        {
            var b = AktifBilgi;
            string sayi = System.Math.Abs(eur).ToString(tam ? "#,0" : "#,0.00", Kultur);
            string isaret = eur < 0 ? "-" : "";
            return b.paraOnde ? isaret + "€" + sayi : isaret + sayi + " €";
        }
    }
}
