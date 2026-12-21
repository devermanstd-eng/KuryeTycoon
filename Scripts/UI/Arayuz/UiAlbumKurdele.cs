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
    ///  • Açıklama üstte durmaz: kurdelenin yanında çiviye asılı "?" madalyonu (od-soru). Üstüne gelince (ya da tıklayınca)
    ///    altında mühürlü fildişi belge (od-kbelge) açılır; fare çekilince kapanır. Belge perdenin çocuğu (duvardaki ödüllerin
    ///    üstünde çizilsin diye OdPerdeKur'da duvardan sonra eklenir), yeri madalyonun altına koddan yazılır.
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
        VisualElement odKBelge;
        bool odKBelgeAcik;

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

            odSoru = U.Dugme(ust, "", OdKBelgeTikla, "od-kdg", "od-soru");
            U.Gecirgen(odSoru, "od-soru-golge");
            U.Gecirgen(odSoru, "od-soru-doku");
            U.Gecirgen(odSoru, "od-soru-parlak");
            var soruYazi = U.Kalin(odSoru, "?", "od-soru-yazi");   // dil:yok
            odSoru.RegisterCallback<PointerEnterEvent>(_ => OdKBelgeGoster(true));
            odSoru.RegisterCallback<PointerLeaveEvent>(_ => OdKBelgeGoster(false));

            OdElYazisi(geriYazi, odBaslik, odAltBaslik, soruYazi);
        }

        /// <summary>OdPerdeKur'dan, duvardan sonra (OdUstStil == 2): açıklama belgesi. Duvardaki ödüllerin üstünde, odak
        /// görünümünün altında çizilir; fareyi tutmaz. Kapalıyken saydam (USS: .acik ile belirir).</summary>
        void OdKBelgeKur()
        {
            odKBelgeAcik = false;
            odKBelge = U.Gecirgen(odPerde, "od-kbelge");
            U.Gecirgen(odKBelge, "od-kbelge-doku");
            odYardim = U.Yazi(odKBelge, "", "od-kbelge-yazi");
            OdElYazisi(odYardim);
        }

        /// <summary>Tıklama: fare üstündeyken belge zaten açık (açık kalır); hover kaçtıysa tıklama açar. Fare çekilince kapanır.</summary>
        void OdKBelgeTikla() => OdKBelgeGoster(true);

        void OdKBelgeGoster(bool goster)
        {
            if (odKBelge == null || odSoru == null || odPerde == null) return;
            if (goster == odKBelgeAcik) return;
            odKBelgeAcik = goster;
            if (goster)
            {
                // madalyonun altına; sağdan taşacaksa sola çekilir
                var r = odSoru.worldBound;
                var p = odPerde.WorldToLocal(new Vector2(r.xMin, r.yMax));
                float en = odKBelge.resolvedStyle.width;
                if (float.IsNaN(en) || en < 1f) en = 336f;
                float perdeEn = odPerde.resolvedStyle.width;
                float sol = p.x - 16f;
                if (!float.IsNaN(perdeEn) && perdeEn > 1f) sol = Mathf.Clamp(sol, 12f, Mathf.Max(12f, perdeEn - en - 24f));
                odKBelge.style.left = sol;
                odKBelge.style.top = p.y + 6f;
            }
            U.Sinif(odKBelge, "acik", goster);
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
