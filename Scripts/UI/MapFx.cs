using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Haritada kısa süreli uçan yazılar: teslimatta "+3,20 €" (şirketin o siparişten kârı: müşterinin ödediği − kuryeye giden
    /// ve öbür kesintiler, Order.Profit; kuryenin kazancı değil), iptalde kırmızı "İptal".
    /// Oyun kodu buraya haber verir (OrderManager), GameUI UI Toolkit'te çizer (Arayuz/UiHaritaEtiketleri.cs). Ayarlar > Arayüz'den
    /// kapatılabilir.
    /// </summary>
    public static class MapFx
    {
        public struct Pop
        {
            public Vector2Int tile;
            public string text;
            public Color color;
            public float born;   // gerçek zaman (oyun hızından bağımsız)
            // u180: birleştirme. tur: 0 özel yazı (birleşmez), 1 kâr, 2 büyük kâr, 3 zarar, 4 iptal
            public int tur, adet;
            public long tutar;
        }

        public const float Life = 1.6f;
        /// <summary>u182: kapalı: her teslimat / iptal kendi yazısıyla uçar (u180'deki "×N" toplama açılmak istenirse true).</summary>
        public static bool Topla = false;
        const int MaxPops = 40;
        public static readonly List<Pop> Pops = new List<Pop>();

        public static readonly Color Good = new Color(0.45f, 0.95f, 0.55f);
        public static readonly Color Bad = new Color(1f, 0.42f, 0.38f);
        /// <summary>Büyük kâr, seri, seviye atlama (Kutlama, KuryeKariyer).</summary>
        public static readonly Color Altin = new Color(1f, 0.82f, 0.25f);

        public static void Delivered(Order o, float late = 0f)
        {
            if (o == null) return;
            int p = o.Profit;
            bool buyuk = Kutlama.Teslim(o, late);   // seri sayacı; ortalamanın 3 katı kâr altın renkte uçar
            Birlestir(o.customerTile, p < 0 ? 3 : buyuk ? 2 : 1, p, p < 0 ? Bad : buyuk ? Altin : Good);
            UstalikAlbumu.Teslim(o, late);   // u184: albüm kartlarının günlük ve saatlik izleri
            GameSounds.Play(Sfx.Teslimat);
        }

        public static void Cancelled(Order o)
        {
            if (o == null) return;
            Birlestir(o.customerTile, 4, 0, Bad);
            UstalikAlbumu.Iptal(o);
            Kutlama.Iptal(o);   // seriyi bozar
        }

        /// <summary>Özel uçan yazı (seri, seviye atlama...).</summary>
        public static void Ozel(Vector2Int tile, string text, Color color) => Add(tile, text, color, 0, 0);

        /// <summary>
        /// u180: hızlandırınca (8×, 16×, 32×...) teslimat ve iptal yazıları üst üste biniyordu. Yakın zamanda (hıza göre
        /// 0,25–0,9 sn), yakın yerde (hıza göre 4–14 kare) çıkmış aynı türden yazı varsa yenisi açılmaz: o yazıya eklenir
        /// ("+12,40 € ×4", "İptal ×3"), konumu ikisinin ortasına kayar, ömrü tazelenir. Ekrandaki çakışmaları da
        /// UiHaritaEtiketleri.UcanYazilar yukarı iterek ayırır.
        /// </summary>
        static void Birlestir(Vector2Int tile, int tur, long tutar, Color renk)
        {
            // u182: oyuncu her kazancı tek tek görmek istedi ("×N" toplama kapalı); u183: kalabalıkta bölgedeki en büyük 6'sı (Secerek)
            if (!Topla) { Secerek(tile, tur, tutar, renk); return; }
            float hiz = GameClock.I != null ? GameClock.I.EffectiveSpeed : 1f;
            float pencere = Mathf.Clamp(0.25f * Mathf.Sqrt(hiz), 0.25f, 0.9f);
            int yaricap = Mathf.Clamp(Mathf.RoundToInt(4f * Mathf.Sqrt(hiz) / 1.4f), 4, 14);
            float now = Time.unscaledTime;
            for (int i = Pops.Count - 1; i >= 0; i--)
            {
                var q = Pops[i];
                if (now - q.born > pencere) break;   // liste zamana göre sıralı
                if (q.tur != tur) continue;
                if (Mathf.Abs(q.tile.x - tile.x) > yaricap || Mathf.Abs(q.tile.y - tile.y) > yaricap) continue;
                q.adet++;
                q.tutar += tutar;
                q.tile = new Vector2Int((q.tile.x + tile.x) / 2, (q.tile.y + tile.y) / 2);
                q.text = Yazi(tur, q.tutar, q.adet);
                q.born = now;
                Pops.RemoveAt(i);
                Pops.Add(q);   // en yeni sona (sıralı kalsın)
                return;
            }
            Add(tile, Yazi(tur, tutar, 1), renk, tur, tutar);
        }

        /// <summary>Bir bölgede aynı anda en fazla bu kadar kazanç / iptal yazısı uçar (u183).</summary>
        public const int BolgedeEnFazla = 6;
        const int BolgeYaricap = 8;   // kare

        /// <summary>
        /// u183: yazılar tek tek ama kalabalıkta en büyükleri: yakında hâlâ uçan BolgedeEnFazla yazı varsa yenisi ancak
        /// aralarındaki en küçükten büyükse çıkar (en küçük kalkar). Karar yazı doğarken verilir: görünenler titremez.
        /// Kâr, zarar ve iptal büyüklüğü tutarın mutlak değeridir; iptal (tutar 0) en küçük sayılır. Özel yazılar sayılmaz.
        /// </summary>
        static void Secerek(Vector2Int tile, int tur, long tutar, Color renk)
        {
            float now = Time.unscaledTime;
            int yakin = 0, enKucuk = -1;
            long enKucukDeger = long.MaxValue;
            for (int i = 0; i < Pops.Count; i++)
            {
                var q = Pops[i];
                if (q.tur == 0 || now - q.born > Life) continue;
                if (Mathf.Abs(q.tile.x - tile.x) > BolgeYaricap || Mathf.Abs(q.tile.y - tile.y) > BolgeYaricap) continue;
                yakin++;
                long d = q.tutar < 0 ? -q.tutar : q.tutar;
                if (d <= enKucukDeger) { enKucukDeger = d; enKucuk = i; }
            }
            if (yakin >= BolgedeEnFazla)
            {
                long yeni = tutar < 0 ? -tutar : tutar;
                if (enKucuk < 0 || yeni <= enKucukDeger) return;   // daha büyükleri zaten uçuyor
                Pops.RemoveAt(enKucuk);
            }
            Add(tile, Yazi(tur, tutar, 1), renk, tur, tutar);
        }

        static string Yazi(int tur, long tutar, int adet)
        {
            string ek = adet > 1 ? " ×" + adet : "";
            if (tur == 4) return Dil.L("İptal") + ek;
            return (tutar >= 0 ? "+" : "") + GameData.Ft(tutar) + ek;
        }

        static void Add(Vector2Int tile, string text, Color color, int tur, long tutar)
        {
            if (Pops.Count >= MaxPops) Pops.RemoveAt(0);
            Pops.Add(new Pop { tile = tile, text = text, color = color, born = Time.unscaledTime, tur = tur, adet = 1, tutar = tutar });
        }
    }

    public partial class GameUI
    {
        const string PopsKey = "KuryeTycoon.UcanYazilar";
        static int popsCache = -1;

        static bool ShowPopsSetting
        {
            get
            {
                if (popsCache < 0) popsCache = PlayerPrefs.GetInt(PopsKey, 1);
                return popsCache == 1;
            }
            set
            {
                popsCache = value ? 1 : 0;
                PlayerPrefs.SetInt(PopsKey, popsCache);
                PlayerPrefs.Save();
            }
        }

        // Uçan yazıların çizimi: Arayuz/UiHaritaEtiketleri.cs (UcanYazilar)
    }
}
