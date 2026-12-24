using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Bildirim kartları ve haftalık hedefler:
    ///  • Önemli olaylar (iptal, kaza, boost, yeni bölge, sözleşme, hedef tamamlandı…) haritanın üst ortasında birkaç saniye
    ///    görünen renkli kartlar olarak çıkar. Aynı türden art arda gelenler tek kartta toplanır (ör. "+3").
    ///    Sıradan bilgiler sadece alttaki akışta kalır. Karta tıklayınca kapanır.
    ///  • Haftalık hedefler: sol üstte küçük takip kutusu (pencere kapalıyken) ve Hedefler penceresi.
    /// </summary>
    public partial class GameUI
    {
        enum ToastType { Bad, Boost, Good, Info, Message }

        class Toast
        {
            public ToastType type;
            public string text;
            public float born;
            public int count = 1;
            public string saat = "";   // oyun saati (HUD v2 kartında küçük yazı)
            public bool album;         // u191: albüm ödülü bildirimi (tıklanınca ödül duvarı açılır): daha uzun kalır, başkasıyla birleşmez
            public string kume;        // krem: aynı kümedeki kötü haberler (iptal, rakip...) görünen tek kartta toplanır
            public bool uzerinde;      // u191: fare üstündeyken kaybolmaz
            public float Life => album ? 14f : type == ToastType.Bad ? 6f : 5f;
        }

        readonly List<Toast> toasts = new List<Toast>();

        void OnNotified(string msg)
        {
            var type = Classify(msg);
            if (type == null) return;
            if (type.Value == ToastType.Message) msg = msg.Substring(Mathf.Min(msg.Length, 8));   // "Mesaj — " öneki
            if (type.Value == ToastType.Good) GameSounds.Play(Sfx.Iyi);
            else if (type.Value == ToastType.Bad) GameSounds.Play(Sfx.Kotu);
            float now = Time.unscaledTime;
            string kume = U.Krem ? KremBildirimKumesi(type.Value, msg) : null;
            bool album = UstalikAlbumu.BildirimMi(msg);
            // Aynı türden yeni bir kart zaten görünüyorsa onu güncelle (iptal yağmurunda ekran dolmasın).
            // u191: albüm ödülü kartı kendi başına kalır (üstüne başka "iyi" bildirim yazılıp ödül duvarı bağlantısı kaybolmasın).
            if (!album)
            foreach (var t in toasts)
                if (t.type == type.Value && !t.album && (kume == null ? now - t.born < 3f : t.kume == kume && (t.type == ToastType.Bad || now - t.born < 3f)))
                {
                    t.text = msg;
                    t.count++;
                    t.born = kume == null ? now : now - 0.25f;   // krem: kart yerinde güncellenir, yeniden belirmez
                    t.saat = OyunSaati();
                    return;
                }
            toasts.Insert(0, new Toast { type = type.Value, text = msg, born = now, saat = OyunSaati(), album = album, kume = kume });
            if (toasts.Count > 4) toasts.RemoveAt(toasts.Count - 1);
        }

        static string KremBildirimKumesi(ToastType tur, string metin)
        {
            V2BildirimGorunumu(new Toast { type = tur, text = metin }, out var simge, out var bas, out _);
            return simge + bas;
        }

        static string OyunSaati()
        {
            var c = GameClock.I;
            return c != null ? $"{c.Hour:00}:{c.Minute:00}" : "";
        }

        /// <summary>
        /// Bildirimin türü, metindeki anahtar sözcüklere göre. u165: sözcük listeleri dil tablosundan (Dil.Sozcukler); her dilde
        /// çevrilen metinde geçen kökler. Sıra önemli: ilk eşleşen tür kazanır.
        /// </summary>
        static ToastType? Classify(string msg)
        {
            string m = msg.ToLowerInvariant();
            if (Basliyor(m, Dil.Sozcukler("§bildirim-mesaj: mesaj —"))) return ToastType.Message;
            if (Basliyor(m, Dil.Sozcukler("§bildirim-bilgi: ipucu:|şehir etkinliği|şehir:"))) return ToastType.Info;
            if (Var(m, Dil.Sozcukler("§bildirim-çok-kötü: kötü yorum viral|raflar boş"))) return ToastType.Bad;
            if (Var(m, Dil.Sozcukler("§bildirim-iyi: övgüsü viral|marketin açıldı|market açıldı|hedef tamamlandı|hedefler geldi|açıldı!|sözleşme imzalandı|ekibe katıldı|kilometre taşı|ödül")))
                return ToastType.Good;
            if (Var(m, Dil.Sozcukler("§boost: boost"))) return ToastType.Boost;
            if (Var(m, Dil.Sozcukler("§bildirim-kötü: iptal|kaza|iflas|istifa|ayrıldı|hastalan|şikayet|çalındı|ceza|vergi borcu|arıza|rakip")))
                return ToastType.Bad;
            return null;
        }

        static bool Var(string m, string[] sozler)
        {
            foreach (var s in sozler) if (m.Contains(s)) return true;
            return false;
        }

        static bool Basliyor(string m, string[] sozler)
        {
            foreach (var s in sozler) if (m.StartsWith(s)) return true;
            return false;
        }

        bool ToastAt(Vector2 m, float sw)
        {
            if (toasts.Count == 0 || UiAktif) return false;   // yeni arayüzde UiUzerinde bakar
            float w = 460f, cx = DockW + (sw - DockW) / 2f;
            return m.x > cx - w / 2f && m.x < cx + w / 2f && m.y > TopBar && m.y < TopBar + 12f + toasts.Count * 80f;
        }

        // ---------------------------------------------------------------- haftalık hedefler

        const int TrackerMax = 3;   // haritanın üstünde en fazla bu kadar hedef (gerisi Hedefler penceresinde)
        readonly List<Goal> trackerGoals = new List<Goal>();

        /// <summary>Takip kutusundaki hedefler: bitmemişler, en çok ilerleyen önce; yer kalırsa bitenler.</summary>
        List<Goal> TrackerGoals()
        {
            trackerGoals.Clear();
            var gm = GoalManager.I;
            if (gm == null) return trackerGoals;
            foreach (var g in gm.Goals) if (!g.done) trackerGoals.Add(g);
            trackerGoals.Sort((a, b) => b.Progress01.CompareTo(a.Progress01));
            foreach (var g in gm.Goals) if (g.done) trackerGoals.Add(g);
            if (trackerGoals.Count > TrackerMax) trackerGoals.RemoveRange(TrackerMax, trackerGoals.Count - TrackerMax);
            return trackerGoals;
        }

        int TrackerExtra => GoalManager.I != null ? Mathf.Max(0, GoalManager.I.Goals.Count - TrackerMax) : 0;

        Rect GoalTrackerRect()
        {
            int n = GoalManager.I != null ? Mathf.Min(TrackerMax, GoalManager.I.Goals.Count) : 0;
            return new Rect(DockW + 10f, TopBar + 10f, 330f, 34f + n * 34f + (TrackerExtra > 0 ? 18f : 0f));
        }

        bool TrackerVisible => !panelOpen && GoalManager.I != null && GoalManager.I.Goals.Count > 0;
    }
}
