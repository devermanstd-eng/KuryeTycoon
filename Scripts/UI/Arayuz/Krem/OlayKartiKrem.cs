using System;
using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem görünümde ortadaki olay ve karar kartı (UiModal.cs > OlayKartKur). Bütün olaylar aynı kalıptan geçer: 3B simge ve başlık, varsa
    /// büyük sayılar (GameEvent.ozet), en çok iki kısa satır; metnin tamamı "?" ile açılır. Seçenekler: adı, kalan metni ve sonucu gösteren
    /// etiketler (para, itibar, moral, memnuniyet, komisyon). Etiketler seçeneğin kendi yazısından okunur: olayları yazan kod değişmez,
    /// yazının hiçbir parçası kaybolmaz. Stil: Resources/UI/Arayuz/Krem/OlayKartiKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        void OlayKartiKremKur(GameEvent ev)
        {
            olayKart.style.width = 640f;
            string metin = (ev.body ?? "").Trim(), kisa = OlayKisa(metin, 118);

            var ust = K.Sira(olayKart, "ko-ust");
            V2Simge(ust, V2OlaySimgesi(ev.title), "ko-3d");
            K.Yazi(ust, ev.title, "k-sar", "ko-baslik");
            K.Bosluk(ust);
            if (kisa != metin)
            {
                var soru = U.Tikla(K.Yazi(ust, "?", "k-soru", "ko-soru"), () => olayAyrintiAcik = !olayAyrintiAcik);
                U.Sinif(soru, "acik", olayAyrintiAcik);
            }

            var ic = K.Kolon(olayKart, "ko-ic");
            if (ev.ozet != null && ev.ozet.Count > 0)
            {
                var s = K.Sayilar(K.Kart(ic, "ko-sayilar"));
                foreach (var o in ev.ozet)
                    K.BuyukSayi(s, o.baslik ?? "").Ayarla(o.deger, o.ton == 1 ? "k-iyi" : o.ton == 2 ? "k-kotu" : o.ton == 3 ? "k-vur" : null);
            }
            if (olayAyrintiAcik && kisa != metin)
            {
                olayKaydir = K.Kaydir(ic);
                olayKaydir.AddToClassList("ko-ayrinti");
                K.Yazi(olayKaydir.contentContainer, metin, "k-sar");
            }
            else if (kisa.Length > 0) K.Yazi(ic, kisa, "k-sar", "ko-metin");

            KremSecenekler(ic, ev, idx =>
            {
                // Aynı karede iki kez basılmasın: seçim bir sonraki Update'te
                var e = EventManager.I.Current;
                deferred = () => { if (EventManager.I.Current == e) EventManager.I.Choose(idx); };
            });
        }

        /// <summary>Olayın seçenekleri alt alta; ilki ana (sarı) düğme. Olay kartı ve masa ekranları ortak.</summary>
        static void KremSecenekler(VisualElement ust, GameEvent ev, Action<int> sec)
        {
            var kap = K.Kolon(ust, "ko-secenekler");
            for (int i = 0; i < ev.choices.Count; i++)
            {
                int idx = i;
                var b = K.Dugme(kap, "", () => sec(idx), "ko-secim");
                if (i == 0) b.AddToClassList("k-ana");
                OlaySecenegiYaz(b, ev.choices[i].label ?? "");
            }
        }

        // ------------------------------------------------------------------ kısa metin

        /// <summary>Yazının yaklaşık eni: Çince, Japonca ve Korece harfler iki sayılır.</summary>
        static int YaziEni(string s)
        {
            int n = 0;
            foreach (char c in s) n += c >= 0x2E80 ? 2 : 1;
            return n;
        }

        /// <summary>İlk paragrafın sığan cümleleri (en az biri). İlk cümle tek başına uzunsa sondaki virgülden kesilir.</summary>
        static string OlayKisa(string m, int enCok)
        {
            if (string.IsNullOrEmpty(m) || YaziEni(m) <= enCok && m.IndexOf('\n') < 0) return m ?? "";
            int son = m.IndexOf('\n');
            string p = (son > 0 ? m.Substring(0, son) : m).Trim();
            int kes = 0;
            for (int i = 0; i < p.Length; i++)
            {
                char c = p[i];
                bool tamGenis = c == '。' || c == '！' || c == '？';
                bool biter = tamGenis || (c == '.' || c == '!' || c == '?' || c == '؟') && (i + 1 == p.Length || p[i + 1] == ' ') &&
                             !(c == '.' && i > 0 && char.IsDigit(p[i - 1]) && i + 1 < p.Length);   // "3. gün" cümle sonu değil
                if (!biter && i + 1 < p.Length) continue;
                if (kes > 0 && YaziEni(p.Substring(0, i + 1)) > enCok) break;
                kes = i + 1;
            }
            string k = p.Substring(0, kes).Trim();
            if (YaziEni(k) <= enCok + 14) return k;
            int en = 0, virgul = -1, bosluk = -1, j = 0;
            for (; j < k.Length && en < enCok; j++)
            {
                en += k[j] >= 0x2E80 ? 2 : 1;
                if (j < 30 && k[j] < 0x2E80) continue;
                if (k[j] == ',' || k[j] == ';' || k[j] == ':' || k[j] == '،' || k[j] == '，' || k[j] == '、' || k[j] == '：') virgul = j;
                else if (k[j] == ' ') bosluk = j;
            }
            int kesim = virgul > 0 ? virgul : bosluk > 0 ? bosluk : j;
            return k.Substring(0, kesim).TrimEnd() + "…";
        }

        // ------------------------------------------------------------------ seçenek: ad, metin, sonuç etiketleri

        static readonly Regex OlayParaRx = new Regex(@"[+−-]?\s?(€\s?\d[\d.,\u00A0\u202F ]*|\d[\d.,\u00A0\u202F ]*€)");
        static readonly Regex OlaySayiRx = new Regex(@"(?<!\d)[+−-]\s?%?\s?\d+([.,]\d+)?(\s?%)?");

        static bool OlaySozcuk(string kucuk, string anahtar)
        {
            foreach (var x in Dil.Sozcukler(anahtar)) if (kucuk.Contains(x)) return true;
            return false;
        }

        /// <summary>Parçanın anlattığı sonuç: simge (yoksa null), yön (−1, 0, 1) ve sayı.</summary>
        static string OlayEtkisi(string parca, out int yon, out string sayi)
        {
            string m = parca.ToLowerInvariant();
            string simge = OlaySozcuk(m, "§etki-itibar: itibar") ? "itibar"
                         : OlaySozcuk(m, "§etki-moral: moral") ? "kalp"
                         : OlaySozcuk(m, "§etki-memnuniyet: memnuniyet") ? "mutlu"
                         : OlaySozcuk(m, "§etki-komisyon: komisyon") ? "grafik" : null;
            // para ile birlikte geçiyorsa ("ceza −300 € ve itibar düşer") paranın sayısı itibarın sayısı sanılmasın
            var x = simge == null ? OlayParaRx.Match(parca) : OlaySayiRx.Match(OlayParaRx.Replace(parca, " "));
            if (simge == null && x.Success) simge = "para";
            sayi = x.Success ? x.Value.Trim() : "";
            yon = sayi.Length > 0 && (sayi[0] == '−' || sayi[0] == '-') ? -1 : sayi.Length > 0 && sayi[0] == '+' ? 1
                : simge == null || simge == "para" ? 0
                : OlaySozcuk(m, "§etki-azalır: düş|azal") ? -1 : OlaySozcuk(m, "§etki-artar: art|yüksel|korun") ? 1 : 0;
            if (simge == "mutlu" && yon < 0) simge = "uzgun";
            return simge;
        }

        /// <summary>Sonuç etiketi; yazı null ise yalnız yön oku.</summary>
        static void OlayEtiketi(ref VisualElement kap, string simge, int yon, string yazi)
        {
            if (kap == null) kap = U.Gecirgen(null, "ko-etiketler");
            var e = K.Sira(kap, "ko-etiket", yon > 0 ? "iyi" : yon < 0 ? "kotu" : "notr");
            K.Simge(e, simge, 20f);
            if (yazi != null) K.Yazi(e, yazi, yon > 0 ? "k-iyi" : yon < 0 ? "k-kotu" : null);
            else K.Simge(e, yon > 0 ? "yukari" : "dusus", 17f, "ko-ok");
        }

        static void OlaySecenegiYaz(VisualElement b, string yazi)
        {
            // "Ad: kalanı (ek)" ya da "Ad (kalanı)"
            int ay = -1;
            for (int i = 1; i < yazi.Length - 1; i++)
            {
                char c = yazi[i];
                if (c == '（' || c == '(' || c == '：' || c == ':' && yazi[i + 1] == ' ') { ay = i; break; }
            }
            string ad = (ay > 0 ? yazi.Substring(0, ay) : yazi).Trim(), kalan = ay > 0 ? yazi.Substring(ay + 1) : "";
            K.Yazi(b, ad, "k-orta", "k-sar", "ko-secim-ad");
            if (kalan.Length == 0) return;
            kalan = kalan.Replace(" (", ", ").Replace("（", "、").Replace("(", ", ").Replace("）", "").Replace(")", "");

            var metin = new System.Text.StringBuilder();
            VisualElement etiketler = null;
            foreach (var ham in Regex.Split(kalan, @"(?:,|;|·|،|؛)\s+|[、，；。]"))
            {
                string p = ham.Trim();
                if (p.Length == 0) continue;
                string simge = OlayEtkisi(p, out int yon, out string sayi);
                var para = simge != null && simge != "para" ? OlayParaRx.Match(p) : null;
                bool karisik = para != null && para.Success;       // aynı parçada hem para hem başka sonuç
                bool butun = simge != null && !karisik && YaziEni(p) <= 28;   // kısa parça etiketin kendisi olur, uzunu metinde kalır
                if (!butun) metin.Append(metin.Length > 0 ? ", " : "").Append(p);
                if (karisik)
                {
                    // karışık parçalar koşullu sonuçlardır ("kaybedersen..."): soru işaretiyle
                    string pr = para.Value.Trim();
                    OlayEtiketi(ref etiketler, "para", pr[0] == '+' ? 1 : pr[0] == '−' || pr[0] == '-' ? -1 : 0, pr + "?");
                }
                if (butun) OlayEtiketi(ref etiketler, simge, yon, p);
                else if (simge != null && (sayi.Length > 0 || yon != 0)) OlayEtiketi(ref etiketler, simge, yon, sayi.Length > 0 ? sayi : null);
            }
            if (metin.Length > 0) K.Yazi(b, metin.ToString(), "k-soluk", "k-sar", "ko-secim-metin");
            if (etiketler != null) b.Add(etiketler);
        }
    }
}
