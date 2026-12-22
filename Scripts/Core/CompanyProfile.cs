using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Oyuncunun şirketi: adı, renk paleti ve itibarı.</summary>
    public static class CompanyProfile
    {
        public static string Name = Dil.L("Swift Courier");
        public static Color Primary = new Color(0.0f, 0.62f, 0.87f);
        public static Color Secondary = Color.white;
        /// <summary>Armanın simgesi: -1 = şirketin baş harfi, 0.. = UiArma.Simgeler'deki simge.</summary>
        public static int ArmaSimge = -1;
        /// <summary>Armanın deseni: 0 = düz, 1.. = UiArma.Desenler'deki desen (ikincil renkle).</summary>
        public static int ArmaDesen = 0;
        /// <summary>Armanın şekli: 0 = yuvarlak köşeli kare, 1.. = UiArma.Sekiller'deki şekil (kalkan, rozet...).</summary>
        public static int ArmaSekil = 0;
        /// <summary>Simgenin / harfin rengi (varsayılan: ikincil renk).</summary>
        public static Color ArmaRenk = Color.white;
        /// <summary>Armanın zemin rengi; alfa 0 = otomatik: ana renk (Primary). Mont, çanta ve araçlar hep ana renkte.</summary>
        public static Color ArmaZeminRenk = new Color(0f, 0f, 0f, 0f);
        /// <summary>Armadaki desenin rengi; alfa 0 = otomatik: ikincil renk (Secondary).</summary>
        public static Color ArmaDesenRenk = new Color(0f, 0f, 0f, 0f);
        /// <summary>Şirket değişince (yeni oyun, kayıt yükleme, kurulumda seçim) artar: marka dokuları yenilensin.</summary>
        public static int Surum;
        public static void Degisti() => Surum++;
        /// <summary>1–5 arası müşteri puanı ortalaması. Sipariş sayısını etkiler.</summary>
        public static float Reputation = 3.5f;

        public static void ResetDefaults()
        {
            Name = Dil.L("Swift Courier");
            Primary = new Color(0.0f, 0.62f, 0.87f);
            Secondary = Color.white;
            ArmaSimge = -1;
            ArmaDesen = 0;
            ArmaSekil = 0;
            ArmaRenk = Secondary;
            ArmaZeminRenk = new Color(0f, 0f, 0f, 0f);
            ArmaDesenRenk = new Color(0f, 0f, 0f, 0f);
            Degisti();   // Surum sıfırlanmaz: eski sürümle üretilmiş marka dokusu yeniymiş gibi görünmesin
            Reputation = 3.5f;
            Itibar.Sifirla();
        }

        /// <summary>Olaylardan gelen itibar etkisi (viral övgü, ödül, ceza...): iki haftada yavaşça söner (bkz. Itibar).</summary>
        public static void AddReputation(float delta)
        {
            Itibar.Olay(delta);
        }

        public static string Initial =>
            string.IsNullOrEmpty(Name) ? "K" : Name.Trim().Substring(0, 1).ToUpper();
    }

    /// <summary>
    /// İtibar = son 14 günün müşteri puanlarının ortalaması (iptal edilen sipariş 1 yıldız sayılır) + olay etkisi.
    /// Eskiden her teslimatta puana doğru %4 kayıyordu: bir günde ±1 yıldız oynuyordu, %24 geç teslimatla bile 4,9'da kalıyordu.
    /// Şimdi bir günün etkisi en fazla iki haftanın bir günü kadar; olaylar (viral övgü, ceza) iki haftada söner.
    /// Veri azken (oyunun başı) 3,5 yıldızlık bir başlangıç ağırlığı ortalamayı tutar.
    /// 15.11 testinde 2 666 kaçan sipariş ve %32 geç teslimata rağmen itibar 4,83'ten sadece 4,58'e indi: geç teslimat cezası
    /// sertleşti (OrderManager), "yoğunluk" yüzünden vazgeçen müşterinin bir kısmı da uygulamaya düşük puan verir (Yogunluk).
    /// </summary>
    public static class Itibar
    {
        /// <summary>Yoğunluk uyarısı görüp vazgeçen müşterinin uygulamaya düşük puan verme olasılığı ve verdiği puan.</summary>
        public const float YogunlukOlasiligi = 0.25f, YogunlukPuani = 2f;
        public const int GunSayisi = 14;
        // Başlangıçta 250 puanlık 3,5 varsayılır: ilk gün 40 iptalle itibar 3,5'ten 2,9'a düşmesin (birkaç günde silinir)
        const float OnDeger = 3.5f, OnAgirlik = 250f;
        // Olayların toplam etkisi en fazla ±0,4 (60 günlük testte destek aramaları ve viral övgüler birikip itibarı 5,0'a kilitliyordu)
        const float OlaySiniri = 0.4f;
        /// <summary>
        /// Bundan küçük etkiler olay değil, tek bir müşterinin puanı sayılır. Sipariş başına olan şeyler (destek araması gibi)
        /// Olay değil doğrudan Puan çağırmalı: 0,05'lik bir etki sınıra takılmayıp olay sayılıyordu ve günde birkaç kez gelince
        /// olay etkisi sürekli +0,4'te kalıyordu (15.11 a3 testi).
        /// </summary>
        const float KucukEtki = 0.05f;

        static readonly float[] toplam = new float[GunSayisi];
        static readonly int[] adet = new int[GunSayisi];
        static int gun;
        public static float OlayEtkisi;

        public static void Sifirla()
        {
            System.Array.Clear(toplam, 0, GunSayisi);
            System.Array.Clear(adet, 0, GunSayisi);
            gun = 0;
            OlayEtkisi = 0f;
            Hesapla();
        }

        /// <summary>Teslim edilen siparişin puanı (1–5).</summary>
        public static void Puan(float yildiz)
        {
            toplam[gun] += Mathf.Clamp(yildiz, 1f, 5f);
            adet[gun]++;
            Hesapla();
        }

        /// <summary>Şirket yüzünden iptal: müşteri 1 yıldız vermiş sayılır (ağırlık 0–1 arası: dükkan iptalinde az).</summary>
        public static void Iptal(float agirlik = 1f)
        {
            if (agirlik <= 0f) return;
            // Ağırlıklı 1 yıldız: toplam ve adet kesirli tutulamadığı için ağırlık kadar olasılıkla sayılır
            if (agirlik < 1f && Random.value > agirlik) return;
            toplam[gun] += 1f;
            adet[gun]++;
            Hesapla();
        }

        /// <summary>
        /// Uygulama "yoğunluk var, teslimat uzun sürebilir" gösterdiği için sipariş vermeyen müşteri: dörtte biri
        /// uygulamaya 2 yıldız bırakır (kuryeler yetişmiyorsa itibar da düşer; eskiden hiç etkilemiyordu).
        /// Gece hiç kurye çevrimiçi değilken "şu an teslimat yok" görenler sayılmaz.
        /// </summary>
        public static void Yogunluk()
        {
            if (Random.value < YogunlukOlasiligi) Puan(YogunlukPuani);
        }

        public static void Olay(float delta)
        {
            if (Mathf.Abs(delta) < KucukEtki)
            {
                // Küçük, sık etkiler (destek müşteriyi aradı, kurye hatası) birikmesin: bir müşterinin puanı gibi sayılır
                if (delta > 0f) Puan(5f); else Puan(2f);
                return;
            }
            OlayEtkisi = Mathf.Clamp(OlayEtkisi + delta, -OlaySiniri, OlaySiniri);
            Hesapla();
        }

        /// <summary>Gece yarısı: en eski gün silinir, olay etkisi biraz söner.</summary>
        public static void YeniGun()
        {
            gun = (gun + 1) % GunSayisi;
            toplam[gun] = 0f;
            adet[gun] = 0;
            OlayEtkisi *= 1f - 1f / GunSayisi * 1.5f;   // ~2 haftada büyük kısmı söner
            if (Mathf.Abs(OlayEtkisi) < 0.005f) OlayEtkisi = 0f;
            Hesapla();
        }

        public static float PuanOrtalamasi
        {
            get
            {
                double t = OnDeger * OnAgirlik, n = OnAgirlik;
                for (int i = 0; i < GunSayisi; i++) { t += toplam[i]; n += adet[i]; }
                return (float)(t / n);
            }
        }

        public static int PuanSayisi
        {
            get { int n = 0; for (int i = 0; i < GunSayisi; i++) n += adet[i]; return n; }
        }

        static void Hesapla()
        {
            CompanyProfile.Reputation = Mathf.Clamp(PuanOrtalamasi + OlayEtkisi, 1f, 5f);
        }

        // ---------- kayıt ----------
        public static float[] KayitToplam() => (float[])toplam.Clone();
        public static int[] KayitAdet() => (int[])adet.Clone();
        public static int KayitGun => gun;

        /// <summary>Kayıttan yükle. Eski kayıtta (dizi yok) kayıttaki itibar olay etkisi olarak başlar ve zamanla puanlara bırakır.</summary>
        public static void Yukle(float[] t, int[] a, int g, float olay, float eskiItibar)
        {
            Sifirla();
            if (t != null && a != null && t.Length == GunSayisi && a.Length == GunSayisi)
            {
                System.Array.Copy(t, toplam, GunSayisi);
                System.Array.Copy(a, adet, GunSayisi);
                gun = Mathf.Clamp(g, 0, GunSayisi - 1);
                OlayEtkisi = olay;
            }
            else OlayEtkisi = Mathf.Clamp(eskiItibar - OnDeger, -OlaySiniri, OlaySiniri);
            Hesapla();
        }
    }
}
