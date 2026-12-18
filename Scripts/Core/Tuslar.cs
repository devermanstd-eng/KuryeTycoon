using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Oyunun klavye kısayollarının MERKEZİ tablosu (Ayarlar > Klavye'de değiştirilir). Kısayol okuyan kod sabit KeyCode yerine
    /// buraya sorar: <c>switch (Tuslar.Bul(e.keyCode)) { case Tuslar.Eylem.Duraklat: … }</c> (GameUI.HandleKeys; binanın içindeki
    /// bakış: DukkanCanli / BakkalCanli).
    ///  • Her eylemin bir ASIL tuşu var: oyuncu değiştirebilir (Ata). Tuş başka bir eylemin asıl tuşuysa ikisi yer değiştirir
    ///    (hiçbir eylem tuşsuz kalmaz, iki eylem aynı tuşa bağlanmaz).
    ///  • Bazı eylemlerin SABİT yedek tuşları da var (ok tuşları, sayısal tuş takımı, Home): değiştirilemez; bir yedek tuş başka
    ///    bir eylemin asıl tuşu yapılmışsa asıl kazanır (yedek o eylem için çalışmaz).
    ///  • Atanamayan tuşlar (Atanabilir): Esc (menü / vazgeç), Enter, Tab, F9 (hata raporu), F10 (fotoğraf modu), yalnız basılan
    ///    değiştirici tuşlar (Shift, Ctrl, Alt…), fare ve oyun kolu düğmeleri. Bu tuşların işi sabittir.
    /// Kayıt: PlayerPrefs (KuryeTycoon.Tuslar): yalnız varsayılandan farklı olanlar, "Eylem=KeyCode;…". Bu bir ayardır (bu
    /// bilgisayarda kalıcı, dil ve ses gibi); oyun kaydına (SaveSystem) girmez. Yeni eylem eklerken: Eylem'e (Adet'ten önce) ekle,
    /// Tanimlar'a satırını yaz, Ad'a adını yaz (Dil.L; 13 dile çevirisi Resources/Dil), kullanan kodda Bul ile oku.
    /// </summary>
    public static class Tuslar
    {
        public enum Eylem
        {
            Yok = -1,
            Duraklat, Hiz1, Hiz2, Hiz3, Hiz4, Hiz5, Hiz6, Hiz7, Hiz8,
            KameraSol, KameraSag, KameraYukari, KameraAsagi, Yakinlas, Uzaklas, DondurSol, DondurSag, KuzeyeDon, DuzGorunum, GorunumSifirla,
            IsiHaritasi,
            Adet
        }

        /// <summary>Ayarlar ekranındaki gruplar (Grup): 0 zaman, 1 kamera, 2 harita.</summary>
        public const int GrupSayisi = 3;

        /// <summary>Hiz1…Hiz8'in oyun hızı çarpanları (GameUI.SetSpeed).</summary>
        public static readonly float[] Hizlar = { 1f, 2f, 4f, 8f, 16f, 32f, 64f, 128f };

        sealed class Tanim
        {
            public KeyCode varsayilan;
            public KeyCode[] yedek;
            public int grup;
        }

        static Tanim T(int grup, KeyCode varsayilan, params KeyCode[] yedek) => new Tanim { grup = grup, varsayilan = varsayilan, yedek = yedek };

        /// <summary>Eylem sırasıyla (enum değeri = dizin). Varsayılanlar eski sabit tuşlarla aynı.</summary>
        static readonly Tanim[] Tanimlar =
        {
            T(0, KeyCode.Space),
            T(0, KeyCode.Alpha1), T(0, KeyCode.Alpha2), T(0, KeyCode.Alpha3), T(0, KeyCode.Alpha4),
            T(0, KeyCode.Alpha5), T(0, KeyCode.Alpha6), T(0, KeyCode.Alpha7), T(0, KeyCode.Alpha8),
            T(1, KeyCode.A, KeyCode.LeftArrow), T(1, KeyCode.D, KeyCode.RightArrow), T(1, KeyCode.W, KeyCode.UpArrow), T(1, KeyCode.S, KeyCode.DownArrow),
            T(1, KeyCode.Equals, KeyCode.Plus, KeyCode.KeypadPlus), T(1, KeyCode.Minus, KeyCode.KeypadMinus),
            T(1, KeyCode.Q), T(1, KeyCode.E), T(1, KeyCode.N), T(1, KeyCode.M),
            T(1, KeyCode.Alpha0, KeyCode.Keypad0, KeyCode.Home),
            T(2, KeyCode.H),
        };

        const string Anahtar = "KuryeTycoon.Tuslar";
        static KeyCode[] asil;                                  // eylemin şu anki asıl tuşu
        static Dictionary<KeyCode, Eylem> tablo;                // tuş → eylem (asıllar, sonra boşta kalan yedekler)

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { asil = null; tablo = null; }

        static bool Gecerli(Eylem e) => e > Eylem.Yok && e < Eylem.Adet && (int)e < Tanimlar.Length;

        static void Hazirla()
        {
            if (asil != null) return;
            asil = new KeyCode[(int)Eylem.Adet];
            for (int i = 0; i < asil.Length; i++) asil[i] = i < Tanimlar.Length ? Tanimlar[i].varsayilan : KeyCode.None;
            Oku(PlayerPrefs.GetString(Anahtar, ""));
            TabloKur();
        }

        /// <summary>Kayıtlı atamaları uygular. Bozuk, bilinmeyen, atanamayan ya da çakışan parça atlanır (o eylem varsayılanda kalır).</summary>
        static void Oku(string kayit)
        {
            if (string.IsNullOrEmpty(kayit)) return;
            foreach (var parca in kayit.Split(';'))
            {
                int esit = parca.IndexOf('=');
                if (esit <= 0) continue;
                if (!Enum.TryParse(parca.Substring(0, esit), out Eylem e) || !Gecerli(e)) continue;
                if (!Enum.TryParse(parca.Substring(esit + 1), out KeyCode k) || !Atanabilir(k)) continue;
                Yerlestir(e, k);
            }
        }

        /// <summary>e'nin asıl tuşu k olur; k başka bir eylemin asıl tuşuysa o eylem e'nin eski tuşunu alır (yer değiştirme).</summary>
        static void Yerlestir(Eylem e, KeyCode k)
        {
            KeyCode eski = asil[(int)e];
            if (eski == k) return;
            for (int i = 0; i < asil.Length; i++)
                if (i != (int)e && asil[i] == k) asil[i] = eski;
            asil[(int)e] = k;
        }

        static void TabloKur()
        {
            tablo = new Dictionary<KeyCode, Eylem>();
            for (int i = 0; i < asil.Length; i++)
                if (asil[i] != KeyCode.None) tablo[asil[i]] = (Eylem)i;
            for (int i = 0; i < Tanimlar.Length && i < asil.Length; i++)
                foreach (var y in Tanimlar[i].yedek)
                    if (!tablo.ContainsKey(y)) tablo[y] = (Eylem)i;
        }

        static void Kaydet()
        {
            var sb = new StringBuilder();
            for (int i = 0; i < asil.Length && i < Tanimlar.Length; i++)
            {
                if (asil[i] == Tanimlar[i].varsayilan) continue;
                if (sb.Length > 0) sb.Append(';');
                sb.Append(((Eylem)i).ToString()).Append('=').Append(asil[i].ToString());
            }
            PlayerPrefs.SetString(Anahtar, sb.ToString());
            PlayerPrefs.Save();
        }

        // ------------------------------------------------------------------ okuma (oyun kodu)

        /// <summary>Basılan tuşun eylemi; hiçbir eyleme bağlı değilse Eylem.Yok.</summary>
        public static Eylem Bul(KeyCode k)
        {
            if (k == KeyCode.None) return Eylem.Yok;
            Hazirla();
            return tablo.TryGetValue(k, out var e) ? e : Eylem.Yok;
        }

        /// <summary>Eylemin asıl tuşu (oyuncunun atadığı ya da varsayılan).</summary>
        public static KeyCode Tus(Eylem e)
        {
            if (!Gecerli(e)) return KeyCode.None;
            Hazirla();
            return asil[(int)e];
        }

        public static KeyCode Varsayilan(Eylem e) => Gecerli(e) ? Tanimlar[(int)e].varsayilan : KeyCode.None;
        public static int Grup(Eylem e) => Gecerli(e) ? Tanimlar[(int)e].grup : 0;

        /// <summary>Hiz1…Hiz8 ise oyun hızı çarpanı, değilse 0.</summary>
        public static float Hiz(Eylem e) => e >= Eylem.Hiz1 && e <= Eylem.Hiz8 ? Hizlar[e - Eylem.Hiz1] : 0f;

        /// <summary>Herhangi bir eylem varsayılan tuşunda değil mi ("Varsayılana dön" düğmesi buna göre etkin).</summary>
        public static bool Degismis
        {
            get
            {
                Hazirla();
                for (int i = 0; i < asil.Length && i < Tanimlar.Length; i++)
                    if (asil[i] != Tanimlar[i].varsayilan) return true;
                return false;
            }
        }

        // ------------------------------------------------------------------ atama (Ayarlar > Klavye)

        /// <summary>Bu tuş bir eyleme atanabilir mi (sınıf açıklamasındaki sabit tuşlar, değiştiriciler, fare ve oyun kolu atanamaz).</summary>
        public static bool Atanabilir(KeyCode k)
        {
            if (k == KeyCode.None || k >= KeyCode.Mouse0) return false;   // fare ve oyun kolu düğmeleri Mouse0'dan sonra
            switch (k)
            {
                case KeyCode.Escape: case KeyCode.Return: case KeyCode.KeypadEnter: case KeyCode.Tab: case KeyCode.F9: case KeyCode.F10:
                case KeyCode.LeftShift: case KeyCode.RightShift: case KeyCode.LeftControl: case KeyCode.RightControl:
                case KeyCode.LeftAlt: case KeyCode.RightAlt: case KeyCode.AltGr: case KeyCode.LeftCommand: case KeyCode.RightCommand:
                case KeyCode.LeftWindows: case KeyCode.RightWindows: case KeyCode.CapsLock: case KeyCode.Numlock: case KeyCode.ScrollLock:
                case KeyCode.Print: case KeyCode.SysReq: case KeyCode.Break: case KeyCode.Menu:
                    return false;
            }
            return true;
        }

        /// <summary>
        /// Eyleme yeni asıl tuş atar ve kaydeder. Tuş başka bir eylemin asıl tuşuysa ikisi yer değiştirir; degisen o eylemdir
        /// (yoksa Eylem.Yok). Tuş atanamıyorsa hiçbir şey değişmez ve false döner.
        /// </summary>
        public static bool Ata(Eylem e, KeyCode k, out Eylem degisen)
        {
            degisen = Eylem.Yok;
            if (!Gecerli(e) || !Atanabilir(k)) return false;
            Hazirla();
            for (int i = 0; i < asil.Length; i++)
                if (i != (int)e && asil[i] == k) degisen = (Eylem)i;
            Yerlestir(e, k);
            TabloKur();
            Kaydet();
            return true;
        }

        /// <summary>Bütün eylemler varsayılan tuşlarına döner.</summary>
        public static void VarsayilanaDon()
        {
            Hazirla();
            for (int i = 0; i < asil.Length; i++) asil[i] = i < Tanimlar.Length ? Tanimlar[i].varsayilan : KeyCode.None;
            TabloKur();
            Kaydet();
        }

        // ------------------------------------------------------------------ yazılar (arayüz)

        /// <summary>Eylemin oyuncuya görünen adı (etkin dilde).</summary>
        public static string Ad(Eylem e)
        {
            switch (e)
            {
                case Eylem.Duraklat: return Dil.L("Duraklat / devam et");
                case Eylem.KameraSol: return Dil.L("Kamerayı sola kaydır");
                case Eylem.KameraSag: return Dil.L("Kamerayı sağa kaydır");
                case Eylem.KameraYukari: return Dil.L("Kamerayı yukarı kaydır");
                case Eylem.KameraAsagi: return Dil.L("Kamerayı aşağı kaydır");
                case Eylem.Yakinlas: return Dil.L("Yakınlaş");
                case Eylem.Uzaklas: return Dil.L("Uzaklaş");
                case Eylem.DondurSol: return Dil.L("Haritayı sola döndür");
                case Eylem.DondurSag: return Dil.L("Haritayı sağa döndür");
                case Eylem.KuzeyeDon: return Dil.L("Kuzeye çevir");
                case Eylem.DuzGorunum: return Dil.L("Düz harita görünümü");
                case Eylem.GorunumSifirla: return Dil.L("Bütün haritayı göster");
                case Eylem.IsiHaritasi: return Dil.L("Harita katmanını değiştir");
            }
            float h = Hiz(e);
            return h > 0f ? Dil.F("Oyun hızı {0}×", (int)h) : "";
        }

        /// <summary>Grubun başlığı (etkin dilde).</summary>
        public static string GrupAdi(int grup)
        {
            switch (grup)
            {
                case 0: return Dil.L("Zaman");
                case 1: return Dil.L("Kamera");
                default: return Dil.L("Harita");
            }
        }

        /// <summary>Eylemin şu an çalışan sabit yedek tuşları ("←", "Num +  ·  +"); yoksa "".</summary>
        public static string YedekYazi(Eylem e)
        {
            if (!Gecerli(e)) return "";
            Hazirla();
            string s = "";
            foreach (var y in Tanimlar[(int)e].yedek)
            {
                if (y == asil[(int)e] || !tablo.TryGetValue(y, out var sahibi) || sahibi != e) continue;
                s += (s.Length > 0 ? "  ·  " : "") + TusAdi(y);
            }
            return s;
        }

        /// <summary>Tuşun oyuncuya görünen kısa adı ("A", "1", "Num +", "←", "Boşluk").</summary>
        public static string TusAdi(KeyCode k)
        {
            if (k >= KeyCode.Alpha0 && k <= KeyCode.Alpha9) return ((char)('0' + (k - KeyCode.Alpha0))).ToString();
            if (k >= KeyCode.Keypad0 && k <= KeyCode.Keypad9) return "Num " + (char)('0' + (k - KeyCode.Keypad0));   // dil:yok
            switch (k)
            {
                case KeyCode.None: return "—";
                case KeyCode.Space: return Dil.L("Boşluk");
                case KeyCode.LeftArrow: return "←";
                case KeyCode.RightArrow: return "→";
                case KeyCode.UpArrow: return "↑";
                case KeyCode.DownArrow: return "↓";
                case KeyCode.Equals: return "=";
                case KeyCode.Plus: return "+";
                case KeyCode.Minus: return "−";
                case KeyCode.KeypadPlus: return "Num +";       // dil:yok
                case KeyCode.KeypadMinus: return "Num −";      // dil:yok
                case KeyCode.KeypadMultiply: return "Num *";   // dil:yok
                case KeyCode.KeypadDivide: return "Num /";     // dil:yok
                case KeyCode.KeypadPeriod: return "Num .";     // dil:yok
                case KeyCode.KeypadEquals: return "Num =";     // dil:yok
                case KeyCode.Comma: return ",";
                case KeyCode.Period: return ".";
                case KeyCode.Slash: return "/";
                case KeyCode.Backslash: return "\\";
                case KeyCode.Semicolon: return ";";
                case KeyCode.Quote: return "'";
                case KeyCode.BackQuote: return "`";
                case KeyCode.LeftBracket: return "[";
                case KeyCode.RightBracket: return "]";
                case KeyCode.Backspace: return "Backspace";   // dil:yok
                case KeyCode.Delete: return "Del";             // dil:yok
                case KeyCode.Insert: return "Ins";             // dil:yok
                case KeyCode.PageUp: return "PgUp";            // dil:yok
                case KeyCode.PageDown: return "PgDn";          // dil:yok
                case KeyCode.Escape: return "Esc";             // dil:yok
                case KeyCode.Return: return "Enter";           // dil:yok
            }
            return k.ToString();   // harfler (A…Z), F1…F15, Home, End, Tab…
        }
    }
}
