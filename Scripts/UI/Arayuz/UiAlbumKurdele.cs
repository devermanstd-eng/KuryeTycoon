using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ödül duvarının üst kısmı, "ödül kurdelesi" teması (OdUstStil = 2). Sahnedeki madalya kurdeleleri, çerçeveli belgeler ve
    /// mühürlerle aynı aileden; dokular Resources/UI/OdulArayuz/ (Tools/odul_kurdele.py; klasik ve *_toon), görünüm
    /// OdulDuvari.uss / OdulDuvariToon.uss > "üst kısım: ödül kurdelesi".
    ///  • Geri (od-kgeri): pilili küçük ödül rozeti (ortasındaki yaldız düğmede ok dokuda) + arkasından sağa uzanan çatallı
    ///    kısa saten kurdele; yazı kurdelede (ok yazıdan atılır). Üstüne gelince hafifçe kalkar, parlar (od-kgeri-parlak),
    ///    gölgesi uzar (od-kgeri-golge); basınca iner. Yazı rengi değişmez.
    ///  • Başlık (od-kurdele): duvara iki çiviyle tutturulmuş bordo saten ödül kurdelesi; kenarlarında yaldız şerit, iki ucu
    ///    arkaya kıvrılıp çatallı kuyrukla biter. 9 dilimli: orta, yazı kadar esner (uzun diller), uçlar sabit. Üstünde yaldız
    ///    "Ödül duvarı" (iki yanında küçük yıldız), altında "3. yuva · 9 / 11 kart açıldı". Sayfa sayıları yok (pano
    ///    başlıklarında yazıyor).
    ///  • Açıklama üstte durmaz: kurdelenin yanında çiviye asılı "?" madalyonu (od-soru). u389: üstüne gelince yalnız
    ///    parlar; TIKLAYINCA mühürlü fildişi belge ekranın ortasında, ödüllerin odak görünümüyle aynı bulanık / karartılmış
    ///    arka planın önünde açılır (UiAlbumYardimOdak.cs; eskiden üstüne gelince madalyonun altında açılıyordu).
    /// Çeviri: yeni metin yok ("Ödül duvarı", "{0}. yuva", "{0} / {1} kart açıldı." ve açıklama zaten vardı).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Ödül duvarının üst kısmı: 3 = sahnenin parçası (u382; UiAlbumUstSahne.cs: Blender'da duvara eklenen ceviz +
        /// pirinç onur levhası, zincirle sarkan Geri plakası, "?" kargo etiketi; dosyaları yoksa ya da pencere darsa kurdeleye
        /// düşer), 2 = ödül kurdelesi (u381), 1 = u371 (çiviye asılı kraft Geri etiketi, boyalı ahşap tabela + zımbalı özet
        /// şeridi, bantlı not). Eski kodlar duruyor: 2 ya da 1 yapınca aynen geri gelir.</summary>
        public static readonly int OdUstStil = 3;

        Label odAltBaslik;
        Button odSoru;

        /// <summary>OdPerdeKur'dan (OdUstStil == 2): Geri rozeti, başlık kurdelesi ve "?" madalyonu. Belge ayrıca: OdKBelgeKur.</summary>
        void OdUstKurdeleKur(VisualElement ust)
        {
            ust.AddToClassList("od-ust-kurdele");

            var geri = U.Dugme(ust, "", OdulDuvariKapat, "od-kdg", "od-kgeri");
            geri.tooltip = Dil.L("Geri dön (Esc)");
            U.Gecirgen(geri, "od-kgeri-golge");
            U.Gecirgen(geri, "od-kgeri-doku");
            U.Gecirgen(geri, "od-kgeri-parlak");
            // ok rozetin düğmesinde (dokuda): yazının başındaki "← " atılır (çeviriler de okla başlıyor)
            var geriYazi = U.Kalin(geri, Dil.L("← Geri").TrimStart('\u2190', ' ').Trim(), "od-kgeri-yazi");

            var kurdele = U.Gecirgen(ust, "od-kurdele");
            U.Gecirgen(kurdele, "od-kurdele-doku");
            var satir = U.Gecirgen(kurdele, "od-kurdele-satir");
            U.Gecirgen(satir, "od-kurdele-sus");
            odBaslik = U.Kalin(satir, "", "od-kbaslik");
            U.Gecirgen(satir, "od-kurdele-sus", "sag");
            odAltBaslik = U.Yazi(kurdele, "", "od-kalt");
            odOzet = null;

            odSoru = U.Dugme(ust, "", () => OdYardimOdakAc(odSoru), "od-kdg", "od-soru");
            U.Gecirgen(odSoru, "od-soru-golge");
            U.Gecirgen(odSoru, "od-soru-doku");
            U.Gecirgen(odSoru, "od-soru-parlak");
            var soruYazi = U.Kalin(odSoru, "?", "od-soru-yazi");   // dil:yok

            OdElYazisi(geriYazi, odBaslik, odAltBaslik, soruYazi);
        }

        /// <summary>OdPerdeKur'dan (OdUstStil >= 2): açıklama metninin kaynağı. Ekranda durmaz (hiçbir yere eklenmez): OdYenile
        /// metni buna yazar, "?"ye tıklanınca açılan odak (UiAlbumYardimOdak.cs) buradan okur.</summary>
        void OdKBelgeKur()
        {
            odYardim = U.Yazi(null, "");
        }

        /// <summary>OdYenile'den (OdUstStil == 2): kurdelenin yazıları. Başlık yalnız "Ödül duvarı"; yuva ve açılan kart sayısı
        /// alt satırda (cümle sonu noktası atılır). Sayfa sayıları yok.</summary>
        void OdUstKurdeleYaz(int acik, int toplam)
        {
            U.Metin(odBaslik, Dil.L("Ödül duvarı"));
            string sayi = Dil.F("{0} / {1} kart açıldı.", acik, toplam).TrimEnd('.', '\u3002', ' ');
            U.Metin(odAltBaslik, Dil.F("{0}. yuva", Tecrube.Yuva + 1) + " · " + sayi);
        }
    }
}
