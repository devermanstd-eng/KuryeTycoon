using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// Ana menünün (garaj) ışığını ve havasını denemek için: gün dönemini ve havayı zorlar (AnaMenuIsik.ZorlaDonem / ZorlaHava).
    /// Play'de ana menü açıkken seç; bir saniye içinde geçer. Dönemde "Saate göre" bilgisayar saatine, havada "Rastgele" oyunun
    /// hava tablosundan (gerçek ayın mevsimi) çekilişe döner; "Şimdi yeniden çek" beklemeden yeni hava çeker. Zorlama oturum
    /// boyunca kalır (kayda yazılmaz). "Ayrıntı" öğeleri canlı ayrıntıları (UiAnaMenuDetay.cs) beklemeden gösterir: telefona bildirim,
    /// geçen arabanın farları (u400: yalnız dönem akşam / gece iken; önce Dönem: gece seç), güç istasyonunun şarjını dolmaya yakın bir yüzdeye çekme.
    /// </summary>
    public static class AnaMenuIsikDeneme
    {
        const string Kok = "Kurye Tycoon/Deneme: Ana menü ışığı/";

        [MenuItem(Kok + "Dönem: saate göre (otomatik)", false, 0)] static void Otomatik() => Donem(-1);
        [MenuItem(Kok + "Dönem: sabah", false, 1)] static void Sabah() => Donem((int)AnaMenuIsik.Donem.Sabah);
        [MenuItem(Kok + "Dönem: öğle", false, 2)] static void Ogle() => Donem((int)AnaMenuIsik.Donem.Ogle);
        [MenuItem(Kok + "Dönem: ikindi (altın saat)", false, 3)] static void Ikindi() => Donem((int)AnaMenuIsik.Donem.Ikindi);
        [MenuItem(Kok + "Dönem: akşam (mavi saat)", false, 4)] static void Aksam() => Donem((int)AnaMenuIsik.Donem.Aksam);
        [MenuItem(Kok + "Dönem: gece", false, 5)] static void Gece() => Donem((int)AnaMenuIsik.Donem.Gece);

        [MenuItem(Kok + "Hava: rastgele (otomatik)", false, 20)] static void HavaOto() => Hava(-1);
        [MenuItem(Kok + "Hava: şimdi yeniden çek", false, 21)]
        static void HavaCek()
        {
            AnaMenuIsik.YenidenCek();
            Debug.Log("Kurye Tycoon · ana menü havası yeniden çekildi (" + AnaMenuIsik.GercekMevsim() + "): " + AnaMenuIsik.Ozet());
        }
        [MenuItem(Kok + "Hava: güneşli", false, 22)] static void HavaGunesli() => Hava((int)WeatherKind.Gunesli);
        [MenuItem(Kok + "Hava: sıcak", false, 23)] static void HavaSicak() => Hava((int)WeatherKind.Sicak);
        [MenuItem(Kok + "Hava: bulutlu", false, 24)] static void HavaBulutlu() => Hava((int)WeatherKind.Bulutlu);
        [MenuItem(Kok + "Hava: yağmurlu", false, 25)] static void HavaYagmurlu() => Hava((int)WeatherKind.Yagmurlu);
        [MenuItem(Kok + "Hava: soğuk (rüzgârlı)", false, 26)] static void HavaSoguk() => Hava((int)WeatherKind.Soguk);
        [MenuItem(Kok + "Hava: karlı", false, 27)] static void HavaKarli() => Hava((int)WeatherKind.Karli);
        [MenuItem(Kok + "Hava: fırtına", false, 28)] static void HavaFirtina() => Hava((int)WeatherKind.Firtina);

        // Canlı ayrıntılar (UiAnaMenuDetay.cs): beklemeden denemek için
        [MenuItem(Kok + "Ayrıntı: telefona şimdi bildirim", false, 40)] static void Bildirim() { AnaMenuDetay.BildirimIste = true; }
        [MenuItem(Kok + "Ayrıntı: şimdi araba geçsin (farlar; dönem akşam / gece olmalı)", false, 41)] static void Far() { AnaMenuDetay.FarIste = true; }
        [MenuItem(Kok + "Ayrıntı: şarj %79", false, 42)] static void Sarj79() => Sarj(79.9f);
        [MenuItem(Kok + "Ayrıntı: şarj %99 (4 dk sonra dolar)", false, 43)] static void Sarj99() => Sarj(99f);
        [MenuItem(Kok + "Ayrıntı: şarj %99,9 (25 sn sonra dolar)", false, 44)] static void Sarj999() => Sarj(99.9f);

        static void Sarj(float y)
        {
            AnaMenuDetay.SarjAyarla(y);
            Debug.Log("Kurye Tycoon · ana menü güç istasyonu: şarj %" + y.ToString("0.#", System.Globalization.CultureInfo.InvariantCulture));
        }

        static void Donem(int d)
        {
            AnaMenuIsik.ZorlaDonem = d;
            Debug.Log("Kurye Tycoon · ana menü dönemi: " + (d < 0 ? "saate göre" : ((AnaMenuIsik.Donem)d).ToString()) + " → " + AnaMenuIsik.Ozet());
        }

        static void Hava(int h)
        {
            AnaMenuIsik.ZorlaHava = h;
            Debug.Log("Kurye Tycoon · ana menü havası: " + (h < 0 ? "rastgele" : ((WeatherKind)h).ToString()) + " → " + AnaMenuIsik.Ozet());
        }
    }
}
