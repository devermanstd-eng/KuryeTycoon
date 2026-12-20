using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Çerçeveli belgenin kâğıt penceresinin köşeleri (Tools/Blender/odul_duvari.py > belgeler_yaz): sol üst, sağ üst, sağ alt,
    /// sol alt; x, y çiftleri, resimde 0–1. duvar: asılı ödülün kırpıntısında (odul_&lt;id&gt;.png), yakin: yakın çekimde.
    /// </summary>
    [Serializable]
    public class OdBelgeYer
    {
        public string id;
        public float[] duvar, yakin;
    }

    /// <summary>belgeler.json'un kökü (Resources/UI/OdulDuvari/belgeler.json).</summary>
    [Serializable]
    public class OdBelgeDosya
    {
        public OdBelgeYer[] belgeler;

        static Dictionary<string, OdBelgeYer> yerler;

        /// <summary>
        /// Kartın belge yeri; dosya ya da kart yoksa null. Dosya yalnız belgeler YAZISIZ render edildiğinde yazılır (betik):
        /// eski, üstünde gömülü yazı olan render'ların üstüne ikinci bir yazı binmez.
        /// </summary>
        public static OdBelgeYer Bul(string id)
        {
            if (yerler == null)
            {
                yerler = new Dictionary<string, OdBelgeYer>();
                var ta = Resources.Load<TextAsset>("UI/OdulDuvari/belgeler");
                if (ta != null)
                {
                    try
                    {
                        var d = JsonUtility.FromJson<OdBelgeDosya>(ta.text);
                        if (d != null && d.belgeler != null)
                            foreach (var b in d.belgeler)
                                if (b != null && !string.IsNullOrEmpty(b.id)) yerler[b.id] = b;
                    }
                    catch (Exception) { }
                }
            }
            return id != null && yerler.TryGetValue(id, out var y) ? y : null;
        }

        public static bool Gecerli(float[] q) => q != null && q.Length >= 8;
    }

    /// <summary>
    /// Ödül duvarındaki çerçeveli belgelerin (Faturalar sayfası) yazıları. Belgenin üstünde eskiden render'a gömülü, ödülle
    /// ilgisiz Latince satırlar vardı; şimdi render'da kâğıdın yazı alanı boş, yazıları arayüz dile göre yazar:
    ///   başlık ("BAŞARI BELGESİ"), ödülün adı, "… şirketine verilmiştir", kalıcı bonusu, imzanın altında kazanıldığı tarih
    ///   (bilinmiyorsa oyunun adı).
    /// Yazılar kâğıdın resimdeki dörtgenine oturtulur (belgeler.json; çerçeve telde hafif eğik asılı, yakın çekimde kamera yandan
    /// bakar): KsEgikYerles (döndür · ölçekle · döndür; UiKurulumSahne.cs). Satırların yerleri kâğıdın yüksekliğinin kesri
    /// (OdulDuvari.uss: .od-belge-*; render'daki simge, süsleme çizgisi, imza ve mührün arasına denk gelir: odul_duvari.py >
    /// belge_icerik). Yazı boyu kâğıdın ekrandaki yüksekliğinden; uzun ad / şirket küçülür.
    /// Duvarda yazı ödülün katmanının içindedir (onunla sallanır, üstünden parıltı geçer); odak görünümünde hem duvar kırpıntısının
    /// hem yakın çekimin üstünde birer kopya durur (geçişte biri sönerken öteki belirir). Kilitli belgede yazı yok.
    /// </summary>
    public partial class GameUI
    {
        class OdBelgeYazi
        {
            public VisualElement dis, orta, ic;
            public Label baslik, ad, sirket, bonus, tarih;
            public float yazilanG = -1f, yazilanY = -1f;
            public float[] dortgen;
        }

        OdBelgeYazi odOdakBelgeDuvar, odOdakBelgeYakin;

        /// <summary>Belgenin yazı kutusu (dış > orta > iç: KsEgikYerles üçlüsü; satırlar içte, yerleri USS'te).</summary>
        static OdBelgeYazi OdBelgeKur(VisualElement ust)
        {
            var b = new OdBelgeYazi { dis = U.Gecirgen(ust, "od-belge") };
            b.orta = U.Gecirgen(b.dis, "od-belge-orta");
            b.ic = U.Gecirgen(b.orta, "od-belge-ic");
            b.baslik = U.Kalin(b.ic, "", "od-belge-satir", "od-belge-baslik");
            b.ad = U.Kalin(b.ic, "", "od-belge-satir", "od-belge-ad");
            b.sirket = U.Yazi(b.ic, "", "od-belge-satir", "od-belge-sirket");
            b.bonus = U.Yazi(b.ic, "", "od-belge-satir", "od-belge-bonus");
            b.tarih = U.Yazi(b.ic, "", "od-belge-satir", "od-belge-tarih");
            return b;
        }

        /// <summary>Belgeye yazılacak şirket: oyundaysa oynanan şirket, menüdeyse albümü gösterilen yuvanın kaydındaki ad.</summary>
        string OdSirketAdi()
        {
            string ad = null;
            if (EconomyManager.I != null) ad = CompanyProfile.Name;
            else
            {
                int y = Tecrube.Yuva;
                if (y >= 0 && y < slotSaves.Length && slotSaves[y] != null) ad = slotSaves[y].companyName;
            }
            if (string.IsNullOrWhiteSpace(ad)) ad = companyName;
            return string.IsNullOrWhiteSpace(ad) ? Dil.L("Swift Courier") : ad.Trim();
        }

        /// <summary>Kartın kazanıldığı gün (gg.aa.yyyy); kayıtta yoksa (eski kayıt) null.</summary>
        static string OdTarihYazi(string id)
        {
            string t = UstalikAlbumu.AcilmaTarihi(id);
            if (string.IsNullOrEmpty(t)) return null;
            return DateTime.TryParseExact(t, "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out var gun)
                ? gun.ToString("dd.MM.yyyy", CultureInfo.InvariantCulture) : null;
        }

        /// <summary>Belgenin yazıları (dil değişince arayüz yeniden kurulur: kurulurken bir kez yazmak yeter).</summary>
        void OdBelgeDoldur(OdBelgeYazi b, UstalikAlbumu.Kart k)
        {
            if (b == null || k == null) return;
            U.Metin(b.baslik, Dil.L("BAŞARI BELGESİ"));
            U.Metin(b.ad, k.ad);
            U.Metin(b.sirket, Dil.F("{0} şirketine verilmiştir", OdSirketAdi()));
            U.Metin(b.bonus, k.bonusYazi);
            U.Metin(b.tarih, OdTarihYazi(k.id) ?? "Order Please");   // dil:yok (oyunun adı)
            b.yazilanG = b.yazilanY = -1f;   // yazı boyları metnin uzunluğuna bağlı: yeniden hesaplansın
        }

        /// <summary>Uzun metinde yazı boyunun çarpanı: 'sigan' harfe kadar tam boy, sonra harf sayısıyla küçülür (en az 0,6).</summary>
        static float OdBelgeSigdir(string metin, int sigan)
        {
            int n = string.IsNullOrEmpty(metin) ? 0 : metin.Length;
            return n <= sigan ? 1f : Mathf.Max(0.6f, sigan / (float)n);
        }

        /// <summary>
        /// Yazı kutusunu kâğıdın dörtgenine oturtur. q: köşeler (0–1; sol üst, sağ üst, sağ alt, sol alt), g × y: dörtgenin
        /// içinde durduğu resmin ekrandaki boyu (piksel). Boy değişmediyse bir şey yazmaz.
        /// </summary>
        static void OdBelgeYerles(OdBelgeYazi b, float[] q, float g, float y)
        {
            if (b == null || !OdBelgeDosya.Gecerli(q) || !(g > 1f) || !(y > 1f)) return;
            if (ReferenceEquals(b.dortgen, q) && Mathf.Abs(b.yazilanG - g) < 0.25f && Mathf.Abs(b.yazilanY - y) < 0.25f) return;
            b.dortgen = q;
            b.yazilanG = g;
            b.yazilanY = y;
            float ax = q[0] * g, ay = q[1] * y, bx = q[2] * g, by = q[3] * y, cx = q[4] * g, cy = q[5] * y, dx = q[6] * g, dy = q[7] * y;
            // paralelkenar: karşılıklı kenarların ortalaması (perspektif çok az: yeter)
            float ux = ((bx - ax) + (cx - dx)) * 0.5f, uy = ((by - ay) + (cy - dy)) * 0.5f;
            float vx = ((dx - ax) + (cx - bx)) * 0.5f, vy = ((dy - ay) + (cy - by)) * 0.5f;
            float en = Mathf.Max(1f, Mathf.Sqrt(ux * ux + uy * uy)), boy = Mathf.Max(1f, Mathf.Sqrt(vx * vx + vy * vy));
            KsEgikYerles(b.dis, b.orta, b.ic, (ax + bx + cx + dx) * 0.25f, (ay + by + cy + dy) * 0.25f, en, boy, ux, uy, vx, vy);
            b.baslik.style.fontSize = boy * 0.040f * OdBelgeSigdir(b.baslik.text, 18);
            b.ad.style.fontSize = boy * 0.068f * OdBelgeSigdir(b.ad.text, 17);
            b.sirket.style.fontSize = boy * 0.038f * OdBelgeSigdir(b.sirket.text, 34);
            b.bonus.style.fontSize = boy * 0.046f * OdBelgeSigdir(b.bonus.text, 28);
            b.tarih.style.fontSize = boy * 0.034f;
            b.baslik.style.letterSpacing = boy * 0.006f;
        }

        /// <summary>Duvardaki belgelerin yazı kutuları (OdOlcekle'den; olc: duvar pikseli → ekran pikseli).</summary>
        void OdBelgeDuvarYerles(float olc)
        {
            foreach (var o in odKartlar)
            {
                if (o.belge == null) continue;
                var yer = OdBelgeDosya.Bul(o.k.id);
                if (yer != null) OdBelgeYerles(o.belge, yer.duvar, o.yuva.g * olc, o.yuva.h * olc);
            }
        }

        /// <summary>Odak görünümü açılırken: belgeyse (ve kazanılmışsa) yazı kopyalarını doldurur, değilse gizler.</summary>
        void OdOdakBelgeAc(OdKart o, bool acik, bool yakinVar)
        {
            if (odOdakBelgeDuvar == null || odOdakBelgeYakin == null) return;
            var yer = o != null && acik && o.yuva.tur == "belge" ? OdBelgeDosya.Bul(o.k.id) : null;
            bool varMi = yer != null && OdBelgeDosya.Gecerli(yer.duvar);
            U.Goster(odOdakBelgeDuvar.dis, varMi);
            U.Goster(odOdakBelgeYakin.dis, varMi);
            if (!varMi) return;
            OdBelgeDoldur(odOdakBelgeDuvar, o.k);
            OdBelgeDoldur(odOdakBelgeYakin, o.k);
            odOdakBelgeDuvar.dortgen = yer.duvar;
            // yakın çekim henüz üretilmemişse ortadaki resim de duvar kırpıntısı: aynı dörtgen
            odOdakBelgeYakin.dortgen = yakinVar && OdBelgeDosya.Gecerli(yer.yakin) ? yer.yakin : yer.duvar;
        }

        /// <summary>Odak görünümünde her kare: yazı kopyaları resimlerle aynı boyda ve aynı saydamlıkta (gecis: 0 duvar … 1 yakın).</summary>
        void OdOdakBelgeKare(float g, float y, float gecis)
        {
            if (odOdakBelgeDuvar == null || odOdakBelgeYakin == null || odOdakBelgeDuvar.dis.style.display == DisplayStyle.None) return;
            OdBelgeYerles(odOdakBelgeDuvar, odOdakBelgeDuvar.dortgen, g, y);
            OdBelgeYerles(odOdakBelgeYakin, odOdakBelgeYakin.dortgen, g, y);
            odOdakBelgeYakin.dis.style.opacity = gecis;
            odOdakBelgeDuvar.dis.style.opacity = 1f - gecis * gecis;
        }
    }
}
