using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u367: Kayıtlı oyunlar ekranının kâğıt düğmeleri, kâğıdın kendi dilinde (Erman: "Yükle / Yeni şirket kur / Sil daha uyumlu
    /// ve kaliteli olsun"). Yuvalar panoya kıskaçla tutturulmuş dosya kâğıtları; düğmeler de kâğıda basılmış / çizilmiş:
    ///  • "Yükle" (eski kayıtta "Yine de aç"): kâğıdın altına basılmış büyük LASTİK DAMGA kutusu; mürekkebi yuvanın şirket renginin
    ///    koyusu (kâğıtta her renkte okunur), yüzünde aynı rengin hafif izi. Üstüne gelince damganın yüzü bant rengiyle dolar,
    ///    yazı karşıt renge döner; basınca kararır ve 1 px iner. Yerinden oynamaz (hafif eğik durur).
    ///  • "+ Yeni şirket kur": boş kâğıdın ortasında kurşun kalemle çizilmiş kutu, içinde kalemle çizilmiş daire ve "+"; üstüne
    ///    gelince fosforlu kalem sürülür ve çizgiler koyulaşır.
    ///  • "Sil" / "Sıfırla": küçük kırmızı mürekkep damgası, çöp kutusu simgesiyle. Onay akışı aynen: "Evet, sil" dolu kırmızı
    ///    damga, "Vazgeç" kalemle çizilmiş küçük kutu.
    /// Dokular beyaz, mürekkep alfada (Resources/UI/KayitlarDugme, Tools/kayitlar_dugme_doku.py); boyama ve katmanların
    /// saydamlığı KayitlarSahne.uss (klasik) ve KayitlarToon.uss (toon) > u367. Şirkete bağlı renkler (mürekkep, dolgu, karşıt yazı)
    /// satır içi; hover / basılı hâller yalnız katmanların saydamlığıyla (USS) değişir, satır içi renk USS'i ezmez.
    /// Dokular yoksa eski düğmeler (kys-yukle / kys-yeni / kys-tehlike) aynen kurulur.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>u367: kapatmak için false (eski kargo etiketi / düz düğmeler geri gelir).</summary>
        static readonly bool KysKagitDugmeler = true;
        const string KysdKlasor = "UI/KayitlarDugme/";   // dil:yok
        static bool kysdArandi, kysdVar;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void KysdSifirla() { kysdArandi = false; kysdVar = false; }

        /// <summary>Düğme dokularının hepsi var mı (bir kez bakılır).</summary>
        static bool KysdVar()
        {
            if (!KysKagitDugmeler) return false;
            if (kysdArandi) return kysdVar;
            kysdArandi = true;
            kysdVar = true;
            foreach (var ad in new[] { "damga_cerceve", "damga_dolgu", "kalem_kutu", "kalem_arti", "fosfor", "cop" })   // dil:yok
                if (Resources.Load<Texture2D>(KysdKlasor + ad) == null) { kysdVar = false; break; }
            return kysdVar;
        }

        /// <summary>Rengin algılanan parlaklığı (0–1; sRGB'den yaklaşık doğrusal).</summary>
        static float KysdParlaklik(Color c)
        {
            float r = Mathf.Pow(Mathf.Clamp01(c.r), 2.2f), g = Mathf.Pow(Mathf.Clamp01(c.g), 2.2f), b = Mathf.Pow(Mathf.Clamp01(c.b), 2.2f);
            return 0.2126f * r + 0.7152f * g + 0.0722f * b;
        }

        /// <summary>Şirket renginden damga mürekkebi: aynı ton, kâğıtta okunacak kadar koyu (parlaklık ≤ 0,11). Grimsi
        /// (doygunluğu çok düşük) renkte koyu kahve-siyah mürekkep.</summary>
        static Color KysdMurekkep(Color c)
        {
            Color.RGBToHSV(c, out float h, out float s, out float v);
            if (s < 0.12f) return new Color(0.17f, 0.15f, 0.14f);
            s = Mathf.Clamp(s * 1.05f, 0.45f, 0.95f);
            v = Mathf.Min(v, 0.62f);
            var m = Color.HSVToRGB(h, s, v);
            for (int i = 0; i < 16 && KysdParlaklik(m) > 0.11f; i++)
            {
                v *= 0.9f;
                m = Color.HSVToRGB(h, s, v);
            }
            return m;
        }

        /// <summary>Dolu damganın üstündeki yazı: açık dolguda koyu mürekkep, koyu dolguda kâğıt rengi.</summary>
        Color KysdKarsit(Color dolgu) =>
            KysdParlaklik(dolgu) > 0.30f ? (kysToon ? new Color(0.14f, 0.10f, 0.23f) : new Color(0.13f, 0.11f, 0.09f))
                                         : new Color(1f, 0.975f, 0.93f);

        /// <summary>"Yükle" / "Yine de aç": yuvanın şirket renginde lastik damga kutusu. ana: kaydın ana rengi.</summary>
        Button KysYukleDugme(VisualElement ust, string metin, Action tik, Color ana)
        {
            if (!KysdVar()) return KysDugme(ust, metin, tik, "kys-yukle");
            var b = KysDugme(ust, "", tik, "kys-ozel", "kys-yd");
            b.text = "";
            Color murekkep = KysdMurekkep(ana);
            Color dolgu = KysYuvaRengi(ana);   // kâğıttaki bandın rengi (katmanlarla aynı)
            dolgu.a = 1f;
            var yuz = U.Gecirgen(b, "kys-yd-dolgu");
            yuz.style.unityBackgroundImageTintColor = dolgu;
            U.Gecirgen(b, "kys-yd-bas");   // basılıyken kararma (USS)
            var cer = U.Gecirgen(b, "kys-yd-cerceve");
            cer.style.unityBackgroundImageTintColor = murekkep;
            string yazi = BuyukHarf(metin);
            KysdSatir(b, yazi, murekkep, false);
            KysdSatir(b, yazi, KysdKarsit(dolgu), true);
            return b;
        }

        /// <summary>Damganın yazı satırı (ok simgesi + yazı). İki tane kurulur: normal (mürekkep) ve "ters" (dolu yüzde); üstüne
        /// gelince USS saydamlıkla değiştirir.</summary>
        static void KysdSatir(VisualElement b, string yazi, Color renk, bool ters)
        {
            var s = U.Gecirgen(b, "kys-yd-satir");
            if (ters) s.AddToClassList("ters");
            var ok = U.Gecirgen(s, "kys-yd-simge");
            ok.style.backgroundImage = new StyleBackground(Icons.Get(Icons.Kind.Play));   // düz beyaz şekil: mürekkebe boyanır
            ok.style.unityBackgroundImageTintColor = renk;
            var l = U.Kalin(s, yazi, "kys-yd-yazi");
            l.style.color = renk;
        }

        /// <summary>"Sil" / "Sıfırla" (dolu: false) ve onaydaki "Evet, sil" / "Evet, sıfırla" (dolu: true): kırmızı mürekkep damgası,
        /// çöp kutusu simgesiyle. Renkler USS'te.</summary>
        static Button KysSilDugme(VisualElement ust, string metin, Action tik, bool dolu)
        {
            if (!KysdVar()) return dolu ? KysDugme(ust, metin, tik, "kys-kucuk", "kys-tehlike", "dolu") : KysDugme(ust, metin, tik, "kys-kucuk", "kys-tehlike");
            var b = KysDugme(ust, "", tik, "kys-ozel", "kys-sd", dolu ? "dolu" : null);
            b.text = "";
            U.Gecirgen(b, "kys-sd-dolgu");
            U.Gecirgen(b, "kys-sd-cerceve");
            var s = U.Gecirgen(b, "kys-sd-satir");
            U.Gecirgen(s, "kys-sd-cop");
            U.Kalin(s, BuyukHarf(metin), "kys-sd-yazi");
            return b;
        }

        /// <summary>Onaydaki "Vazgeç": kurşun kalemle çizilmiş küçük kutu.</summary>
        static Button KysVazgecDugme(VisualElement ust, string metin, Action tik)
        {
            if (!KysdVar()) return KysDugme(ust, metin, tik, "kys-kucuk");
            var b = KysDugme(ust, "", tik, "kys-ozel", "kys-vz");
            b.text = "";
            U.Gecirgen(b, "kys-vz-cizgi");
            U.Kalin(b, metin, "kys-vz-yazi");
            return b;
        }

        /// <summary>"+ Yeni şirket kur": boş kâğıdın ortasında kalemle çizilmiş kutu, daire içinde "+" ve yazı. Kutu boş alanı
        /// doldurur (KayitlarSahne.uss > .kys-alt-bos); metnin başındaki "+" çizimde olduğu için atılır.</summary>
        static Button KysYeniDugme(VisualElement ust, string metin, Action tik)
        {
            if (!KysdVar()) return KysDugme(ust, metin, tik, "kys-yeni");
            var b = KysDugme(ust, "", tik, "kys-ozel", "kys-yk");
            b.text = "";
            U.Gecirgen(b, "kys-yk-fosfor");
            U.Gecirgen(b, "kys-yk-kutu");
            var ic = U.Gecirgen(b, "kys-yk-ic");
            U.Gecirgen(ic, "kys-yk-arti");
            string yazi = (metin ?? "").TrimStart('+', ' ').Trim();
            U.Kalin(ic, yazi.Length > 0 ? yazi : metin, "kys-yk-yazi");
            return b;
        }

        /// <summary>Boş yuvanın alt kısmı kalem kutusunu kâğıdın boş ortasına yayar (dokular yoksa eski yerleşim).</summary>
        static void KysBosAltYay(VisualElement esnek, VisualElement alt)
        {
            if (!KysdVar()) return;
            esnek?.AddToClassList("kys-esnek-bos");
            alt?.AddToClassList("kys-alt-bos");
        }
    }
}
