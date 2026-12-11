using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u227: ana menünün (garaj) gerçek zamanlı ışığını denemek için: gün dönemini ve yağmuru zorlar (AnaMenuIsik.ZorlaDonem /
    /// ZorlaYagmur). Play'de ana menü açıkken seç; bir saniye içinde geçer. "Otomatik" bilgisayar saatine ve (açıksa) gerçek
    /// havaya döner. Zorlama oturum boyunca kalır (kayda yazılmaz).
    /// </summary>
    public static class AnaMenuIsikDeneme
    {
        const string Kok = "Kurye Tycoon/Deneme: Ana menü ışığı/";

        [MenuItem(Kok + "Saate göre (otomatik)")] static void Otomatik() => Donem(-1);
        [MenuItem(Kok + "Sabah")] static void Sabah() => Donem((int)AnaMenuIsik.Donem.Sabah);
        [MenuItem(Kok + "Öğle")] static void Ogle() => Donem((int)AnaMenuIsik.Donem.Ogle);
        [MenuItem(Kok + "İkindi (altın saat)")] static void Ikindi() => Donem((int)AnaMenuIsik.Donem.Ikindi);
        [MenuItem(Kok + "Akşam (mavi saat)")] static void Aksam() => Donem((int)AnaMenuIsik.Donem.Aksam);
        [MenuItem(Kok + "Gece")] static void Gece() => Donem((int)AnaMenuIsik.Donem.Gece);
        [MenuItem(Kok + "Yağmur: var")] static void YagmurVar() => Yagmur(1);
        [MenuItem(Kok + "Yağmur: yok")] static void YagmurYok() => Yagmur(0);
        [MenuItem(Kok + "Yağmur: gerçek havaya göre")] static void YagmurOto() => Yagmur(-1);

        static void Donem(int d)
        {
            AnaMenuIsik.ZorlaDonem = d;
            Debug.Log("Kurye Tycoon · ana menü ışığı: " + (d < 0 ? "saate göre" : ((AnaMenuIsik.Donem)d).ToString()) + " → " + AnaMenuIsik.SimdikiKod());
        }

        static void Yagmur(int y)
        {
            AnaMenuIsik.ZorlaYagmur = y;
            Debug.Log("Kurye Tycoon · ana menü yağmuru: " + (y < 0 ? "gerçek havaya göre" : y == 1 ? "var" : "yok") + " → " + AnaMenuIsik.SimdikiKod());
        }
    }
}
