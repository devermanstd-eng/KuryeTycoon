using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem görünümde "masa" ekranları: gün sonu, fatura kâğıdı, kart seçimi, iflas ve dönüşüm. Ne zaman açılıp kapandıkları, seçenekleri
    /// ve hesapları UiMasa.cs'te aynen; burada yalnız görünüm var. Hepsi olay kartının kalıbında: başlık, en çok üç büyük sayı, kısa metin,
    /// tek ana düğme; dökümler ve uzun metinler "?" ile açılır. Bir ekran kurulurken hata çıkarsa olay düz olay kartıyla gösterilir (UiMasa).
    /// Stil: Resources/UI/Arayuz/Krem/MasaKrem.uss, "ko-" sınıfları: OlayKartiKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        bool kremMasaAcik;   // "?" açık mı (ekran değişince kapanır)

        /// <summary>ev null: elle açılan fatura.</summary>
        void MasaKremKur(GameEvent ev)
        {
            if (ev == null) { FaturaKagidiKur(null, SeciliFatura()); return; }
            switch (ev.gorunum)
            {
                case "gunsonu": GunSonuKremKur(ev); break;
                case "kartsec": KartSecKur(ev); break;
                case "fatura": FaturaKagidiKur(ev, ev.veri as Fatura); break;
                case "donusum": DonusumKur(ev); break;
                case "iflas": IflasKur(ev); break;
                default: throw new InvalidOperationException("bilinmeyen görünüm: " + ev.gorunum);   // dil:yok
            }
        }

        // ------------------------------------------------------------------ ortak parçalar

        /// <summary>Ortadaki kart: 3B simge, başlık ve soluk alt başlık; soru: sağda "?" (kremMasaAcik). Dönüş: içerik sütunu.</summary>
        VisualElement KremMasaKart(string simge, string baslik, string alt, bool soru, float en = 640f)
        {
            var kart = U.El(U.Gecirgen(masaPerde, "masa-sahne"), "modal-kart", "masa-kart", "km-kart");
            kart.style.width = en;
            kart.style.maxHeight = Mathf.Max(200f, UiEkranYuksekligi - 40f);
            var ust = K.Sira(kart, "ko-ust");
            V2Simge(ust, simge, "ko-3d");
            var g = K.Kolon(ust, "k-esnek");
            K.Yazi(g, baslik, "k-sar", "ko-baslik");
            if (!string.IsNullOrEmpty(alt)) K.Yazi(g, alt, "k-soluk", "k-sar", "km-alt-baslik");
            if (soru)
            {
                var s = U.Tikla(K.Yazi(ust, "?", "k-soru", "ko-soru"), () => { if (MasaTikSerbest()) kremMasaAcik = !kremMasaAcik; });
                U.Sinif(s, "acik", kremMasaAcik);
            }
            return K.Kolon(kart, "ko-ic");
        }

        static VisualElement KremMasaSayilar(VisualElement ic) => K.Sayilar(K.Kart(ic, "ko-sayilar"));

        static K.SayiP KremMasaSayi(VisualElement ust, string ad, string deger, string ton = null)
        {
            var s = K.BuyukSayi(ust, ad);
            s.Ayarla(deger, ton);
            return s;
        }

        /// <summary>"?" açıkken görünen, kendi içinde kayan döküm alanı.</summary>
        static VisualElement KremMasaDokum(VisualElement ic)
        {
            var k = K.Kaydir(K.Kart(ic, "km-dokum"));
            k.AddToClassList("ko-ayrinti");
            return k.contentContainer;
        }

        static void KremMasaMetin(VisualElement ust, string m)
        {
            if (string.IsNullOrEmpty(m)) return;
            K.Yazi(ust, m.Trim(), "k-sar", "km-dokum-yazi").enableRichText = true;
        }

        static void KremMasaEtiket(VisualElement ust, string simge, string yazi, string ton = null)
        {
            var e = K.Sira(ust, "ko-etiket", ton == "k-iyi" ? "iyi" : ton == "k-kotu" ? "kotu" : "notr");
            K.Simge(e, simge, 20f);
            K.Yazi(e, yazi, ton);
        }

        static string KalanGunYazisi(int g) => g < 0 ? Dil.F("{0} gün gecikti", -g) : g == 0 ? Dil.L("Bugün son gün") : Dil.F("{0} gün kaldı", g);

        // ------------------------------------------------------------------ gün sonu

        void GunSonuKremKur(GameEvent ev)
        {
            var v = ev.veri as GunSonuVerisi;
            if (v == null) throw new InvalidOperationException("gün sonu verisi yok");   // dil:yok
            var f = Faturalar.I;
            bool fat = f != null && Faturalar.Etkin;
            var ic = KremMasaKart("takvim", Dil.L("Gün sonu"), v.tarih, true, 680f);

            var s = KremMasaSayilar(ic);
            KremMasaSayi(s, Dil.L("Net kâr"), (v.net >= 0 ? "+" : "−") + Ft(Math.Abs(v.net)), v.net >= 0 ? "k-iyi" : "k-kotu");
            KremMasaSayi(s, Dil.L("Teslimat"), v.teslimat.ToString());
            KremMasaSayi(s, Dil.L("Kasa"), Ft(v.kasa), v.kasa < 0 ? "k-kotu" : null);

            var e = U.Gecirgen(ic, "ko-etiketler", "km-etiketler");
            KremMasaEtiket(e, v.iptal > 0 ? "uyari" : "tik", v.iptal > 0 ? Dil.F("{0} iptal", v.iptal) + $" · %{v.iptalOrani * 100f:0}" : Dil.L("iptal yok"),
                           v.iptalOrani > 0.05f ? "k-kotu" : v.iptal == 0 ? "k-iyi" : null);
            if (v.itibarVar)
            {
                float d = v.itibarDegisim;
                KremMasaEtiket(e, "itibar", v.itibar.ToString("0.0") + (Mathf.Abs(d) >= 0.005f ? (d > 0f ? "  +" : "  −") + Mathf.Abs(d).ToString("0.00") : ""),
                               d > 0.005f ? "k-iyi" : d < -0.005f ? "k-kotu" : null);
            }
            if (!string.IsNullOrEmpty(v.gununKuryesi)) KremMasaEtiket(e, "kupa", v.gununKuryesi + " · " + Dil.F("{0} paket", v.gununKuryesiPaket));

            // sıradaki fatura: kasanın yettiği kadar dolu; basınca fatura açılır
            var x = fat ? f.Siradaki : null;
            if (x != null)
            {
                int g = f.KalanGun(x);
                long serbest = Math.Max(0L, EconomyManager.I.FreeCash);
                var h = K.HedefCubugu(ic, "fis");
                h.kok.AddToClassList("km-fatura-serit");
                h.kok.AddToClassList("tiklanir");
                U.Tikla(h.kok, () => MasaSec(0, () => FaturaKagidiniAc(x.no)));
                float oran = x.Kalan > 0 ? Mathf.Clamp01(serbest / (float)x.Kalan) : 1f;
                h.Ayarla(x.ad, oran, Ft(x.Kalan) + " · " + KalanGunYazisi(g), oran >= 1f ? K.Yesil : g <= 1 ? K.Kirmizi : K.Sari);
                if (g < 0) K.Ton(h.deger, "k-kotu");
            }

            if (kremMasaAcik)
            {
                var d = KremMasaDokum(ic);
                K.KV(d, Dil.L("Gelir"), Ft(v.gelir));
                K.KV(d, "   " + Dil.L("komisyon"), Ft(v.komisyon));
                K.KV(d, "   " + Dil.L("teslimat ücreti"), Ft(v.ucret));
                if (v.digerGelir > 0) K.KV(d, "   " + Dil.L("diğer"), Ft(v.digerGelir));
                K.KV(d, Dil.L("Gider"), (v.gider > 0 ? "−" : "") + Ft(v.gider));
                if (v.kuryeHakedis > 0) KremMasaMetin(d, Dil.F("bunun {0}'ı kurye hakedişi", Ft(v.kuryeHakedis)));
                if (v.kasaDegisimVar) K.KV(d, Dil.L("Kasa"), Dil.L("dünden ") + (v.kasaDegisim >= 0 ? "+" : "−") + Ft(Math.Abs(v.kasaDegisim)), v.kasaDegisim >= 0 ? "k-iyi" : "k-kotu");
                K.KV(d, Dil.L("Harcanabilir"), Ft(v.serbest), v.serbest < 0 ? "k-kotu" : null);
                K.Cizgi(d);
                KremMasaMetin(d, ev.body);
                if (ev.choices.Count > 1)
                    K.Dugme(d, Dil.L("Gün sonu ekranını kapat (Ayarlar'dan açılır)"), () => MasaSec(1), "k-alt-ara", "km-kapat");
            }

            var alt = K.Sira(ic, "km-alt");
            K.Dugme(alt, Dil.L("Geliştirme"), () => MasaSec(0, () => SekmeyeGit(Tab.Gelistirmeler)), "km-yan");
            if (fat && !f.KumarBugunOynandi)
            {
                long bahis = Math.Max(0L, EconomyManager.I.FreeCash) / 4 / 4000 * 4000;
                if (bahis > 0)
                    K.Dugme(alt, Dil.L("Çift ya da hiç") + " · " + Ft(bahis), () => AskConfirm(Dil.L("Çift ya da hiç"),
                        Dil.F("Harcanabilir paranın dörtte biri, {0} ortaya konacak. %{1:0} ihtimalle iki katı geri gelir, yoksa gider. Günde bir kez.", Ft(bahis), f.KumarSansi * 100f),
                        Dil.L("At"), () => f.CiftYaDaHic(bahis)), "k-ara", "km-yan");
            }
            K.Dugme(alt, Dil.L("Devam"), () => MasaSec(0), "k-ana", "k-byk", "k-esnek", "k-ara");
        }
    }
}
