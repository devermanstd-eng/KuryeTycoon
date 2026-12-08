using System.Collections.Generic;
using System.Text;
using System.Text.RegularExpressions;

namespace KuryeTycoon
{
    /// <summary>
    /// u168: dil oyun içinde değişince daha önce üretilmiş ve saklanan metinler (kurye mesajları, kuryelerin gelen kutusu, olay akışı)
    /// de yeni dile çevrilir. Metinler üretildikleri dilde, hazır (biçimlenmiş) saklandığı için tersine eşleme yapılır:
    ///  • Sabit metin (Dil.L): eski dildeki karşılığı → Türkçe anahtar → yeni dil.
    ///  • Kalıplı metin (Dil.F): eski dildeki kalıp düzenli ifadeye çevrilir ("{0} kuryesi geldi" → "^(.+?) kuryesi geldi$"),
    ///    yakalanan değerler de (kendileri çevrilmiş bir sözcük olabilir) aynı yolla çevrilip yeni kalıba yerleştirilir.
    ///  • Birden çok parçadan birleşen metin " · " ve satır sonlarından bölünüp parça parça denenir.
    /// Eşleşmeyen metin olduğu gibi kalır (oyunu bozmaz). Sayılar ve para, üretildikleri dilin biçiminde kalır.
    /// Tarih yazıları (ay ve gün adları) ayrıca sözcük sözcük çevrilir.
    /// </summary>
    public static class DilCeviri
    {
        sealed class Kalip
        {
            public string anahtar;
            public string eski;          // eski dildeki kalıp
            public string enUzunSabit;   // ön eleme: metin bunu içermeli
            public int sabitUzunluk;     // daha belirgin kalıp önce denenir
            public Regex ifade;
            public Regex onEk;           // kalıp sonu boşlukla bitiyorsa (birleştirilen ilk parça): metnin başına uyar
            public int[] yerler;         // yakalanan i. grup kaçıncı yer tutucu
            public int yerSayisi;
        }

        static Dictionary<string, string> tersSabit;   // eski metin → Türkçe anahtar
        static List<Kalip> kaliplar;
        static Dictionary<string, string> onbellek;
        static string[] eskiAylar, eskiGunler, eskiGunKisa;
        static bool hazir;
        static readonly string[] TrAylar = { "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık" };   // dil:yok (Türkçe anahtarlar)
        static readonly string[] TrGunler = { "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar" };   // dil:yok (Türkçe anahtarlar)
        static readonly string[] TrGunKisa = { "Pzt", "Sal", "Çar", "Per", "Cum" };   // dil:yok (Türkçe anahtarlar)

        static readonly Regex YerTutucu = new Regex(@"\{(\d+)(?:,-?\d+)?(?::[^{}]*)?\}", RegexOptions.CultureInvariant);

        /// <summary>Dil değişmeden hemen önce: eski dildeki ay ve gün adları (tarih yazıları için).</summary>
        public static void EskiAdlariAl()
        {
            try { eskiAylar = (string[])GameClock.MonthNames.Clone(); eskiGunler = (string[])GameClock.DayNames.Clone(); }
            catch { eskiAylar = null; eskiGunler = null; }
            try { eskiGunKisa = (string[])Courier.DayShort.Clone(); } catch { eskiGunKisa = null; }
        }

        /// <summary>Yeni dil yüklendikten sonra: eski dilin metinlerinden ters eşleme kurulur (eski Türkçeyse anahtarlar yeni tablodan).</summary>
        public static void Hazirla(Dictionary<string, string> eskiTablo, bool eskiTurkce, Dictionary<string, string> anahtarKaynagi)
        {
            hazir = false;
            tersSabit = new Dictionary<string, string>(8192);
            kaliplar = new List<Kalip>(4096);
            onbellek = new Dictionary<string, string>();

            var kaynak = eskiTurkce ? anahtarKaynagi : eskiTablo;
            if (kaynak == null) return;
            Ekle(kaynak, eskiTurkce);
            // Eski dil Türkçe değilse Türkçe metinler de tanınır: Türkçe oynanırken yapılmış bir kayıttan gelen mesajlar/olaylar.
            if (!eskiTurkce) Ekle(anahtarKaynagi ?? eskiTablo, true);
            kaliplar.Sort((a, b) => b.sabitUzunluk.CompareTo(a.sabitUzunluk));
            hazir = true;
        }

        static void Ekle(Dictionary<string, string> kaynak, bool anahtardan)
        {
            if (kaynak == null) return;
            var kalipVar = new HashSet<string>();
            foreach (var k in kaliplar) kalipVar.Add(k.eski);
            foreach (var kv in kaynak)
            {
                string anahtar = kv.Key, eski = anahtardan ? kv.Key : kv.Value;
                if (string.IsNullOrEmpty(eski) || anahtar.Length == 0 || anahtar[0] == '§') continue;
                if (!YerTutucu.IsMatch(eski))
                {
                    if (!tersSabit.ContainsKey(eski)) tersSabit[eski] = anahtar;
                    continue;
                }
                if (!kalipVar.Add(eski)) continue;
                var k = KalipKur(anahtar, eski, anahtardan);
                if (k != null) kaliplar.Add(k);
            }
        }

        // Türkçe ekler ünlü uyumuyla değişir ('da/'de/'ta/'te, 'e/'a/'ye…): kesme işaretinden sonraki ek esnek eşlenir
        static readonly Regex EkKalibi = new Regex(@"'[a-zçğıöşü]+", RegexOptions.CultureInvariant);

        static string Kacis(string sabit, bool turkce)
        {
            if (!turkce || sabit.IndexOf('\'') < 0) return Regex.Escape(sabit);
            var sb = new StringBuilder();
            int son = 0;
            foreach (Match m in EkKalibi.Matches(sabit))
            {
                sb.Append(Regex.Escape(sabit.Substring(son, m.Index - son))).Append(@"'\p{L}+");
                son = m.Index + m.Length;
            }
            return sb.Append(Regex.Escape(sabit.Substring(son))).ToString();
        }

        static Kalip KalipKur(string anahtar, string eski, bool turkce)
        {
            var sb = new StringBuilder("^");
            var yerler = new List<int>();
            var gorulen = new HashSet<int>();
            string enUzun = "";
            int toplam = 0, son = 0;
            string duz = eski.Replace("{{", "\u0001").Replace("}}", "\u0002");
            foreach (Match m in YerTutucu.Matches(duz))
            {
                string sabit = duz.Substring(son, m.Index - son).Replace("\u0001", "{").Replace("\u0002", "}");
                sb.Append(Kacis(sabit, turkce));
                toplam += sabit.Length;
                if (sabit.Trim().Length > enUzun.Trim().Length) enUzun = sabit;
                int no = int.Parse(m.Groups[1].Value);
                if (gorulen.Add(no)) { sb.Append("(.+?)"); yerler.Add(no); }
                else sb.Append(".+?");
                son = m.Index + m.Length;
            }
            string kalan = duz.Substring(son).Replace("\u0001", "{").Replace("\u0002", "}");
            sb.Append(Kacis(kalan, turkce));
            string onEkIfade = kalan.Length > 0 && char.IsWhiteSpace(kalan[kalan.Length - 1]) && kalan.Trim().Length > 0 ? sb.ToString() : null;
            sb.Append('$');
            toplam += kalan.Length;
            if (kalan.Trim().Length > enUzun.Trim().Length) enUzun = kalan;
            if (enUzun.Trim().Length < 3) return null;   // "{0} · {1}" gibi her şeye uyan kalıplar denenmez
            int enBuyuk = -1;
            foreach (int y in yerler) if (y > enBuyuk) enBuyuk = y;
            return new Kalip
            {
                anahtar = anahtar, eski = eski, enUzunSabit = enUzun, sabitUzunluk = toplam,
                ifade = new Regex(sb.ToString(), RegexOptions.Singleline | RegexOptions.CultureInvariant),
                onEk = onEkIfade == null ? null : new Regex(onEkIfade, RegexOptions.Singleline | RegexOptions.CultureInvariant),
                yerler = yerler.ToArray(), yerSayisi = enBuyuk + 1,
            };
        }

        /// <summary>Eski dilde üretilmiş bir metni yeni dile çevirir; bulamazsa aynen döner.</summary>
        public static string Cevir(string metin)
        {
            if (!hazir || string.IsNullOrEmpty(metin)) return metin;
            if (onbellek.TryGetValue(metin, out var c)) return c;
            string sonuc = Tam(metin, 0);
            if (sonuc == null) sonuc = Parcali(metin);
            onbellek[metin] = sonuc;
            return sonuc;
        }

        /// <summary>Metnin tamamı bir sabite ya da kalıba uyuyorsa çevirisi, yoksa null.</summary>
        static string Tam(string metin, int derinlik, bool virgulluKalip = false)
        {
            // baştaki / sondaki boşluklar kalıplarda geri yazılır (birleştirilen parçalar)
            string bas = metin.Substring(0, metin.Length - metin.TrimStart().Length);
            string govde = metin.Trim();
            string son = govde.Length == 0 ? "" : metin.Substring(bas.Length + govde.Length);
            if (govde.Length == 0) return metin;
            if (tersSabit.TryGetValue(metin, out var a1)) return Dil.L(a1);
            if (tersSabit.TryGetValue(govde, out var a2)) return bas + Dil.L(a2).Trim() + son;
            // anahtarı boşlukla başlayan/biten parçalar (birleştirilmiş metinler bölünürken boşluk kaybolur)
            if (tersSabit.TryGetValue(" " + govde, out var a3) || tersSabit.TryGetValue(govde + " ", out a3) || tersSabit.TryGetValue(" " + govde + " ", out a3))
                return bas + Dil.L(a3).Trim() + son;
            if (derinlik > 2) return null;
            foreach (var k in kaliplar)
            {
                if (metin.IndexOf(k.enUzunSabit, System.StringComparison.Ordinal) < 0) continue;
                if (virgulluKalip && k.eski.IndexOf(", ", System.StringComparison.Ordinal) < 0) continue;
                var m = k.ifade.Match(metin);
                if (!m.Success) continue;
                var r = Doldur(k, m, derinlik);
                if (r != null) return r;
            }
            if (derinlik > 0) return null;
            // Birleştirilmiş metin: baştaki parça boşlukla biten bir kalıpsa, kalanı ayrıca çevrilir
            foreach (var k in kaliplar)
            {
                if (k.onEk == null || metin.IndexOf(k.enUzunSabit, System.StringComparison.Ordinal) < 0) continue;
                var m = k.onEk.Match(metin);
                if (!m.Success || m.Index != 0 || m.Length >= metin.Length) continue;
                var r = Doldur(k, m, derinlik);
                if (r == null) continue;
                string kalan = metin.Substring(m.Length);
                string kc = Tam(kalan, 0) ?? Parcali(kalan);
                return r + kc;
            }
            return null;
        }

        static bool HarfVar(string d) { foreach (char ch in d) if (char.IsLetter(ch)) return true; return false; }

        static bool DegerGibi(string d) =>
            d.Length <= 48 && d.IndexOf('\n') < 0 && !d.Contains(": ") && !d.Contains(". ") && !d.Contains(", ");

        /// <summary>Yakalanan değerleri çevirip yeni kalıba koyar. Çevrilemeyen bir değer "değer gibi" değilse
        /// (cümle, iki nokta, satır içeriyorsa ya da çok uzunsa) kalıp yanlış yere oturmuştur: null.</summary>
        static string Doldur(Kalip k, Match m, int derinlik)
        {
            var degerler = new object[k.yerSayisi];
            for (int i = 0; i < degerler.Length; i++) degerler[i] = "";
            for (int g = 0; g < k.yerler.Length; g++)
            {
                string d = m.Groups[g + 1].Value;
                string t = d.IndexOf(", ", System.StringComparison.Ordinal) > 0 ? null : Tam(d, derinlik + 1);
                if (t == null)
                {
                    if (DegerGibi(d)) t = Tarih(d);
                    else if (d.IndexOf(", ", System.StringComparison.Ordinal) > 0 && (t = Tam(d, derinlik + 1, true)) != null) { }
                    else if (derinlik < 2 && d.IndexOf(", ", System.StringComparison.Ordinal) > 0)
                    {
                        // "09:00'a kadar yağmurlu, 20:00'den itibaren bulutlu" gibi virgülle birleşmiş değerler
                        var vp = d.Split(new[] { ", " }, System.StringSplitOptions.None);
                        for (int i = 0; i < vp.Length; i++)
                        {
                            string c = Tam(vp[i], derinlik + 1);
                            // her parça gerçekten çevrilmeli (ya da tarih olmalı): "…yağmurlu, 08" gibi yanlış bölünmüş yakalamalar reddedilir
                            if (c == null) { c = Tarih(vp[i]); if (c == vp[i] && HarfVar(vp[i])) return null; }
                            vp[i] = c;
                        }
                        t = string.Join(", ", vp);
                    }
                    else return null;
                }
                degerler[k.yerler[g]] = t;
            }
            return Dil.F(k.anahtar, degerler);
        }

        // Birleştirilmiş metinler: önce satır, sonra cümle (sonundaki ". " parçada kalır), sonra " · " ile bölünür
        static readonly Regex SatirBol = new Regex(@"(?<=\n)", RegexOptions.CultureInvariant);
        static readonly Regex CumleBol = new Regex(@"(?<=[.!?] )", RegexOptions.CultureInvariant);

        static int DoluParca(string[] p) { int n = 0; foreach (var x in p) if (x.Trim().Length > 0) n++; return n; }

        static string Parcali(string metin, int seviye = 0)
        {
            if (seviye > 3) return metin;
            string[] parcalar;
            string birlestir = "";
            if (metin.IndexOf('\n') >= 0) parcalar = SatirBol.Split(metin);
            else if (DoluParca(CumleBol.Split(metin)) >= 2) parcalar = CumleBol.Split(metin);
            else if (metin.IndexOf(" · ", System.StringComparison.Ordinal) >= 0) { parcalar = metin.Split(new[] { " · " }, System.StringSplitOptions.None); birlestir = " · "; }
            else return metin;
            if (parcalar.Length < 2) return metin;
            bool degisti = false;
            for (int i = 0; i < parcalar.Length; i++)
            {
                string p = parcalar[i];
                if (p.Length == 0) continue;
                string t = Tam(p, 0) ?? Parcali(p, seviye + 1);
                if (t != p) { parcalar[i] = t; degisti = true; }
            }
            return degisti ? string.Join(birlestir, parcalar) : metin;
        }

        /// <summary>"3 Mart, Pazartesi 14:05" gibi tarih yazıları: ay ve gün adları sözcük sözcük.</summary>
        public static string Tarih(string metin)
        {
            if (string.IsNullOrEmpty(metin) || !hazir) return metin;
            string s = metin;
            s = Degistir(s, eskiAylar, GameClock.MonthNames);
            s = Degistir(s, eskiGunler, GameClock.DayNames);
            s = Degistir(s, eskiGunKisa, Courier.DayShort);
            // Türkçe oynanırken yapılmış kayıtlardan gelen tarihler
            s = Degistir(s, TrAylar, GameClock.MonthNames);
            s = Degistir(s, TrGunler, GameClock.DayNames);
            s = Degistir(s, TrGunKisa, Courier.DayShort);
            return s;
        }

        static string Degistir(string s, string[] eski, string[] yeni)
        {
            if (eski == null || yeni == null) return s;
            for (int i = 0; i < eski.Length && i < yeni.Length; i++)
            {
                if (string.IsNullOrEmpty(eski[i]) || eski[i] == yeni[i]) continue;
                s = Regex.Replace(s, @"(?<![\p{L}])" + Regex.Escape(eski[i]) + @"(?![\p{L}])", yeni[i].Replace("$", "$$"));
            }
            return s;
        }

        /// <summary>Dil değiştikten sonra (Dil.Degistir): saklanan metinler yeni dile çevrilir.</summary>
        public static void Uygula()
        {
            if (!hazir) return;
            try
            {
                if (CourierMessages.I != null)
                    foreach (var m in CourierMessages.I.Messages)
                    {
                        m.text = Cevir(m.text);
                        m.answer = Cevir(m.answer);
                        m.from = Cevir(m.from);
                        m.timeText = Tarih(m.timeText);
                    }
                if (CourierManager.I != null)
                    foreach (var c in CourierManager.I.Couriers) c.GelenKutusunuCevir();
                if (EventManager.I != null)
                {
                    var f = EventManager.I.Feed;
                    for (int i = 0; i < f.Count; i++)
                    {
                        string s = f[i];
                        // "[14:05] metin"
                        if (s.Length > 8 && s[0] == '[' && s[6] == ']') f[i] = s.Substring(0, 8) + Cevir(s.Substring(8));
                        else f[i] = Cevir(s);
                    }
                }
            }
            catch (System.Exception e) { UnityEngine.Debug.LogWarning("Kurye Tycoon · eski metinler çevrilemedi: " + e.Message); }
            finally { onbellek = null; tersSabit = null; kaliplar = null; hazir = false; }
        }
    }
}
