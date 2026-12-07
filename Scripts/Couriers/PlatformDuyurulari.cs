using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Platform duyuruları (u101): gerçek kurye uygulamalarının "gelen kutusu" bildirimleri gibi, üstünde maskot tilkinin
    /// küçük 3D çizimi olan mesajlar. Kuryenin telefonundaki Gelen kutusunda (UiTelefon.PageInbox) kart olarak görünür;
    /// ilk gün rehberinin kartları da aynı çizimleri kullanır (Tutorial.cs: TutorialStepDef.gorsel).
    ///  • Çizimler: Resources/Gorsel/Maskot/fox_msg_&lt;ad&gt;.png (Blender: FoxCourier betiği; şeffaf zemin, kare).
    ///    Dosya yoksa mesaj çizimsiz gösterilir (hata vermez).
    ///  • Tetikleyiciler: yağmur / fırtına (yağmurluk), kar / soğuk (şemsiye), hesap kesimi (uzanmış), ödeme yatınca
    ///    (kitap), kimlik doğrulaması (gözlüklü), yeni hesap açılınca (portre). Aynı tür hava duyurusu günde bir kez gider.
    ///  • Gelen kutusu kayda girmez (eskisi gibi; kayıttan sonra boş başlar).
    /// </summary>
    public static class PlatformDuyurulari
    {
        public const string Yagmurluk = "raincoat";
        public const string Portre = "portrait";
        public const string Semsiye = "umbrella";
        public const string Uzanmis = "lying";
        public const string Kitap = "reading";
        public const string Gozluk = "glasses";

        // İlk gün rehberinin her adımına özel çizimler (Tutorial.cs)
        public const string RehberHosGeldin = "tut_welcome";
        public const string RehberSiparisler = "tut_orders";
        public const string RehberKuryeler = "tut_couriers";
        public const string RehberKayitlar = "tut_registration";
        public const string RehberDukkanlar = "tut_shops";
        public const string RehberHedefler = "tut_goals";
        public const string RehberHiz = "tut_speed";
        public const string RehberHazir = "tut_ready";

        const string Klasor = "Gorsel/Maskot/fox_msg_";

        static readonly Dictionary<string, Texture2D> onbellek = new Dictionary<string, Texture2D>();
        static int sonYagmurGunu = -1, sonKisGunu = -1;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            onbellek.Clear();
            sonYagmurGunu = -1;
            sonKisGunu = -1;
        }

        /// <summary>Çizim dokusu (yoksa null). Ad boşsa null.</summary>
        public static Texture2D Gorsel(string ad)
        {
            if (string.IsNullOrEmpty(ad)) return null;
            if (onbellek.TryGetValue(ad, out var t) && t != null) return t;
            t = Resources.Load<Texture2D>(Klasor + ad);
            onbellek[ad] = t;
            return t;
        }

        /// <summary>Bütün kuryelerin gelen kutusuna aynı duyuru.</summary>
        public static void Herkese(string gorsel, string baslik, string metin)
        {
            if (CourierManager.I == null) return;
            foreach (var c in CourierManager.I.Couriers) c.AddDuyuru(gorsel, baslik, metin);
        }

        /// <summary>Hava değişince (WeatherSystem.Uygula): yağmur / fırtına ve kar / soğuk için günde bir duyuru.</summary>
        public static void HavaDegisti(WeatherKind k)
        {
            int gun = GameClock.I != null ? GameClock.I.Day : 0;
            if (k == WeatherKind.Yagmurlu || k == WeatherKind.Firtina)
            {
                if (sonYagmurGunu == gun) return;
                sonYagmurGunu = gun;
                Herkese(Yagmurluk, k == WeatherKind.Firtina ? Dil.L("Fırtına uyarısı") : Dil.L("Yağmur uyarısı"),
                        Dil.L("Yollar kaygan, görüş azalıyor. Hızını yola göre ayarla, yağmurluğunu giy ve paketleri ıslatmadan teslim et. ") +
                        Dil.L("Kötü havada siparişler artar, kendine dikkat ederek çalış."));
            }
            else if (k == WeatherKind.Karli || k == WeatherKind.Soguk)
            {
                if (sonKisGunu == gun) return;
                sonKisGunu = gun;
                Herkese(Semsiye, k == WeatherKind.Karli ? Dil.L("Kar uyarısı") : Dil.L("Soğuk hava hatırlatması"),
                        Dil.L("Kış geldi: buzlanma ve kar teslimatları yavaşlatabilir. Yola daha erken çık, sıcak giyin ve gerekiyorsa mola ver. ") +
                        Dil.L("Aracının ve ekipmanının kışa hazır olduğundan emin ol."));
            }
        }

        /// <summary>Ayın 15'i ve son günü hesap kesilince (EconomyManager.CutPayPeriod), kesilen her kuryeye.</summary>
        public static void HesapKesildi(Courier c, long tutar)
        {
            c?.AddDuyuru(Uzanmis, Dil.L("Hesap dönemi kapandı"),
                Dil.F("Bu dönemki kazancın {0}. 1–2 iş günü içinde hesabına yatacak. Nakit borcun varsa kesintiye uğramamak için kapatmayı unutma.", GameData.Ft(tutar)));
        }

        /// <summary>Hakediş hesabına yatınca (Courier.OnPaid).</summary>
        public static void OdemeYatti(Courier c, long tutar)
        {
            c?.AddDuyuru(Kitap, Dil.L("Ödemen yattı"),
                Dil.F("Hesabına {0} yattı. Tutar beklediğinden farklıysa Destek > Ödemeler'de nasıl hesaplandığını okuyabilirsin.", GameData.Ft(tutar)));
        }

        /// <summary>Kimlik doğrulaması onaylanınca (KacakCalisma.SelfieIste).</summary>
        public static void KimlikDogrulandi(Courier c)
        {
            c?.AddDuyuru(Gozluk, Dil.L("Hesabın güvende"),
                Dil.L("Kimlik doğrulaması için gönderdiğin selfie onaylandı. Hesabını yalnızca senin kullandığından emin olmak için ara sıra tekrar isteyebiliriz."));
        }

        /// <summary>Yeni kurye hesabı açılınca (KayitSistemi).</summary>
        public static void HosGeldin(Courier c)
        {
            if (c == null) return;
            string sirket = string.IsNullOrEmpty(CompanyProfile.Name) ? "ekibe" : CompanyProfile.Name + " ailesine";
            c.AddDuyuru(Portre, Dil.L("Hoş geldin!"),
                Dil.F("Hesabın açıldı, {0} hoş geldin. Uygulamayı açıp çevrimiçi olduğunda teklifler gelmeye başlar. Sorun olursa Destek her zaman burada.", sirket));
        }
    }
}
